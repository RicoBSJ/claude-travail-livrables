#!/bin/bash
# ============================================================
# run_job.sh — Runner launchd pour les jobs planifiés Claude_Travail
# Exécute un job (par son id) en mode Claude Code headless (claude -p),
# même lorsque l'application Claude Code n'est pas ouverte.
#
# Usage : run_job.sh <job_id>
# Appelé par les agents launchd (~/Library/LaunchAgents/com.claudetravail.*.plist)
# ============================================================

# launchd fournit un PATH minimal : on le complète pour trouver claude/node
export PATH="/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"

PROJECT="/Users/utilisateur/kDrive/Claude_Travail"
JOB_ID="$1"
LOG_DIR="$PROJECT/outils/scripts/logs"
mkdir -p "$LOG_DIR"
STAMP="$(date +%Y%m%d_%H%M%S)"
LOG="$LOG_DIR/${JOB_ID}_${STAMP}.log"

# ── 🆕 12/11/2026 — INSTRUMENTATION : run_job.sh DÉCLARE les scripts qu'il lance.
# 🔴 POURQUOI, MESURÉ AVANT TOUT GESTE : le prédicat textuel de
#    `non_regression/categories_hook.py` trouvait 0 (zéro) des 4 scripts que CE fichier lance
#    réellement — fiches_obsidian, fiches_veille, maj_xlsx_jobs, audit_vault — parce qu'ils sont
#    appelés par `$PROJECT/…`, une variable valant la racine en ABSOLU, qu'aucun motif ancré sur
#    `$ROOT` ne pouvait apparier. QUATRIÈME angle mort du recensement textuel après les trois du
#    11/11, et le même motif : un prédicat qui ne reconnaît qu'une forme de ce qu'il cherche rend
#    un vert sur ce qu'il n'a pas vu.
# ⛔ REPLI OBLIGATOIRE : ce script tourne en PRODUCTION sous launchd. Si le shim manque ou n'est
#    pas exécutable, on garde l'interpréteur réel — l'instrumentation est un OBSERVATEUR, elle ne
#    doit JAMAIS faire échouer un job. Le garde, c'est le harnais au push.
# ⛔ SON PROPRE JOURNAL, vidé à chaque run : le harnais vide le sien au démarrage, et deux
#    écrivains sur un même fichier mêleraient deux recensements.
PY="/usr/bin/python3"
NR_SHIM="$PROJECT/outils/scripts/nr_trace.sh"
[ -x "$NR_SHIM" ] && PY="$NR_SHIM"
export NR_TRACE_JOURNAL="$LOG_DIR/.nr_journal_run_job"
: > "$NR_TRACE_JOURNAL" 2>/dev/null || true

if [ -z "$JOB_ID" ]; then
  echo "[ERREUR] Aucun job_id fourni. Usage : run_job.sh <job_id>" | tee -a "$LOG"
  exit 1
fi

cd "$PROJECT" || { echo "[ERREUR] Projet introuvable : $PROJECT" >> "$LOG"; exit 1; }

echo "=========================================================" >> "$LOG"
echo ">>> $(date '+%Y-%m-%d %H:%M:%S') — Démarrage du job : $JOB_ID" >> "$LOG"
echo "=========================================================" >> "$LOG"

# ---- Authentification headless (jeton longue durée) ----
# Le jeton OAuth du Keychain (login de l'app Claude Code) expire ~chaque semaine et
# NE se rafraîchit PAS en contexte launchd → 401 sur tous les jobs (panne du 09→15/07/2026).
# Solution durable : un jeton LONGUE DURÉE (généré par `claude setup-token`, adossé à
# l'abonnement Pro, sans facturation API), stocké HORS git dans :
#   outils/scripts/claude_auth.env   (gitignoré ; chmod 600)
#   contenu : CLAUDE_CODE_OAUTH_TOKEN=...    (ou, à défaut, ANTHROPIC_API_KEY=...)
AUTH_ENV="$PROJECT/outils/scripts/claude_auth.env"
if [ -f "$AUTH_ENV" ]; then
  set -a; . "$AUTH_ENV"; set +a
  echo "[auth] Jeton longue durée chargé depuis claude_auth.env." >> "$LOG"
fi
if [ -z "$CLAUDE_CODE_OAUTH_TOKEN" ] && [ -z "$ANTHROPIC_API_KEY" ]; then
  echo "[auth] ⚠️ Aucun jeton longue durée (CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY) : repli sur le jeton Keychain, susceptible d'expirer (401). Générer : 'claude setup-token'." >> "$LOG"
fi

# Exécution headless : Claude lit jobs_config.json et exécute le job demandé.
# --permission-mode bypassPermissions : pas de prompt interactif (WebFetch/Bash/Write autorisés)
# --add-dir : accès au dossier projet
# --model sonnet : modèle économique pour l'exécution autonome (modifiable)
# --max-budget-usd : plafond de coût de sécurité par exécution
#
# Retry : les échecs transitoires (timeout réseau/API, pic de charge au réveil du Mac)
# faisaient perdre tout le créneau — pour un job hebdo, c'était 7 jours de retard.
# On réessaie jusqu'à MAX_ATTEMPTS fois, avec backoff. Un skip pour doublon renvoie
# exit 0 → il n'est jamais retenté ; seul un vrai échec (exit ≠ 0) relance une tentative.
#
# ⚠️ CORRECTIF DU 27/09/2026 — UNE TENTATIVE TUÉE EN VOL LAISSE DU TRAVAIL PARTIEL,
# ET LA SUIVANTE LE VALIDAIT. Incident du 26/09/2026 sur appli-ia-lecon : la tentative 1
# est morte sur le plafond (3,0689 $ = 102 %, 64 tours, 14 min) APRÈS avoir écrit la
# leçon et le code sur le disque ; la tentative 2, lancée 90 s plus tard, s'est arrêtée
# en 9,9 s et 3 TOURS sur la vérification de doublon de l'étape 1 — le livrable du jour
# existait déjà — et a rendu exit 0. Le runner a écrit « ✅ Succès à la tentative 2 »
# puis a publié. Coût réel du livrable : 3,2830 $, le plafond étant appliqué PAR
# TENTATIVE et non au cumul. Mesure de contrôle du 27/09/2026 sur revenus-passifs-lecon,
# dépôt propre : la sortie sur doublon coûte 0,1541 $ et fait 3 tours en 16,5 s — même
# signature. Une exécution réelle de ce job en fait 27 à 64. D'où TOURS_MINI ci-dessous.
MAX_ATTEMPTS=3
RETRY_DELAYS=(90 180)   # attente (s) avant les tentatives 2 et 3
# Plancher de tours en dessous duquel une tentative ne peut PAS avoir refait le travail :
# elle s'est arrêtée sur un garde-fou (doublon le plus souvent).
#
# ⚠️ ABAISSÉ DE 10 À 7 LE 27/09/2026, SUR MESURE DU FICHIER mesures_couts.csv.
# La valeur 10 avait été posée le matin même sur une séparation que je croyais large :
# 3 tours pour une sortie sur doublon, 27 à 64 pour une génération. Le dépouillement des
# 45 exécutions mesurées depuis le 08/09/2026 dit autre chose — la zone basse est peuplée :
#   • serafin-ph-veille, 09/09/2026 : 9 TOURS, 0,4298 $, veille de 18 781 octets écrite
#     et POUSSÉE. Un vrai livrable en 9 tours. TOURS_MINI=10 l'aurait déclaré faux succès.
#   • astrologie-karmique-lecon, 10/09/2026 : 11 tours, 1,1677 $ — leçon réelle.
#   • sorties sur doublon observées : 3 tours (26/09 appli-ia, 27/09 revenus-passifs ×2).
#   • controle-livrables, 13/09/2026 : 1 TOUR pour 1,5643 $ — un seul tour peut coûter
#     cher, donc le nombre de tours n'est pas une mesure du travail fait, seulement un
#     indice de l'arrêt précoce. C'est pourquoi le plancher reste bas et le doute penche
#     du côté de NE PAS publier plutôt que du côté d'un faux négatif.
# Bornes exigées par les témoins de non_regression_runner.sh : 5 tours doivent être
# refusés (S9) et 9 tours acceptés (S10), donc TOURS_MINI ∈ [6, 9]. Il vaut 7.
TOURS_MINI=7

# 🔴 27/12/2026 — ET LE NOMBRE DE TOURS NE SUFFIT PAS : LE JSON FINAL LE REND PER-SEGMENT.
# Mesuré sur le créneau controle-livrables de 20:20 : num_turns=1, duration_ms=2206,
# out=22 — pour un run de 33 min, 72 appels d'API, 66 appels d'outil et un livrable de
# 17 248 o. Seul total_cost_usd était juste (5,4372 $). Le garde a donc refusé de publier
# un run COMPLET en annonçant « arrêtée sur un garde-fou (doublon) sans rien regénérer »,
# ce qui est faux : c'est la règle du 23/11 (un garde peut avoir raison de retenir et tort
# sur la cause ; le coût sépare d'un facteur 35, les tours d'un cran).
#
# ⛔ ET LE COÛT SEUL NE SÉPARE PAS NON PLUS — mesuré sur les 162 lignes de mesures_couts.csv,
#    pas supposé : la sortie précoce la plus chère (imac 22/11 14:08 : 0,6887 $, 5 tours,
#    22 s) coûte PLUS que le vrai run le moins cher (serafin 09/09 : 0,4298 $, 9 tours,
#    220 s). Les deux bandes se CHEVAUCHENT, donc aucun seuil de coût n'est propre.
#
# 🟢 CE QUI SÉPARE EST LA DISJONCTION « assez de tours OU assez cher », et elle est
#    mesurée EXACTE sur tout le corpus : 17 des 114 tentatives exit=0 sont sous le
#    plancher de 7 tours ; les 5 vraies sorties précoces y coûtent 0,1229 · 0,1539 ·
#    0,1541 · 0,2141 · 0,6887 $, et les 12 autres — de vrais runs au JSON tronqué —
#    coûtent 1,5643 à 6,1721 $. LA BANDE (0,6887 ; 1,5643) EST VIDE : tout seuil choisi
#    dedans rend les mêmes verdicts, d'où 1,00 $, au milieu. Le vrai run à 0,4298 $ passe
#    par la branche des TOURS (9 ≥ 7), jamais par celle du coût.
#
# ⚠️ ET CE SEUIL N'EST PAS PERMANENT, IL FAUT LE DIRE : le coût d'une sortie précoce SUIT
#    le poids des instructions auto-chargées — 0,1229 $ le 29/09 contre 0,6887 $ le 22/11,
#    ×5,6 — parce qu'un démarrage à froid paie l'écriture de cache du prompt entier. À
#    274 504 o d'instructions, une sortie précoce approche déjà le seuil. LE REMESURER
#    dès qu'une sortie précoce dépasse 1,00 $, et ne pas lire son franchissement comme
#    une preuve de travail.
#
# 📌 PISTE BORNÉE, NON FAITE : trace_tours.py imprime DEUX LIGNES PLUS HAUT le nombre RÉEL
#    d'appels d'outil lu dans le transcript (66 ce soir, contre « 1 tour » annoncé). C'est
#    un signal strictement meilleur que le coût — il mesure le travail et non la dépense,
#    et il ne dérive pas avec le poids des consignes. Le brancher demanderait de faire
#    rendre ce nombre au script sur une sortie lisible par le shell.
COUT_MINI="1.00"

# 🟢 27/12/2026 — ET LA PREUVE LA PLUS DIRECTE EST LE NOMBRE D'APPELS D'OUTIL, LU DANS LE
# TRANSCRIPT PAR trace_tours.py --appels. Elle mesure le TRAVAIL et non la DÉPENSE, donc
# elle ne dérive PAS avec le poids des consignes, contrairement à COUT_MINI ci-dessus.
# Quand elle est disponible, elle DÉCIDE ; sinon on retombe sur tours OU coût.
#
# 📊 SEUIL MESURÉ SUR LES 37 TRANSCRIPTS APPARIÉS AU CSV, pas choisi : les comptes observés
#    sont 1·2·3·4·6·8 puis 16·17·19·24·26·28·36·50·51·64·66. LA BANDE (8 ; 16) EST VIDE —
#    tout seuil choisi dedans rend les mêmes verdicts, d'où 12, au milieu.
#
# 🔴 ET CE QU'UN COMPTE FAIBLE SIGNIFIE EST MESURÉ, PAS SUPPOSÉ : 21 des 25 sessions à
#    8 appels ou moins portent un appel « Agent », et LES DIX-HUIT à 1-3 appels en portent
#    TOUTES un. Un compte faible veut donc dire « délégué » — interdit depuis le 26/12 —
#    ou « mort tôt », jamais « a refait le travail ». Les trois exceptions non déléguées
#    (4 appels) sont des tentatives mortes en pleine acquisition.
#
# ⚠️ ET CELA REND LA TRACE PORTANTE, IL FAUT LE DIRE : jusqu'ici elle « n'écrivait que dans
#    le log et ne touchait jamais à $EXIT » (règle du 26/12, borne ⑱ de son témoin). Son
#    compte peut désormais faire sortir en 7. Le garde reste celui qui décide — la trace
#    n'écrit qu'un nombre — mais la dépendance est réelle et assumée.
# ⛔ SON SEUL MODE DE PANNE EST COUVERT PAR SA DÉTECTION POSITIVE : transcript introuvable
#    ou dossier absent → elle écrit une chaîne VIDE et le DIT dans le log, donc APPELS est
#    INCONNU et aucun refus n'en découle. Un zéro n'est jamais déduit d'une absence.
APPELS_MINI=12

# Plafond de coût par exécution (modifiable). Défaut 2 $, mais certains jobs
# très lourds en sources (WebFetch + boucles WebSearch de repli) dépassent
# régulièrement ce plafond → claude -p sort en erreur, les 3 tentatives
# échouent et le créneau (hebdo) est perdu. On relève le plafond au cas par cas.
BUDGET_DEFAULT="2.00"
case "$JOB_ID" in
  imac-veille)   BUDGET="8.00" ;;   # RELEVÉ DE 7 À 8 $ LE 22/11/2026, DANS LE MÊME GESTE QUE LE VERSEMENT DES CINQ FAITS ACQUIS À SON PROMPT — règle du 16/10 : un durcissement de prompt se paie, et le plafond doit suivre dans le même geste. ⚠️ ET LE CALCUL DIT QUE LE BLOC N'EST PAS CE QUI FORCE LE RELÈVEMENT, il faut le dire : +1 922 octets ≈ 480 jetons × 67 tours = +0,35 % du cache-read (9 231 624 / 67 = 137 785 jetons par tour, mesuré sur le rattrapage du 22/11), et le bloc ne prescrit AUCUN tour — c'est un FAIT à recopier, pas une procédure, et son témoin refuse qu'un appel d'outil y entre. 🔴 CE QUI FORCE LE RELÈVEMENT EST QUE 6,9201 $ POUR 7,00 $ NE LAISSE QUE 1,1 % DE MARGE, SOIT MOINS QUE LA VARIANCE PROPRE DE CE JOB : ses neuf dernières mesures vont de 64 à 105 % (79 · 56 · 58 · 75 · 64 · 101 · 101 · 101 · 105), donc une marge de 1,1 % est sous le bruit. ⚠️ Et le contre-argument est mesuré deux fois sur ce job même : LE COÛT SUIT LE PLAFOND — le 5,00 $ posé le 15/11 a été crevé quatre heures plus tard, le 7,00 $ posé ce matin a été consommé à 99 % le même jour. Ce que 8 $ achète n'est pas une garantie d'aboutir, c'est une tentative qui va plus loin ; et au plafond de 5 $ le run a été COUPÉ à 105 % et a publié un document plus pauvre (5 056 caractères, 0 hyperlien), là où le run à 7 $ est allé au bout. Pour annuler : remettre "7.00", rien d'autre. HISTORIQUE DU 22/11/2026 — RELEVÉ DE 5 À 7 $ LE 22/11/2026, APRÈS un dépassement à 5,2747 $ pour 5,00 $ (105 %), 66 tours, 784 760 ms, out 35 404, cache-read 8 939 989, mort en stop_reason=tool_use — donc EN PLEINE VÉRIFICATION, après un livrable complet qu'aucun contrôle n'a vu (0 contrôle tracé, ㊳ refuse, exit 1, pas de commit). SECOND dépassement du plafond de 5 $ posé le 15/11. NEUF MESURES, le rattrapage du 15/11 compris : 79 · 56 · 58 · 75 · 64 · 101 · 101 · 101 · 105 %. 🔴 LE PROMPT N'EST PAS EN CAUSE, ET C'EST MESURÉ, PAS SUPPOSÉ : 47 506 octets aux CINQ derniers runs (depuis le 01/11), identique à l'octet, pendant que le coût passait de 2,5460 à 5,2747 $ — il n'y a donc AUCUN durcissement à payer, contrairement aux relèvements du 16/10 et du 19/10. Ce qui monte est le nombre de tours (24 → 66) et le cache-read (2,6 → 8,9 M), et le coût PAR TOUR BAISSE (0,1061 → 0,0799 $) : ce qui paie est ce que le log ne porte pas — appels d'outils et de recherche —, même conclusion que serafin le 11/11, imac le 15/11 et ai-act le 21/11. 🔴 ET LE BESOIN RÉEL EST INCONNU, il faut le dire : les TROIS derniers runs ont été COUPÉS par leur plafond, donc 4,02 · 5,07 · 5,27 mesurent le PLAFOND et non le BESOIN — le dernier run COMPLET de ce job date du 01/11 (2,5460 $, 24 tours, 64 %). ⛔ POURQUOI +2 $ ET NON LE PAS HABITUEL DE +1 : le pas de +1 $ a DÉJÀ échoué deux fois sur ce job — plafond neuf crevé QUATRE HEURES après le relèvement du 15/11 (5,0728 $ / 5,00 $), puis crevé de nouveau à 105 % une semaine plus tard. 7,00 $ est le plafond d'ai-act, dont le relèvement a produit un run complet à 76 % (4,5363 $ pour 6,00 $ le 15/11). 🟢 Règle du 16/10 : le plafond s'applique PAR TENTATIVE et le fail-fast coupe les tentatives, donc relever ne multiplie pas la dépense, cela évite de perdre le créneau. Cumul 30,00 → 32,00 $/semaine pour 6 jobs, mesuré en exécutant le vrai bloc case. POUR ANNULER : remettre 5.00 ici, rien d'autre. HISTORIQUE DU 15/11/2026 — RELEVÉ DE 4 À 5 $ LE 15/11/2026, APRÈS un dépassement à 4,0230 $ pour 4,00 $ (101 %), 35 tours, 844 429 ms, out 26 000, cache-read 4 047 698, mort en stop_reason=tool_use — donc EN PLEINE VÉRIFICATION, après un livrable complet qu'aucun contrôle n'a vu (0 contrôle tracé, ㊳ refuse). TRAJECTOIRE SUR SEPT CRÉNEAUX, mesurée dans mesures_couts.csv : 79 · 56 · 58 · 75 · 64 · 101 · 101 %. ⚠️ ET LE 101 % DU 08/11 N'EST PAS UN RUN COMPARABLE, il faut le dire : 1 tour, 4 ms, in/out/cache à ZÉRO, stop_reason=None — un coût de 4,0233 $ sans un jeton compté, donc une anomalie et non une dérive de consommation. Le seul vrai avertissement préalable est le 75 % du 25/10. 🔴 ET LE RELÈVEMENT N'A PAS TENU, MESURÉ LE JOUR MÊME ET NON SUPPOSÉ : le rattrapage de 14h30 a crevé le plafond NEUF à son tour — 5,0728 $ pour 5,00 $, 101 % de nouveau, 60 tours, 23,8 min, tool_use. LE COÛT SUIT LE PLAFOND. Ma justification d'origine annonçait « 24 % de marge sur le coût observé » : elle est FAUSSE, démentie quatre heures plus tard, et c'est la mesure qui l'a dit. Ce que 5,00 $ achète n'est donc pas une garantie d'aboutir, c'est une tentative qui va plus loin — la contrainte qui mord n'est pas le budget. 🟢 Règle du 16/10 : le plafond s'applique PAR TENTATIVE et le fail-fast coupe les tentatives, donc relever ne multiplie pas la dépense, cela évite de perdre le créneau. Cumul 27,00 → 29,00 $/semaine pour 6 jobs, mesuré en exécutant le vrai bloc case. POUR ANNULER : remettre 4.00 ici, rien d'autre. HISTORIQUE : 10 sources (Apple ×6, 9to5Mac, Fnac/Darty) : a dépassé les 2 $ le 19/07/2026 (sauvé par le retry). Relevé de 3,50 à 4 $ le 06/09/2026 : le durcissement du même jour ajoute le relevé intégral de la page Refurb (8 lignes iMac au 06/09, la note n'en prenait que 2), le passage par consomac.fr comme source de prix, et la vérification d'attribution du calendrier M6 (ce que Gurman dit vs ce qu'un site déduit). L'allègement du périmètre — 3 configurations lisibles au lieu de 5 CTO illisibles — joue en sens inverse, d'où un relèvement d'un demi-dollar seulement
  rbpp-pipeline) BUDGET="6.00" ;;   # RELEVÉ DE 5 À 6 $ LE 23/11/2026, APRÈS un échec à 5,0134 $ pour 5,00 $ (100 %) — ET LA MESURE DIT QUE CE N'EST PAS LE BESOIN QUI L'EXIGE, IL FAUT LE DIRE. 🔴 LE 100 % DU 23/11 N'EST PAS UNE CONSOMMATION : 1 TOUR, 4 ms, ET LES QUATRE COMPTEURS À ZÉRO (in 0 · out 0 · cache-read 0 · cache-write 0), is_error=True, subtype=error_max_budget_usd, exit 1, pas de commit, 0 contrôle tracé, livrable non suivi — c'est la signature EXACTE de l'anomalie imac du 08/11/2026 (4,0233 $, 1 tour, 4 ms, compteurs à zéro, stop_reason=None), que ce dépôt qualifie déjà d'anomalie et non de dérive. TRAJECTOIRE RÉELLE SUR LES QUATRE RUNS COMPLETS ENCORE TRACÉS : 42 · 55 · 56 · 64 % (2,0892 · 2,7626 · 2,7834 · 3,2242 $ ; 49 · 47 · 34 · 43 tours ; les quatre exit 0) — le maximum MESURÉ est 3,2242 $, donc il restait 1,7758 $ de marge, et aucun avertissement de taux d'usage n'existe sur ce job. 🟢 CE QUI JUSTIFIE LE RELEVER EST MÉCANIQUE, PAS BUDGÉTAIRE : l'anomalie facture ~5,01 $ pour 4 ms, ce qui DÉPASSE 5,00 et déclenche donc `[budget] ⛔ PLAFOND DE COÛT DÉPASSÉ — arrêt des tentatives`. À 6,00 $ la même anomalie ne franchit plus le seuil, le fail-fast ne coupe plus, et la TENTATIVE 2 peut partir avec son propre budget — le plafond s'appliquant PAR TENTATIVE (règle du 16/10). Autrement dit on n'achète pas de la marge de consommation, on achète de ne plus perdre le créneau entier sur un incident à 4 ms. 🔴 ET LE SECOND ARGUMENT EST INCHANGÉ DEPUIS LE 19/10 ET TOUJOURS VRAI : LES QUATRE MESURES SONT CELLES DU CHEMIN LE MOINS CHER. Les quatre créneaux ont pris l'Étape 7 (semaine sans nouvelle RBPP), qui saute les étapes 3 à 6 et publie dans has-actualite/ ; la dernière note RBPP complète date du 09/07/2026 et ajoute PDF, note Word, quiz de 100 questions et infographie, soit trois livrables au lieu d'un. Le besoin du chemin complet n'est pas mesuré depuis juillet. ⚠️ ET LE CONTRE-ARGUMENT EST MESURÉ DEUX FOIS SUR CE DÉPÔT, PAS SUPPOSÉ : LE COÛT SUIT LE PLAFOND — imac relevé de 4 à 5 $ le 15/11 a crevé son plafond neuf quatre heures plus tard (5,0728 $), et son 7,00 $ du 22/11 a été consommé à 99 % le même jour. Ce que 6 $ achète n'est pas une garantie d'aboutir. ⚠️ ET UNE MARQUE D'ÉCHEC EST POSÉE : .echec_rbpp-pipeline depuis 08:45 le 23/11, valable 72 h, donc TOURS_MINI=7 s'applique — un exit 0 obtenu en moins de 7 tours ne sera PAS publié (exit 7). Les quatre runs réels font 34 à 49 tours, donc la borne ne devrait pas mordre. Cumul 33,00 → 34,00 $/semaine pour 6 jobs, mesuré en exécutant ce bloc case et non par arithmétique. POUR ANNULER : remettre 5.00 ici, rien d'autre. HISTORIQUE DU 19/10/2026 : peut générer jusqu'à 3 livrables (veille + quiz 100 Q + infographie). RELEVÉ DE 4 À 5 $ LE 19/10/2026, APRÈS UN 93 % — et cette fois AVANT le dépassement, ce que la règle du 16/10 demandait. Mesure du créneau du 19/10 : coût réel 3,7351 $ pour 4,00 $, 72 tours, 15 min 22 s, 59 056 tokens de sortie, 7 459 888 de cache lu, une tentative, exit 0. Trajectoire sur cinq créneaux : 71 % · 61 % · 60 % · 59 % · 93 %. Ce qui a coûté : le prompt est passé de 42 556 à 52 550 octets entre le 12 et le 19/10 — dont 4 262 octets du correctif TLS du 18/10 — les tours de 47 à 72, et le cache lu a été multiplié par 2,4. Le correctif remplace WebFetch par aspirer.py sur les pages has-sante.fr, qui étaient illisibles par WebFetch (« unable to verify the first certificate », mesuré le 18/10) ; aspirer.py rend le TEXTE INTÉGRAL sur disque là où WebFetch rendait une réponse déjà résumée, et c'est là que part la différence. 🔴 ET L'ARGUMENT DÉCISIF EST QUE LES CINQ MESURES SONT CELLES DU CHEMIN LE MOINS CHER : les cinq créneaux ont tous pris l'Étape 7 (semaine sans nouvelle RBPP), qui SAUTE les étapes 3 à 6. La dernière note RBPP complète date du 09/07/2026 — un tel créneau ajoute le téléchargement et la lecture du PDF par pdf-parse, la note Word, le quiz de 100 questions et l'infographie, soit trois livrables au lieu d'un, et aucune mesure récente n'en existe. Le plafond doit couvrir le chemin qui n'a pas tourné depuis juillet, alors que le chemin creux est déjà à 93 %. ⚠️ Les deux précédents du dépôt disent la suite : astrologie-karmique a fait 86 % le 01/10 puis 101 % le 08/10, ai-act a vu son prompt durci le 09/10 sans que le plafond suive puis 108 % le 16/10 — et dans les deux cas le job est mort en stop_reason=tool_use, EN PLEINE VÉRIFICATION, après avoir écrit un livrable complet qu'aucun contrôle n'a vu, sans commit ni fiche. Le plafond s'applique PAR TENTATIVE et le fail-fast du 27/09 coupe les tentatives dès le dépassement : relever ne multiplie pas la dépense, cela évite de perdre le créneau. Cumul 34 → 35 $/semaine, et 30 $ après la suppression d'astrologie-karmique prévue après le 22/10
  controle-livrables) BUDGET="6.00" ;;   # RELEVÉ DE 4 À 6 $ LE 27/12/2026, APRÈS CINQ ÉCHECS DE SUITE SUR LE PLAFOND — 100 · 101 · 100 · 114 · 100 %, les cinq en error_max_budget_usd, une seule tentative chacun, exit 1, aucun commit. 🔴 ET LES CINQ [mesure] SONT INUTILISABLES SAUF UN, il faut le dire : le JSON final est tronqué par l'erreur de budget, donc QUATRE des cinq annoncent « 1 tours » avec les quatre compteurs à ZÉRO ou presque — c'est la signature déjà qualifiée d'anomalie sur imac (08/11) et rbpp (23/11), SAUF QU'ICI CE N'EN EST PAS UNE : le run du 27/12 a fait 51 appels d'outil réels en 36 minutes. LA MESURE VIENT DONC DES TRANSCRIPTS, dédupliqués par requestId (règle du 27/12), et non du log. 📊 LES CINQ CRÉNEAUX, MESURÉS AU TRANSCRIPT : 29/11 → 23 appels d'API, 28 outils, 6 compactions, cache-read 3,10 M, 4 ré-amorçages ; 06/12 → 24 appels, 24 outils, 7 compactions, 3,26 M, 4 ré-amorçages ; 13/12 → 1 appel, 1 outil (Agent), 0 compaction ; 20/12 → 1 appel, 1 outil (Agent), 0 compaction ; 27/12 → 51 appels, 51 outils, 3 compactions, 7,19 M, 2 ré-amorçages. 🟢 DEUX MODES D'ÉCHEC DISTINCTS, ET L'UN EST DÉJÀ FERMÉ : les 13 et 20/12 ont CRAMÉ 4,00 et 4,55 $ EN UN SEUL APPEL D'API, un Agent, donc par DÉLÉGATION — interdite depuis le 26/12 (a2d6680) et mesurée à zéro le 27/12. Ces deux-là ne justifient aucun relèvement : ils ne mesurent pas un besoin, ils mesurent un sous-agent parti à froid. 🔴 CE QUI JUSTIFIE LE RELÈVEMENT EST LE 27/12, ET IL EST MORT AVANT SES CONTRÔLES : il a écrit son .docx à 11:37:28 mais le recensement d'exécution dit « 2 script(s) RÉELLEMENT lancé(s) » — donc l'Étape 4bis (contrôles communs du dépôt) et l'Étape 5 bis N'ONT PAS TOURNÉ. Coupé EN PLEINE VÉRIFICATION, après un livrable complet qu'aucun contrôle n'a vu : le motif exact des dépassements d'imac et d'ai-act. 📊 LE DIMENSIONNEMENT EST ARITHMÉTIQUE, PAS UN PAS DE +1 : coût par appel mesuré sur ce run = 4,0069 / 51 = 0,0786 $ (contre 0,1676 le 06/12 — le 27/12 est le PREMIER créneau sous l'interdiction de déléguer ET les consignes allégées, et il fait DEUX FOIS le travail pour MOITIÉ MOINS de compactions). Ce qui reste à faire après la coupe : 4 contrôles prescrits (controle_attributions, controle_decompte, controle_noms_propres, controle_livrable_du_job), le contrôle d'intégrité du .docx, 6 curl de vérification et le récapitulatif, soit 12 à 20 appels — 1,0 à 1,6 $ au taux mesuré. 4,01 + 1,6 = 5,6 $, et 6,00 $ achète 76 appels, soit 25 au-delà de la coupe : cinq de marge sur la borne haute de l'estimation. ⛔ POURQUOI PAS +1 $ : 5,00 $ n'achète que 63 appels, soit 12 au-delà de la coupe, c'est-à-dire la borne BASSE de l'estimation — une marge sous la variance du job. Et le pas de +1 a DÉJÀ échoué deux fois sur imac (plafond neuf crevé quatre heures après le relèvement du 15/11, puis de nouveau à 105 %). 🔴 ET LE BESOIN RÉEL RESTE INCONNU, il faut le dire : AUCUN des cinq créneaux tracés n'est allé au bout, donc 4,00 · 4,02 · 4,00 · 4,55 · 4,01 mesurent LE PLAFOND et non le BESOIN. Le dernier chiffre de run complet connu est « 69 % de 4,00 $ », cité le 04/12 pour calibrer muse, et son log est purgé (30 jours). ⚠️ ET LE CONTRE-ARGUMENT EST MESURÉ QUATRE FOIS SUR CE DÉPÔT, PAS SUPPOSÉ : LE COÛT SUIT LE PLAFOND — imac relevé de 4 à 5 $ le 15/11 a crevé son plafond neuf quatre heures plus tard, et son 7,00 $ du 22/11 a été consommé à 99 % le même jour. Ce que 6 $ achète n'est pas une garantie d'aboutir, c'est une tentative qui va plus loin. ⚠️ ET J'AI AJOUTÉ À LA CAUSE PROBABLE LE JOUR MÊME : les instructions auto-chargées valaient 299 789 o au créneau du 27/12, et mes consignations du jour en ajoutent encore — or CLAUDE.md ↔ $/tour rend r = +0,87 (mesure du 26/12), et ce poids est payé par les SEPT jobs. Alléger rendrait plus que relever. ⚠️ ET UNE MARQUE D'ÉCHEC EST POSÉE depuis 11:38 le 27/12, valable 72 h, donc TOURS_MINI=7 s'applique : un exit 0 obtenu en moins de 7 tours ne sera PAS publié (exit 7). Les runs réels font 23 à 51 appels, donc la borne ne devrait pas mordre. Le plafond s'applique PAR TENTATIVE et le fail-fast du 27/09 coupe les tentatives : relever ne multiplie pas la dépense, cela évite de perdre le créneau. Cumul 38,00 → 40,00 $/semaine pour 7 jobs, MESURÉ en exécutant ce bloc case et non par arithmétique. POUR ANNULER : remettre 4.00 ici, rien d'autre. HISTORIQUE : contrôle toute la semaine, nombreux curl + remontées aux sources primaires ; plafond à 4,00 $ depuis l'origine, et il consommait 69 % lors de la calibration de muse-veille le 04/12/2026.
  ai-act-veille) BUDGET="7.00" ;;   # RELEVÉ DE 6 À 7 $ LE 21/11/2026, APRÈS un AVERTISSEMENT À 97 % ET AVANT LE DÉPASSEMENT — règle du 16/10, appliquée cette fois au taux d'usage et non à l'échec. Mesure du créneau du 20/11 : coût réel 5,8261 $ pour 6,00 $, soit 97 % et 0,1739 $ DE MARGE, 68 tours, 836 718 ms, out 37 035, cache-read 9 268 406, cache-write 289 537, une tentative, exit 0, stop_reason=end_turn. TRAJECTOIRE COMPLÈTE : 61 · 66 · 92 · 101 % (à 5 $), puis 76 · 97 % (à 6 $) — autrement dit LE PREMIER RUN COMPLET APRÈS LE RELÈVEMENT DU 15/11 A REPRIS 97 % DE LA MARGE NEUVE. C'est le précédent du 06/11 (92 % laissé sans suite, puis 101 % le 13/11) qui dicte le geste : ce job a déjà crevé TROIS plafonds (104 % le 02/10, 108 % le 16/10, 101 % le 13/11), et les trois fois en stop_reason=tool_use, EN PLEINE VÉRIFICATION, après un livrable complet qu'aucun contrôle n'a vu. 🔴 ET CE QUE 7 $ ACHÈTE N'EST PAS UNE GARANTIE D'ABOUTIR : c'est une tentative qui va plus loin. LE COÛT SUIT LE PLAFOND, mesuré le 15/11 sur imac — relevé de 4 à 5 $ le matin, plafond NEUF crevé à 101 % quatre heures plus tard. Celui d'ai-act a tenu ce jour-là (76 % au rattrapage), mais sur un run à 2 TOURS, pas sur un run complet. 🔴 ET LES COMPTEURS DU [mesure] NE PRÉDISENT TOUJOURS PAS LE COÛT, et la série le dit de mieux en mieux : 90 tours et 5,6 M de cache-read ont coûté 3,0604 $ le 23/10, quand 2 TOURS et 118 k de cache-read ont coûté 4,6189 $ le 06/11, et 68 tours 5,8261 $ le 20/11 — un rapport de 47 sur le cache-read pour un rapport de 1,3 sur le coût. Ce qui paie est ce que le log ne porte pas (appels d'outils et de recherche) : même conclusion que serafin le 11/11 et qu'imac le 15/11. ⚠️ ET LE DURCISSEMENT DU 21/11 EST MESURÉ ET N'EXPLIQUE PAS CE 97 %, QUI LE PRÉCÈDE : le bloc des lettres de l’article 5 §1 versé au prompt le 21/11 ajoute 1 732 octets (53 960 → 55 690), soit ~433 jetons × 68 tours = +0,32 % du cache-read, et il ne prescrit AUCUN tour — c'est un fait à recopier, pas une procédure, et la borne ⑪ de son témoin refuse qu'un appel d'outil entre dans cette section. Il retire donc ~0,02 $ des 0,1739 $ qui restaient, il n'a pas créé le problème. Le plafond s'applique PAR TENTATIVE et le fail-fast du 27/09 coupe les tentatives dès le dépassement : relever ne multiplie pas la dépense, cela évite de perdre le créneau. Cumul 29,00 → 30,00 $/semaine pour 6 jobs, mesuré en exécutant ce bloc case et non par arithmétique. POUR ANNULER : remettre 6.00 ici, rien d'autre. HISTORIQUE : RELEVÉ DE 5 À 6 $ LE 15/11/2026, APRÈS un dépassement à 5,0444 $ pour 5,00 $ (101 %), 78 tours, 735 476 ms, out 28 915, cache-read 10 597 955, mort en stop_reason=tool_use. ⚠️ TROISIÈME DÉPASSEMENT DE CE JOB après le 104 % du 02/10 et le 108 % du 16/10 qui lui avait valu son passage de 3 à 5 $ : un plafond relevé des deux tiers est de nouveau crevé. TRAJECTOIRE DEPUIS CE RELÈVEMENT : 61 · 66 · 92 · 101 %, et le 92 % du 06/11 avait été laissé sans suite — règle du 16/10, surveiller le TAUX D'USAGE et pas seulement les échecs. 🟢 ET CELUI-LÀ A TENU, mesuré : le rattrapage du 15/11 à 14h00 a rendu 4,5363 $ pour 6,00 $, soit 76 %, exit 0 — contrairement à imac, relevé le même jour, dont le plafond neuf a été crevé dans l'après-midi. 🔴 ET LES COMPTEURS DU [mesure] NE PRÉDISENT PAS LE COÛT DE CE JOB, c'est mesuré et non argumenté : le run du 06/11 a coûté 4,6189 $ en 2 TOURS avec out 3 482 et cache-read 118 049, celui du 13/11 5,0444 $ en 78 tours avec cache-read 10 597 955 — même coût à 9 % près pour un cache-read dans un rapport de 90. Ce que le log ne porte pas (appels d'outils et de recherche) est ce qui paie, et il n'est pas mesurable ici : même conclusion que serafin le 11/11. 🔴 ET LE RENDEMENT EST L'AUTRE SIGNAL : la note du 13/11 est la PLUS PETITE de la série depuis le 17/10 — texte utile 7 438 · 16 120 · 18 273 · 11 371 · 5 316 caractères, 60 ¶ contre 107 — et elle a perdu ses hyperliens (24 → 17 → 0), ce qui rend son propre contrôle d'étape 5 bis INERTE (0 ¶ porteur de lien, 0 url). 78 tours pour 5 316 caractères. POUR ANNULER : remettre 5.00 ici, rien d'autre. HISTORIQUE : 7 sources socle + textes EUR-Lex + curl de chaque lien ; la note du 29/08 comptait 14 URL pour 20 Ko. RELEVÉ DE 3 À 5 $ LE 16/10/2026, après le dépassement du créneau du matin : coût réel 3,2339 $ pour 3,00 $ (108 %), 34 tours, exit 1 sur error_max_budget_usd, stop_reason=tool_use — le job est mort EN PLEINE VÉRIFICATION, après avoir écrit un .docx de 17 159 o, et n'a lancé AUCUN contrôle : ni controle_attributions.py, ni son étape 5 bis, ni non_regression.sh. Aucun commit, aucun push, livrable untracked. TROISIÈME dépassement de cette famille et DEUXIÈME après un durcissement de prompt : le 08/10 astrologie-karmique mourait à 3,0218 $ pour 3,00 $ (101 %), également en stop_reason=tool_use, également après un livrable complet — relevé à 5 $ le jour même, et sa leçon 11 du 15/10 a coûté 2,8591 $, ce qui aurait crevé l'ancien plafond. Le prompt d'ai-act a été durci le 09/10 (39 464 → 56 742 o, cinq motifs ajoutés) puis allégé à 45 803 en sortant controle_ai_act.py : LE DURCISSEMENT A ÉTÉ PAYÉ, LE PLAFOND N'A PAS SUIVI. Mesure de ce qui coûte : 34 tours pour 72 205 tokens de sortie et 1,99 M de cache-read. ⚠️ Le plafond s'applique PAR TENTATIVE et le fail-fast du 27/09 coupe les tentatives dès le dépassement : relever ne multiplie pas la dépense, cela évite de perdre le créneau. Cumul 32 → 34 $/semaine, et 29 $ après la suppression d'astrologie-karmique prévue après le 22/10
  serafin-ph-veille) BUDGET="5.00" ;;   # RELEVÉ DE 4 À 5 $ LE 11/11/2026, APRÈS le dépassement du créneau du matin : coût réel 4,0529 $ pour 4,00 $ (101 %), 49 tours, 737 997 ms, out 37 316, cache-read 6 355 989, cache-write 155 882, une tentative, exit 1 sur error_max_budget_usd, stop_reason=end_turn. AGGRAVANT PROPRE À CE RUN : l'agent a committé ET POUSSÉ le livrable à 08:09:46 (abb0305) alors que run_job.sh n'a conclu qu'à 08:15:29 — le document est donc public, et ㊳ était AVEUGLE au moment du push puisque run_job.sh n'écrit [diagnostic] et [mesure] qu'au RETOUR de claude -p (mesuré dans les deux sens avec le vrai verdict() et un dossier LOGS fabriqué : log tel qu'à 08:09 → aucune alerte, log complet → REFUS). Un push n'est pas une fin de run. TRAJECTOIRE SUR SIX CRÉNEAUX : 27 · 39 · 37 · 90 · 95 · 101 %, et le 95 % du 04/11 avait été consigné AVEC son chiffre (« il reste 0,22 $ de marge », « second avertissement de suite ») sans être suivi d'effet — règle du 16/10 : surveiller le TAUX D'USAGE, pas seulement les échecs. 🔴 ET LA CAUSE N'EST PAS DANS LES COMPTEURS DU LOG, MESURÉ ET NON SUPPOSÉ : du 04/11 au 11/11 le coût monte de 7,2 % alors que les tours TOMBENT de 26,9 %, out de 13,6 %, cache-write de 31,3 %, et que cache-read ne monte que de 3,9 % (6,11 → 6,36 M) ; le prompt est IDENTIQUE (35 312 octets aux deux créneaux). ⚠️ Le « +42 % de cache-read par tour » (91 266 → 129 714) est arithmétiquement vrai mais TROMPEUR : c'est le même volume de cache étalé sur 49 tours au lieu de 67. Les quatre compteurs du [mesure] n'expliquent donc PAS la hausse — ce que ce log ne porte pas (appels d'outils et de recherche) n'est pas mesurable ici. Le relèvement se justifie par la règle du 16/10 (le plafond s'applique PAR TENTATIVE, le fail-fast coupe les tentatives : relever ne multiplie pas la dépense, cela évite de perdre le créneau), PAS par une cause élucidée. Cumul 26,00 → 27,00 $/semaine pour 6 jobs. POUR ANNULER : remettre 4.00 ici, rien d'autre. ⚠️ ET LE COMMENTAIRE QUI SUIT ÉTAIT ORPHELIN DEPUIS LE 07/11/2026 : la création de neuropsychologie-lecon avait laissé la ligne serafin NUE (37 octets) et collé son historique — 1 601 octets, un second « # » — en queue de la ligne neuro, qui décrivait donc un AUTRE job. Sans effet fonctionnel (tout est en commentaire), mais la justification d'un plafond est la seule trace de sa mesure : elle est remise ici. HISTORIQUE : RELEVÉ DE 3 À 4 $ LE 31/10/2026, AVANT le dépassement, dans le MÊME GESTE que le portage du contrôle des noms propres aux cinq prompts — règle du 16/10. Mesure du créneau du 28/10 : 2,6916 $ pour 3,00 $, soit 90 %, 30 tours, 440 122 ms, out 20 441, cache-read 2 978 967, cache-write 109 580, une tentative, exit 0. LE CALCUL QUI DÉCIDE : cache-read / tours = 99 300 jetons par tour, donc le bloc ajouté au prompt (+2 469 octets ≈ 617 jetons × 30 tours) ne coûte que +0,6 %, mais CHAQUE TOUR SUPPLÉMENTAIRE coûte ~3,3 % — et le bloc en prescrit au moins un (lancer le contrôle, lire sa sortie), davantage s'il faut trancher un nom non retrouvé (chercher.py, WebSearch, correction du .docx). Sur un run déjà à 90 %, 1 à 3 tours de plus donnent 93 à 99 %. ATTENTION : le 90 % du 28/10 ne vient PAS de la taille du prompt, il vient du cache-read multiplié par 2,98 à prompt et durée identiques (mesuré dans la fiche du 28/10) — le portage ne fait que retirer la marge qui restait. Les quatre autres jobs n'en ont pas besoin, et c'est mesuré : imac 75 % de 4 $, controle-livrables 69 % de 4 $, ai-act 66 % de 5 $, rbpp 42 % — et son 93 % du 19/10 valait 3,7351 $, soit 75 % du plafond de 5 $ qu'il a depuis. Cumul 21,00 → 22,00 $/semaine. POUR ANNULER : remettre 3.00 ici, rien d'autre. Historique : relevé préventivement le 02/09/2026 : le durcissement du même jour impose de republier l'URL exactement testée, de poser de vrais ExternalHyperlink, et de recompter les relations externes dans le .docx produit — avec régénération complète si le compte est nul
  neuropsychologie-lecon) BUDGET="4.00" ;;   # PARCOURS CRÉÉ LE 07/11/2026, 12 leçons, mardi 8h03. PLAFOND À 4,00 $ ET NON 3,00 $, SUR MESURE ET NON PAR PRUDENCE : ① le seul autre parcours CLINIQUE du dépôt, psychopathologie-lecon, avait un plafond de 4,00 $ et tournait à 50 % (2,0034 $ le 12/10/2026, 49 tours) ; ② le MAXIMUM mesuré sur les 16 derniers runs de leçon du dépôt est 3,0218 $ (astrologie-karmique du 08/10/2026), qui a CREVÉ un plafond de 3,00 $ et est mort en stop_reason=tool_use après avoir écrit un livrable complet qu'aucun contrôle n'a vu ; le dernier stoicisme-lecon valait 2,3102 $, soit 77 % de 3,00 $ ; ③ ce prompt porte le bloc des noms propres du 31/10/2026, qu'AUCUN prompt de leçon n'a jamais porté — il prescrit au moins un tour de plus, et un tour coûte ~3,3 % sur un run de 30 tours (mesure du 31/10) ; ④ un parcours NEUF n'a pas de leçon N-1 sur laquelle s'appuyer : les deux premiers créneaux explorent. ⚠️ RÈGLE DU 16/10/2026 : un durcissement de prompt se paie, et le plafond doit suivre DANS LE MÊME GESTE — les deux dépassements du dépôt (101 % et 108 %) viennent tous deux d'un durcissement dont le plafond n'a pas suivi. POUR ANNULER : remettre 3.00 ici, rien d'autre. Cumul 22,00 → 26,00 $/semaine pour 6 jobs.
  muse-veille)   BUDGET="4.00" ;;   # SÉRIE CRÉÉE LE 04/12/2026, veille hebdomadaire Muse / Muse Charm de Meta, samedi 8h03 — créneau libéré le 27/10/2026 par la fermeture de placement-financier-lecon. PLAFOND À 4,00 $, ET C'EST UNE PREMIÈRE CALIBRATION, PAS UN BESOIN MESURÉ — il faut le dire : cette série n'a AUCUNE édition sur le disque, donc aucun chiffre de consommation n'existe pour elle. Quatre mesures la fixent : ① le seul autre job CRÉÉ dans ce dépôt, neuropsychologie-lecon le 07/11/2026, a reçu 4,00 $ ; ② controle-livrables tourne à 4,00 $ depuis l'origine et consomme 69 % ; ③ l'analogue le plus proche PAR LE GENRE est imac-veille — veille de marché matériel, grille de prix, sources multi-éditeurs — dont le dernier run COMPLET (01/11/2026) a coûté 2,5460 $ en 24 tours, soit 64 % de 4 $ ; ④ une série NEUVE n'a pas de N-1 à relire, donc les premiers créneaux explorent, et meta.com rendant HTTP 400 à curl (mesuré le 04/12 sur trois adresses), le job dépensera des tours sur des sources de repli. ⚠️ ET LE CONTRE-ARGUMENT EST MESURÉ QUATRE FOIS SUR CE DÉPÔT, PAS SUPPOSÉ : LE COÛT SUIT LE PLAFOND — imac relevé de 4 à 5 $ le 15/11 a crevé son plafond neuf quatre heures plus tard, et son 7,00 $ du 22/11 a été consommé à 99 % le même jour. Ce que 4 $ achète n'est donc pas une garantie d'aboutir. TRAJECTOIRE À SURVEILLER dès la première édition : si le premier créneau dépasse 75 %, relever AVANT le dépassement (règle du 16/10 : surveiller le taux d'usage, pas seulement les échecs). POUR ANNULER : retirer cette ligne, rien d'autre. Cumul 34,00 → 38,00 $/semaine pour 7 jobs, mesuré en exécutant ce bloc case et non par arithmétique.
  *)             BUDGET="$BUDGET_DEFAULT" ;;
esac
echo "[budget] Plafond de coût pour $JOB_ID : ${BUDGET} \$" >> "$LOG"

# ============================================================================
# LEVIER 1 (07/09/2026) — LE JOB NE LIT PLUS jobs_config.json
#
# Avant : le prompt disait « Lis le fichier jobs_config.json, trouve le job dont
# l'id est X ». Le fichier fait 332 358 OCTETS sur 119 lignes : il entrait
# donc EN ENTIER en contexte, puis était réémis à chaque tour (Claude Code renvoie
# toute la conversation à chaque requête, et chaque appel d'outil en ajoute une).
# Un job n'utilise en moyenne que ~22 000 octets de ce fichier : ~14× de trop,
# multiplié par le nombre de tours.
#
# Maintenant : python3 extrait ici le seul prompt du job et il est injecté
# directement dans l'invocation. jobs_config.json reste la SOURCE DE VÉRITÉ
# UNIQUE — il est simplement lu par python3 (gratuit) au lieu de Claude (coûteux).
# Aucun fichier dérivé à maintenir, donc aucune péremption possible.
# ============================================================================
JOB_PROMPT="$("$PY" - "$PROJECT/jobs_config.json" "$JOB_ID" <<'PYEOF'
import json, sys
cfg = json.load(open(sys.argv[1], encoding='utf-8'))
jobs = cfg['jobs'] if isinstance(cfg, dict) and 'jobs' in cfg else cfg
m = [j for j in jobs if j.get('id') == sys.argv[2]]
if not m:
    sys.exit(3)
p = m[0].get('prompt', '')
if not p.strip():
    sys.exit(4)
sys.stdout.write(p)
PYEOF
)"
if [ -z "$JOB_PROMPT" ]; then
  echo "[config] ⛔ Prompt introuvable ou vide pour le job \"$JOB_ID\" dans jobs_config.json — arrêt." >> "$LOG"
  echo "[config] 👉 Vérifier l'id et le champ \"prompt\" : python3 -c \"import json;print([j['id'] for j in json.load(open('$PROJECT/jobs_config.json'))['jobs']])\"" >> "$LOG"
  exit 1
fi
CFG_SIZE=$(wc -c < "$PROJECT/jobs_config.json" | tr -d ' ')
echo "[contexte] Prompt du job injecté directement : ${#JOB_PROMPT} octets — jobs_config.json (${CFG_SIZE} octets) N'entre PAS en contexte." >> "$LOG"

PREAMBULE="Tu es dans le projet Claude_Travail ($PROJECT). Exécute INTÉGRALEMENT le prompt du job \"$JOB_ID\" reproduit ci-dessous (toutes les étapes, sans en raccourcir aucune). Respecte la vérification des doublons propre au job. Note : le MCP Chrome n'est pas disponible en mode headless — si une source l'exige, signale-la comme inaccessible (⛔) et continue avec les autres. À la fin, affiche un récapitulatif du livrable produit, ou indique que le job s'est arrêté pour cause de doublon.

════════ PROMPT DU JOB $JOB_ID ════════
$JOB_PROMPT"

# Fichier de mesure (étape 0) — une ligne par tentative, en-tête créé une seule fois.
MESURES="$PROJECT/outils/scripts/logs/mesures_couts.csv"
[ -f "$MESURES" ] || echo "horodatage,job,tentative,exit,cout_usd,plafond_usd,tours,duree_ms,duree_api_ms,in,out,cache_read,cache_write,stop_reason,prompt_octets,config_octets" > "$MESURES"

EXIT=1
ATTEMPT=1
ECHEC_ANTERIEUR=0     # une tentative précédente a échoué → le disque peut porter du travail partiel

# ---- MÉMOIRE D'ÉCHEC ENTRE EXÉCUTIONS (29/09/2026) ----------------------------------
# ECHEC_ANTERIEUR était une variable de SHELL, remise à 0 à chaque invocation : elle ne
# couvrait que les tentatives d'UN MÊME processus. Un job mort puis relancé par
# rattrapage_jobs.sh repartait donc vierge, et le garde-fou SUSPECT_PARTIEL ne pouvait
# pas se déclencher.
# INCIDENT DU 29/09/2026 — hypnose-lecon. 09h03 : la tentative 1 écrit la leçon n°16
# (17 332 octets) puis meurt sur la LIMITE D'USAGE du compte après 58 tours et 1,6638 $
# — exit 1, aucun commit, le .docx reste sur le disque, non vérifié : le run est mort
# AVANT son étape 5 bis et son étape 6. 19h18 : rattrapage. Nouveau processus, donc
# ECHEC_ANTERIEUR=0 ; l'étape 1 voit un fichier du jour, s'arrête sur le doublon en
# 2 TOURS et 0,1229 $, et rend exit 0. Les étapes post-job s'exécutent : fiche créée,
# xlsx mis à jour, audit du vault au vert, et le .docx NON CONTRÔLÉ poussé (2da03a1).
# Deux tours, très en dessous de TOURS_MINI=7 — le garde-fou du 27/09 aurait refusé de
# publier s'il avait su qu'un run venait d'échouer. Rejouée ensuite à la main, l'étape
# 5 bis de ce parcours REFUSAIT la leçon (deux motifs, faux tous les deux, corrigés le
# même jour) : rien ne l'avait regardée.
# La marque est donc posée sur le DISQUE, dans logs/ (gitignoré), et relue au démarrage.
# Elle est bornée à 72 h : elle couvre un rattrapage le jour même ou le lendemain, et
# expire bien avant le créneau hebdomadaire suivant, pour ne pas hanter le job.
MARQUE_ECHEC="$LOG_DIR/.echec_${JOB_ID}"
ECHEC_FRAICHEUR=259200          # 72 h en secondes
if [ -f "$MARQUE_ECHEC" ]; then
  MTIME=$(stat -f %m "$MARQUE_ECHEC" 2>/dev/null || stat -c %Y "$MARQUE_ECHEC" 2>/dev/null || echo 0)
  case "$MTIME" in (''|*[!0-9]*) MTIME=0 ;; esac
  AGE=$(( $(date +%s) - MTIME ))
  if [ "$MTIME" -gt 0 ] && [ "$AGE" -lt "$ECHEC_FRAICHEUR" ]; then
    ECHEC_ANTERIEUR=1
    echo "[retry] ⚠️ ÉCHEC ANTÉRIEUR SUR DISQUE (il y a $((AGE / 60)) min) — $(head -1 "$MARQUE_ECHEC" 2>/dev/null)" >> "$LOG"
    echo "[retry]    Le disque peut porter un livrable incomplet. Un exit 0 ne sera publié que s'il prouve" >> "$LOG"
    echo "[retry]    son travail : au moins $TOURS_MINI tours, OU un coût d'au moins $COUT_MINI \$." >> "$LOG"
  else
    rm -f "$MARQUE_ECHEC"       # périmée : le créneau suivant repart propre
  fi
fi
SUSPECT_PARTIEL=0     # cette exécution a rendu exit 0 sans avoir pu refaire le travail
TOURS=""
while [ "$ATTEMPT" -le "$MAX_ATTEMPTS" ]; do
  echo "--- Tentative $ATTEMPT/$MAX_ATTEMPTS — $(date '+%H:%M:%S') ---" >> "$LOG"
  LOG_MARK=$(wc -l < "$LOG")   # repère : lignes du log AVANT cette tentative (pour scanner sa seule sortie)
  # ÉTAPE 0 (07/09/2026) — MESURER LE COÛT RÉEL.
  # Jusqu'ici les logs n'enregistraient que le PLAFOND : le « 46 $/semaine » du
  # projet était une somme de plafonds, jamais une dépense constatée. --output-format
  # json renvoie total_cost_usd, usage, num_turns et duration_ms (champs vérifiés sur
  # la v2.1.92 installée). La sortie passe donc par un fichier temporaire : on en
  # extrait le texte du récapitulatif (écrit dans le log comme avant, pour que les
  # trois fail-fast ci-dessous continuent de le scanner) ET les métriques.
  # ⚠️ Sur un abonnement Pro, ce montant n'est pas une facture : Claude Code le calcule
  # localement au prix catalogue. Il sert de mesure relative, pour comparer avant/après.
  RAW="$(mktemp -t claudejob)"
  TOURS_F="$(mktemp -t claudejobtours)"
  SESSION_F="$(mktemp -t claudejobsession)"   # 26/12/2026 — identifiant de session, pour la trace
  COUT_F="$(mktemp -t claudejobcout)"       # 27/12/2026 — le coût, seul champ du JSON final qui soit CUMULATIF
  APPELS_F="$(mktemp -t claudejobappels)"   # 27/12/2026 — les appels d'outil RÉELS, lus dans le transcript
  /usr/local/bin/claude -p "$PREAMBULE" \
    --permission-mode bypassPermissions \
    --add-dir "$PROJECT" \
    --model sonnet \
    --max-budget-usd "$BUDGET" \
    --output-format json \
    > "$RAW" 2>&1
  EXIT=$?

  "$PY" - "$RAW" "$LOG" "$MESURES" "$JOB_ID" "$ATTEMPT" "$EXIT" "$BUDGET" "${#JOB_PROMPT}" "$CFG_SIZE" "$TOURS_F" "$SESSION_F" "$COUT_F" <<'PYEOF'
import json, sys, datetime
raw_p, log_p, csv_p, job, att, exit_code, budget, psize, csize, tours_p, session_p, cout_p = sys.argv[1:13]
raw = open(raw_p, encoding='utf-8', errors='replace').read()
log = open(log_p, 'a', encoding='utf-8')
try:
    d = json.loads(raw)
except Exception:
    # Sortie non-JSON (crash, message d'erreur brut) : on la recopie telle quelle
    # pour que les fail-fast puissent y chercher leurs motifs.
    log.write(raw if raw.endswith('\n') else raw + '\n')
    log.close()
    open(tours_p, 'w').write('')   # sortie non-JSON : nombre de tours inconnu
    open(session_p, 'w').write('')  # ... et identifiant de session inconnu
    open(cout_p, 'w').write('')     # ... et coût inconnu : jamais lu comme « bon marché »
    sys.exit(0)

# 1. le texte du modèle, comme avant le passage au JSON
res = d.get('result')
if isinstance(res, str) and res.strip():
    log.write(res.rstrip() + '\n')

# 2. les champs de diagnostic, pour que les fail-fast gardent prise sur eux
diag = ' | '.join(f"{k}={d[k]}" for k in ('is_error', 'subtype', 'stop_reason', 'terminal_reason') if d.get(k) not in (None, ''))
if diag:
    log.write(f"[diagnostic] {diag}\n")

# 3. la mesure
u = d.get('usage') or {}
def tok(*names):
    for n in names:
        v = u.get(n)
        if isinstance(v, (int, float)):
            return int(v)
    return 0
cost = d.get('total_cost_usd')
ti, to = tok('input_tokens'), tok('output_tokens')
cr, cw = tok('cache_read_input_tokens'), tok('cache_creation_input_tokens')
turns, dur, dur_api = d.get('num_turns', ''), d.get('duration_ms', ''), d.get('duration_api_ms', '')
if isinstance(cost, (int, float)):
    pct = f" ({cost / float(budget) * 100:.0f} % du plafond)" if float(budget) else ""
    log.write(f"[mesure] coût réel {cost:.4f} $ / plafond {budget} ${pct} | {turns} tours | {dur} ms | "
              f"in {ti} · out {to} · cache-read {cr} · cache-write {cw}\n")
else:
    log.write("[mesure] ⚠️ total_cost_usd absent de la sortie JSON — mesure indisponible pour cette tentative.\n")
log.close()

# le shell a besoin du nombre de tours pour juger si cette tentative a refait le travail
with open(tours_p, 'w', encoding='utf-8') as f:
    f.write(str(turns) if isinstance(turns, int) else '')

# 27/12/2026 — LE COÛT EST LE SEUL CHAMP CUMULATIF DU JSON FINAL. Mesuré le 27/12 sur le
# créneau controle-livrables de 20:20 : num_turns=1, duration_ms=2206, out=22 — tous
# per-segment et faux pour un run de 33 min — tandis que total_cost_usd=5,4372 $ était
# juste. C'est lui que lit le garde de publication, voir TOURS_MINI/COUT_MINI plus haut.
# Absent du JSON, il reste VIDE : une absence de mesure n'est jamais « bon marché ».
with open(cout_p, 'w', encoding='utf-8') as f:
    f.write("%.4f" % cost if isinstance(cost, (int, float)) else '')

# 26/12/2026 — l'identifiant de session relie le JSON final au TRANSCRIPT, seul endroit
# où l'on voie ce que la tentative a fait tour par tour. Absent, la trace le DIT.
with open(session_p, 'w', encoding='utf-8') as f:
    sid = d.get('session_id')
    f.write(str(sid) if isinstance(sid, str) else '')

with open(csv_p, 'a', encoding='utf-8') as f:
    f.write(','.join(str(x) for x in [
        datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), job, att, exit_code,
        cost if isinstance(cost, (int, float)) else '', budget, turns, dur, dur_api,
        ti, to, cr, cw, str(d.get('stop_reason', '')).replace(',', ';'), psize, csize]) + '\n')
PYEOF
  TOURS="$(cat "$TOURS_F" 2>/dev/null)"
  SESSION="$(cat "$SESSION_F" 2>/dev/null)"
  COUT="$(cat "$COUT_F" 2>/dev/null)"

  # ─── TRACE DES TOURS (26/12/2026) ───────────────────────────────────────────────
  # Ce que le JSON final NE DIT PAS : combien de compactions, quels outils, quels
  # volumes. Le transcript de la session le dit, et il existait depuis toujours.
  # 🔴 Né du diagnostic des deux tentatives mortes du 25/12 : 4 appels d'outils et
  #    10 122 o de résultats pour TROIS compactions — rien de grand n'était entré, et
  #    l'allègement de l'acquisition commité le matin même visait à côté.
  # ⛔ ELLE NE PEUT PAS FAIRE ÉCHOUER LE JOB : elle n'écrit que dans le log et ne
  #    touche jamais à $EXIT (même règle que le recensement d'exécution, 12/11/2026).
  # ⛔ Et elle ne recopie AUCUN contenu : des noms d'outils et des tailles, rien d'autre.
  # 🆕 01/01/2027 — « --compteurs » RELÈVE LES DEUX COMPTEURS DANS LE MESSAGE QUI LES
  #    PORTE, ET CE N'EST PAS TOUJOURS LE DERNIER. Ce bloc n'écrit dans le log que le
  #    `result` du JSON, c'est-à-dire le DERNIER message : le créneau ai-act du 01/01 a
  #    bien écrit ses compteurs, puis une notification de tâche de fond a forcé un
  #    dixième message d'une phrase qui est devenu le `result` — le log n'a gardé que
  #    lui, alors que la consigne du 27/12 était suivie et son garde VERT.
  #    📊 Mesuré sur les transcripts : 5 portent les deux compteurs, 2 dans leur dernier
  #    message, TROIS avant (écarts 1, 1 et 5). Le défaut mord sur 3 cas sur 5.
  # ⛔ ON AJOUTE, ON NE SUBSTITUE PAS : le `result` reste écrit tel quel, parce que les
  #    trois fail-fast ci-dessous y cherchent leurs motifs dans la fenêtre de CETTE
  #    tentative. ⚠️ Résidu dit : la ligne relevée entre donc dans cette fenêtre, comme
  #    le `result` y entre déjà par conception — mesuré sur les 10 lignes récupérables
  #    du corpus, ZÉRO apparie l'un des trois motifs. Non prouvé impossible.
  if [ -n "$SESSION" ] && [ -x "$PROJECT/outils/scripts/trace_tours.py" ]; then
    "$PY" "$PROJECT/outils/scripts/trace_tours.py" "$SESSION" --appels "$APPELS_F" --compteurs >> "$LOG" 2>&1 || true
  else
    echo "[trace] tours : non mesurés (identifiant de session ou script absent)." >> "$LOG"
  fi
  APPELS="$(cat "$APPELS_F" 2>/dev/null)"

  rm -f "$RAW" "$TOURS_F" "$SESSION_F" "$COUT_F" "$APPELS_F"

  if [ "$EXIT" -eq 0 ]; then
    if [ "$ECHEC_ANTERIEUR" -eq 1 ]; then
      # Une tentative a déjà échoué : le disque peut porter son travail partiel.
      # Un exit 0 obtenu en quelques tours n'a pas refait le livrable, il a buté sur
      # le garde-fou anti-doublon. Ce n'est pas un succès, et ça ne se publie pas.
      # TOURS doit être un ENTIER : tout autre contenu est traité comme inconnu, jamais
      # comme un succès (une comparaison arithmétique sur une chaîne non numérique sort
      # en erreur et aurait fait tomber le cas dans la branche « succès »).
      case "$TOURS" in (''|*[!0-9]*) TOURS="" ;; esac
      case "$COUT" in (''|*[!0-9.]*) COUT="" ;; esac
      case "$APPELS" in (''|*[!0-9]*) APPELS="" ;; esac
      # Deux preuves INDÉPENDANTES qu'une tentative a refait le travail. Il en suffit
      # d'UNE : les tours sont per-segment donc sous-estimés, le coût est cumulatif.
      TOURS_OK=0
      [ -n "$TOURS" ] && [ "$TOURS" -ge "$TOURS_MINI" ] && TOURS_OK=1
      COUT_OK=0
      if [ -n "$COUT" ] && awk -v c="$COUT" -v m="$COUT_MINI" 'BEGIN{exit !(c+0 >= m+0)}'; then COUT_OK=1; fi

      # 27/12/2026 — les appels d'outil DÉCIDENT quand ils sont connus : seule mesure
      # directe du travail. Inconnus, on retombe sur tours OU coût.
      if [ -n "$APPELS" ] && [ "$APPELS" -ge "$APPELS_MINI" ]; then
        echo "[retry] ✅ Succès à la tentative $ATTEMPT — $APPELS appel(s) d'outil mesurés dans le transcript" >> "$LOG"
        echo "[retry]    (plancher $APPELS_MINI), donc cette tentative a bien refait le travail." >> "$LOG"
        echo "[retry]    ⚠️ Le « ${TOURS:-?} tour(s) » du JSON final est per-segment : ne pas le lire comme une mesure du run." >> "$LOG"
      elif [ -n "$APPELS" ]; then
        SUSPECT_PARTIEL=1
        echo "[retry] ⛔ FAUX SUCCÈS À LA TENTATIVE $ATTEMPT — $APPELS appel(s) d'outil seulement, sous le plancher de $APPELS_MINI." >> "$LOG"
        echo "[retry]    C'est la mesure DIRECTE du travail, elle prime sur les tours et sur le coût (${COUT:-?} \$)." >> "$LOG"
        echo "[retry]    Mesuré sur 37 transcripts : un compte aussi bas signifie une DÉLÉGATION à un sous-agent" >> "$LOG"
        echo "[retry]    (interdite depuis le 26/12) ou une mort précoce. Lis la ligne [trace] ci-dessus." >> "$LOG"
        echo "[retry] 👉 RIEN N'EST PUBLIÉ. Relire le livrable du jour, le compléter ou le supprimer," >> "$LOG"
        echo "[retry]    puis rejouer : bash outils/scripts/rattrapage_jobs.sh $JOB_ID" >> "$LOG"
      elif [ "$TOURS_OK" -eq 1 ]; then
        echo "[retry] ✅ Succès à la tentative $ATTEMPT (régénération complète : $TOURS tours)." >> "$LOG"
      elif [ "$COUT_OK" -eq 1 ]; then
        # 27/12/2026 — le cas qui a coûté un créneau : tours faux, coût juste.
        echo "[retry] ✅ Succès à la tentative $ATTEMPT — ${TOURS:-?} tour(s) annoncé(s), sous le plancher de $TOURS_MINI," >> "$LOG"
        echo "[retry]    MAIS le coût réel ($COUT \$) atteint le plancher de $COUT_MINI \$ : cette tentative a dépensé" >> "$LOG"
        echo "[retry]    bien plus qu'une sortie sur garde-fou (0,12 à 0,69 \$ mesurés), donc elle a refait le travail." >> "$LOG"
        echo "[retry]    ⚠️ Le nombre de tours du JSON final est per-segment : ne pas le lire comme une mesure du run." >> "$LOG"
      elif [ -z "$TOURS" ] && [ -z "$COUT" ]; then
        SUSPECT_PARTIEL=1
        echo "[retry] ⛔ TENTATIVE $ATTEMPT À exit 0, NI TOURS NI COÛT MESURÉS, après un échec —" >> "$LOG"
        echo "[retry]    aucune des deux preuves n'est disponible : impossible de vérifier qu'elle a refait" >> "$LOG"
        echo "[retry]    le travail. RIEN N'EST PUBLIÉ (une absence de mesure n'est pas un succès)." >> "$LOG"
        echo "[retry] 👉 Relire le livrable du jour, puis : bash outils/scripts/rattrapage_jobs.sh $JOB_ID" >> "$LOG"
      else
        SUSPECT_PARTIEL=1
        echo "[retry] ⛔ FAUX SUCCÈS À LA TENTATIVE $ATTEMPT — ${TOURS:-?} tour(s) sous le plancher de $TOURS_MINI" >> "$LOG"
        echo "[retry]    ET coût ${COUT:-inconnu} \$ sous le plancher de $COUT_MINI \$ : les DEUX preuves manquent." >> "$LOG"
        echo "[retry]    Une tentative précédente a échoué en laissant peut-être un livrable incomplet ;" >> "$LOG"
        echo "[retry]    celle-ci n'a dépensé qu'autant qu'une sortie sur garde-fou (doublon)." >> "$LOG"
        echo "[retry] 👉 RIEN N'EST PUBLIÉ. Relire le livrable du jour, le compléter ou le supprimer," >> "$LOG"
        echo "[retry]    puis rejouer : bash outils/scripts/rattrapage_jobs.sh $JOB_ID" >> "$LOG"
      fi
    fi
    break
  fi

  # Fail-fast : une erreur d'AUTHENTIFICATION (401 / jeton expiré) n'est PAS transitoire.
  # Réessayer 3× + backoff ne sert à rien (constat de la panne du 09→15/07/2026) → on arrête net.
  # Motif CIBLÉ sur l'échec d'auth du CLI (PAS un simple "401/403" qui pourrait
  # provenir d'un WebFetch de source bloquée — ex. ATIH 403, normal et géré).
  if tail -n +"$((LOG_MARK + 1))" "$LOG" | grep -qiE 'Failed to authenticate|authentication_error|Invalid authentication credentials|OAuth token (has )?expired|Please run.*(login|setup-token)'; then
    echo "[auth] ⛔ Échec d'AUTHENTIFICATION détecté — erreur non transitoire, arrêt des tentatives." >> "$LOG"
    echo "[auth] 👉 Régénérer un jeton : 'claude setup-token', puis le placer dans outils/scripts/claude_auth.env (CLAUDE_CODE_OAUTH_TOKEN=...)." >> "$LOG"
    break
  fi

  # Fail-fast n°2 : limite d'usage du plan atteinte. Elle ne se lève qu'à une heure
  # de réinitialisation donnée (souvent plusieurs heures plus tard) : un backoff de
  # 90s/180s n'y changera rien. Constaté le 19/07/2026 sur hypnose-lecon (3 tentatives
  # perdues, dimanche empilant 4 jobs de 7h03 à 9h03).
  #
  # ⚠️ ÉLARGISSEMENT DU 27/08/2026 : le motif d'origine ("hit your limit|usage limit|
  # quota exceeded") ne couvrait PAS le libellé réellement renvoyé ce jour-là —
  # "You're out of extra usage · resets 1pm (Europe/Paris)" — qui ne contient aucune
  # de ces trois formes ("out of extra usage" ≠ "usage limit"). Résultat : le fail-fast
  # n'a pas déclenché, les tentatives 2 et 3 d'astrologie-karmique-lecon ont été brûlées
  # en 18 minutes face à un quota qui se rétablissait 3 heures plus tard.
  # Motif volontairement restreint : il ne doit JAMAIS capturer un 403 de source
  # bloquée (ATIH, Fnac, Darty…), qui est normal et géré par les prompts.
  LIMIT_RE="hit your limit|usage limit|quota exceeded|out of (extra )?usage|resets [0-9]"
  if tail -n +"$((LOG_MARK + 1))" "$LOG" | grep -qiE "$LIMIT_RE"; then
    RESET_LINE="$(tail -n +"$((LOG_MARK + 1))" "$LOG" | grep -iE "$LIMIT_RE" | head -1)"
    echo "[limit] ⛔ LIMITE D'USAGE atteinte — arrêt des tentatives (le backoff ne peut pas la lever)." >> "$LOG"
    echo "[limit] 👉 $RESET_LINE" >> "$LOG"
    echo "[limit] 👉 Rejouer après réinitialisation : bash outils/scripts/rattrapage_jobs.sh $JOB_ID" >> "$LOG"
    break
  fi

  # Fail-fast n°3 : plafond de coût dépassé. Rejouer à l'identique redonnera exactement
  # le même résultat — le plafond ne bougera pas tout seul. Constaté le 27/08/2026 sur
  # astrologie-karmique-lecon : la tentative 1 est morte sur "Exceeded USD budget (2)"
  # après le durcissement du prompt du 20/08, qui a renchéri l'exécution.
  # Le correctif est humain : relever la valeur dans le case BUDGET, plus haut dans ce
  # script — d'où un message qui pointe l'endroit exact à modifier.
  # ⚠️ MOTIF ÉLARGI LE 27/09/2026 — CE FAIL-FAST ÉTAIT MORT DEPUIS 19 JOURS.
  # Il avait été écrit le 27/08/2026 contre la sortie TEXTE de claude -p, qui disait
  # « Exceeded USD budget ». L'étape 0 du 07/09/2026 est passée à --output-format json :
  # le dépassement n'est plus annoncé que par « subtype=error_max_budget_usd » dans la
  # ligne [diagnostic]. Vérifié sur le log du 26/09/2026 : 0 occurrence de « Exceeded USD
  # budget », 1 de « error_max_budget_usd ». Le fail-fast n'a donc pas déclenché, les
  # tentatives 2 et 3 ont été autorisées, et c'est la 2 qui a publié du travail partiel.
  # Le refactor d'un format de sortie désarme les motifs qui lisaient l'ancien.
  if tail -n +"$((LOG_MARK + 1))" "$LOG" | grep -qiE "Exceeded USD budget|error_max_budget_usd|max_budget_usd"; then
    echo "[budget] ⛔ PLAFOND DE COÛT DÉPASSÉ (${BUDGET} \$) — arrêt des tentatives : rejouer à l'identique échouerait pareil." >> "$LOG"
    echo "[budget] 👉 Relever la valeur pour ce job dans le 'case \$JOB_ID' de outils/scripts/run_job.sh (section BUDGET), puis : bash outils/scripts/rattrapage_jobs.sh $JOB_ID" >> "$LOG"
    echo "[budget] 👉 Un dépassement récurrent signale souvent un prompt alourdi : vérifier les dernières modifications du job dans jobs_config.json." >> "$LOG"
    break
  fi

  echo "[retry] ⚠️ Tentative $ATTEMPT échouée (exit $EXIT)." >> "$LOG"
  ECHEC_ANTERIEUR=1
  if [ "$ATTEMPT" -lt "$MAX_ATTEMPTS" ]; then
    DELAY="${RETRY_DELAYS[$((ATTEMPT - 1))]}"
    echo "[retry] ⏳ Nouvelle tentative dans ${DELAY}s…" >> "$LOG"
    sleep "$DELAY"
  fi
  ATTEMPT=$((ATTEMPT + 1))
done

echo "" >> "$LOG"
if [ "$SUSPECT_PARTIEL" -eq 1 ]; then EXIT=7; fi   # 7 = exit 0 non prouvé après un échec : rien n'est publié

# La marque d'échec survit au processus (voir le bloc MARQUE_ECHEC plus haut).
# Elle n'est levée que par un succès PROUVÉ : exit 0 franc. Un exit 7 la MAINTIENT,
# puisque le disque porte toujours un travail que personne n'a vérifié.
if [ "$EXIT" -eq 0 ]; then
  rm -f "$MARQUE_ECHEC"
else
  { echo "$(date '+%Y-%m-%d %H:%M:%S') — $JOB_ID exit=$EXIT"; echo "$LOG"; } > "$MARQUE_ECHEC" 2>/dev/null || true
  echo "[retry] 🔖 Marque d'échec posée : $MARQUE_ECHEC (valable 72 h)." >> "$LOG"
  echo "[retry]    La prochaine exécution ne publiera un exit 0 que s'il fait au moins $TOURS_MINI tours OU coûte au moins $COUT_MINI \$." >> "$LOG"
fi
echo "<<< $(date '+%Y-%m-%d %H:%M:%S') — Fin du job $JOB_ID (code de sortie : $EXIT, tentatives : $((ATTEMPT > MAX_ATTEMPTS ? MAX_ATTEMPTS : ATTEMPT)))" >> "$LOG"

# ---- Fiches Obsidian des nouvelles leçons ----
# Crée la note .md adossée à chaque .docx de livrables/lecons/ qui n'en a pas encore.
# Idempotent, n'écrase jamais une fiche existante, ne touche à aucun .docx.
# La fiche est volontairement VIDE (tags « a-classer », sections Résumé et Notes liées
# à remplir) : ce qui est déductible du nom de fichier est pré-rempli, le reste suppose
# d'avoir lu la leçon. Ces fiches restent locales — elles sont exclues de l'auto-push
# ci-dessous, et apparaissent donc dans `git status` tant qu'elles ne sont pas
# committées à la main. C'est voulu : la liste des fiches à compléter est visible.
if [ "$EXIT" -eq 0 ] && [ -f "$PROJECT/outils/scripts/fiches_obsidian.py" ]; then
  "$PY" "$PROJECT/outils/scripts/fiches_obsidian.py" >> "$LOG" 2>&1 \
    || echo "⚠️ fiches_obsidian.py a échoué (sans conséquence sur le livrable)" >> "$LOG"
fi
if [ "$EXIT" -eq 0 ] && [ -f "$PROJECT/outils/scripts/fiches_veille.py" ]; then
  "$PY" "$PROJECT/outils/scripts/fiches_veille.py" >> "$LOG" 2>&1 \
    || echo "⚠️ fiches_veille.py a échoué (sans conséquence sur le livrable)" >> "$LOG"
fi

# ---- Tableau de bord des jobs (informatif, JAMAIS bloquant) ----
# Met à jour la colonne « Numéro de la dernière leçon » du classeur
# livrables/documents/2026-10-15_Les 9 Jobs.xlsx. Le numéro est LU dans le nom du
# dernier .docx du parcours, pas compté : un créneau manqué crée un trou de
# numérotation, et compter donnerait alors un chiffre faux.
# Idempotent : n'écrit le fichier que si une valeur a changé — donc pas de commit
# parasite les jours où le job est sauté pour doublon.
if [ "$EXIT" -eq 0 ] && [ -f "$PROJECT/outils/scripts/maj_xlsx_jobs.py" ]; then
  "$PY" "$PROJECT/outils/scripts/maj_xlsx_jobs.py" >> "$LOG" 2>&1 \
    || echo "⚠️ maj_xlsx_jobs.py a échoué (sans conséquence sur le livrable)" >> "$LOG"
fi

# ---- Audit du vault (informatif, JAMAIS bloquant) ----
# Contrôle le nommage, la cohérence des fiches et l'intégrité des liens juste
# avant la publication. Il n'interrompt rien et ne corrige rien : un faux
# positif ne doit pas empêcher un livrable de partir. Son rôle est de laisser
# une trace dans le journal, à relire quand quelque chose cloche.
# Motif : le 17/08/2026, le pipeline RBPP a nommé sa note de veille HAS
# « .fiche.md » — le suffixe exclu de l'auto-push. Le livrable n'aurait jamais
# été publié, et rien dans le journal ne l'aurait signalé.
if [ "$EXIT" -eq 0 ] && [ -f "$PROJECT/outils/scripts/audit_vault.py" ]; then
  if "$PY" "$PROJECT/outils/scripts/audit_vault.py" >> "$LOG" 2>&1; then
    echo "[audit] vault conforme" >> "$LOG"
  else
    echo "⚠️ [audit] ANOMALIES DÉTECTÉES dans le vault — voir le détail ci-dessus." >> "$LOG"
    echo "         Le livrable a bien été produit ; l'audit n'interrompt rien." >> "$LOG"
    echo "         Relancer à la main : python3 outils/scripts/audit_vault.py --verbeux" >> "$LOG"
  fi
fi

# ---- Auto-commit + push des livrables produits (option 2) ----
# Portée STRICTE : uniquement les dossiers de livrables générés (veilles + Livrables).
# Jamais "git add -A" → les dossiers personnels sensibles restent hors git.
# sources/veille (récursif) couvre tous les sous-dossiers de veille présents et futurs
# (iMac, …) ainsi que les .docx/.md de veille à la racine.
# livrables/projets couvre le projet fil rouge du parcours appli-ia (code + PROJET.md).
# livrables/documents couvre les documents Word divers et fiches synthèse.
# EXCLUSION sources/veille/*.fiche.md : même principe pour les veilles. Le suffixe
# « .fiche.md » est indispensable ici — sources/veille/ contient AUSSI des veilles
# rédigées directement en markdown (veille HAS notamment), qui sont des livrables et
# doivent continuer d'être publiées. Une exclusion sur *.md les bloquerait.
# ⚠️ Ne pas écrire '**/*.fiche.md' : en pathspec git, ** exige au moins un répertoire
# intermédiaire et laisserait passer les fiches à la racine de sources/veille/.
# EXCLUSION livrables/lecons/*.md : les fiches Obsidian adossées aux leçons sont des
# notes de travail personnelles. Elles sont versionnées (commit manuel du 14/08/2026)
# mais ne doivent JAMAIS repartir seules : dès qu'un résumé personnel y est écrit, un
# job qui les pousserait le publierait sur le dépôt public sans intervention.
# Les autres .md restent couverts : PROJET.md et SPEC.md (mémoire du parcours appli-ia)
# et les veilles de sources/veille en dépendent.
# NB : la portée reste une LISTE BLANCHE explicite. Ne jamais la remplacer par un
# 'git add -A' : les dossiers personnels (contexte/, sources/rbpp, en_cours…) doivent
# rester hors de toute publication automatique.
if [ "$EXIT" -eq 0 ]; then
  export GIT_SSH_COMMAND="ssh -i $HOME/.ssh/id_ed25519 -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=accept-new"
  # 🛡 27/10/2026 — DÉSARMEMENT PRÉVENTIF, et il faut le dire : AUCUN témoin ne l'exerce.
  #    Ce bloc est le SEUL `git push` du pipeline. Il s'isole par son dossier courant, et
  #    le 27/10 a mesuré que `cd` ne suffit pas : GIT_DIR, que git exporte à ses hooks, le
  #    court-circuite. En production run_job.sh est lancé par launchd (8 .plist) ou par
  #    /lancer-job, jamais par un hook, donc GIT_DIR n'y est jamais — et c'est pourquoi ce
  #    garde ne peut être prouvé par aucun scénario du runner, qui le lance DÉJÀ désarmé.
  #    Il est posé parce qu'une COPIE de ce script tourne sous le runner et que le coût
  #    d'une erreur ici est un push forcé sur le mauvais dépôt.
  unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR GIT_QUARANTINE_PATH GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX
  git add sources/veille livrables/lecons livrables/quiz livrables/infographies livrables/projets livrables/controles livrables/documents \
          ':(exclude)livrables/lecons/*.md' ':(exclude)sources/veille/*.fiche.md' 2>/dev/null
  if git diff --cached --quiet 2>/dev/null; then
    echo "[git] Rien de nouveau à committer." >> "$LOG"
  else
    git -c user.name="Claude (launchd)" -c user.email="claude@local" \
        commit -q -m "chore($JOB_ID): livrables auto $(date +%Y-%m-%d)" >> "$LOG" 2>&1

    # Intègre d'éventuels changements distants avant de pousser (autostash = robuste aux changements parasites).
    # Si le rebase échoue (vrai conflit de contenu), il laisse le dépôt en état "mid-rebase" :
    # sans --abort, TOUS les jobs suivants héritent du blocage et empilent leurs commits en local.
    # On abandonne donc proprement le rebase raté avant de tenter le push (le commit local est préservé).
    if ! git pull --rebase --autostash -q origin main >> "$LOG" 2>&1; then
      echo "[git] ⚠️ pull --rebase a échoué — abandon du rebase (git rebase --abort) pour ne pas bloquer les jobs suivants." >> "$LOG"
      git rebase --abort >> "$LOG" 2>&1
    fi

    # Push avec retries réseau (backoff), pour absorber les coupures transitoires au réveil du Mac.
    PUSH_OK=0
    for PUSH_TRY in 1 2 3; do
      if git push -q origin main >> "$LOG" 2>&1; then
        echo "[git] ✅ push OK (tentative $PUSH_TRY)" >> "$LOG"
        PUSH_OK=1
        break
      fi
      echo "[git] ⚠️ push tentative $PUSH_TRY échouée." >> "$LOG"
      [ "$PUSH_TRY" -lt 3 ] && sleep $((PUSH_TRY * 15))
    done

    if [ "$PUSH_OK" -ne 1 ]; then
      # Alerte explicite : des commits sont bloqués en local et ne sont PAS sur origin.
      AHEAD="$(git rev-list --count origin/main..HEAD 2>/dev/null || echo '?')"
      echo "[git] ⛔ push ÉCHEC après 3 tentatives — $AHEAD commit(s) en avance sur origin/main, à pousser manuellement (git push origin main)." >> "$LOG"
    fi
  fi
elif [ "$EXIT" -eq 7 ]; then
  echo "[git] ⛔ PAS DE PUBLICATION — exit 0 non prouvé après un échec (voir [retry] ci-dessus)." >> "$LOG"
  echo "[git]    Le travail éventuellement produit reste sur le disque, non committé." >> "$LOG"
  echo "[git] 👉 git status --short   puis décider : compléter, supprimer, ou committer à la main." >> "$LOG"
else
  echo "[git] Job en erreur (exit $EXIT) — pas de commit." >> "$LOG"
fi

# ---- Recensement d'exécution (informatif, JAMAIS bloquant) ----
# Ce que CE run a réellement lancé, confronté aux catégories du hook `pre-push`. Un script
# lancé ici mais rattaché à aucune catégorie est un script qu'on peut modifier et pousser
# sans qu'une seule de ses bornes soit jouée — le trou fermé les 11 et 12/11/2026.
# ⛔ JAMAIS BLOQUANT, et c'est délibéré : un livrable produit et vérifié ne doit pas être
#    retenu par un défaut de câblage du dépôt. Le garde qui REFUSE vit dans le harnais, au
#    push (bornes ㉞ et ㊱ de categories_hook.py). Ici on laisse une trace, rien d'autre.
# ⛔ ET IL NE TOUCHE PAS À $EXIT : le code de sortie du job reste celui de `claude -p`.
if [ -f "$PROJECT/outils/scripts/non_regression/categories_hook.py" ]; then
  echo "[trace] Recensement d'exécution — ce que ce run a RÉELLEMENT lancé :" >> "$LOG"
  "$PY" "$PROJECT/outils/scripts/non_regression/categories_hook.py" \
        --journal "$NR_TRACE_JOURNAL" >> "$LOG" 2>&1 \
    || echo "[trace] ⛔ un script lancé par ce run n'appartient à AUCUNE catégorie du hook (détail ci-dessus) — sans conséquence sur le livrable" >> "$LOG"
fi

# Purge des logs de plus de 30 jours
find "$LOG_DIR" -name "*.log" -mtime +30 -delete 2>/dev/null

exit $EXIT
