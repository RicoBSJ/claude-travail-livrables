# `en_cours/` — atelier JETABLE, et rien d'autre

> 🟢 **01/01/2027 — CE DOSSIER A CESSÉ D'AVOIR DEUX RÔLES.** Jusqu'à cette date il était à la fois
> l'atelier des scripts jetables **et** la racine npm des sept jobs : il portait `package.json`
> (suivi par git), `package-lock.json` et 65 Mo de `node_modules/`. Un ordre « nettoie `en_cours/` »
> exécuté à la lettre aurait donc **cassé six jobs** en headless, sous plafond, sans diagnostic —
> six des sept prompts **AFFIRMENT** la présence de `docx` au lieu de la vérifier.

## Ce que ce dossier contient

**Des fichiers qu'on peut tous supprimer sans rien casser** : scripts de génération jetables
(`gen_veille_*.js`, `gen_lecon_*.js`), sorties intermédiaires, fichiers de travail d'une tâche en
cours. `.gitignore` ignore `en_cours/*.js`. Ce `README.md` est le seul fichier suivi, et il n'est là
que pour que le dossier survive à un clone : les sept prompts font `cd .../en_cours` avant de lancer
leur script.

⛔ **Rien de permanent ne se dépose ici.** Si quelque chose doit survivre à la tâche, sa place est
dans `livrables/`, `sources/`, `outils/` ou `contexte/`, jamais ici.

## Où sont les dépendances Node, et pourquoi là

`package.json`, `package-lock.json` et `node_modules/` vivent **à la racine du dépôt** depuis le
01/01/2027. ⛔ **Ne les réinstalle JAMAIS ici** : un `npm install` lancé depuis `en_cours/` y
recréerait un second `node_modules`, c'est-à-dire exactement le mélange de rôles que ce découpage
supprime. Installe à la racine.

🟢 **Et un script d'`en_cours/` voit quand même les modules, c'est MESURÉ et non supposé** : Node
résout `require('docx')` en remontant les `node_modules` des dossiers parents — depuis
`en_cours/gen.js`, il trouve `<racine>/node_modules/docx`. C'est pour cette raison que la racine du
dépôt a été choisie plutôt que `outils/node/` : **aucun des sept prompts n'a eu à réécrire sa
résolution de modules**, donc le découpage n'a fait courir aucun risque à la production. Le chemin
concurrent exigeait `NODE_PATH` (déprécié, mesuré fonctionnel sur node v24.15.0) dans les sept.

## Le garde

`outils/scripts/controle_dependances.py` vérifie que la déclaration de `package.json` tient : plages
déclarées, `require()` des prompts, versions réellement installées sur le disque. Le hook `pre-push`
le déclenche par la catégorie `DEPENDANCES`, **ancrée** sur `^package\.json$` — l'ancre est
nécessaire : `livrables/projets/appli-ia/` porte deux autres `package.json` suivis, qu'un motif non
ancré accuserait.

⛔ **Ce dossier n'appartient à AUCUNE catégorie du hook, et c'est voulu** : `non_regression/categories_hook.py`
porte deux bornes **ACCEPTÉES** (⑤ et ㊻) qui l'exigent — un script jetable n'est pas un témoin, et
un push qui ne touche que lui ne doit déclencher aucun contrôle.
