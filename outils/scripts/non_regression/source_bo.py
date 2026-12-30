#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""source_bo.py — LE BULLETIN OFFICIEL EST-IL PRESCRIT, AVEC LES BORNES QUI LE RENDENT LISIBLE ?

🆕 30/12/2026 — PORTÉ SUR ORDRE, APRÈS UNE RECHERCHE QUI A TROUVÉ LA SOURCE QUI MANQUAIT.
L'instruction de campagne budgétaire de la DGCS — le document OPPOSABLE dans un dialogue de
gestion avec l'ARS — ne vit qu'au Bulletin officiel Santé - Protection sociale - Solidarités.

📊 MESURE, PAS SUPPOSITION : sur les 38 premières éditions de la veille SERAFIN-PH,
« campagne budgétaire », « DGCS/SD5B » et « DGCS » comme SOURCE rendent ZÉRO occurrence ; la
DGCS n'y figurait que comme acteur du tableau des rôles. Le prompt prescrivait TROIS hôtes —
handicap.gouv.fr, web.archive.org, www.cnsa.fr — et `bulletins-officiels.social.gouv.fr` y
était à 0 occurrence.

⛔ CE TÉMOIN EST PRÉVENTIF, ET C'EST DIT (règle du 26/10). Aucun fait n'a ici été défait : le
bloc vient d'être versé, et son verdict réel est vert au premier jour. Il garde qu'on ne le
retire pas, et surtout qu'on ne retire pas ses DEUX BORNES DE ROUTE — sans elles, un run
lirait « 1099 résultat(s) » comme un résultat de recherche, défaut que j'ai commis moi-même
le 30/12 avant de l'écrire dans le prompt.

⛔ ON EXIGE LE LITTÉRAL, PAS L'EFFET : prouver qu'un run lit vraiment le BO demanderait
`claude -p`, du réseau et un plafond déjà crevé trois créneaux de suite (104 · 106 · 105 %).
Même parti que le garde ② de l'assertion de tableau (18/10), `desarmement_git.py` (27/10),
`lettres_article5.py` (21/11), `faits_imac.py` (22/11), `delegation_interdite.py` (26/12) et
`compteurs_au_log.py` (27/12).

⛔ LES EXIGENCES SONT POSITIVES. On ne teste PAS l'absence de « /recherche » ni celle de
« 1099 » : le prompt, ce témoin et les consignations les écrivent tous les trois pour en
parler — un garde négatif se mordrait lui-même (défaut du 17/10 sur `run: new TextRun`).

⛔ LE PRÉDICAT EST STRUCTUREL, JAMAIS UNE LISTE D'IDS : « tout prompt qui parle de SERAFIN-PH
ET de son comité stratégique ». UN sur sept aujourd'hui, et la CONJONCTION est mesurée
nécessaire — `controle-livrables` porte « SERAFIN-PH » sans jamais parler du comité, donc un
prédicat sur le seul « SERAFIN-PH » accuserait un prompt conforme (borne ⑨, sabotage S2).
Les deux chaînes PRÉEXISTENT au bloc versé, donc le prédicat n'est pas satisfait par ce
qu'il garde (borne ⑫). Un id figé périmerait à la première suppression de job, ce qui a
bloqué TOUS les pushs les 15, 22 et 23/10.

⛔ LA FENÊTRE EST STRUCTURELLE, et elle est ancrée À L'HÔTE, pas à un titre : de la section
qui NOMME le BO jusqu'au prochain « ## ». Une fenêtre en dur est tombée le 17/11 sur deux
lignes de commentaire (categories_hook ㊽), et une borne d'insertion recopiée d'un témoin
dont la fenêtre part de l'octet 0 ne peut pas échouer ici (défaut du 27/12).

🟢 LE DISCRIMINANT QUI PORTE TOUT EST L'APPARIEMENT, PAS LA PRÉSENCE : chaque référence de
texte doit vivre avec SA date, entre sa propre désignation et la suivante. « les deux dates
sont quelque part dans la section » est satisfait par un prompt où elles sont ÉCHANGÉES,
c'est-à-dire par le défaut qu'on veut attraper (borne ⑮, sabotage S4).

Usage :
    source_bo.py              # verdict sur jobs_config.json → exit 0/1
    source_bo.py --autotest   # bornes figées, aucun réseau, aucun tiers
"""
import json, pathlib, re, sys

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
assert (RACINE / "jobs_config.json").exists(), (
    "RACINE mal calculée : %s — ce script vit dans outils/scripts/non_regression/, donc "
    "QUATRE parent. Le bug de tolerance_page_morte.py (23/10), coherence_skill.py (27/10), "
    "controle_integrite_livrables.py (11/11) et publication_appels.py (27/12)." % RACINE)

# ──8<── TRANCHE EXÉCUTÉE PAR LE TÉMOIN — ne rien recopier de ceci ailleurs ──8<──
HOTE   = "bulletins-officiels.social.gouv.fr"
SUJET  = "SERAFIN-PH"                              # prédicat, moitié 1
COMITE = re.compile(r"comit[ée] strat[ée]gique", re.I)   # prédicat, moitié 2
MUR    = ("MUR JS", "93", "search_api_fulltext")   # la route murée, et pourquoi
IGNORE = ("IDENTIQUE AU SHA256", "1099")           # le paramètre ignoré, et son piège
ROUTE  = "sort_by=field_ref_modification_date_value"
DECOUPE = ("APRÈS CHAQUE DATE", "VIDES")           # le défaut mesuré le 30/12, et son signe
ETAT   = ("AUCUNE INSTRUCTION DE CAMPAGNE BUDGÉTAIRE 2027", "144")
# les deux textes en vigueur, chacun apparié à SA date — l'ordre est celui du prompt
REFS   = (("DFO/2026/80", "16 juin 2026"), ("DFO/2026/163", "12 novembre 2026"))


def section(prompt):
    """La section qui NOMME le BO : du titre « ## » qui la précède au titre suivant.

    ⛔ STRUCTURELLE, jamais un nombre de caractères, et ancrée à l'HÔTE : le bloc vit dans
    l'étape des sources, dont le libellé peut changer sans que l'invariant change."""
    i = prompt.find(HOTE)
    if i < 0:
        return ""
    a = prompt.rfind("\n## ", 0, i)
    a = 0 if a < 0 else a + 1
    b = prompt.find("\n## ", i)
    return prompt[a:] if b < 0 else prompt[a:b]


def concerne(prompt):
    """Le prédicat, en ET : ce prompt suit-il SERAFIN-PH ET son comité stratégique ?"""
    return SUJET in prompt and COMITE.search(prompt) is not None


def apparie(s):
    """Chaque référence porte-t-elle SA date, entre sa désignation et la SUIVANTE ?

    → liste des références mal appariées. C'est le discriminant : la seule présence des
    deux dates est satisfaite par un prompt où elles sont échangées."""
    mal = []
    for n, (ref, date) in enumerate(REFS):
        i = s.find(ref)
        if i < 0:
            mal.append("%s n'est pas nommée" % ref)
            continue
        j = len(s)
        for autre, _ in REFS[n + 1:]:
            k = s.find(autre, i + len(ref))
            if k >= 0:
                j = min(j, k)
        if date not in s[i:j]:
            mal.append("%s n'est pas appariée à « %s » entre sa désignation et la suivante"
                       % (ref, date))
    return mal


def ecarts(prompt):
    """Les exigences non satisfaites par un prompt DU PRÉDICAT. Liste de libellés.

    ⛔ Toutes sont cherchées DANS LA SECTION : un bloc éclaté sur deux sections serait lu
    hors contexte par celui qui y cherche la route."""
    s = section(prompt)
    manque = []
    if not s:
        manque.append("le Bulletin officiel (%s) n'est pas prescrit — or l'instruction de "
                      "campagne budgétaire de la DGCS ne vit QUE là, et c'est le document "
                      "opposable dans un dialogue de gestion avec l'ARS" % HOTE)
        return manque
    if not all(x in s for x in MUR):
        manque.append("le mur JS de /recherche n'est pas dit (%s) : un « 0 résultat » lu "
                      "sur une page non lue serait pris pour une absence"
                      % " · ".join(MUR))
    if not all(x in s for x in IGNORE):
        manque.append("le paramètre ignoré n'est pas dit (%s) : sans cette borne, « 1099 "
                      "résultat(s) » se lit comme un résultat de recherche — défaut commis "
                      "le 30/12/2026 avant d'être écrit au prompt" % " · ".join(IGNORE))
    if ROUTE not in s:
        manque.append("la route qui marche n'est pas nommée (« %s ») : il reste l'interdit "
                      "sans la voie" % ROUTE)
    if not all(x in s for x in DECOUPE):
        manque.append("la règle de découpage n'est pas dite (%s) : un découpage posé avant "
                      "le NOR rend des titres VIDES, donc zéro appariement sur un corpus "
                      "vide — un vert sur rien" % " · ".join(DECOUPE))
    if not all(x in s for x in ETAT):
        manque.append("l'état daté n'est pas versé (%s) : sans énumération, l'absence "
                      "d'instruction 2027 serait devinée" % " · ".join(ETAT))
    manque.extend(apparie(s))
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
            lignes.append("  ✓ %s : BO prescrit, mur JS dit, paramètre ignoré dit, route "
                          "nommée, découpage dit, état daté, références appariées" % j["id"])
    if vus == 0:
        lignes.append("  ○ AUCUN prompt ne suit « %s » ET son comité stratégique — rien "
                      "n'est vérifié, et c'est DIT (un vert muet serait un garde satisfait "
                      "par l'absence)" % SUJET)
    lignes.append("SOURCE BULLETIN OFFICIEL : %d prompt(s) du prédicat · %d hors prédicat · "
                  "%d écart(s)" % (vus, hors, ko))
    return (1 if ko else 0), lignes
# ──8<── FIN DE LA TRANCHE ──8<──


# ════════════════════════════════════════════════════════════════════════════
#  TÉMOIN — prompts FABRIQUÉS, aucun réseau, aucun tiers, aucune propriété vivante
#  dans le verdict des bornes (leçon du 17/11). Le dépôt réel est jugé par le SECOND
#  appel du harnais, sur le verdict.
# ════════════════════════════════════════════════════════════════════════════
BLOC = (
    "## Étape 2 — Récupérer les sources\n"
    "1. WebFetch → la page de la dernière réunion connue.\n"
    "4. BULLETIN OFFICIEL — l'instruction de campagne budgétaire de la DGCS ne vit QUE là.\n"
    "   ⛔ .../recherche?search_api_fulltext=... est un MUR JS : 93 caractères utiles.\n"
    "   ⛔ sur la LISTE, search_api_fulltext est IGNORÉ : page IDENTIQUE AU SHA256 à la\n"
    "      page non filtrée, et « 1099 résultat(s) ». NE LIS JAMAIS CE NOMBRE.\n"
    "   🟢 https://bulletins-officiels.social.gouv.fr/bo-sante-protection-sociale-"
    "solidarites?sort_by=field_ref_modification_date_value&sort_order=DESC&page=0\n"
    "      ⚠️ DÉCOUPE APRÈS CHAQUE DATE, jamais avant le NOR — sinon titres VIDES.\n"
    "   ⚠️ ÉTAT AU 30/12/2026 :\n"
    "      - instruction n° DGCS/SD5B/DSS/SD1A/CNSA/DFO/2026/80 du 16 juin 2026 ;\n"
    "      - circulaire n° DGCS/SD5B/DSS/SD1A/CNSA/DFO/2026/163 du 12 novembre 2026 ;\n"
    "      - IL N'EXISTE AUCUNE INSTRUCTION DE CAMPAGNE BUDGÉTAIRE 2027 : 144 textes\n"
    "        publiés du 09/11 au 29/12/2026 ont été énumérés.\n")

BON = ("Tu suis la réforme SERAFIN-PH.\n\n"
       "## Étape 1 bis — chercher le comité stratégique le plus récent\n"
       "WebSearch sur « comité stratégique SERAFIN-PH ».\n\n"
       + BLOC +
       "\n## Étape 3 — Générer le fichier Word\nFais le document.\n")

# ⛔ UNE SEULE constante pour la ligne de compte : le print du témoin et la borne du sed
#    doivent parler de la MÊME forme, sinon la borne teste autre chose que ce qui est lu.
FORMAT = ("  %d/%d bornes de la source Bulletin officiel — le BO est prescrit, avec les "
          "bornes qui le rendent lisible\n")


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
            if callable(detail):            # 🔴 sans ceci, le detail imprimait sa propre
                try:                        #    repr de lambda — un message qui ne nomme
                    detail = detail()       #    pas le défaut (dit par le sabotage, 30/12)
                except Exception as e:
                    detail = "%s: %s" % (type(e).__name__, e)
            d = "" if not detail else " — %s" % (detail,)   # coercition : un detail non
            print("  ✗ %s%s" % (nom, d))                    # textuel ferait PLANTER le lot

    with tempfile.TemporaryDirectory(prefix="sbo_") as d:
        tmp = pathlib.Path(d)
        rc = lambda prompts: verdict(cfg(tmp, prompts))

        # ── le prédicat ───────────────────────────────────────────────────────
        borne("① un prompt conforme ne produit AUCUN écart", lambda: ecarts(BON) == [],
              lambda: ecarts(BON))
        borne("② le prédicat retient le prompt conforme", concerne(BON))
        hors = "Tu suis le marché des tout-en-un. Aucun rapport.\n"
        borne("③ ACCEPTÉE — un prompt HORS prédicat n'est pas accusé",
              lambda: not concerne(hors) and rc([("imac-veille", hors)])[0] == 0)
        # la conjonction : SERAFIN-PH sans comité, c'est controle-livrables, un cas RÉEL
        sans = "Tu relis les livrables, dont la veille SERAFIN-PH de la semaine.\n"
        borne("④ ACCEPTÉE — la CONJONCTION est nécessaire : SERAFIN-PH sans « comité "
              "stratégique » n'est pas accusé (cas réel de controle-livrables)",
              lambda: not concerne(sans))
        borne("⑤ ACCEPTÉE — le prédicat n'est pas satisfait par le bloc qu'il garde : le "
              "bloc versé ne porte NI « SERAFIN-PH » NI « comité stratégique »",
              lambda: not concerne(BLOC))

        # ── les cinq exigences, chacune retirée séparément ────────────────────
        for nom, cible in (("⑥ l'hôte", HOTE),
                           ("⑦ le mur JS", "MUR JS"),
                           ("⑧ le paramètre ignoré", "IDENTIQUE AU SHA256"),
                           ("⑨ la route qui marche", ROUTE),
                           ("⑩ la règle de découpage", "APRÈS CHAQUE DATE"),
                           ("⑪ l'état daté", "144")):
            mutant = BON.replace(cible, "x" * len(cible))
            borne("%s retiré(e) fait échouer" % nom,
                  (lambda m=mutant: ecarts(m) != [] or not concerne(m)),
                  "retrait de %r sans effet" % cible)

        # ── l'appariement, le discriminant ────────────────────────────────────
        echange = BON.replace("/2026/80 du 16 juin 2026", "/2026/80 du 12 novembre 2026") \
                     .replace("/2026/163 du 12 novembre 2026", "/2026/163 du 16 juin 2026")
        borne("⑫ le sabotage de l'appariement a bien MODIFIÉ le prompt (un sabotage qui "
              "n'a pas tourné ressemble à une borne qui ne mord pas, 26/10)",
              echange != BON)
        borne("⑬ les deux dates ÉCHANGÉES font échouer, alors que les deux chaînes sont "
              "toujours là — c'est l'appariement, pas la présence",
              lambda: ecarts(echange) != [],
              lambda: "écarts=%r" % (ecarts(echange),))
        inter = BON.replace("/2026/80 du 16 juin 2026",
                            "/2026/80, texte opposable publié au BO, du 16 juin 2026")
        borne("⑭ ACCEPTÉE — de la prose INTERCALAIRE entre une référence et sa date ne "
              "fait pas tomber l'appariement", lambda: ecarts(inter) == [],
              lambda: ecarts(inter))

        # ── la fenêtre, structurelle ──────────────────────────────────────────
        ailleurs = ("Tu suis SERAFIN-PH et son comité stratégique.\n\n"
                    "## Annexe\nVoir %s pour mémoire.\n" % HOTE)
        borne("⑮ l'hôte nommé SEUL ne suffit pas : les deux bornes de route sont exigées "
              "avec lui (ce n'est PAS la fenêtre — c'est ⑯ qui la teste)",
              lambda: ecarts(ailleurs) != [])
        coupe = BON.replace("   ⚠️ ÉTAT AU 30/12/2026 :", "## Autre titre\n⚠️ ÉTAT AU 30/12/2026 :")
        borne("⑯ un « ## » inséré AU MILIEU du bloc le coupe et FAIT ÉCHOUER : la fenêtre "
              "mord vraiment", lambda: coupe != BON and ecarts(coupe) != [],
              lambda: "coupe==BON" if coupe == BON else "écarts=%r" % (ecarts(coupe),))

        # ── le verdict, de bout en bout ───────────────────────────────────────
        borne("⑰ le VRAI verdict sur une config fabriquée CONFORME sort en 0",
              lambda: rc([("serafin-ph-veille", BON), ("imac-veille", hors)])[0] == 0)
        borne("⑱ ACCEPTÉE — une config sans aucun prompt du prédicat le DIT au lieu de "
              "rendre un vert muet",
              lambda: any("AUCUN prompt" in l for l in rc([("imac-veille", hors)])[1]))
        borne("⑲ le verdict NOMME le prompt fautif, il ne compte pas que des lignes",
              lambda: any("⛔ serafin-ph-veille :" in l
                          for l in rc([("serafin-ph-veille", ailleurs)])[1]))

        borne("㉒ DÉCISIVE — un id FABRIQUÉ, absent du dépôt, est jugé comme les autres : "
              "c'est elle, et elle seule, qui interdit de revenir à une liste d'ids",
              lambda: (lambda r: r[0] == 1 and any("⛔ veille-fabriquee-2099 :" in l
                                                   for l in r[1]))
                      (rc([("veille-fabriquee-2099", ailleurs)])))

        # ── le sed du harnais, LU dans le harnais ─────────────────────────────
        h = (RACINE / "outils" / "scripts" / "non_regression.sh").read_text(
            encoding="utf-8", errors="replace")
        m = re.search(r"LU_SBO=\$\(sed -n '([^']*)'", h)
        borne("⑳ le harnais lit le dénominateur par un sed — et on le LIT ici au lieu de "
              "le recopier (15/10)", m is not None, "aucun sed LU_SBO dans non_regression.sh")
        if m:
            # ⚠️ nombres FABRIQUÉS : une borne qui dérive son attendu du lot accuserait un
            #    sed JUSTE (défaut du 18/12). La FORME, elle, est celle du print.
            ligne = FORMAT % (7, 13)
            lu = subprocess.run(["sed", "-n", m.group(1)], input=ligne,
                                capture_output=True, text=True).stdout.strip()
            borne("㉑ et ce sed, appliqué à la ligne RÉELLEMENT imprimée, rend le "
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
