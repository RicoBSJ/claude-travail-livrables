---
type: fiche-document
source: 2027-01-01_veille_ai-act.docx
date_creation: 2027-01-01
date_veille: 2027-01-01
veille: ai-act
statut: veille-archive
tags:
  - veille/ai-act
  - registre/pro
  - concept/cr-allege-semaine-creuse-etablie-et-non-supposee
  - concept/citation-composite-fabriquee-closing-08-january
  - concept/deux-tailles-annoncees-sur-six-sont-des-reprises
  - concept/18170-est-la-page-de-politique-non-listee
  - concept/16517-est-la-valeur-des-editions-du-4-et-11-12
  - concept/17-decembre-attribue-a-la-commission-sans-page
  - concept/eur-lex-202-ne-se-relache-plus-en-90-secondes
  - concept/iapp-se-date-dans-le-brut-pas-dans-l-utile
  - concept/63-pour-cent-apres-quatre-creneaux-a-100-105
  - concept/les-compteurs-ecrits-et-le-log-les-a-perdus
  - concept/consultation-addendum-close-le-8-janvier-2027
  - source/commission-europeenne
  - source/artificialintelligenceact-eu
  - source/iapp
  - source/cnil
  - source/senat
  - source/assemblee-nationale
  - theme/premier-creneau-ai-act-apres-l-interdiction-de-deleguer
  - theme/quatre-consignes-de-n-1-aucune-faite
---

# 2027-01-01_veille_ai-act.fiche

Document source : [[2027-01-01_veille_ai-act.docx]]

## Résumé

**Cette édition est un CR ALLÉGÉ, et sa semaine creuse est établie par mesure, pas supposée.** L'édition n° 33 couvre le 25 décembre 2026 → 1er janvier 2027 et conclut 🟢 VERT, aucune nouveauté. Le verdict tient : la dernière entrée datée du fil IAPP est du **22 décembre 2026**, la page de politique de la Commission culmine au **11 décembre 2026** sous un « Last update 27 November 2026 », et la page de la consultation ne porte que « 02 December 2026 » et « 30 November 2026 ». Rien, sur aucune source lue, ne tombe dans la fenêtre de sept jours. ⚠️ **Et la mesure qui l'établit n'est pas dans le texte utile mais dans le brut** : `iapp.org/news/` rend **4 355 caractères utiles portant ZÉRO date** — un mur JavaScript — tandis que ses **684 490 octets bruts** portent **99 dates ISO**, la plus récente étant `2026-12-22`. Lire l'aspiré seul aurait fait conclure que la page ne dit rien ; c'est le `.brut` qui prouve l'absence dans la fenêtre.

**🔴 La seule citation entre guillemets de la note n'existe pas sous cette forme, et le fait qu'elle énonce est pourtant exact.** Le document écrit « Closing: 08 January 2027 22:00 (CET) » en le donnant pour vérifié le 25 décembre sur la page de la consultation. Mesuré ce jour sur cette page : **④ ABSENT**, 3 mots pleins sur 3 mais jamais dans cet ordre. La page écrit la chose **à deux endroits et sous deux formes**, les deux appariées au **degré ①** : « Opening: 02 December 2026 Closing: 08 January 2027 » dans son encadré, et « The consultation is open until 8 January 2027 22:00 (CET). » dans une phrase. ⛔ **C'est une citation composite** : le run a fusionné un fragment d'encadré et un fragment de phrase en une chaîne qui n'a jamais été écrite. L'échéance, elle, est juste au caractère — la consultation se referme bien le 8 janvier 2027 à 22 h 00 CET. ⚠️ **Et c'est l'édition N-1 qui citait correctement les deux formes séparément** : la fusion est née ici. 🟢 **Le contrôle a désigné la bonne chaîne et n'a pas pu trancher** : B-FR la relève en « A RELIRE … prêtée à digital-strategy.ec.europa.eu, page(s) en anglais : traduction possible, non tranché ». Une citation anglaise attribuée à une page anglaise sort structurellement de sa compétence.

**🔴 Deux des six tailles annoncées comme « consultées ce jour » sont des reprises d'éditions antérieures, et la mesure le dit à l'octet.** Quatre des six concordent **exactement** avec ma sonde du jour — `ai-act-service-desk` 2 958, `iapp.org` 4 355, CNIL Q&R 25 992, rubrique IA 8 009 — donc le run a bien mesuré. Les deux autres ne concordent pas, et chacune reproduit un chiffre publié ailleurs. ① `artificialintelligenceact.eu (16 517 car.)` : **16 517 est la valeur des éditions du 4 et du 11 décembre**, remplacée par **17 118** dès le 18/12 et reconduite le 25/12 ; la page rend **17 118** aujourd'hui, mesuré **deux fois, sondes espacées, seule**. C'est donc une régression vers une valeur de deux éditions antérieures à la dernière juste. ② `digital-strategy.ec.europa.eu (18 170 car.)` : **18 170 est exactement la taille de la page de politique** `/en/policies/regulatory-framework-ai`, que j'ai sondée ce jour et qui rend **18 170 car. utiles au caractère** — mais **cette page ne figure pas dans les Ressources de l'édition**, et la seule page `digital-strategy` qui y figure, celle de la consultation, mesure **3 883**. Le chiffre est juste pour une page que la note ne cite pas, et faux pour celle qu'elle cite, d'un facteur **4,7**.

**🟡 La même racine produit le signal de la passe A, et une attribution de date sans page.** A relève **trois attributions au site nu** — `ai-act-service-desk.ec.europa.eu`, `artificialintelligenceact.eu`, `digital-strategy.ec.europa.eu` —, non bloquantes puisqu'une page de chaque site est listée, mais c'est le même défaut vu par l'autre bout : la ligne « Sources consultées ce jour » nomme des hôtes et leur accole des tailles, au lieu de nommer les pages mesurées. Dans le même mouvement, la note écrit « Les dernières entrées datées couvrent au mieux le 22 décembre 2026 (IAPP) et **le 17 décembre 2026 (Commission)** » : **aucune page de la Commission lue ce jour ne porte cette date** — ni la consultation, qui s'arrête au 02/12, ni la page de politique non listée, qui s'arrête au 11/12. La seule occurrence de `2026-12-17` mesurée aujourd'hui est **dans le brut du fil IAPP**, c'est-à-dire une entrée IAPP et non une publication de la Commission. ⛔ **Cela ne change pas le verdict** : 11/12 comme 17/12 sont hors fenêtre, la semaine creuse tient. C'est l'attribution qui est fausse, pas la conclusion.

**🟢 L'étape 5 bis REFUSE, et son refus est entièrement imputable à une page illisible — mesuré six fois, sur deux formes d'adresse.** `controle_ai_act.py` sort en **exit 1** : « CITATION COURTE ABSENTE DES PAGES DE LA NOTE : "en tout état de cause" », en nommant lui-même les deux pages non lues — le dossier de l'Assemblée nationale (**70 car. utiles pour 562 octets bruts**, façade) et la version consolidée EUR-Lex (**0 octet**). La note **déclare** sa vérification du 25 décembre sur cette version consolidée, ce qui est la forme prescrite. 🔴 **Et cela répond par la négative à la consigne ② de la fiche du 25/12** : « lire EUR-Lex en espaçant les requêtes », fondée sur une mesure unique selon laquelle le 202 à corps vide se relâche en 90 s. Essayé ce jour, seul, sans rien en parallèle : **HTTP 202 après 3 essais**, puis **100 secondes d'attente et 3 essais de plus**, puis la forme `/TXT/HTML/` — **six tentatives, deux formes, ~3 minutes, 202 partout**. Le relâchement en 90 s ne tient pas aujourd'hui, et c'est la même URL que le 25/12 avait lue à 174 346 caractères. **Une limitation de débit mesurée une fois n'est pas une règle de conduite.**

**🟢 Le créneau passe de 105 % à 63 % du plafond, avec zéro délégation — et il y a trois causes pour une seule mesure.** Les quatre créneaux précédents sont à **100 · 101 · 104 · 105 %**, les deux derniers morts sur `rapid_refill_breaker` ; celui-ci rend **4,3957 $ / 7,00 $ = 63 %**, `terminal_reason=completed`, et sa trace donne **2 compactions · 48 appels d'outil (Bash×46, Edit×1, Write×1) · ZÉRO `Agent`**. C'est le premier créneau ai-act postérieur à l'interdiction de déléguer du 26/12 et à l'allègement des consignes du 27/12, et il confirme sur un second job ce que le créneau imac du 27/12 avait montré. ⛔ **Mais il ne départage rien** : l'interdiction de déléguer, l'allègement des consignes **et la semaine creuse** agissent ensemble, et une semaine sans actualité demande structurellement moins de travail. Le « 1 tours · 4 255 ms » du JSON final est **per-segment** — `run_job.sh` l'avertit désormais de lui-même — et ne mesure pas ce run. ⚠️ **Et la consigne du 27/12 a été HONORÉE sans que le log en garde rien** : le run a bien écrit `🔗 Liens : 7 testés · 6 retenus · 1 écarté (codes : 1 × 403 — conseil.europa.eu)` et `👤 Noms propres : 0 interrogés · 0 non retrouvés · 0 page(s) non lue(s)` — dans son **avant-dernier** message. Une notification de tâche de fond (`task-id buv12bxto`) est arrivée après son récapitulatif et a forcé un dixième message d'une phrase, « Push confirmé (exit 0). Rien à faire — le job est terminé. », qui est devenu le `result` du JSON et donc la seule chose que `run_job.sh` recopie. **Le garde `compteurs_au_log.py` est vert, la consigne est suivie, et le log est vide quand même** : il n'exige que le littéral du prompt, jamais l'arrivée des compteurs. ㊳ bis le dit indépendamment — « le récapitulatif de son run ne dit pas combien d'URL ont été testées ni écartées ».

**🟡 Les quatre consignes de la fiche du 25/12 sont toutes ouvertes, et c'est la conséquence assumée d'un CR allégé.** ① Le **PDF du projet d'addendum n'est toujours pas ouvert** et aucun addendum n'est publié ; seule l'échéance est reconduite. ② EUR-Lex : **tenté et échoué**, ci-dessus. ③ Le numéro et les dates de la **directive responsabilité du fait des produits** sont absents de l'édition — piste ouverte depuis le 11/12. ④ Le **texte adopté du DDADUE** (n° 63 du Sénat, ou le texte de commission n° 348) n'a pas été cherché : la note répète « en commission depuis le 23 avril 2026, aucune date de passage en séance publique n'est annoncée », ce que le dossier disait déjà. Quatre consignes, zéro faite, deux semaines d'ouverture pour les deux plus anciennes.

## Verdict des contrôles

| Contrôle | Verdict | Exit |
|---|---|---|
| `controle_attributions.py` | **0 bloquant** · 2 citations françaises **À RELIRE** · A : 3 attributions au **site nu** (non bloquant) · 1 page **non lue** (EUR-Lex, 0 octet) · D : 1 valeur **OK**, 4 écartées par ㊲ (instrumentation) | **0** |
| `controle_ai_act.py` (5 bis) | **NOTE REFUSÉE** — « en tout état de cause » absente des pages ; le refus **nomme** les deux pages non lues (Assemblée nationale 70 car., EUR-Lex 0 octet) et la note **déclare** sa vérification du 25/12 | **1** |
| `controle_decompte.py` | **LISTE NON RECONNUE** — aucune rubrique « Sources » à symboles. Attendu : un CR allégé n'en porte pas | **2** |
| `controle_noms_propres.py` | aucun nom propre interrogeable (0 écarté aux bornes) | **0** |
| `controle_edition_precedente.py` | **OK sur les trois axes** · ①bis profondeur 4, 0 signalement · ② 25 citations de la fiche N-1, 12 voisines d'un mot de faute, **2 A RELIRE** sur des fragments génériques du règlement | **0** |
| `controle_livrable_du_job.py` (㊳ · ㊳ bis · ㊳ ter) | run **réussi** · ⚠ **aucun décompte de liens au log** · ⚠ **rang 5/5 de rendement**, 1,048 $ / 1 000 car. contre une médiane de 0,257 | **0** |
| `controle_integrite_livrables.py` | **844 suivis · 0 divergence · 0 bloquante** | **0** |

⚠️ **Les deux A RELIRE de l'axe ② sont des faux positifs vérifiés** : « à l'exception de l'article » et « à être utilisés par des autorités » sont des fragments du règlement lui-même, voisins d'un mot de faute dans la fiche N-1 sans être la formulation fautive — exactement la borne que le motif annonce non bloquante.

⚠️ **Le rang 5/5 de ㊳ ter est arithmétiquement juste et sa cause est connue** : 4,3957 $ pour **4 196 caractères** produits. Un CR allégé est court par construction, donc son rendement est mauvais par construction. Ce que le chiffre dit réellement, et qui mérite d'être retenu : **établir une absence a coûté 63 % d'un plafond de 7,00 $**.

## Mesures du run

| | |
|---|---|
| Créneau | **vendredi 1er janvier 2027, 09:03:00 → 09:15:22** (12 min 22 s), tentative **1/3** |
| Coût | **4,3957 $ / 7,00 $ = 63 %** · `is_error=False` · `stop_reason=end_turn` · `terminal_reason=completed` |
| Trajectoire du plafond | 04/12 **100 %** · 11/12 **101 %** · 18/12 **104 %** · 25/12 **105 %** · **01/01 63 %** (les deux derniers sur `rapid_refill_breaker`) |
| Travail réel | **2 compactions · 48 appels d'outil** (Bash×46, Edit×1, Write×1) · 90 752 o de résultats, plus gros 14 471 o |
| Délégation | **ZÉRO `Agent`** — interdiction du 26/12 tenue, second job à le confirmer après imac |
| JSON final | « 1 tours · 4 255 ms » — **per-segment**, ne mesure pas ce run |
| Poids du contexte | consigne **61 564 o** (prompt injecté 63 668 o) · instructions auto-chargées **314 427 o** · cache-read 133 054 |
| Livrable | **13 413 octets · 4 196 caractères · 9 URL · 9 liens** |
| Publication | `6b2a0d9` — *veille(ai-act ㉝): CR ALLÉGÉ 🟢 — semaine creuse du 25/12 au 01/01*, poussé par le run |
| Compteurs | écrits par le run (**7 testés · 6 retenus · 1 écarté — 403 sur conseil.europa.eu**) mais **absents du log**, un message de fin les ayant chassés du `result` |

### Requêtes passées

- **Page de la consultation** (`digital-strategy.ec.europa.eu/en/consultations/consultation-draft-guidelines-…-intimate`, aspirée **deux fois, seule, espacée** → HTTP 200 · **3 883 car. utiles** les deux fois) : `Closing: 08 January 2027 22:00 (CET)` → **④ ABSENT** · `08 January 2027` → **①** · `Opening: 02 December 2026 Closing: 08 January 2027` → **①** · `The consultation is open until 8 January 2027 22:00 (CET).` → **①**
- **Frise de référence** (`artificialintelligenceact.eu/implementation-timeline/`, aspirée **deux fois, seule** → HTTP 200 · **17 118 car. utiles** les deux fois, contre **16 517** annoncés) : `2 August 2027` · `2 September 2027` · `2 December 2027` · `2 August 2028` · `2 August 2030` · `regulatory sandbox` · `post-market monitoring` → **les sept au degré ①**
- **Page de politique** (`digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai`, **non listée par l'édition**, sondée seule → HTTP 200 · **18 170 car. utiles**, soit le chiffre annoncé pour le site nu) : dates relevées 05/11 · 16/11 · 23/11 · 02/12 · 04/12 · **11/12** · « Last update 27 November 2026 » · `17 December 2026` → **0 occurrence**
- **Fil IAPP** (`iapp.org/news/`) : **0 date dans les 4 355 car. utiles**, **99 dates ISO dans les 684 490 octets bruts**, la plus récente `2026-12-22`, **aucune postérieure**
- **EUR-Lex consolidé** (`legal-content/FR/TXT/?uri=CELEX:02024R1689-20260727`) : **HTTP 202 · 3 essais**, puis après 100 s **3 essais de plus**, puis la forme `/TXT/HTML/` **3 essais** → **NON LUE**, six tentatives sur deux formes
- **Concordance des tailles annoncées** : `2 958` · `4 355` · `25 992` · `8 009` → **identiques au caractère** à ma sonde ; `16 517` → **17 118** mesurés ; `18 170` → **3 883** mesurés sur la page listée, **18 170** sur la page non listée
- **Provenance des deux chiffres repris** : `16 517` présent dans les fiches du **04/12 et du 11/12** · `17 118` et `3 883` et `18 170` tous trois présents dans l'édition du **25/12**, où `18 170` est explicitement attribué à « digital-strategy.ec.europa.eu — cadre réglementaire de l'IA (page de politique) »

### Ce que STANDARD n'a pas interrogé

- **Le PDF du projet d'addendum** n'a pas été ouvert — troisième édition consécutive, et c'est le document central de l'échéance du 8 janvier.
- **La version consolidée du règlement** est restée illisible : ni l'article 111(2) ni « en tout état de cause » n'ont pu être revérifiés ce jour. La note s'appuie sur sa déclaration du 25/12, ce qui est régulier mais non recoupé.
- **Le dossier de l'Assemblée nationale** rend **70 caractères utiles** : il est une façade pour notre pile, donc rien n'en a été tiré ni vérifié.
- **`conseil.europa.eu`** répond **HTTP 403** à l'automate — la position du Conseil reste hors de portée, comme depuis le 27/11.
- **Les cinq articles cités** (96(1)(g), 57(1), 111(3), 72(3), 113(c)) ont été confrontés à la **frise**, pas au **texte** du règlement : leurs dates sont au degré ①, leur contenu normatif ne l'est pas.
- **L'échéance du 15 janvier 2027 (modèle FRIA)** reste « non corroborée » par déclaration héritée du 04/12 ; l'index des consultations n'a pas été rouvert ce jour pour le confirmer.
- **Aucune correction n'a été apportée au `.docx`** : l'ordre portait sur la fiche. Les quatre défauts ci-dessus sont mesurés et le document les porte toujours.

## Notes liées

- **⬅️ Précédente** · [[2026-12-25_veille_ai-act.fiche]]
  **ses quatre consignes sont toutes ouvertes, et la deuxième est désormais réfutée.** ① le PDF de l'addendum n'est pas ouvert, ③ la directive responsabilité n'est pas traitée, ④ le texte adopté du DDADUE n'est pas cherché. ② est **tentée et démentie** : « lire EUR-Lex en espaçant les requêtes » reposait sur une mesure unique du relâchement en 90 s ; six tentatives sur deux formes d'adresse rendent **202 partout** aujourd'hui, sur l'URL même que cette édition avait lue à 174 346 caractères. ⚠️ **Et c'est elle qui citait juste** : elle donnait les deux formes de la page de la consultation séparément, « Opening: … Closing: 08 January 2027 » et « The consultation is open until 8 January 2027 22:00 (CET). » — la fusion des deux en une seule citation est née dans l'édition du 1er janvier, pas héritée d'elle. 🟢 En revanche son chiffre de `18 170` était **correctement attribué** à la page de politique, nommée comme telle ; c'est l'édition suivante qui l'a reporté sur un site nu.
- **➡️ Suivante** · édition du **vendredi 8 janvier 2027 à 9h03**
  **cinq points, et le premier se joue le jour même.** ① **La consultation se referme le 8 janvier 2027 à 22 h 00 CET**, soit pendant le créneau : relever son état avant et, si l'addendum paraît, le traiter comme l'événement de l'édition. **Ouvrir enfin le PDF du projet** — trois éditions l'ont annoncé sans le faire. ② **Citer les pages, pas les hôtes** : la ligne « Sources consultées » doit nommer l'adresse mesurée et lui accoler **sa** taille, sinon un chiffre juste pour une page non listée passe pour la mesure d'une autre. ③ **Remesurer les tailles au lieu de les reconduire** : deux des six annoncées le 1er janvier étaient des reprises, dont une d'une valeur périmée depuis le 18/12. ④ **Ne composer aucune citation** : quand une page écrit une chose à deux endroits, citer les deux séparément, comme le faisait l'édition du 25/12. ⑤ **EUR-Lex** : si le 202 persiste, le dire comme un fait mesuré et ne plus annoncer une lecture à venir — la forme `/TXT/HTML/` échoue aussi.
- **🔗 Pont** · [[2026-11-27_veille_ai-act.fiche]]
  **c'est l'autre édition courte de la série, et elle montre ce qu'un CR allégé peut porter quand même.** Celle-là tenait en 15 814 octets et rendait six corrections demandées par sa N-1, liens pointés sur les pages lues compris. Celle du 1er janvier reconduit les quatre consignes de sa N-1 sans en traiter aucune, et rapporte ses tailles au site nu. ⚠️ **La différence n'est pas la longueur** : une semaine creuse justifie un document court, elle ne justifie pas de renoncer aux consignes reçues ni de recopier des mesures.
- **🔗 Pont** · [[2026-12-11_veille_ai-act.fiche]]
  **c'est elle qui a établi l'échéance du 8 janvier 2027, et c'est sa valeur de `16 517` qui est revenue.** Elle avait sourcé la consultation au degré ① en ouvrant le fil des consultations de la Commission ; l'édition du 1er janvier en reprend la date et la cite de travers. Et le `16 517` qu'elle publiait pour `artificialintelligenceact.eu` — remplacé par `17 118` dès le 18/12 — reparaît ici comme une mesure du jour. **Une valeur périmée qui revient deux éditions plus tard est exactement la classe qu'`edition_profondeur.py` garde sur les jetons de correction, et les tailles annoncées n'y entrent pas.**
- **🗂️ Dossier** · [[AI-Act_dossier.fiche]]
  **quatre faits à verser, tous mesurés ce jour.** ① **`iapp.org/news/` se date dans son brut, jamais dans son utile** : 0 date sur 4 355 caractères utiles, 99 dates ISO sur 684 490 octets bruts — pour dater ce fil il faut lire le `.brut`, et `lire_page.py --items` est fait pour cela. ② **`digital-strategy.ec.europa.eu` a deux pages aux tailles très différentes** : la page de politique `/en/policies/regulatory-framework-ai` rend **18 170** car. utiles, la page de la consultation **3 883** — un chiffre accolé au site nu ne désigne donc rien. ③ **Le 202 d'EUR-Lex ne se relâche pas toujours en 90 s** : six tentatives, deux formes d'adresse, ~3 minutes, 202 partout, là où le 25/12 lisait 174 346 caractères sur la même URL. ④ **La page de la consultation écrit l'échéance deux fois et différemment** : « Opening: 02 December 2026 Closing: 08 January 2027 » dans son encadré, « The consultation is open until 8 January 2027 22:00 (CET). » dans une phrase — l'heure n'est jamais dans l'encadré.
