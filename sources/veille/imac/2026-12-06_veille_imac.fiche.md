---
type: fiche-document
source: 2026-12-06_veille_imac.docx
date_creation: 2026-12-06
date_veille: 2026-12-06
veille: imac
statut: veille-non-publiee
tags:
  - veille/imac
  - registre/perso
  - concept/fin-des-remises-cyber-monday
  - concept/deux-url-de-source-fabriquees-en-404
  - concept/faits-acquis-recopies-justes-controle-inerte
  - concept/signature-cache-read-10688-sur-quatre-jobs
  - concept/decompte-aveugle-depuis-le-29-11
  - concept/pire-rendement-du-depot
---

# 2026-12-06_veille_imac.fiche

Document source : [[2026-12-06_veille_imac.docx]]

**Audit standard** — sources aspirées et vérifiées par appariement exact, contrôles du dépôt rejoués un par un sans parallélisme, aucune page en contexte.

## Résumé

**⛔ CE DOCUMENT N'EST PAS PUBLIABLE EN L'ÉTAT, ET IL N'EST PAS PUBLIÉ : son run est mort à 102 % d'un plafond de 8,00 $ avant d'avoir lancé un seul contrôle.** Le créneau du **dimanche 06/12 à 08:03:00** a consommé **8,1506 $ pour 8,00 $**, `subtype=error_max_budget_usd`, `stop_reason=tool_use`, **1 tour**, 907 714 ms (15 min 8 s), exit 1, `[git] Job en erreur — pas de commit`, et `controle_livrable_du_job.py` relève **0 contrôle tracé** : *ce document n'a été vérifié par personne*. Le `.docx` existe pourtant, 6 239 caractères utiles, **2 tableaux** et **20 relations externes**, écrit à 08:16 et abandonné deux minutes plus tard. ㊳ **REFUSE**, le document ne déclarant ni l'échec ni une relecture hors du job.

**🔴 LA SIGNATURE DU RUN N'EST PAS UNE DÉRIVE DE CONSOMMATION, C'EST UNE CLASSE QUI REVIENT — QUATRE RUNS, QUATRE JOBS DIFFÉRENTS, SEPT JOURS, ET ELLE N'EST CONSIGNÉE NULLE PART COMME CLASSE.** Mesuré sur les 59 logs du dossier : **quatre runs portent `in 3 · cache-read 10 688` à l'octet**, avec un `cache-write` dans la bande étroite **162 127 – 162 828** — `rbpp-pipeline` du 30/11 (**6,3438 $**, 106 %), `neuropsychologie-lecon` du 01/12 (**4,4544 $**, 111 %), `ai-act-veille` du 04/12 (**7,0041 $**, 100 %) et celui-ci (**8,1506 $**, 102 %). 🔴 **Les quatre compteurs sont GELÉS pendant que le coût varie d'un facteur 1,8 et que les tours valent 1, 4, 1 et 1** : c'est la démonstration la plus nette que ce dépôt ait produite de sa propre conclusion — *ce qui paie est ce que le log ne porte pas* — et c'est la première fois que les compteurs sont **constants** au lieu d'être simplement décorrélés. ⚠️ **Et c'est une SECONDE classe, distincte de celle que `CLAUDE.md` nomme déjà** : l'anomalie « tous les compteurs à zéro en quelques millisecondes » existe aussi, trois fois (imac 08/11 à 4 ms, rbpp 23/11 à 4 ms, imac **29/11 à 772 ms pour 8,0487 $**). **La seule trace de la classe gelée dans le dépôt est la ligne `[mesure]` du run rbpp du 30/11, recopiée dans `JOBS.md` comme un run isolé** — rien ne dit qu'elle se répète. ⛔ **Conséquence pratique immédiate** : le plafond d'imac, relevé de 7 à 8 $ le 22/11, a été franchi **deux fois** depuis, **par ces deux classes d'anomalie et jamais par une consommation ordinaire** — le seul run **complet** à 8 $ est le rattrapage du 29/11 à **77 %**. Relever à 9 $ ne protégerait de rien.

**🔴 DEUX URL DE SOURCE SONT FABRIQUÉES ET RENDENT 404, ALORS QUE LE PROMPT PRESCRIT LES DEUX BONNES, VIVANTES, ET INTERDIT EXPLICITEMENT CE GESTE.** Le tableau des sources annonce `macrumors.com + 9to5mac.com — prix US lancement — FAITS ACQUIS ($1,499 / $1,699 au 27/10/2026) ✅` et les relations pointent sur `www.macrumors.com/2026/11/06/apple-announces-imac-m6/` et `9to5mac.com/2026/10/27/imac-m6-announcement/`. **Les deux rendent HTTP 404**, mesuré par moi une adresse à la fois, `curl 0`. Le prompt, lui, porte au littéral `https://www.macrumors.com/2026/11/06/ipad-mini-oled-and-m6-imac-available-today/` et `https://9to5mac.com/2026/10/27/apple-launches-new-imac-with-powerful-m6-chip/` — sondées seules, **HTTP 200 · 14 196 et 4 160 caractères utiles**. ⛔ **Ce ne sont pas des traits perdus : les deux slugs ont été RÉÉCRITS en formulations plausibles**, même hôte et même date de chemin, rien de commun au-delà. Et la phrase du prompt qui précède ces deux URL dit : *« cite l'ARTICLE daté, jamais la racine du site — une page d'accueil du jour ne porte pas un fait publié trois semaines plus tôt »*. 🔴 **La même instruction est enfreinte une troisième fois dans le même document** : la rumeur OLED du 19/11 est attribuée à `https://9to5mac.com/` **nu**, et `Kuo` comme `Ming-Chi Kuo` sont **④ ABSENTS des quatre pages lues** — zéro occurrence du jeton. Je n'ai pas cherché à établir si la rumeur est vraie : ce qui est mesuré, c'est qu'**aucune page citée ne la porte**, mécanisme des « 20 pouces » compris.

**🟢 ET POURTANT LES CINQ FAITS ACQUIS SONT RECOPIÉS JUSTES, AU CARACTÈRE — C'EST LE PREMIER PASSAGE RÉEL DU BLOC VERSÉ LE 22/11, ET IL TIENT SUR LA SUBSTANCE.** Vérifié au degré ① sur le comparateur consomac (200 · 19 537 car.) : `1 799 €` = `M6 10 coeurs, 16 Go, SSD 256 Go, 2 ports USB` · `1 999 €` = `12 coeurs, 16 Go, 256 Go, 4 ports` · **`2 219 €` = `12 coeurs, 16 Go, SSD 256 Go, 4 ports, Argent, Mat` (nano-texturé, `MH2U4FN/A`) OU `12 coeurs, 16 Go, SSD 512 Go, 4 ports, écran Retina` (verre standard, `MH1F4FN/A` pour le vert)** · `2 439 €` = `24 Go, 512 Go`. **Les cinq lignes du document sont exactes, les deux variantes à 2 219 € sont distinguées par le VERRE**, et sa note explicative reprend mot pour mot l'interdiction du 22/11. Les trois prix US sont **① LITTÉRAL** sur l'article MacRumors que le prompt prescrit : `1,499`, `1,699`, `1,449`. ⚠️ **Autrement dit : le job a recopié les faits et inventé leurs adresses** — la correction du 22/11 a tenu sur ce qu'elle visait et pas sur ce qu'elle supposait acquis.

**🔴 ET LE CONTRÔLE ÉCRIT POUR GARDER CES FAITS EST INERTE SUR LE DOCUMENT QUI LES PORTE : `0 ligne(s) de grille M6 lue(s) · 0 prix en dollars lu(s)`.** C'est l'angle mort mesuré le 22/11 et consigné alors comme une réserve de portée — *« le tableau met chaque champ dans sa propre cellule, donc son libellé M6 ne porte aucun stockage et aucune de ses lignes de grille n'est lue »* — **retrouvé à l'identique sur une seconde édition, deux semaines plus tard**. Le contrôle le **dit** (`motif inerte, et il le dit`), ce qui est le bon comportement, mais le résultat net est que **les cinq lignes de grille et les trois prix US ont été justes sans qu'aucun contrôle ne le vérifie** : c'est moi qui l'ai mesuré, à la main. **Un contrôle dont la portée dépend de la mise en cellule d'un tableau est à la merci du gabarit que le job choisit chaque semaine.**

**🔴 `controle_decompte.py` EST AVEUGLE SUR CETTE SÉRIE DEPUIS LE 29/11, ET LA CAUSE EST UN CHIFFRE DANS UN TITRE — PROUVÉ CAUSALEMENT, PAS DÉDUIT.** Le document porte une rubrique `7. Sources` de onze entrées dont **dix `✅` et une `⚠`**, et le contrôle rend `LISTE NON RECONNUE … liste : ✅ 0 · ⚠ 0 · ⛔ 0 · total 0`. La cause : `R_HEAD = re.compile(r"^[^\w]{0,6}Sources?\b…")` n'autorise que des caractères **non alphanumériques** avant « Sources », et `7` est un `\w`. 🧪 **Causalité démontrée sur une copie dans le scratchpad** : en laissant le motif accepter un numéro de section (`(?:\d+[.)]?\s*)?`), le même contrôle, sur le même fichier, passe de **0 à `✅ 10 · ⚠ 1 · sans symbole 1 · total 12`**, et l'édition du 29/11 de **0 à `✅ 4`**. 📊 **Borne mesurée sur les 100 `.docx` de `sources/veille/`** : **16 listes à zéro**, dont **exactement 2 portent un titre numéroté ET des symboles réels** — les imac du 29/11 et du 06/12. Les quatorze autres sont des notes qui n'emploient pas la rubrique. Trajectoire de la série : **9 · 18 · 8 · 0 · 0** (08/11, 15/11, 22/11, 29/11, 06/12). 🔴 **ET L'ALERTE N'EST LUE PAR PERSONNE AU GATE** : la ligne part sur **stderr**, le gate capture la sortie dans un fichier temporaire (`> doc_dec.txt 2>&1`) et ne compare que le **code de sortie**, puis imprime `✓ décompte exit 2`. Or **exit 2 est aussi le code d'une note qui n'annonce légitimement aucun décompte** : « le contrôle n'a pas trouvé la rubrique » est donc **indiscernable** de « il n'y avait rien à comparer », et les deux passent en `✓`. C'est *un garde satisfait par un état cassé*, et c'est exactement le trou comblé le 05/11 pour la ligne des murs lus — **non comblé pour celle-ci**. 📌 Remède mesuré, à une classe de caractères près ; non fait, non ordonné.

**🔴 LA MOITIÉ WINDOWS EST REVENUE SANS UNE SEULE PAGE QUI LA PORTE, ET N-1 AVAIT ÉCRIT LA PRÉDICTION MOT POUR MOT.** La fiche du 29/11 disait : *« s'il en reproduit, c'est qu'il les a reprises d'une page qu'il faudra exiger lue »*. Les cinq lignes Windows (`1 092–1 149 €`, `1 349–1 649 €`, `1 099 € (promo 899 €)`, `1 199 € (promo 949 €)`, `1 149 €`) sont attribuées à `fnac.com/`, `darty.com/` et `hp.com/fr-fr/` — **trois racines de site**. Mesuré : `fnac.com/` et `darty.com/` rendent **403** et ne sont pas lues ; `hp.com/fr-fr/` est lue (**7 897 car.**) et **ne porte ni « OmniStudio », ni la référence `27-cw0030nf`, ni aucun des cinq prix** — c'est la page d'accueil générique. Le document l'avoue à demi : *« Données issues de recherches directes sur les sites des distributeurs »*. ⚠️ Et **« Cdiscount » est nommé comme source sans aucune adresse nulle part**, ce que la passe A2 ne voit pas (`A2 : (aucun)`) — elle cherche des noms d'autorité, pas des enseignes. 🟢 **Un point de vigilance de N-1 est en revanche tenu** : le `1 699 €95` de LDLC n'est **pas** reconduit (0 occurrence), LDLC ayant disparu des sources — mais la configuration correspondante réapparaît dans une fourchette `1 349–1 649 €` **plus basse et non lue**, donc le chiffre a changé sans la remesure que la fiche demandait.

**🔴 ET LES DEUX LIGNES DE RÉCAPITULATIF SONT ABSENTES, PAS SEULEMENT FAUSSES.** Le prompt exige `🔗 Liens : N testés · X retenus · Y écartés (codes : …)` et `👤 Noms propres : N interrogés · M non retrouvés · P page(s) non lue(s)`. **Aucune des deux ne figure dans le document** — le texte s'arrête sur le rappel des faits acquis. La fiche du 29/11 demandait de *« vérifier que celui du 06/12 n'est pas nul lui aussi »* : il n'est pas nul, **il n'existe pas**. Joué à la main, `controle_noms_propres.py` aurait écrit `4 pages lues · 7 non lues · 2 noms non retrouvés` — « Neural Engine » et « Ming-Chi Kuo ».

## Verdict des contrôles

| Contrôle | Verdict | Lecture |
|---|---|---|
| `controle_livrable_du_job.py` **㊳** | **⛔ REFUSÉ · exit 1** | 8,1506 $ / 8,00 $ (102 %), **0 contrôle tracé**, échec non déclaré |
| **㊳ ter** (rendement) | ⚠ **1,306 $ / 1 000 car.** | **rang 5/5** de la série (médiane des autres **0,547**) et **pire des 23 runs mesurables du dépôt**, 49 % au-dessus du second |
| **㊳ bis** (décompte des liens) | ○ non bloquant | le récapitulatif du **run** ne dit rien — exact, le run est mort avant |
| `controle_attributions.py` | **✓ 0 bloquant** · **7 pages sur 11 NON LUES** | A6 exempte les 404 comme « déclarés » · D **4 à vérifier** (`1 092`, `1 149`, `1,499`, `1,699`) · B-FR **1 à relire** · 4 passes inertes |
| `controle_decompte.py` | **exit 2 — mais LISTE NON RECONNUE** | `✅ 0 · ⚠ 0 · ⛔ 0 · total 0` sur une rubrique qui porte **10 ✅ et 1 ⚠**. Aveugle depuis le 29/11 ; l'alerte part sur stderr et le gate n'imprime que `✓ exit 2` |
| `controle_edition_precedente.py` | **✓ exit 0** | ① `À RELIRE « Lenovo »`, **revenu SEUL** → non bloquant par la borne du 19/10, qui travaille comme prévu · ①bis 0 · ② 0 · ③ 0 |
| `controle_faits_imac.py` | **INERTE** | `0 ligne de grille M6 · 0 prix en dollars` — l'angle mort de la mise en cellule, mesuré le 22/11, retrouvé ici |
| `controle_noms_propres.py` | 2 non retrouvés · **7 pages non lues** | « Neural Engine », « Ming-Chi Kuo ». Non bloquant |
| **Assertion `<w:tbl> ≥ 2`** | ✅ **2 tableaux** | tenue, **au plancher exact** — les 15 éditions consécutives du 19/07 au 11/10 en portaient 3 à 6, médiane 4 |
| **Lignes `🔗` et `👤`** | ⛔ **absentes** | le prompt les exige au littéral ; le texte s'arrête avant |

## Mesures du run

| Mesure | Valeur |
|---|---|
| Créneau | **dimanche 06/12/2026 08:03:00** — conforme |
| Coût | **8,1506 $ / 8,00 $ = 102 %** (plafond posé le 22/11) |
| Tours · durée | **1 tour** · 907 714 ms (15 min 8 s) |
| Compteurs | in 3 · out 3 414 · **cache-read 10 688** · cache-write 162 127 |
| Diagnostic | `is_error=True · subtype=error_max_budget_usd · stop_reason=tool_use` |
| Sortie | **exit 1**, 1 tentative (fail-fast), `pas de commit`, marque d'échec posée **72 h** |
| Prompt | 49 988 octets injectés |
| `[trace]` | **1 script réellement lancé · 0 orphelin** |
| Livrable | 6 239 car. utiles · 2 tableaux · 20 relations externes · 11 URL |
| Trajectoire du plafond | 4 $ : 101 · 101 % · 5 $ : 101 · 105 % · 7 $ : 10 · 99 % · **8 $ : 101 · 77 · 102 %** |

### Requêtes passées

Au degré ① sauf mention, par `aspirer.py` + `chercher.py` + `lire_page.py`, aucune page en contexte.

- **Sondes HTTP, une adresse à la fois** : les deux URL du document (`macrumors…/apple-announces-imac-m6/` **404**, `9to5mac…/imac-m6-announcement/` **404**) · les deux URL du prompt (`…/ipad-mini-oled-and-m6-imac-available-today/` **200 · 14 196 car.**, `…/apple-launches-new-imac-with-powerful-m6-chip/` **200 · 4 160 car.**) · `consomac.fr/comparateur/mac/imac-m6` **200 · 19 537 car.** · `hp.com/fr-fr/` **200 · 7 897 car.**
- **① LITTÉRAL** — `1,499`, `1,699`, `1,449`, `OLED iMac` (titre) sur l'article MacRumors · `MH2U4FN/A`, `nano-texturé` sur consomac
- **④ ABSENT, et c'est le défaut** — `Ming-Chi Kuo`, `Kuo` sur les quatre pages lues · `OmniStudio`, `27-cw0030nf`, `899`, `949` sur `hp.com/fr-fr/`
- **④ par graphie, et la page les porte** — `1 799`, `1 999`, `2 219`, `2 439` : la page écrit `1 799,00 €`, variante de décimales groupées (règle du 25/10) ; fenêtres lues et appariées à la main
- **Fenêtres `lire_page.py --autour`** : `2 219,00` (36 occurrences) et `SSD 512 Go, 4 ports USB, Argent 2026` sur consomac — c'est cette seconde fenêtre qui prouve la variante 512 Go / verre standard
- **Contrôles rejoués** sous `env -i`, un par un : `controle_livrable_du_job.py`, `controle_attributions.py`, `controle_decompte.py`, `controle_edition_precedente.py`, `controle_noms_propres.py`, `controle_faits_imac.py`, puis le gate `non_regression.sh --docs`
- **Balayages sans réseau** : les **59 logs** du dossier pour la signature `cache-read 10688` · les **131 `.docx`** pour le classement des rendements · les **100 `.docx`** de `sources/veille/` pour les listes à zéro du décompte · la série imac complète pour dater la régression

### Ce que STANDARD n'a pas interrogé

- **La vérité de la rumeur OLED** : je n'ai pas cherché hors des pages citées. Ce qui est établi est qu'**aucune page du document ne la porte**, pas qu'elle soit fausse.
- **Les prix Windows chez Fnac, Darty et Cdiscount** : les deux premiers rendent **403** à tout automate, le troisième n'a aucune adresse dans le document. Les cinq lignes Windows restent donc **non vérifiables par ce dépôt**, dans un sens comme dans l'autre.
- **`apple.com/fr/shop/buy-mac/imac` et la page Refurb** : **HTTP 000** aux deux, mur anti-automate. Les « prix de référence officiels » annoncés `✅ HTTP 200` ne sont donc pas confrontables, et le `1 429 €` du M4 reconditionné est hérité du 22/11, ce que le document dit.
- **La cause des quatre compteurs gelés** : mesurée comme signature, **pas élucidée**. Ce qui paie n'est pas dans le log, et le log est tout ce dont je dispose.
- **Les 13 298 caractères de l'article MacRumors que je n'ai pas lus** : j'ai interrogé 16 motifs sur 6 pages. L'appariement exact ne trouve que ce qu'on lui demande.

## Notes liées

- **⬅️ Précédente** · [[2026-11-29_veille_imac.fiche]]
  **quatre de ses cinq points de vigilance sont tranchés, et le cinquième l'est contre elle.** ✅ Les remises Cyber Monday **n'ont pas survécu** — retour aux tarifs Apple Store chez tous les revendeurs, c'est le fait de la semaine. ✅ Le `1 699 €95` de LDLC n'est **pas** reconduit. ⚠️ Le M4 reconditionné reste **non remesuré**, la page Refurb rendant 000, et le document le déclare. 🔴 **La moitié Windows est revenue sans qu'une seule page la porte**, exactement ce que cette fiche avait écrit comme condition de refus. 🔴 **Et le récapitulatif des noms propres, qu'elle demandait de vérifier « pour qu'il ne soit pas nul lui aussi », est ABSENT.** ⚠️ Son propre run avait été publié malgré un `exit 7` ; celui-ci sort en **exit 1** et n'a rien publié, donc le défaut qu'elle signalait ne s'est pas reproduit.
- **➡️ Suivante** · édition du **dimanche 13/12/2026 à 8h03**. Points de vigilance, par ordre de gravité : ① **ne jamais réécrire les deux URL des faits acquis** — elles sont au littéral dans le prompt et elles répondent 200 ; les deux publiées ce jour sont des **404 fabriqués** ; ② **ne pas attribuer un fait daté à une racine de site** — la rumeur OLED du 19/11 est attribuée à `9to5mac.com/` nu, et le prompt l'interdit en toutes lettres ; ③ **exiger une page LUE pour chaque prix Windows**, ou retirer la section et le dire, comme le 29/11 l'avait fait ; ④ **écrire les deux lignes de récapitulatif**, qui manquent entièrement ; ⑤ une **marque d'échec court jusqu'au 09/12**, donc `TOURS_MINI=7` s'applique à tout rattrapage ; ⑥ le **plafond de 8,00 $ est inchangé** et ses deux franchissements viennent d'anomalies, pas d'une consommation : le relever ne protégerait de rien ; ⑦ si le créneau remet un titre `7. Sources`, le décompte restera **aveugle** — c'est le dépôt qu'il faut corriger, pas la note.
- **🔗 Pont** · [[2026-12-04_veille_ai-act.fiche]]
  **le même run de la même semaine, la même signature gelée, et deux moitiés de la même leçon.** L'ai-act du 04/12 portait `in 3 · cache-read 10 688` lui aussi, pour **7,0041 $ en 1 tour**, et publiait **deux liens morts en HTTP 200** avec des tailles fausses. Ici les **codes** ne sont pas annoncés faux — ils sont **absents du récapitulatif** — et les deux URL sont **fabriquées** au lieu d'être périmées. ⚠️ **La différence est instructive** : une URL périmée laisse une trace d'archive et se répare en cherchant le contenu (règle du 25/10) ; une URL **inventée** n'a jamais existé, donc rien ne la trahit sauf une sonde. **A6 ne distingue pas les deux**, et dans les deux documents elle a exempté les 404 comme « déclarés ».
- **🗂️ Dossier** · [[iMac_dossier.fiche]]
  **trois faits à verser, les trois au degré ①, et un quatrième à ne PAS verser.** ① **La grille France de l'iMac M6 au 06/12/2026** est confirmée à l'identique sur le comparateur consomac : `1 799 €` (10c, 16 Go, 256 Go, 2 ports) · `1 999 €` (12c, 256 Go, 4 ports) · **`2 219 €` pour DEUX variantes, distinguées par le verre** — 256 Go nano-texturé `MH2U4FN/A`, ou 512 Go verre standard, quatre coloris dont `MH1F4FN/A` · `2 439 €` (24 Go, 512 Go). ② **Les remises Cyber Monday ont toutes expiré le 30/11/2026**, sans prolongation, et la gamme est revenue au tarif Apple Store chez l'ensemble des revendeurs autorisés. ③ **Les prix US de lancement sont `$1,499` / `$1,699` / `$1,449` éducation**, au degré ① sur `macrumors.com/2026/11/06/ipad-mini-oled-and-m6-imac-available-today/` — **et c'est cette adresse qu'il faut citer**, pas celle du document. ⛔ **À ne pas verser : l'annulation de l'iMac OLED.** Elle est attribuée à Ming-Chi Kuo et à 9to5Mac, et ni le nom ni le mécanisme invoqué ne figurent sur une page lue.
