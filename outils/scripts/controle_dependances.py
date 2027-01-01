#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LA DÉCLARATION DE DÉPENDANCES DE `package.json` TIENT-ELLE ?  (18/12/2026)

🟢 01/01/2027 — LA RACINE NPM A QUITTÉ `en_cours/` POUR LA RACINE DU DÉPÔT. Ce dossier avait
   DEUX rôles — atelier jetable ET racine npm des sept jobs — donc un ordre « nettoie
   en_cours/ » exécuté à la lettre cassait six jobs. Les trois constantes ci-dessous ont
   suivi ; la logique du contrôle est INCHANGÉE. Voir `en_cours/README.md`.

POURQUOI CE CONTRÔLE EXISTE. `package.json` — alors `en_cours/package.json`, déplacé le
01/01/2027 — est SUIVI par git, il a été modifié le
15/12/2026 à 08:10:31 (`docx` ^9.15.3 → ^9.16.2) et il est resté trois jours non commité sans
que rien ne le dise : il n'appartenait à AUCUNE catégorie du hook, donc un push qui ne touchait
que lui ne déclenchait RIEN. Même classe que `CLAUDE.md` sans catégorie (27/10), `rattrapage_
jobs.sh` (06/11), le répertoire `non_regression/` entier (11/11) et les 451 livrables (12/11).

⛔ CE QUI N'ÉTAIT **PAS** LE DÉFAUT, ET IL FAUT LE DIRE : `^9.15.3` **couvre** 9.16.2 (caret =
   `>=9.15.3 <10.0.0`), donc la déclaration n'a JAMAIS été incohérente avec le disque. J'avais
   écrit l'inverse le 18/12 — « le dépôt publiait une dépendance que son package.json ne
   déclarait pas » — et c'était faux, non mesuré. Le défaut est le CÂBLAGE, pas le contenu.

⛔ ET LA CAUSE DE LA MONTÉE N'EST PAS IMPUTABLE : l'horodatage tombe 7 min après le créneau
   `neuropsychologie-lecon` du mardi 08:03, mais son log porte ZÉRO occurrence de « npm » — un
   log de `run_job.sh` ne consigne pas les appels d'outils, même angle mort que « ce que le log
   ne porte pas » des mesures de coût. Une coïncidence d'heure n'est pas une imputation.

CE QU'IL VÉRIFIE, ET LA PORTÉE DE CHAQUE MOTIF EST MESURÉE, PAS SUPPOSÉE :

 ① `package.json` PARSE et porte un `dependencies` qui est un objet.  ⛔ BLOQUANT dès le
   premier jour, et cela déroge en apparence à la règle du 14/10 : ce motif ne juge AUCUN
   contenu, il juge si le fichier est UTILISABLE — même famille que le bloc `0 nonies`
   (26/10), `corps_tronque.py` (04/11) et `controle_integrite_livrables.py` (11/11). Mesuré :
   SIX des SEPT prompts AFFIRMENT que `docx` est installée comme un fait (seul `muse-veille`
   dit de vérifier avant d'installer) — ils disaient « dans en_cours/node_modules » jusqu'au
   01/01/2027, ils disent « dans node_modules/ à la racine du dépôt » depuis —, donc un
   `package.json` cassé tue six jobs en headless, sous plafond, sans diagnostic.

 ② Tout module appelé par un `require()` D'UN PROMPT est DÉCLARÉ.  ⛔ BLOQUANT. Un
   `require('X')` dans un prompt EST une dépendance : zéro faux positif par construction,
   aucun vocabulaire à inventer. Mesuré le 18/12 : `docx` dans 4 prompts, 0 écart.
   ⚠️ CE QUE CE MOTIF NE VOIT PAS, ET C'EST MESURÉ, PAS UNE PRUDENCE : `pptxgenjs` et
   `pdf-parse` ne sont nommés qu'en PROSE (« pptxgenjs et docx sont installés dans
   node_modules/ à la racine du dépôt », « Pour pdf-parse, utiliser la version 1.1.1 »),
   donc les retirer
   de `dependencies` ne serait PAS attrapé. Un recensement en prose a été essayé puis
   ABANDONNÉ SUR MESURE : dans une fenêtre de 140 caractères autour de `node_modules`, un
   motif de nom de paquet npm rend `docx` et `pptxgenjs` mais AUSSI 13 non-modules — « ans »,
   « cris », « note », « page », « rubrique », « tape », « utilisant », « que », « fait »,
   « jetable », « existe », « verifie », « contr » — et `pdf-parse` n'est dans AUCUNE de ces
   fenêtres. Treize fausses accusations pour deux gains : le recensement sain est `require()`.

 ③ Si `node_modules` existe, la version INSTALLÉE satisfait la plage DÉCLARÉE.  ⛔ BLOQUANT
   sur un vrai écart. ⛔ ET IL DIT CE QU'IL NE PEUT PAS VOIR : `node_modules` absent →
   « non vérifiable », JAMAIS un vert ; une plage non interprétée → « non interprétée »,
   jamais devinée. Un garde satisfait par un état cassé est le défaut qui revient le plus
   ici ($SEMENCE non vide, les deux photos vides, le ✅ sur un mur, c9 d'audit_vault).

 ④ `package-lock.json` est GITIGNORÉ (`.gitignore:18`), donc le verrou n'est jamais publié :
   un clone neuf résout `^9.16.2` vers ce que npm sert ce jour-là. ⓘ NON BLOQUANT — c'est
   une information sur la portée, pas un défaut du dépôt.

⛔ AUCUN RÉSEAU, AUCUN TIERS, AUCUNE DATE : ce contrôle ne peut pas périmer sur la panne d'un
   site, contrairement aux témoins qui ont bloqué TOUS les pushs les 15, 22 et 23/10, le 04/11
   et le 22/11.

Usage :  controle_dependances.py            → verdict sur le dépôt
         controle_dependances.py --autotest → ses propres bornes (voir le témoin figé)
Sortie  :  exit 0 = propre · exit 1 = bloquant
"""
import json
import pathlib
import re
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent
# ⚠️ TROIS parent : ce script vit dans outils/scripts/. Deux donneraient outils/, où
# `jobs_config.json` n'existe pas — et le verdict imprimerait « 0 écart » sur un périmètre
# JAMAIS REGARDÉ. Défaut mesuré quatre fois dans ce dépôt : tolerance_page_morte.py (23/10),
# coherence_skill.py (27/10), controle_integrite_livrables.py (11/11), rendement_run.py (21/11).
assert (RACINE / "jobs_config.json").exists(), (
    "RACINE ne pointe pas sur la racine du dépôt : %s" % RACINE)

# 🟢 01/01/2027 — À LA RACINE DU DÉPÔT, plus dans `en_cours/` : ce dossier est redevenu un
#    atelier purement jetable. ⛔ Et un script d'`en_cours/` voit quand même les modules,
#    c'est MESURÉ : Node remonte les `node_modules` parents, donc `require("docx")` depuis
#    `en_cours/gen.js` résout vers `<racine>/node_modules/docx` — AUCUN des sept prompts
#    n'a eu à réécrire sa résolution de modules.
PAQUET = pathlib.Path("package.json")
VERROU = pathlib.Path("package-lock.json")
MODULES = pathlib.Path("node_modules")

# ──8<── TRANCHE EXTRAITE telle quelle par non_regression/dependances_prompts.py ──8<──
# Modules standard de Node : un `require('fs')` n'est pas une dépendance npm.
STD = {"fs", "path", "os", "child_process", "crypto", "util", "zlib", "http", "https",
       "url", "assert", "stream", "events", "buffer", "process", "readline", "worker_threads"}

# Un require() de prompt : on ne retient PAS les chemins relatifs (`./gen`), qui ne sont pas
# des paquets. Le groupe refuse un premier caractère `.` ou `/`.
R_REQUIRE = re.compile(r"""require\(\s*['"]([^'"./][^'"]*)['"]\s*\)""")


def modules_requis(prompt):
    """Les paquets npm qu'un prompt appelle par require(). Recensement SAIN : un require('X')
    EST une dépendance, donc zéro faux positif par construction. Un sous-chemin (`docx/x`) est
    ramené à son paquet ; un paquet d'organisation (`@a/b`) garde ses deux segments."""
    out = set()
    for m in R_REQUIRE.findall(prompt):
        seg = m.split("/")
        nom = "/".join(seg[:2]) if m.startswith("@") else seg[0]
        if nom and nom not in STD:
            out.add(nom)
    return out


def satisfait(plage, version):
    """La version satisfait-elle la plage ? True / False / None = PLAGE NON INTERPRÉTÉE.
    ⛔ On rend None plutôt que de deviner : une plage mal comprise rendrait un verdict faux,
    et le dépôt préfère dire « je n'ai pas su lire » (règle du 12/10 : une mention absente est
    indiscernable d'une mention non lue). Formes couvertes : ^ ~ exacte * x."""
    if plage is None or version is None:
        return None
    p, v = plage.strip(), version.strip()
    if p in ("*", "x", "X", ""):
        return True
    # ⛔ UNE PRÉVERSION N'EST PAS INTERPRÉTÉE : npm ne satisfait `1.2.3-beta` par aucune plage
    #    ordinaire, et la règle exacte est subtile — on DIT « non interprétée » plutôt que de
    #    la traiter comme `1.2.3`, ce qui rendrait un verdict faux. Les métadonnées `+build`
    #    sont ignorées par semver, elles ne gênent pas.
    # ⛔ ET C'EST LE SEUL MÉCANISME, À DESSEIN : mon premier jet resserrait AUSSI les deux
    #    regex ci-dessous à `(?:[+].*)?`, ce qui rejetait déjà les préversions — deux
    #    mécanismes se couvraient, le sabotage S6 ne mordait pas et la borne ⑨ ne POUVAIT PAS
    #    échouer (26/10). Les regex sont tolérantes, cette ligne décide seule.
    if "-" in p.split("+")[0] or "-" in v.split("+")[0]:
        return None
    num = r"(\d+)\.(\d+)\.(\d+)"
    mv = re.fullmatch(num + r"(?:[-+].*)?", v)
    if not mv:
        return None
    V = tuple(int(x) for x in mv.groups()[:3])
    mp = re.fullmatch(r"([\^~]?)" + num + r"(?:[-+].*)?", p)
    if not mp:
        return None
    op = mp.group(1)
    P = tuple(int(x) for x in mp.groups()[1:4])
    if op == "":
        return V == P
    if V < P:
        return False
    if op == "~":
        # ~X.Y.Z : >=X.Y.Z <X.(Y+1).0
        return V < (P[0], P[1] + 1, 0)
    # ^X.Y.Z : npm plafonne au premier segment NON NUL — ^0.2.3 → <0.3.0, ^0.0.3 → <0.0.4
    if P[0] != 0:
        return V < (P[0] + 1, 0, 0)
    if P[1] != 0:
        return V < (0, P[1] + 1, 0)
    return V < (0, 0, P[2] + 1)
# ──8<── FIN DE LA TRANCHE EXTRAITE ──8<──


def verdict(racine=None):
    r = pathlib.Path(racine) if racine else RACINE
    pb = []
    print("DÉPENDANCES DE package.json — déclaration, prompts, disque")

    # ① le fichier parse et porte un dependencies
    f = r / PAQUET
    if not f.exists():
        print("  ⛔ ABSENT : %s — six des sept prompts affirment que docx y est déclarée" % PAQUET)
        print("VERDICT : 1 problème(s) bloquant(s)")
        return 1
    try:
        pkg = json.loads(f.read_text(encoding="utf-8"))
    except Exception as e:
        print("  ⛔ NE PARSE PAS : %s — %s : %s" % (PAQUET, type(e).__name__, e))
        print("     Un package.json cassé tue SIX jobs en headless, sous plafond, sans diagnostic.")
        print("VERDICT : 1 problème(s) bloquant(s)")
        return 1
    deps = pkg.get("dependencies")
    if not isinstance(deps, dict):
        print("  ⛔ PAS DE dependencies : %r — six prompts l'affirment pourtant installée" % (deps,))
        print("VERDICT : 1 problème(s) bloquant(s)")
        return 1
    print("  ⓘ déclarées : %s" % ", ".join("%s %s" % (k, v) for k, v in sorted(deps.items())))

    # ② tout require() d'un prompt est déclaré
    cfg = json.loads((r / "jobs_config.json").read_text(encoding="utf-8"))
    par_job, requis = {}, set()
    for j in cfg.get("jobs", []):
        mods = modules_requis(j.get("prompt", ""))
        if mods:
            par_job[j["id"]] = sorted(mods)
        requis |= mods
    manquants = sorted(requis - set(deps))
    print("  ⓘ require() des prompts : %d module(s) dans %d prompt(s) — %s"
          % (len(requis), len(par_job), ", ".join(sorted(requis)) or "aucun"))
    for m in manquants:
        qui = sorted(k for k, v in par_job.items() if m in v)
        print("  ⛔ REQUIS NON DÉCLARÉ : « %s » appelé par %d prompt(s) (%s) et absent de "
              "dependencies" % (m, len(qui), ", ".join(qui)))
        pb.append(m)
    hors = sorted(set(deps) - requis)
    if hors:
        print("  ⓘ déclarées hors de portée de ② (nommées en PROSE seulement, un recensement "
              "en prose accuse 13 non-modules) : %s" % ", ".join(hors))

    # ③ le disque satisfait-il la déclaration ?
    nm = r / MODULES
    if not nm.is_dir():
        print("  ⓘ node_modules ABSENT : concordance disque NON VÉRIFIABLE (et ce n'est pas "
              "un vert — gitignoré, un clone neuf n'en a pas)")
    else:
        lus = 0
        for nom, plage in sorted(deps.items()):
            pj = nm / nom / "package.json"
            if not pj.exists():
                print("  ⛔ DÉCLARÉE MAIS PAS INSTALLÉE : « %s » — six prompts l'affirment "
                      "installée" % nom)
                pb.append(nom)
                continue
            try:
                inst = json.loads(pj.read_text(encoding="utf-8")).get("version")
            except Exception:
                inst = None
            s = satisfait(plage, inst)
            lus += 1
            if s is None:
                print("  ⓘ « %s » : plage « %s » NON INTERPRÉTÉE face à %s — non vérifiable, "
                      "jamais devinée" % (nom, plage, inst))
            elif s is False:
                print("  ⛔ INSTALLÉE HORS PLAGE : « %s » déclarée « %s », installée %s"
                      % (nom, plage, inst))
                pb.append(nom)
            else:
                print("  ✓ « %s » : déclarée « %s » · installée %s" % (nom, plage, inst))
        print("  ⓘ concordance disque : %d/%d déclaration(s) confrontée(s)" % (lus, len(deps)))

    # ④ le verrou n'est pas publié — information, pas un défaut
    if (r / VERROU).exists():
        print("  ⓘ package-lock.json présent mais GITIGNORÉ : le verrou n'est jamais publié, "
              "un clone neuf résout la plage vers ce que npm sert ce jour-là")

    print("VERDICT : %d problème(s) bloquant(s)" % len(pb))
    return 1 if pb else 0


def autotest():
    ko = []
    def b(nom, cond):
        if not cond:
            ko.append(nom)
    b("caret majeur", satisfait("^9.15.3", "9.16.2") is True)
    b("caret borne haute", satisfait("^9.15.3", "10.0.0") is False)
    b("caret sous le plancher", satisfait("^9.15.3", "9.15.2") is False)
    b("caret zero mineur", satisfait("^0.2.3", "0.2.9") is True and
                           satisfait("^0.2.3", "0.3.0") is False)
    b("tilde", satisfait("~1.2.3", "1.2.9") is True and satisfait("~1.2.3", "1.3.0") is False)
    b("exacte", satisfait("1.1.1", "1.1.1") is True and satisfait("1.1.1", "1.1.2") is False)
    b("plage non lue", satisfait(">=1.0.0 <2", "1.5.0") is None)
    b("preversion non lue", satisfait("^1.0.0", "1.2.3-beta.1") is None and
                            satisfait("^1.0.0-rc", "1.2.3") is None)
    b("metadonnee build ignoree", satisfait("^1.0.0", "1.2.3+build7") is True)
    b("require standard ecarte", modules_requis("require('fs')") == set())
    b("require relatif ecarte", modules_requis("require('./gen')") == set())
    b("require paquet", modules_requis("require('docx')") == {"docx"})
    print("  %d/%d bornes de controle_dependances" % (12 - len(ko), 12))
    for k in ko:
        print("  ✗ %s" % k)
    return 1 if ko else 0


if __name__ == "__main__":
    sys.exit(autotest() if "--autotest" in sys.argv else verdict())
