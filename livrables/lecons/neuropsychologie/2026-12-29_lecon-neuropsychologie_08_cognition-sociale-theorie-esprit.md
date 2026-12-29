---
type: fiche-document
source: 2026-12-29_lecon-neuropsychologie_08_cognition-sociale-theorie-esprit.docx
date_creation: 2026-12-29
date_lecon: 2026-12-29
parcours: neuropsychologie
numero: 8
statut: parcours-actif
tags:
  - parcours/neuropsychologie
  - cognition-sociale
  - theorie-de-l-esprit
  - reconnaissance-emotions
  - lecture-de-bilan
  - troubles-du-comportement
---

# 2026-12-29_lecon-neuropsychologie_08_cognition-sociale-theorie-esprit

Document source : [[2026-12-29_lecon-neuropsychologie_08_cognition-sociale-theorie-esprit.docx]]

## Résumé

**La leçon traite la cognition sociale comme un domaine à part entière, et c'est sa thèse utile : un déficit y est dissociable de l'intelligence générale ET des fonctions exécutives.** Elle décompose le domaine en quatre volets — reconnaissance des émotions, théorie de l'esprit, attribution d'intentions, perception sociale et jugement moral — puis construit tout l'appareil pédagogique sur une seule idée de terrain : les comportements que l'équipe décrit en termes moraux (mauvaise volonté, manipulation, susceptibilité) peuvent être des défauts de **traitement de l'information sociale**. Le « Pont professionnel » en tire la formule qui porte la leçon : *« l'équipe ne recadre plus, elle adapte le message »*. Trois exercices, un bilan fictif explicitement déclaré tel, et un cas de synthèse.

**Les trois interdits de périmètre du parcours sont tenus, et c'est vérifiable : zéro posologie, zéro procédure ou cotation de test, zéro diagnostic d'une personne réelle.** Le bilan de l'exercice 3 porte son propre rappel — *« entièrement fictif … non pour apprendre à administrer ou coter un test »* — et les deux cas (Monsieur T., Madame A.) sont des constructions. 🔴 **Et c'est précisément cette phrase de garde que le contrôle du job accuse** : voir le verdict ci-dessous.

**🔴 LE SEUL SIGNALEMENT DU CONTRÔLE DU JOB EST UN FAUX POSITIF, ET SA MESURE RÉPOND AU CRITÈRE DE PROMOTION QUE LE PROMPT ATTEND DEPUIS CINQ LEÇONS.** L'Étape 5 bis, rejouée verbatim sous `env -i`, rend `⚠ 1 motif(s) À RELIRE : ③ PROCÉDURE DE TEST : « coter » — réservée aux professionnels habilités`. Or l'**unique** occurrence de « coter » dans le document est dans le *Rappel de périmètre* : *« non pour apprendre à administrer ou **coter** un test »*. **Le motif accuse la phrase qui pose l'interdit qu'il garde.** 📊 **Mesuré sur les huit leçons du parcours, la tranche du motif et la construction de `CORPS` étant EXTRAITES du script et non recopiées (règle du 15/10) : 2 signalements · 2 faux positifs · 0 vrai positif** — les leçons 01 et 08, les deux fois sur la même phrase de garde. ⛔ **C'est le défaut du 17/10 sur `run: new TextRun`** : *on ne teste pas la présence d'un mot que la consigne elle-même écrit pour en parler*. 📌 **Réponse au critère de promotion : le motif ③ NE DOIT PAS passer en bloquant tel quel** — il refuserait la leçon qui porte son propre garde-fou. Il lui faut la borne que `controle_attributions.py` possède depuis le 23/10 : exempter la phrase déclarative.

**🔴 ET LE CRITÈRE DE PROMOTION LUI-MÊME EST EN RETARD DE CINQ LEÇONS.** Le prompt écrit : *« CRITÈRE DE PROMOTION, à appliquer **après la leçon n°3** »* — c'est-à-dire après le **24/11/2026**. Le parcours est à la **leçon 08**, et la sortie du contrôle est toujours `sys.exit(0)`, vérifié dans le prompt. Les cinq motifs n'ont donc **jamais** été confrontés aux leçons réelles, et le présent audit en mesure **un sur cinq**. ⚠️ Le prompt prévoyait ce cas et le dit : *« Tant que ce n'est pas fait, lis sa sortie et corrige à la main : un avertissement que personne ne lit n'existe pas »*.

**🔴 ㊳ BIS EST MUET, ET LES DEUX COMPTEURS SONT ABSENTS DU LOG *ET* DU LIVRABLE.** `controle_livrable_du_job.py` rend `○ le récapitulatif de son run ne dit pas combien d'URL ont été testées ni écartées`. Mesuré : `🔗 Liens` et `👤 Noms propres` rendent **0 occurrence dans le log** et **0 dans le `.docx`**. ⛔ **Le bloc du 27/12 est pourtant au prompt** — `compteurs_au_log.py` vérifie **7 prompts du prédicat · 0 écart**. C'est donc le second créneau à l'exercer, après `rbpp-pipeline` du 28/12 qui l'a honoré, et **il ne l'honore pas**. **Le garde n'exige que le littéral, pas l'obéissance** — la borne que la consignation du 26/12 posait pour l'interdiction de déléguer, vérifiée ici sur l'autre bloc, deux jours plus tard.

**🟢 CE QUE LA LEÇON AVANCE DE VÉRIFIABLE EST JUSTE, ET LARGEMENT : neuf affirmations au degré ① LITTÉRAL.** L'introduction du terme en **1978** par les **éthologues David Premack et Guy Woodruff** sur des **chimpanzés**, le critère de **Daniel Dennett**, la tâche de fausse croyance de **Wimmer et Perner (1983)**, le **test de Sally et Anne**, le réseau cérébral (sillon temporal supérieur, jonction temporo-pariétale, cortex cingulaire postérieur et antérieur, orbitofrontal, amygdale), les **neurones miroirs** dans l'autisme (gyrus frontal inférieur, insula, cingulaire antérieur, gyrus angulaire), et l'association **schizophrénie + atteinte neurologique due à l'abus d'alcool** — tous appariés littéralement sur la page liée. La description de la ressource Frontiers est exacte au mot près : *« systematic review »*, *« adult ADHD »*, *« 2022 »*, et le titre *« Social Cognition in Adult ADHD »*, les quatre en ①.

**⚠️ MAIS LA SOURCE PAR SECTION EST INEXACTE SUR LE SEUL POINT OÙ LA PAGE SE CONTREDIT ELLE-MÊME.** La leçon écrit *« s'acquiert généralement vers 4-5 ans »* et *« le second ordre … s'acquiert vers 7 ans »*, en créditant les sections *« Attribution de fausses croyances »* et *« Autres étapes du développement »*. 📊 Mesuré : les deux chiffres sont **① LITTÉRAL** — la page écrit *« aux âges habituels, soit vers 4 à 5 ans puis vers 7 ans »* — **mais dans sa section « Langage »**, et la liste d'étapes effectivement citée dit *« à partir de **5 ans** : Attribution de fausses croyances de second ordre »*. **La page porte donc deux chiffres différents pour le second ordre, la leçon a retenu le bon, et elle l'attribue à la section qui porte l'autre.**

**🔴 DEUX AFFIRMATIONS NE SONT PORTÉES PAR AUCUNE DES CINQ PAGES LIÉES, ET LA PREMIÈRE NE CITE AUCUNE SOURCE.** ① *« Dans la schizophrénie notamment, les déficits de cognition sociale sont documentés comme l'un des prédicteurs les plus puissants des difficultés d'insertion sociale, indépendamment du QI. »* — « prédicteur », « insertion sociale » et « indépendamment du QI » sortent tous en **④ ABSENT** sur les cinq pages ; l'unique « QI » de la page de théorie de l'esprit parle des **limites méthodologiques de méta-analyses d'intervention**, et l'unique « predictor » de Frontiers est un **critère d'inclusion**. Le plus proche est une phrase de Frontiers sur le TDAH — *« regardless of the intellectual performance »* — c'est-à-dire **une autre population**. ② Dans la liste des pathologies, **« traumatismes crâniens »** et **« déficience intellectuelle »** sont absents des cinq pages. ⚠️ **Et mon propre ① sur « crânien » était `transcrânienne`**, le mot de la *stimulation magnétique* : un appariement de sous-chaîne n'est pas un appariement de mot — la classe `ORANGE = ORA + NGE` du 31/10. 🟢 En revanche **« démences fronto-temporales » est bien portée**, par Frontiers et en anglais : *« behavioral variant of frontotemporal dementia »*. ⚠️ Et la précision *« alcoolisme sévère (avec atteinte du cortex préfrontal) »* est **à moitié portée** : la page dit « atteinte neurologique due à l'abus d'alcool », **sans** la localisation préfrontale.

**⚠️ UNE COQUILLE, ET ELLE EST DANS UN ÉNONCÉ D'EXERCICE.** La situation 6 écrit *« Emma répond à la **letrine** mais refuse d'entrer dans les activités de groupe »* — « letrine » n'est pas un mot français, et le corrigé qui suit ne porte pas sur cette partie de la phrase. ⛔ **Aucun contrôle du dépôt ne peut le voir** : `controle_orthographe.py` ne juge que les **noms techniques** des consignations, jamais le français d'un livrable, et il le dit lui-même en portée.

**🟢 LES SEPT CITATIONS « À RELIRE » DE B-FR SONT TOUTES LÉGITIMES, ET L'ÉCART EST DE GENRE, PAS D'ACCIDENT.** `controle_attributions.py` relève **19 spans** entre guillemets : **12 appariés ou OK**, **7 À RELIRE**. Les sept sont des **exemples** (« Max sait ce que je pense de ce que Sophie pense »), du **matériel fictif** (l'extrait de bilan, la reformulation modèle de Madame A., la phrase d'éducateur) ou des **guillemets de distanciation** que la leçon dénonce (« manque de maîtrise de soi », « mettent l'équipe en difficulté »). 📊 **Mesure du genre, hors réseau** : les 8 leçons de ce parcours portent **22,0 spans de 9 lettres ou plus par document**, les 13 veilles `has-actualite` de 2026 en portent **9,0** — **2,4 fois plus**. Dans une veille, un guillemet signifie « citation d'une source » ; dans une leçon, il signifie « exemple, fiction ou mise à distance ». **B-FR est calibré sur le genre veille, et son caractère non bloquant est ce qui le sauve ici.**

## Verdict des contrôles

| Contrôle | Verdict | Détail mesuré |
|---|---|---|
| **Étape 5 bis** (rejouée verbatim, `env -i`) | ⚠ **1 motif À RELIRE — FAUX POSITIF** | `5 page(s) liée(s) · 5 LUE(S) · 0 NON LUE(S)`. Le motif ③ accuse « coter » dans la phrase qui **pose** l'interdit. **Balayage des 8 leçons : 2 signalements · 2 faux positifs · 0 vrai positif** |
| **Clauses de parcours** | ✓ exit 0 | `annoncé 12 · réels 8 · clause oui · limite oui · actif` |
| **㊳** (livrable d'un run réussi) | ✓ exit 0 | exécution réussie, exit 0, 1 tentative |
| **㊳ bis** (décompte des liens) | 🔴 **MUET** | les deux compteurs sont absents **du log ET du livrable** — bloc présent au prompt (7/7), non honoré |
| **㊳ ter** (rendement) | ✓ non bloquant | **0,183 $ / 1 000 car.**, rang **2/5**, médiane des autres **0,247** — aucune alerte |
| **Noms propres** | ✓ exit 0 | **3 interrogés · 6 écartés aux bornes · 0/5 page non lue** · « chaque nom figure sur au moins une page lue » |
| **Attributions** (seul, règle du 12/10) | ✓ **VERDICT 0 bloquant, exit 0** | A : 5 ressources · B, B-NOM, C, C2, D **inertes** · B-FR : **19 spans → 12 OK · 7 À RELIRE** (non bloquant), les 7 légitimes |
| **Intégrité du `.docx`** | ✓ | assertions du job passées au run ; `run: new TextRun` 0 occurrence |
| **Sources au degré ①** | 🔴 **2 affirmations non portées** | 9 affirmations ① LITTÉRAL · « prédicteurs … indépendamment du QI » **④ sans source citée** · « traumatismes crâniens » et « déficience intellectuelle » **④** |
| **Langue** | ⚠ **1 coquille** | « Emma répond à la **letrine** » — hors de portée de tout contrôle du dépôt |

## Mesures du run

| | |
|---|---|
| Créneau | **mardi 29/12/2026, 08:03:02 → 08:13:10** (608 s) |
| Issue | **exit 0, 1 tentative** |
| Coût | **3,5337 $ / 4,00 $ = 88 % du plafond** |
| JSON final | `1 tours · 2693 ms · out 71` — ⚠️ **champs PER-SEGMENT, inutilisables** (défaut du 27/12 : seul `total_cost_usd` est juste) |
| Travail réel (`trace_tours.py`) | **47 appels d'outil** — `Bash×44, ToolSearch×1, WebSearch×1, Write×1` · **1 compaction** · 30 570 o de résultats, plus gros **3 809 o** |
| Délégation | **0 appel `Agent`** — l'interdiction du 26/12 tient, second créneau consécutif à la vérifier |
| Poids des consignes | consigne **64 366 o** · instructions auto-chargées **281 427 o** |
| Recensement d'exécution | **6 scripts réellement lancés · 0 orphelin de catégorie** |
| Publication | 🔴 **le run a commité LUI-MÊME à 08:10:38** (`4542388`, le `.docx` seul), puis `run_job.sh` a commité à **08:13:15** (`9a485d8`) — **le classeur des jobs, pas la leçon** |

**⚠️ Et le second commit mérite sa mesure, parce que son diff fait peur et que la peur était fausse.** `9a485d8` publie `livrables/documents/2026-12-04_Les 7 Jobs.xlsx` en **9 060 → 5 492 octets, soit −39 %**. 📊 Comparaison **cellule par cellule avec `openpyxl`** — l'outil dont le dépôt se sert, après qu'un indexeur de ma main eut inventé **quatre différences fantômes** : **40 cellules non vides avant, 40 après, UNE SEULE diffère**, `Feuil1!E6 : '7' → '8'`, le numéro de leçon que `maj_xlsx_jobs.py` relit sur le disque. Les −39 % sont un **pur reformatage** : `sharedStrings` disparaît et le zip passe de 10 à 9 entrées — exactement la classe **`REFORMATÉ`** mesurée le 26/12. **Aucune donnée perdue.** ⛔ **Borne à connaître** : `controle_integrite_livrables.py` compare le disque à **HEAD**, donc une fois le reformatage commité il devient invisible — la classification ne mord que sur une divergence **non commitée**.

### Requêtes passées

Les cinq pages liées ont été **aspirées** (`aspirer.py --dossier`), **strictement en séquence, 13 s d'intervalle**, faisceau de certificats compris, et **aucune n'est entrée dans le contexte**. Tailles utiles : Théorie de l'esprit **56 218**, Cognition sociale **17 273**, Social cognition (EN) **50 220**, Frontiers **65 600**, Neurosciences sociales **18 335** — **les cinq au-dessus du plancher de 3 000 caractères, aucune muette**.

`chercher.py`, **45 requêtes** : `Premack` · `Woodruff` · `1978` · `Dennett` · `Wimmer` · `Perner` · `1983` · `Sally` · `Sally et Anne` · `éthologues` · `chimpanzé` · `sillon temporal supérieur` · `jonction temporo-pariétale` · `cortex cingulaire postérieur` · `orbitofrontal` · `amygdale` · `gyrus frontal inférieur` · `insula` · `cingulaire antérieur` · `gyrus angulaire` · `neurones miroirs` · `théorie de l'esprit de premier ordre` · `théorie de l'esprit de second ordre` · `second ordre` · `4 ans` · `5 ans` · `7 ans` · `fausse croyance` · `schizophrénie` · `schizophrenia` · `autisme` · `insertion sociale` · `indépendamment du QI` · `prédicteur` · `predictor` · `fonctionnement social` · `functional outcome` · `démence fronto-temporale` · `frontotemporale` · `fronto-temporale` · `frontotemporal` · `traumatisme crânien` · `crânien` · `crânienne` · `traumatic brain injury` · `alcool` · `alcoolisme` · `QI` · `quotient intellectuel` · `déficience intellectuelle` · `intellectual disability` · `lésion cérébrale` · `systematic review` · `adult ADHD` · `2022` · `Social Cognition in Adult ADHD`.

`lire_page.py --autour`, **7 fenêtres** : `de second ordre` · `7 ans` · `crânien` · `alcool` · `QI` · `schizophrenia` · `predictor` · `frontotemporal` · `intellectual`.

**🔴 Trois de mes invocations étaient fautives, et c'est le dépôt qui me l'avait déjà écrit.** ① Mon premier balayage passait `"$S"/*.txt`, ce qui a **englobé mes propres fichiers de requêtes** : `chercher.py` a trouvé les requêtes dans les requêtes et rendu des ① sur mon entrée — *avant d'accuser un outil, relire son invocation* (25/10). ② Mon second passait `$PAGES` **non quoté**, et **zsh ne découpe pas un `$VAR` sur l'IFS** : les cinq chemins sont arrivés comme **un seul argument**, d'où un « 0 mot(s) plein(s) » qui n'avait aucun sens — la règle du 26/10, celle qui avait fait croire que le gate `--docs` ne couvrait qu'un document sur trois. ③ **Et la troisième aurait pu détruire la mesure** : `trace_tours.py --appels` attend un fichier de **SORTIE**, et je lui ai passé **le log du job**. Il a refusé parce que l'argument de session manquait, **pas** parce qu'il validait la cible : avec une session, j'écrasais le log du run que j'auditais. Log vérifié intact — 3 376 o, mtime 08:13, épilogue présent, `[mesure]` et `[trace]` en place.

### Ce que STANDARD n'a pas interrogé

⛔ **Les quatre autres motifs de l'Étape 5 bis n'ont pas été mesurés sur le corpus.** Le critère de promotion demande les **cinq** ; seul ③ a été balayé sur les huit leçons, parce qu'il ne lit que le corps et ne coûte aucun réseau. ① ② ④ ⑤ ouvrent les pages liées : les mesurer demanderait **~40 sondes séquentielles** sur les huit leçons.

⛔ **Le contenu clinique n'est pas évalué.** L'appariement exact dit qu'une affirmation figure sur une page liée ; il ne dit pas qu'elle est **vraie**, ni que la page est **une bonne source**. Quatre des cinq ressources sont des articles de Wikipédia — la cinquième, Frontiers, est une revue systématique à comité de lecture. La leçon le reconnaît pour le français (*« Point de départ solide »*) sans le dire pour la hiérarchie des sources.

⛔ **Les corrigés des exercices ne sont pas vérifiés comme des réponses.** L'exercice 2 (appariement terme/définition, réponses `A-3 B-4 C-1 D-2 E-5 F-6`) a été lu, pas recalculé contre une référence externe.

⛔ **La continuité avec les leçons 02 à 06 n'a pas été interrogée.** Seule la leçon 07 l'a été, par la rubrique de continuité du document. La leçon 02 est **citée** dans la ressource 5 (« Bon complément à la leçon 02 sur la cartographie des fonctions cognitives ») sans que son contenu ait été relu.

⛔ **La coquille « letrine » n'a pas été corrigée** : ce serait un ordre « corrige X », distinct.

## Notes liées

- **⬅️ Précédente** · [[2026-12-22_lecon-neuropsychologie_07_visuo-spatial-praxies-gnosies]]
  **la leçon 08 reprend explicitement le fil de la 07 et en annonce le déplacement d'objet** : des fonctions visuo-spatiales — percevoir l'espace et les objets — vers « un objet particulièrement complexe : les autres personnes ». La rubrique de continuité est présente et exacte.
- **➡️ Suivante** · leçon 09 — *Déficience intellectuelle : ce que la neuropsychologie apporte au-delà du QI*, créneau du **mardi 05/01/2027 à 8h03**
  **quatre points à vérifier, par ordre de gravité.** ① **Le motif ③ reste un faux positif** : tant qu'il n'a pas sa borne sur la phrase déclarative, il signalera « coter » à chaque leçon qui porte son rappel de périmètre — et la 09, qui parlera de QI et de bilans, est la plus exposée. ② **㊳ bis est muet** : vérifier si la 09 porte enfin `🔗 Liens` et `👤 Noms propres` **dans le log** ; si elle ne le fait pas non plus, le bloc du 27/12 aura échoué deux fois sur deux pour ce job. ③ **Le plafond est à 88 % au 8ᵉ créneau sur 12** — la règle du 16/10 demande de surveiller la **trajectoire**, pas d'attendre l'échec ; et *le coût suit le plafond* (mesuré quatre fois), donc relever n'est pas le premier geste : **alléger les 281 427 o d'instructions auto-chargées rendrait plus**. ④ **Le critère de promotion est en retard de cinq leçons** : la 09 est l'occasion de mesurer les quatre motifs restants.
- **🔗 Pont** · [[2026-12-28_veille_has-actualite.fiche]]
  **les deux derniers créneaux se répondent exactement sur le bloc des compteurs, et dans des sens opposés.** `rbpp-pipeline` du 28/12 est le **premier créneau de l'histoire du dépôt** à porter `🔗 Liens` et `👤 Noms propres` dans son log — l'effet direct du bloc versé aux sept prompts le 27/12. `neuropsychologie-lecon` du 29/12, **deuxième créneau à l'exercer, ne les porte ni dans le log ni dans le livrable**. ⛔ **Les deux prompts portent pourtant le bloc à l'identique** (`compteurs_au_log.py` : 7/7, 0 écart) : **un garde de littéral ne garantit pas l'obéissance**, et il faut deux créneaux pour le savoir.
- **🗂️ Dossier** · `livrables/lecons/neuropsychologie/` — parcours **actif, 8 leçons sur 12**
  **quatre faits à y verser, les quatre mesurés ce jour.** ① **Le motif ③ de l'Étape 5 bis accuse la phrase qui pose l'interdit** : 2 signalements sur les 8 leçons, **2 faux positifs, 0 vrai positif**, les deux sur « non pour apprendre à administrer ou coter un test ». Il lui faut l'exemption déclarative avant toute promotion. ② **Le critère de promotion, dû après la leçon n°3 du 24/11/2026, n'a jamais été appliqué** : la sortie est encore `sys.exit(0)`, et quatre motifs sur cinq n'ont jamais vu une leçon réelle. ③ **Le genre « leçon » emploie les guillemets 2,4 fois plus qu'une veille** — 22,0 spans de 9 lettres ou plus par leçon contre 9,0 par veille `has-actualite` — donc les « À RELIRE » de B-FR y sont **structurels et non accidentels** : 7 sur 19 dans cette leçon, tous légitimes. ④ **Le parcours est à 8/12, et son plafond à 88 %** au créneau du 29/12/2026, sans jamais avoir été relevé depuis sa création le 07/11/2026.
