#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TÉMOIN FIGÉ DE `controle_dependances.py`  (18/12/2026)

La déclaration de dépendances de `package.json` est-elle gardée, et le fichier est-il
DÉCLENCHÉ par le hook ? Il est SUIVI par git, il a changé le 15/12 à 08:10:31, il est resté
trois jours non commité, et il n'appartenait à AUCUNE catégorie : un push qui ne touchait que
lui ne déclenchait RIEN. Même classe que CLAUDE.md (27/10), rattrapage_jobs.sh (06/11), le
répertoire non_regression/ entier (11/11) et les 451 livrables (12/11).

⛔ AUCUN RÉSEAU, AUCUN TIERS, AUCUNE DATE, AUCUN FICHIER VIVANT DANS LE VERDICT DES BORNES :
   l'arborescence est FABRIQUÉE en tempfile (leçon du 22/10), donc ce lot ne peut périmer ni
   sur la panne d'un site ni sur la correction d'un livrable — ce qui a bloqué TOUS les pushs
   les 15, 22 et 23/10, le 04/11 et le 22/11.

⛔ RIEN N'EST RECOPIÉ : la tranche `──8<──` du contrôle est EXTRAITE et exécutée, le `sed` du
   harnais est LU dans non_regression.sh, les catégories sont LUES dans le hook (règle du
   15/10 : un test qui teste une COPIE de la logique ne garde rien).

⛔ AUCUN `assert` NE JUGE : un plantage n'imprime aucun `✗`, donc ni le détail ni le compte ne
   se verraient mordre (05/11, 12/11). Toute borne qui lève est une borne qui ÉCHOUE.

HUIT BORNES DOIVENT ÊTRE ACCEPTÉES, et chacune interdit un élargissement :
  ② `^9.15.3` COUVRE 9.16.2 — c'est la borne qui dit que l'état du 15/12 n'était PAS une
     incohérence, contrairement à ce que j'avais écrit le 18/12 ; sans elle, rien n'empêche de
     « corriger » demain une déclaration qui n'a jamais été fausse.
  ⑧ une plage non interprétée rend None, jamais un verdict deviné.
  ⑨ une PRÉVERSION rend None — npm ne la satisfait par aucune plage ordinaire.
  ⑩ `+build` est ignoré par semver : il ne doit PAS faire taire le contrôle.
  ⑪ `require('fs')` n'est pas une dépendance npm.
  ⑫ `require('./gen')` non plus.
  ⑱ `node_modules` ABSENT ne refuse PAS — mais il le DIT : un clone neuf n'en a pas, et un
     garde satisfait par un état cassé est le défaut qui revient le plus ici.
  ㉒ la catégorie du hook est ANCRÉE : elle ne doit attraper ni les `en_cours/*.js` jetables,
     ni les DEUX `package.json` SUIVIS de `livrables/projets/appli-ia/` (01/01/2027).
"""
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import contextlib

NR = pathlib.Path(__file__).resolve().parent
SCRIPTS = NR.parent
RACINE = SCRIPTS.parent.parent
# ⚠️ QUATRE parent depuis ce fichier : non_regression/ → scripts/ → outils/ → racine. Trois
# donneraient outils/, périmètre JAMAIS REGARDÉ (bug payé le 23/10, le 27/10 et le 11/11).
CTRL = SCRIPTS / "controle_dependances.py"
NR_SH = SCRIPTS / "non_regression.sh"
HOOK = SCRIPTS / "hooks" / "pre-push"

ko = []
jouees = []


def borne(nom, fn):
    jouees.append(nom)
    try:
        if not fn():
            ko.append(nom)
    except Exception as e:
        ko.append("%s [%s: %s]" % (nom, type(e).__name__, e))


# ── La tranche du contrôle, EXTRAITE et exécutée (jamais recopiée) ──────────────────────
SRC = CTRL.read_text(encoding="utf-8") if CTRL.exists() else ""
_m = re.search(r"# ──8<── TRANCHE EXTRAITE.*?\n(.*?)# ──8<── FIN DE LA TRANCHE EXTRAITE",
               SRC, re.S)
G = {"re": re}
if _m:
    try:
        exec(compile(_m.group(1), str(CTRL), "exec"), G)
    except Exception as e:  # pragma: no cover — dit, jamais tu
        G["_erreur"] = "%s: %s" % (type(e).__name__, e)
satisfait = G.get("satisfait")
modules_requis = G.get("modules_requis")

borne("① la tranche du contrôle est EXTRAITE et exécutable",
      lambda: _m is not None and callable(satisfait) and callable(modules_requis)
      and "_erreur" not in G)

# ── semver : ce que la plage couvre, et ce qu'elle ne couvre pas ───────────────────────
borne("② ACCEPTÉE : ^9.15.3 COUVRE 9.16.2 — l'état du 15/12 n'était PAS une incohérence",
      lambda: satisfait("^9.15.3", "9.16.2") is True)
borne("③ ^9.15.3 ne couvre PAS 10.0.0 (borne haute du caret)",
      lambda: satisfait("^9.15.3", "10.0.0") is False)
borne("④ ^9.15.3 ne couvre PAS 9.15.2 (sous le plancher)",
      lambda: satisfait("^9.15.3", "9.15.2") is False)
borne("⑤ caret à majeur ZÉRO : ^0.2.3 couvre 0.2.9, pas 0.3.0",
      lambda: satisfait("^0.2.3", "0.2.9") is True and satisfait("^0.2.3", "0.3.0") is False)
borne("⑥ caret à 0.0.z : ^0.0.3 couvre 0.0.3, pas 0.0.4",
      lambda: satisfait("^0.0.3", "0.0.3") is True and satisfait("^0.0.3", "0.0.4") is False)
borne("⑦ tilde : ~1.2.3 couvre 1.2.9, pas 1.3.0",
      lambda: satisfait("~1.2.3", "1.2.9") is True and satisfait("~1.2.3", "1.3.0") is False)
borne("⑧ ACCEPTÉE : une plage non interprétée rend None, jamais un verdict deviné",
      lambda: satisfait(">=1.0.0 <2", "1.5.0") is None and satisfait("latest", "1.0.0") is None)
borne("⑨ ACCEPTÉE : une PRÉVERSION rend None des deux côtés",
      lambda: satisfait("^1.0.0", "1.2.3-beta.1") is None
      and satisfait("^1.0.0-rc.1", "1.2.3") is None)
borne("⑩ ACCEPTÉE : +build est ignoré par semver, il ne fait PAS taire le contrôle",
      lambda: satisfait("^1.0.0", "1.2.3+build7") is True)
borne("⑪ ACCEPTÉE : require('fs') n'est pas une dépendance npm",
      lambda: modules_requis("const fs = require('fs'); require('path')") == set())
borne("⑫ ACCEPTÉE : require('./gen') n'est pas un paquet",
      lambda: modules_requis("require('./gen'); require('../x')") == set())
borne("⑬ un sous-chemin est ramené à son paquet",
      lambda: modules_requis("require('docx/build/x')") == {"docx"})
borne("⑭ un paquet d'organisation garde ses deux segments",
      lambda: modules_requis("require('@scope/pkg/sub')") == {"@scope/pkg"})
borne("⑮ guillemets doubles et espaces reconnus comme require()",
      lambda: modules_requis('require( "pptxgenjs" )') == {"pptxgenjs"})


# ── Le VRAI verdict(), de bout en bout, sur une arborescence FABRIQUÉE ─────────────────
def faux_depot(deps, prompts, installes=None, brut=None, sans_nm=False, verrou=False):
    """Fabrique un dépôt jetable. installes = {nom: version} ; brut remplace le package.json
    par un texte tel quel (pour le cas « ne parse pas »)."""
    d = pathlib.Path(tempfile.mkdtemp(prefix="dep_"))
    # 🟢 01/01/2027 — la racine npm est à la RACINE, `en_cours/` n'est plus qu'un atelier
    #    jetable : on le crée quand même, les sept prompts y faisant `cd` avant de lancer
    #    leur script, et Node remontant de là jusqu'aux `node_modules` de la racine.
    (d / "en_cours").mkdir()
    if brut is not None:
        (d / "package.json").write_text(brut, encoding="utf-8")
    else:
        (d / "package.json").write_text(
            json.dumps({"name": "claude-travail", "dependencies": deps}), encoding="utf-8")
    (d / "jobs_config.json").write_text(json.dumps(
        {"jobs": [{"id": "job-%d" % i, "prompt": p} for i, p in enumerate(prompts)]}),
        encoding="utf-8")
    if not sans_nm:
        for nom, v in (installes or {}).items():
            sub = d / "node_modules" / nom
            sub.mkdir(parents=True)
            (sub / "package.json").write_text(json.dumps({"version": v}), encoding="utf-8")
        (d / "node_modules").mkdir(exist_ok=True)
    if verrou:
        (d / "package-lock.json").write_text("{}", encoding="utf-8")
    return d


def joue(**kw):
    """Lance le VRAI verdict() du contrôle sur un dépôt fabriqué. Rend (code, sortie)."""
    d = faux_depot(**kw)
    g = {"__name__": "pas_main", "__file__": str(CTRL)}
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(SRC, str(CTRL), "exec"), g)
            code = g["verdict"](racine=str(d))
    except SystemExit as e:
        code, = (e.code,)
    finally:
        subprocess.run(["rm", "-rf", str(d)], check=False)
    return code, buf.getvalue()


_c, _s = joue(deps={"docx": "^9.16.2"}, prompts=["require('docx')"], installes={"docx": "9.16.2"})
borne("⑯ dépôt cohérent → exit 0 et « 0 problème(s) bloquant(s) »",
      lambda: _c == 0 and "0 problème(s) bloquant(s)" in _s)

_c2, _s2 = joue(deps={"autre": "^1.0.0"}, prompts=["require('docx')"], installes={"autre": "1.0.0"})
borne("⑰ un require() non déclaré REFUSE et NOMME le module",
      lambda: _c2 == 1 and "REQUIS NON DÉCLARÉ" in _s2 and "docx" in _s2)

_c3, _s3 = joue(deps={"docx": "^9.16.2"}, prompts=["require('docx')"],
                installes={"docx": "9.16.2"}, sans_nm=True)
borne("⑱ ACCEPTÉE : node_modules ABSENT ne refuse PAS, mais le DIT (« NON VÉRIFIABLE »)",
      lambda: _c3 == 0 and "NON VÉRIFIABLE" in _s3)

_c4, _s4 = joue(deps={"docx": "^9.16.2"}, prompts=["require('docx')"], installes={"docx": "10.1.0"})
borne("⑲ une version installée HORS PLAGE refuse et nomme les deux",
      lambda: _c4 == 1 and "HORS PLAGE" in _s4 and "10.1.0" in _s4 and "^9.16.2" in _s4)

_c5, _s5 = joue(deps={"docx": "^9.16.2"}, prompts=["require('docx')"], installes={})
borne("⑳ déclarée mais PAS INSTALLÉE refuse — six prompts l'affirment installée",
      lambda: _c5 == 1 and "PAS INSTALLÉE" in _s5)

_c6, _s6 = joue(deps={}, prompts=[], brut='{"dependencies": {oops}}')
borne("㉑ un package.json qui NE PARSE PAS refuse et le dit (six jobs en dépendent)",
      lambda: _c6 == 1 and "NE PARSE PAS" in _s6)

_c7, _s7 = joue(deps={}, prompts=[], brut='{"name": "claude-travail"}')
borne("㉒ un package.json SANS dependencies refuse",
      lambda: _c7 == 1 and "PAS DE dependencies" in _s7)


# ── Le CÂBLAGE : ce fichier est-il DÉCLENCHÉ, et le mode APPELLE-t-il le bloc ? ────────
SH = NR_SH.read_text(encoding="utf-8") if NR_SH.exists() else ""
HK = HOOK.read_text(encoding="utf-8") if HOOK.exists() else ""


def _cat():
    m = re.search(r"^DEPENDANCES='([^']+)'", HK, re.M)
    return m.group(1) if m else None


borne("㉓ le hook déclare une catégorie qui APPARIE package.json (la racine npm, 01/01/2027)",
      lambda: _cat() is not None and re.search(_cat(), "package.json") is not None)
# ⛔ ㉔ A GAGNÉ DEUX VOISINS LE 01/01/2027, ET CE SONT LES DÉCISIFS : depuis que le paquet est à
#    la RACINE, un motif non ancré attraperait `livrables/projets/appli-ia/package.json` et son
#    `frontend/`, qui sont DEUX package.json SUIVIS par git, étrangers à la racine npm — donc un
#    push de ce projet conservé lancerait le contrôle de dépendances. Les anciens voisins
#    (`en_cours/*.js`, `node_modules/`) restent : l'ancrage est nécessaire pour QUATRE raisons.
borne("㉔ ACCEPTÉE : la catégorie est ANCRÉE — ni les en_cours/*.js, ni node_modules/, ni les\n       DEUX package.json SUIVIS de livrables/projets/appli-ia/",
      lambda: _cat() is not None
      and re.search(_cat(), "en_cours/gen_veille_x.js") is None
      and re.search(_cat(), "node_modules/docx/package.json") is None
      and re.search(_cat(), "livrables/projets/appli-ia/package.json") is None
      and re.search(_cat(), "livrables/projets/appli-ia/frontend/package.json") is None
      and re.search(_cat(), "autre/package.json") is None)
borne("㉕ le hook pose un drapeau pour cette catégorie ET lance le mode là où il le teste",
      lambda: re.search(r'grep -Eq "\$DEPENDANCES" && dependances=1', HK) is not None
      and re.search(r'"\$dependances" = "1"(?:.*\n){0,8}?.*--dependances', HK) is not None)
borne("㉖ le harnais porte un mode --dependances qui APPELLE bloc_dependances (pas une copie)",
      lambda: re.search(r'if \[ "\$MODE" = "--dependances" \]', SH) is not None
      and re.search(r'--dependances.*\n(?:.*\n){0,20}?.*bloc_dependances', SH) is not None)
borne("㉗ le bloc lance le TÉMOIN et le VERDICT RÉEL — une alerte que personne ne lit n'existe pas",
      lambda: "non_regression/dependances_prompts.py" in SH
      and "controle_dependances.py" in SH)
borne("㉘ le contrôle est dans SURVEILLES : il est exécuté par le harnais (règle du 11/11)",
      lambda: "controle_dependances" in (re.search(r"^SURVEILLES='([^']+)'", HK, re.M)
                                         or re.match("", "")).group(0 if False else 1))

# ── Le sed du harnais, appliqué au LIBELLÉ que ce témoin imprime réellement ────────────
# Leçon du 04/11 : une dérive de libellé accentué a fait refuser TOUS les pushs. L'ancre est
# donc ASCII sans accent, et le format est défini UNE SEULE FOIS ci-dessous — le print et la
# borne le partagent, donc une dérive ne peut pas passer inaperçue (règle du 15/10 : un test
# qui teste une COPIE de la logique ne garde rien).
# ⚠️ LES NOMBRES DU TEST SONT FABRIQUÉS, et c'est une correction de ma main : mon premier jet
#    comparait à `len(jouees)` AU MOMENT DE LA BORNE, c'est-à-dire au compte des bornes déjà
#    enregistrées — il accusait un sed JUSTE, qui rendait bien le dénominateur. Avant
#    d'accuser un outil, relire son invocation (25/10), y compris la sienne.
FORMAT = ("  %d/%d bornes dependances prompts — la declaration de package.json est"
          " gardee, et le fichier est declenche par le hook")
_msed = re.search(r'LU_DEP=\$\(sed -n "([^"]+)" "\$DEP_OUT"\)', SH)


def _sed_ok():
    if not _msed:
        return False
    p = subprocess.run(["sed", "-n", _msed.group(1)], input=(FORMAT % (7, 42)) + "\n",
                       capture_output=True, text=True)
    return p.stdout.strip() == "42"


borne("㉙ le sed du harnais, LU dans non_regression.sh, lit le DÉNOMINATEUR de mon libellé",
      _sed_ok)
borne("㉚ RACINE du contrôle tombe sur la racine du dépôt (quatre bugs payés sur ce point)",
      lambda: (RACINE / "jobs_config.json").exists() and (RACINE / "en_cours").exists()
      and (RACINE / "package.json").exists())   # la racine npm y est depuis le 01/01/2027


# ⛔ DERNIÈRE BORNE, et sa position est la raison de son existence : `len(jouees)` n'est le
#    total qu'une fois toutes les autres enregistrées. Elle garde que l'ATTENDU_DEP du harnais
#    soit le compte RÉEL — sans elle, ajouter une borne ferait refuser tous les pushs, et en
#    retirer une passerait par le seul garde de dénominateur, qui lit ce même nombre.
def _attendu_ok():
    m = re.search(r"local ATTENDU_DEP=(\d+)", SH)
    return m is not None and int(m.group(1)) == len(jouees)


borne("㉛ l'ATTENDU_DEP du harnais, LU dans non_regression.sh, est le compte RÉEL des bornes",
      _attendu_ok)

print(FORMAT % (len(jouees) - len(ko), len(jouees)))
for k in ko:
    print("  ✗ %s" % k)
sys.exit(1 if ko else 0)
