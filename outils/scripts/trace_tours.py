#!/usr/bin/env python3
"""Ce qu'une tentative de `claude -p` a RÉELLEMENT fait : compactions, outils, octets.

🔴 NÉ D'UN DIAGNOSTIC QUI A DÉMENTI L'HYPOTHÈSE SUR LAQUELLE J'AVAIS DÉJÀ AGI
   (26/12/2026). Les créneaux ai-act des 18 et 25/12 se sont arrêtés en tentative 1
   sur `terminal_reason=rapid_refill_breaker`, et le harnais imprime alors « A file
   being read or a tool output is likely too large for the context window ». J'en ai
   conclu que l'acquisition des pages remplissait le contexte, et j'ai fait passer
   l'Étape 2 du prompt au disque (commit 54531d1).
   📊 LE TRANSCRIPT DE LA TENTATIVE 1 DIT LE CONTRAIRE : 4 appels d'outils en tout
   (Bash×3, Read×1), 10 122 octets de résultats CUMULÉS, plus gros résultat 7 999
   octets. Rien de grand n'est entré. Ce que le transcript montre est TROIS
   COMPACTIONS pour QUATRE appels d'outils — le contexte revenait à la limite
   immédiatement après chaque compaction.
   ⛔ Aucun contrôle du dépôt ne pouvait le voir : `run_job.sh` ne garde que le JSON
   final de `claude -p`, qui donne le coût, les tours et la raison d'arrêt, jamais ce
   que la session a fait tour par tour. Le transcript, lui, existait depuis le début
   dans ~/.claude/projects/.

⛔ IL NE LIT QUE DES TAILLES ET DES NOMS, JAMAIS DU CONTENU : aucun texte de page,
   aucune réponse d'outil n'est recopié dans le log. C'est un compteur, pas un dump.
⛔ IL NE PEUT PAS FAIRE ÉCHOUER UN JOB : `run_job.sh` l'appelle après coup et ne
   touche pas à $EXIT — un livrable produit et vérifié ne doit pas être retenu par un
   défaut d'instrumentation (même règle que le recensement d'exécution, 12/11/2026).

Usage :  trace_tours.py <session_id|chemin.jsonl>        → une ligne [trace]
         trace_tours.py <session> --compteurs             → + les compteurs prescrits
         trace_tours.py --autotest                        → bornes, aucun réseau
"""
import json, os, pathlib, re, sys

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent
# ⚠️ DEUX parent ici et non trois : ce script vit dans outils/scripts/, et le bug de
#    RACINE a déjà été payé quatre fois dans ce dépôt (tolerance_page_morte 23/10,
#    coherence_skill 27/10, controle_integrite_livrables 11/11, rendement_run 21/11).
assert (RACINE / "jobs_config.json").exists(), "RACINE fausse : %s" % RACINE

# Le dossier des transcripts est DÉRIVÉ du chemin du dépôt, jamais écrit en dur — un
# chemin figé périme au premier déplacement de l'arbre.
# ⚠️ ET LA RÈGLE EXACTE N'EST PAS DISCRIMINABLE SUR CETTE MACHINE, il faut le dire :
#    « / et _ vers - » et « tout caractère non alphanumérique vers - » rendent le MÊME
#    nom pour ce dépôt (mesuré le 26/12/2026), et il n'y a qu'UN dossier de projet ici.
#    On prend la règle la plus large, qui couvre les deux ; si elle tombe à côté, la
#    fonction le DIT au lieu de rendre un chemin faux en silence.
def dossier_transcripts(racine=RACINE):
    return (pathlib.Path.home() / ".claude" / "projects"
            / re.sub(r"[^A-Za-z0-9]", "-", str(racine)))

# ──8<── MESURE — extraite telle quelle par non_regression/trace_tours.py ──8<──
MARQUE_COMPACTION = "This session is being continued from a previous conversation"
RATIO_ALERTE = 0.5      # bande VIDE de 0,43 à 0,74 sur les 35 transcripts mesurés
PLANCHER_OUTILS = 4     # au-dessous, le ratio est confondu par son dénominateur

def mesure(lignes):
    """(compactions, {outil: n}, octets_resultats, plus_gros, octets_consigne).

    `lignes` est la liste des lignes brutes du transcript. On ne retient que des
    NOMBRES et des NOMS D'OUTILS : rien du contenu n'est conservé."""
    compactions = 0
    outils = {}
    total = 0
    plus_gros = 0
    consigne = 0
    for ligne in lignes:
        try:
            e = json.loads(ligne)
        except Exception:
            continue
        msg = e.get("message") or {}
        cont = msg.get("content")
        if isinstance(cont, str):
            if MARQUE_COMPACTION in cont:
                compactions += 1
            elif msg.get("role") == "user" and consigne == 0:
                consigne = len(cont)          # la consigne du job : la PREMIÈRE entrée
        elif isinstance(cont, list):
            for bloc in cont:
                if not isinstance(bloc, dict):
                    continue
                if bloc.get("type") == "tool_use":
                    n = bloc.get("name") or "?"
                    outils[n] = outils.get(n, 0) + 1
                elif bloc.get("type") == "tool_result":
                    c = bloc.get("content")
                    t = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
                    total += len(t)
                    plus_gros = max(plus_gros, len(t))
                elif bloc.get("type") == "text" and isinstance(bloc.get("text"), str):
                    if MARQUE_COMPACTION in bloc["text"]:
                        compactions += 1
                    elif msg.get("role") == "user" and consigne == 0:
                        consigne = len(bloc["text"])
    return compactions, outils, total, plus_gros, consigne

def ligne_trace(compactions, outils, total, plus_gros, consigne, poids_consignes):
    """La ligne écrite dans le log. Un seul endroit la construit, pour que le témoin
    et la production ne puissent pas diverger (règle du 15/10/2026)."""
    liste = ", ".join("%s×%d" % (k, v) for k, v in sorted(outils.items(), key=lambda t: (-t[1], t[0])))
    return ("[trace] tours : %d compaction(s) · %d appel(s) d'outil (%s) · %d o de "
            "résultats, plus gros %d o · consigne %d o · instructions auto-chargées %d o"
            % (compactions, sum(outils.values()), liste or "aucun", total, plus_gros,
               consigne, poids_consignes))

def alerte(compactions, outils, plus_gros):
    """Ce que la mesure permet de DIRE, et rien de plus. Non bloquant.

    ⛔ LE DISCRIMINANT EST UN RATIO *ET* UN PLANCHER, et les deux sont MESURÉS sur les
       35 transcripts du dépôt, pas choisis. Le ratio seul est confondu par les petits
       dénominateurs — « 1 compaction pour 1 appel » vaut 1,00 et ne veut rien dire,
       c'est la leçon du « pire de 2 » de ㊳ ter (21/11/2026). Mesure : les sessions à
       beaucoup d'outils ont toutes un ratio BAS (71 outils → 0,06 · 64 → 0,09 · 36 →
       0,08 · 28 → 0,11 · 26 → 0,23 · 24 → 0,12 · 19 → 0,42), et le plus haut ratio
       au-dessus de dix appels est 0,42. La bande 0,43–0,74 est VIDE : tout seuil
       choisi dedans rend les mêmes verdicts.
    ⛔ Et le seuil de « gros résultat » est à 50 000 o, soit SIX FOIS le plus gros
       mesuré sur les deux tentatives mortes (7 999 o) : au-dessous, accuser un outil
       serait accuser ce que la mesure disculpe."""
    n = sum(outils.values())
    if n >= PLANCHER_OUTILS and compactions >= RATIO_ALERTE * n:
        return ("⚠️ %d compaction(s) pour %d appel(s) d'outil (ratio %.2f, seuil %.2f) : le "
                "contexte revient à la limite SANS qu'un gros résultat soit entré (plus "
                "gros : %d o). Regarder le POIDS DES INSTRUCTIONS, pas l'acquisition."
                % (compactions, n, compactions / n, RATIO_ALERTE, plus_gros))
    if plus_gros >= 50000:
        return ("⚠️ un résultat d'outil de %d o est entré en contexte : là, c'est bien "
                "l'acquisition qu'il faut borner." % plus_gros)
    return None
# ─── LES COMPTEURS PRESCRITS, ET OÙ ILS VIVENT VRAIMENT ─────────────────────────────
# 🔴 01/01/2027 — LE MESSAGE PORTEUR DES COMPTEURS N'EST PAS TOUJOURS LE DERNIER, ET
#    `run_job.sh` NE RECOPIE QUE LE DERNIER. Le bloc versé aux sept prompts le 27/12
#    dit « le DERNIER MESSAGE que tu écris, celui que claude -p rend et que run_job.sh
#    recopie dans son log ». Le créneau ai-act du 01/01 l'a HONORÉ — il écrit bien ses
#    deux compteurs — puis une notification de tâche de fond est arrivée APRÈS son
#    récapitulatif et a forcé un dixième message d'une phrase, « Push confirmé (exit 0).
#    Rien à faire — le job est terminé. », devenu le `result` du JSON : le log n'a gardé
#    que lui. La consigne était suivie, le garde `compteurs_au_log.py` était VERT, et le
#    log était vide quand même — il n'exige que le littéral du prompt, jamais l'arrivée
#    des compteurs.
#    📊 AMPLEUR MESURÉE SUR LES TRANSCRIPTS DU DÉPÔT, PAS SUPPOSÉE : cinq portent les
#    deux compteurs ; DEUX les ont dans leur dernier message (le log les a), TROIS les
#    ont AVANT (le log les perd) — rbpp 28/12 ✓, neuro 15/12 ✓, controle-livrables
#    27/12 ✗ (écart de 5 messages), neuro 29/12 ✗ (1), ai-act 01/01 ✗ (1). Le défaut
#    mord donc sur TROIS cas sur CINQ : c'est le cas majoritaire, pas une bordure.
#    ⚠️ Et les trois messages qui chassent le récapitulatif sont des confirmations d'une
#    phrase (55, 58 et 64 o) contre 1 047 et 1 275 o pour les deux récapitulatifs
#    conservés. Cette taille DÉCRIT le corpus, elle ne sert PAS de discriminant : on
#    retient le dernier message QUI PORTE les compteurs, jamais le plus long.
# ⛔ CONJONCTION DES DEUX LABELS, ET ELLE N'EST PAS PROUVÉE NÉCESSAIRE — c'est une
#    décision de DIRECTION D'ERREUR, dite comme telle (règle du 12/11/2026) : sur le
#    corpus, ZÉRO message ne porte un seul des deux labels, donc « les deux » et « l'un
#    des deux » rendent les mêmes verdicts. Exiger les deux fait qu'une prose écrivant
#    un seul label ne peut pas être prise pour un récapitulatif et recopiée : le défaut
#    va vers le SILENCE — et ㊳ bis continue alors de dire que le décompte manque —,
#    jamais vers un décompte FABRIQUÉ servi à un garde.
# ⛔ ON NE RECOPIE QUE LES LIGNES APPARIÉES, jamais le message : la règle de ce script
#    est qu'aucun contenu n'entre dans le log, et un compteur est de l'instrumentation,
#    pas du contenu (㊲, 16/10/2026).
# ⛔ ON N'EFFACE RIEN : le `result` reste écrit tel quel, parce que les trois fail-fast
#    de run_job.sh y cherchent leurs motifs. On AJOUTE une ligne, on ne substitue pas.
#    ⚠️ RÉSIDU DIT : la ligne recopiée entre donc dans la fenêtre que ces trois
#    fail-fast balaient — exactement comme le `result` y entre DÉJÀ, par conception.
#    Mesuré sur les 10 lignes récupérables du corpus : ZÉRO apparie l'un des trois
#    motifs (authentification, limite d'usage, budget). Non prouvé impossible,
#    seulement non observé — et la direction d'un faux appariement serait grave, car
#    ces trois fail-fast cassent la boucle de tentatives.
LABELS = (re.compile(r"\U0001F517\s*\**\s*Liens\s*:", re.I),
          re.compile(r"\U0001F464\s*\**\s*Noms propres\s*:", re.I))

def messages_assistant(lignes):
    """Les messages de l'assistant porteurs de texte, dans l'ordre du transcript."""
    out = []
    for l in lignes:
        l = l.strip()
        if not l:
            continue
        try:
            d = json.loads(l)
        except Exception:
            continue
        if d.get("type") != "assistant":
            continue
        m = d.get("message") or {}
        t = "".join(c.get("text", "") for c in (m.get("content") or [])
                    if isinstance(c, dict) and c.get("type") == "text")
        if t.strip():
            out.append(t)
    return out

def lignes_compteurs(msgs):
    """Les lignes de compteurs du DERNIER message qui porte LES DEUX labels, ou None.

    ⛔ None n'est JAMAIS une liste vide : c'est l'ABSENCE de porteur, et l'appelant
       doit le DIRE au lieu de laisser croire que les compteurs valent zéro."""
    for t in reversed(msgs):
        if all(r.search(t) for r in LABELS):
            return [l.strip() for l in t.splitlines()
                    if any(r.search(l) for r in LABELS)] or None
    return None
# ──8<── FIN MESURE ──8<──

def poids_consignes(racine=RACINE):
    """Octets d'instructions auto-chargées dans CHAQUE session."""
    t = 0
    for p in (pathlib.Path.home() / ".claude" / "CLAUDE.md", racine / "CLAUDE.md"):
        try:
            t += p.stat().st_size
        except OSError:
            pass
    return t

def chemin_transcript(ref, racine=RACINE):
    """Un chemin tel quel, ou un identifiant de session dans le dossier du dépôt."""
    p = pathlib.Path(ref)
    if p.is_file():
        return p
    d = dossier_transcripts(racine)
    if not d.is_dir():
        return None          # dossier dérivé inexistant : `trace` le DIT, voir ci-dessous
    q = d / ("%s.jsonl" % ref)
    return q if q.is_file() else None

def trace(ref, racine=RACINE):
    p = chemin_transcript(ref, racine)
    if p is None:
        # ⛔ DÉTECTION POSITIVE : pas de transcript = on le DIT, on n'invente aucun chiffre.
        d = dossier_transcripts(racine)
        quoi = "dossier de transcripts absent (%s)" % d if not d.is_dir() else "session absente du dossier"
        return ("[trace] tours : transcript introuvable pour « %s » — %s, rien n'est mesuré."
                % (ref, quoi)), None
    with open(p, encoding="utf-8", errors="replace") as fh:
        lignes = fh.readlines()
    c, o, tot, gros, cons = mesure(lignes)
    return ligne_trace(c, o, tot, gros, cons, poids_consignes(racine)), alerte(c, o, gros)

def compteurs(ref, racine=RACINE):
    """Les deux lignes de compteurs du transcript, ou None si aucun message ne les porte.

    01/01/2027 — `run_job.sh` ne recopie dans son log que le `result` du JSON, c'est-à-dire
    le DERNIER message ; quand un message de fin chasse le récapitulatif, les compteurs
    disparaissent. Mesuré : 3 transcripts sur 5 sont dans ce cas."""
    p = chemin_transcript(ref, racine)
    if p is None:
        return None
    with open(p, encoding="utf-8", errors="replace") as fh:
        return lignes_compteurs(messages_assistant(fh.readlines()))

def appels(ref, racine=RACINE):
    """Le nombre d'appels d'outil du transcript, ou None s'il n'est pas mesurable.

    27/12/2026 — c'est la SEULE mesure directe du travail d'une tentative. Le JSON
    final de claude -p rend num_turns, duration_ms et usage PER-SEGMENT : mesuré sur
    le créneau controle-livrables du 27/12 20:20, il annonce « 1 tour · 2 206 ms »
    pour un run de 33 min et 66 appels d'outil.
    ⛔ None n'est JAMAIS zéro : c'est l'ABSENCE de mesure, et l'appelant doit la
    traiter comme inconnue, jamais comme « rien n'a été fait »."""
    p = chemin_transcript(ref, racine)
    if p is None:
        return None
    with open(p, encoding="utf-8", errors="replace") as fh:
        lignes = fh.readlines()
    _, o, _, _, _ = mesure(lignes)
    return sum(o.values())

def main(argv):
    if not argv:
        print(__doc__.strip().splitlines()[-2].strip()); return 2
    # 27/12/2026 — « --appels <fichier> » rend le compte au SHELL, pour que le garde de
    # publication de run_job.sh puisse en décider. La trace elle-même n'écrit toujours
    # que dans le log et ne touche jamais à $EXIT ; c'est le garde qui décide.
    cible = None
    veut_compteurs = False
    args = list(argv)
    if "--compteurs" in args:
        args.remove("--compteurs")
        veut_compteurs = True
    if "--appels" in args:
        i = args.index("--appels")
        if i + 1 >= len(args):
            print("[trace] ⛔ --appels attend un chemin de fichier."); return 2
        cible = args[i + 1]
        del args[i:i + 2]
    if not args:
        print(__doc__.strip().splitlines()[-2].strip()); return 2
    l, a = trace(args[0])
    print(l)
    if a:
        print("  %s" % a)
    if veut_compteurs:
        c = compteurs(args[0])
        if c is None:
            # ⛔ DÉTECTION POSITIVE, et le message n'apparie AUCUN motif de ㊳ bis : s'il
            #    portait le libellé prescrit, le garde se serait satisfait de son propre
            #    aveu d'absence (défaut du 17/10/2026 sur `run: new TextRun`).
            # ⛔ ET LES DEUX CAUSES D'ABSENCE SONT DISTINGUÉES : « pas de transcript » et
            #    « transcript sans porteur » demandent des gestes opposés, et un garde a
            #    le droit de ne rien rendre, pas d'inventer la raison (règle du 23/11).
            if chemin_transcript(args[0]) is None:
                print("[compteurs] transcript introuvable : les compteurs ne sont pas "
                      "mesurables, rien n'est conclu de leur absence.")
            else:
                print("[compteurs] aucun message du transcript ne porte les deux "
                      "compteurs prescrits — rien n'est recopié.")
        else:
            for l in c:
                print("[compteurs] %s" % l)
    if cible is not None:
        n = appels(args[0])
        with open(cible, "w", encoding="utf-8") as fh:
            fh.write("" if n is None else str(n))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
