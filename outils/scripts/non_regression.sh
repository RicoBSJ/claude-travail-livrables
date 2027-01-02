#!/bin/zsh
# non_regression.sh — rejoue les contrôles communs sur le corpus du dépôt et compare au dernier passage accepté.
#
#   outils/scripts/non_regression.sh            passes A/A2/A3/A4 des attributions (sans aspiration, ~2 min) sur toutes les
#                                               leçons et veilles + décompte sur les 85 veilles + les 14 témoins
#                                               d'avant correction (qui doivent sortir en 1) ; diff avec la référence.
#   outils/scripts/non_regression.sh --complet  ajoute le contrôle d'attributions COMPLET (avec aspiration) sur les
#                                               trois témoins à citations (doivent sortir en 0) et sur les témoins
#                                               d'avant correction de non_regression/temoins_attributions_avant_correction/
#                                               (doivent sortir en 1) — long, dépend du réseau : un exit 3 est
#                                               retenté une fois après NR_ATTENTE s (60), puis affiché, jamais refusé.
#   outils/scripts/non_regression.sh --accepter enregistre le passage courant comme nouvelle référence, APRÈS avoir
#                                               lu le diff et compris chaque changement de verdict.
#   outils/scripts/non_regression.sh --docs f…  mode DOCUMENTS (quelques secondes) : pour chaque .docx donné, passes
#                                               A/A2/A3/A4 et, pour une veille, décompte ; comparé à la référence du
#                                               document — un document ne doit pas régresser, un document nouveau doit
#                                               être à 0 bloquant. C'est ce que le hook lance quand un push touche des
#                                               livrables ou des veilles (les jobs publient par là).
#
# Sort en 0 si aucun verdict n'a changé, en 1 sinon (ou si un témoin ne sort plus en 1). Les documents nouveaux
# depuis la référence sont signalés, pas comparés : un job qui publie ne crée pas une régression.
# Hook : outils/scripts/hooks/pre-push lance ce script avant tout push qui touche un contrôle commun
# (installation : git config core.hooksPath outils/scripts/hooks).
# Règle (JOBS.md, 12/09/2026) : toute retouche de controle_attributions.py ou controle_decompte.py se rejoue ici,
# dans les deux sens, et le diff des verdicts se lit — pas seulement le décompte. Dix-huit défauts ont été trouvés
# en rejouant, aucun en relisant.
set -u
ROOT="/Users/utilisateur/kDrive/Claude_Travail"
NR="$ROOT/outils/scripts/non_regression"
REF="$NR/reference"
CUR="$NR/courant"
# 🆕 11/11/2026 — L'INTERPRÉTEUR EST UN SHIM QUI DÉCLARE CE QU'IL LANCE. Une seule ligne
#    instrumente les 37 lancements Python du harnais ; le shim journalise le chemin du script
#    puis `exec` le vrai /usr/bin/python3. Voir l'en-tête de nr_trace.sh pour le pourquoi
#    (un recensement TEXTUEL ratait une forme d'appel et comptait 14 tests d'existence).
# ⛔ NE PAS remettre /usr/bin/python3 ici : l'épilogue ne verrait plus rien lancer, et la borne
#    du témoin exige cette ligne au littéral — c'est la seule chose qui branche tout le reste.
PY="$ROOT/outils/scripts/nr_trace.sh"
NR_JOURNAL="$ROOT/outils/scripts/logs/.nr_journal"
# Le journal est remis à zéro par le run EXTÉRIEUR seulement : le harnais se rappelle lui-même
# (témoin du gate illisible), et un run imbriqué doit AJOUTER au journal de son parent.
if [ -z "${NR_SANS_TEMOIN_KO:-}" ]; then mkdir -p "$(dirname "$NR_JOURNAL")"; : > "$NR_JOURNAL"; fi
# nr_lance : déclaration EXPLICITE, pour les lancements qui ne passent pas par $PY (les .sh).
nr_lance () { printf '%s\n' "$1" >> "$NR_JOURNAL" 2>/dev/null || true; }
mkdir -p "$CUR"
MODE="${1:-}"

# ── ORTHOGRAPHE DES CONSIGNATIONS (27/10/2026). J'ai écrit « kDrib » pour « kDrive » dans
#    JOBS.md, et c'est un `grep -c` qui l'a attrapé, pas ma relecture : rien ne contrôlait
#    l'orthographe des deux fichiers sur lesquels on s'appuiera dans six mois. Le contrôle ne
#    juge QUE les noms techniques (ils ne se déclinent pas) et prend le corpus pour
#    dictionnaire ; ses bornes et les quatre sources de bruit mesurées sont dans son en-tête.
#    Défini en FONCTION parce qu'il est appelé à DEUX endroits — le mode rapide ci-dessous et
#    la position « tous les modes » plus bas — et qu'une logique copiée ne garde rien (15/10).
# ── Témoin du contrôle des noms propres (31/10/2026). Né de l'incident de la veille ai-act du
#    30/10 : TOUS les contrôles étaient verts et TROIS noms propres étaient faux — « Lara Comi »
#    (0 occurrence sur les sept pages lisibles) et « Leonardo » pour « Brando » Benifei, dans une
#    source qui les écrivait justes. AUCUN motif du dépôt ne confronte un nom propre à sa page :
#    B et B-FR n'apparient que ce qui est ENTRE GUILLEMETS, B-NOM ne juge que la cohérence interne,
#    D ne cherche que des CHIFFRES. Le contrôle extrait les noms, les borne, et interroge les pages
#    que le document lui-même liste.
#    ⛔ C'EST L'AUTO-TEST QUI EST CÂBLÉ, PAS LE VERDICT, et la raison est mesurée : le verdict
#    aspire les pages du document, donc il met du RÉSEAU dans un gate qui porte des pushs — et le
#    26/10 a montré qu'un gate long tue la connexion SSH du push (SIGPIPE 141, rien de publié).
#    Un nom absent d'une page tierce n'est pas une régression du dépôt : même raison que
#    `balayer_adresses.py` et que `--manques`, qui ne sont pas câblés non plus. Le verdict se
#    lance à la main : `controle_noms_propres.py <document.docx>…`
#    Défini en FONCTION parce qu'il est appelé à DEUX endroits, et qu'une logique copiée ne
#    garde rien (15/10).
bloc_noms_propres () {
  local OUT="$CUR/noms_propres.txt" NP_KO=0 LU
  local ATTENDU_NP=18        # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Noms propres — un nom attribué à une page qui ne l'écrit pas (aucun réseau, 0,2 s)"
  if env -i $PY "$ROOT/outils/scripts/controle_noms_propres.py" --autotest > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du contrôle des noms propres.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_NP" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_NP attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_NP à jour en disant pourquoi."
      NP_KO=1
    fi
    # EXIGENCE DE LIGNE : le motif est NON BLOQUANT, donc un code de sortie seul ne garde rien
    # (règle du dépôt). Les deux lignes exigées sont les deux SENS — celle qui signale et celle
    # qui doit être ACCEPTÉE —, jouées de bout en bout sur un .docx fabriqué.
    for L in "l'incident du 30/10 est vu" \
             "« Kim van Sparrentak » est RETENU" \
             "verdict()\` de bout en bout : la ligne « NOM NON RETROUVÉ » est IMPRIMÉE" \
             "page qui PORTE le nom : aucune ligne de signalement"; do
      if ! grep -qF "$L" "$OUT"; then
        echo "  ✗ borne absente du lot : $L"
        NP_KO=1
      fi
    done
  else
    grep '✗' "$OUT" | head -8
    echo "  ✗ LE CONTRÔLE DES NOMS PROPRES NE TIENT PLUS SES BORNES — soit il ne voit plus"
    echo "    l'incident du 30/10 (« Lara Comi » absente des sept pages lues), soit il s'est"
    echo "    élargi et accuse du vocabulaire d'intitulé, une cellule de tableau recollée par"
    echo "    l'aplatissement de `extract_docx.py`, ou l'instrumentation de la note (㊲)."
    NP_KO=1
  fi
  return $NP_KO
}

bloc_orthographe () {
  local OUT="$CUR/orthographe.txt" CORP="$CUR/orthographe_corpus.txt" ORTH_KO=0 LU
  local ATTENDU_ORTH=12        # le lot de bornes du contrôle ; le garde lit le DÉNOMINATEUR
  echo "▶ Orthographe des consignations — un nom technique mal écrit (aucun réseau, 0,7 s)"
  if env -i $PY "$ROOT/outils/scripts/controle_orthographe.py" --autotest > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de l.orthographe.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_ORTH" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_ORTH attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_ORTH à jour en disant pourquoi."
      ORTH_KO=1
    fi
  else
    grep '✗' "$OUT" | head -6
    echo "  ✗ LE CONTRÔLE D'ORTHOGRAPHE NE TIENT PLUS SES BORNES — soit il ne voit plus la"
    echo "    coquille de l'incident (kDrib ~ kDrive, distance 2), soit il s'est élargi et"
    echo "    accuse la morphologie française ou un mot mis en capitales. Les deux sens sont ici."
    ORTH_KO=1
  fi
  if env -i $PY "$ROOT/outils/scripts/controle_orthographe.py" > "$CORP" 2>&1; then
    grep 'ZONE MORTE' "$CORP" | sed 's/^/  ⚠ /'    # non bloquant, mais LU : une alerte qu'on n'imprime pas n'existe pas (26/10)
    tail -1 "$CORP"
  else
    cat "$CORP"
    echo "  ✗ UNE CONSIGNATION PORTE UN NOM TECHNIQUE MAL ÉCRIT — la ligne est donnée ci-dessus."
    echo "    Corrige le mot, ou, si ce nom est légitime, écris-le au moins 5 fois ou explique"
    echo "    ici pourquoi la borne doit bouger."
    ORTH_KO=1
  fi
  return $ORTH_KO
}

bloc_omission_axe2 () {
  # L'axe ② de controle_edition_precedente.py était TOTALEMENT INERTE dès que N-1 portait un
  # marqueur : muet sur 27 des 300 documents, mesuré le 01/11/2026. Le témoin est FABRIQUÉ en
  # tempfile — rien du dépôt dans son verdict (leçon du 22/10) — et porte deux bornes qui doivent
  # être ACCEPTÉES : la formulation citée au journal reste couverte par ①, et celle qui est
  # ABSENTE de N-1 reste écartée, ce qui est le trou que le correctif ne ferme PAS.
  # 🆕 01/11/2026 — il garde aussi le GABARIT de la convention d'héritage (« d'après l'édition du
  # JJ/MM/AAAA de cette veille »), qui n'énonce rien et ne peut donc rejouer aucun défaut, et le
  # DÉTERMINISME de l'axe ② : suites() rend un set, et sans tri le verdict lui-même variait d'un
  # passage à l'autre (ai-act du 18/09 : 1 signalement 4 fois sur 8, 2 les 4 autres).
  local OUT="$CUR/omission_axe2.txt" OM_KO=0 LU
  local ATTENDU_OM=19         # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Axe ② : une formulation non citée au journal d'un N-1 corrigé (aucun réseau, 0,5 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/omission_axe2.py" > "$OUT" 2>&1; then
    tail -2 "$OUT"
    LU=$(sed -n "s/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de l'omission à l'axe ②.*/\1/p" "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_OM" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_OM attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_OM à jour en disant pourquoi."
      OM_KO=1
    fi
    # exigence de LIGNE : le motif est non bloquant, un exit 0 ne prouve pas qu'il a parlé
    if ! grep -q "② sur N-1 CORRIGÉE : 1 signalement · 1 couverte par ① · absente de N-1 NON signalée" "$OUT"; then
      echo "  ✗ la ligne de résumé de l'axe ② n'est pas imprimée — le témoin peut être vert sans rien dire."
      OM_KO=1
    fi
    if ! grep -q "② GABARIT « JJ/MM/AAAA » : cité NON signalé · vraie date signalée · mixte signalé · YYYY-MM-DD signalé · 8 graines, 1 verdict" "$OUT"; then
      echo "  ✗ la ligne du GABARIT n'est pas imprimée — l'exemption et le tri peuvent être verts sans rien dire."
      OM_KO=1
    fi
  else
    grep '✗' "$OUT" | head -6
    echo "  ✗ les bornes de omission_axe2.py ne passent plus."
    echo "    Mesuré le 01/11 : dés-inerter l'axe ② ajoute 9 signalements sur 6 des 300 documents,"
    echo "    0 régression, et c'est lui qui voit le conteneur du rejeu « TSMC » du 25/10."
    OM_KO=1
  fi
  return $OM_KO
}

bloc_taille_consignee () {
  local OUT="$CUR/taille_consignee.txt" TC_KO=0 LU
  local ATTENDU_TC=31          # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Tailles consignées — un chiffre de taille qu'aucun commit ne porte, et la prémisse de l'INDEX (aucun réseau, 1,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/taille_consignee.py" --autotest > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de la taille.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_TC" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_TC attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_TC à jour en disant pourquoi."
      TC_KO=1
    fi
  else
    grep '✗' "$OUT" | head -6
    echo "  ✗ LE GARDE DES TAILLES CONSIGNÉES NE TIENT PLUS SES BORNES — soit il ne confronte"
    echo "    plus les chiffres à git (l'écart de l'incident était arithmétiquement JUSTE, donc"
    echo "    seule la confrontation le voit), soit son exemption s'est élargie et il laisse"
    echo "    passer une taille inventée, soit sa fenêtre a cessé d'être structurelle."
    TC_KO=1
  fi
  # Puis le dépôt RÉEL. L'invariant — « une taille écrite est une taille que le fichier a eue »
  # — ne devient faux que si une consignation ment : aucun tiers, aucune date, donc ce garde
  # ne peut pas se périmer seul comme l'ont fait le motif ⑩ (15/10) et une page tierce (23/10).
  if env -i $PY "$ROOT/outils/scripts/non_regression/taille_consignee.py" >> "$OUT" 2>&1; then
    tail -1 "$OUT"
  else
    grep '✗ ' "$OUT" | tail -6
    echo "  ✗ UNE CONSIGNATION AFFIRME UNE TAILLE QU'AUCUN COMMIT NE PORTE."
    echo "    Mesuré le 02/01 : le bilan de l'allègement a publié « 218 895 o » et « 2 716 253 o »,"
    echo "    lues sur le DISQUE avant que la consignation ne s'écrive elle-même. La taille"
    echo "    PUBLIÉE se lit dans l'INDEX — git cat-file -s :<fichier> — et va au message de commit."
    TC_KO=1
  fi
  return $TC_KO
}

bloc_coherence_skill () {
  local OUT="$CUR/coherence_skill.txt" SK_KO=0 LU
  local ATTENDU_SK=7           # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Cohérence du skill lancer-job avec jobs_config.json (aucun réseau, 0,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/coherence_skill.py" --autotest > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de la cohérence du skill.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_SK" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_SK attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_SK à jour en disant pourquoi."
      SK_KO=1
    fi
  else
    grep '✗' "$OUT" | head -6
    echo "  ✗ les bornes de coherence_skill.py ne passent plus."
    SK_KO=1
  fi
  # Puis le dépôt RÉEL. L'invariant gardé — « le skill décrit exactement les jobs de la
  # config » — ne devient faux que si le dépôt est incohérent : aucun tiers, aucune date,
  # donc ce contrôle-ci ne peut pas se périmer seul comme l'ont fait le motif ⑩ (15/10), ce
  # lot-ci (22/10) et une page tierce (23/10).
  if env -i $PY "$ROOT/outils/scripts/non_regression/coherence_skill.py" >> "$OUT" 2>&1; then
    tail -1 "$OUT"
  else
    grep '✗' "$OUT" | tail -6
    echo "  ✗ LE SKILL lancer-job NE DÉCRIT PLUS LES JOBS DE LA CONFIG."
    echo "    Mesuré le 27/10 : la suppression du 22/10 a laissé « /lancer-job astro » et le"
    echo "    jeton « astro, » de la description, et la vérification finale de supprimer_job.sh"
    echo "    a répondu « ✓ ids du skill = ids de la config » — elle n'apparie que job id."
    SK_KO=1
  fi
  return $SK_KO
}

# ── mode --consignes : ce que le hook lance quand un push ne touche QUE les consignations.
#    Sans lui, ce push ne déclenchait AUCUN mode — mesuré le 27/10 — donc le contrôle n'aurait
#    jamais tourné sur elles et serait resté décoratif, le défaut même corrigé la veille.
if [ "$MODE" = "--consignes" ]; then
  bloc_orthographe || CO_KO=1
  bloc_noms_propres || CO_KO=1
  bloc_coherence_skill || CO_KO=1
  bloc_taille_consignee || CO_KO=1
  exit ${CO_KO:-0}
fi

# ── DÉSARMEMENT DE L'ENVIRONNEMENT GIT (27/10/2026). `git push` exporte GIT_DIR à ses hooks, et
#    depuis que `.git` est un fichier d'une ligne hors de l'arbre ce chemin est ABSOLU : un `cd`
#    n'isole plus rien. Trois fichiers du dépôt appellent `git` sous un hook — run_job.sh,
#    non_regression_runner.sh et le hook lui-même — et portent depuis un `unset` des huit variables.
# 🔴 POURQUOI UNE BORNE DE PRÉSENCE, ET NON UN TÉMOIN D'EFFET : aucun témoin du dépôt ne peut
#    exercer un désarmement dans le sens conforme. MESURÉ, pas raisonné — aucun script du dépôt ne
#    POSE GIT_DIR (le `GIT_SSH_COMMAND` excepté), donc le harnais lance toujours ses témoins dans
#    un environnement déjà propre, où retirer les trois `unset` ne change RIEN. Seul le lancement
#    DEPUIS LE HOOK les exerce, et ce lancement n'est pas un témoin. On ne peut pas prouver l'effet,
#    on exige donc la ligne — et surtout qu'elle soit PREMIÈRE : le 27/10 le `unset` du hook était
#    posé APRÈS `ROOT="$(git rev-parse …)"`, et le hook refusait le push en annonçant « un verdict
#    a changé », motif FAUX. Une borne de présence seule aurait déclaré ce fichier conforme.
#    Même type de garde que le ② de l'assertion de tableau (18/10) : exiger le littéral.
bloc_desarmement () {
  local OUT="$CUR/desarmement_git.txt" DES_KO=0 LU
  local ATTENDU_DES=13         # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Désarmement de l'environnement git — la ligne est-elle là, et PREMIÈRE ? (aucun réseau, 0,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/desarmement_git.py" > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du désarmement.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_DES" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_DES attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_DES à jour en disant pourquoi."
      DES_KO=1
    fi
  else
    grep '✗' "$OUT" | head -6
    echo "  ✗ UN DES TROIS SCRIPTS NE DÉSARME PLUS L'ENVIRONNEMENT GIT, OU LE FAIT TROP TARD."
    echo "    Conséquence mesurée le 27/10 : le dépôt jetable du runner a résolu vers LE VRAI"
    echo "    DÉPÔT, qui est passé en core.bare=true pendant un push. Rétablis le `unset` des"
    echo "    huit variables AVANT le premier appel à git, ou dis ici pourquoi la borne bouge."
    DES_KO=1
  fi
  return $DES_KO
}

# ── TOUT TÉMOIN DU DÉPÔT EST-IL DÉCLENCHÉ PAR LE HOOK ? (11/11/2026)
#    Mesuré : NEUF des douze fichiers de outils/scripts/non_regression/ n'appartenaient à AUCUNE
#    catégorie du hook — un push qui ne touchait qu'eux ne déclenchait RIEN, donc un témoin amputé
#    ou saboté partait sur le dépôt sans qu'UNE SEULE de ses bornes soit jouée. Défaut du 27/10
#    (CLAUDE.md sans catégorie) et du 06/11 (rattrapage_jobs.sh), à l'échelle d'un répertoire.
#    ⚠️ Et ma description du trou la veille était FAUSSE : j'avais nommé UN fichier « alors que
#    muter_docx.py et omission_axe2.py le sont » — deux éléments lus comme un recensement.
#    🔴 LE PRÉDICAT EST STRUCTUREL : les catégories sont lues DANS le hook, les témoins énumérés
#    DEPUIS git, et la borne ⑤ exige qu'un nom de témoin FABRIQUÉ soit déjà couvert — c'est elle
#    qui interdit de revenir à une liste de fichiers en dur, le défaut payé trois fois ici.
bloc_delegation () {
  # 🆕 26/12/2026 — LA CONSIGNE INTERDIT-ELLE DE REDÉLÉGUER LE JOB À UN SOUS-AGENT ?
  # 🔴 Né d'un job qui s'est redélégué TROIS samedis de suite et a crevé son plafond les
  #    trois fois : les créneaux muse-veille des 12, 19 et 26/12 ont appelé l'outil `Agent`
  #    (general-purpose) au premier tour et sont morts sur error_max_budget_usd — le 26/12
  #    à 4,2221 $ pour 4,00 $, en 3 tours, stop_reason=tool_use, la session principale
  #    n'ayant fait que DEUX appels d'outil. Mesuré sur les transcripts.
  # ⛔ Deux mécanismes : un sous-agent démarre À FROID (2 485 382 jetons écrits pour
  #    785 403 lus, ratio 0,32, contre 6,5 pour le seul créneau du mois sans délégation),
  #    et la délégation RÉÉCRIT la consigne de mémoire en perdant les deux tiers
  #    (22 445 octets de prompt, 6 512 à 7 449 transmis).
  # ⛔ On exige le LITTÉRAL, pas l'effet : le prouver demanderait claude -p, du réseau et
  #    un plafond déjà crevé quatre fois (même parti que lettres_article5 et faits_imac).
  # ⚠️ Portée dite : les SIX autres prompts délèguent aussi (22 appels Agent sur 35
  #    transcripts), et ce garde ne porte que sur muse — la portée de l'ordre reçu.
  local OUT="$CUR/delegation_interdite.txt" DEL_KO=0 LU_DEL
  local ATTENDU_DEL=20   # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Délégation interdite au prompt (prompts FABRIQUÉS, aucun réseau, 0,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/delegation_interdite.py" --autotest > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU_DEL=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de delegation interdite.*/\1/p' "$OUT")
    if [ "${LU_DEL:-0}" != "$ATTENDU_DEL" ]; then
      echo "  ✗ ${LU_DEL:-0} borne(s) jouée(s), $ATTENDU_DEL attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_DEL à jour en disant pourquoi."
      DEL_KO=1
    fi
  else
    grep -E '✗' "$OUT" | head -10
    echo "  ✗ LE GARDE DE LA DÉLÉGATION NE TIENT PLUS."
    DEL_KO=1
  fi
  # ⛔ Et on appelle le VERDICT RÉEL sur jobs_config.json, pas seulement son témoin :
  #    « une alerte que personne ne lit n'existe pas » (27/10).
  if env -i $PY "$ROOT/outils/scripts/non_regression/delegation_interdite.py" > "$OUT.reel" 2>&1; then
    tail -1 "$OUT.reel"
  else
    grep -E '⛔|○' "$OUT.reel" | head -8
    echo "  ✗ UN PROMPT DU PRÉDICAT N'INTERDIT PLUS LA DÉLÉGATION — le job se redéléguera"
    echo "    à un sous-agent démarré à froid, avec les deux tiers de sa consigne perdus."
    DEL_KO=1
  fi
  return $DEL_KO
}

bloc_publication_appels () {
  # 🆕 27/12/2026 — LE GARDE DE PUBLICATION DÉCIDE-T-IL SUR LES APPELS D'OUTIL RÉELS ?
  # 🔴 Né du créneau controle-livrables du 27/12 20:20 : le JSON final rend num_turns=1
  #    et duration_ms=2206 pour un run de 33 min, 72 appels d'API et 66 appels d'outil.
  #    Le garde a refusé de publier un run COMPLET en inventant la cause.
  # ⛔ POURQUOI CE BLOC EXISTE À CÔTÉ DU RUNNER, et c'est MESURÉ : les 17 scénarios de
  #    non_regression_runner.sh tournent sur des dépôts jetables SANS transcript, donc
  #    APPELS y est toujours inconnu et la branche retombe sur tours OU coût. Ils restent
  #    verts à l'identique après l'ajout de la branche — elle serait verte sur rien
  #    (règle du 26/10) si ce témoin n'existait pas.
  # 📊 Seuil MESURÉ sur 37 transcripts appariés au CSV : comptes 1·2·3·4·6·8 puis
  #    16·17·19·24·26·28·36·50·51·64·66 — la bande (8 ; 16) est VIDE, d'où 12 au milieu.
  # 🔴 Et ce qu'un compte faible SIGNIFIE est mesuré : 21 des 25 sessions à ≤ 8 appels
  #    portent un « Agent », et les 18 à 1-3 appels en portent TOUTES un. Un compte bas
  #    veut dire « délégué » (interdit depuis le 26/12) ou « mort tôt », jamais « a
  #    refait le travail ».
  # ⚠️ ET CELA REND LA TRACE PORTANTE : jusqu'ici elle ne touchait jamais à $EXIT. Son
  #    compte peut désormais faire sortir en 7. Son seul mode de panne est couvert par
  #    sa détection positive — transcript introuvable → chaîne VIDE, donc INCONNU, donc
  #    aucun refus ; un zéro n'est jamais déduit d'une absence.
  local OUT="$CUR/publication_appels.txt" AP_KO=0 LU_AP
  local ATTENDU_AP=23   # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Garde de publication sur les appels d'outil (transcript FABRIQUÉ, aucun réseau, 1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/publication_appels.py" > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU_AP=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du garde de publication sur les appels.*/\1/p' "$OUT")
    if [ "${LU_AP:-0}" != "$ATTENDU_AP" ]; then
      echo "  ✗ ${LU_AP:-0} borne(s) jouée(s), $ATTENDU_AP attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_AP à jour en disant pourquoi."
      AP_KO=1
    fi
  else
    grep -E '✗' "$OUT" | head -10
    echo "  ✗ LE GARDE DE PUBLICATION SUR LES APPELS D'OUTIL NE TIENT PLUS."
    AP_KO=1
  fi
  return $AP_KO
}

bloc_compteurs () {
  # 🆕 27/12/2026 — LES DEUX COMPTEURS VONT-ILS DANS LE LOG, OU DANS LE LIVRABLE ?
  # 🔴 Né d'une consigne qui existait DÉJÀ, dans les SEPT prompts, avec sa justification
  #    (« C'est la seule trace que le log gardera de ce contrôle »), et qui est honorée
  #    à 3 % : sur les 32 créneaux encore tracés dans logs/, UN SEUL porte les lignes
  #    « Liens » et « Noms propres » dans le LOG — neuropsychologie du 15/12 — et VINGT
  #    les portent dans le LIVRABLE. Mesuré, pas supposé.
  # 🔴 La cause est un MOT, pas une négligence : « récapitulatif » nomme à la fois le
  #    dernier message du run et une section du livrable. L'édition iMac du 27/12 a créé
  #    une section « Récapitulatif d'exécution du job » dans le .docx et y a mis les deux.
  # ⛔ Conséquence mesurée : controle_livrable_du_job.py lit le LOG, jamais le livrable
  #    — le seul créneau qui a visé juste est le seul pour lequel il a imprimé un
  #    décompte au lieu de son « pas de décompte de liens ».
  # ⛔ On exige le LITTÉRAL, pas l'effet : le prouver demanderait claude -p et du réseau.
  local OUT="$CUR/compteurs_au_log.txt" CPT_KO=0 LU_CPT
  local ATTENDU_CPT=27   # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Compteurs au log du run (prompts FABRIQUÉS, aucun réseau, 0,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/compteurs_au_log.py" --autotest > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU_CPT=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes des compteurs au log.*/\1/p' "$OUT")
    if [ "${LU_CPT:-0}" != "$ATTENDU_CPT" ]; then
      echo "  ✗ ${LU_CPT:-0} borne(s) jouée(s), $ATTENDU_CPT attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_CPT à jour en disant pourquoi."
      CPT_KO=1
    fi
  else
    grep -E '✗' "$OUT" | head -10
    echo "  ✗ LE GARDE DES COMPTEURS NE TIENT PLUS."
    CPT_KO=1
  fi
  # ⛔ Le VERDICT RÉEL est appelé — « une alerte que personne ne lit n'existe pas »
  #    (27/10) — et il est BLOQUANT depuis le 27/12/2026, second geste du même jour :
  #    les SEPT prompts portent le bloc, écarts réels 6 → 0. C'est la règle du 11/11
  #    appliquée telle quelle — « à 0 orphelin, les laisser non bloquantes garantissait
  #    qu'elles repourrissent » —, et cela ne déroge PAS à la règle du 14/10 : ce motif
  #    ne juge aucun CONTENU, il juge si la consigne nomme son destinataire sans
  #    ambiguïté, c'est-à-dire la même famille que le bloc 0 nonies (26/10).
  # ⚠️ Conséquence à connaître, et c'est le prix : un job NEUF dont le prompt prescrit
  #    la ligne « Liens » sans porter le bloc REFUSE le push. C'est voulu — le prédicat
  #    est structurel, jamais une liste d'ids —, et c'est le 8e geste de la création.
  if env -i $PY "$ROOT/outils/scripts/non_regression/compteurs_au_log.py" > "$OUT.reel" 2>&1; then
    tail -1 "$OUT.reel"
  else
    tail -1 "$OUT.reel"
    # ⚠️ on NOMME les prompts, on ne compte pas les LIGNES : chaque prompt manquant en
    #    produit CINQ (une par exigence), donc un « grep -c » annonçait 30 pour 6 prompts
    #    — un décompte qui dit autre chose que ce qu'il annonce. Et la ligne n'est
    #    imprimée QUE dans cette branche : à 0 écart elle était vide, c'est-à-dire une
    #    alerte sans objet, ce que ce dépôt paie en boucle.
    sed -n 's/^  ⛔ \([a-z0-9-]*\) :.*/\1/p' "$OUT.reel" | sort -u | tr '\n' ' ' \
      | sed 's/^/  ✗ prompt(s) qui ne nomment plus le destinataire : /;s/ $/\n/'
    echo "    porte-leur le bloc du decompte, ou dis ici pourquoi le prompt en est exempt."
    CPT_KO=1
  fi
  return $CPT_KO
}

bloc_source_bo () {
  # 🆕 30/12/2026 — LE BULLETIN OFFICIEL EST-IL PRESCRIT, AVEC LES BORNES QUI LE RENDENT LISIBLE ?
  # 📊 Né d'une recherche ordonnée le 30/12 : l'instruction de campagne budgétaire de la DGCS
  #    — le document OPPOSABLE dans un dialogue de gestion avec l'ARS — ne vit qu'au BO, et
  #    les 38 premières éditions de la veille SERAFIN-PH n'en portaient AUCUNE mention
  #    (« campagne budgétaire » et « DGCS/SD5B » : zéro occurrence). Le prompt prescrivait
  #    TROIS hôtes, et bulletins-officiels.social.gouv.fr y était à 0 occurrence.
  # ⛔ PRÉVENTIF, ET C'EST DIT (26/10) : aucun fait n'a ici été défait, le bloc vient d'être
  #    versé et le verdict réel est vert au premier jour. Ce qu'il garde surtout, ce sont les
  #    DEUX BORNES DE ROUTE — sans elles un run lit « 1099 résultat(s) » comme un résultat de
  #    recherche, défaut commis à la main le 30/12 avant d'être écrit au prompt.
  # ⛔ On exige le LITTÉRAL, pas l'effet : le prouver demanderait claude -p, du réseau et un
  #    plafond crevé trois créneaux de suite (104 · 106 · 105 %).
  local OUT="$CUR/source_bo.txt" SBO_KO=0 LU_SBO
  local ATTENDU_SBO=22   # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Source Bulletin officiel au prompt (prompts FABRIQUÉS, aucun réseau, 0,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/source_bo.py" --autotest > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU_SBO=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de la source Bulletin officiel.*/\1/p' "$OUT")
    if [ "${LU_SBO:-0}" != "$ATTENDU_SBO" ]; then
      echo "  ✗ ${LU_SBO:-0} borne(s) jouée(s), $ATTENDU_SBO attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_SBO à jour en disant pourquoi."
      SBO_KO=1
    fi
  else
    grep -E '✗' "$OUT" | head -10
    echo "  ✗ LE GARDE DE LA SOURCE BULLETIN OFFICIEL NE TIENT PLUS."
    SBO_KO=1
  fi
  # ⛔ Le VERDICT RÉEL est appelé — « une alerte que personne ne lit n'existe pas » (27/10) —
  #    et il est BLOQUANT dès le premier jour : à 0 écart, le laisser non bloquant
  #    garantissait qu'il repourrisse (règle du 11/11). Cela ne déroge PAS au 14/10 : il ne
  #    juge aucun CONTENU, il juge si la consigne nomme sa source et ses deux bornes de
  #    route — même famille que le bloc 0 nonies (26/10) et compteurs_au_log (27/12).
  # ⚠️ Le prix, et il est dit : un job NEUF dont le prompt parle de SERAFIN-PH ET de son
  #    comité stratégique sans porter le bloc du BO REFUSE le push.
  if env -i $PY "$ROOT/outils/scripts/non_regression/source_bo.py" > "$OUT.reel" 2>&1; then
    tail -1 "$OUT.reel"
  else
    tail -1 "$OUT.reel"
    sed -n 's/^  ⛔ \([a-z0-9-]*\) :.*/\1/p' "$OUT.reel" | sort -u | tr '\n' ' ' \
      | sed 's/^/  ✗ prompt(s) qui ne prescrivent plus le Bulletin officiel : /;s/ $/\n/'
    echo "    porte-leur le bloc du BO, ou dis ici pourquoi le prompt en est exempt."
    SBO_KO=1
  fi
  return $SBO_KO
}

bloc_perimetre () {
  # 🆕 30/12/2026 — LE PROMPT DIT-IL LE PÉRIMÈTRE DE LA PHASE DU 1er JANVIER 2027 ?
  # 🔴 Né d'une OMISSION DE PORTÉE, pas d'un fait absent : sur les 38 premières éditions de
  #    la série, « première phase », « enfants et jeunes adultes » et le périmètre du 2° du I
  #    de L. 312-1 sont à ZÉRO occurrence, les trois. Or les quatre sources primaires
  #    concordent — annexe 6 au PLFSS 2027, rapport du Sénat n° 144, décret du 13 mai 2026,
  #    page de référence CNSA — : la phase du 1er janvier 2027 ne vise que les ESMS du 2° du I
  #    orientés par la CDAPH, et ce qui s'applique aux adultes sous compétence ARS est le CPOM.
  #    Le destinataire de la note dirige un foyer d'hébergement pour ADULTES.
  # ⛔ LA CÉCITÉ EST STRUCTURELLE : les trois axes de controle_edition_precedente.py partent du
  #    journal de N-1 — ils voient un défaut CORRIGÉ qui revient, jamais une portée JAMAIS DITE.
  # ⛔ On exige le LITTÉRAL, pas l'effet : le prouver demanderait claude -p, du réseau et un
  #    plafond consommé à 104 · 106 · 105 % aux trois derniers créneaux utiles.
  local OUT="$CUR/perimetre.txt" PER_KO=0 LU_PER
  local ATTENDU_PER=22   # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Périmètre SERAFIN-PH au prompt (prompts FABRIQUÉS, aucun réseau, 0,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/perimetre_serafin.py" --autotest > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU_PER=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du périmètre SERAFIN-PH.*/\1/p' "$OUT")
    if [ "${LU_PER:-0}" != "$ATTENDU_PER" ]; then
      echo "  ✗ ${LU_PER:-0} borne(s) jouée(s), $ATTENDU_PER attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_PER à jour en disant pourquoi."
      PER_KO=1
    fi
  else
    grep -E '✗' "$OUT" | head -10
    echo "  ✗ LE GARDE DU PÉRIMÈTRE SERAFIN-PH NE TIENT PLUS."
    PER_KO=1
  fi
  # ⛔ Le VERDICT RÉEL est appelé — « une alerte que personne ne lit n'existe pas » (27/10) —
  #    et il est BLOQUANT dès le premier jour (règle du 11/11). Cela ne déroge PAS au 14/10 :
  #    il ne juge aucun CONTENU, il juge si la consigne nomme le périmètre de la phase et
  #    apparie chaque fait au paragraphe qui le porte.
  # ⚠️ Le prix, et il est dit : un job NEUF parlant de SERAFIN-PH ET de son comité stratégique
  #    sans porter le bloc du périmètre REFUSE le push.
  if env -i $PY "$ROOT/outils/scripts/non_regression/perimetre_serafin.py" > "$OUT.reel" 2>&1; then
    tail -1 "$OUT.reel"
  else
    tail -1 "$OUT.reel"
    sed -n 's/^  ✗ \([a-z0-9-]*\) :.*/\1/p' "$OUT.reel" | sort -u | tr '\n' ' ' \
      | sed 's/^/  ✗ prompt(s) qui ne disent plus le périmètre du 1er janvier 2027 : /;s/ $/\n/'
    echo "    porte-leur le bloc du périmètre, ou dis ici pourquoi le prompt en est exempt."
    PER_KO=1
  fi
  return $PER_KO
}

bloc_corps_compresse () {
  # 🆕 31/12/2026 — UN CORPS QUI N'EST PAS DU TEXTE NE SE COMPTE PAS EN CARACTÈRES.
  # 🔴 Né d'un défaut de NOTRE PROPRE INSTRUMENT DE MESURE : journal-officiel.gouv.fr a
  #    renvoyé du gzip alors que curl ne négociait rien, le decode "replace" a DÉTRUIT
  #    l'octet magique (1f ef bf bd au lieu de 1f 8b, irrécupérable) et aspirer.py a annoncé
  #    « HTTP 200 · 40273 car. utiles », AU-DESSUS du plancher de 3000, dont 17 640
  #    caractères de remplacement.
  # ⛔ LE PLANCHER RENDAIT LE VERDICT INVERSE : son rôle entier est de séparer « page lue »
  #    de « page NON lue », et il disait « lue » sur des octets binaires. Avec --compressed
  #    la même page rend 1154 car. utiles, donc SOUS le plancher, donc signalée comme un mur.
  # ⛔ DÉTECTION POSITIVE sur l'octet magique : 1 des 32 pages aspirées du disque portait la
  #    signature mangée, les 31 autres ZÉRO caractère de remplacement — bande vide de 1 à
  #    17 639, donc zéro faux positif mesuré.
  # ⚠️ RÉSIDU DIT : brotli n'a pas d'octet magique ; c'est le compte de caractères de
  #    remplacement IMPRIMÉ qui le rend visible, et la borne ⑮ interdit d'en faire un seuil.
  local OUT="$CUR/corps_compresse.txt" CMP_KO=0 LU_CMP
  local ATTENDU_CMP=29   # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Corps compressé d'aspirer.py (corps FABRIQUÉS, aucun réseau, aucun tiers, 0,95 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/corps_compresse.py" --autotest > "$OUT" 2>&1; then
    head -1 "$OUT"
    # ⛔ « une alerte que personne ne lit n'existe pas » (27/10) : le recensement NON BLOQUANT
    #    des autres sondeurs est REMONTÉ ici, pas laissé dans son fichier temporaire.
    grep -E 'ⓘ|✓ aucun autre sondeur' "$OUT" | head -2
    LU_CMP=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du corps compresse.*/\1/p' "$OUT")
    if [ "${LU_CMP:-0}" != "$ATTENDU_CMP" ]; then
      echo "  ✗ ${LU_CMP:-0} borne(s) jouée(s), $ATTENDU_CMP attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_CMP à jour en disant pourquoi."
      CMP_KO=1
    fi
  else
    grep -E '✗' "$OUT" | head -10
    echo "  ✗ LE GARDE DU CORPS COMPRESSÉ NE TIENT PLUS — aspirer.py peut de nouveau compter"
    echo "    des octets binaires comme des caractères utiles."
    CMP_KO=1
  fi
  return $CMP_KO
}

bloc_trace () {
  # 🆕 26/12/2026 — CE QU'UNE TENTATIVE DE `claude -p` A RÉELLEMENT FAIT.
  # 🔴 Né d'un diagnostic qui a démenti l'hypothèse sur laquelle j'avais DÉJÀ agi : les
  #    créneaux ai-act des 18 et 25/12 sont morts sur `rapid_refill_breaker`, le harnais
  #    imprimant « a tool output is likely too large », et j'ai fait passer l'acquisition
  #    du prompt au disque le matin même (54531d1). Le TRANSCRIPT de la tentative 1 dit
  #    le contraire : 4 appels d'outils, 10 122 o de résultats cumulés, plus gros 7 999 o
  #    — et TROIS compactions. Rien de grand n'était entré.
  # ⛔ Le transcript existait depuis toujours dans ~/.claude/projects/ ; rien ne le lisait.
  local OUT="$CUR/trace_tours.txt" TR_KO=0 LU
  # 🆕 01/01/2027 — ET ELLE RELÈVE LES COMPTEURS DANS LE MESSAGE QUI LES PORTE.
  #    `run_job.sh` ne recopiait dans son log que le `result` du JSON, c'est-à-dire le
  #    DERNIER message : le créneau ai-act du 01/01 a écrit ses deux compteurs, puis une
  #    notification de tâche de fond a forcé un message d'une phrase qui les a chassés.
  #    Mesuré sur les transcripts : 5 portent les compteurs, 2 dans leur dernier message,
  #    TROIS avant — le log les perdait dans 3 cas sur 5, et `compteurs_au_log.py` était
  #    VERT, puisqu'il n'exige que le littéral du prompt, jamais l'arrivée au log.
  local ATTENDU_TR=29   # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Trace des tours d'un run (transcripts FABRIQUÉS, aucun réseau, 0,2 s mesurées)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/trace_tours.py" > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes trace des tours.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_TR" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_TR attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_TR à jour en disant pourquoi."
      TR_KO=1
    fi
  else
    grep -E '✗' "$OUT" | head -10
    echo "  ✗ LA TRACE DES TOURS NE TIENT PLUS. Sans elle, un run qui s'emballe ne laisse"
    echo "    aucune trace de CE QU'IL A FAIT : le JSON final ne donne que le coût, les tours"
    echo "    et la raison d'arrêt, jamais les compactions ni les volumes d'outils."
    TR_KO=1
  fi
  return $TR_KO
}

bloc_categories () {
  local OUT="$CUR/categories_hook.txt" CAT_KO=0 LU
  local ATTENDU_CAT=49   # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
                         # 41 → 49 le 12/11/2026 : le TROISIÈME prédicat, les livrables publiés.
                         # 451 des 758 n'appartenaient à aucune catégorie — le push d'une fiche,
                         # d'un quiz ou d'un classeur ne lançait RIEN, donc le contrôle
                         # d'intégrité ne tournait pas sur le seul push qui pouvait charrier
                         # la corruption qu'il cherche (incident kDrive du 10/11).
  echo "▶ Tout témoin du dépôt est-il déclenché par le hook ? (structurel, aucun réseau, 0,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/categories_hook.py" > "$OUT" 2>&1; then
    grep -E '^(CATÉGORIES DU HOOK|  ⓘ )' "$OUT" | head -12
    tail -1 "$OUT"
    LU=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes categories hook.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_CAT" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_CAT attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_CAT à jour en disant pourquoi."
      CAT_KO=1
    fi
  else
    grep -E '✗|⛔' "$OUT" | head -14
    echo "  ✗ UN TÉMOIN DU DÉPÔT N'EST DÉCLENCHÉ PAR AUCUNE CATÉGORIE DU HOOK. Un push qui ne"
    echo "    touche que lui ne lance rien : il peut être amputé ou saboté et partir sur le dépôt"
    echo "    sans qu'une seule de ses bornes soit jouée — l'état mesuré le 11/11 sur NEUF des"
    echo "    douze témoins. Ajoute-le à une catégorie de outils/scripts/hooks/pre-push."
    CAT_KO=1
  fi
  return $CAT_KO
}

# ── mode --desarmement : ce que le hook lance quand un push touche run_job.sh ou le runner,
#    qui ne sont PAS dans SURVEILLES et ne déclenchent donc que les mutations du runner —
#    lesquelles tournent sans GIT_DIR, et ne voient rien. Même raison que --consignes la veille.
# 🔴 12/11/2026 — ET CE MODE EST LE SEUL QU'UN PUSH NE TOUCHANT QUE run_job.sh DÉCLENCHE, donc
#    il doit jouer AUSSI le recensement de câblage. `run_job.sh` est dans RUNNER_RE et DESARMEMENT,
#    jamais dans SURVEILLES : `touche=0`, et `bloc_categories` vit dans le chemin COMMUN, après les
#    deux modes qui sortent tôt. Les bornes qui gardent l'instrumentation de run_job.sh ne
#    gardaient donc RIEN sur le push même qui les concerne — la catégorie existait, c'est le MODE
#    qu'elle déclenche qui ne jouait pas le garde. Mesuré : la borne ㊶ tombait avant ce câblage.
#    ⚠️ La fonction est définie JUSTE AU-DESSUS pour cette raison : appelée ici avant sa
#    définition d'origine (ligne ~1480), elle n'existait pas.
if [ "$MODE" = "--desarmement" ]; then
  DESARM_KO=0
  bloc_desarmement || DESARM_KO=1
  bloc_categories  || DESARM_KO=1
  exit $DESARM_KO
fi
# ── LES LIVRABLES PUBLIÉS SONT-ILS INTACTS SUR LE DISQUE ? (11/11/2026)
#    kDrive a réécrit TROIS livrables publiés le 10/11 à 19:19:42, à la même seconde : le .md de
#    psychopathologie n°11 ramené au contenu de a8285ab et bourré de 3 106 NUL finaux, et DEUX
#    .docx — psychopathologie n°11 et appli-ia n°04 — ramenés à 19 058 et 26 525 caractères au
#    lieu de 27 058 et 37 840, soit −29,6 % et −29,9 %, en restant des ZIP VALIDES, CRC justes,
#    `dcterms:modified` INCHANGÉ. L'information était dans `git status` pendant cinq jours — trois
#    lignes « M » — et personne ne l'a lue : ce qui l'a dite est le diff avec la référence, qui a
#    refusé un push le 11/11 en nommant « 0 → 1 bloquant(s) ». Un contrôle écrit pour autre chose,
#    cinq jours trop tard. ⛔ CE N'EST PAS UN REMPLAÇANT DE `git status` : git voit les trois.
#    Ce qu'il ne sait pas dire, c'est si un « M » est une CORRECTION EN COURS ou une CORRUPTION.
#    🔴 ET LA MESURE A DÉMOLI L'HYPOTHÈSE ÉVIDENTE : « le disque est revenu à une révision passée »
#    ne couvre QUE le .md — les deux .docx ne sont AUCUN blob des 2 904 objets du dépôt. Ce qui les
#    voit est la PERTE DE TEXTE, bornée sur les 189 transitions .docx de l'historique : perte
#    maximale LÉGITIME 15,58 %, médiane +11,93 %, 0 au-delà de 20 % → plancher à 20 %, BANDE VIDE
#    DE 14 POINTS. NUL : 0 sur 360 fichiers texte. ZIP : 0 sur 395 conteneurs.
#    ⛔ `DIVERGENT` n'est PAS bloquant : indiscernable d'une correction en cours (règle du 14/10).
#    🧪 Le témoin est sur un dépôt git FABRIQUÉ en tempfile, le classifieur EXTRAIT du contrôle :
#    aucun réseau, aucun tiers, aucune date, aucun fichier vivant dans son verdict.
bloc_integrite () {
  local OUT="$CUR/integrite_livrables.txt" INT_KO=0 LU
  local ATTENDU_INT=30         # 20 -> 30 le 26/12/2026 : comparaison par CELLULES des .xlsx.
                              # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Les livrables publiés sont-ils intacts sur le disque ? (dépôt fabriqué, aucun réseau, 1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/integrite_livrables.py" > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes integrite livrables.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_INT" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_INT attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_INT à jour en disant pourquoi."
      INT_KO=1
    fi
  else
    grep '✗' "$OUT" | head -9
    echo "  ✗ LA GARDE DE L'INTÉGRITÉ DES LIVRABLES NE TIENT PLUS. Soit le classifieur ne nomme"
    echo "    plus une corruption — et un livrable publié peut pourrir sur le disque pendant des"
    echo "    jours, l'état mesuré le 10/11 sur trois fichiers —, soit il mord trop : un fichier"
    echo "    qui diffère de HEAD sans signature est une CORRECTION EN COURS, et trois bornes"
    echo "    qui doivent être ACCEPTÉES le gardent (perte de 15 %, .pdf à NUL, hors périmètre)."
    INT_KO=1
  fi
  # ── ET LE VERDICT RÉEL, parce qu'une alerte que personne ne lit n'existe pas (27/10).
  #    0,21 s, aucun réseau. C'est LUI qui aurait refusé le push du 10/11 au lieu de laisser
  #    trois livrables publiés pourrir cinq jours sur le disque.
  local VOUT="$CUR/integrite_verdict.txt"
  env -i $PY "$ROOT/outils/scripts/controle_integrite_livrables.py" > "$VOUT" 2>&1
  local VCODE=$?
  sed -n '1p' "$VOUT"
  grep -E '^  (⛔|⚠️ |ⓘ )' "$VOUT" | head -12
  if [ "$VCODE" != "0" ]; then
    echo "  ✗ UN LIVRABLE PUBLIÉ EST ABÎMÉ SUR LE DISQUE — le contenu de git est celui qui a été"
    echo "    publié : restaure-le par « git checkout -- <chemin> ». Ce refus n'est PAS une"
    echo "    régression du dépôt, c'est un fichier du disque qui ne correspond plus au publié."
    INT_KO=1
  fi
  return $INT_KO
}

# ---- LA DÉCLARATION DE DÉPENDANCES DE package.json TIENT-ELLE ? (18/12/2026) -----------------
# POURQUOI. Ce fichier est SUIVI par git, il a changé le 15/12 à 08:10:31 (docx ^9.15.3 →
#    ^9.16.2) et il est resté TROIS JOURS non commité sans que rien ne le dise : il
#    n'appartenait à AUCUNE catégorie du hook. Cinquième occurrence de la classe, après
#    CLAUDE.md (27/10), rattrapage_jobs.sh (06/11), non_regression/ (11/11), les livrables
#    (12/11). Il a été trouvé en NETTOYANT en_cours/, pas par un contrôle.
# 🟢 01/01/2027 — la racine npm (package.json, package-lock.json, node_modules/) a QUITTÉ
#    en_cours/ pour la racine du dépôt : ce dossier avait DEUX rôles, atelier jetable ET
#    racine npm des sept jobs, donc « nettoie en_cours/ » pris à la lettre cassait six jobs.
#    La logique de ce bloc est INCHANGÉE ; seuls les chemins du contrôle ont suivi.
# ⛔ CE QUI N'ÉTAIT PAS LE DÉFAUT, ET LA BORNE ② L'ÉPINGLE : `^9.15.3` COUVRE 9.16.2 (caret =
#    >=9.15.3 <10.0.0). La déclaration n'a JAMAIS été incohérente avec le disque, et j'avais
#    écrit l'inverse le 18/12 sans le mesurer. Le défaut est le CÂBLAGE, pas le contenu.
# 📊 CE QUI DÉCIDE DE LA PORTÉE, MESURÉ LE 18/12 : le seul recensement SAIN des dépendances
#    d'un prompt est `require()` — un require('X') EST une dépendance, zéro faux positif par
#    construction. Mesuré : docx dans 4 prompts. Un recensement en PROSE a été essayé puis
#    ABANDONNÉ : dans une fenêtre de 140 car. autour de `node_modules`, un motif de nom de
#    paquet npm rend docx et pptxgenjs mais AUSSI 13 non-modules (« ans », « note », « page »,
#    « utilisant »…), et pdf-parse n'est dans AUCUNE fenêtre. Treize fausses accusations pour
#    deux gains. pptxgenjs et pdf-parse sont donc HORS de portée du motif ②, et le dit.
# ⛔ ET IL DIT CE QU'IL NE PEUT PAS VOIR : node_modules absent → « NON VÉRIFIABLE », jamais un
#    vert (gitignoré, un clone neuf n'en a pas) ; une plage non interprétée ou une PRÉVERSION
#    → « non interprétée », jamais devinée. Un garde satisfait par un état cassé est le défaut
#    qui revient le plus ici ($SEMENCE non vide, les deux photos vides, le ✅ sur un mur, c9).
# 🧪 Témoin sur arborescence FABRIQUÉE en tempfile, tranche EXTRAITE du contrôle, aucun réseau,
#    aucun tiers, aucune date — ce lot ne peut pas périmer sur la panne d'un site.
bloc_dependances () {
  local DEP_OUT="$CUR/dependances_prompts.txt" DEP_KO=0 LU_DEP
  local ATTENDU_DEP=31        # le garde lit le DÉNOMINATEUR, jamais les réussies (26/10)
  echo "▶ La déclaration de dépendances tient-elle ? (arborescence fabriquée, aucun réseau, 0,8 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/dependances_prompts.py" > "$DEP_OUT" 2>&1; then
    sed -n '1p' "$DEP_OUT"
    LU_DEP=$(sed -n "s/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes dependances prompts.*/\1/p" "$DEP_OUT")
    if [ "${LU_DEP:-0}" != "$ATTENDU_DEP" ]; then
      echo "  ✗ ${LU_DEP:-0} borne(s) jouée(s), $ATTENDU_DEP attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_DEP à jour en disant pourquoi."
      DEP_KO=1
    fi
  else
    grep '✗' "$DEP_OUT" | head -9
    echo "  ✗ LA GARDE DE LA DÉCLARATION DE DÉPENDANCES NE TIENT PLUS. Soit le contrôle ne voit"
    echo "    plus un require() non déclaré — et six des sept prompts AFFIRMENT que docx est"
    echo "    installée —, soit il mord trop : huit bornes qui doivent être ACCEPTÉES le gardent"
    echo "    (le caret qui COUVRE, la plage non lue, la préversion, +build, fs, ./relatif,"
    echo "    node_modules absent, la catégorie ancrée)."
    DEP_KO=1
  fi
  # ── ET LE VERDICT RÉEL, parce qu'une alerte que personne ne lit n'existe pas (27/10).
  local DVOUT="$CUR/dependances_verdict.txt"
  env -i $PY "$ROOT/outils/scripts/controle_dependances.py" > "$DVOUT" 2>&1
  local DVCODE=$?
  grep -E '^  (⛔|⚠️ |ⓘ |✓ )' "$DVOUT" | head -12
  tail -1 "$DVOUT"
  if [ "$DVCODE" != "0" ]; then
    echo "  ✗ LA DÉCLARATION DE DÉPENDANCES NE TIENT PAS — package.json ne parse plus,"
    echo "    ne déclare plus un module qu'un prompt appelle par require(), ou porte une plage"
    echo "    que la version installée ne satisfait pas. Six jobs en dépendent, en headless."
    DEP_KO=1
  fi
  return $DEP_KO
}

# ── LE COFFRE OBSIDIAN EST-IL RELU AU MOMENT DU PUSH ? (17/11/2026)
#    La fiche has-actualite du 16/11 portait QUATRE wikiliens écrits `[[…fiche.md]]` là où la
#    règle du coffre veut `[[…fiche]]`. Les quatre cibles EXISTAIENT sur le disque : le défaut
#    était le suffixe, pas la cible. `audit_vault.py` l'a dit, exactement, le 17/11 à 08:11, en
#    nommant les quatre liens — et RIEN n'a pu refuser, parce qu'il est lancé 0 fois par ce
#    harnais (sa seule mention y était un commentaire), 0 fois par le hook, et 3 fois par
#    run_job.sh:433, APRÈS `EXIT=0`, dans une branche qui imprime « l'audit n'interrompt rien ».
#    Il EST dans SURVEILLES, mais c'est un DÉCLENCHEMENT, pas une COUVERTURE — la distinction
#    du 11/11, dont la pire lecture est « 0 orphelin » = « tout est testé ». La faute du 16/11
#    a donc vécu jusqu'au lendemain, nommée par une ligne de log qui annonce qu'elle n'arrête rien.
# ⛔ LE VERDICT EST UN AVERTISSEMENT, ET C'EST LA MOITIÉ QUI COMPTE : un lien cassé dans une
#    fiche n'est pas une régression du dépôt, et refuser le push punirait le livrable qui passe
#    (règle du 14/10 ; un balayage rétrospectif ne valide pas un motif bloquant). En production
#    un faux refus coûte un livrable non publié, un vrai manqué coûte une relecture.
# ⛔ DEUX CHOSES RESTENT BLOQUANTES, et elles ne jugent AUCUN contenu : le témoin figé, et le
#    fait que l'audit AIT PARLÉ des liens. Un détecteur muet rend indiscernables « le coffre va
#    bien » et « personne n'a regardé » — même famille que le bloc 0 nonies (26/10) et
#    corps_tronque.py (04/11), tous deux bloquants dès le premier jour pour cette raison.
# 📊 MESURÉ le 17/11, et c'est ce qui décide du câblage : les 651 fichiers du coffre suivis par
#    git (.md et .docx de livrables/lecons, sources/veille, livrables/controles) sont TOUS dans
#    la catégorie LIVRABLES du hook — 651 sur 651, 312 aussi dans DOCS, 0 dehors. Une catégorie
#    COFFRE dédiée serait donc du CODE MORT : la couverture est portée par les deux appels de
#    ce bloc — le chemin commun (touche=1 et --docs) et le mode --integrite (une fiche, un
#    quiz, un classeur) — et les bornes ⑲ et ⑳ du témoin gardent ce fait, lu dans le hook.
# ---- LA CONVENTION DES FICHES .md — LA FORME D'UN AMENDEMENT EST-ELLE TENUE ? (28/11/2026) ----
# POURQUOI. Le dépôt avait une convention écrite pour les `.docx` — marqueur gris daté en fin de
#    paragraphe, libellé d'origine au 📝 Journal des corrections — et AUCUNE pour les fiches `.md`,
#    alors qu'elles sont 329, publiées sur un dépôt public et lues dans Obsidian. Le 28/11, trois
#    amendements de ma main ont EFFACÉ l'affirmation qu'ils corrigeaient : git tenait l'histoire,
#    mais ce que le propriétaire lit est le fichier.
# 📊 ET LA CONVENTION N'EST PAS INVENTÉE, ELLE EST MESURÉE SUR LE CORPUS : des 5 ratures
#    préexistantes, le gras ouvre à **+3 caractères dans 5 cas sur 5** (` → ` ou ` — `), et la
#    date vit DANS ce gras pour les 3 conformes. ⚠️ La borne « une date dans les 80 caractères
#    qui suivent » aurait accepté la 5e — `**suivi**` puis « au 04/09/2026 » à +65 —, c'est-à-dire
#    précisément une rature NON datée : c'est elle qui a décidé la forme du test.
# ⛔ NON BLOQUANT, et pas par prudence vague : le motif juge un CONTENU (règle du 14/10). À son
#    écriture, les 2 écarts du dépôt étaient dans une fiche PUBLIÉE (`AI-Act_dossier.fiche.md`,
#    04/09) — bloquant, il aurait refusé tout push qui la touche, le reproche consigné le 12/11
#    sur les 5 attributions bloquantes des notes `controle-livrables`. D'où une EXIGENCE DE LIGNE.
# 🟢 28/11, LE MÊME JOUR : les deux dates sont rétablies, le corpus est à 329 fiches · 8 ratures
#    · 0 ÉCART. ⚠️ Le motif ① devient donc PRÉVENTIF comme le ②, et il faut le dire : il n'a plus
#    aucune occurrence à montrer, il est le détecteur de la PREMIÈRE à venir. ⛔ Et cela ne le rend
#    PAS bloquant : un balayage rétrospectif ne valide pas un motif bloquant (14/10), et il n'a
#    jamais tourné sur un amendement neuf.
# ⛔ CE QU'IL NE FAIT PAS, ET LA MESURE QUI L'INTERDIT : il ne dit pas qu'un amendement AURAIT DÛ
#    être marqué. 50 révisions de fiche suppriment de la prose, dont 31 à J+0 ou J+1 (la fiche est
#    encore en train d'être écrite — bande vide MESURÉE à J+2 : 22 · 9 · ZÉRO · 1 à J+3) ; des 19
#    restantes, les non marquées sont quatre formes légitimes — compte cumulatif d'un `_dossier`,
#    référence prospective résolue en wikilien, suffixe ajouté à la même ligne, verbe passé à
#    l'imparfait (03/11). Les séparer demanderait quatre exemptions calibrées sur 19 cas, dont
#    deux que la mesure ne sépare pas : ce serait un motif qui crie (règle du 21/11).
bloc_convention_fiches () {
  local CVF_KO=0 CVF_OUT
  [ -f "$ROOT/outils/scripts/controle_convention_fiches.py" ] || return 0
  echo "▶ Convention des fiches .md (aucun réseau, aucun tiers, 0,5 s)"   # 0,50 · 0,48 · 0,48 s MESURÉS
  CVF_OUT="$CUR/convention_fiches.txt"
  # ① LE TÉMOIN, dont les bornes jouent sur des fiches FABRIQUÉES, plus deux bornes sur le corpus
  #    réel. Le garde de compte lit le DÉNOMINATEUR (bornes JOUÉES) — règle du 26/10.
  if env -i $PY "$ROOT/outils/scripts/controle_convention_fiches.py" --autotest > "$CVF_OUT" 2>&1; then
    tail -1 "$CVF_OUT"
    ATTENDU_CF=21
    # ⚠️ ANCRE ROBUSTE À LA COLONNE ET SANS ACCENT : la dérive d'un libellé accentué a fait refuser
    #    TOUS les pushs le 04/11.
    LU_CF=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes de la convention des fiches.*/\2/p" "$CVF_OUT")
    if [ "$LU_CF" != "$ATTENDU_CF" ]; then
      echo "  ✗ ${LU_CF:-0} borne(s) jouée(s), $ATTENDU_CF attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_CF à jour en disant pourquoi."
      CVF_KO=1
    fi
  else
    grep '✗' "$CVF_OUT" | head -9
    echo "  ✗ LE TÉMOIN DE LA CONVENTION DES FICHES NE TIENT PLUS. Ce qu'il garde : les trois"
    echo "    formes conformes du corpus au littéral, le fait que la date doive vivre DANS le gras"
    echo "    et le gras à moins de 6 caractères de la rature, le prédicat STRUCTUREL du"
    echo "    frontmatter (jamais une liste de chemins — un nom de série FABRIQUÉ doit être"
    echo "    couvert), les quatre formes qui doivent être ACCEPTÉES — dont la fiche qui RAPPORTE"
    echo "    le journal de son .docx et celle qui CITE son marqueur entre crochets —, et un"
    echo "    périmètre NON VIDE sur le dépôt : deux \`parent\` au lieu de trois rendaient un vert"
    echo "    sur rien, cinquième occurrence du bug de RACINE."
    CVF_KO=1
  fi
  # ② LE VERDICT RÉEL sur les 329 fiches, et sa ligne est REMONTÉE — une alerte que personne ne
  #    lit n'existe pas (27/10). Non bloquant : on EXIGE la ligne, jamais un code de sortie.
  if env -i $PY "$ROOT/outils/scripts/controle_convention_fiches.py" --corpus >> "$CVF_OUT" 2>&1; then
    grep '^CONVENTION DES FICHES :' "$CVF_OUT" | tail -1
    grep '^⚠ CONVENTION DES FICHES' "$CVF_OUT" | head -6
    if ! grep -q '^CONVENTION DES FICHES : [0-9]\{1,\} fiche' "$CVF_OUT"; then
      echo "  ✗ LE VERDICT RÉEL N'A PAS IMPRIMÉ SA LIGNE DE DÉCOMPTE — un décompte d'écarts sans"
      echo "    le décompte de ce qui a été lu ne veut rien dire (règle de ㉜)."
      CVF_KO=1
    fi
  else
    cat "$CVF_OUT"
    echo "  ✗ LE VERDICT RÉEL DE LA CONVENTION DES FICHES A REFUSÉ DE LIRE UNE FICHE."
    CVF_KO=1
  fi
  return $CVF_KO
}

bloc_isolation_import () {
  local ISO_KO=0 ISO_OUT
  [ -f "$ROOT/outils/scripts/non_regression/isolation_import.py" ] || return 0
  echo "▶ Isolation des imports — les CINQ scripts sondent-ils AVEC le faisceau sous -I ? (aucun réseau, 0,8 s)"   # 0,79 · 0,75 · 0,80 s MESURÉS
  ISO_OUT="$CUR/isolation_import.txt"
  # LE TÉMOIN. Ses bornes ③ ④ ⑤ ⑥ lancent de VRAIS sous-processus, avec -I et sans, sur la tête
  # d'aspirer.py EXTRAITE du fichier — jamais une copie de sa logique (15/10). Le garde de compte
  # lit le DÉNOMINATEUR (bornes JOUÉES) — règle du 26/10.
  if env -i $PY "$ROOT/outils/scripts/non_regression/isolation_import.py" --autotest > "$ISO_OUT" 2>&1; then
    tail -2 "$ISO_OUT"
    ATTENDU_ISO=14
    # ⚠️ ANCRE ROBUSTE À LA COLONNE ET SANS ACCENT : la dérive d'un libellé accentué a fait refuser
    #    TOUS les pushs le 04/11.
    LU_ISO=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes de l'isolation des imports.*/\2/p" "$ISO_OUT")
    if [ "$LU_ISO" != "$ATTENDU_ISO" ]; then
      echo "  ✗ ${LU_ISO:-0} borne(s) jouée(s), $ATTENDU_ISO attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_ISO à jour en disant pourquoi."
      ISO_KO=1
    fi
  else
    grep '✗' "$ISO_OUT" | head -9
    echo "  ✗ LE TÉMOIN DE L'ISOLATION DES IMPORTS NE TIENT PLUS. Ce qu'il garde : un PRÉDICAT"
    echo "    STRUCTUREL — tout .py de outils/scripts/ qui importe un VOISIN répare sys.path, et"
    echo "    AVANT ce premier import (l'ORDRE est la moitié de la règle, comme le désarmement git"
    echo "    du 27/10) —, une borne FABRIQUÉE qui prouve que ce prédicat n'est pas inerte, la tête"
    echo "    d'aspirer.py EXTRAITE et jouée dans de vrais sous-processus avec -I et sans, le fait"
    echo "    que le repli à [] SE DISE sur stderr dans les CINQ — c'est le SILENCE qui était le"
    echo "    défaut, pas le repli —, la borne ACCEPTÉE qui prouve que args_curl() NE LÈVE PAS et"
    echo "    donc que cet except n'attrape QUE l'import, qu'aucun .py ne masque un module standard"
    echo "    (le risque que l'insert en position 0 CRÉE), et que les TROIS sites du harnais qui"
    echo "    exécutent la tranche de controle_attributions.py fournissent son __file__ — sans lui"
    echo "    la réparation lève NameError et le gate QUI ALIMENTE LA RÉFÉRENCE meurt."
    ISO_KO=1
  fi
  return $ISO_KO
}

bloc_coffre () {
  local OUT="$CUR/coffre_avertissement.txt" CF_KO=0 LU
  local ATTENDU_CF=23        # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Le coffre Obsidian est-il relu au moment du push ? (coffre fabriqué, aucun réseau, 1,2 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/coffre_avertissement.py" > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du coffre.*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_CF" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_CF attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_CF à jour en disant pourquoi."
      CF_KO=1
    fi
  else
    grep '✗' "$OUT" | head -10
    echo "  ✗ LA GARDE DU COFFRE NE TIENT PLUS. Soit le contrôle des liens wiki ne mord plus —"
    echo "    et un [[…fiche.md]] dont la cible existe repasse au vert, le défaut du 16/11 —,"
    echo "    soit ce bloc ne REMONTE plus ce que l'audit dit, soit il s'est mis à REFUSER le"
    echo "    push : cinq bornes doivent être ACCEPTÉES et gardent ces deux directions."
    CF_KO=1
  fi
  # ── ET LE VERDICT RÉEL SUR LE COFFRE VIVANT, parce qu'une alerte que personne ne lit n'existe
  #    pas (27/10) : c'est lui qui aurait nommé les quatre liens AU PUSH du 16/11, et non douze
  #    heures plus tard dans le log d'un job. 0,4 s mesuré, aucun réseau.
  local VOUT="$CUR/coffre_verdict.txt"
  env -i $PY "$ROOT/outils/scripts/audit_vault.py" > "$VOUT" 2>&1
  local VCODE=$?
  # 🔴 LE DÉTAIL INDENTÉ AUSSI, ET C'ÉTAIT MON PREMIER DÉFAUT, trouvé par la mesure et non par
  # la relecture : mon motif n'appariait que les lignes à DEUX espaces, donc il remontait
  # « ✗ Liens wiki résolus — 1 problème(s) » SANS le lien fautif, que l'audit imprime six
  # espaces plus loin. Un décompte sans le lien n'est pas actionnable — c'est le reproche
  # exact que la borne ④ de mon propre témoin fait au contrôle. La borne ㉒ apparie désormais
  # ce motif-ci, LU ICI, à la ligne de détail que l'audit imprime réellement.
  grep -E '^  (✗|○|✓ Liens wiki)|^ {4,}\S' "$VOUT" | head -20
  if ! grep -q "Liens wiki résolus" "$VOUT"; then
    echo "  ✗ L'AUDIT DU COFFRE N'A RIEN DIT DES LIENS WIKI — un détecteur muet ne distingue pas"
    echo "    « le coffre va bien » de « personne n'a regardé ». Ce refus-ci ne juge aucun"
    echo "    contenu : il dit que la question n'a pas été posée."
    CF_KO=1
  fi
  if [ "$VCODE" != "0" ]; then
    echo "  ⚠️  AVERTISSEMENT — le coffre porte une anomalie, ET LE PUSH N'EST PAS REFUSÉ."
    echo "     Un lien cassé ou une fiche mal nommée n'est pas une régression du dépôt ; le"
    echo "     refuser punirait le livrable qui passe. Détail : audit_vault.py --verbeux"
  fi
  return $CF_KO
}

# ── mode --coffre : le chemin le moins cher — 1,73 · 1,74 · 2,00 s mesurés sur trois passages,
#    dont 1,25 s de témoin et 0,37 s d'audit réel. Pour la main : le hook ne le lance PAS, et
#    c'est une mesure qui le décide (voir le commentaire 6 bis du hook). Il APPELLE bloc_coffre,
#    il ne recopie rien (règle du 15/10) : témoin figé ET verdict réel y sont joués comme dans
#    le mode normal.
if [ "$MODE" = "--coffre" ]; then
  bloc_coffre
  exit $?
fi

# ── mode --integrite : ce que le hook lance quand un push ne porte QUE des livrables publiés
#    qui ne sont pas des .docx de lecons/ ou de veille/ — une fiche .md, un quiz .pptx, un
#    classeur .xlsx. Mesuré le 12/11 : 451 des 758 livrables suivis n'appartenaient à AUCUNE
#    catégorie du hook, donc ce push ne déclenchait RIEN et le contrôle d'intégrité — écrit le
#    11/11 parce que kDrive avait abîmé trois livrables PUBLIÉS, dont un .md de fiche — ne
#    tournait pas sur le seul push capable de charrier la corruption qu'il cherche.
#    ⛔ Le mode APPELLE bloc_integrite, il ne recopie rien (règle du 15/10) : le témoin et le
#    verdict réel y sont joués comme dans le mode normal, pour 2,9 s MESURÉ au lieu de 190
#    — 1,2 s d'intégrité plus 1,7 s de coffre depuis le 17/11, les deux sur le même push.
#    ⚠️ La fonction est déplacée JUSTE AU-DESSUS pour cette raison : en shell, une fonction
#    appelée avant sa définition n'existe pas — défaut corrigé le 12/11 pour bloc_categories.
if [ "$MODE" = "--integrite" ]; then
  # ET le coffre : mesuré le 17/11, les 651 fichiers du coffre sont tous dans LIVRABLES, donc
  # c'est CE mode que déclenche le push d'une fiche — celui du 16/11 n'a rien lancé sur le coffre.
  INT_MODE_KO=0
  bloc_integrite || INT_MODE_KO=1
  bloc_coffre    || INT_MODE_KO=1
  bloc_convention_fiches || INT_MODE_KO=1
  exit $INT_MODE_KO
fi

# ── mode --dependances : ce que le hook lance quand un push ne porte QUE package.json
#    0,8 s mesuré, là où le mode normal coûte ~190 s — et une montée de version est un push
#    d'une ligne. ⛔ Le mode APPELLE bloc_dependances, il ne recopie rien (règle du 15/10) : le
#    témoin ET le verdict réel y passent, donc ce que le hook lance est ce que le chemin commun
#    vérifie. La borne ㉖ du témoin LIT cette branche et exige l'appel.
if [ "$MODE" = "--dependances" ]; then
  bloc_dependances
  exit $?
fi

# Effectif ATTENDU de chaque lot de témoins (23/09/2026). Les trois boucles de témoins contrôlaient ce
# qu'elles trouvaient et annonçaient un total ÉCRIT EN DUR : « ✓ 14/14 en exit 1 » s'imprimait quel que
# soit le nombre de fichiers réellement passés. Le 23/09, pendant un test du hook, un témoin avait quitté
# son dossier et le script annonçait toujours 14/14. Pire : zsh saute une boucle dont le motif ne matche
# rien (« no matches found »), donc un lot VIDÉ — dossier supprimé, fichiers renommés, glob d'un document
# vivant qui ne matche plus après un rangement — faisait passer le contrôle sans en exécuter une ligne.
# Désormais chaque lot déclare son effectif ici, le script compte ce qu'il a réellement contrôlé, et TOUT
# écart refuse. Ajouter ou retirer un témoin, c'est mettre à jour le nombre correspondant ci-dessous.
# Les trois boucles portent le qualificateur zsh (N) : sans lui, un lot VIDE fait mourir le script sur
# « no matches found » avant même le diff des verdicts — refus, mais sans message lisible. Avec (N), le
# motif vide rend zéro fichier, le compteur reste à 0 et le contrôle ci-dessous dit ce qui manque.
ATTENDU_DECOMPTE=15   # temoins_decompte_avant_correction/ — 15 depuis le 02/10/2026 :
                      #   + ai-act/2026-10-02 TELLE QUE LIVRÉE (en-tête 8 sources, corps 9)
ATTENDU_DEC_CONFORMES=3  # temoins_decompte_conformes/ — doivent sortir en 0.
                      # ⚠️ POURQUOI CE LOT EXISTE (02/10/2026). Un témoin « d'avant correction » ne
                      # prouve que la MORSURE, jamais la JUSTESSE : la veille ai-act du 02/10 telle que
                      # livrée sort en 1 avec le contrôle bogué COMME avec le contrôle corrigé — elle ne
                      # discrimine rien. Ce qui discrimine, c'est sa version CORRIGÉE : exit 1 avec
                      # l'ancien contrôle (qui perdait une entrée sur les listes mêlant « ✅ Nom » et
                      # « Consultée… : Nom »), exit 0 avec le contrôle corrigé. Sans ce lot, rien dans ce
                      # harnais n'empêche de ramener le décalage d'appariement.
                      # ⚠️ TROIS FORMES DE LISTE, TROIS TÉMOINS — matrice mesurée le 02/10/2026 contre
                      # trois mutations du contrôle (copies jetables, jamais commitées) :
                      #   m1 = « Consultée… » classée avant le test du deux-points (ma 1re tentative de
                      #        correctif, qui réparait le 02/10 et cassait trois autres notes)
                      #   m2 = fermeture de groupe retirée (le défaut réellement corrigé le 02/10)
                      #   m3 = marqueurs de correction en ligne non retirés
                      #   ┌──────────────────────────────┬──────┬──────┬──────┬──────┐
                      #   │ témoin (doit sortir en 0)    │ sain │  m1  │  m2  │  m3  │
                      #   ├──────────────────────────────┼──────┼──────┼──────┼──────┤
                      #   │ ai-act 2026-10-02            │  0   │  0   │  1   │  1   │
                      #   │ ai-act 2026-09-18            │  0   │  1   │  0   │  0   │
                      #   │ imac   2026-08-30            │  0   │  1   │  0   │  0   │
                      #   └──────────────────────────────┴──────┴──────┴──────┴──────┘
                      # Chaque mutation est attrapée par au moins un témoin, et AUCUN témoin ne les
                      # attrape toutes : retirer l'un des trois rend une des trois mutations invisible.
                      # ⚠️ Le témoin du 02/10 ne couvre m3 que parce que son marqueur de correction cite
                      # le décompte d'origine EN CHIFFRES. Il avait d'abord été écrit en lettres pour
                      # contourner le bug m3 ; ce contournement le rendait aveugle à sa propre correction.
                      # Un marqueur qui cite fidèlement est donc aussi ce qui rend le test possible.
ATTENDU_CONFORMES=11  # 3 documents vivants (stoïcisme 14, appli-ia 07, placement 14) + temoins_attributions_conformes/ (8 copies figées)
                      # 11 depuis le 15/10/2026 : 2026-06-25_lecon-stoicisme_04_courbes.docx entre pour ㊱,
                      # les guillemets COURBES “ ” — c'est le SEUL document des 283 dont des citations de
                      # six mots ou plus tombaient hors de toute capture. Recensement complet, pas échantillon.
                      # 10 depuis le 11/10/2026 : 2026-10-01_lecon-astrologie-karmique_09_locale.docx entre pour
                      # garder ㉟ (un nombre français écrit à l'anglaise sur la page citée). ⚠️ CE TÉMOIN SORT EN 3,
                      # durablement : deux de ses citations sont sur des pages que le contrôle ne peut pas lire. Ce
                      # n'est pas son code de sortie qui prouve quelque chose, c'est sa LIGNE — comme pour ㉜.
                      # 9 depuis le 11/10/2026 : 2026-06-10_lecon-enneagramme_02_declaree.docx entre pour garder
                      # l'EXEMPTION de ㉞ — un lien dont le document declare qu'il ne resout pas n'est pas une faute.
                      # 8 depuis le 10/10/2026 : 2026-10-10_lecon-placement-financier_18_passeD.docx entre
                      # pour garder la PASSE D, qui n'est pas dans la référence et qu'aucun verdict ne protège.
                      # 4e copie figée le 09/10/2026 : la leçon Ennéagramme n°06 APRÈS correction, témoin de
                      # l'exemption de ㉜ — ses quatre citations d'ouvrages y sont DÉCLARÉES reformulations,
                      # et elle doit donc sortir en 0 SANS aucune ligne « SOURCE NOMMÉE SANS PAGE ». C'est le
                      # seul témoin qui garde la déclaration : si la détection devenait aveugle aux mots
                      # « reformulation / non consulté / d'après », il refuserait un document juste.
                      # 3e copie figée le 27/09/2026 : appli-ia n°10, témoin de ㉛ — deux requêtes SQL de son
                      # exercice (« SELECT COUNT(*) as n FROM livrables WHERE slug LIKE @m ») étaient lues comme
                      # des citations anglaises et bloquaient un document juste. Elle doit sortir en 0.
#   5 depuis le 26/09/2026 : la leçon placement-financier n°03 AVEC SES MARQUEURS DE CORRECTION
#   GUILLEMETÉS est entrée dans le lot. C'est le seul témoin qui garde l'exemption des marqueurs
#   dans les passes B, B-FR et B-NOM : il DOIT sortir en 0, et il sortait en 1 avant le correctif
#   du 26/09 (mesuré dans les deux sens). Si une formulation citée pour mémoire redevient un jour
#   une attribution, c'est lui qui le dira — aucun autre témoin conforme ne porte de marqueur.
ATTENDU_AVANT=9       # temoins_attributions_avant_correction/ — 9 depuis le 11/10/2026 :
                      # 2026-06-10_lecon-enneagramme_02_avant.docx entre pour garder ㉞ (un nom de domaine
                      # qui ne resout pas est un lien mort). C'est le SEUL des 394 hotes du depot dans ce cas.
#   la leçon Ennéagramme n°06 d'AVANT sa correction est entrée dans le lot ce jour-là. C'est le SEUL
#   témoin qui exerce la passe ㉜ : elle citait QUATRE ouvrages entre guillemets, en français, sans
#   qu'aucun texte ait été ouvert, et le contrôle n'en signalait qu'UN comme bloquant — le seul à côté
#   duquel un domaine était nommé. Les trois autres désignaient un LIVRE, et ㉖ ne déclenche que sur un
#   domaine. Ce témoin doit sortir en 1 (pour la citation de Palmer, via ㉖) ET porter au moins une
#   ligne « SOURCE NOMMÉE SANS PAGE » (via ㉜). Le code de sortie seul ne prouverait rien : il sortirait
#   en 1 sur la seule citation de Palmer même si ㉜ perdait toute sa dent.
#   7 depuis le 25/09/2026 :
#   la leçon appli-ia n°05 d'avant le 11/09 (commit 4ed6de0) est entrée dans le lot ce jour-là.
#   C'est le SEUL témoin qui exerce la passe C2 : « Vite v8.2.2 — vérifiée sur vite.dev/guide/
#   le 28/08/2026 » alors que la page ne l'a jamais portée. Les six autres témoins exercent B,
#   B-NOM et A6 ; le sens REFUS de C2 n'avait aucun témoin permanent, et la branche a été
#   retouchée deux fois le 25/09/2026 (acquittement de la dérive déclarée, et retrait du repli
#   qui cherchait le numéro de remplacement dans toute la fenêtre).

# ── 0 bis. AUTO-TESTS DE chercher.py — DANS TOUS LES MODES, --docs COMPRIS (15/10/2026)
# `chercher.py` n'est pas un contrôle de publication : c'est l'outil par lequel Claude vérifie
# qu'une citation, un chiffre ou une date figure bien sur une page aspirée, SANS que la page
# entre dans son contexte. Il ne peut donc pas être gardé par un témoin .docx ni par la
# référence. Mais ses bornes sont exactement celles que le dépôt a déjà payées cher :
#   • le « \? » devant la classe d'espaces — bug de la passe D réparé le 10/10/2026, reproduit
#     à l'identique à l'écriture de chercher.py le 15/10 (nombres présents donnés pour absents) ;
#   • le point JAMAIS séparateur de milliers — borne de ㉟ du 11/10, deux faux appariements
#     mesurés (« 7 918 » dans le « 7.918 » de doi.org, « 1 049 » dans le « 1.049 » d'apple.com) ;
#   • un jeton se cherche ponctuation CONSERVÉE — borne du 12/10 ;
#   • et le degré ④ doit MONTRER ce que la page écrit à la place, règle du 14/10 née de quatre
#     quasi-fausses accusations en deux jours.
# 21 auto-tests, 0,1 s, AUCUN appel réseau — donc il tourne même à la porte des pushs de job.
# Les neuf mutations qui les prennent en défaut sont dans le docstring de chercher.py.
if [ -x "$ROOT/outils/scripts/chercher.py" ]; then
  echo "▶ Auto-tests de chercher.py (appariement exact, aucun réseau)"
  # ⚠ PAS de pipe ici. La première écriture était « ... --autotest | tail -1 », qui teste le
  # code de sortie de TAIL : le sabotage s'affichait et le harnais sortait en 0 quand même.
  # Mesuré le 15/10/2026 à la pose du garde. Un garde qui ne fait pas sortir en 1 est décoratif.
  CH_OUT="$CUR/chercher_autotest.txt"
  if env -i $PY "$ROOT/outils/scripts/chercher.py" --autotest > "$CH_OUT" 2>&1; then
    tail -1 "$CH_OUT"
  else
    grep '✗' "$CH_OUT" | head -5
    echo "  ✗ chercher.py A PERDU UNE BORNE — un « ABSENT » de cet outil ne vaut plus rien"
    exit 1
  fi
fi

# ── 0 ter. AUTO-TESTS DE lire_page.py — DANS TOUS LES MODES (19/10/2026)
# Même nature que chercher.py : ce n'est pas un contrôle de publication, c'est l'outil par lequel
# une page aspirée est lue SANS entrer entière en contexte. Il est né d'une erreur mesurée : le
# prompt de rbpp-pipeline avait reçu le 18/10 la consigne « lis ce .txt (sed -n, grep -n) », qui
# est INAPPLICABLE — aspirer.py écrase tous les blancs, donc une page aspirée est UNE SEULE LIGNE
# (mesuré : 0 saut de ligne, 46 869 caractères pour le flux HAS-Actualité). sed -n rendait le
# fichier entier et grep -n la ligne entière. Le créneau suivant est passé de 59 % à 93 % du
# plafond, de 47 à 72 tours, avec 2,4 fois plus de cache lu.
# SA BORNE EST STRUCTURELLE, et l'auto-test ① la vérifie : la sortie est strictement plus petite
# que la page. Les sept bornes couvrent aussi le pliage casse/accents, le plafond d'occurrences
# qui ANNONCE son reste, le renvoi à chercher.py sur une absence, et la lecture du .brut d'un
# flux RSS (CDATA, pubDate, --depuis).
# ⚠ PAS de pipe : la leçon du 15/10 vaut ici aussi — « ... --autotest | tail -1 » testerait le
#   code de sortie de tail, et le sabotage s'afficherait sans faire sortir en 1.
if [ -x "$ROOT/outils/scripts/lire_page.py" ]; then
  echo "▶ Auto-tests de lire_page.py (lecture bornée, aucun réseau)"
  LP_OUT="$CUR/lire_page_autotest.txt"
  if env -i $PY "$ROOT/outils/scripts/lire_page.py" --autotest > "$LP_OUT" 2>&1; then
    tail -1 "$LP_OUT"
  else
    grep '✗' "$LP_OUT" | head -5
    echo "  ✗ lire_page.py A PERDU UNE BORNE — une page aspirée pourrait entrer entière en contexte"
    exit 1
  fi
fi

# ── 0 quater. AUTO-TESTS DU DÉCOMPTE DES LIENS (㊳ bis, 20/10/2026)
# Les neuf prompts doivent écrire « 🔗 Liens : N testés · X retenus · Y écartés (codes : …) » dans
# leur récapitulatif, et controle_livrable_du_job.py relève cette ligne dans le log du run pour
# signaler tout 000. Le motif doit tolérer ce qu'un récapitulatif écrit vraiment — accents absents,
# tirets au lieu des points médians — ET refuser la prose : « liens testés et morts », la phrase
# que controle-livrables porte depuis toujours, ne doit PAS être lue comme un décompte, sinon le
# contrôle inventerait des nombres. Six bornes, aucun réseau, aucun fichier.
if [ -x "$ROOT/outils/scripts/controle_livrable_du_job.py" ]; then
  echo "▶ Auto-tests du décompte des liens (㊳ bis, aucun réseau)"
  LD_OUT="$CUR/liens_autotest.txt"
  if env -i $PY "$ROOT/outils/scripts/controle_livrable_du_job.py" --autotest > "$LD_OUT" 2>&1; then
    tail -1 "$LD_OUT"
    # 🔴 24/10/2026 — UN LOT AMPUTÉ PASSAIT AU VERT. Le bloc ne lisait que le code de sortie :
    #    retirer un témoin faisait imprimer « ✓ 2/2 » et le harnais était content. Le motif vient
    #    d'être ÉLARGI (champ verbeux, gras Markdown) et la règle du 15/10 veut qu'un motif
    #    desserré garde un témoin qui doit être ACCEPTÉ — sans compte attendu, rien n'empêcherait
    #    de le resserrer demain en supprimant ce témoin. Même garde que ATTENDU_5BIS.
    ATTENDU_LIENS=12
    LU_LIENS=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du décompte des liens.*/\1/p' "$LD_OUT")
    if [ "$LU_LIENS" != "$ATTENDU_LIENS" ]; then
      echo "  ✗ ${LU_LIENS:-0} borne(s) de décompte jouée(s), $ATTENDU_LIENS attendue(s) — un lot"
      echo "    amputé passerait au vert, et le motif élargi le 24/10 pourrait être resserré sans bruit"
      exit 1
    fi
  else
    grep '✗' "$LD_OUT" | head -5
    echo "  ✗ LE DÉCOMPTE DES LIENS A PERDU UNE BORNE — un 000 redeviendrait invisible"
    exit 1
  fi
fi

# ── 0 quater bis. LE RENDEMENT D'UN RUN (㊳ ter, 21/11/2026)
# Le 13/11/2026 le job ai-act a dépensé 5,0444 $ en 78 tours pour 5 316 caractères utiles — la plus
# petite note de sa série depuis le 17/10 — et ZÉRO hyperlien, ce qui rend son propre contrôle
# d'étape 5 bis INERTE. Le run a réussi au sens de ses contrôles, le document a été publié, et rien
# ne rapprochait le coût de ce qui avait été produit : ㊳ juge si le run a ÉCHOUÉ, ㊳ bis compte les
# liens que le récapitulatif ANNONCE, le [mesure] donne le COÛT. Entre « le run a échoué » et « le
# run a produit peu » il existait un troisième état que personne ne regardait — même forme que « un
# log n'est pas un run » (23/10) et « un run n'est pas une publication » (06/11).
# ⛔ NON BLOQUANT : il juge un CONTENU (règle du 14/10) et une semaine creuse rend légitimement une
#    note brève. Il se garde donc par des EXIGENCES DE LIGNE et par la borne ⑯, qui exige que le
#    code de sortie du vrai contrôle reste 0.
# ⛔ RIEN DE VIVANT DANS LE VERDICT : série FABRIQUÉE en tempfile et datée 2099 (leçon du 22/10).
# ⛔ ET LA BASE DE COMPARAISON EST DÉRIVÉE DU DISQUE, jamais écrite en dur : une bande chiffrée
#    figée périmerait au premier durcissement de prompt (leçon du 17/11), et la purge des logs à
#    30 jours borne le travail d'elle-même — 6 documents sur 27 aujourd'hui pour la série ai-act.
if [ -x "$ROOT/outils/scripts/non_regression/rendement_run.py" ]; then
  echo "▶ Rendement d'un run — le coût rapporté à ce qui a été produit (㊳ ter, aucun réseau, 11 s)"
  REND_OUT="$CUR/rendement_run.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/rendement_run.py" > "$REND_OUT" 2>&1; then
    tail -1 "$REND_OUT"
    # ⚠️ LE GARDE LIT LE DÉNOMINATEUR (bornes JOUÉES), jamais le numérateur — règle du 26/10.
    #    Ancre ROBUSTE À LA COLONNE et ASCII SANS ACCENT : la dérive d'un libellé accentué a fait
    #    refuser tous les pushs le 04/11. La borne ⑲ du témoin applique CE motif, lu dans CE
    #    fichier, à la ligne qu'il imprime RÉELLEMENT.
    ATTENDU_REND=24
    LU_REND=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes du rendement d un run.*/\2/p" "$REND_OUT")
    if [ "$LU_REND" != "$ATTENDU_REND" ]; then
      echo "  ✗ ${LU_REND:-0} borne(s) jouée(s), $ATTENDU_REND attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_REND à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$REND_OUT" | head -9
    echo "  ✗ LE RENDEMENT D'UN RUN N'EST PLUS MESURÉ, OU PLUS DIT. Ce qu'il garde : le coût par"
    echo "    1 000 caractères utiles, le rang parmi les runs ENCORE MESURABLES de la série (dérivé"
    echo "    du disque), le fait que ZÉRO hyperlien rend l'étape 5 bis du job INERTE, et que le"
    echo "    rendement d'un document CORRIGÉ n'est pas celui de son run (+32 % mesuré le 13/11)."
    echo "    DÉTECTION POSITIVE : sans log, il le DIT et n'accuse rien."
    exit 1
  fi
fi

# ── 0 quinquies. LA TABLE DOSSIER → JOB VOIT-ELLE LES JOBS SUPPRIMÉS ? (24/10/2026)
# ㊳ lie un livrable au run qui l'a produit par le DOSSIER de ce livrable. Cette table venait de
# jobs_config.json seule, donc SUPPRIMER UN JOB rendait ses livrables invisibles — pas refusés,
# INVISIBLES : sortie vide, exit 0, ligne 🔗 disparue. 135 des 294 .docx du dépôt vivent dans un
# dossier sans job, et comme un job supprimé ne produit plus rien de neuf, le trou ne mordait que
# sur un document CORRIGÉ : corriger une leçon d'un parcours clos contournait ㊳ en entier.
# ⚠️ TOUT EST FABRIQUÉ ICI, RIEN DE VIVANT — la leçon du 22/10, où un témoin ancré sur
#    l'avancement réel d'un parcours a bloqué TOUS les pushs du dépôt le jour où le bilan est
#    sorti. Le nombre de jobs supprimés dont il reste un log est VOLATILE : run_job.sh purge les
#    logs à 30 jours. Un compte attendu sur l'arborescence réelle périmerait donc tout seul.
# Les deux sens, et les deux pièges : un dossier sans log ne doit RIEN se voir attribuer (sinon la
# table invente un job), et la config doit GAGNER même quand un log porte le nom qu'on déduirait
# — sans quoi « has-actualite » repasserait de rbpp-pipeline à un « has-actualite-veille » qui
# n'existe pas, ce qui défairait la correction du 20/10. Aucun réseau, aucun document, 0,1 s.
if [ -x "$ROOT/outils/scripts/controle_livrable_du_job.py" ]; then
  echo "▶ Témoin de la table dossier → job (arborescence fabriquée, aucun job réel)"
  FX="$CUR/table_fixture"
  rm -rf "$FX"
  mkdir -p "$FX/livrables/lecons/dzogchen" "$FX/livrables/lecons/entretien-motivationnel" \
           "$FX/livrables/lecons/nocode-ia" "$FX/sources/veille/has-actualite" "$FX/logs"
  cat > "$FX/jobs_config.json" <<'JSON'
{"jobs": [{"id": "rbpp-pipeline",
           "livrable": "sources/veille/rbpp/ + sources/veille/has-actualite/"}]}
JSON
  : > "$FX/logs/dzogchen-lecon_20261013_080300.log"
  : > "$FX/logs/nocode-ia-veille_20260801_080300.log"
  : > "$FX/logs/has-actualite-veille_20261024_000000.log"   # LE PIÈGE : la config doit gagner
  TB="$CUR/table.txt"
  env -i $PY "$ROOT/outils/scripts/controle_livrable_du_job.py" --table "$FX" "$FX/logs" \
      > "$TB" 2>&1
  TB_KO=0
  exige_table() {   # $1 = motif attendu, $2 = ce qu'il garde
    if grep -qE "$1" "$TB"; then echo "  ✓ $2"; else
      echo "  ✗ $2"; echo "    ligne absente de --table : $1"; TB_KO=1; fi
  }
  exige_table 'supprimé +dzogchen +→ dzogchen-lecon +\(1 log' \
    "un dossier de job SUPPRIMÉ est attribué dès qu'un log porte son id"
  exige_table 'supprimé +nocode-ia +→ nocode-ia-veille' \
    "les deux suffixes sont essayés — un dossier de leçons servi par un id en « -veille »"
  exige_table 'config +has-actualite +→ rbpp-pipeline' \
    "la config GAGNE sur la déduction, même quand un log porte le nom déduit (20/10 intact)"
  exige_table '○ entretien-motivationnel : aucun log' \
    "un dossier sans aucun log ne se voit RIEN attribuer — la table n'invente pas de job"
  if grep -qE 'supprimé +has-actualite' "$TB"; then
    echo "  ✗ « has-actualite » est passé à un job DÉDUIT — la correction du 20/10 est défaite"
    TB_KO=1
  fi
  exige_table 'table : 4 dossier\(s\) attribué\(s\) — 2 de la config, 2 de job\(s\) supprimé\(s\), 1 hors de portée' \
    "le décompte de la table : un dossier perdu en silence ne passerait pas au vert"
  if [ "$TB_KO" = 1 ]; then
    echo "  ✗ LA TABLE DOSSIER → JOB A PERDU UNE BORNE — un livrable corrigé pourrait repasser"
    echo "    sous ㊳ sans être vu, et le contrôle ne dirait RIEN plutôt que de refuser"
    exit 1
  fi
fi

# ---- Intégrité des .pptx du dépôt (17/10/2026) ----
# Le contrôle de volume posé le 17/10 dans les neuf prompts ne regarde que les .docx. Or
# `rbpp-pipeline` produit aussi des quiz et des infographies PowerPoint, et ses deux règles
# critiques — dimensions négatives, géométrie elliptique — existent parce qu'elles venaient
# de bugs rendant le fichier INOUVRABLE par PowerPoint. Un .pptx vide passerait exactement
# comme la veille du 17/10 est passée : les fichiers sont auto-committés et poussés.
# ⚠️ ET LA VÉRIFICATION D'ORIGINE NE REGARDAIT QU'UNE DIAPOSITIVE : la forme
#    « unzip -p … ppt/slides/slide1.xml | grep -o '<a:ext cx="-' » ne voyait que slide1.xml,
#    alors qu'un quiz en porte deux cents.
# BORNES MESURÉES SUR LES 56 .pptx DU DÉPÔT ET LEURS 3 917 DIAPOSITIVES : zéro diapositive
# sans texte, zéro dimension négative, minimum 92,8 caractères par diapositive (médiane
# 753,8). Les deux assertions ont donc ZÉRO faux positif sur l'existant. 1,5 s, sans réseau.
if [ -d "$ROOT/livrables/quiz" ]; then
  PX_OUT="$CUR/pptx_integrite.txt"
  env -i $PY - "$ROOT" > "$PX_OUT" 2>&1 <<'PYPX'
import glob, re, sys, zipfile
racine = sys.argv[1]
ko = []
fs = sorted(glob.glob(racine + "/livrables/quiz/*.pptx")
            + glob.glob(racine + "/livrables/infographies/*.pptx"))
for f in fs:
    nom = f.split("/")[-1]
    try:
        z = zipfile.ZipFile(f)
        sl = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                    key=lambda t: int(re.search(r"\d+", t.split("/")[-1]).group()))
        if not sl:
            ko.append("%s : AUCUNE DIAPOSITIVE" % nom); continue
        for n in sl:
            x = z.read(n).decode("utf-8", "replace")
            if not "".join(re.findall(r"<a:t>([^<]*)</a:t>", x)).strip():
                ko.append("%s : DIAPOSITIVE SANS TEXTE (%s)" % (nom, n.split("/")[-1])); break
            if re.search(r'<a:ext cx="-|<a:ext[^>]*cy="-', x):
                ko.append("%s : DIMENSION NEGATIVE (%s)" % (nom, n.split("/")[-1])); break
            # règle critique 2 : géométrie des pétales. ⚠️ TROIS FILTRES INDISPENSABLES,
            # chacun mesuré le 17/10/2026 : on ne garde que roundRect/ellipse (les
            # connecteurs radiaux ont la MÊME taille qu'un pétale et le chevauchent par
            # construction), on dédoublonne par position (chaque pétale est DEUX formes,
            # le visuel et son libellé), et on ne regarde que les pétales (titre et
            # colonnes de fond occupent légitimement les bandes haute et basse).
            pet = set()
            for mm in re.finditer(r"<p:sp>.*?</p:sp>", x, re.S):
                q = mm.group(0)
                gg = re.search(r'<a:prstGeom prst="([^"]+)"', q)
                if not gg or gg.group(1) not in ("roundRect", "ellipse"): continue
                oo = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"\s*/>\s*<a:ext cx="(\d+)" cy="(\d+)"', q)
                if not oo: continue
                ox, oy, cx, cy = (int(v)/914400.0 for v in oo.groups())
                if abs(cx-2.40) <= 0.36 and abs(cy-1.30) <= 0.195:
                    pet.add((round(ox,3), round(oy,3), round(cx,3), round(cy,3)))
            pet = sorted(pet); stop = False
            for (ox, oy, cx, cy) in pet:
                if oy < 1.19 or oy + cy > 7.01:
                    ko.append("%s : PETALE HORS ZONE (%s) y %.2f->%.2f"
                              % (nom, n.split("/")[-1], oy, oy+cy)); stop = True; break
            if stop: break
            for i2 in range(len(pet)):
                for j2 in range(i2+1, len(pet)):
                    ax, ay, aw, ah = pet[i2]; bx, by, bw, bh = pet[j2]
                    dx = min(ax+aw, bx+bw) - max(ax, bx); dy = min(ay+ah, by+bh) - max(ay, by)
                    if dx > 0.10 and dy > 0.10:
                        ko.append("%s : PETALES QUI SE CHEVAUCHENT (%s) %.2f x %.2f"
                                  % (nom, n.split("/")[-1], dx, dy)); stop = True; break
                if stop: break
            if stop: break
    except Exception as e:
        ko.append("%s : ILLISIBLE (%s)" % (nom, e))
if ko:
    print("\n".join(ko))
else:
    print("__OK__ %d" % len(fs))
PYPX
  if grep -q "^__OK__" "$PX_OUT"; then
    echo "  ✓ $(sed 's/__OK__ //' "$PX_OUT") .pptx intègres : texte présent, dimensions positives, géométrie des pétales conforme"
  else
    echo "▶ Intégrité des .pptx — DÉFAUT(S)"
    sed 's/^/     /' "$PX_OUT"
    echo "  ✗ un .pptx sans texte ou à dimension négative est inouvrable ou vide, et il"
    echo "    serait auto-committé comme un succès. Voir outils/templates/REGLES_PPTX.md."
    exit 1
  fi
fi

# ---- Les prompts prescrivent « children: », pas « run: » (17/10/2026) ----
# Le 17/10/2026, un lancement manuel d'ai-act a suivi À LA LETTRE la consigne de son prompt,
# « Construire chaque Paragraph avec la propriété run: new TextRun({...}) ». Cette propriété
# est SILENCIEUSEMENT IGNORÉE par la version de docx installée : le .docx produit était un
# XML VALIDE de 11,4 Ko, portait ses 10 hyperliens, PASSAIT le contrôle d'intégrité que le
# prompt lui-même impose — et ne contenait que 2 088 caractères, les seules lignes de liens.
# Mesure isolée : « run: » rend une chaîne vide, « children: » et « text: » rendent le texte.
# ⚠️ AUCUN LIVRABLE DU DÉPÔT N'EN A ÉTÉ ABÎMÉ (298 documents balayés, les sept plus courts
#    vérifiés un par un : de vraies notes brèves). Le piège était LATENT.
# ⚠️ ET RIEN NE SURVEILLAIT LES PROMPTS : jobs_config.json n'était dans aucun déclencheur du
#    hook. Il est désormais dans SURVEILLES.
#
# 🔴 L'ASSERTION EST POSITIVE, ET LA PREMIÈRE VERSION ÉTAIT NÉGATIVE — ELLE S'EST MORDUE.
#    Elle cherchait « run: new TextRun » hors d'un « PAS « », et mon propre commentaire du
#    contrôle de volume écrit « Cause : la propriete « run: new TextRun » » : le garde a donc
#    refusé une config saine, et c'était le troisième garde que je cassais moi-même dans la
#    journée. Une liste de formulations à exclure est intrinsèquement fragile — il faudrait
#    la rallonger à chaque fois qu'on écrit sur le sujet.
#    DONC : on exige la PRÉSENCE de la bonne forme, qui n'a aucune surface de faux positif.
#    Tout prompt qui parle de « new TextRun » doit contenir « children: [new TextRun ». Un
#    retour à « run: » supprime cette chaîne et est attrapé ; un prompt neuf qui prescrirait
#    « run: » ne la contiendrait pas davantage. Sans réseau, instantané.
if [ -f "$ROOT/jobs_config.json" ]; then
  PR_OUT="$CUR/prompts_textrun.txt"
  env -i $PY - "$ROOT/jobs_config.json" > "$PR_OUT" 2>&1 <<'PYPR'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
manque = [j["id"] for j in d["jobs"]
          if "new TextRun" in j["prompt"] and "children: [new TextRun" not in j["prompt"]]
if manque:
    print("\n".join(sorted(manque)))
PYPR
  if [ -s "$PR_OUT" ]; then
    echo "▶ Prompts des jobs — LA FORME « children: [new TextRun » MANQUE"
    sed 's/^/     /' "$PR_OUT"
    echo "  ✗ ce(s) prompt(s) parle(nt) de TextRun sans prescrire « children: ». Si la"
    echo "    consigne est « run: new TextRun », docx l'ignore en silence et le .docx produit"
    echo "    est un XML valide, lié, et VIDE — le contrôle d'intégrité ne l'attrape qu'avec"
    echo "    l'assertion de volume ajoutée le 17/10/2026."
    exit 1
  else
    echo "  ✓ tout prompt parlant de TextRun prescrit « children: [new TextRun »"
  fi
fi

# ---- Qui aspire doit lire BORNÉ (19/10/2026) ----
# Un prompt qui appelle aspirer.py met une page sur disque ; s'il ne dit pas COMMENT la lire, la
# page entre entière en contexte. Mesuré : la consigne « sed -n, grep -n » du 18/10 était
# inapplicable (une page aspirée est une seule ligne), et le créneau suivant est passé de 59 % à
# 93 % du plafond. L'exigence est POSITIVE, comme celle de « children: » — on demande la présence
# de la bonne forme, pas l'absence des mauvaises, parce qu'une liste de formulations à exclure se
# mord elle-même (leçon du 17/10).
# ⚠ Borne : seuls les prompts qui aspirent sont concernés — aujourd'hui rbpp-pipeline, et lui
#   seul ; les huit autres sont muets sur aspirer.py, le garde y est inerte et le dit.
if [ -f "$ROOT/jobs_config.json" ]; then
  ASP_OUT="$CUR/prompts_lecture.txt"
  env -i $PY - "$ROOT/jobs_config.json" > "$ASP_OUT" 2>&1 <<'PYASP'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
aspirent = [j["id"] for j in d["jobs"] if "aspirer.py" in j["prompt"]]
manque = [j["id"] for j in d["jobs"]
          if "aspirer.py" in j["prompt"] and "lire_page.py --autour" not in j["prompt"]]
if manque:
    print("  x ce(s) prompt(s) aspirent une page sans prescrire de lecture bornée :")
    print("    " + ", ".join(sorted(manque)))
    print("    sans « lire_page.py --autour », la page entre ENTIÈRE en contexte — c'est le")
    print("    passage de 59 % à 93 % du plafond mesuré sur rbpp-pipeline le 19/10/2026.")
    sys.exit(1)
print("  ✓ tout prompt qui aspire une page prescrit « lire_page.py --autour » (%s)"
      % (", ".join(sorted(aspirent)) if aspirent else "aucun prompt n'aspire — garde INERTE"))
# 🔗 20/10/2026 — et tout prompt qui TESTE des URL doit en rendre le décompte. Exigence POSITIVE
#    sur la forme exacte que le contrôle relève : sans elle, un lien jeté sur un 000 reste
#    invisible, puisqu'un livrable ne garde pas trace de ce qu'il n'a pas cité.
teste = [j["id"] for j in d["jobs"] if '-w "%{http_code}"' in j["prompt"]]
sans = [j["id"] for j in d["jobs"]
        if '-w "%{http_code}"' in j["prompt"] and "🔗 Liens : N testés" not in j["prompt"]]
if sans:
    print("  x ce(s) prompt(s) testent des URL sans prescrire le décompte des écartées :")
    print("    " + ", ".join(sorted(sans)))
    print("    la ligne « 🔗 Liens : N testés · X retenus · Y écartés (codes : …) » est la SEULE")
    print("    trace d'un lien jeté sur un 000 — le livrable n'en garde aucune.")
    sys.exit(1)
print("  ✓ les %d prompt(s) qui testent des URL prescrivent le décompte des écartées" % len(teste))
# 👤 31/10/2026 — ET TOUT PROMPT QUI TESTE DES URL DOIT PRESCRIRE LE CONTRÔLE DES NOMS PROPRES.
#    Né de la veille ai-act du 30/10 : tous les contrôles verts, trois noms propres faux, et aucune
#    passe du dépôt capable de le voir (B et B-FR n'apparient que ce qui est entre guillemets, B-NOM
#    ne juge que la cohérence interne, D ne cherche que des chiffres).
#    ⛔ LE PRÉDICAT EST STRUCTUREL, PAS UN COMPTE : « les prompts qui testent des URL », lu sur la
#    config — un « 5/5 » écrit en dur périmerait à la première suppression de job, ce qui a bloqué
#    TOUS les pushs du dépôt les 15, 22 et 23/10. Aujourd'hui : 5 prompts sur 5.
#    TROIS exigences, et aucune n'est redondante — c'est le sabotage qui le dit, pas la relecture :
#    ① l'APPEL, sans quoi le contrôle ne tourne pas ;
#    ② la LIGNE DU RÉCAPITULATIF au littéral, sans quoi le log ne garde AUCUNE trace du verdict —
#       le même trou que le décompte des liens comblait le 20/10 ;
#    ③ la BORNE DES PAGES NON LUES au littéral, sans quoi le prompt ferait corriger un nom à
#       l'aveugle sur une page que personne n'a pu lire — c'est la direction d'erreur la plus
#       coûteuse (un faux refus, ou pire : un nom JUSTE réécrit en faux).
EXIG = [("l'appel du contrôle",            "controle_noms_propres.py"),
        ("la ligne du récapitulatif",      "👤 Noms propres : N interrogés"),
        ("la borne des pages non lues",    "PAGES NON LUES")]
for lib, litt in EXIG:
    sans_np = [j["id"] for j in d["jobs"]
               if '-w "%{http_code}"' in j["prompt"] and litt not in j["prompt"]]
    if sans_np:
        print("  x ce(s) prompt(s) testent des URL sans porter %s (« %s ») :" % (lib, litt))
        print("    " + ", ".join(sorted(sans_np)))
        print("    le 30/10/2026 une veille est sortie avec TOUS les contrôles verts et trois noms")
        print("    propres faux : « Lara Comi », 0 occurrence sur les sept pages lisibles.")
        sys.exit(1)
# ④ et le script prescrit doit EXISTER — un prompt qui appelle un fichier absent est le défaut
#    de rattrapage_jobs.sh du 27/10, qui nommait trois jobs supprimés cinq jours plus tôt.
import os
CTRL = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "outils", "scripts",
                    "controle_noms_propres.py")
if not os.path.isfile(CTRL):
    print("  x les prompts prescrivent controle_noms_propres.py, qui N'EXISTE PAS : %s" % CTRL)
    sys.exit(1)
print("  ✓ les %d prompt(s) qui testent des URL portent le contrôle des noms propres, sa ligne de"
      % len(teste))
print("    récapitulatif et la borne des pages non lues — et le script existe")
PYASP
  rc=$?
  cat "$ASP_OUT"
  if [ "$rc" != "0" ]; then exit 1; fi
fi

# ---- LES LETTRES DE L'ARTICLE 5 §1 SONT-ELLES VERSÉES AU PROMPT, ET BIEN APPARIÉES ? (21/11/2026)
# Deux éditions de la série ai-act s'y sont trompées. Le 13/11/2026 écrivait « lit. h » et
# « lit. i », faux ET inversés. Le 15/11/2026 les avait justes et sa fiche demandait noir sur blanc
# de les reconduire. Le 20/11/2026 a produit un tableau de dix interdictions dont SEPT bases
# légales étaient fausses — une chaîne inventée « d · e · e bis · e ter · e quater », puis « f » et
# « g » donnés aux deux interdictions du 2 décembre 2026, lettres que l'article attribue à la
# reconnaissance des émotions au travail et à la classification biométrique. Le document a été
# corrigé le 21/11/2026 ; ce bloc est ce qui évite la troisième occurrence.
# ⛔ ET AUCUN CONTRÔLE DU DÉPÔT NE VOIT LA CLASSE : les trois axes de
#    controle_edition_precedente.py surveillent un défaut CORRIGÉ QUI REVIENT, jamais une
#    formulation JUSTE REMPLACÉE PAR UNE FAUSSE. Une consigne écrite dans une fiche n'est pas un
#    garde — c'est exactement ce que le 20/11 a démontré, la fiche du 15/11 ayant été ignorée.
# ⛔ LE PRÉDICAT EST STRUCTUREL, PAS UN ID NI UN COMPTE : « les prompts qui parlent de l'AI Act ET
#    de ses pratiques interdites ». Un id figé périme à la première suppression de job, ce qui a
#    bloqué TOUS les pushs les 15, 22 et 23/10. Aujourd'hui 1 prompt sur 6, et les deux chaînes du
#    prédicat PRÉEXISTAIENT au bloc versé — mesuré, donc le prédicat n'est pas satisfait par lui.
# ⛔ LES EXIGENCES SONT POSITIVES. On ne teste PAS l'absence de « e bis » : le prompt, le témoin et
#    la consignation écrivent tous les trois cette chaîne pour en parler, et un garde négatif se
#    mord lui-même — le défaut du 17/10 sur « run: new TextRun », corrigé ce jour-là en exigeant la
#    PRÉSENCE de la bonne forme, qui n'a aucune surface de faux positif.
# ⛔ ON EXIGE LE LITTÉRAL, ET C'EST DIT : prouver l'EFFET demanderait de lancer le job — claude -p,
#    du réseau, et un plafond déjà à 97 %. Même parti que le garde (2) de l'assertion de tableau
#    ci-dessous et que desarmement_git.py (27/10).
# 🧪 DEUX APPELS, ET LE SECOND N'EST PAS DÉCORATIF : le VERDICT RÉEL sur jobs_config.json — une
#    alerte que personne ne lit n'existe pas (27/10) — ET le témoin figé, dont les bornes jouent
#    sur des prompts FABRIQUÉS (aucune propriété vivante dans le verdict, leçon du 17/11).
if [ -f "$ROOT/jobs_config.json" ] && [ -f "$ROOT/outils/scripts/non_regression/lettres_article5.py" ]; then
  echo "▶ Lettres de l'article 5 §1 versées au prompt ai-act (aucun réseau, 0,3 s)"
  A5_OUT="$CUR/lettres_article5.txt"
  # ① LE VERDICT RÉEL, sur la config du dépôt, et sa ligne est REMONTÉE.
  if env -i $PY "$ROOT/outils/scripts/non_regression/lettres_article5.py" --verdict \
       "$ROOT/jobs_config.json" > "$A5_OUT" 2>&1; then
    grep 'LETTRES DE L ARTICLE 5' "$A5_OUT"
  else
    cat "$A5_OUT"
    echo "  ✗ LES LETTRES DE L'ARTICLE 5 §1 NE SONT PLUS VERSÉES AU PROMPT, OU PLUS BIEN APPARIÉES."
    echo "    Le 20/11/2026 ce job a écrit SEPT bases légales fausses sur dix, dont la paire de sa"
    echo "    ligne d'action urgente : « f+g » désigne la reconnaissance des émotions et la"
    echo "    classification biométrique, applicables depuis le 2 février 2025, et non les deux"
    echo "    interdictions du 2 décembre 2026, qui sont (ba) et (bb). Mesuré au degré ① sur"
    echo "    artificialintelligenceact.eu/prohibited-ai-practices/, qui numérote lui-même sa liste."
    exit 1
  fi
  # ② LE TÉMOIN FIGÉ, et son garde de compte lit le DÉNOMINATEUR (bornes JOUÉES) — règle du 26/10.
  if env -i $PY "$ROOT/outils/scripts/non_regression/lettres_article5.py" >> "$A5_OUT" 2>&1; then
    tail -1 "$A5_OUT"
    ATTENDU_A5=15
    # ⚠️ ANCRE ROBUSTE À LA COLONNE ET SANS ACCENT : la dérive d'un libellé accentué a fait refuser
    #    TOUS les pushs le 04/11, et un motif exigeant « un caractère PUIS une espace » rendait
    #    LU vide sur une ligne commençant en colonne 1. La borne ⑮ du témoin applique CE motif,
    #    lu dans CE fichier, à la ligne qu'il imprime RÉELLEMENT.
    LU_A5=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes des lettres de l article 5.*/\2/p" "$A5_OUT")
    if [ "$LU_A5" != "$ATTENDU_A5" ]; then
      echo "  ✗ ${LU_A5:-0} borne(s) jouée(s), $ATTENDU_A5 attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_A5 à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$A5_OUT" | head -9
    echo "  ✗ LE TÉMOIN DES LETTRES DE L'ARTICLE 5 NE TIENT PLUS. Ce qu'il garde : la table mesurée"
    echo "    (a à h, puis ba et bb), l'appariement de CHAQUE lettre à son sujet ENTRE sa propre"
    echo "    désignation et la suivante — la présence des deux chaînes quelque part ne prouve aucun"
    echo "    appariement —, la section lue en premier comme emplacement, et le fait que cette"
    echo "    section reste un FAIT et non une PROCÉDURE : un tour de plus coûte ~3,3 % sur ce job."
    exit 1
  fi
fi

# ---- LES FAITS ACQUIS DE LA SÉRIE iMac SONT-ILS VERSÉS AU PROMPT, ET BIEN APPARIÉS ? (22/11/2026)
# Le 22/11/2026, DEUX faits justes se sont défaits dans la même journée, sur la même série.
# ① Le prix US de lancement : la fiche du 15/11 portait « $1,499 » au degré ① (MacRumors 06/11) ;
#    le document du créneau de 8h03 a écrit « 1 299 $ », chiffre ABSENT des deux articles — mesuré,
#    `1,299` à zéro occurrence, et l'article 9to5Mac du 27/10 ne contient qu'UN SEUL « $ », 1,499.
# ② La référence à 2 219 € : le document de 8h03 l'avait JUSTE (256 Go, 4 ports, nano-texturé) ; le
#    rattrapage de 14h10 l'a republiée en « 512 Go », quand le comparateur écrit 34 FOIS
#    « M6 12 cœurs, 16 Go, SSD 256 Go, 4 ports USB » à ce prix. Ce qui distingue cette référence
#    n'est pas le stockage, c'est le verre nano-texturé.
# ③ Et la cause commune des noms non retrouvés du matin est la RACINE DE SITE : l'édition du 15/11
#    citait les deux ARTICLES, celle du 22/11 a cité « macrumors.com » et « 9to5mac.com » tout
#    court — une page d'accueil du jour ne porte pas un fait publié trois semaines plus tôt.
# ⛔ ET AUCUN CONTRÔLE DU DÉPÔT NE VOIT LA CLASSE : les trois axes de
#    controle_edition_precedente.py surveillent un défaut CORRIGÉ QUI REVIENT, jamais une justesse
#    QUI SE DÉFAIT. Une consigne écrite dans une fiche n'est pas un garde — leçon du 20/11 sur
#    ai-act, payée une seconde fois le 22/11 sur imac, deux jours plus tard.
# ⛔ LE PRÉDICAT EST STRUCTUREL, PAS UN ID NI UN COMPTE : « les prompts qui suivent l'iMac ET les
#    tout-en-un ». Un id figé périme à la première suppression de job, ce qui a bloqué TOUS les
#    pushs les 15, 22 et 23/10. Aujourd'hui 1 prompt sur 6, et les deux chaînes du prédicat
#    PRÉEXISTAIENT au bloc versé (première phrase du prompt) — le prédicat n'est pas satisfait
#    par lui, c'est mesuré.
# ⛔ LES EXIGENCES SONT POSITIVES. On ne teste PAS l'absence de « 1 299 $ » ni celle de « 512 Go » :
#    le prompt, le témoin et la consignation écrivent tous les trois ces chaînes pour en parler, et
#    un garde négatif se mord lui-même (défaut du 17/10 sur « run: new TextRun »). Le piège du
#    512 Go est donc attrapé par l'APPARIEMENT de 2 219 € à « nano-texturé », pas par une absence.
# ⛔ ON EXIGE LE LITTÉRAL, ET C'EST DIT : prouver l'EFFET demanderait de lancer le job — claude -p,
#    du réseau, et un plafond consommé à 99 % le jour même. Même parti que le garde (2) de
#    l'assertion de tableau ci-dessous, que desarmement_git.py (27/10) et que lettres_article5.py.
# 🧪 DEUX APPELS, ET LE SECOND N'EST PAS DÉCORATIF : le VERDICT RÉEL sur jobs_config.json — une
#    alerte que personne ne lit n'existe pas (27/10) — ET le témoin figé, dont les bornes jouent
#    sur des prompts FABRIQUÉS (aucune propriété vivante dans le verdict, leçon du 17/11).
if [ -f "$ROOT/jobs_config.json" ] && [ -f "$ROOT/outils/scripts/non_regression/faits_imac.py" ]; then
  echo "▶ Faits acquis de la série iMac versés au prompt (aucun réseau, 1,0 s)"
  FI_OUT="$CUR/faits_imac.txt"
  # ① LE VERDICT RÉEL, sur la config du dépôt, et sa ligne est REMONTÉE.
  if env -i $PY "$ROOT/outils/scripts/non_regression/faits_imac.py" --verdict \
       "$ROOT/jobs_config.json" > "$FI_OUT" 2>&1; then
    grep 'FAITS ACQUIS DE LA SERIE IMAC' "$FI_OUT"
  else
    cat "$FI_OUT"
    echo "  ✗ LES FAITS ACQUIS DE LA SÉRIE iMac NE SONT PLUS VERSÉS AU PROMPT, OU PLUS APPARIÉS."
    echo "    Mesuré au degré ① le 22/11/2026 : \$1,499 = 10 cœurs · \$1,699 = 12 cœurs ·"
    echo "    \$1,449 = éducation · 1 799 € = 10c/10c · 2 219 € = verre NANO-TEXTURÉ, SSD 256 Go."
    echo "    Les deux faits ci-dessus ont été écrits justes puis refaits faux le même jour, et"
    echo "    la relecture d'édition ne voit pas une justesse qui se défait."
    exit 1
  fi
  # ② LE TÉMOIN FIGÉ, et son garde de compte lit le DÉNOMINATEUR (bornes JOUÉES) — règle du 26/10.
  if env -i $PY "$ROOT/outils/scripts/non_regression/faits_imac.py" >> "$FI_OUT" 2>&1; then
    tail -1 "$FI_OUT"
    ATTENDU_FI=19
    # ⚠️ ANCRE ROBUSTE À LA COLONNE ET SANS ACCENT : la dérive d'un libellé accentué a fait refuser
    #    TOUS les pushs le 04/11. La borne ⑰ du témoin applique CE motif, lu dans CE fichier, à la
    #    ligne qu'il imprime RÉELLEMENT — jamais une copie des deux côtés (règle du 15/10).
    LU_FI=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes des faits acquis de la serie imac.*/\2/p" "$FI_OUT")
    if [ "$LU_FI" != "$ATTENDU_FI" ]; then
      echo "  ✗ ${LU_FI:-0} borne(s) jouée(s), $ATTENDU_FI attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_FI à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$FI_OUT" | head -9
    echo "  ✗ LE TÉMOIN DES FAITS ACQUIS DE LA SÉRIE iMac NE TIENT PLUS. Ce qu'il garde : les cinq"
    echo "    faits mesurés, l'appariement de CHAQUE désignation à son sujet ENTRE sa propre"
    echo "    désignation et la suivante — la présence des deux chaînes quelque part ne prouve"
    echo "    aucun appariement —, la section lue en premier comme emplacement, les deux ARTICLES"
    echo "    datés au lieu des racines de site, et le fait que cette section reste un FAIT et non"
    echo "    une PROCÉDURE : un tour de plus coûte ~1,5 % sur ce job, à 99 % de son plafond."
    exit 1
  fi
fi

# ---- UNE TAILLE BRUTE EST UNE PROPRIÉTÉ DE LA REQUÊTE, PAS DE LA PAGE (02/12/2026) ----------
# POURQUOI. Le 02/12/2026 j'ai « corrigé » un chiffre JUSTE. La veille SERAFIN-PH du jour écrivait
# que handicap.gouv.fr rend « 244 octets bruts » ; j'ai sondé la même page, lu 5 127, et conclu que
# le document se trompait. LES DEUX ÉTAIENT JUSTES — même URL, même instant, même faisceau, seul
# l'agent de navigateur changeant : -A "Mozilla/5.0" → 244 octets · l'UA d'aspirer.py → 5 127.
# Facteur 21. Le gabarit anti-automate embarque un identifiant de session et s'étoffe avec l'UA :
# sa taille BRUTE est une propriété de la REQUÊTE. La seule grandeur comparable d'un outil à
# l'autre est le compte de CARACTÈRES UTILES — 93 dans les deux sondes.
# ⛔ ET LA CONSIGNATION PORTAIT LA MÊME ERREUR DANS L'AUTRE SENS : la rétractation du 20/11 (« pas
#    de second gabarit plus petit ») était fausse — ce gabarit EXISTE, c'est la réponse à l'UA court.
# 🛡 CE QUI EST GARDÉ est l'invariant MÉCANIQUE sous la règle : une seule valeur d'UA chez tous les
#    sondeurs ET dans tous les `-A` prescrits par les prompts. Sans elle, deux chiffres du même
#    pipeline sont incomparables — et AUCUN prompt ne demande une taille à curl (mesuré : les 6
#    lisent `%{http_code}` seul), donc le job a mesuré ses octets avec l'UA de SON prompt.
# 📊 ÉTAT MESURÉ AVANT LE GESTE : sondeurs 7, UNE valeur (len 111) — cette moitié est PRÉVENTIVE et
#    c'est dit ; prompts 11 occurrences dans 6 jobs, DEUX valeurs (7 courts + 4 longs), TROIS
#    prompts portant les deux. Verdict réel : exit 1 · 6 écarts → exit 0 · 0 écart au versement.
# ⛔ L'ALIGNEMENT EST MESURÉ SUR SON RISQUE : la commande des prompts ne lit que le CODE — 15 hôtes
#    des plus cités du corpus, 30 sondes séquentielles espacées de 7 s, 0 code différent.
# 🧪 DEUX APPELS, ET LE SECOND N'EST PAS DÉCORATIF : le VERDICT RÉEL sur le dépôt — une alerte que
#    personne ne lit n'existe pas (27/10) — ET le témoin figé, dont tout le spécimen est FABRIQUÉ
#    en tempfile (leçon du 17/11 : une borne dont le spécimen est une propriété vivante périme).
if [ -f "$ROOT/jobs_config.json" ] && [ -f "$ROOT/outils/scripts/non_regression/ua_concordance.py" ]; then
  echo "▶ Concordance des agents de navigateur — une taille brute est une propriété de la requête (aucun réseau, 3,3 s)"
  UA_OUT="$CUR/ua_concordance.txt"
  # ① LE VERDICT RÉEL, sur les scripts ET la config du dépôt, et sa ligne est REMONTÉE.
  if env -i $PY "$ROOT/outils/scripts/non_regression/ua_concordance.py" --verdict \
       "$ROOT/jobs_config.json" "$ROOT/outils/scripts" > "$UA_OUT" 2>&1; then
    grep 'UA DES SONDES' "$UA_OUT"
  else
    cat "$UA_OUT"
    echo "  ✗ DEUX AGENTS DE NAVIGATEUR COEXISTENT : deux chiffres d'octets du pipeline ne sont"
    echo "    plus comparables. Mesuré le 02/12/2026 sur handicap.gouv.fr, même instant, même"
    echo "    faisceau : -A \"Mozilla/5.0\" rend 244 octets, l'UA d'aspirer.py 5 127 — facteur 21,"
    echo "    les DEUX justes. C'est cet écart qui a fait « corriger » un chiffre juste."
    echo "    Aligne sur l'UA d'aspirer.py (c'est lui qui aspire le texte que les contrôles lisent)."
    exit 1
  fi
  # ② LE TÉMOIN FIGÉ, et son garde de compte lit le DÉNOMINATEUR (bornes JOUÉES) — règle du 26/10.
  if env -i $PY "$ROOT/outils/scripts/non_regression/ua_concordance.py" >> "$UA_OUT" 2>&1; then
    tail -1 "$UA_OUT"
    ATTENDU_UA=17
    # ⚠️ ANCRE ROBUSTE À LA COLONNE ET SANS ACCENT : la dérive d'un libellé accentué a fait refuser
    #    TOUS les pushs le 04/11. La borne ⑯ du témoin applique CE motif, lu dans CE fichier, à la
    #    ligne qu'il imprime RÉELLEMENT — jamais une copie des deux côtés (règle du 15/10).
    LU_UA=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes de la concordance des UA.*/\2/p" "$UA_OUT")
    if [ "$LU_UA" != "$ATTENDU_UA" ]; then
      echo "  ✗ ${LU_UA:-0} borne(s) jouée(s), $ATTENDU_UA attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_UA à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$UA_OUT" | head -9
    echo "  ✗ LE TÉMOIN DE LA CONCORDANCE DES UA NE TIENT PLUS. Ce qu'il garde : le prédicat"
    echo "    STRUCTUREL (tout .py passant -A, tout -A d'un prompt) et non une liste — la borne ⑦"
    echo "    FABRIQUE un sondeur absent du dépôt et exige qu'il soit déjà couvert ; la lecture par"
    echo "    « ast » et non par motif, un -A en commentaire ou en docstring n'étant pas un appel ;"
    echo "    le fait qu'un UA NON LISIBLE soit DIT et non tu ; et que les deux écarts, sondeur et"
    echo "    prompt, soient nommés tous les deux."
    exit 1
  fi
fi

# ---- LA ROUTE D'ARCHIVE DES DEUX PAGES MURÉES DE handicap.gouv.fr (28/11/2026) --------------
# POURQUOI. `handicap.gouv.fr` sert un gabarit anti-automate AVANT le routage sur ses pages de
#    comité : `curl` et `aspirer.py` y rendent HTTP 200 · 93 caractères utiles, et l'outil de
#    récupération de page du job ne franchit pas davantage ce mur. L'étape 1 bis du prompt
#    prescrit pourtant de récupérer « la page de la réunion la plus récente » : le job y récolte
#    93 caractères, sans repli — et un 404 de cet hôte a répondu 200 derrière ce gabarit le 20/11.
# ⛔ ET AUCUNE CONSIGNE N'A TENU, TROIS FOIS : la fiche du 11/11 avait trouvé la route d'archive,
#    l'édition du 18/11 l'a reperdue, et celle du 25/11 — écrite à la main — a marqué le mur `✅`
#    au lieu de `⚠` alors que la fiche du 18/11 le prescrivait noir sur blanc. Règle du 21/11 :
#    une consigne écrite dans une fiche n'est pas un garde. Mécanisme nommé le 09/11 : le job
#    relit la note, jamais la fiche.
# 📊 LA ROUTE EST MESURÉE LE 28/11/2026 : les deux instantanés du 10/08/2026 rendent 5 861 et
#    7 332 caractères utiles à `aspirer.py` — au-dessus du plancher de 3 000 — et les 18
#    formulations lues au navigateur le 25/11 y reviennent TOUTES au degré ① ou ②.
# ⛔ ON EXIGE LE LITTÉRAL : prouver l'EFFET demanderait `claude -p`, du réseau et un plafond à
#    5 $. Même parti que le garde (2) de l'assertion de tableau (18/10), desarmement_git.py
#    (27/10), lettres_article5.py (21/11) et faits_imac.py (22/11).
# 🧪 DEUX APPELS, ET LE SECOND N'EST PAS DÉCORATIF : le VERDICT RÉEL sur jobs_config.json — une
#    alerte que personne ne lit n'existe pas (27/10) — ET le témoin figé, dont les bornes jouent
#    sur des prompts FABRIQUÉS (aucune propriété vivante dans le verdict, leçon du 17/11).
if [ -f "$ROOT/jobs_config.json" ] && [ -f "$ROOT/outils/scripts/non_regression/route_murs_serafin.py" ]; then
  echo "▶ Route d'archive des pages murées de handicap.gouv.fr (aucun réseau, 0,6 s)"
  RM_OUT="$CUR/route_murs_serafin.txt"
  # ① LE VERDICT RÉEL, sur la config du dépôt, et sa ligne est REMONTÉE.
  if env -i $PY "$ROOT/outils/scripts/non_regression/route_murs_serafin.py" --verdict \
       "$ROOT/jobs_config.json" > "$RM_OUT" 2>&1; then
    grep 'ROUTE D ARCHIVE DES MURS SERAFIN' "$RM_OUT"
  else
    cat "$RM_OUT"
    echo "  ✗ LA ROUTE D'ARCHIVE DES PAGES MURÉES N'EST PLUS VERSÉE AU PROMPT, OU PLUS APPARIÉE."
    echo "    Mesuré le 28/11/2026 : l'instantané 20260810045044 est celui du 14e comité"
    echo "    (5 861 car. utiles, « Camille Galliard-Minier »), le 20260810043921 celui du comité"
    echo "    du 18/11/2025 (7 332 car. utiles, « Charlotte Parmentier-Lecocq » et les six"
    echo "    critères). Sans cette route, le job récolte 93 caractères sur ses deux meilleures"
    echo "    sources, et un 200 de cet hôte ne prouve rien."
    exit 1
  fi
  # ② LE TÉMOIN FIGÉ, et son garde de compte lit le DÉNOMINATEUR (bornes JOUÉES) — règle du 26/10.
  if env -i $PY "$ROOT/outils/scripts/non_regression/route_murs_serafin.py" >> "$RM_OUT" 2>&1; then
    tail -1 "$RM_OUT"
    ATTENDU_RM=21
    # ⚠️ ANCRE ROBUSTE À LA COLONNE ET SANS ACCENT : la dérive d'un libellé accentué a fait refuser
    #    TOUS les pushs le 04/11. La borne ⑰ du témoin applique CE motif, lu dans CE fichier, à la
    #    ligne qu'il imprime RÉELLEMENT — jamais une copie des deux côtés (règle du 15/10).
    LU_RM=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes de la route d archive des murs serafin.*/\2/p" "$RM_OUT")
    if [ "$LU_RM" != "$ATTENDU_RM" ]; then
      echo "  ✗ ${LU_RM:-0} borne(s) jouée(s), $ATTENDU_RM attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_RM à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$RM_OUT" | head -9
    echo "  ✗ LE TÉMOIN DE LA ROUTE D'ARCHIVE NE TIENT PLUS. Ce qu'il garde : les deux URL"
    echo "    d'archive au littéral, l'appariement de chaque titre à SON horodatage et de chaque"
    echo "    compte à SON nom de ministre — les deux intitulés de portefeuille diffèrent et une"
    echo "    présence des chaînes quelque part ne prouve aucun appariement —, la section lue en"
    echo "    premier comme emplacement, la consigne de marquage « ⚠ jamais ✅ » que l'édition du"
    echo "    25/11 a enfreinte, et le fait que cette section reste un FAIT et non une PROCÉDURE :"
    echo "    un tour de plus coûte ~3,3 % sur ce job."
    exit 1
  fi
fi

# ---- LES FAITS ACQUIS SONT-ILS RECOPIÉS JUSTES DANS LE LIVRABLE ? (22/11/2026) --------------
# `faits_imac.py`, écrit le matin, garde que les faits mesurés sont VERSÉS AU PROMPT. Sa propre
# consignation dit ce qu'il ne peut pas garder : « il garde que les faits sont présents, placés et
# appariés dans le prompt ; il ne garde pas que le job les RECOPIE ». Ce bloc ferme l'autre moitié.
# 🔴 ET LE BALAYAGE DU CORPUS A CORRIGÉ MA CONSIGNATION DU MATIN MÊME : j'avais écrit que les deux
#    faits étaient « justes puis défaits dans la même journée ». Mesuré sur les 24 éditions : les
#    DEUX vivaient déjà FAUX dans l'édition PUBLIÉE du 15/11 — « M6 · 12c · 16 Go · 512 Go +
#    nano-texturé → 2 219 € », et « Prix US au lancement : 1 299 $ » DEUX FOIS, attribué à 9to5Mac
#    et marqué « ✅ HTTP 200 ». Le document de 8h03 n'a donc rien défait : il a RECONDUIT le premier
#    et CORRIGÉ le second ; c'est le rattrapage de 14h10 qui est revenu au 512 Go de N-1.
# ⛔ ET AUCUN AXE DE controle_edition_precedente.py NE POUVAIT PARLER : ses trois axes partent du
#    JOURNAL DES CORRECTIONS de N-1, et le 15/11 n'a jamais été corrigé — il n'y avait aucune
#    correction à voir se défaire. C'est « le juste se défait » (21/11) d'un cran en arrière : un
#    FAUX QUI N'A JAMAIS ÉTÉ CORRIGÉ se reconduit sans que rien ne le dise.
# ⛔ NON BLOQUANT, et pas par prudence vague : le motif juge un CONTENU (14/10), et les deux
#    éditions qu'il signale sont PUBLIÉES et non corrigées — bloquant, il refuserait tout push qui
#    les touche. D'où DEUX exigences de ligne et une borne qui exige exit 0 même quand il alerte.
# ⛔ LE DISCRIMINANT « M6 DANS LE LIBELLÉ » EST MESURÉ NÉCESSAIRE : la grille M4 porte LÉGITIMEMENT
#    512 Go à 2 219 €, et l'édition du 15/11 l'écrit juste. La borne ② l'épingle.
# 📊 BALAYAGE DES 24 ÉDITIONS : 15 lignes de grille M6 lues, 3 signalées · 2 prix en dollars lus,
#    2 signalés · 0 FAUX POSITIF. Les cinq signalements sont des défauts RÉELS, dont trois dans une
#    édition publiée le 15/11 et deux dans celle du 22/11.
# 🧪 DEUX APPELS : le VERDICT RÉEL sur le corpus imac — une alerte que personne ne lit n'existe pas
#    (27/10) — ET le témoin figé, dont les `.docx` sont FABRIQUÉS (rien de vivant dans le verdict :
#    les 5 signalements disparaîtraient à la première correction, et un compte attendu sur le dépôt
#    périmerait tout seul en bloquant TOUS les pushs, ce qui est arrivé les 15, 22, 23/10 et 04/11).
if [ -d "$ROOT/sources/veille/imac" ] && [ -f "$ROOT/outils/scripts/controle_faits_imac.py" ]; then
  echo "▶ Faits acquis recopiés dans les livrables iMac (aucun réseau, 6 s)"
  FL_OUT="$CUR/faits_livrable.txt"
  # ① LE VERDICT RÉEL sur le corpus, et ses lignes sont REMONTÉES. Il sort toujours en 0.
  env -i $PY "$ROOT/outils/scripts/controle_faits_imac.py" "$ROOT"/sources/veille/imac/*.docx(N) \
       > "$FL_OUT" 2>&1
  grep 'FAIT ACQUIS CONTREDIT' "$FL_OUT" | sed 's/^/  ⚠/'
  grep 'FAITS ACQUIS DANS LE LIVRABLE' "$FL_OUT"
  # ② LE TÉMOIN FIGÉ, et son garde de compte lit le DÉNOMINATEUR (bornes JOUÉES) — règle du 26/10.
  if env -i $PY "$ROOT/outils/scripts/non_regression/faits_livrable_imac.py" >> "$FL_OUT" 2>&1; then
    tail -1 "$FL_OUT"
    ATTENDU_FL=27
    LU_FL=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes des faits acquis dans le livrable imac.*/\2/p" "$FL_OUT")
    if [ "$LU_FL" != "$ATTENDU_FL" ]; then
      echo "  ✗ ${LU_FL:-0} borne(s) jouée(s), $ATTENDU_FL attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_FL à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$FL_OUT" | head -9
    echo "  ✗ LE TÉMOIN DES FAITS ACQUIS DANS LE LIVRABLE NE TIENT PLUS. Ce qu'il garde : la grille"
    echo "    M6 mesurée au ① (2 439 € est la SEULE référence à 512 Go, et elle porte 24 Go), les"
    echo "    trois prix US de lancement, le discriminant « M6 dans le libellé » — sans lequel la"
    echo "    ligne M4 à 2 219 € / 512 Go, qui est JUSTE, serait accusée —, le stockage lu dans le"
    echo "    libellé SEUL, le fait que le motif reste NON BLOQUANT, et la concordance entre la"
    echo "    grille du contrôle et les faits versés au prompt, qui ne s'importent pas l'un l'autre."
    exit 1
  fi
fi

# ---- LES ASSERTIONS DE TABLEAU DES PROMPTS, ET LA PREUVE QU'ELLES MORDENT (18/10/2026) ----
# Le 18/10/2026 la veille iMac a livré ZÉRO tableau Word pour 38 lignes à barres verticales : ses
# trois tableaux de prix étaient des paragraphes séparés par « | ». Le contrôle d'intégrité que le
# prompt impose a répondu « OK — XML conforme, 12 lien(s), 99 paragraphe(s) de texte (marge 87) » :
# il vérifie l'XML, les balises, les liens et le VOLUME de texte, jamais un tableau. C'est la même
# forme que l'incident du 17/10 — un contrôle qui dit OK sur un document dégradé —, un cran moins
# grave : là le corps avait disparu, ici c'est la mise en forme.
# 🔴 DEUX PROMPTS, DEUX PLANCHERS, CHACUN MESURÉ SUR SA PROPRE SÉRIE.
#    · imac-veille, plancher 2 : sur ses 19 éditions, les 15 consécutives du 19/07 au 11/10 portent
#      3 à 6 tableaux (médiane 4, minimum 3) ; les trois seules autres à zéro datent des 14/06,
#      21/06 et 13/07, avant la stabilisation du format. Plancher à 2 et non à 3 parce que le CR
#      ALLÉGÉ du prompt ne prescrit que les deux tableaux de prix de référence.
#    · rbpp-pipeline, plancher 1 ET BORNÉ AU CHEMIN « /rbpp/ » : sa structure ne nomme QU'UN
#      tableau (points clés), et le job a DEUX sorties — la note RBPP, et la note d'Étape 7 des
#      semaines sans nouvelle RBPP, qui part dans has-actualite/ où les 16 éditions du dépôt
#      n'ont aucun tableau. Non bornée, l'assertion refuserait une note d'Étape 7 conforme, et
#      c'est le chemin qu'a pris l'exécution du 12/10/2026. Coût historique assumé : 3 des 14
#      notes RBPP auraient été refusées, et les trois rendaient leurs points clés en liste.
#      Cause mécanique : ses DEUX lignes require n'importaient pas Table — corrigé le 18/10.
#    · serafin-ph-veille, plancher 3 : PORTAGE PRÉVENTIF, cette série n'a PAS eu l'incident — 27
#      éditions sur 27 portent des tableaux, minimum 4 atteint 14 fois, médiane 4, maximum 8.
#      Plancher à 3 et non à 4 pour deux raisons indépendantes : sa structure nomme explicitement
#      TROIS tableaux (sources, tableau de bord, points de vigilance), et la note allégée de semaine
#      creuse doit rester possible — l'édition du 14/10, semaine creuse assumée, porte ses 4.
# ⛔ ET LA MESURE INTERDIT DE LES PORTER AUX NEUF PROMPTS : les 21 veilles ai-act, les 16
#    has-actualite et les 8 rgpd n'ont AUCUN tableau — ai-act n'en prescrit aucun, c'est voulu — et
#    10 des 11 leçons entretien-motivationnel non plus. Ce serait 45 refus légitimes.
# 🧪 TROIS GARDES, ET AUCUN N'EST REDONDANT — LE SABOTAGE L'A MONTRÉ.
#    (1) le prompt doit PORTER l'assertion : « TABLEAUX MANQUANTS », x.count("<w:tbl>") et
#        « TableRow ». Exigence POSITIVE, comme celle de « children: », parce qu'une liste de
#        formulations à exclure se mord elle-même (leçon du 17/10).
#    (2) il doit porter SON PLANCHER AU LITTÉRAL (« if tbl < 2: », « if tbl < 3: »). Sans cette
#        exigence, ramener un plancher de 2 à 1 laissait les deux premiers témoins verts : un
#        témoin à 0 tableau reste refusé par un plancher à 1. C'est le trou que les mutants
#        borderline de serafin ferment par le comportement, et celui-ci par le texte.
#    (3) l'assertion EXTRAITE DU PROMPT — on appelle le contrôle, on ne le recopie pas (leçon du
#        15/10 sur l'auto-test de chercher.py) — jouée sur cinq témoins FIGÉS de
#        non_regression/temoins_tableaux/, chacun avec son CODE DE SORTIE **et** SA LIGNE :
#        imac 11/10 (5 tbl) → 0 « 5 tableau(x) » · imac 18/10 avant correction (0 tbl) → 1
#        « TABLEAUX MANQUANTS » · serafin 14/10 (4 tbl) → 0 « 4 tableau(x) » · mutant serafin à
#        3 tbl → 0 « 3 tableau(x) », qui doit être ACCEPTÉ (convention du 10/10 : un motif qu'on
#        resserre a besoin d'un témoin accepté) · mutant serafin à 2 tbl → 1.
#        Les deux mutants sont DÉRIVÉS d'une édition réelle par retrait des derniers <w:tbl>, et
#        c'est dit : ce ne sont pas des livrables, ce sont des bornes.
#        Les copies sont FIGÉES : une correction future d'un fichier publié ne peut pas périmer un
#        témoin — leçon du 15/10 sur le témoin vivant qui annote une propriété volatile.
# ⚠️ IL SORT EN 1 LUI-MÊME : la branche --docs remet STATUT=0 à l'entrée, donc un garde placé
#    avant elle qui se contenterait de STATUT=1 serait décoratif (leçon déjà payée).
if [ -f "$ROOT/jobs_config.json" ]; then
  TBL_OUT="$CUR/prompt_tableaux.txt"
  env -i $PY - "$ROOT/jobs_config.json" "$ROOT/outils/scripts/non_regression/temoins_tableaux" \
      > "$TBL_OUT" 2>&1 <<'PYTBL'
import json, os, re, subprocess, sys
CFG, TD = sys.argv[1], sys.argv[2]
ATTENDU = 20                     # nombre de témoins qui DOIVENT être joués
CAS = {
    "imac-veille": ("if tbl < 2:", [
        ("conforme_2026-10-11_veille_imac_5_tableaux.docx", 0, "5 tableau(x)"),
        ("sans_tableau_2026-10-18_veille_imac.docx", 1, "TABLEAUX MANQUANTS")]),
    "serafin-ph-veille": ("if tbl < 3:", [
        ("conforme_2026-10-14_veille_SERAFIN-PH_4_tableaux.docx", 0, "4 tableau(x)"),
        ("mutant_SERAFIN-PH_3_tableaux_doit_passer.docx", 0, "3 tableau(x)"),
        ("mutant_SERAFIN-PH_2_tableaux_doit_etre_refuse.docx", 1, "TABLEAUX MANQUANTS")]),
    # rbpp-pipeline a DEUX chemins de sortie : la note RBPP, dont la structure prescrit un tableau
    # de points clés, et la note d'Étape 7 (semaine sans nouvelle RBPP) qui part dans
    # sources/veille/has-actualite/ et n'en prescrit AUCUN — les 16 éditions de cette série n'en
    # ont pas une. L'assertion est donc bornée au chemin « /rbpp/ », et le TROISIÈME témoin est un
    # témoin ACCEPTÉ qui épingle l'exemption : sans lui, rien n'empêcherait de retirer la borne
    # demain et de refuser une note d'Étape 7 conforme (convention du 10/10).
    "rbpp-pipeline": ("if rbpp and tbl < 1:", [
        ("rbpp/conforme_2026-04-26_veille_rbpp_troubles-schizophreniques_8_tableaux.docx", 0, "8 tableau(x)"),
        ("rbpp/sans_tableau_2026-06-06_veille_rbpp_autisme-recommandations.docx", 1, "TABLEAUX MANQUANTS"),
        ("has-actualite/exempt_2026-10-12_veille_has-actualite.docx", 0,
         "hors note RBPP, assertion de tableau non applicable")]),
}
# 🆕 24/12/2026 — LE PLANCHER DE LIENS, SUR LA MÊME ASSERTION ET LA MÊME TRANCHE EXTRAITE.
#    L'incident est celui de la série serafin elle-même, le 23/12 : ZÉRO relation hypertexte et
#    zéro adresse pour un récapitulatif annonçant « 9 testés · 9 retenus », et l'assertion a
#    répondu « OK — XML conforme, 0 lien(s), … » : elle comptait les liens sans les exiger.
#    Le plancher est à DEUX, et c'est le maximum à ZÉRO faux refus, mesuré sur les 37 éditions :
#    les 34 consécutives depuis le 24/04/2026 portent de 2 à 20 relations (médiane 6), le minimum
#    de 2 étant atteint le 08/07 et le 05/08 — un plancher à 3 refuserait ces deux-là. Les DEUX
#    seules éditions à zéro sont les 13/04 et 16/04/2026, qui écrivent leurs adresses en TEXTE
#    BRUT : ce sont de VRAIS défauts, comme les 3 notes RBPP qu'aurait refusées l'assertion de
#    tableau. Balayage dans les deux sens : 37/37 acceptées avant, 35 + 2 après, et les 2
#    refusées sont exactement celles-là.
# ⛔ NON PORTÉ AUX AUTRES PROMPTS, et c'est dit : imac prescrit lui aussi des liens, mais son
#    plancher demanderait sa propre mesure sur sa propre série. Non fait, non ordonné.
# ⚠️ CE QUE LE PLANCHER NE GARDE PAS : « liens » compte les RELATIONS déclarées, pas les liens
#    SERVIS — deux relations qu'aucun <w:hyperlink> ne sert passeraient. Mesuré : 0 relation
#    orpheline sur les 37, donc la fermer serait préventif.
# 🆕 24/12/2026, second geste — PORTÉ À imac-veille, PLANCHER 4, MESURÉ SUR SA PROPRE SÉRIE.
#    Ce prompt portait DÉJÀ un « if liens == 0 » qui a refusé l'édition du 22/11/2026 — run coupé
#    à 105 % de son plafond, 5 056 caractères, ZÉRO hyperlien. ⚠️ ET LE PLANCHER DE 4 NE CHANGE
#    RIEN DE MESURABLE : sur les 28 éditions, aucune ne porte 1, 2 ni 3 relations — la
#    distribution saute de 0 à 4 —, donc il refuse EXACTEMENT le même ensemble que le test à
#    zéro, et le balayage le prouve dans les deux sens (22 acceptées · 6 refusées avant ET après,
#    seul le message du 22/11 change). Le 4 est le maximum à zéro faux refus : les 27 autres
#    éditions portent de 4 à 25 relations, médiane 10, minimum atteint deux fois (14/06, 13/07).
# ⛔ CE QUI CHANGE RÉELLEMENT EST LE GARDE, ET C'EST MESURÉ : jusqu'ici, retirer la ligne du
#    prompt imac laissait CE BLOC VERT (rc=0) — aucune borne ne la gardait, alors que le plancher
#    de serafin l'était depuis le matin même.
# 🆕 24/12/2026, troisième geste — PORTÉ À ai-act-veille, PLANCHER 4, MESURÉ SUR SA PROPRE SÉRIE.
#    Ce prompt portait DÉJÀ un « if liens == 0 » qui a refusé l'édition du 13/11/2026 — HUIT
#    adresses écrites en TEXTE BRUT pour zéro relation, run à 5,0444 $ pour 5,00 $ (101 %),
#    78 tours, mort en stop_reason=tool_use. ⚠️ ET LE PLANCHER DE 4 NE CHANGE RIEN DE MESURABLE :
#    sur les 31 éditions, aucune ne porte 1, 2 ni 3 relations — la distribution saute de 0 à 4 —,
#    donc il refuse EXACTEMENT le même ensemble que le test à zéro, et le balayage le prouve dans
#    les deux sens (30 acceptées · 1 refusée avant ET après, seul le message du 13/11 change).
#    Le 4 est le maximum à zéro faux refus : les 30 autres éditions portent de 4 à 26 relations,
#    médiane 17, minimum atteint une fois (13/07/2026, note brève de 5 087 caractères).
# ⛔ CE QUI CHANGE RÉELLEMENT EST LA PORTÉE DU GARDE, ET C'EST MESURÉ : ce prompt était HORS DE
#    PORTÉE de ce bloc pour DEUX raisons indépendantes — ① il n'est pas dans CAS, qui ne nomme que
#    les prompts à assertion de TABLEAU, et la boucle ne visitait que CAS ; ② son bloc d'intégrité
#    portait le marqueur « <chemin complet du .docx> » là où le harnais extrait par
#    « <chemin complet du .docx produit> », et il était le SEUL des sept dans ce cas — « un
#    prédicat qui ne reconnaît qu'une forme de ce qu'il cherche est aveugle aux autres » (11/11).
#    La boucle parcourt désormais CAS ∪ LIENS, et une borne de CONCORDANCE exige que tout prompt
#    portant une assertion d'intégrité l'expose par ce marqueur — c'est elle qui aurait nommé
#    ai-act avant aujourd'hui.
# ⛔ ET ai-act NE REÇOIT AUCUNE ASSERTION DE TABLEAU, sur mesure : ses éditions n'en ont longtemps
#    eu aucune. Les contrôles de tableau — dont « chaque require('docx') importe Table », que sa
#    ligne ne respecte PAS — restent donc bornés aux prompts de CAS ; les en sortir refuserait un
#    dépôt conforme, et un sabotage le prouve.
LIENS = {
    "ai-act-veille": ("if liens < 4:", [
        ("mutant_ai-act_4_liens_doit_passer.docx", 0, "4 lien(s)"),
        ("mutant_ai-act_3_liens_doit_etre_refuse.docx", 1, "LIENS MANQUANTS"),
        # l'INCIDENT RÉEL de CETTE série, figé : 0 lien, et cette série n'ayant AUCUNE assertion
        # de tableau, le plancher de liens est le SEUL motif qui puisse le refuser.
        ("sans_lien_2026-11-13_veille_ai-act.docx", 1, "LIENS MANQUANTS")]),
    "imac-veille": ("if liens < 4:", [
        ("mutant_imac_4_liens_doit_passer.docx", 0, "4 lien(s)"),
        ("mutant_imac_3_liens_doit_etre_refuse.docx", 1, "LIENS MANQUANTS"),
        # l'INCIDENT RÉEL de CETTE série, figé : 0 lien et 3 tableaux, donc il PASSE l'assertion
        # de tableau (plancher 2) et le SEUL motif qui le refuse est le plancher de liens.
        ("sans_lien_2026-11-22_veille_imac.docx", 1, "LIENS MANQUANTS")]),
    # 🔴 24/12/2026 — ET CETTE SÉRIE N'A AUCUN INCIDENT : LE PLANCHER EST PUREMENT PRÉVENTIF.
    #    Balayage des 7 leçons : 7 acceptées · 0 refusée AVANT comme APRÈS. Le 3 est le maximum à
    #    zéro faux refus — ce parcours porte 3 à 7 relations (médiane 5), minimum atteint UNE fois
    #    (leçon n°05) — et la bande qu'il ferme, 1 à 2, est vide sur les 192 leçons du dépôt,
    #    dont le minimum de genre est 3 (atteint dans cinq parcours). Faute d'incident réel, le
    #    troisième témoin est FABRIQUÉ et dit tel : 0 lien, l'état que l'ancien « if liens == 0 »
    #    attrapait — c'est lui, et lui seul, qui attrape un « if 0 < liens < 3 ».
    "neuropsychologie-lecon": ("if liens < 3:", [
        ("mutant_neuro_3_liens_doit_passer.docx", 0, "3 lien(s)"),
        ("mutant_neuro_2_liens_doit_etre_refuse.docx", 1, "LIENS MANQUANTS"),
        ("mutant_neuro_0_lien_doit_etre_refuse.docx", 1, "LIENS MANQUANTS")]),
    "serafin-ph-veille": ("if liens < 2:", [
        ("mutant_SERAFIN-PH_2_liens_doit_passer.docx", 0, "2 lien(s)"),
        ("mutant_SERAFIN-PH_1_lien_doit_etre_refuse.docx", 1, "LIENS MANQUANTS"),
        # l'INCIDENT RÉEL, figé : le .docx tel que le créneau du 23/12 l'a produit, 0 lien et
        # 4 tableaux — donc le SEUL motif qui le refuse est le plancher de liens (12/11 : mesurer
        # la contribution de chaque borne séparément).
        ("sans_lien_2026-12-23_veille_SERAFIN-PH.docx", 1, "LIENS MANQUANTS")]),
}
d = json.load(open(CFG, encoding="utf-8"))
prompts = {j["id"]: j["prompt"] for j in d["jobs"]}
ko, vus = 0, 0
# 🔴 BORNE DE CONCORDANCE (24/12/2026) — TOUT PROMPT QUI PORTE UNE ASSERTION D'INTÉGRITÉ DOIT
#    L'EXPOSER PAR LE MARQUEUR QUE CE BLOC EXTRAIT. Sans elle, un prompt écrit avec la graphie
#    courte du marqueur est HORS DE PORTÉE du garde sans que rien ne le dise : c'est l'état
#    d'ai-act-veille jusqu'au 24/12, mesuré — 6 prompts sur 7 extractibles, et le septième
#    silencieusement non gardé. L'assertion est identifiée par CE QU'ELLE FAIT (elle compte les
#    relations), le marqueur par ce que le harnais LIT — les deux prédicats sont distincts, donc
#    la borne peut échouer.
for jid, p in sorted(prompts.items()):
    tous = re.findall(r"python3 - <<'PY'\n(.*?)\nPY\n", p, re.S)
    integ = [b for b in tous if 'count("relationships/hyperlink")' in b]
    extr = [b for b in integ if "<chemin complet du .docx produit>" in b]
    if len(integ) == 1 and len(extr) != 1:
        print("  x le prompt %s porte une assertion d'intégrité que le harnais NE PEUT PAS" % jid)
        print("    extraire : son marqueur de chemin n'est pas « <chemin complet du .docx produit> »,")
        print("    donc aucune de ses bornes n'est jouée — un plancher y serait décoratif.")
        ko = 1
for jid in sorted(set(CAS) | set(LIENS)):
    cas, pl = CAS.get(jid), LIENS.get(jid)
    p = prompts.get(jid)
    if p is None:
        print("  o %s absent de la config — son assertion d'intégrité n'est plus gardée," % jid)
        print("    et ce n'est PAS une réussite : retire-la de CAS/LIENS si le job est supprimé.")
        ko = 1
        continue
    temoins = []
    if cas:
      plancher, temoins = cas[0], list(cas[1])
      for forme in ("TABLEAUX MANQUANTS", 'x.count("<w:tbl>")', "TableRow", plancher):
        if forme not in p:
            print("  x le prompt %s ne porte plus « %s » :" % (jid, forme))
            print("    l'assertion de tableau a sauté, ou son plancher a été déplacé.")
            ko = 1
    # 🔴 CHAQUE ligne require('docx') de CE prompt doit importer Table — et il peut y en avoir
    #    plusieurs : rbpp-pipeline en portait DEUX, toutes deux sans Table, et c'est la cause
    #    mécanique de ses trois notes sans tableau. Un « TableRow in p » ne suffit pas : il reste
    #    vrai si UNE SEULE des deux lignes est rétablie. On vérifie donc chaque occurrence.
    #    ⚠️ Borné aux prompts de CAS : ai-act-veille porte lui aussi une ligne incomplète, mais sa
    #    structure ne prescrit AUCUN tableau et ses 21 éditions n'en ont aucun — l'exiger de lui
    #    serait un faux refus.
      for m in re.finditer(r"const \{([^}]*)\} = require\('docx'\)", p):
        if "Table" not in m.group(1):
            print("  x le prompt %s porte une ligne require('docx') SANS Table :" % jid)
            print("    %s" % m.group(1).strip()[:100])
            print("    le générateur ne pourra pas construire les tableaux que la structure prescrit.")
            ko = 1
    if pl:
        temoins = temoins + pl[1]
    blocs = [b for b in re.findall(r"python3 - <<'PY'\n(.*?)\nPY\n", p, re.S)
             if "<chemin complet du .docx produit>" in b]
    if len(blocs) != 1:
        print("  x %d bloc(s) d'intégrité extractible(s) du prompt %s, 1 attendu" % (len(blocs), jid))
        ko = 1
        continue
    # 🔴 LES FORMES DU PLANCHER DE LIENS SONT EXIGÉES DANS LA TRANCHE EXTRAITE, PAS DANS LE
    #    PROMPT, et c'est un défaut mesuré le 24/12 : la justification du prompt imac CITE
    #    « if liens < 4: » et « LIENS MANQUANTS » pour en parler, donc chacune y figure DEUX fois
    #    et un test sur le prompt entier serait satisfait par sa propre documentation — la
    #    coquille citée qui s'immunise elle-même (27/10). ⚠️ Les formes de TABLEAU restent testées
    #    sur le prompt : mesuré, chacune y est unique dans les trois prompts, « TableRow » excepté,
    #    qui est vérifié à part sur les lignes require('docx').
    if pl:
        for forme in ("LIENS MANQUANTS", 'count("relationships/hyperlink")', pl[0]):
            if forme not in blocs[0]:
                print("  x l'assertion du prompt %s ne porte plus « %s » :" % (jid, forme))
                print("    le plancher de liens a sauté — un .docx sans adresse serait publié.")
                ko = 1
    for nom, att, ligne in temoins:
        doc = os.path.join(TD, nom)
        if not os.path.exists(doc):
            print("  x témoin de tableau manquant : %s" % nom)
            ko = 1
            continue
        vus += 1
        code = blocs[0].replace("<chemin complet du .docx produit>", doc)
        r = subprocess.run(["/usr/bin/python3", "-"], input=code, capture_output=True, text=True)
        sortie = (r.stdout + r.stderr).strip()
        if r.returncode != att:
            print("  x %s / témoin « %s » sort en %d au lieu de %d — %s"
                  % (jid, nom[:38], r.returncode, att, sortie[:80]))
            print("    " + ("L'ASSERTION NE MORD PLUS : un .docx sans ses tableaux serait publié."
                            if att else "L'ASSERTION MORD À TORT : une édition normale serait refusée."))
            ko = 1
        elif ligne not in sortie:
            print("  x %s / témoin « %s » sort bien en %d, mais SANS sa ligne « %s » :"
                  % (jid, nom[:38], att, ligne))
            print("    le code de sortie ne dit pas COMBIEN de tableaux ont été vus.")
            ko = 1
if vus != ATTENDU:
    print("  x %d témoin(s) de tableau joué(s), %d attendu(s) — rétablis temoins_tableaux/," % (vus, ATTENDU))
    print("    ou mets ATTENDU à jour si une assertion est retirée d'un prompt.")
    ko = 1
if not ko:
    print("  ✓ assertions de tableau (imac ≥ 2, serafin-ph ≥ 3, rbpp ≥ 1 hors Étape 7) et de liens")
    print("    (imac ≥ 4, serafin-ph ≥ 2, ai-act ≥ 4, neuropsychologie ≥ 3) : portées avec leur")
    print("    plancher, et elles mordent — %d/%d témoins" % (vus, ATTENDU))
    print("    figés, chacun avec sa ligne et son code de sortie")
sys.exit(ko)
PYTBL
  rc=$?
  cat "$TBL_OUT"
  if [ "$rc" != "0" ]; then exit 1; fi
fi

# ── 0 sexies. LA TOLÉRANCE « PAGE NON LUE » DU BLOC 5 BIS (25/10/2026)
# 🔴 QUATRIÈME INCIDENT DE LA MÊME CLASSE : UN TÉMOIN VIVANT DONT LE VERDICT DÉPEND D'UNE
#    PROPRIÉTÉ VOLATILE. Les 23 et 25/10/2026, promenade.imcce.fr est tombé — DNS résolu, aucune
#    réponse TCP, curl exit 28 AVEC et SANS le faisceau, donc ni TLS ni nous — et le bloc des
#    étapes 5 bis a déclaré « faux positif du contrôle » son témoin conforme d'astrologie n°10 :
#    « ⑦ PAGE SANS RÉPONSE, NON DÉCLARÉE (…/221.html : code 000 après 3 essais) ». Le document
#    n'avait pas changé d'un octet, le refus du contrôle était EXACT, et le harnais sortait en 1 :
#    LE HOOK REFUSAIT TOUS LES PUSHS DU DÉPÔT, exactement comme le motif ⑩ le 15/10 et comme le
#    témoin de supprimer_job.sh le 22/10. Mesuré au passage : pendant la panne, un seul passage du
#    contrôle astro prend 2 min 14 s au lieu de 11 s (3 essais × 40 s de --max-time).
#    🟢 La décision est prise AU HARNAIS, pas dans les contrôles : en production, ⑦ doit continuer
#    à refuser une page muette non déclarée. Ce qui est faux, c'est de lire ce refus comme la
#    RÉGRESSION D'UN DÉPÔT. Le duo n'est donc pas joué — et le harnais le DIT, il ne le tait pas.
#    Les bornes tournent sur un serveur HTTP local et un hôte .invalid (RFC 2606, qui ne
#    ⚠️ 31/12/2026 — et le compte n'est PLUS écrit ici : il valait « neuf » pour 24 bornes
#       depuis le 28/11, c'est-à-dire un littéral qui périme à chaque borne ajoutée. Le seul
#       compte qui décide est ATTENDU_TOL ci-dessous, et il est comparé au DÉNOMINATEUR.
#    résout jamais PAR NORME) : aucun tiers, donc cette garde-là ne peut pas périmer à son tour.
if [ -x "$NR/tolerance_page_morte.py" ]; then
  echo "▶ Auto-tests de la tolérance « page non lue » du bloc 5 bis (serveur local, aucun tiers)"
  TPM_OUT="$CUR/tolerance_page_morte_autotest.txt"
  if env -i $PY "$NR/tolerance_page_morte.py" --autotest > "$TPM_OUT" 2>&1; then
    tail -1 "$TPM_OUT"
    # même garde qu'ATTENDU_LIENS et ATTENDU_MARQ : un lot amputé passerait au vert, et c'est
    # L'EXCUSE qui décide si le refus d'un témoin bloque le push de tout le dépôt.
    ATTENDU_TOL=34
    LU_TOL=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de tolerance_page_morte.*/\1/p' "$TPM_OUT")
    if [ "$LU_TOL" != "$ATTENDU_TOL" ]; then
      echo "  ✗ ${LU_TOL:-0} borne(s) de tolérance jouée(s), $ATTENDU_TOL attendue(s) — un lot amputé"
      echo "    passerait au vert, et l'excuse pourrait s'élargir sans bruit."
      exit 1
    fi
  else
    grep '✗' "$TPM_OUT" | head -5
    echo "  ✗ LA TOLÉRANCE « PAGE NON LUE » A PERDU UNE BORNE — si elle excuse une page VIVANTE, un"
    echo "    vrai faux positif de contrôle passerait désormais pour une panne de réseau."
    exit 1
  fi
fi

# ── 0 septies. LA CLASSIFICATION DU BALAYAGE D'ADRESSES (25/10/2026)
# `balayer_adresses.py` est le seul outil du dépôt qui relise les adresses d'un livrable que
# PERSONNE n'a touché : les contrôles n'ouvrent que les pages du document qu'on leur donne, et le
# harnais ne voit que les documents d'un push. Le balayage lui-même n'est PAS câblé ici — une page
# tierce morte n'est pas une régression du dépôt, même raison que `--manques` — mais sa
# CLASSIFICATION est de la logique du dépôt, et elle encode la leçon du 18/10 :
# 🔴 UN DÉFAUT DE TLS NE DIT PAS QU'UNE PAGE EST MORTE. Mesuré le 25/10 sur quatre des vingt
#    injoignables du premier balayage, faisceau compris : exit 60 (certificat) pour
#    entretienmotivationnel.org, cité par 7 documents ; exit 35 (connexion TLS) pour
#    service-public.gouv.fr ; exit 28 (délai) pour media4.obspm.fr ; exit 6 (hôte non résolu) pour
#    davidstamile.com. Les quatre rendaient le même « 000 ». Classer les quatre pareil, c'était
#    écrire en face d'une page vivante qu'elle est morte — exactement ce que `has-sante.fr` a
#    coûté le 18/10 avant le faisceau. Seuls MORTE (404/410) et DNS (hôte disparu) condamnent.
if [ -x "$ROOT/outils/scripts/balayer_adresses.py" ]; then
  echo "▶ Auto-tests de la classification du balayage d'adresses (aucun tiers, 1 s)"
  BAL_OUT="$CUR/balayage_autotest.txt"
  if env -i $PY "$ROOT/outils/scripts/balayer_adresses.py" --autotest > "$BAL_OUT" 2>&1; then
    tail -1 "$BAL_OUT"
    # même garde qu'ATTENDU_LIENS, ATTENDU_MARQ et ATTENDU_TOL : le total est CALCULÉ depuis le lot,
    # donc un lot amputé imprimerait un « N/N » plus petit sans que rien ne refuse.
    # 🆕 05/11/2026 : 41 -> 72 avec le motif « FAÇADE ? » (31 bornes neuves, dont 7 qui doivent
    # être ACCEPTÉES et 5 de bout en bout sur un serveur HTTP LOCAL — aucun tiers, donc ce lot
    # ne peut pas périmer sur la panne d'un site, contrairement aux trois témoins qui ont bloqué
    # TOUS les pushs du dépôt les 15, 22 et 23/10). Et le sed lit désormais le DÉNOMINATEUR,
    # règle du 26/10 : un garde de compte doit lire les bornes JOUÉES, pas les réussies.
    # 🆕 20/11/2026 : 72 -> 90 avec le verdict « MUR ? » (18 bornes neuves, dont 11 qui doivent
    # être ACCEPTÉES et 3 de bout en bout sur le même serveur LOCAL). Mesuré ce jour-là :
    # handicap.gouv.fr sert son mur anti-automate AVANT le routage, donc un 404 répond 200 à
    # curl — « FACADE ? » le disait muet, il ne pouvait pas le dire MORT.
    # 🆕 20/11/2026, même jour : 90 -> 96 avec le JOURNAL AU FIL DES SONDES. Né de deux morts
    # silencieuses du balayage (200 puis 300 sondes sur 1 378, aucune exception au log) : le .tsv
    # ne s'écrivait QU'À LA FIN, donc 26 min de réseau étaient perdues en entier.
    ATTENDU_BAL=118
    LU_BAL=$(sed -n 's/.* \([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes de balayer_adresses.*/\2/p' "$BAL_OUT")
    if [ "$LU_BAL" != "$ATTENDU_BAL" ]; then
      echo "  ✗ ${LU_BAL:-0} borne(s) de classification jouée(s), $ATTENDU_BAL attendue(s) — un lot"
      echo "    amputé imprimerait un total plus petit et passerait au vert."
      exit 1
    fi
  else
    grep '✗' "$BAL_OUT" | head -5
    echo "  ✗ LA CLASSIFICATION DU BALAYAGE A PERDU UNE BORNE — un défaut de TLS pourrait redevenir"
    echo "    « lien mort », et on corrigerait des adresses vivantes ; ou un 2xx muet (gabarit de"
    echo "    parking, mur anti-automate, page rendue en JS) redeviendrait « VIVANTE »."
    exit 1
  fi
fi

# ── 0 septies bis. LA DÉCISION DE LA SONDE CPF CONTOURNEMENT (11/12/2026)
# `sonde_cpf_contournement.py` répond à une question de son propriétaire : la formation
# « Parcours Pratique renforcée » est-elle devenue finançable au CPF ? La sonde elle-même
# n'est PAS câblée ici — l'état du catalogue d'un tiers n'est pas une régression de ce
# dépôt, même raison que `balayer_adresses.py` et que `--manques`, et le 26/10 a montré
# qu'un hook long tue la connexion SSH du push. C'est sa LOGIQUE DE DÉCISION qui est gardée.
# 🔴 CE QU'ELLE ENCODE, ET QUI A ÉTÉ MESURÉ LE 11/12/2026 : l'hypothèse évidente — « l'offre
#    n'est pas au catalogue de l'État » — est FAUSSE. Elle y est depuis le 24/06/2026, état
#    Active, 1 960,00 € TTC, 37 h. Ce qui bloque tient en DEUX champs déposés par
#    l'organisme : `indicateurVisibiliteMoteur` à « Non », et une session sans dates. Une
#    offre n'est réservable que si les TROIS verrous sont levés — racine à 200, visibilité à
#    Oui, session datée — et AUCUN ne suffit seul : au 11/12 l'action est Active et son prix
#    déclaré, et elle n'est pourtant pas réservable. Les bornes ④ ⑤ ⑥ sont là pour que
#    personne ne ramène la décision à un seul champ.
# ⛔ DÉTECTION POSITIVE : un service muet refuse, il ne rend JAMAIS « rien n'a changé ».
#    Un garde satisfait par un état cassé est le défaut qui revient le plus ici.
# ⛔ AUCUN TIERS : les bornes de bout en bout tournent sur un serveur HTTP LOCAL, donc ce
#    lot ne peut pas périmer sur la panne d'un site ni sur une décision de Contournement.
if [ -x "$ROOT/outils/scripts/non_regression/cpf_contournement.py" ]; then
  echo "▶ La sonde CPF sait-elle encore dire « réservable » ? (serveur local, aucun tiers, 2,5 s)"
  CPF_OUT="$CUR/cpf_contournement.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/cpf_contournement.py" > "$CPF_OUT" 2>&1; then
    tail -1 "$CPF_OUT"
    # même garde qu'ATTENDU_BAL : le total est CALCULÉ depuis le lot, donc un lot amputé
    # imprimerait un « N/N » plus petit sans que rien ne refuse. Le sed lit le DÉNOMINATEUR.
    ATTENDU_CPF=34
    # ⚠️ L'ancre est ^[[:space:]]* et NON « .* » : la ligne du témoin commence en colonne 1,
    #    donc un « .* » suivi d'une espace ne l'apparie pas, LU_CPF reste vide et le bloc
    #    refuse un lot SAIN. C'est exactement le défaut du 04/11 sur ATTENDU_CT, refait ici
    #    au premier jet — et c'est la borne ㉞ du témoin qui le garde désormais, en LISANT
    #    ce sed dans ce fichier au lieu d'en reprendre une copie.
    LU_CPF=$(sed -n 's/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes de la sonde CPF.*/\2/p' "$CPF_OUT")
    if [ "$LU_CPF" != "$ATTENDU_CPF" ]; then
      echo "  ✗ ${LU_CPF:-0} borne(s) de la sonde CPF jouée(s), $ATTENDU_CPF attendue(s) — un lot"
      echo "    amputé imprimerait un total plus petit et passerait au vert."
      exit 1
    fi
  else
    grep '✗' "$CPF_OUT" | head -5
    echo "  ✗ LA DÉCISION DE LA SONDE CPF A PERDU UNE BORNE — une offre masquée pourrait être"
    echo "    déclarée réservable, ou un service muet rendu pour « rien n'a changé »."
    exit 1
  fi
fi

# ── 0 octies. LE FAISCEAU DE CERTIFICATS EST-IL COMPLET ? (26/10/2026)
# `ca_bundle.py` ne connaissait QU'UN intermédiaire, écrit en dur : celui que l'AIA du certificat
# de `has-sante.fr` désigne. Le 26/10, `cnsa.fr` est tombé du MÊME défaut — certificat réémis le
# 14/10/2026, chaîne intermédiaire absente, `curl` 60 sur les 38 documents qui citent la CNSA —
# mais avec un AUTRE émetteur, « Sectigo Qualified Website Authentication CA R39 ». Il a donc fallu
# un SECOND maillon, et le chemin en dur l'aurait ignoré en silence.
# 🔴 LE DÉFAUT QUE CES BORNES GARDENT EST EXACTEMENT CELUI-LÀ : un `.pem` déposé dans `ca/` et
#    jamais chargé. Rien ne l'aurait dit — ni une erreur, ni un `✗` : le faisceau se serait
#    reconstruit sans lui, et les pages de l'hôte concerné seraient restées « NON LUES », donc
#    indiscernables d'une citation absente. C'est le même angle mort qu'un lien écarté sur un 000.
# ⚠️ Aucun réseau, aucun tiers : ces bornes comparent le faisceau en cache à ce que `ca/` contient,
#    et exercent le VRAI `intermediaires()` en déplaçant `CA_DIR` vers une arborescence fabriquée.
#    Elles ne peuvent donc PAS périmer sur la panne d'un site — la leçon des 15, 22 et 23/10.
if [ -f "$ROOT/outils/scripts/ca_bundle.py" ]; then
  echo "▶ Auto-tests du faisceau de certificats (aucun réseau)"
  CAB_OUT="$CUR/ca_bundle_autotest.txt"
  # ⚠ PAS de pipe : « ... --autotest | tail -1 » testerait le code de `tail` (leçon du 15/10).
  if env -i $PY "$ROOT/outils/scripts/ca_bundle.py" --autotest > "$CAB_OUT" 2>&1; then
    tail -1 "$CAB_OUT"
    # même garde qu'ATTENDU_BAL, ATTENDU_TOL, ATTENDU_LIENS et ATTENDU_MARQ : le total est CALCULÉ
    # depuis le lot, donc un lot amputé imprimerait un « N/N » plus petit sans que rien ne refuse.
    ATTENDU_CA=6
    LU_CA=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du faisceau.*/\1/p' "$CAB_OUT")
    if [ "$LU_CA" != "$ATTENDU_CA" ]; then
      echo "  ✗ ${LU_CA:-0} borne(s) de faisceau jouée(s), $ATTENDU_CA attendue(s) — un lot amputé"
      echo "    imprimerait un total plus petit et passerait au vert."
      exit 1
    fi
  else
    grep '✗' "$CAB_OUT" | head -5
    echo "  ✗ LE FAISCEAU DE CERTIFICATS EST INCOMPLET — un intermédiaire versionné dans ca/ n'est"
    echo "    pas chargé. Les pages de l'hôte concerné redeviendraient « NON LUES » en silence,"
    echo "    et leurs sources seraient écartées sur un 000 qui ne dit rien de la page."
    exit 1
  fi
fi

# ── 0 decies. LES TROIS ÉTAPES 5 BIS SONDENT-ELLES AVEC LE FAISCEAU ? (26/10/2026)
#    Elles appelaient `curl` SANS `--cacert` quand tout le reste du dépôt le passe depuis le
#    18/10. Mesuré sur l'hôte même que `controle_psychopathologie.py` sonde — deux URL
#    `has-sante.fr/jcms/` citées par ses leçons : 000 · exit 60 sans le faisceau, 200 · exit 0
#    avec. ET LE DÉFAUT ÉTAIT SILENCIEUX : son motif (1) s'écrit `if pdfs and not any(…)`,
#    donc une page vide le rend INERTE — il ne refusait pas à tort, il ne voyait rien.
#    Le portage a rendu QUATRE refus exacts sur treize leçons (vérifiés à la main : 1 à 12 PDF
#    liés sur la page jcms, zéro dans les ressources du document).
#    ⚠️ Et le portage à `controle_ai_act.py` est PRÉVENTIF, il faut le dire : aucun de ses
#    22 documents ne cite un hôte où le faisceau change la réponse. Même honnêteté que le
#    portage préventif de l'assertion de tableau à `serafin-ph` le 18/10.
#    AUCUN RÉSEAU, 0,1 s — donc joué dans TOUS les modes, comme les auto-tests du faisceau.
if [ -f "$ROOT/outils/scripts/non_regression/faisceau_5bis.py" ]; then
  echo "▶ Témoin du faisceau dans les trois étapes 5 bis (aucun réseau)"
  CB5_OUT="$CUR/faisceau_5bis.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/faisceau_5bis.py" > "$CB5_OUT" 2>&1; then
    tail -1 "$CB5_OUT"
    # ⚠️ LE GARDE DE COMPTE N'EST PAS REDONDANT (23 et 24/10/2026, deux fois mesuré) : sans
    #    lui, retirer une borne du lot fait imprimer « ✓ 6/6 » et sortir en 0.
    ATTENDU_CB5=7
    LU_CB5=$(sed -n 's/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du faisceau des étapes 5 bis.*/\1/p' "$CB5_OUT")
    if [ "$LU_CB5" != "$ATTENDU_CB5" ]; then
      echo "  ✗ $LU_CB5 borne(s) tenue(s), $ATTENDU_CB5 attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_CB5 à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$CB5_OUT" | head -7
    echo "  ✗ UNE ÉTAPE 5 BIS SONDE SANS LE FAISCEAU DE CERTIFICATS — les pages de l'hôte"
    echo "    concerné rendraient 000, et le motif (1) de psychopathologie redeviendrait INERTE"
    echo "    au lieu de refuser : un défaut invisible, pas un faux refus."
    exit 1
  fi
fi

# ── 0 undecies. LE MOTIF (1) DE PSYCHOPATHOLOGIE RESTE-T-IL BORNÉ AUX PAGES DE RBPP ? (26/10/2026)
#    Le portage du faisceau, le matin même, a rendu ACTIF un motif inerte depuis le 18/10, et
#    devenu actif il a mordu sur un COMMUNIQUÉ DE PRESSE — il exigeait des ressources de la
#    leçon l'annexe thématique d'une page d'actualité. Borné à l'étiquette de type que chaque
#    page HAS se donne, mesurée sur les 17 pages jcms du corpus : `Recommandation de bonne
#    pratique` (9), `Communiqué de presse` (1), `Flash sécurité patient` (1), `Article HAS` (2),
#    aucune pour les 4 portails. Effet mesuré sur les 20 leçons : 0 verdict changé,
#    UNE SEULE raison de refus retirée (la leçon 07 reste en exit 1 sur son autre motif).
#    ⚠️ La borne ⑤ est la seule qui sépare ce bornage d'un `"…" in page` naïf, et la ⑨ est la
#    seule qui empêche de rendre l'exemption SILENCIEUSE — le défaut fermé le matin même.
#    🆕 27/10/2026 — IL GARDE AUSSI LE DÉCOMPTE DES EXEMPTIONS ET SON ALERTE. L'angle mort est
#    symétrique : un renommage du gabarit HAS rendrait TOUTES les pages exemptes et le motif
#    inerte. ⛔ Mais « 100 % d'exemptions » SEUL est un état légitime — mesuré, la leçon 17 ne
#    cite qu'une page à PDF, un Flash sécurité patient : 1 sur 1. L'alerte est donc « 100 %
#    ET aucune étiquette lue », signature du renommage, et sur les 11 visites de page à PDF du
#    corpus une étiquette a été lue 11 fois sur 11 → zéro fausse alerte mesurée. La borne ⑭
#    est celle qui doit être ACCEPTÉE : sans elle, rien n'empêche de faire crier l'alerte sur
#    un document conforme.
#    AUCUN RÉSEAU, témoins figés en HTML inline — joué dans TOUS les modes.
if [ -f "$ROOT/outils/scripts/non_regression/etiquette_has.py" ]; then
  echo "▶ Témoin de l'étiquette HAS — le motif (1) borné aux RBPP (aucun réseau)"
  ETQ_OUT="$CUR/etiquette_has.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/etiquette_has.py" > "$ETQ_OUT" 2>&1; then
    tail -1 "$ETQ_OUT"
    # ⚠️ LE GARDE LIT LE DÉNOMINATEUR, c'est-à-dire le nombre de bornes JOUÉES. Avec le
    #    numérateur, retirer une borne laissait « 9/9 » : défaut mesuré le 26/10 sur mes deux
    #    propres gardes (ATTENDU_CA et ATTENDU_CB5), les deux étaient décoratifs.
    ATTENDU_ETIQ=17          # 10 -> 17 le 27/10/2026 : 6 bornes du décompte des exemptions, + la remontée de l'alerte
    LU_ETIQ=$(sed -n "s/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de l'étiquette HAS.*/\1/p" "$ETQ_OUT")
    if [ "$LU_ETIQ" != "$ATTENDU_ETIQ" ]; then
      echo "  ✗ $LU_ETIQ borne(s) jouée(s), $ATTENDU_ETIQ attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_ETIQ à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$ETQ_OUT" | head -9
    echo "  ✗ LE MOTIF (1) DE PSYCHOPATHOLOGIE N'EST PLUS BORNÉ AUX PAGES DE RBPP — soit il"
    echo "    refusera une leçon pour un communiqué de presse, soit il est redevenu INERTE et"
    echo "    ne dira plus rien du tout. Les deux sens sont gardés ici — et depuis le 27/10 le"
    echo "    décompte des exemptions avec son alerte, dont la borne qui doit être ACCEPTÉE."
    exit 1
  fi
fi

# 🆕 03/11/2026 — B-FR LIT LE CORPS *ET* LE 📝 JOURNAL DES CORRECTIONS, ET SEULEMENT CE QUE
#    LE JOURNAL AFFIRME D'UNE PAGE. L'incident : le journal de la veille has-actualite du
#    02/11 citait « entre décembre 2026 et début de l'année 2028 » avec l'apostrophe DROITE là
#    où la page archivée porte la typographique — ① LITTÉRAL contre ④ ABSENT —, et AUCUN
#    contrôle ne pouvait le voir : 3 spans entre guillemets dans le corps, 11 dans les
#    journaux, B-FR en examinait 2. La reprise NAÏVE du journal ferait entrer 1 006 citations
#    neuves dans 161 documents, dont 183 capables de BLOQUER : ce sont les formulations
#    d'origine que le journal conserve par doctrine. Le discriminant mesuré est le TEMPS du
#    verbe — le présent dit ce que la PAGE porte, l'imparfait ce que le DOCUMENT portait.
#    ⛔ Et ces citations ne sont JAMAIS bloquantes : un balayage rétrospectif ne valide pas un
#    motif bloquant (règle du 14/10), et le journal est l'endroit où vivent les libellés
#    fautifs. Mesure sur les 22 documents affectés, relancés un par un avec le réseau :
#    0 bloquant changé, 0 compteur du corps changé, 0 ligne perdue.
#    Le bloc PORTE_JRN … porte_jrn est EXTRAIT du contrôle, pas recopié. AUCUN RÉSEAU.
if [ -f "$ROOT/outils/scripts/non_regression/corps_tronque.py" ]; then
  echo "▶ Corps tronqué par un marqueur — un VERT sur ce que les passes n'ont pas lu (aucun réseau, 1 s)"
  CT_OUT="$CUR/corps_tronque.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/corps_tronque.py" > "$CT_OUT" 2>&1; then
    tail -1 "$CT_OUT"
    # ⚠️ LE GARDE LIT LE DÉNOMINATEUR (bornes JOUÉES), jamais le numérateur — règle du 26/10.
    ATTENDU_CT=30
    # ⚠️ ANCRE ROBUSTE À LA COLONNE. Écrit « .* » devant, le motif exigeait un caractère PUIS une
    #    espace : la ligne du témoin commençant en colonne 1, LU_CT était VIDE et le garde
    #    refusait TOUS les pushs (mesuré le 04/11/2026, avant commit). La borne ⑮ du témoin
    #    applique désormais CE motif à SA propre ligne, pour que la classe ne revienne pas.
    LU_CT=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes du corps tronque.*/\2/p" "$CT_OUT")
    if [ "$LU_CT" != "$ATTENDU_CT" ]; then
      echo "  ✗ ${LU_CT:-0} borne(s) jouée(s), $ATTENDU_CT attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_CT à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$CT_OUT" | head -9
    echo "  ✗ LA GARDE DU CORPS TRONQUÉ NE TIENT PLUS. controle_attributions.py coupe le corps à la"
    echo "    PREMIÈRE occurrence de « Journal des corrections » : un marqueur qui NOMME cette"
    echo "    section — ce que la doctrine « corrige X » invite à écrire — coupe donc le corps avant"
    echo "    la vraie section, et TOUTES les passes rendent un VERT sur ce qu'elles n'ont pas lu."
    echo "    Mesuré le 04/11/2026 : 2 886 caractères lus sur 9 854, SPANS vide, A4 « (aucune) »"
    echo "    sans avoir lu la ligne fautive. L'ORDRE et la SOURCE sont la moitié de la garde :"
    echo "    « corps_plein » doit être capturé AVANT la coupe, et les spans calculés sur LUI."
    exit 1
  fi
fi

# ── 0 duodecies. UNE SOURCE DONNÉE POUR LUE QUI S'AVOUE SOUS LE PLANCHER (05/11/2026)
#    Le dépôt tient qu'au-dessous de 3 000 caractères utiles une page est une façade, et qu'une
#    mention absente y est INDISCERNABLE d'une mention non lue (12/10). Deux éditions en six
#    jours ont pourtant porté « ✅ » sur une ligne dont la remarque annonçait elle-même un compte
#    sous ce plancher : ai-act 30/10 (2 758 car., quand les 17/10 et 24/10 marquaient ⚠ LA MÊME
#    page) et SERAFIN-PH 04/11 (93 car., mur anti-automate). Aucun motif du dépôt ne regardait
#    la conjonction des deux cellules. ⛔ LE MOTIF EST NON BLOQUANT (règle du 14/10 : un
#    balayage rétrospectif ne valide pas un motif bloquant), donc il se garde par des EXIGENCES
#    DE LIGNE sur des jetons et un .docx FABRIQUÉS — aucun réseau, aucun tiers, rien de vivant.
#    Recensement avant câblage, sur les 328 documents : 2 lignes ajoutées, 0 code de sortie
#    changé — le motif n'imprime que, il ne refuse rien.
if [ -f "$ROOT/outils/scripts/non_regression/murs_lus.py" ]; then
  echo "▶ Source donnée pour lue sous le plancher de 3 000 caractères (aucun réseau, 0,3 s)"
  MUR_OUT="$CUR/murs_lus.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/murs_lus.py" > "$MUR_OUT" 2>&1; then
    tail -1 "$MUR_OUT"
    # ⚠️ LE GARDE LIT LE DÉNOMINATEUR (bornes JOUÉES), jamais le numérateur — règle du 26/10.
    #    Et l'ancre est robuste à la colonne : écrite « .* », elle exigerait un caractère PUIS
    #    une espace et rendrait VIDE sur une ligne en colonne 1 (mon défaut du 04/11). La borne
    #    ⑳ du témoin applique CE motif à SA propre ligne pour que la classe ne revienne pas.
    ATTENDU_MUR=21
    LU_MUR=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes de la source donnee pour lue.*/\2/p" "$MUR_OUT")
    if [ "$LU_MUR" != "$ATTENDU_MUR" ]; then
      echo "  ✗ ${LU_MUR:-0} borne(s) jouée(s), $ATTENDU_MUR attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_MUR à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$MUR_OUT" | head -9
    echo "  ✗ LE MOTIF « SOURCE DONNÉE POUR LUE SOUS LE PLANCHER » NE TIENT PLUS. Une ligne de"
    echo "    sources qui porte ✅ et dont une cellule annonce un texte utile sous 3 000"
    echo "    caractères se contredit dans sa propre ligne — ai-act 30/10 et SERAFIN-PH 04/11."
    echo "    Les trois bornes sont mesurées : ① seul ✅ est accusé (⚠, ⛔ et le repli ⛔/✅ sont"
    echo "    la marque HONNÊTE d'une façade) ; ② le compte doit être DANS la ligne du statut ;"
    echo "    ③ un compte ≥ 3 000 dans la MÊME cellule exempte — c'est la forme corrigée du"
    echo "    04/11, « 93 caractères … instantané d'archive (5 761 caractères) », qui doit passer."
    echo "    Et les marqueurs de correction sont écartés : ils CONSERVENT le libellé fautif."
    exit 1
  fi
fi

# ── 0 terdecies. UN NOMBRE ÉCRIT EN FIN DE PHRASE (06/12/2026)
#    La borne de droite de « ou_trouve_nombre() » s'écrivait « (?![\d.,]) ». Le point et la
#    virgule y sont pour une raison JUSTE — « 1,699 » ne doit pas être trouvé dans « 1,699.5 »,
#    qui est une AUTRE valeur — mais la classe ne distingue pas un séparateur décimal d'une
#    PONCTUATION, et « (?:[.,]0+)? » ne peut pas consommer un point suivi d'une espace. Un
#    nombre en fin de phrase était donc déclaré « absente des pages citées » alors que la page
#    LUE le porte. MESURÉ sur la veille imac du 06/12, page MacRumors du 06/11 : « starts at
#    $1,699. » et « starts at $1,449. » absents, « $1,499 for the model » trouvé — MÊME page,
#    MÊME phrase. Direction d'erreur la plus coûteuse : une réserve écrite sur un chiffre JUSTE,
#    ce que le défaut du 10/10 avait déjà fait faire une fois, dans la MÊME fonction.
#    🟢 La borne juste est un AFFAIBLISSEMENT STRICT : prouvé sur les 324 suffixes de deux
#    caractères, ZÉRO cas « ancienne trouve, neuve non ». La seule transition possible est
#    « absent → trouvé », PAR CONSTRUCTION — et c'est la preuve de non-régression, un balayage
#    des 341 documents demandant le réseau en séquentiel strict.
#    🔴 PORTÉ AUX TROIS SITES DE LA PASSE C2 LE MÊME JOUR, LE SOIR — voir « 0 quindecies ».
#    Ce bloc disait le matin « les TROIS sites de C2 ne sont PAS touchés : la même détente y rend
#    l'ACQUITTEMENT plus facile, direction du FAUX NÉGATIF ». Le MÉCANISME était juste et la
#    CONSÉQUENCE fausse : `ko_c2` entre dans « pb », donc c'est l'ÉCHEC de la recherche qui
#    REFUSE le push, et l'acquittement ajouté est VRAI. Le témoin recense les formes de
#    regard-avant et refuse une QUATRIÈME — les deux anciennes ayant quitté « CONNUES », il
#    refuse aussi un RETOUR à l'ancienne borne.
if [ -f "$ROOT/outils/scripts/non_regression/passe_d_fin_phrase.py" ]; then
  echo "▶ Passe D : un nombre écrit en FIN DE PHRASE (aucun réseau, 0,17 s)"
  PD_OUT="$CUR/passe_d_fin_phrase.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/passe_d_fin_phrase.py" > "$PD_OUT" 2>&1; then
    # ⚠️ ON REMONTE LES LIGNES DE MESURE, pas seulement le compte : une borne qui passe
    #    n'imprime rien, et « une alerte que personne ne lit n'existe pas » (27/10).
    grep -E "incident 06/12|monotonie :" "$PD_OUT"
    tail -1 "$PD_OUT"
    # ⚠️ LE GARDE LIT LE DÉNOMINATEUR (bornes JOUÉES), jamais le numérateur — règle du 26/10,
    #    et l'ancre est robuste à la colonne (mon défaut du 04/11, qui refusait tous les pushs).
    ATTENDU_PD=25
    LU_PD=$(sed -n "s/^[[:space:]]*PASSE D FIN DE PHRASE : \([0-9]\{1,\}\)\/\([0-9]\{1,\}\) borne.*/\2/p" "$PD_OUT")
    if [ "$LU_PD" != "$ATTENDU_PD" ]; then
      echo "  ✗ ${LU_PD:-0} borne(s) jouée(s), $ATTENDU_PD attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_PD à jour en disant pourquoi."
      exit 1
    fi
    # ⚠️ TROIS EXIGENCES DE LIGNE : une borne qui passe n'imprime rien, donc sans elles le log ne
    #    garde aucune trace de ce qui a été mesuré. Et elles ne sont pas redondantes avec le
    #    compte : un témoin amputé de ses PRINTS garderait son dénominateur.
    for L in "incident 06/12 : 1,699 et 1,449 en fin de phrase -> TROUVES" \
             "monotonie :" "recensement :"; do
      if ! grep -qF "$L" "$PD_OUT"; then
        echo "  ✗ la ligne « $L » n'est pas imprimée — le log ne garde plus trace de la mesure."
        exit 1
      fi
    done
  else
    grep '✗' "$PD_OUT" | head -9
    echo "  ✗ LA PASSE D NE VOIT PLUS UN NOMBRE ÉCRIT EN FIN DE PHRASE, ou la détente s'est élargie."
    echo "    La borne juste est « pas de chiffre, et pas de séparateur suivi d'un chiffre » : elle"
    echo "    accepte « \$1,699. » et refuse toujours « 1,699.5 », « 1,699,5 » et « 1,6995 »."
    echo "    Les deux constantes restent DISTINCTES : unifier FIN_VERSION à FIN_NOMBRE est un"
    echo "    DURCISSEMENT (« v18 » dans « v18,5 »), c'est-à-dire la direction qui AJOUTE des réserves."
    exit 1
  fi
fi

# ── 0 quaterdecies. UN NOMBRE TROUVÉ A L'INTÉRIEUR D'UN NOMBRE GROUPÉ (06/12/2026, second geste)
#    L'ESPACE n'était dans AUCUNE des deux bornes d'« ou_trouve_nombre() », ni avant ni après le
#    correctif du matin, et le défaut est BIDIRECTIONNEL : « 1 449 » était trouvé dans
#    « 1 449 000 » (à droite) et « 449 » dans « 1 449 euros » (à gauche). La page ne porte alors
#    PAS le nombre qu'on lui attribue : elle porte un nombre dont celui-ci est un FRAGMENT. C'est
#    un faux ACQUITTEMENT, donc un silence — la direction d'erreur de la passe D qui ne se voit pas.
#    🟢 Le discriminant est qu'un groupe de continuation fait TOUJOURS exactement trois chiffres,
#    et l'échappatoire à QUATRE chiffres est nécessaire : « en 2026 150 personnes » est une année
#    suivie d'un nombre, pas un nombre groupé (la borne ㉒ du témoin le prouve en rejouant la
#    variante sans elle).
#    📊 DIRECTION PROUVÉE PAR CONSTRUCTION — les deux ajouts sont des regards NÉGATIFS, donc c'est
#    un DURCISSEMENT STRICT : 73 205 appariements, ZÉRO cas « ancien absent → neuf trouvé ». Le
#    correctif ne peut qu'AJOUTER des réserves, jamais en retirer.
#    📊 ET L'EFFET EST MESURÉ SUR LE CORPUS : une passe d'aspiration des 411 adresses des 88
#    documents exposés, puis un avant/après exhaustif hors ligne — 382 valeurs, 184 TROUVÉES,
#    283 exposées, et UN SEUL verdict change : « 000 », un code de sortie curl que ㊲ n'exempte
#    pas, « confirmé » par le fragment « 100 000 euros ». ⚠️ La moitié DROITE a ZÉRO effet sur le
#    corpus : elle est PURMENT PRÉVENTIVE, et les deux moitiés ont été mesurées SÉPARÉMENT
#    (gauche 1, droite 0, les deux 1).
if [ -f "$ROOT/outils/scripts/non_regression/passe_d_espace_mille.py" ]; then
  echo "▶ Passe D : un nombre trouvé DANS un nombre groupé plus grand (aucun réseau, 0,6 s)"
  PE_OUT="$CUR/passe_d_espace_mille.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/passe_d_espace_mille.py" > "$PE_OUT" 2>&1; then
    grep -E "defaut 06/12 :|durcissement :|corpus mesure :" "$PE_OUT"
    tail -1 "$PE_OUT"
    # ⚠️ LE GARDE LIT LE DÉNOMINATEUR (bornes JOUÉES), jamais le numérateur — règle du 26/10,
    #    et l'ancre est robuste à la colonne (mon défaut du 04/11, qui refusait tous les pushs).
    ATTENDU_PE=23
    LU_PE=$(sed -n "s/^[[:space:]]*PASSE D ESPACE DE MILLE : \([0-9]\{1,\}\)\/\([0-9]\{1,\}\) borne.*/\2/p" "$PE_OUT")
    if [ "$LU_PE" != "$ATTENDU_PE" ]; then
      echo "  ✗ ${LU_PE:-0} borne(s) jouée(s), $ATTENDU_PE attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_PE à jour en disant pourquoi."
      exit 1
    fi
    for L in "defaut 06/12 :" "durcissement :" "corpus mesure :"; do
      if ! grep -qF "$L" "$PE_OUT"; then
        echo "  ✗ la ligne « $L » n'est pas imprimée — le log ne garde plus trace de la mesure."
        exit 1
      fi
    done
  else
    grep '✗' "$PE_OUT" | head -9
    echo "  ✗ LA PASSE D TROUVE DE NOUVEAU UN NOMBRE DANS UN NOMBRE GROUPÉ, ou le durcissement"
    echo "    s'est étendu. Un groupe de continuation fait exactement TROIS chiffres : la borne de"
    echo "    gauche ne s'applique que si le premier groupe du nombre cherché en fait trois, sinon"
    echo "    « 2 219 » serait refusé dans un tableau aplati « 1 799 2 219 2 439 », où il est une"
    echo "    cellule à part entière. Et l'échappatoire à QUATRE chiffres garde « en 2026 150 »."
    exit 1
  fi
fi

# ── 0 quindecies. LES TROIS BORNES DE DROITE DE LA PASSE C2 (06/12/2026, le soir)
#    Les trois sites de C2 — « motif », « motif_v », « mo » — appariaient un numéro de version
#    avec « (?![\d.,]) » / « (?![\d.]) » : une page qui écrit « la version courante est 8.2.2. »
#    — point de PHRASE — ne se voyait pas porter le 8.2.2 qu'elle porte, et le contrôle
#    imprimait « cette page NE la porte PAS ».
#    🔴 ET `ko_c2` ENTRE DANS « pb » : c'est donc un FAUX REFUS BLOQUANT, qui coupe tout push
#    touchant le document. Le matin du 06/12, le bloc « 0 terdecies » ci-dessus consignait
#    l'inverse — « la même détente y rend l'ACQUITTEMENT plus facile, direction du faux
#    négatif » : le MÉCANISME était juste (plus de correspondances = plus d'acquittements) et la
#    CONSÉQUENCE fausse, parce que je n'avais pas vérifié que c'est l'ÉCHEC de la recherche qui
#    bloque. Et l'acquittement ajouté est VRAI : la page porte bien le numéro qu'on lui attribue.
#    ⛔ UNE SEULE CONSTANTE, FIN_VERSION, AUX TROIS SITES : les trois apparient une VERSION, qui
#    ne s'écrit ni avec une virgule décimale ni avec un séparateur de milliers — FIN_NOMBRE
#    serait un durcissement inutile ici (« 8.2.2,8.2.3 » est une LISTE) et DEBUT_GROUPE /
#    FIN_GROUPE un contresens. Chaque site reçoit l'affaiblissement minimal de SA classe.
#    📊 AFFAIBLISSEMENT STRICT aux trois, prouvé sur 633 appariements : 0 cas « ancienne trouve,
#    neuve non », 26 + 11 + 26 cas gagnés. Seule transition possible : INTERDIT → OK/DÉRIVE.
#    📊 ET L'EFFET SUR LE CORPUS EST NUL, IL FAUT LE DIRE : sur 355 documents, SEULS 4 exposent
#    C2 (les leçons appli-ia 01, 04, 09 et 12) pour 8 lignes — 6 « OK la page la porte » et 2
#    « DÉRIVE déclarée », ko_c2 = 0 avant comme après. Le correctif est PURement PRÉVENTIF, et
#    les 6 OK prouvent que la mesure a du POUVOIR. C'est le témoin, de bout en bout sur un
#    `.docx` FABRIQUÉ, qui montre le refus que l'ancienne borne produisait.
if [ -f "$ROOT/outils/scripts/non_regression/passe_c2_fin_phrase.py" ]; then
  echo "▶ Passe C2 : les trois bornes de droite (aucun réseau, 0,4 s)"
  C2_OUT="$CUR/passe_c2_fin_phrase.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/passe_c2_fin_phrase.py" > "$C2_OUT" 2>&1; then
    grep -E "incident 06/12 :|direction :|corpus mesure :" "$C2_OUT"
    tail -1 "$C2_OUT"
    # ⚠️ LE GARDE LIT LE DÉNOMINATEUR (bornes JOUÉES), jamais le numérateur — règle du 26/10,
    #    et l'ancre est robuste à la colonne (mon défaut du 04/11, qui refusait tous les pushs).
    ATTENDU_C2=25
    LU_C2=$(sed -n "s/^[[:space:]]*PASSE C2 FIN DE PHRASE : \([0-9]\{1,\}\)\/\([0-9]\{1,\}\) borne.*/\2/p" "$C2_OUT")
    if [ "$LU_C2" != "$ATTENDU_C2" ]; then
      echo "  ✗ ${LU_C2:-0} borne(s) jouée(s), $ATTENDU_C2 attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_C2 à jour en disant pourquoi."
      exit 1
    fi
    for L in "incident 06/12 :" "direction :" "corpus mesure :"; do
      if ! grep -qF "$L" "$C2_OUT"; then
        echo "  ✗ la ligne « $L » n'est pas imprimée — le log ne garde plus trace de la mesure."
        exit 1
      fi
    done
  else
    grep '✗' "$C2_OUT" | head -9
    echo "  ✗ UNE BORNE DE LA PASSE C2 A CHANGÉ. Si c'est un RETOUR à « (?![\\d.,]) », relis :"
    echo "    ko_c2 entre dans « pb », donc une page qui écrit « 8.2.2. » en fin de phrase fait"
    echo "    REFUSER le push d'un document conforme. Si c'est un passage à FIN_NOMBRE, il casse"
    echo "    la virgule de LISTE ; à DEBUT_GROUPE/FIN_GROUPE, c'est un contresens sur une version."
    exit 1
  fi
fi

if [ -f "$ROOT/outils/scripts/non_regression/bfr_journal.py" ]; then
  echo "▶ B-FR sur le journal — ce que le journal AFFIRME d'une page (aucun réseau, 0,1 s)"
  BFJ_OUT="$CUR/bfr_journal.txt"
  if env -i $PY "$ROOT/outils/scripts/non_regression/bfr_journal.py" > "$BFJ_OUT" 2>&1; then
    tail -1 "$BFJ_OUT"
    # ⚠️ LE GARDE LIT LE DÉNOMINATEUR (bornes JOUÉES) : avec le numérateur, un lot amputé
    #    laisse « N/N » et le garde est décoratif — défaut mesuré le 26/10.
    ATTENDU_BFJ=19
    LU_BFJ=$(sed -n "s/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes du journal en B-FR.*/\1/p" "$BFJ_OUT")
    if [ "$LU_BFJ" != "$ATTENDU_BFJ" ]; then
      echo "  ✗ ${LU_BFJ:-0} borne(s) jouée(s), $ATTENDU_BFJ attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_BFJ à jour en disant pourquoi."
      exit 1
    fi
  else
    grep '✗' "$BFJ_OUT" | head -9
    echo "  ✗ B-FR NE LIT PLUS LE JOURNAL COMME ELLE LE DOIT. Soit elle ne le lit plus du tout"
    echo "    — et un littéral fautif y redevient invisible, l'incident du 03/11 —, soit elle y"
    echo "    lit TOUT, et les formulations d'origine que le journal conserve par doctrine"
    echo "    deviennent des attributions : 1 006 citations neuves, 183 capables de bloquer."
    echo "    Les deux sens sont gardés ici, dont six bornes qui doivent être ACCEPTÉES."
    exit 1
  fi
fi

# ── UN RUN N'EST PAS UNE PUBLICATION (06/11/2026)
#    Le créneau imac du 25/10 est allé au bout, a committé son livrable, et son push a été refusé
#    TROIS fois. `--manques` répondait « ✓ tracé » : il lisait la PRÉSENCE de l'épilogue sans lire
#    ce que run_job.sh écrit APRÈS lui ; ㊳ ne disait rien non plus, puisqu'il juge l'EXÉCUTION,
#    qui avait réussi. 📊 Mesuré sur les 39 logs présents : 12 — 31 % — portent la ligne d'échec,
#    tous à code 0, sur sept jobs du 07/10 au 04/11, et les douze portent `pre-push : ✗ PUSH
#    REFUSÉ` : la cause dominante est le HOOK, pas le transport.
#    ⛔ `--manques` reste volontairement NON câblé au hook — un créneau perdu n'est pas une
#    régression du dépôt, et bloquer un push pour cela punirait le document qui passe. C'est sa
#    LOGIQUE qui est gardée ici, sur des logs FABRIQUÉS : aucun réseau, aucun tiers, aucun log
#    vivant, donc ce lot ne peut pas se périmer sur une purge à 30 jours ni sur la panne d'un
#    site — contrairement aux trois témoins qui ont bloqué TOUS les pushs les 15, 22 et 23/10.
bloc_publication () {
  local OUT="$CUR/publication_run.txt" PUB_KO=0 LU
  local ATTENDU_PUB=17         # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Un run réussi dont le push échoue est-il vu ? (logs fabriqués, aucun réseau, 0,1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/publication_run.py" > "$OUT" 2>&1; then
    tail -1 "$OUT"
    LU=$(sed -n 's/^[[:space:]]*[0-9]\{1,\}\/\([0-9]\{1,\}\) borne(s) jouée(s).*/\1/p' "$OUT")
    if [ "${LU:-0}" != "$ATTENDU_PUB" ]; then
      echo "  ✗ ${LU:-0} borne(s) jouée(s), $ATTENDU_PUB attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_PUB à jour en disant pourquoi."
      PUB_KO=1
    fi
  else
    grep '✗' "$OUT" | head -8
    echo "  ✗ « --manques » NE DISTINGUE PLUS UN RUN PUBLIÉ D'UN RUN QUI NE L'EST PAS."
    echo "    Soit le motif ne mord plus — et un créneau qui a produit son livrable sans le"
    echo "    publier redevient « ✓ tracé », l'état mesuré sur 12 des 39 logs le 06/11 —, soit"
    echo "    il mord trop : les quatre autres états terminaux de run_job.sh (push OK, rien à"
    echo "    committer, exit 7, job en erreur) sont des SILENCES, et six bornes le gardent."
    PUB_KO=1
  fi
  return $PUB_KO
}


bloc_edition_profondeur () {
  # 🆕 12/11/2026 — L'AXE ① DE controle_edition_precedente.py NE REGARDAIT QU'UN SEUL MAILLON.
  # La veille imac du 08/11 a rejoué « Windows 11 : jusque 2031 », faux et retiré DEUX fois (11/10
  # puis 18/10) ; les éditions du 25/10 et du 01/11 n'en portant aucune occurrence, la chaîne avait
  # perdu le jeton et le contrôle a rendu « OK sur ses trois axes » trois semaines plus tard.
  # PROFONDEUR = 4, MESURÉE sur les 120 éditions, le .docx du 08/11 pris dans son état d'avant
  # correction : K=3 PERD l'incident (retiré par l'édition du 11/10, soit N-4) · K=4 → 2
  # signalements, 2 vrais, 0 faux · K=5, 6, 7 → verdicts IDENTIQUES · K=8 → premier faux positif.
  # ⛔ NON BLOQUANT (règle du 14/10, et ce contrôle a déjà produit deux faux refus en production les
  # 14 et 19/10), d'où les DEUX exigences de ligne ci-dessous en plus du code de sortie.
  # Le témoin est FABRIQUÉ en tempfile : le signalement unique du corpus réel disparaît dès qu'une
  # édition sort ou qu'un document est corrigé — un témoin ancré dessus périrait tout seul.
  local EP_OUT="$CUR/edition_profondeur.txt" EP_KO=0 LU_EP
  local ATTENDU_EP=17         # le garde lit le DÉNOMINATEUR, jamais le nombre de réussies (26/10)
  echo "▶ Axe ① sur plusieurs éditions — une correction défaite trois semaines plus tard (aucun réseau, 1 s)"
  if env -i $PY "$ROOT/outils/scripts/non_regression/edition_profondeur.py" > "$EP_OUT" 2>&1; then
    tail -3 "$EP_OUT"
    LU_EP=$(sed -n "s/^[[:space:]]*\([0-9]\{1,\}\)\/\([0-9]\{1,\}\) bornes de la profondeur de l.axe 1.*/\2/p" "$EP_OUT")
    if [ "${LU_EP:-0}" != "$ATTENDU_EP" ]; then
      echo "  ✗ ${LU_EP:-0} borne(s) jouée(s), $ATTENDU_EP attendue(s) — un lot amputé ne prouve rien :"
      echo "    rétablis la borne retirée, ou mets ATTENDU_EP à jour en disant pourquoi."
      EP_KO=1
    fi
    if ! grep -q "①bis portee : ZORGLUB vu a N-4 · GLOUBI dedupe a N-2 · XANADU hors profondeur" "$EP_OUT"; then
      echo "  ✗ la ligne de PORTÉE de ①bis n'est pas imprimée — le témoin peut être vert sans rien dire."
      EP_KO=1
    fi
    if ! grep -q "①bis cadre : N-1 reste bloquant (exit 1) · exit 0 quand seul ①bis parle" "$EP_OUT"; then
      echo "  ✗ la ligne de CADRE de ①bis n'est pas imprimée — rien ne garde que N-1 reste bloquant."
      EP_KO=1
    fi
  else
    grep '✗' "$EP_OUT" | head -8
    echo "  ✗ les bornes de la profondeur de l'axe ① ne passent plus."
    echo "    Mesuré le 12/11 : sans la borne de CHAÎNE et sans celle du JOURNAL DE N, K=4 rend 2 faux"
    echo "    positifs sur 4 signalements ; avec les deux, 2 signalements et 2 vrais sur 120 éditions."
    EP_KO=1
  fi
  return $EP_KO
}

bloc_orthographe || exit 1
bloc_noms_propres || exit 1
bloc_omission_axe2 || exit 1
bloc_edition_profondeur || exit 1
bloc_desarmement || exit 1
bloc_coherence_skill || exit 1
bloc_taille_consignee || exit 1
bloc_publication || exit 1

bloc_integrite || exit 1
bloc_dependances || exit 1
bloc_coffre || exit 1
bloc_convention_fiches || exit 1
bloc_isolation_import || exit 1
bloc_delegation || exit 1
bloc_compteurs || exit 1
bloc_source_bo || exit 1
bloc_perimetre || exit 1
bloc_corps_compresse || exit 1
bloc_publication_appels || exit 1
bloc_trace || exit 1
bloc_categories || exit 1

# ── 0. mode documents : quelques .docx, comparés un à un à la référence
if [ "$MODE" = "--docs" ]; then
  shift; STATUT=0
  [ $# -eq 0 ] && { echo "  (aucun document)"; exit 0; }
  # ㊳ (16/10/2026) UN LIVRABLE POUSSÉ VIENT-IL D'UNE EXÉCUTION RÉUSSIE ?
  # 🔴 BLOQUANT depuis le 16/10/2026, sur décision explicite — avec une EXEMPTION PAR
  # DÉCLARATION sans laquelle il serait un piège : il s'appuie sur le run qui a produit le
  # fichier, un fait qui ne change jamais, donc le livrable du 16/10 et chacune de ses
  # corrections futures seraient refusés indéfiniment. Le document doit DIRE lui-même qu'il
  # vient d'une exécution échouée ET qu'il a été relu hors du job.
  # ⚠️ CE QUE CELA ENFREINT, ET C'EST ÉCRIT DANS LE DOCSTRING DU CONTRÔLE : la règle du
  # 14/10/2026 veut un passage en avertissement sur quelques éditions neuves avant de
  # bloquer. Ici le motif a tourné en avertissement UNE journée, sur UN cas. Ce qui borne le
  # risque n'est donc pas l'observation mais l'exemption — un faux refus se lève en écrivant
  # une phrase dans le livrable, pas en modifiant un contrôle.
  if [ -x "$ROOT/outils/scripts/controle_livrable_du_job.py" ]; then
    LJ="$CUR/livrable_du_job.txt"
    if ! env -i $PY "$ROOT/outils/scripts/controle_livrable_du_job.py" "$@" > "$LJ" 2>&1; then
      cat "$LJ"
      STATUT=1
    else
      [ -s "$LJ" ] && cat "$LJ"
    fi
  fi
  env -i $PY - "$ROOT/outils/scripts/controle_attributions.py" "$@" > "$CUR/docs_A.tsv" <<'PYH'
import sys, io, contextlib
src = open(sys.argv[1], encoding="utf-8").read()
CTRL = sys.argv[1]   # 28/11/2026 : capturé AVANT la boucle, qui réécrit sys.argv
code = src[src.index("import sys, re, html, subprocess"):src.index("# ── aspiration des pages")]
for f in sys.argv[2:]:
    sys.argv = ["x", f]; out = io.StringIO(); g = {"__name__": "__main__", "__file__": CTRL}
    ko = None
    with contextlib.redirect_stdout(out):
        try: exec(code, g)
        except SystemExit as e: ko = e.code
    # 26/10/2026 — NE PLUS JETER LE REFUS DU CONTROLE. Le SEUL sys.exit de la tranche extraite
    # est « EXTRACTION IMPOSSIBLE (fichier introuvable ou illisible) » : il partait dans le
    # tampon redirige, abandonne, et la ligne suivante annoncait « 0 bloquant(s) ». Le temoin
    # positif g["t"] garde le cas d'un refus qui ne passerait plus par sys.exit.
    # ⚠️ ET LE FICHIER CORROMPU QUI EXISTE EST LE CAS LE PLUS SOURNOIS DES DEUX : extract_docx.py
    # imprime « ERROR: File is not a zip file » sur STDERR — que le controle jette, ne lisant que
    # stdout — puis emet ses marqueurs A ZERO et sort en 0. Le controle voit alors un document
    # VIDE, pas un document illisible, et rend « 0 bloquant(s) ». Le signal visible sur stdout est
    # le compte de caracteres. BORNE MESUREE SUR LES 296 DOCUMENTS DU CORPUS : zero porte
    # « TEXTE COMPLET (0 », zero porte « ERROR: », zero est sans marqueur — donc zero faux refus.
    if ko is None:
        tt = g.get("t") or ""
        if not tt or "=== TEXTE COMPLET (0 " in tt:
            ko = "le controle n'a rien extrait (document vide ou illisible)"
    if ko is not None:
        print("%s\tKO\t%s" % (f.split("/")[-1], str(ko).replace("\t", " ")[:200]))
        continue
    orph = sorted(g.get("orphelines", set())); snl = sorted(g.get("sites_non_listes", set()))
    a2 = sorted(g.get("sans_adresse", set())); a3 = sorted(g.get("mal_formes", set())); a4 = list(g.get("src_sans_adresse", [])) + list(g.get("sans_cible", []))
    print("%s\t%d\t%s" % (f.split("/")[-1], len(orph) + len(snl) + len(a2) + len(a3) + len(a4), " ; ".join(orph + snl + a2 + a3 + a4)[:300]))
PYH
  while IFS=$'\t' read -r nom n detail; do
    # 26/10/2026 — UN FICHIER ILLISIBLE N'EST PAS UN DOCUMENT À ZÉRO BLOQUANT.
    if [ "$n" = "KO" ]; then
      echo "  ✗ $nom : LE CONTRÔLE N'A PAS PU LIRE CE DOCUMENT — $detail"
      echo "    Jusqu'au 26/10/2026 ce cas imprimait « ✓ 0 bloquant(s) » : le refus du contrôle"
      echo "    partait dans un tampon abandonné. Vérifie le chemin, puis relance."
      STATUT=1; continue
    fi
    ref=$(awk -F'\t' -v n="$nom" '$1==n{print $2}' "$REF/passe_A.tsv" 2>/dev/null)
    if [ -z "$ref" ]; then etat="nouveau"; ref=0; else etat="référence $ref"; fi
    if [ "$n" -gt "$ref" ]; then echo "  ✗ $nom : $n bloquant(s) ($etat) — $detail"; STATUT=1
    else echo "  ✓ $nom : $n bloquant(s) ($etat)"; fi
  done < "$CUR/docs_A.tsv"
  for f in "$@"; do
    case "$f" in */sources/veille/*|sources/veille/*)
      env -i $PY "$ROOT/outils/scripts/controle_decompte.py" "$f" > "$CUR/doc_dec.txt" 2>&1; rc=$?
      nom="${f#*sources/veille/}"; ref=$(awk -F'\t' -v n="$nom" '$2==n{print $1}' "$REF/decompte.tsv" 2>/dev/null)
      if [ "$rc" = "1" ] && [ "${ref:-0}" != "1" ]; then echo "  ✗ $nom : décompte INCOHÉRENT (exit 1) — $(tail -1 "$CUR/doc_dec.txt")"; STATUT=1
      else echo "  ✓ $nom : décompte exit $rc"; fi
      # 05/11/2026 — ET LE MOTIF DU PLANCHER DOIT ÊTRE REMONTÉ, SINON PERSONNE NE LE LIT.
      # Ce bloc CAPTURE la sortie du contrôle et n'imprime qu'un ✓/✗ : une alerte non bloquante
      # y mourrait dans un fichier temporaire — le trou exact comblé le 27/10 pour l'alerte
      # d'étiquette HAS. NON BLOQUANT : on imprime, le lecteur tranche.
      grep -h "SOURCE DONNÉE POUR LUE SOUS LE PLANCHER" "$CUR/doc_dec.txt" 2>/dev/null \
        | sed "s|^|  ⚠ $nom : |"
      # 12/10/2026 — relecture à l'édition PRÉCÉDENTE et à sa fiche. Aucun appel réseau, 0,3 s :
      # ce contrôle a sa place ici, dans la porte des pushs de job, et c'est le seul motif de
      # cette porte qui regarde AILLEURS que dans le document poussé.
      if [ -f "$ROOT/outils/scripts/controle_edition_precedente.py" ]; then
        env -i $PY "$ROOT/outils/scripts/controle_edition_precedente.py" "$f" > "$CUR/doc_edprec.txt" 2>&1; rce=$?
        case "$rce" in
          1) echo "  ✗ $nom : REJEU d'une correction de l'édition précédente — $(tail -1 "$CUR/doc_edprec.txt")"; STATUT=1;;
          2) echo "  ○ $nom : pas d'édition précédente — relecture INERTE";;
          *) RL=$(grep -c "^   A RELIRE" "$CUR/doc_edprec.txt")
             echo "  ✓ $nom : aucun rejeu de l'édition précédente$([ "$RL" != "0" ] && echo " ($RL point(s) à relire)")";;
        esac
      fi;;
    esac
  done
  exit $STATUT
fi

# ── 0 nonies. LE GATE REFUSE-T-IL UN FICHIER QU'IL N'A PAS PU LIRE ? (26/10/2026)
# Jusqu'à ce jour, `--docs` sur un .docx introuvable OU corrompu imprimait « ✓ 0 bloquant(s) » et
# sortait en 0. Deux causes distinctes, les deux mesurées :
# 🔴 ① LE REFUS DU CONTRÔLE ÉTAIT JETÉ. `controle_attributions.py` dit pourtant exactement ce qu'il
#    faut — `sys.exit("EXTRACTION IMPOSSIBLE (fichier introuvable ou illisible)")`, le SEUL sys.exit
#    de la tranche extraite — mais le harnais l'attrapait par `except SystemExit as e: print("EXIT", e)`
#    DANS le `redirect_stdout`, c'est-à-dire dans un tampon abandonné. Le contrôle avait raison, le
#    harnais le faisait taire.
# 🔴 ② ET UN FICHIER CORROMPU QUI EXISTE NE DÉCLENCHE MÊME PAS CE sys.exit : `extract_docx.py` écrit
#    « ERROR: File is not a zip file » sur STDERR — que le contrôle jette, ne lisant que stdout — puis
#    émet ses marqueurs À ZÉRO et sort en 0. Le contrôle voit alors un document VIDE, pas illisible.
#    D'où le témoin positif sur le compte de caractères annoncé par stdout.
# ⚠️ CE QUE LE DÉFAUT NE COÛTAIT PAS, ET IL FAUT LE DIRE : le hook teste `[ -f ... ]` avant de passer
#    un document au gate, donc aucun push de job n'a jamais pu en souffrir. Il mordait l'invocation À
#    LA MAIN — c'est-à-dire la vérification d'une correction, où une faute de frappe rendait un vert.
# 🧪 Le témoin exerce le VRAI gate (`non_regression.sh --docs`), jamais une copie de sa logique, sur une
#    arborescence FABRIQUÉE en mktemp : rien de vivant dans le verdict (leçon du 22/10). Les trois cas
#    dans un seul appel, dont un qui doit être ACCEPTÉ — sans lui, rien n'empêcherait de réélargir.
#    Placé APRÈS la branche --docs : l'appel imbriqué ne peut donc pas récurser, et NR_SANS_TEMOIN_KO
#    le garde si quelqu'un déplaçait ce bloc plus haut un jour.
if [ -z "${NR_SANS_TEMOIN_KO:-}" ] && [ -d "$NR/temoins_passe_A_marqueurs" ]; then
  echo "▶ Témoin du gate --docs : un fichier illisible ne doit pas passer pour « 0 bloquant »"
  TKO=$(mktemp -d)
  SRC=$(ls "$NR"/temoins_passe_A_marqueurs/*dans-marqueur*.docx(N) | head -1)
  if [ -z "$SRC" ]; then
    echo "  ✗ aucun témoin figé à copier — le lot est amputé, rien n'est prouvé"
    rm -rf "$TKO"; exit 1
  fi
  cp "$SRC" "$TKO/bon.docx"
  printf 'ceci n est pas un zip
' > "$TKO/corrompu.docx"
  KO_OUT="$CUR/temoin_gate_illisible.txt"
  nr_lance outils/scripts/non_regression.sh
  NR_SANS_TEMOIN_KO=1 "$ROOT/outils/scripts/non_regression.sh" --docs     "$TKO/bon.docx" "$TKO/corrompu.docx" "$TKO/absent.docx" > "$KO_OUT" 2>&1
  RC_KO=$?
  TKO_KO=0; TKO_N=0
  exige_ko() {          # $1 = fichier, $2 = ✓ ou ✗, $3 = ce qu'il garde
    local ligne
    TKO_N=$((TKO_N + 1))
    ligne=$(grep -- " $1 :" "$KO_OUT" | head -1)
    if [ -z "$ligne" ]; then
      echo "  ✗ $1 : AUCUNE ligne de verdict — le gate n'a rien dit de ce fichier ; $3"; TKO_KO=1; return
    fi
    case "$ligne" in
      *"$2"*) echo "  ✓ $3";;
      *) echo "  ✗ $1 : attendu « $2 », obtenu : ${ligne# } ; $3"; TKO_KO=1;;
    esac
  }
  # ⚠️ CHAQUE COUCHE A SA PROPRE LIGNE, ET CE N'EST PAS DÉCORATIF. Pour un fichier INTROUVABLE, « t »
  # est vide : le témoin positif suffirait donc à le détecter, et la capture du SystemExit serait
  # redondante au regard d'une exigence lâche. Or c'est elle qui fait dire POURQUOI, avec les mots du
  # contrôle ET le chemin fautif. On exige donc le libellé propre à chaque couche : « EXTRACTION
  # IMPOSSIBLE » vient du contrôle (couche ①), « rien extrait » du témoin positif sur stdout (couche ②).
  exige_ko "bon.docx"      "✓" "un document RÉEL reste accepté (le témoin qui interdit de réélargir)"
  exige_ko "corrompu.docx" "rien extrait" "un .docx corrompu qui EXISTE est refusé, pas lu comme vide (couche ②)"
  exige_ko "absent.docx"   "EXTRACTION IMPOSSIBLE" "un .docx introuvable est refusé AVEC les mots du contrôle (couche ①)"
  ATTENDU_KO=3            # un lot amputé imprimerait moins de lignes sans que rien ne refuse
  if [ "$TKO_N" != "$ATTENDU_KO" ]; then
    echo "  ✗ $TKO_N cas joué(s), $ATTENDU_KO attendu(s) — un lot amputé passerait au vert."; TKO_KO=1
  fi
  if [ "$RC_KO" = "0" ]; then
    echo "  ✗ le gate est sorti en 0 avec deux fichiers illisibles — un push manuel passerait."; TKO_KO=1
  fi
  rm -rf "$TKO"
  if [ "$TKO_KO" != "0" ]; then
    echo "  ✗ LE GATE DES PUSHS PEUT REDONNER UN VERT SUR UN FICHIER QU'IL N'A PAS LU — la"
    echo "    vérification d'une correction ne prouverait plus rien."
    exit 1
  fi
fi

# ── 1. passes A, A2, A3, A4 des attributions, sans aspiration : le fichier est exécuté jusqu'au marqueur « # ── aspiration »
echo "▶ Passes A/A2/A3/A4 (attributions, sans aspiration) sur leçons + veilles…"
find "$ROOT/livrables/lecons" "$ROOT/sources/veille" -name "*.docx" | sort > "$CUR/corpus.txt"
env -i $PY - "$ROOT/outils/scripts/controle_attributions.py" $(cat "$CUR/corpus.txt") > "$CUR/passe_A.tsv" <<'PYH'
import sys, io, contextlib
src = open(sys.argv[1], encoding="utf-8").read()
CTRL = sys.argv[1]   # 28/11/2026 : capturé AVANT la boucle, qui réécrit sys.argv
code = src[src.index("import sys, re, html, subprocess"):src.index("# ── aspiration des pages")]
for f in sys.argv[2:]:
    sys.argv = ["x", f]; out = io.StringIO(); g = {"__name__": "__main__", "__file__": CTRL}
    ko = None
    with contextlib.redirect_stdout(out):
        try: exec(code, g)
        except SystemExit as e: ko = e.code
    # 26/10/2026 — NE PLUS JETER LE REFUS DU CONTROLE. Le SEUL sys.exit de la tranche extraite
    # est « EXTRACTION IMPOSSIBLE (fichier introuvable ou illisible) » : il partait dans le
    # tampon redirige, abandonne, et la ligne suivante annoncait « 0 bloquant(s) ». Le temoin
    # positif g["t"] garde le cas d'un refus qui ne passerait plus par sys.exit.
    # ⚠️ ET LE FICHIER CORROMPU QUI EXISTE EST LE CAS LE PLUS SOURNOIS DES DEUX : extract_docx.py
    # imprime « ERROR: File is not a zip file » sur STDERR — que le controle jette, ne lisant que
    # stdout — puis emet ses marqueurs A ZERO et sort en 0. Le controle voit alors un document
    # VIDE, pas un document illisible, et rend « 0 bloquant(s) ». Le signal visible sur stdout est
    # le compte de caracteres. BORNE MESUREE SUR LES 296 DOCUMENTS DU CORPUS : zero porte
    # « TEXTE COMPLET (0 », zero porte « ERROR: », zero est sans marqueur — donc zero faux refus.
    if ko is None:
        tt = g.get("t") or ""
        if not tt or "=== TEXTE COMPLET (0 " in tt:
            ko = "le controle n'a rien extrait (document vide ou illisible)"
    if ko is not None:
        print("%s\tKO\t%s" % (f.split("/")[-1], str(ko).replace("\t", " ")[:200]))
        continue
    orph = sorted(g.get("orphelines", set())); snl = sorted(g.get("sites_non_listes", set()))
    a2 = sorted(g.get("sans_adresse", set())); a3 = sorted(g.get("mal_formes", set())); a4 = list(g.get("src_sans_adresse", [])) + list(g.get("sans_cible", []))
    print("%s\t%d\t%s\t%s\t%s" % (f.split("/")[-1], len(orph) + len(snl) + len(a2) + len(a3) + len(a4), ";".join(orph), ";".join(snl), ";".join(a2 + a3 + a4)[:200]))
PYH
# 26/10/2026 — ET CE SITE-CI EST LE PLUS GRAVE DES TROIS : c'est lui qui alimente la référence.
# `--accepter` fait `cp passe_A.tsv` dans reference/ ; un « KO » accepté une fois serait comparé à
# lui-même au passage suivant ($2!=$3 faux) et le vert deviendrait DÉFINITIF. On refuse avant.
KO_A=$(awk -F'\t' '$2=="KO"' "$CUR/passe_A.tsv")
if [ -n "$KO_A" ]; then
  printf '%s\n' "$KO_A" | sed 's/^/  ✗ ILLISIBLE : /'
  echo "  ✗ UN DOCUMENT DU CORPUS EST ILLISIBLE — ne surtout pas --accepter : la référence"
  echo "    figerait « KO » et ce document ne serait plus jamais comparé à rien."
  exit 1
fi
N_A=$(wc -l < "$CUR/passe_A.tsv" | tr -d ' '); B_A=$(awk -F'\t' '$2>0' "$CUR/passe_A.tsv" | wc -l | tr -d ' ')
echo "  $N_A documents · $B_A bloquant(s)"

# ── 1 bis. LA PASSE A ÉCARTE-T-ELLE LES MARQUEURS DE CORRECTION ? (25/10/2026)
# La doctrine du dépôt oblige, en corrigeant une adresse fautive, à CONSERVER son libellé d'origine
# dans le marqueur et dans le 📝 Journal des corrections. Or la collecte d'adresses de la passe A
# lisait « avant_res » marqueurs COMPRIS, là où B, B-FR, B-NOM et D lisent « corps_hm » : reproduire
# le libellé ROUVRAIT le motif bloquant que la correction venait de fermer. Mesuré le 23/10 sur la
# veille SERAFIN-PH du 21/10, deux fois — dans le journal puis dans un marqueur —, et contourné en
# écrivant une espace après le domaine. Donc toute correction d'adresse déformait l'original.
# ⚠️ LES DEUX SENS, ET LE SECOND EST CELUI QUI COMPTE. Le témoin « dans-marqueur » est la veille
#    publiée avec son libellé RENDU À L'IDENTIQUE : il doit sortir à 0 (il sortait à 1). Le témoin
#    « hors-marqueur » porte LA MÊME adresse, en plus, dans une ligne « Source : » du corps : il
#    doit rester à 1. Sans lui, rien n'empêcherait d'exempter le corps entier — l'exemption doit
#    s'arrêter aux SPANS des marqueurs, et c'est ce témoin qui le prouve, pas le commentaire.
# Copies FIGÉES, aucun réseau : les passes A/A2/A3/A4 tournent avant l'aspiration.
echo "▶ Témoins de la passe A et des marqueurs de correction (une adresse citée pour mémoire)…"
MQ="$CUR/passe_A_marqueurs.tsv"
env -i $PY - "$ROOT/outils/scripts/controle_attributions.py" "$NR"/temoins_passe_A_marqueurs/*.docx(N) > "$MQ" <<'PYH'
import sys, io, contextlib
src = open(sys.argv[1], encoding="utf-8").read()
CTRL = sys.argv[1]   # 28/11/2026 : capturé AVANT la boucle, qui réécrit sys.argv
code = src[src.index("import sys, re, html, subprocess"):src.index("# ── aspiration des pages")]
for f in sys.argv[2:]:
    sys.argv = ["x", f]; out = io.StringIO(); g = {"__name__": "__main__", "__file__": CTRL}
    ko = None
    with contextlib.redirect_stdout(out):
        try: exec(code, g)
        except SystemExit as e: ko = e.code
    # 26/10/2026 — NE PLUS JETER LE REFUS DU CONTROLE. Le SEUL sys.exit de la tranche extraite
    # est « EXTRACTION IMPOSSIBLE (fichier introuvable ou illisible) » : il partait dans le
    # tampon redirige, abandonne, et la ligne suivante annoncait « 0 bloquant(s) ». Le temoin
    # positif g["t"] garde le cas d'un refus qui ne passerait plus par sys.exit.
    # ⚠️ ET LE FICHIER CORROMPU QUI EXISTE EST LE CAS LE PLUS SOURNOIS DES DEUX : extract_docx.py
    # imprime « ERROR: File is not a zip file » sur STDERR — que le controle jette, ne lisant que
    # stdout — puis emet ses marqueurs A ZERO et sort en 0. Le controle voit alors un document
    # VIDE, pas un document illisible, et rend « 0 bloquant(s) ». Le signal visible sur stdout est
    # le compte de caracteres. BORNE MESUREE SUR LES 296 DOCUMENTS DU CORPUS : zero porte
    # « TEXTE COMPLET (0 », zero porte « ERROR: », zero est sans marqueur — donc zero faux refus.
    if ko is None:
        tt = g.get("t") or ""
        if not tt or "=== TEXTE COMPLET (0 " in tt:
            ko = "le controle n'a rien extrait (document vide ou illisible)"
    if ko is not None:
        print("%s\tKO\t%s" % (f.split("/")[-1], str(ko).replace("\t", " ")[:200]))
        continue
    orph = sorted(g.get("orphelines", set())); snl = sorted(g.get("sites_non_listes", set()))
    a2 = sorted(g.get("sans_adresse", set())); a3 = sorted(g.get("mal_formes", set())); a4 = list(g.get("src_sans_adresse", [])) + list(g.get("sans_cible", []))
    print("%s\t%d\t%s\t%s\t%s" % (f.split("/")[-1], len(orph) + len(snl) + len(a2) + len(a3) + len(a4), ";".join(orph), ";".join(snl), ";".join(a2 + a3 + a4)[:200]))
PYH
MQ_KO=0
MQ_N=$(grep -c . "$MQ")
ATTENDU_MARQ=2        # un lot amputé passerait au vert : même garde qu'ATTENDU_LIENS (24/10/2026)
ADR="cnsa.fr/recueil-obligatoire-esms"
exige_marq() {        # $1 = part du nom, $2 = bloquants attendus, $3 = l'adresse doit-elle être là, $4 = ce qu'il garde
  local ligne n orph
  ligne=$(grep -- "$1" "$MQ" | head -1)
  n=$(printf '%s' "$ligne" | cut -f2)
  orph=$(printf '%s' "$ligne" | cut -f3)
  if [ -z "$ligne" ]; then
    echo "  ✗ témoin « $1 » ABSENT du lot — $4"; MQ_KO=1; return
  fi
  if [ "${n:-X}" != "$2" ]; then
    echo "  ✗ $1 : ${n:-?} bloquant(s), $2 attendu(s) — $4"; MQ_KO=1; return
  fi
  case "$3:$orph" in
    oui:*$ADR*) echo "  ✓ $4";;
    oui:*) echo "  ✗ $1 : l'adresse n'est plus signalée hors marqueur — $4"; MQ_KO=1;;
    non:*$ADR*) echo "  ✗ $1 : l'adresse du marqueur est encore accusée — $4"; MQ_KO=1;;
    non:*) echo "  ✓ $4";;
  esac
}
exige_marq "adresse-dans-marqueur" 0 non \
  "une adresse citée POUR MÉMOIRE dans un marqueur n'est plus une page à lister"
exige_marq "adresse-hors-marqueur" 1 oui \
  "la même adresse écrite dans le CORPS bloque toujours — l'exemption s'arrête aux marqueurs"
if [ "$MQ_N" != "$ATTENDU_MARQ" ]; then
  echo "  ✗ $MQ_N témoin(s) joué(s), $ATTENDU_MARQ attendu(s) — un lot amputé passerait au vert,"
  echo "    et l'exemption posée le 25/10 pourrait être retirée ou élargie sans bruit"
  MQ_KO=1
fi
if [ "$MQ_KO" != "0" ]; then
  echo "  ✗ LA PASSE A ET LES MARQUEURS : une correction d'adresse redeviendrait impubliable sans"
  echo "    déformer le libellé d'origine, ou l'exemption aurait débordé du marqueur"
fi
# 🔴 ET SURTOUT PAS « STATUT=1 » ICI : le bloc 4 fait « STATUT=0 » à son entrée, donc un garde posé
#    avant lui est DÉCORATIF. Mesuré le 25/10/2026 : les trois sabotages imprimaient leurs ✗ et le
#    harnais sortait quand même en 0 — la règle du 15/10 (« un garde qui ne fait pas sortir en 1 est
#    décoratif ») dans un garde écrit le lendemain du jour où je l'avais réécrite. MQ_KO est donc
#    reporté APRÈS la réinitialisation, à côté de TEM_KO, qui résout le même problème depuis toujours.

# ── 2. décompte sur les veilles
echo "▶ Décompte sur les veilles…"
: > "$CUR/decompte.tsv"
for f in $(find "$ROOT/sources/veille" -name "*.docx" | sort); do
  env -i $PY "$ROOT/outils/scripts/controle_decompte.py" "$f" > /dev/null 2>&1; rc=$?
  printf "%s\t%s\n" "$rc" "${f#$ROOT/sources/veille/}" >> "$CUR/decompte.tsv"
done
echo "  $(cut -f1 "$CUR/decompte.tsv" | sort | uniq -c | awk '{printf "exit %s : %s · ", $2, $1}')"

# ── 3. les quatorze témoins d'avant correction : tous doivent sortir en 1
echo "▶ Témoins d'avant correction (doivent sortir en 1)…"
TEM_KO=0; TEM_N=0
for f in "$NR"/temoins_decompte_avant_correction/*.docx(N); do
  TEM_N=$((TEM_N+1))
  env -i $PY "$ROOT/outils/scripts/controle_decompte.py" "$f" > /dev/null 2>&1; rc=$?
  if [ "$rc" != "1" ]; then echo "  ✗ $(basename "$f") sort en $rc au lieu de 1"; TEM_KO=$((TEM_KO+1)); fi
done
if [ "$TEM_N" != "$ATTENDU_DECOMPTE" ]; then
  echo "  ✗ $TEM_N témoin(s) contrôlé(s), $ATTENDU_DECOMPTE attendu(s) — un lot incomplet ne prouve rien :"
  echo "    rétablis le ou les témoins manquants, ou mets ATTENDU_DECOMPTE à jour dans ce script."
  TEM_KO=$((TEM_KO+1))
fi
[ "$TEM_KO" = "0" ] && echo "  ✓ $TEM_N/$ATTENDU_DECOMPTE en exit 1"

# ── 3 bis. les témoins CONFORMES du décompte : tous doivent sortir en 0 (02/10/2026)
echo "▶ Témoins conformes du décompte (doivent sortir en 0)…"
DEC_KO=0; DEC_N=0
for f in "$NR"/temoins_decompte_conformes/*.docx(N); do
  DEC_N=$((DEC_N+1))
  env -i $PY "$ROOT/outils/scripts/controle_decompte.py" "$f" > /dev/null 2>&1; rc=$?
  if [ "$rc" != "0" ]; then echo "  ✗ $(basename "$f") sort en $rc au lieu de 0"; DEC_KO=$((DEC_KO+1)); fi
done
if [ "$DEC_N" != "$ATTENDU_DEC_CONFORMES" ]; then
  echo "  ✗ $DEC_N témoin(s) conforme(s) contrôlé(s), $ATTENDU_DEC_CONFORMES attendu(s) — un lot incomplet"
  echo "    ne prouve rien : rétablis le témoin manquant, ou mets ATTENDU_DEC_CONFORMES à jour."
  DEC_KO=$((DEC_KO+1))
fi
[ "$DEC_KO" = "0" ] && echo "  ✓ $DEC_N/$ATTENDU_DEC_CONFORMES en exit 0"
[ "$DEC_KO" != "0" ] && TEM_KO=$((TEM_KO+DEC_KO))

# ── 4. diff avec la référence
STATUT=0
if [ "$MODE" = "--accepter" ]; then
  mkdir -p "$REF"; cp "$CUR/passe_A.tsv" "$CUR/decompte.tsv" "$REF/"; date "+%d/%m/%Y %H:%M" > "$REF/date.txt"
  echo "▶ Référence enregistrée ($(cat "$REF/date.txt"))."
elif [ -f "$REF/passe_A.tsv" ]; then
  echo "▶ Diff avec la référence du $(cat "$REF/date.txt") :"
  # seuls les documents présents dans LES DEUX passages sont comparés : un document nouveau (un job vient
  # de publier) ou disparu n'est pas une régression — il est listé à part
  D1=$(join -t$'\t' -j1 <(cut -f1,2 "$REF/passe_A.tsv" | sort) <(cut -f1,2 "$CUR/passe_A.tsv" | sort) | awk -F'\t' '$2!=$3{printf "    %s : %s → %s bloquant(s)\n",$1,$2,$3}')
  D2=$(join -t$'\t' -j1 <(awk -F'\t' '{print $2"\t"$1}' "$REF/decompte.tsv" | sort) <(awk -F'\t' '{print $2"\t"$1}' "$CUR/decompte.tsv" | sort) | awk -F'\t' '$2!=$3{printf "    %s : exit %s → %s\n",$1,$2,$3}')
  NOUV=$(comm -13 <(cut -f1 "$REF/passe_A.tsv" | sort) <(cut -f1 "$CUR/passe_A.tsv" | sort) | wc -l | tr -d ' ')
  DISP=$(comm -23 <(cut -f1 "$REF/passe_A.tsv" | sort) <(cut -f1 "$CUR/passe_A.tsv" | sort) | wc -l | tr -d ' ')
  [ "$NOUV" != "0" ] && echo "  ($NOUV document(s) nouveau(x) depuis la référence — non comparés, --accepter pour les y inscrire)"
  [ "$DISP" != "0" ] && echo "  ($DISP document(s) de la référence absent(s) du corpus)"
  if [ -z "$D1" ] && [ -z "$D2" ]; then echo "  ✓ aucun verdict n'a changé"; else
    [ -n "$D1" ] && { echo "  passes A/A2/A3/A4 :"; echo "$D1"; }
    [ -n "$D2" ] && { echo "  décompte :"; echo "$D2"; }
    echo "  → lis chaque ligne ; si le changement est voulu et compris : non_regression.sh --accepter"
    STATUT=1
  fi
else
  echo "▶ Pas encore de référence : non_regression.sh --accepter pour enregistrer ce passage."
fi
[ "$TEM_KO" != "0" ] && STATUT=1
[ "${MQ_KO:-0}" != "0" ] && STATUT=1     # passe A et marqueurs (25/10/2026)

# ── 5. contrôle complet sur les témoins à citations
# RETRY (13/09/2026) : un exit 3 (page non lue — réseau, mur, délai) ne prouve rien sur la passe B ; comme le
# hook ne refuse pas sur un 3, un témoin qui sort en 3 laissait passer un push sans l'avoir testé. On retente
# UNE fois après NR_ATTENTE secondes (60 par défaut) ; un 3 qui persiste est affiché « deux essais » — toujours
# pas un refus (un site qui tombe n'est pas une régression du contrôle), mais on sait que ce passage n'a rien
# prouvé sur B, et il faut relancer --complet à la main.
ATTENTE="${NR_ATTENTE:-60}"
controle_complet() {   # $1 docx, $2 fichier de sortie → rc ; ESSAIS=1|2
  env -i $PY "$ROOT/outils/scripts/controle_attributions.py" "$1" > "$2" 2>&1; local rc=$?; ESSAIS=1
  if [ "$rc" = "3" ]; then
    sleep "$ATTENTE"
    env -i $PY "$ROOT/outils/scripts/controle_attributions.py" "$1" > "$2" 2>&1; rc=$?; ESSAIS=2
  fi
  return $rc
}
if [ "$MODE" = "--complet" ]; then
  # témoins CONFORMES : ils doivent sortir en 0. Les trois premiers sont les documents vivants (stoïcisme 14 :
  # citations anglaises appariées ; appli-ia 07 ; placement 14). S'y ajoutent les copies figées de
  # non_regression/temoins_attributions_conformes/ — chacune protège une passe contre un FAUX POSITIF :
  #   · 2026-09-15_lecon-dzogchen_16 (20/09/2026) : une phrase française prêtée à une page ANGLAISE (Lotsawa House,
  #     Tricycle) ne doit pas bloquer en B-NOM (㉙) — ses chiffres sont sur la page, ses mots français n'y sont pas.
  #     La passe l'a bloqué pendant deux heures le 20/09 et la note de contrôle a prescrit de supprimer des chiffres
  #     exacts. Un témoin qui sort en 1 = le contrôle a poussé une dent de trop.
  echo "▶ Contrôle d'attributions complet (avec aspiration) sur les témoins conformes (doivent sortir en 0)…"
  CONF_N=0
  CONF_SAUTE=0
  for f in "$ROOT"/livrables/lecons/**/*stoicisme_14*.docx(N) "$ROOT"/livrables/lecons/**/*appli-ia_07*.docx(N) "$ROOT"/livrables/lecons/**/*placement-financier_14*.docx(N) "$ROOT"/outils/scripts/non_regression/temoins_attributions_conformes/*.docx(N); do
    [ -e "$f" ] || continue
    CONF_N=$((CONF_N+1))
    controle_complet "$f" "$CUR/$(basename "$f" .docx).txt"; rc=$?
    # ⚠️ 28/11/2026 — LA TOLÉRANCE EST ENFIN CONSULTÉE ICI, ET CE BLOC N'EN AVAIT AUCUNE. Elle
    #    gardait le bloc des étapes 5 bis depuis le 25/10 ; ce bloc-ci concluait à un « faux
    #    positif du contrôle » sans jamais demander si la PAGE n'avait pas simplement disparu.
    #    Le 22/11, `capsurvous.com` a cessé de résoudre et le témoin conforme d'ennéagramme n°6
    #    a refusé TOUS les pushs du dépôt — cinquième occurrence de cette classe, et la décision
    #    du jour a été un SKIP_NR=1 hors de son cas prévu, faute de cet appel.
    #    ⛔ Les quatre conditions de la tolérance restent entières : c'est le harnais qui MESURE
    #    que la page ne répond pas, et une page qui répond fait toujours refuser.
    SAUTE=0
    TOLC=""
    if [ "$rc" != "0" ] && [ "$rc" != "3" ]; then
      if TOLC=$(env -i $PY "$NR/tolerance_page_morte.py" "$CUR/$(basename "$f" .docx).txt" "$f" 2>&1); then
        SAUTE=1
        CONF_SAUTE=$((CONF_SAUTE+1))
      fi
    fi
    case $rc in
      0) l="✓ exit 0";;
      3) l="⟳ exit 3 après $ESSAIS essais — pages non lues, rien prouvé sur B : relancer --complet";;
      *) if [ "$SAUTE" = "1" ]; then
           l="⟳ NON JOUÉ — une page du témoin ne répond plus : le refus du contrôle est EXACT, mais ce n'est pas une régression du dépôt"
         else
           l="✗ exit $rc — un témoin conforme bloque : faux positif du contrôle"; STATUT=1
         fi;;
    esac
    [ "$ESSAIS" = "2" ] && [ "$rc" != "3" ] && l="$l (au 2e essai)"
    echo "  $l  $(basename "$f")  ($(grep -m1 '^VERDICT' "$CUR/$(basename "$f" .docx).txt" | cut -c1-80))"
    [ -n "$TOLC" ] && echo "        ↳ tolérance : $TOLC"
    # ⛔ UN TÉMOIN NON JOUÉ NE PEUT PAS PROUVER SES LIGNES : le contrôle a refusé, donc les lignes
    #    que les exigences ci-dessous cherchent sont absentes. On saute, et le COMPTE des sautés
    #    est imprimé après la boucle — ce que l'excuse coûte est dit, jamais tu.
    [ "$SAUTE" = "1" ] && continue
    # ⚠️ LA PASSE D N'EST PAS DANS LA RÉFÉRENCE (10/10/2026). passe_A.tsv ne stocke que le NOMBRE de
    #    problèmes bloquants des passes A/A2/A3/A4 : une passe non bloquante est invisible au diff —
    #    même piège que ㉜ le 09/10 et que le motif ② d'ai-act, inerte trois semaines. On exige donc
    #    la LIGNE, dans les DEUX sens, sur ce témoin : il reprend littéralement « 1 782 € » de
    #    lafinancepourtous.com et « 38 400 € x 45 % x (158 / 170) = 16 060,24 € » de service-public.fr,
    #    trois nombres à SÉPARATEUR DE MILLIERS qui sont tous sur leurs pages. Le bug corrigé le
    #    10/10/2026 les rendait tous les trois « A VERIFIER … absente des pages citees », et un nombre
    #    réellement absent sortait avec le même libellé qu'un nombre réellement présent.
    # ⚠️ ㉟ (11/10/2026) : « 50,4 » et « 50,6 » — la période orbitale de Chiron — sont écrits
    #    « 50.4 » et « 50.6 » par le Minor Planet Center. Avant ㉟ la passe D les donnait pour
    #    ABSENTS. Ce témoin ne prouve rien par son code de sortie (il sort en 3, deux de ses
    #    citations étant sur des pages illisibles) : c'est la LIGNE qui est exigée.
    if [[ "$(basename "$f")" == "2026-10-01_lecon-astrologie-karmique_09_locale.docx" ]]; then
      TL="$CUR/$(basename "$f" .docx).txt"
      N_LOC=$(grep -cE "^ +OK +50,[46] +-> .*ecrit « 50\.[46] »" "$TL")
      if [ "$N_LOC" -ge 2 ]; then
        echo "        ↳ ✓ ㉟ tient : $N_LOC nombre(s) français retrouvé(s) sous leur graphie anglaise"
      else
        echo "        ↳ ✗ ㉟ A PERDU SA DENT : « 50,4 » et « 50,6 » ne sont plus appariés à « 50.4 » et"
        echo "          « 50.6 » du Minor Planet Center ($N_LOC/2) — la passe D a reperdu la locale."
        STATUT=1
      fi
    fi
    # ⚠️ ㊱ (15/10/2026) LES GUILLEMETS COURBES. La demande portait sur les guillemets DROITS :
    #    ils étaient déjà appariés depuis l'origine de la boucle de B/B-FR, et la mesure sur la
    #    leçon astrologie-karmique n°11 l'a prouvé — ses trois citations anglaises entre " ont été
    #    vues, deux OK et une en ㉚. Le vrai manque était les COURBES, celles que Word substitue
    #    au ". Sur les 283 documents, UN SEUL perdait des citations de six mots ou plus : celui-ci,
    #    le Manuel d'Épictète, pour cinq d'entre elles.
    #    ⚠️ CE TÉMOIN NE PROUVE RIEN PAR SON CODE DE SORTIE — il sort en 0 AVANT comme APRÈS le
    #    portage, les cinq citations gagnées étant des traductions, donc non appariables et rendues
    #    en « A RELIRE » non bloquant. C'est la LIGNE qui est exigée, comme pour ㉜, D, ㉞ et ㉟.
    #    ⚠️ Et le portage lui-même a d'abord été une RÉGRESSION, mesurée avant commit : ajouter
    #    “ ” à l'alternance fait de “ un délimiteur et TRONQUE les spans « … » qui en contiennent
    #    — 21 documents raccourcis, et une capture tronquée est introuvable sur sa page, donc
    #    « ABSENTE » faux sur une passe BLOQUANTE. D'où un balayage COMPLÉMENTAIRE, qui n'ajoute
    #    que les citations courbes ne chevauchant aucune capture déjà faite : 1 document gagne,
    #    0 ne perd rien, 0 code de sortie ne change.
    if [[ "$(basename "$f")" == "2026-06-25_lecon-stoicisme_04_courbes.docx" ]]; then
      TL="$CUR/$(basename "$f" .docx).txt"
      N_CB=$(grep -cE "A RELIRE (Ce ne sont pas les événements qui troublent|Toute chose a deux anses)" "$TL")
      if [ "$N_CB" -ge 2 ]; then
        echo "        ↳ ✓ ㊱ tient : $N_CB citation(s) entre guillemets courbes “ ” vue(s) par B-FR"
      else
        echo "        ↳ ✗ ㊱ A PERDU SA DENT : les citations d'Épictète entre “ ” sont redevenues"
        echo "          invisibles à B-FR ($N_CB/2) — le balayage complémentaire ne mord plus."
        STATUT=1
      fi
    fi
    # ⚠️ L'EXEMPTION DE ㉞ SE GARDE AUSSI (11/10/2026) : ce témoin est la même leçon, dont le lien
    #    mort est DÉCLARÉ. S'il se mettait à bloquer, ㉞ refuserait un document honnête.
    if [[ "$(basename "$f")" == "2026-06-10_lecon-enneagramme_02_declaree.docx" ]]; then
      if grep -q "LE NOM DE DOMAINE NE RESOUT PAS" "$CUR/$(basename "$f" .docx).txt"; then
        echo "        ↳ ✗ ㉞ MORD À TORT : le lien est déclaré « ⛔ LIEN MORT … NE RESOUT PAS » dans le"
        echo "          document, et A6 le signale quand même — l'exemption de déclaration est cassée."
        STATUT=1
      else
        echo "        ↳ ✓ l'exemption de ㉞ tient : un lien mort déclaré ne bloque pas"
      fi
    fi
    if [[ "$(basename "$f")" == "2026-10-10_lecon-placement-financier_18_passeD.docx" ]]; then
      TD="$CUR/$(basename "$f" .docx).txt"
      # le séparateur est l'une des trois espaces que le contrôle neutralise (normale, insécable, fine) :
      # une virgule ne doit PAS compter, sinon « OK 0,625 » serait pris pour un nombre à séparateur.
      D_OK=$(grep -cE '^ +OK +[0-9]{1,3}[   ][0-9]{3}' "$TD")
      D_KO=$(grep -cE '^ +A VERIFIER [0-9]{1,3}[   ][0-9]{3}' "$TD")
      # ⚠️ SEUIL RAMENÉ DE 3 À 1 LE 11/10/2026, et ce n'est pas un affaiblissement : c'est la
      #    découverte que ce témoin reposait sur du CONTENU DE MARQUEUR. « 38 400 » et
      #    « 16 060,24 » ne figurent, dans ce document, que dans le marqueur du ¶110, qui cite
      #    l'exemple de service-public.fr. Depuis que la passe D écarte les marqueurs comme B et
      #    B-FR le font, elle ne les voit plus — à juste titre. Le seul nombre à séparateur du
      #    CORPS en contexte d'attribution est « 1 782 » (¶26). Exiger 3 reviendrait à exiger que
      #    la passe D relise les marqueurs.
      # 🧪 LA FORCE PERDUE EST REPRISE PAR UNE SECONDE EXIGENCE DE LIGNE : la ligne d'exemption
      #    doit être là ET nommer au moins deux nombres à séparateur. Ce témoin prouve donc
      #    maintenant les DEUX correctifs du même coup — le séparateur de milliers (10/10) et
      #    l'exclusion des marqueurs (11/10).
      D_EXEMPT=$(grep -cE 'valeur\(s\) ecartee\(s\) : elles ne figurent que dans un marqueur' "$TD")
      D_EXSEP=$(grep -oE 'un chiffre cite POUR MEMOIRE.*' "$TD" | grep -oE '[0-9]{1,3}[   ][0-9]{3}' | wc -l | tr -d ' ')
      if [ "$D_OK" -ge 1 ] && [ "$D_KO" = "0" ] && [ "$D_EXEMPT" -ge 1 ] && [ "$D_EXSEP" -ge 2 ]; then
        echo "        ↳ ✓ passe D tient : $D_OK nombre(s) à séparateur apparié(s), 0 donné pour absent,"
        echo "          et $D_EXSEP nombre(s) à séparateur écarté(s) parce qu'ils ne vivent que dans un marqueur"
      else
        echo "        ↳ ✗ PASSE D A PERDU SA DENT : $D_OK apparié(s) (1 au minimum), $D_KO donné(s) pour"
        echo "          absent(s) — « 1 782 » est sur sa page —, ligne d'exemption des marqueurs : $D_EXEMPT,"
        echo "          dont $D_EXSEP nombre(s) à séparateur (2 au minimum : « 38 400 » et « 16 060,24 »,"
        echo "          qui ne vivent que dans le marqueur du ¶110)."
        echo "          Ce témoin sort en 0 de toute façon : la passe D n'est pas bloquante. Lis sa section D."
        STATUT=1
      fi
    fi
  done
  if [ "$CONF_N" != "$ATTENDU_CONFORMES" ]; then
    echo "  ✗ $CONF_N témoin(s) conforme(s) contrôlé(s), $ATTENDU_CONFORMES attendu(s) — un document vivant a changé"
    echo "    de nom ou de dossier, ou une copie figée manque : rétablis-le, ou mets ATTENDU_CONFORMES à jour."
    STATUT=1
  else
    echo "  ✓ $CONF_N/$ATTENDU_CONFORMES témoin(s) conforme(s) contrôlé(s)"
  fi
  if [ "$CONF_SAUTE" != "0" ]; then
    echo "  ⟳ $CONF_SAUTE témoin(s) conforme(s) NON JOUÉ(S) — leurs passes ne sont plus gardées du"
    echo "    tout pendant la panne du tiers. C'est assumé (un faux refus coûte un livrable non"
    echo "    publié ; un vrai manqué coûte une relecture), mais ce n'est pas un ✓ : relis-les."
  fi
  # témoins d'AVANT correction pour le contrôle complet : ils doivent sortir en 1 (une citation prêtée à la
  # mauvaise page, ㉓ — veille iMac du 13/09/2026). Un témoin qui sort en 0 = le contrôle a perdu une dent.
  echo "▶ Témoins d'attributions d'avant correction (doivent sortir en 1)…"
  AVANT_N=0
  for f in "$ROOT"/outils/scripts/non_regression/temoins_attributions_avant_correction/*.docx(N); do
    [ -e "$f" ] || continue
    AVANT_N=$((AVANT_N+1))
    controle_complet "$f" "$CUR/temoin_attr_$(basename "$f" .docx).txt"; rc=$?
    case $rc in 1) l="✓ exit 1";; 3) l="⟳ exit 3 après $ESSAIS essais — la page de la source nommée n'a pas été lue, rien prouvé : relancer --complet";; *) l="✗ exit $rc — le témoin ne bloque plus"; STATUT=1;; esac
    [ "$ESSAIS" = "2" ] && [ "$rc" != "3" ] && l="$l (au 2e essai)"
    echo "  $l  $(basename "$f")  ($(grep -m1 'MAL ATTRIBUEE\|^ *INTERDIT\|^ *ABSENTE ' "$CUR/temoin_attr_$(basename "$f" .docx).txt" | cut -c1-90))"
    # ⚠️ UN TÉMOIN QUI SORT EN 1 NE DIT PAS POURQUOI (25/09/2026). Celui de la leçon
    #    appli-ia n°05 a plusieurs défauts : il sortirait en 1 sur sa seule citation
    #    anglaise absente, même si la passe C2 perdait toute sa dent. Or c'est LUI qui
    #    garde C2, la seule passe dont le sens REFUS n'avait aucun témoin permanent.
    #    On exige donc la LIGNE, pas seulement le code de sortie — même exigence que
    #    « lis la sortie, ne te contente pas du code de retour » (JOBS.md, 12/09/2026).
    # ⚠️ MÊME EXIGENCE POUR ㉜ (09/10/2026) : ce témoin sortirait en 1 sur la seule citation de Palmer,
    #    que ㉖ attrape. Ce qui prouve ㉜, c'est la LIGNE qui nomme l'ouvrage.
    if [[ "$(basename "$f")" == "2026-07-08_lecon-enneagramme_06_avant.docx" ]]; then
      if grep -q "SOURCE NOMMÉE SANS PAGE" "$CUR/temoin_attr_$(basename "$f" .docx).txt"; then
        echo "        ↳ ✓ ㉜ tient : $(grep -c "SOURCE NOMMÉE SANS PAGE" "$CUR/temoin_attr_$(basename "$f" .docx).txt") citation(s) prêtée(s) à un ouvrage toujours nommée(s)"
      else
        echo "        ↳ ✗ ㉜ A PERDU SA DENT : aucune citation prêtée à un ouvrage n'est plus signalée."
        echo "          Ce témoin sort en 1 pour la citation de Palmer (㉖) — lis sa sortie complète."
        STATUT=1
      fi
    fi
    # ⚠️ MÊME EXIGENCE POUR ㉞ (11/10/2026) : ce témoin n'a qu'UN défaut, et c'est le lien mort.
    #    S'il sortait en 1 pour autre chose, on ne saurait pas que A6 a perdu le HTTP 000 — d'où la LIGNE.
    if [[ "$(basename "$f")" == "2026-06-10_lecon-enneagramme_02_avant.docx" ]]; then
      if grep -q "LE NOM DE DOMAINE NE RESOUT PAS" "$CUR/temoin_attr_$(basename "$f" .docx).txt"; then
        echo "        ↳ ✓ ㉞ tient : le nom de domaine qui ne résout pas est toujours un lien mort"
      else
        echo "        ↳ ✗ ㉞ A PERDU SA DENT : www.davidstamile.com ne résout pas (HTTP 000, curl 6) et"
        echo "          n'est plus signalé. A6 est redevenue aveugle au 000 — lis sa section A6."
        STATUT=1
      fi
    fi
    if [[ "$(basename "$f")" == "2026-08-28_lecon-appli-ia_05.docx" ]]; then
      if grep -q "INTERDIT   8.2.2" "$CUR/temoin_attr_$(basename "$f" .docx).txt"; then
        echo "        ↳ ✓ C2 tient : « 8.2.2 près de vite.dev/guide » toujours INTERDIT"
      else
        echo "        ↳ ✗ C2 A PERDU SA DENT : « 8.2.2 près de vite.dev/guide » n'est plus refusé."
        echo "          Ce témoin sort peut-être en 1 pour une autre raison — lis sa sortie complète."
        STATUT=1
      fi
    fi
  done
  if [ "$AVANT_N" != "$ATTENDU_AVANT" ]; then
    echo "  ✗ $AVANT_N témoin(s) contrôlé(s), $ATTENDU_AVANT attendu(s) — un lot incomplet ne prouve rien :"
    echo "    rétablis le ou les témoins manquants, ou mets ATTENDU_AVANT à jour dans ce script."
    STATUT=1
  else
    echo "  ✓ $AVANT_N/$ATTENDU_AVANT témoin(s) d'avant correction contrôlé(s)"
  fi

  # ── 5 ter. LES TROIS ÉTAPES 5 BIS SORTIES DES PROMPTS — QUATRE DUOS ─────────
  # `controle_astrologie_karmique.py` (7 motifs) et `controle_psychopathologie.py`
  # (4 motifs) étaient inlinés dans leurs prompts — 12 398 et 5 520 octets réémis à
  # chaque tour. Sortis le 08/10/2026, ils sont devenus des scripts du dépôt que
  # PLUS AUCUN HARNAIS NE TESTAIT : une retouche de l'un des deux ne se serait vue
  # nulle part. Chacun se prouve ici DANS LES DEUX SENS.
  #   • un témoin CONFORME doit sortir en 0 (le contrôle laisse passer ce qui est juste) ;
  #   • une MUTATION du même document, fabriquée par muter_docx.py et détruite après,
  #     doit sortir en 1 (le contrôle mord encore).
  # ⚠️ POURQUOI UNE MUTATION ET PAS UN TÉMOIN FIGÉ DE REFUS. Au 08/10/2026, les seuls
  # documents que controle_astrologie_karmique.py refusait le faisaient sur SIX FAUX POSITIFS
  # du motif ⑤ — des exonymes français (« Cérès » pour « Ceres », « Alger » pour « Algiers »,
  # « Centre » pour « Center ») et l'étiquette de section « Citation » ; figer un de ces refus
  # aurait inscrit le bug dans le harnais, qui aurait échoué le jour de sa correction. 🟢 CE
  # JOUR EST ARRIVÉ LE 09/10/2026 : le correctif du prompt `stoicisme` a été porté, les six
  # faux positifs ont disparu, et la leçon n°10 sort désormais en 0. Le raisonnement ci-dessus
  # est donc HISTORIQUE — mais la mutation reste le bon instrument, pour une autre raison : un
  # témoin figé de refus prouve qu'un contrôle refuse encore un document DONNÉ, la mutation
  # prouve qu'il refuse encore une FAUTE, et c'est elle qui survit à une correction du document.
  # ⚠️ ET LA MUTATION DOIT TOMBER LÀ OÙ LE MOTIF REGARDE. Le motif ⑤ n'examine que les
  # paragraphes qui portent un lien dont la page répond 200 : un paragraphe AJOUTÉ en fin de
  # document ne l'atteint jamais. D'où le motif « nompropre », qui MODIFIE le premier paragraphe
  # à la fois lié et porteur d'un marqueur de source. Mesuré le 09/10/2026 : il sort en 1 sur le
  # seul motif ⑤.
  # ⚠️ EN --complet SEULEMENT : ces scripts rouvrent CHAQUE page listée du document (dix
  # pour la leçon d'astrologie, dont quatre fiches du MPC de 600 000 à 900 000 caractères ;
  # douze pour la veille ai-act, en 5 s). En --docs, qui est la porte des pushs de job et
  # doit rester en secondes, ils n'ont rien à faire.
  # 🆕 09/10/2026 — TROISIÈME DUO : controle_ai_act.py (11 motifs, 12 303 octets), sorti du
  # prompt d'ai-act-veille le même jour. Sa mutation est « alerte » : un paragraphe
  # « 🟢 Niveau d'alerte : VERT » injecté dans une note qui annonce des faits marquants,
  # ce qui déclenche son motif (6) — le seul des onze qui ne coûte AUCUN appel réseau.
  # ⚠️ ET CE CÂBLAGE A RÉVÉLÉ UN BUG DE muter_docx.py, resté invisible depuis le 08/10 :
  # sa branche « document portant un journal des corrections » insérait la mutation entre
  # <w:p> et <w:pPr> du paragraphe du titre, qui n'était alors plus un <w:p>…</w:p>
  # complet ; plus aucun paragraphe ne contenait « Journal des corrections », et le
  # contrôle lisait tout le journal. Le mutant restait un XML valide, donc rien ne le
  # disait, et le témoin d'astrologie n°09 — qui porte un journal — passait depuis deux
  # jours sur un document malformé. Corrigé : on repère le SPAN du paragraphe, et
  # muter_docx.py vérifie désormais l'XML, l'équilibre des <w:p> et la position de la
  # mutation avant le journal.
  echo "▶ Étapes 5 bis du dépôt (témoin conforme en 0, mutation en 1)…"
  # Quatre duos pour trois scripts : l'astrologie en a DEUX, et SUR DEUX DOCUMENTS DIFFÉRENTS.
  #   • n°09 + « ligature » → prouve que le motif ① mord ;
  #   • n°10 + « nompropre » → prouve que le motif ⑤ mord.
  # ⚠️ LE CHOIX DE LA n°10 N'EST PAS INDIFFÉRENT, c'est lui qui garde le correctif des exonymes
  # dans L'AUTRE SENS. La n°10 est le document qui portait les six faux positifs du motif ⑤ ;
  # elle sort en 0 depuis le portage du 09/10/2026, et elle est la SEULE chose du dépôt qui
  # retomberait en 1 si quelqu'un défaisait sa (sa(), EXO_, STRUCT_). Une mutation prouve qu'un
  # contrôle MORD ; un témoin conforme bien choisi prouve qu'il NE MORD PAS À TORT — il fallait
  # les deux, et c'est pourquoi ce duo-là ne réutilise pas le témoin de « ligature ».
  # Coût : 11 s par passage du contrôle astro, mesuré — négligeable sur un --complet de 7 min.
  # 6 depuis le 10/10/2026 : deux duos ajoutés sur controle_ai_act.py en portant norm4 — « citation »
  # (le motif (1) doit continuer à refuser une citation fabriquée) et « 0:typo » (il ne doit PAS
  # refuser une citation que la page écrit avec une espace avant sa ponctuation).
  ATTENDU_5BIS=7
  CB_N=0
  CB_SKIP=0
  MUTDIR=$(mktemp -d "${TMPDIR:-/tmp}/nr5bis.XXXXXX")
  # Le chemin du témoin est relatif à la racine du dépôt : le troisième duo est une VEILLE,
  # pas une leçon, et l'ancien préfixe livrables/lecons/ était codé en dur (09/10/2026).
  for duo in \
    "controle_astrologie_karmique.py|livrables/lecons/astrologie-karmique/2026-10-01_lecon-astrologie-karmique_09_chiron-corps-reel-blessure-symbolique.docx|ligature" \
    "controle_psychopathologie.py|livrables/lecons/psychopathologie/2026-10-05_lecon-psychopathologie_19_ethique-consentement-contrainte-sante-mentale.docx|fraction" \
    "controle_ai_act.py|sources/veille/ai-act/2026-10-09_veille_ai-act.docx|alerte" \
    "controle_astrologie_karmique.py|livrables/lecons/astrologie-karmique/2026-10-08_lecon-astrologie-karmique_10_lilith-points-fictifs-statut-objets.docx|nompropre" \
    "controle_ai_act.py|sources/veille/ai-act/2026-10-09_veille_ai-act.docx|citation" \
    "controle_ai_act.py|sources/veille/ai-act/2026-10-09_veille_ai-act.docx|0:typo" \
    "controle_ai_act.py|sources/veille/ai-act/2026-10-09_veille_ai-act.docx|taille"; do
    SC="${duo%%|*}"; RESTE="${duo#*|}"; REL="${RESTE%%|*}"; MOTIF="${RESTE##*|}"
    # ⚠️ CONVENTION « 0:motif » (10/10/2026) : le mutant doit être ACCEPTÉ, pas refusé. Un
    #    normaliseur qu'on ÉLARGIT doit se prouver DANS LES DEUX SENS — une mutation qui doit
    #    sortir en 1 garde sa dent, une mutation qui doit sortir en 0 garde l'élargissement.
    #    Sans la seconde, rien n'empêche de resserrer le normaliseur demain : les quatre autres
    #    duos continueraient de passer.
    ATTENDU_MUT=1
    case "$MOTIF" in 0:*) ATTENDU_MUT=0; MOTIF="${MOTIF#0:}";; esac
    DOC="$ROOT/$REL"
    if [ ! -f "$DOC" ] || [ ! -f "$ROOT/outils/scripts/$SC" ]; then
      echo "  ✗ $SC : témoin ou script introuvable ($REL) — rétablis-le, ou mets ce bloc à jour."
      STATUT=1; continue
    fi
    CB_N=$((CB_N + 1))
    env -i /usr/bin/python3 "$ROOT/outils/scripts/$SC" "$DOC" > "$CUR/5bis_$MOTIF.txt" 2>&1; rc=$?
    # ⚠️ 27/10/2026 — L'ALERTE DU CONTRÔLE EST REMONTÉE ICI, SANS QUOI PERSONNE NE LA LIT. Ce
    #    bloc CAPTURE la sortie des 5 bis dans un fichier et n'imprime qu'un ✓/✗ ; et le job
    #    psychopathologie est supprimé depuis le 15/10, donc aucune exécution planifiée ne lit
    #    plus cette sortie. Une alerte que rien ne remonte est décorative — règle du 15/10.
    #    NON BLOQUANTE : la cause serait le gabarit d'un TIERS, pas une régression du dépôt.
    grep -h 'ALERTE ÉTIQUETTE HAS' "$CUR/5bis_$MOTIF.txt" 2>/dev/null | sed 's/^/  ⚠ /'
    if [ "$rc" != "0" ]; then
      # ⟳ TOLÉRANCE « PAGE NON LUE » (25/10/2026) — voir le bloc 0 sexies et l'en-tête du script
      #   appelé. Quatre conditions, toutes nécessaires : synthèse de refus de forme connue ·
      #   AUTANT de lignes nommant une page QUE de motifs annoncés · chaque page dans les rels DU
      #   TÉMOIN (un contrôle saboté qui imprimerait une excuse ne s'excuse pas) · injoignable
      #   MESURÉE ici, faisceau compris. Le sens d'échec du comptage est le refus.
      # ⚠️ Et la mutation n'est PAS jouée : son verdict dépend des mêmes pages. Un duo non joué
      #   est un duo NON GARDÉ — c'est assumé, et compté ligne par ligne plus bas.
      if TOL=$(env -i $PY "$NR/tolerance_page_morte.py" "$CUR/5bis_$MOTIF.txt" "$DOC" 2>&1); then
        echo "  ⟳ $SC : duo « $MOTIF » NON JOUÉ — $TOL"
        CB_SKIP=$((CB_SKIP + 1))
      else
        echo "  ✗ $SC : le témoin conforme sort en $rc — faux positif du contrôle : $(tail -1 "$CUR/5bis_$MOTIF.txt")"
        echo "    (tolérance « page non lue » REFUSÉE : $TOL)"
        STATUT=1
      fi
    else
      MUT="$MUTDIR/mutant_$MOTIF.docx"
      if ! /usr/bin/python3 "$NR/muter_docx.py" "$DOC" "$MUT" "$MOTIF" > /dev/null 2>&1; then
        echo "  ✗ $SC : la mutation « $MOTIF » n'a pas pu être fabriquée — rien n'est prouvé."
        STATUT=1
      else
        env -i /usr/bin/python3 "$ROOT/outils/scripts/$SC" "$MUT" > "$CUR/5bis_mut_$MOTIF.txt" 2>&1; rcm=$?
        if [ "$rcm" = "$ATTENDU_MUT" ]; then
          echo "  ✓ $SC : témoin conforme exit 0, mutation « $MOTIF » exit $ATTENDU_MUT$([ "$ATTENDU_MUT" = "0" ] && echo " (acceptation attendue)")"
        elif [ "$ATTENDU_MUT" = "0" ]; then
          echo "  ✗ $SC : la mutation « $MOTIF » sort en $rcm au lieu de 0 — LE CONTRÔLE MORD À TORT"
          echo "    (une citation que la page écrit avec une espace avant sa ponctuation est refusée :"
          echo "     le portage de norm4 a été défait, ou resserré)"
          echo "    $(tail -1 "$CUR/5bis_mut_$MOTIF.txt")"
          STATUT=1
        else
          echo "  ✗ $SC : la mutation « $MOTIF » sort en $rcm au lieu de 1 — LE CONTRÔLE NE MORD PLUS"
          echo "    $(tail -1 "$CUR/5bis_mut_$MOTIF.txt")"
          STATUT=1
        fi
      fi
      rm -f "$MUT"
    fi
  done
  rmdir "$MUTDIR" 2>/dev/null
  if [ "$CB_N" != "$ATTENDU_5BIS" ]; then
    echo "  ✗ $CB_N étape(s) 5 bis contrôlée(s), $ATTENDU_5BIS attendue(s) — un lot incomplet ne"
    echo "    prouve rien : rétablis le script ou le témoin manquant, ou mets ATTENDU_5BIS à jour."
    STATUT=1
  fi
  # ⚠️ UN DUO NON JOUÉ NE SE TAIT PAS. L'excuse évite un faux refus, elle ne prouve rien : pendant
  #    la panne d'un tiers, les motifs de ce duo ne sont plus gardés DU TOUT. Dit à chaque passage.
  if [ "$CB_SKIP" != "0" ]; then
    echo "  ⚠️ $CB_SKIP duo(s) 5 bis non joué(s) sur $CB_N — page(s) injoignable(s) côté tiers, mesurée(s)"
    echo "     par le harnais : ces motifs ne sont PAS gardés dans ce passage. Rejoue --complet quand"
    echo "     le site répond, avant de croire le bloc 5 bis vert."
  fi

  # ── 5 ter bis. DÉLIMITATION DES BLOCS D'ARTICLE DE controle_ai_act.py (16/10/2026) ──
  # Le motif (2) confrontait au lien de SON bloc des noms d'actes et des citations
  # appartenant aux blocs SUIVANTS : le corps d'un bloc s'arrêtait à la première ligne vide,
  # or la veille du 16/10 n'en met aucune entre ses articles. Le corps de l'« Article 1 »
  # courait sur 10 569 caractères au lieu de 1 392, et la note recevait DEUX refus bloquants
  # pour des chaînes qui ne sont pas les siennes — dont « Publication 09 October 2026 », que
  # la passe B-FR appariait en OK au même moment sur la bonne page. Les deux contrôles se
  # contredisaient, et c'était celui-ci qui avait tort.
  # ⚠️ CE TÉMOIN NE PEUT PAS ÊTRE JUGÉ SUR SON SEUL CODE DE SORTIE : il sort en 1 AVANT comme
  #    APRÈS le correctif, puisqu'il garde un refus légitime — « EU AI Act » prêté à un
  #    article qui parle de l'« EU AI Office ». C'est la LIGNE qui est exigée, et dans LES
  #    DEUX SENS : une ligne INTERDITE (le lien de l'Article 1, qui ne doit plus apparaître
  #    dans aucun refus) et une ligne REQUISE (le refus légitime, qui doit subsister).
  #    Sans la ligne interdite, on ne saurait pas que le saignement de bloc est revenu ;
  #    sans la ligne requise, un motif entièrement mort passerait pour corrigé.
  echo "▶ Délimitation des blocs d'article de controle_ai_act.py (16/10/2026)"
  BL_D="$ROOT/outils/scripts/non_regression/temoins_ai_act_blocs"
  BL_F="$BL_D/2026-10-16_veille_ai-act_blocs.docx"
  if [ -f "$BL_F" ]; then
    BL_OUT="$CUR/ai_act_blocs.txt"
    env -i $PY "$ROOT/outils/scripts/controle_ai_act.py" "$BL_F" > "$BL_OUT" 2>&1
    BL_RC=$?
    # ⚠️ DEUX LIGNES INTERDITES — une par saignement, car il y en avait DEUX :
    #    ① le lien de l'« Article 1 », quand le corps courait jusqu'à la première ligne vide ;
    #    ② tout « ACTE NOMMÉ ABSENT », car l'acte « EU AI Act » venait du titre d'une AUTRE
    #       source avalée par le dernier bloc. Cette copie figée n'a aucun refus d'acte juste.
    # ET UNE LIGNE REQUISE : le refus d'héritage, qui est le VRAI défaut que cette copie
    #    conserve — le paragraphe DDADUE sans lien ni « non vérifié ». Sans elle, un motif
    #    entièrement mort passerait pour corrigé.
    BL_SAIGNE=$(grep -c "special-meeting-ai-scientific-panel" "$BL_OUT")
    BL_ACTE=$(grep -c "ACTE NOMMÉ ABSENT" "$BL_OUT")
    BL_VRAI=$(grep -c "HÉRITAGE SANS SOURCE NI RÉSERVE" "$BL_OUT")
    if [ "$BL_RC" = 1 ] && [ "$BL_SAIGNE" = 0 ] && [ "$BL_ACTE" = 0 ] && [ "$BL_VRAI" -ge 1 ]; then
      echo "  ✓ les blocs tiennent : aucun refus prêté à un autre bloc, et le vrai défaut subsiste"
    else
      [ "$BL_SAIGNE" != 0 ] && echo "  ✗ LE SAIGNEMENT DE BLOC EST REVENU : $BL_SAIGNE refus prêté(s) au lien de"
      [ "$BL_SAIGNE" != 0 ] && echo "    l'Article 1 pour des chaînes qui appartiennent aux blocs suivants."
      [ "$BL_ACTE" != 0 ] && echo "  ✗ $BL_ACTE refus d'ACTE : le dernier bloc avale de nouveau le titre d'une"
      [ "$BL_ACTE" != 0 ] && echo "    autre source (« Timeline for the Implementation of the EU AI Act »)."
      [ "$BL_VRAI" = 0 ] && echo "  ✗ le vrai défaut a disparu : le paragraphe DDADUE sans lien ni « non vérifié »"
      [ "$BL_VRAI" = 0 ] && echo "    n'est plus refusé — le motif (5) ne mord plus du tout."
      [ "$BL_RC" != 1 ] && echo "  ✗ code de sortie $BL_RC, 1 attendu"
      STATUT=1
    fi
  else
    echo "  ✗ témoin absent : $BL_F"
    STATUT=1
  fi

  # ── 5 quater. RELECTURE À L'ÉDITION PRÉCÉDENTE ET À SA FICHE (12/10/2026) ────
  # `controle_edition_precedente.py` est le premier contrôle du dépôt qui regarde AILLEURS que
  # dans le document qu'on lui donne. Il n'est donc PAS dans la référence (passe_A.tsv ne stocke
  # que les passes A/A2/A3/A4 d'un document isolé) : comme ㉜, la passe D, ㉞ et ㉟, il lui faut
  # son témoin et une EXIGENCE DE LIGNE.
  # LE DUO EST UN VRAI INCIDENT, FIGÉ DANS LES DEUX ÉTATS. L'entrée 7 du journal de la veille
  # iMac du 04/10/2026 retirait « TSMC » du procédé du M6, « le fondeur n'étant pas nommé sur la
  # page citée ». L'édition du 11/10 l'a réécrit « 2 nm (TSMC N2) » — correction défaite, sept
  # jours plus tard, dans le document même que la note avait relu pour sa continuité.
  #   • temoins_edition_precedente/rejeu/      : le 11/10 AVANT correction → doit sortir en 1
  #     ET porter la ligne « INTERDIT « TSMC » ». Sans la ligne, n'importe quel autre jeton
  #     ferait passer le témoin : le code de sortie seul ne prouve pas QUEL rejeu est vu.
  #   • temoins_edition_precedente/conforme/   : le 11/10 APRÈS correction → doit sortir en 0.
  # Chaque dossier porte sa propre copie de l'édition N-1 et de la FICHE de celle-ci, puisque le
  # contrôle les cherche à côté du document : deux fichiers de même nom ne peuvent pas cohabiter.
  echo "▶ Relecture à l'édition précédente (rejeu en 1 avec sa ligne, conforme en 0)…"
  # 🔴 TROISIÈME TÉMOIN AJOUTÉ LE 14/10/2026, APRÈS UN FAUX REFUS EN PRODUCTION. Le contrôle a
  # refusé trois fois le push du job serafin-ph-veille du 14/10 sur deux jetons — « Inaccessible »
  # (de « ⛔ Inaccessible (404) ») et « Semaine » (de « Semaine creuse ») : deux mots ordinaires,
  # capitalisés parce qu'ils ouvrent une cellule, et que la série emploie chaque semaine. La borne a
  # été resserrée (dénonciation EXIGÉE, et jeton hors tête de citation). ⚠️ ET LES DEUX TÉMOINS
  # EXISTANTS NE GARDENT PAS CE RESSERREMENT : sabotage vérifié le 14/10/2026 — en retirant
  # l'exigence de dénonciation, « rejeu » sort toujours en 1 AVEC sa ligne TSMC et « conforme »
  # toujours en 0, tandis que la paire SERAFIN rebascule en 1. C'est la même leçon que la convention
  # « 0: » du 10/10 : un motif qu'on RESSERRE a besoin d'un témoin qui doit être ACCEPTÉ, sinon rien
  # n'empêche de le réélargir demain et de refuser à nouveau un livrable juste.
  # 🔴 QUATRIÈME ET CINQUIÈME TÉMOINS, LE 19/10/2026 — DEUXIÈME FAUX REFUS EN PRODUCTION.
  # Le motif ① a refusé trois fois le push de la veille has-actualite du 19/10 sur le jeton
  # « Commission », retiré du corps du 12/10 par une correction JUSTE (la note y attribuait trois
  # validations « à la Commission en charge du social et du médico-social (CSMS) », qu'aucune page
  # n'écrivait). Le 19/10 écrit « Commission de la transparence (21/10) — hors secteur social &
  # médico-social », fait EXACT et vérifié sur le calendrier HAS. Les deux axes du 14/10 ne
  # séparaient pas ce cas : la citation EST dénoncée, le jeton n'est PAS en tête.
  # LA BORNE RETENUE — un jeton revenu ne bloque que s'il revient ACCOMPAGNÉ d'un autre mot de sa
  # citation à moins de 80 caractères, le vocabulaire de la série étant écarté (un mot présent 5
  # fois ou plus dans le corps de N-1). Trois autres bornes ont été mesurées puis abandonnées,
  # dont une qui cassait le témoin FONDATEUR : le détail est dans l'en-tête du contrôle.
  # LES DEUX NOUVEAUX TÉMOINS SONT LES DEUX CÔTÉS DE CETTE BORNE, et le second DOIT ÊTRE ACCEPTÉ :
  #   • rejeu_2031/            : la veille imac du 18/10 AVANT correction → 1, avec sa ligne
  #     « INTERDIT « 2031 » » — le vrai rejeu, où « Microsoft » accompagne à 47 caractères ;
  #   • faux_refus_commission/ : la veille has-actualite du 19/10 → 0, avec sa ligne
  #     « À RELIRE « Commission » » — le mot revient SEUL, le seul accompagnateur non calendaire
  #     étant « CSMS » à 128 caractères. Sans l'exigence de ligne, un retour au blocage
  #     inconditionnel laisserait ce témoin vert sur un simple exit 0 impossible à distinguer.
  ATTENDU_EDPREC=5
  EP_N=0; EPD="$NR/temoins_edition_precedente"
  for cas in "rejeu|1|INTERDIT « TSMC »|2026-10-11_veille_imac.docx|2026-10-04_veille_imac" \
             "conforme|0||2026-10-11_veille_imac.docx|2026-10-04_veille_imac" \
             "faux_refus|0||2026-10-14_veille_SERAFIN-PH.docx|2026-10-07_veille_SERAFIN-PH" \
             "rejeu_2031|1|INTERDIT « 2031 »|2026-10-18_veille_imac.docx|2026-10-11_veille_imac" \
             "faux_refus_commission|0|À RELIRE « Commission »|2026-10-19_veille_has-actualite.docx|2026-10-12_veille_has-actualite"; do
    NOM="${cas%%|*}"; RST="${cas#*|}"; ATT="${RST%%|*}"; RST2="${RST#*|}"
    LIGNE="${RST2%%|*}"; RST3="${RST2#*|}"; FICH="${RST3%%|*}"; PREC="${RST3##*|}"
    DOC="$EPD/$NOM/$FICH"
    if [ ! -f "$DOC" ] || [ ! -f "$EPD/$NOM/$PREC.docx" ] \
       || [ ! -f "$EPD/$NOM/$PREC.fiche.md" ]; then
      echo "  ✗ témoin « $NOM » incomplet — il lui faut l'édition N, l'édition N-1 et la fiche de N-1."
      STATUT=1; continue
    fi
    EP_N=$((EP_N + 1))
    env -i "$PY" "$ROOT/outils/scripts/controle_edition_precedente.py" "$DOC" \
        > "$CUR/edprec_$NOM.txt" 2>&1; rc=$?
    if [ "$rc" != "$ATT" ]; then
      echo "  ✗ témoin « $NOM » sort en $rc au lieu de $ATT — $(tail -1 "$CUR/edprec_$NOM.txt")"
      [ "$ATT" = "1" ] && echo "    LA RELECTURE NE MORD PLUS : une correction défaite ne serait plus vue."
      [ "$ATT" = "0" ] && echo "    LA RELECTURE MORD À TORT : une édition honnête serait refusée$([ "$NOM" = "faux_refus" ] && echo " — c'est le faux refus du 14/10/2026 qui revient")."
      STATUT=1
    elif [ -n "$LIGNE" ] && ! grep -q "$LIGNE" "$CUR/edprec_$NOM.txt"; then
      echo "  ✗ témoin « $NOM » sort bien en 1, mais SANS la ligne « $LIGNE » :"
      echo "    le code de sortie ne dit pas QUEL rejeu est vu — le jeton attendu n'est plus détecté."
      STATUT=1
    else
      echo "  ✓ témoin « $NOM » exit $ATT$([ -n "$LIGNE" ] && echo " avec sa ligne « $LIGNE »")"
    fi
  done
  if [ "$EP_N" != "$ATTENDU_EDPREC" ]; then
    echo "  ✗ $EP_N témoin(s) de relecture contrôlé(s), $ATTENDU_EDPREC attendu(s) — rétablis le"
    echo "    dossier manquant, ou mets ATTENDU_EDPREC à jour."
    STATUT=1
  fi
fi
# ---- Témoins de ㊳ : livrable issu d'un run échoué (16/10/2026) ----
# ㊳ est BLOQUANT depuis le 16/10, et sa seule porte de sortie est une DÉCLARATION du
# document lui-même. Les deux sens se prouvent donc, et le code de sortie suffit ici —
# contrairement à la plupart des motifs du dépôt, celui-ci n'a qu'un verdict binaire.
# ⚠️ Le sens REFUS se joue sur une copie placée dans un chemin qui s'apparie au job : le
#    contrôle lie un document à son run par la DATE de son nom et le dossier de sa série.
#    La copie figée réutilisée est celle de temoins_ai_act_blocs, qui date d'AVANT la
#    correction du 16/10 — elle n'a donc aucun journal, donc aucune déclaration. Aucun
#    nouveau témoin n'est figé pour cela.
# 🔴 16/11/2026 — ET CES DEUX TÉMOINS ONT BLOQUÉ TOUS LES PUSHS DU DÉPÔT, POUR UNE CAUSE QUI
#    N'EST NI LE CONTRÔLE NI LES DOCUMENTS : LE LOG DU 16/10 A ÉTÉ PURGÉ. run_job.sh:535
#    efface les logs à 30 jours, et 16/10 + 30 = 15/11. Mesuré : 0 log 20261016, le plus
#    ancien survivant est du 23/10. Sans log, verdict() rend None — SORTIE VIDE, exit 0 —
#    donc le sens acceptant ne trouvait plus sa ligne et le sens refus obtenait 0 au lieu de
#    1 : LES DEUX SENS TOMBAIENT POUR UNE SEULE CAUSE. Septième « témoin VIVANT périmé tout
#    seul » du dépôt (15, 22, 23/10, 04/11, 11/11), et le PREMIER dont l'horloge est une
#    purge du dépôt lui-même : les commentaires de ce bloc raisonnaient sur le CONTENU du
#    document figé, jamais sur la survie de son log.
# 🟢 Le log est donc FIGÉ dans non_regression/temoins_logs/, reconstruit des mesures
#    consignées (JOBS.md:1366, :1494, :3168, :5718) et non inventé — la preuve est que la
#    sortie du contrôle sur ce log est IDENTIQUE à celle que JOBS.md:1494 cite du log réel.
#    Le contrôle reçoit --logs, un drapeau que la production ne passe jamais.
# ⛔ AUCUNE BORNE DE PLUS N'EST AJOUTÉE, ET C'EST MESURÉ : un log vidé, tronqué, ou un
#    --logs retiré redonnent tous une sortie vide, donc les deux exigences de ligne qui
#    suivent (« DÉCLARÉ par le document » et « REFUSÉ ») les attrapent déjà. Ce sont elles
#    qui ont attrapé la purge.
if [ "$MODE" != "--docs" ] && [ -x "$ROOT/outils/scripts/controle_livrable_du_job.py" ]; then
  echo "▶ Témoins de ㊳ (livrable d'un run échoué : refusé, sauf s'il le déclare)"
  LJ_KO=0
  LJ_VIVANT="$ROOT/sources/veille/ai-act/2026-10-16_veille_ai-act.docx"
  LJ_FIGE="$ROOT/outils/scripts/non_regression/temoins_ai_act_blocs/2026-10-16_veille_ai-act_blocs.docx"
  LJ_LOGS="$ROOT/outils/scripts/non_regression/temoins_logs"
  LJ_LOG="$LJ_LOGS/ai-act-veille_20261016_090301.log"
  if [ -f "$LJ_VIVANT" ] && [ -f "$LJ_FIGE" ] && [ -f "$LJ_LOG" ]; then
    # sens ACCEPTANT : le document corrigé DÉCLARE son échec et sa relecture
    LJ_A="$CUR/lj_accepte.txt"
    if env -i $PY "$ROOT/outils/scripts/controle_livrable_du_job.py" --logs "$LJ_LOGS" \
         "$LJ_VIVANT" > "$LJ_A" 2>&1 \
       && grep -q "DÉCLARÉ par le document" "$LJ_A"; then
      echo "  ✓ sens acceptant : le livrable qui DÉCLARE son échec et sa relecture passe"
    else
      echo "  ✗ sens acceptant : un livrable qui déclare tout ce qu'il faut est REFUSÉ —"
      echo "    ㊳ bloquant sans exemption praticable est un piège, pas un garde."
      LJ_KO=1
    fi
    # sens REFUS : la copie d'avant correction ne déclare rien
    LJ_T="$CUR/sources/veille/ai-act"
    mkdir -p "$LJ_T"
    cp "$LJ_FIGE" "$LJ_T/2026-10-16_veille_ai-act.docx"
    LJ_R="$CUR/lj_refuse.txt"
    if env -i $PY "$ROOT/outils/scripts/controle_livrable_du_job.py" --logs "$LJ_LOGS" \
         "$LJ_T/2026-10-16_veille_ai-act.docx" > "$LJ_R" 2>&1; then
      echo "  ✗ sens refus : un livrable d'un run ÉCHOUÉ sans aucune déclaration PASSE —"
      echo "    ㊳ ne mord plus, et rien n'empêche de publier ce que personne n'a vérifié."
      LJ_KO=1
    elif ! grep -q "REFUSÉ" "$LJ_R"; then
      echo "  ✗ sens refus : exit 1 obtenu mais sans la ligne « REFUSÉ » — on ne saurait pas"
      echo "    POURQUOI le push est bloqué, et un refus muet se contourne au lieu de se lire."
      LJ_KO=1
    else
      echo "  ✓ sens refus : le livrable d'un run échoué qui ne déclare rien est refusé"
    fi
    [ "$LJ_KO" = 1 ] && STATUT=1
  else
    echo "  ✗ témoin(s) absent(s) — le vivant, la copie figée ou le LOG FIGÉ manque"
    echo "    (le log du 16/10 est purgé depuis le 15/11/2026 : sans la copie figée de"
    echo "     temoins_logs/, le contrôle ne peut plus attribuer le run, et il se TAIT.)"
    STATUT=1
  fi
fi

# ---- Témoins de supprimer_job.sh (15/10/2026) ----
# supprimer_job.sh exécute les SIX gestes d'une suppression de job, et son GARDE-FOU est la
# seule chose qui l'empêche de partir trop tôt : il appelle controle_clauses_parcours.py et
# refuse tant que les leçons réelles sont sous le compte annoncé. Sans témoin, personne ne
# saurait que ce garde-fou a cessé de mordre — et le prix d'un garde-fou muet est un BILAN
# de parcours jamais produit, comme l'inverse a déjà coûté une 11e leçon à revenus-passifs.
# ⚠️ CES TÉMOINS N'EXERCENT QUE LES DIRECTIONS LISIBLES SEULES, et c'est délibéré : le chemin
#    --confirmer écrit dans jobs_config.json, relance setup_launchd.sh et retire un .plist du
#    HOME. Le jouer ici endommagerait launchd pour de vrai. CE QUI RESTE DONC NON COUVERT :
#    que les six gestes soient tous accomplis. Cela a été validé à la main le 15/10/2026 sur
#    les trois suppressions du jour, et l'est à chaque usage par les vérifications finales du
#    script (config, .plist et launchctl doivent concorder ; ids du skill = ids de la config).
# Sans réseau, sans jeton, moins d'une seconde. Pas en --docs : c'est la porte des documents.
if [ "$MODE" != "--docs" ] && [ -x "$ROOT/outils/scripts/supprimer_job.sh" ]; then
  echo "▶ Témoins de supprimer_job.sh (le garde-fou doit refuser avant le bilan)"
  nr_lance outils/scripts/supprimer_job.sh
  SJ="$ROOT/outils/scripts/supprimer_job.sh"
  SJ_KO=0
  # LES DEUX CONFIGS SONT FABRIQUÉES ICI puis détruites, comme une mutation : l'une déclare
  # pour le parcours témoin le nombre de leçons RÉELLEMENT sur le disque (parcours complet,
  # le garde-fou doit laisser passer), l'autre ce nombre PLUS UN (parcours incomplet, il doit
  # refuser). Un témoin figé se périmerait à chaque leçon.
  # 🔴 22/10/2026 — ET C'EST EXACTEMENT CE QUI EST ARRIVÉ AU SCÉNARIO DE REFUS. Il tournait
  #    contre la config RÉELLE et sur `astrologie-karmique-lecon`, dont le parcours était à
  #    11/12 le jour où ces témoins ont été écrits : il exigeait « exit 1 · il manque ». Le
  #    bilan livré le 22/10 à 9h33 a porté le parcours à 12/12, le garde-fou a — correctement
  #    — laissé passer, et le témoin a crié « exit 0, 1 attendu ». LE HARNAIS EST ALORS SORTI
  #    EN 1 ET BLOQUAIT TOUS LES PUSHS DU DÉPÔT, comme le motif ⑩ de controle_ai_act le 15/10.
  #    Mesuré au même endroit, version HEAD et version corrigée : plan identique, exit 0 pour
  #    les deux — le témoin s'était périmé seul, aucun code n'avait changé. Troisième fois que
  #    « un témoin VIVANT qui annote une propriété volatile périme tout seul » se vérifie.
  #    ⚠️ Et les cinq scénarios étaient ancrés sur le job qu'on allait SUPPRIMER : la
  #    suppression seule les aurait tous fait répondre « job inconnu ». Le recâblage du 22/10
  #    les ancrait donc sur un parcours de leçons ENCORE dans la config — correctif qui n'a
  #    tenu que cinq jours, voir le bloc du 27/10 juste en dessous.
  # ⚠️ 17/10/2026 — ON COMPARE AVANT/APRÈS, PAS À UN ARBRE PROPRE. La première version
  #    exigeait que les quatre fichiers soient NON MODIFIÉS dans l'arbre de travail : elle
  #    confondait « sale » et « sali par le test ». Mesuré ce jour : l'édition des prompts de
  #    trois jobs rendait jobs_config.json modifié, et le témoin criait « les appels de plan
  #    ont MODIFIÉ 1 fichier(s) » — un faux refus qui bloquait le push de ce correctif même.
  #    Ce qu'il faut vérifier, c'est que les appels de plan ne changent RIEN : on photographie
  #    l'état avant, on le rephotographie après, et on compare les deux.
  SJ_AV=$(cd "$ROOT" && git status --porcelain jobs_config.json outils/scripts/run_job.sh \
          outils/scripts/setup_launchd.sh .claude/skills/lancer-job/SKILL.md 2>/dev/null); SJ_AVE=$?
  # 🔴 27/10/2026 — LE JOB TÉMOIN N'EST PLUS UN JOB DE LA CONFIG, IL EST FABRIQUÉ. La
  #    suppression de `hypnose-lecon`, `placement-financier-lecon` et `stoicisme-lecon` ce
  #    jour-là laisse la config SANS AUCUN job de parcours de leçons : ancré sur l'un des
  #    trois, ce lot aurait répondu « job inconnu » cinq fois et le harnais serait sorti en 1,
  #    bloquant TOUS les pushs — la QUATRIÈME fois que « un témoin VIVANT périme tout seul »
  #    mord, après le motif ⑩ (15/10), ce même lot (22/10) et une page tierce (23/10).
  #    Le job est donc INJECTÉ dans les deux configs fabriquées, et il pointe vers un parcours
  #    CLOS — `dzogchen`, 20 leçons sur le disque, job supprimé le 15/10 — dont le compte ne
  #    peut plus bouger : la seule chose encore vivante dans ce verdict est un dossier figé.
  SJ_JOBT="dzogchen-lecon"
  SJ_CFG="$CUR/cfg_parcours_complet.json"
  SJ_CFGI="$CUR/cfg_parcours_incomplet.json"
  env -i $PY - "$ROOT" "$SJ_CFG" "$SJ_CFGI" "$SJ_JOBT" <<'PYSJ' || { echo "  ✗ configs de test non fabriquées"; SJ_KO=1; }
import glob, json, re, subprocess, sys
racine, complet, incomplet, jid = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
parcours = re.sub(r"-lecon$", "", jid)
n = len(glob.glob(racine + "/livrables/lecons/" + parcours + "/*.docx"))
assert n > 0, "aucune leçon sur le disque pour " + parcours
# 🔴 22/10/2026 — ON RÉÉCRIT LES TROIS FORMES QUE LE CONTRÔLE SAIT LIRE, PAS UNE DEVINÉE.
#    Première version : re.subn(r"\b\d+ LEÇONS"). Elle rendait 1 substitution — donc
#    « réussie » — et controle_clauses_parcours.py lisait toujours « annoncé 20 », parce que
#    son annonce() cherche « en N LEÇONS », « (N leçons) » ou « — N leçons : », et que ce job
#    porte la DEUXIÈME. Une substitution qui compte ses coups ne prouve pas qu'elle a touché
#    ce que le lecteur lit : d'où la VÉRIFICATION DE BOUT EN BOUT ci-dessous, qui rappelle le
#    contrôle sur la config fabriquée et exige le compte voulu.
FORMES = ((r"en\s+\d+\s+LEÇONS", "en %d LEÇONS"), (r"\(\d+\s+leçons\)", "(%d leçons)"),
          (r"—\s*\d+\s+leçons\s*:", "— %d leçons :"), (r"limite de \d+", "limite de %d"))
# Le prompt du job témoin est un GABARIT, et son compte annoncé est volontairement FAUX (1) :
# les quatre formes de FORMES doivent donc toutes être réécrites pour que la vérification de
# bout en bout lise le compte voulu. C'est plus fort que l'ancien témoin, qui s'appuyait sur le
# prompt RÉEL d'un job déjà à son compte : une substitution muette y passait inaperçue sur le
# scénario « parcours complet ».
GABARIT = ("TÉMOIN FABRIQUÉ par non_regression.sh — ce job n'existe pas et n'est jamais exécuté. "
           "⛔ PARCOURS FERMÉ — en 1 LEÇONS. Ne produis jamais de leçon au-delà, "
           "dans la limite de 1 leçons.")
for cible, annonce in ((complet, n), (incomplet, n + 1)):
    d = json.load(open(racine + "/jobs_config.json", encoding="utf-8"))
    d["jobs"] = [x for x in d["jobs"] if x["id"] != jid]
    d["jobs"].append({"id": jid, "nom": "Témoin fabriqué (parcours clos)",
                      "cron": "3 9 * * 2",
                      "livrable": "livrables/lecons/" + parcours + "/",
                      "prompt": GABARIT})
    vus = 0
    for x in d["jobs"]:
        if x["id"] == jid:
            total = 0
            for motif, remp in FORMES:
                x["prompt"], k = re.subn(motif, remp % annonce, x["prompt"], flags=re.I)
                total += k
            assert total, "aucune forme de compte annoncé trouvée dans %s" % jid
            vus += 1
    assert vus == 1, "%s absent de la config" % jid
    json.dump(d, open(cible, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    # le shim, et NON sys.executable, qui contournerait l'instrumentation (11/11/2026)
    vu = subprocess.run([racine + "/outils/scripts/nr_trace.sh",
                         racine + "/outils/scripts/controle_clauses_parcours.py",
                         cible], capture_output=True, text=True).stdout
    ligne = [l for l in vu.splitlines() if l.strip().startswith(jid)]
    assert ligne, "%s absent de la sortie du contrôle des clauses" % jid
    lu = int(re.search(r"annoncé\s+(\d+)", ligne[0]).group(1))
    assert lu == annonce, ("config %s : le contrôle lit « annoncé %d », %d voulu — la "
                           "substitution n'a pas touché la forme qu'il lit"
                           % (cible.split("/")[-1], lu, annonce))
PYSJ
  # scénario | code attendu | motif exigé dans la sortie (vide = aucun)
  for cas in "refus_avant_bilan|1|il manque|$SJ_JOBT|--config $SJ_CFGI" \
             "parcours_complet|0|le parcours a atteint|$SJ_JOBT|--config $SJ_CFG" \
             "job_inconnu|3|job inconnu|job-qui-nexiste-pas|" \
             "usage_sans_argument|2|Usage|  |" \
             "confirmer_avec_config|2|agissent sur le dépôt réel|$SJ_JOBT|--confirmer --config $SJ_CFG"; do
    IFS='|' read -r SJ_NOM SJ_ATT SJ_MOT SJ_JOB SJ_OPT <<< "$cas"
    SJ_OUT="$CUR/supprimer_job_$SJ_NOM.txt"
    # ⚠️ 15/10/2026 — « ${=SJ_OPT} » ET PAS « ${SJ_OPT} » : ce harnais est en ZSH, qui ne
    #    découpe PAS une expansion non quotée, contrairement à bash. Écrit sans le « = »,
    #    « --config /chemin » partait comme UN SEUL argument et supprimer_job.sh rendait
    #    « option inconnue » — exit 2 au lieu de 0, sur deux des cinq scénarios. Le témoin
    #    a donc commencé par accuser le script d'un défaut qui était dans le témoin.
    SJ_ARGS=(${=SJ_OPT})
    if [ "$SJ_JOB" = "  " ]; then
      "$SJ" > "$SJ_OUT" 2>&1; SJ_RC=$?
    else
      "$SJ" "$SJ_JOB" "${SJ_ARGS[@]}" > "$SJ_OUT" 2>&1; SJ_RC=$?
    fi
    if [ "$SJ_RC" != "$SJ_ATT" ]; then
      echo "  ✗ $SJ_NOM : exit $SJ_RC, $SJ_ATT attendu"
      SJ_KO=1
    elif [ -n "$SJ_MOT" ] && ! grep -qF "$SJ_MOT" "$SJ_OUT"; then
      echo "  ✗ $SJ_NOM : exit $SJ_ATT mais la sortie ne porte pas « $SJ_MOT »"
      echo "    Un code de sortie seul ne dit pas POURQUOI le script a refusé."
      SJ_KO=1
    fi
  done
  # ⚠️ ET LA VÉRIFICATION QUI COMPTE AUTANT QUE LES CINQ : aucun de ces appels ne doit avoir
  #    touché quoi que ce soit. Un garde-fou qui refuse APRÈS avoir écrit ne garde rien.
  SJ_AP=$(cd "$ROOT" && git status --porcelain jobs_config.json outils/scripts/run_job.sh \
          outils/scripts/setup_launchd.sh .claude/skills/lancer-job/SKILL.md 2>/dev/null); SJ_APE=$?
  SJ_SALE=0
  [ "$SJ_AV" != "$SJ_AP" ] && SJ_SALE=1
  SJ_PLIST=$(ls "$HOME/Library/LaunchAgents"/com.claudetravail.*.plist 2>/dev/null | wc -l | tr -d ' ')
  SJ_JOBS=$(env -i $PY -c "import json;print(len(json.load(open('$ROOT/jobs_config.json'))['jobs']))")
  # 🔴 27/10/2026 — UN `git status` QUI ÉCHOUE NE VAUT PAS « RIEN N'A CHANGÉ ». Les deux photos
  #    sont prises avec 2>/dev/null : si git refuse de répondre, elles sont TOUTES DEUX VIDES,
  #    donc ÉGALES, et le témoin concluait « les appels de plan sont inertes ». Même classe que
  #    le `$SEMENCE` non vide du runner : un garde satisfait par un état cassé. Reproduit sur un
  #    dépôt en `core.bare=true` — l'état exact où l'incident GIT_DIR a laissé celui-ci — qui rend
  #    « fatal : cette opération doit être effectuée dans un arbre de travail », donc la chaîne
  #    vide. ⚠️ LATENT, PAS EXERCÉ : le bloc du runner tourne ligne 1851, APRÈS ces photos, donc
  #    le témoin a été honnête pendant l'incident — c'est le passage SUIVANT qui aurait menti.
  #    On lit donc le CODE DE SORTIE, pas seulement la différence des deux sorties.
  if [ "$SJ_AVE" != "0" ] || [ "$SJ_APE" != "0" ]; then
    echo "  ✗ git status n'a pas pu répondre (codes $SJ_AVE puis $SJ_APE) — on ne sait donc PAS si"
    echo "    les appels de plan ont touché quelque chose. Vérifie l'état du dépôt : core.bare,"
    echo "    et le fichier .git de l'arbre de travail."
    SJ_KO=1
  elif [ "$SJ_SALE" != "0" ]; then
    echo "  ✗ les appels de plan ont CHANGÉ l'état d'un fichier suivi — ils doivent être inertes"
    echo "    avant : ${SJ_AV:-(propre)}"
    echo "    après : ${SJ_AP:-(propre)}"
    SJ_KO=1
  elif [ "$SJ_PLIST" != "$SJ_JOBS" ]; then
    echo "  ✗ $SJ_PLIST .plist pour $SJ_JOBS job(s) — un agent a été touché par un appel de plan"
    SJ_KO=1
  fi
  rm -f "$SJ_CFG"
  if [ "$SJ_KO" = 0 ]; then
    echo "  ✓ 5/5 scénarios — le garde-fou refuse avant le bilan, accepte un parcours complet,"
    echo "        et les appels de plan n'ont rien touché ($SJ_JOBS jobs, $SJ_PLIST .plist)"
  else
    STATUT=1
  fi
fi

# ---- Le classeur de suivi contre jobs_config.json (15/10/2026) ----
# Le classeur `livrables/documents/*_Les N Jobs.xlsx` est le SEUL endroit où un humain lit la
# liste des jobs, et c'était le seul que RIEN ne vérifiait : controle_clauses_parcours.py
# compare le prompt aux .docx, audit_vault.py les fiches aux documents, et personne ne
# comparait le classeur à la config. Résultat mesuré le 15/10/2026 : l'ancien classeur
# portait CINQ jobs supprimés et s'intitulait « Tes 14 jobs » pour 9 réels — parce que
# maj_xlsx_jobs.py, qui y écrit après chaque job réussi, ne met à jour QU'UNE COLONNE et ne
# touche jamais au jeu de lignes. Il est structurellement incapable de suivre une suppression.
# Sans réseau, instantané. Pas en --docs : c'est la porte des documents.
if [ "$MODE" != "--docs" ] && [ -x "$ROOT/outils/scripts/refaire_classeur.py" ]; then
  CL_OUT="$CUR/refaire_classeur.txt"
  if env -i $PY "$ROOT/outils/scripts/refaire_classeur.py" --verifier > "$CL_OUT" 2>&1; then
    grep -E "^ +✓" "$CL_OUT" | sed 's/^ */  /'
  else
    echo "▶ Classeur de suivi — DISCORDANCE avec jobs_config.json"
    grep -E "^ +✗|^ +→" "$CL_OUT" | sed 's/^ */  /'
    STATUT=1
  fi
fi

# ---- Témoins du runner (27/09/2026) ----
# run_job.sh décide ce qui est retenté et ce qui est PUBLIÉ pour les 14 jobs, et rien ne le
# testait : le fail-fast du plafond était mort depuis 19 jours sans qu'aucun contrôle puisse
# le dire. Sept scénarios de décision, quelques secondes, sans réseau ni jeton.
# Pas en mode --docs : celui-là est la porte des pushs de job, il reste focalisé sur les
# documents. Le job controle-livrables passe en --complet, donc la couverture est hebdomadaire.
# En --complet (le mode du job controle-livrables, qui accepte déjà 4-5 min de réseau) on
# joue AUSSI les mutations : 30 s au lieu de 4, et c'est la seule passe automatique qui
# vérifie que ces témoins mordent encore. En mode normal, les dix témoins seuls.
if [ "$MODE" != "--docs" ] && [ -x "$ROOT/outils/scripts/non_regression_runner.sh" ]; then
  RUNNER_ARGS=()
  [ "$MODE" = "--complet" ] && RUNNER_ARGS=(--mutations)
  nr_lance outils/scripts/non_regression_runner.sh
  if ! "$ROOT/outils/scripts/non_regression_runner.sh" "${RUNNER_ARGS[@]}"; then
    echo "  ✗ les témoins du runner ont changé de comportement (voir ci-dessus)"
    STATUT=1
  fi
fi

# ── ÉPILOGUE : LE RECENSEMENT D'EXÉCUTION (11/11/2026). Le shim nr_trace.sh a journalisé, tout
#    au long du run, chaque script Python réellement lancé ; les trois lancements de .sh se sont
#    déclarés par nr_lance. On confronte maintenant ce journal aux catégories du hook.
# ⛔ C'EST UN RECENSEMENT D'EXÉCUTION, PAS UN RECENSEMENT TEXTUEL, et c'est tout l'intérêt : le
#    prédicat textuel de categories_hook.py ratait la forme d'appel Python d'un heredoc et
#    comptait 14 `if [ -x … ]` comme des lancements. Les deux vues restent, parce que leurs
#    angles morts ne se recouvrent pas (25/10) : le texte voit ce qui n'a pas tourné dans CE
#    mode, l'exécution voit ce que le texte ne sait pas lire.
# ⛔ La logique est APPELÉE, jamais recopiée (15/10) : `categories()` du témoin est la même.
# ⛔ Un run IMBRIQUÉ ne juge pas le journal de son parent : il n'en a lancé qu'une tranche.
# ⚠️ LIMITE MESURÉE, DITE PLUTÔT QUE TAUE (11/11/2026) : huit blocs antérieurs sortent en
#    `|| exit 1`, donc cet épilogue N'EST PAS ATTEINT quand l'un d'eux échoue — mesuré au
#    sabotage S25. Aucun push n'échappe pour autant (le bloc refuse déjà) : ce qui est
#    conditionnel est la VISIBILITÉ du recensement d'exécution, pas le refus. Le cas
#    refusant du mode --journal est donc gardé par la borne ㉜ du témoin, hors réseau.
if [ -z "${NR_SANS_TEMOIN_KO:-}" ] && [ -f "$ROOT/outils/scripts/non_regression/categories_hook.py" ]; then
  echo "▶ Recensement d'exécution — ce que le harnais a RÉELLEMENT lancé (aucun réseau)"
  if ! env -i HOME="$HOME" PATH=/usr/bin:/bin "$PY" \
        "$ROOT/outils/scripts/non_regression/categories_hook.py" --journal "$NR_JOURNAL"; then
    echo "  ✗ un script lancé par le harnais n'appartient à aucune catégorie du hook"
    STATUT=1
  fi
fi

# dernière ligne, toujours : ce qui lit la sortie en arrière-plan (job controle-livrables) attend celle-ci —
# l'en-tête « Témoins d'attributions » s'imprime AVANT le dernier contrôle, il ne prouve pas la fin
echo "▶ Terminé — exit $STATUT"
exit $STATUT
