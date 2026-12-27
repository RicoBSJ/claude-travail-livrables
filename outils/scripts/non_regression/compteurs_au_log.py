#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""compteurs_au_log.py — LES DEUX COMPTEURS VONT-ILS DANS LE LOG, OU DANS LE LIVRABLE ?

🔴 27/12/2026 — NÉ D'UNE CONSIGNE QUI EXISTAIT DÉJÀ, PARTOUT, AVEC SA JUSTIFICATION, ET QUI
EST HONORÉE À 3 %. Les SEPT prompts prescrivent depuis le 20/10 et le 31/10 les deux lignes
`🔗 Liens : N testés · X retenus · Y écartés` et `👤 Noms propres : N interrogés · M non
retrouvés · P page(s) non lue(s)`, et l'un des deux passages dit même pourquoi : « C'est la
seule trace que le log gardera de ce contrôle ».

📊 MESURE SUR LES 32 CRÉNEAUX ENCORE TRACÉS DANS logs/, PAS SUPPOSITION :
  · UN SEUL les porte DANS LE LOG — `neuropsychologie-lecon` du 15/12 ;
  · VINGT les portent DANS LE LIVRABLE ;
  · onze ne les portent nulle part.
Et le seul créneau qui les a mises dans le log est aussi le seul pour lequel
`controle_livrable_du_job.py` (㊳ bis) a imprimé `🔗 … : 5 testé(s) · 5 retenu(s) · 0
écarté(s)` au lieu de son `○ pas de décompte de liens`. **Le mécanisme est sain ; seul le
destinataire est mal lu.**

🔴 ET LA CAUSE EST UN MOT, PAS UNE NÉGLIGENCE : « récapitulatif ». Le prompt dit « ton
récapitulatif de fin » ; l'édition iMac du 27/12 a créé dans le `.docx` une section intitulée
« Récapitulatif d'exécution du job » et y a mis les deux lignes. Le mot nomme à la fois le
dernier message du run et une section du livrable — d'où un bloc qui nomme le destinataire
SANS employer ce mot.

⛔ ON EXIGE LE LITTÉRAL, PAS L'EFFET. Prouver qu'un run écrit les lignes au bon endroit
demanderait `claude -p`, du réseau et un plafond. Même parti que le garde ② de l'assertion de
tableau (18/10), `desarmement_git.py` (27/10), `lettres_article5.py` (21/11),
`faits_imac.py` (22/11) et `delegation_interdite.py` (26/12).

⛔ LES EXIGENCES SONT POSITIVES. On ne teste PAS l'absence de « .docx » ni du mot
« récapitulatif » : le prompt, ce témoin et les consignations les écrivent tous les trois pour
en parler — un garde négatif se mordrait lui-même (défaut du 17/10 sur `run: new TextRun`).

⛔ LE PRÉDICAT EST STRUCTUREL, JAMAIS UNE LISTE D'IDS : « tout prompt qui prescrit la ligne
`🔗 Liens :` ». Sept sur sept aujourd'hui. Un id figé périmerait à la première suppression de
job, ce qui a bloqué TOUS les pushs les 15, 22 et 23/10 ; et la borne ③ l'exige sur un id
FABRIQUÉ qui n'existe pas au dépôt.

⚠️ PORTÉE DU JOUR, ET ELLE EST DITE : seul `imac-veille` porte le bloc (ordre du 27/12). Le
verdict réel rend donc 1 conforme et 6 écarts, et le harnais le REMONTE sans bloquer — une
alerte que personne ne lit n'existe pas (27/10), mais refuser tous les pushs pour six prompts
que personne n'a encore ordonné de corriger punirait le document qui passe (14/10). Le jour où
les six autres le portent, il passe en bloquant : c'est une ligne du harnais.

⚠️ CE QU'IL NE GARDE PAS : il exige le littéral dans la consigne, pas que le run obéisse.
Seul ㊳ bis, en relevant la ligne dans le log, pourra le dire après coup — et c'est
exactement la mesure qui a produit ce témoin.

Usage :
    compteurs_au_log.py              # verdict sur jobs_config.json → exit 0/1
    compteurs_au_log.py --autotest   # bornes figées, aucun réseau
"""
import json, pathlib, re, sys

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
assert (RACINE / "jobs_config.json").exists(), (
    "RACINE mal calculée : %s — ce script vit dans outils/scripts/non_regression/, "
    "donc QUATRE parent. Le bug de tolerance_page_morte.py (23/10), coherence_skill.py "
    "(27/10) et controle_integrite_livrables.py (11/11)." % RACINE)

# ──8<── TRANCHE EXÉCUTÉE PAR LE TÉMOIN — ne rien recopier de ceci ailleurs ──8<──
PREDICAT = "🔗 Liens :"              # structurel : « tout prompt qui prescrit cette ligne »
TITRE    = "## 🔗 DÉCOMPTE DES LIENS"
DEST     = "DERNIER MESSAGE que tu écris"      # le destinataire, sans le mot ambigu
RELAIS   = "run_job.sh"                        # qui recopie ce message dans le log
EXCLU    = "Elles ne vont PAS dans le"         # le mauvais destinataire, nommé
PERMIS   = "EN PLUS dans le livrable est permis"   # sinon le run retirerait une section utile
FAIT     = "il ne te demande AUCUN appel d'outil"
NOMS     = "👤 Noms propres :"


def section(prompt):
    """La section du décompte : de son titre « ## 🔗 … » au PROCHAIN titre « ## ».

    ⛔ STRUCTURELLE, jamais un nombre de caractères : une fenêtre en dur est tombée le
    17/11 sur deux lignes de commentaire ajoutées (categories_hook ㊽)."""
    i = prompt.find(TITRE)
    if i < 0:
        return ""
    j = prompt.find("\n## ", i + len(TITRE))
    return prompt[i:] if j < 0 else prompt[i:j]


def concerne(prompt):
    """Le prédicat : ce prompt prescrit-il la ligne du décompte des liens ?"""
    return PREDICAT in prompt


def ecarts(prompt):
    """Les exigences non satisfaites par un prompt DU PRÉDICAT. Liste de libellés.

    ⛔ Toutes sont cherchées DANS LA SECTION, pas dans le prompt entier : c'est là que
    son lecteur cherche les compteurs, et un bloc posé ailleurs serait lu hors contexte."""
    s = section(prompt)
    manque = []
    if not s:
        manque.append("la section « %s » est introuvable : le prédicat tient, mais le "
                      "bloc n'a nulle part où vivre" % TITRE)
        return manque
    if DEST not in s:
        manque.append("le destinataire n'est pas nommé sans ambiguïté (« %s ») — "
                      "« récapitulatif » nomme AUSSI une section du livrable" % DEST)
    if RELAIS not in s:
        manque.append("le relais vers le log n'est pas nommé (« %s ») : rien ne dit "
                      "COMMENT le dernier message devient une trace" % RELAIS)
    if EXCLU not in s:
        manque.append("le mauvais destinataire n'est pas exclu (« %s … »)" % EXCLU)
    if PERMIS not in s:
        manque.append("rien ne dit que les répéter dans le livrable reste permis : "
                      "l'exigence se lirait « retire-les du document »")
    if FAIT not in s:
        manque.append("le bloc ne se déclare pas comme un FAIT sans appel d'outil")
    if NOMS not in prompt:
        manque.append("la seconde ligne (« %s ») n'est pas prescrite — PRÉVENTIF : "
                      "les 7 prompts la portent aujourd'hui" % NOMS)
    return manque


def verdict(config):
    """→ (code de sortie, lignes). Détection POSITIVE : un prompt hors prédicat n'est
    jamais accusé, et une config sans prompt concerné le DIT."""
    jobs = json.loads(pathlib.Path(config).read_text(encoding="utf-8"))["jobs"]
    vus, hors, ko, lignes = 0, 0, 0, []
    for j in jobs:
        p = j.get("prompt", "")
        if not concerne(p):
            hors += 1
            continue
        vus += 1
        m = ecarts(p)
        if m:
            ko += 1
            for x in m:
                lignes.append("  ⛔ %s : %s" % (j["id"], x))
        else:
            lignes.append("  ✓ %s : destinataire nommé, relais nommé, livrable exclu, "
                          "duplication permise, fait non procédural" % j["id"])
    if vus == 0:
        lignes.append("  ○ AUCUN prompt ne prescrit « %s » — rien n'est vérifié, et c'est "
                      "DIT (un vert muet serait un garde satisfait par l'absence)" % PREDICAT)
    lignes.append("COMPTEURS AU LOG : %d prompt(s) du prédicat · %d hors prédicat · "
                  "%d écart(s)" % (vus, hors, ko))
    return (1 if ko else 0), lignes
# ──8<── FIN DE LA TRANCHE ──8<──


# ════════════════════════════════════════════════════════════════════════════
#  TÉMOIN — prompts FABRIQUÉS, aucun réseau, aucun tiers, aucune propriété vivante
#  dans le verdict des bornes (leçon du 17/11). Le dépôt réel est jugé par le SECOND
#  appel du harnais, sur le verdict, et NON BLOQUANT tant que six prompts attendent.
# ════════════════════════════════════════════════════════════════════════════
BON = (
    "Tu es expert du marché des tout-en-un.\n\n"
    "## 🔗 DÉCOMPTE DES LIENS DANS LE RÉCAPITULATIF (obligatoire, 20/10/2026)\n"
    "⛔ **OÙ LES DEUX LIGNES DOIVENT ALLER.** Les lignes `🔗 Liens` et `👤 Noms propres` vont\n"
    "dans **le DERNIER MESSAGE que tu écris**, celui que `claude -p` rend et que `run_job.sh`\n"
    "recopie dans son log. **Elles ne vont PAS dans le `.docx`.**\n"
    "✅ **Les répéter EN PLUS dans le livrable est permis.** ⛔ Ce bloc est un FAIT : "
    "il ne te demande AUCUN appel d'outil.\n"
    "🔗 Liens : N testés · X retenus · Y écartés (codes : …)\n"
    "👤 Noms propres : N interrogés · M non retrouvés · P page(s) non lue(s)\n\n"
    "## Étape 1\nFais la veille.\n")


# ⛔ UNE SEULE constante pour la ligne de compte : le print du témoin et la borne du sed
#    doivent parler de la MÊME forme, sinon la borne teste autre chose que ce qui est lu.
FORMAT = ("  %d/%d bornes des compteurs au log — les deux compteurs vont dans le log du "
          "run, pas dans le livrable\n")


def cfg(tmp, prompts):
    p = tmp / "jobs_config.json"
    p.write_text(json.dumps({"jobs": [{"id": i, "prompt": t} for i, t in prompts]},
                            ensure_ascii=False, indent=2), encoding="utf-8")
    return p


def autotest():
    import tempfile, subprocess
    ko, jouees = [], []

    def borne(nom, cond, detail=""):
        jouees.append(nom)
        ok = False
        try:
            ok = bool(cond() if callable(cond) else cond)
        except Exception as e:      # une borne qui LÈVE doit ÉCHOUER, pas faire taire
            detail = "%s: %s" % (type(e).__name__, e)
        if not ok:
            ko.append(nom)
            # ⛔ coercition : un detail qui n'est pas une chaîne ferait PLANTER le témoin
            #    — exit 1 avec zéro ✗, c'est-à-dire un garde qu'on ne voit pas mordre.
            d = "" if not detail else " — %s" % (detail,)
            print("  ✗ %s%s" % (nom, d))

    with tempfile.TemporaryDirectory(prefix="cpt_") as d:
        tmp = pathlib.Path(d)
        rc = lambda prompts: verdict(cfg(tmp, prompts))

        # ── le cas nominal ────────────────────────────────────────────────────
        c, l = rc([("imac-veille", BON)])
        borne("① un prompt conforme passe", c == 0, "exit %d — %s" % (c, l[-1]))
        borne("② et le verdict le NOMME", any("✓ imac-veille" in x for x in l))

        # ── le prédicat ───────────────────────────────────────────────────────
        hors = "Tu relis les livrables de la semaine. Aucune URL n'est testée.\n## Étape 1\n"
        c, l = rc([("controle-livrables", hors)])
        borne("③ ACCEPTÉE : un prompt HORS prédicat n'est pas accusé, et il est compté",
              c == 0 and "1 hors prédicat" in l[-1], "exit %d — %s" % (c, l[-1]))
        # ⛔ LA BORNE DÉCISIVE : un id FABRIQUÉ, qui n'existe pas au dépôt, est déjà
        #    couvert dès qu'il prescrit la ligne. C'est elle qui interdit une liste d'ids.
        c, l = rc([("job-qui-n-existe-pas-encore",
                    "Veille.\n## 🔗 DÉCOMPTE DES LIENS\n🔗 Liens : N testés\n")])
        borne("④ DÉCISIVE : un job NEUF, id FABRIQUÉ, est couvert dès qu'il prescrit la "
              "ligne — le prédicat n'est pas une liste d'ids",
              c == 1 and any("job-qui-n-existe-pas-encore" in x for x in l), "exit %d" % c)
        c, l = rc([])
        borne("⑤ ACCEPTÉE : une config SANS prompt du prédicat ne rend pas un vert muet — "
              "elle le DIT", c == 0 and any("AUCUN prompt" in x for x in l), "%s" % l)

        # ── chaque exigence, séparément ───────────────────────────────────────
        for n, cle, motif in (("⑥", DEST, "destinataire n'est pas nommé"),
                              ("⑦", RELAIS, "relais vers le log"),
                              ("⑧", EXCLU, "mauvais destinataire n'est pas exclu"),
                              ("⑨", PERMIS, "reste permis"),
                              ("⑩", FAIT, "FAIT sans appel d'outil")):
            mod = BON.replace(cle, "«  »", 1)
            borne(n + " préalable : la construction a bien retiré « %s »" % cle[:28],
                  mod != BON and cle not in section(mod))
            c, l = rc([("imac-veille", mod)])
            borne(n + " sans « %s », REFUSE" % cle[:28],
                  c == 1 and any(motif in x for x in l), "exit %d — %s" % (c, l))

        # ── la SECTION, et pas le prompt entier ───────────────────────────────
        # le bloc déplacé APRÈS le prochain titre : les chaînes sont toutes là, mais
        # hors de la section où son lecteur cherche les compteurs.
        bloc = BON[BON.index("⛔ **OÙ LES"):BON.index("🔗 Liens : N")]
        deplace = BON.replace(bloc, "", 1).replace("## Étape 1\n", "## Étape 1\n" + bloc, 1)
        borne("⑪ préalable : le bloc a bien été DÉPLACÉ hors de la section",
              deplace != BON and DEST in deplace and DEST not in section(deplace),
              "dans la section : %s" % (DEST in section(deplace)))
        c, l = rc([("imac-veille", deplace)])
        borne("⑪ le bloc posé HORS de la section REFUSE — c'est dans la section que son "
              "lecteur cherche les compteurs", c == 1, "exit %d" % c)
        sans_titre = BON.replace(TITRE, "## DÉCOMPTE", 1)
        c, l = rc([("imac-veille", sans_titre)])
        borne("⑫ un prompt du prédicat SANS la section le DIT au lieu d'accuser cinq "
              "exigences", c == 1 and sum(1 for x in l if x.startswith("  ⛔")) == 1 and
              any("nulle part où vivre" in x for x in l), "%s" % l)

        # ── la fenêtre est STRUCTURELLE ───────────────────────────────────────
        # ⛔ l'insertion tombe LÀ OÙ LA FENÊTRE REGARDE — entre le titre et le bloc.
        #    Insérée AVANT le titre, elle serait invisible à toute fenêtre ancrée au
        #    titre, donc la borne ne pourrait pas échouer (défaut trouvé par S7).
        gonfle = BON.replace("(obligatoire, 20/10/2026)\n",
                             "(obligatoire, 20/10/2026)\n" + ("Commentaire. " * 400) + "\n", 1)
        borne("⑬ préalable : les 5 200 caractères sont bien DANS la section, après son titre",
              gonfle != BON and gonfle.count("Commentaire.") == 400
              and section(gonfle).count("Commentaire.") == 400,
              "dans la section : %d" % section(gonfle).count("Commentaire."))
        c, _ = rc([("imac-veille", gonfle)])
        borne("⑬ ACCEPTÉE : 5 200 caractères insérés DANS la section, entre son titre et "
              "le bloc, ne la font pas tomber — la fenêtre est STRUCTURELLE, pas un "
              "compte de caractères", c == 0, "exit %d" % c)
        borne("⑭ et `section()` s'arrête bien au prochain « ## »",
              "Étape 1" not in section(BON) and TITRE in section(BON)
              and len(section(BON)) < len(BON), "fin=%r" % section(BON)[-30:])

        # ── la seconde ligne, PRÉVENTIVE et dite telle ────────────────────────
        c, l = rc([("imac-veille", BON.replace(NOMS, "Noms :", 1))])
        borne("⑮ la seconde ligne absente REFUSE — PRÉVENTIF : les 7 prompts la portent",
              c == 1 and any("seconde ligne" in x for x in l), "exit %d" % c)

        # ── plusieurs prompts ─────────────────────────────────────────────────
        c, l = rc([("a", BON), ("b", BON.replace(DEST, "x", 1)), ("c", hors)])
        borne("⑯ trois prompts : le fautif seul est accusé, le hors-prédicat est compté",
              c == 1 and sum(1 for x in l if x.startswith("  ⛔")) == 1
              and "2 prompt(s) du prédicat · 1 hors prédicat" in l[-1], "%s" % l[-1])

        # ── le dépôt réel, par le VRAI verdict ────────────────────────────────
        c2, l2 = verdict(RACINE / "jobs_config.json")
        borne("⑰ le VRAI jobs_config.json est jugé, et les SEPT prompts sont du prédicat",
              "7 prompt(s) du prédicat · 0 hors prédicat" in l2[-1],
              l2[-1] if l2 else "(rien)")
        borne("⑱ `imac-veille` y est CONFORME (ordre du 27/12)",
              any("✓ imac-veille" in x for x in l2),
              "%s" % ([x for x in l2 if "imac" in x][:1],))

        # ── le sed du harnais, LU dans le harnais ─────────────────────────────
        h = (RACINE / "outils" / "scripts" / "non_regression.sh").read_text(
            encoding="utf-8", errors="replace")
        m = re.search(r"LU_CPT=\$\(sed -n '([^']*)'", h)
        borne("⑲ le harnais lit le dénominateur par un sed — et on le LIT ici au lieu de "
              "le recopier (15/10)", m is not None, "aucun sed LU_CPT dans non_regression.sh")
        if m:
            # ⚠️ nombres FABRIQUÉS : une borne qui dérive son attendu du lot accuserait
            #    un sed JUSTE (défaut du 18/12). La FORME, elle, est celle du print.
            ligne = FORMAT % (7, 13)
            lu = subprocess.run(["sed", "-n", m.group(1)], input=ligne,
                                capture_output=True, text=True).stdout.strip()
            borne("⑳ et ce sed, appliqué à la ligne RÉELLEMENT imprimée, rend le "
                  "DÉNOMINATEUR", lu == "13", "lu=%r sur %r" % (lu, ligne))

    print(FORMAT % (len(jouees) - len(ko), len(jouees)), end="")
    return 1 if ko else 0


if __name__ == "__main__":
    if "--autotest" in sys.argv:
        sys.exit(autotest())
    code, lignes = verdict(RACINE / "jobs_config.json")
    for x in lignes:
        print(x)
    sys.exit(code)
