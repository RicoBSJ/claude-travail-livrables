---
type: fiche-document
source: 2026-12-15_lecon-neuropsychologie_06_langage-et-communication.docx
date_creation: 2026-12-15
date_lecon: 2026-12-15
parcours: neuropsychologie
numero: 6
statut: lecon-publiee-le-16-12-2026
publication: "non — le run a RÉUSSI (exit 0) et la leçon passe tous les contrôles, mais le push a été refusé TROIS fois par le hook : ㊳ refuse trois AUTRES documents emportés par la liste blanche de l'auto-push. Le commit 549dce3 est local, 1 commit en avance sur origin/main. **Mise à jour du 22/12/2026.** Le bouchon a été levé le 16/12/2026 par le commit 4f96de5, qui corrige les quatre documents refusés : 549dce3 est depuis ancêtre d'origin/main, donc cette leçon EST publiée. Le statut a été amendé le même jour."
tags:
  - parcours/neuropsychologie
  - neuropsychologie/langage-et-communication
  - neuropsychologie/aphasie-dysarthrie-pragmatique
  - neuropsychologie/lire-un-bilan
  - theme/critere-de-promotion-joue-trois-lecons-en-retard
  - theme/le-motif-3-accuse-la-consigne-qu-il-garde
  - theme/trois-motifs-sur-cinq-aveugles-par-une-liste-en-dur
  - theme/le-controle-5-bis-plante-sur-un-pdf
  - theme/token-test-23-sur-36-publie-sans-que-rien-ne-le-voie
  - theme/wernicke-1874-absent-des-cinq-pages
  - theme/push-refuse-par-trois-documents-etrangers
  - theme/quatrieme-creneau-de-suite-au-dessus-de-96-pour-cent
---

# 2026-12-15_lecon-neuropsychologie_06_langage-et-communication

Document source : [[2026-12-15_lecon-neuropsychologie_06_langage-et-communication.docx]]

## Résumé

**Le run a réussi, la leçon passe tout, et elle n'est pourtant pas publiée — à cause de trois documents qui ne sont pas elle.** `exit 0`, `subtype=success`, 4 tours, 420 103 ms, **3,9473 $ pour 4,00 $, soit 99 %**. Puis `pre-push : ✗ PUSH REFUSÉ`, **trois fois de suite**, et `[git] ⚠️ push tentative 1/2/3 échouée`. La cause est le **hook**, pas le transport : ㊳ refuse **`2026-12-08_lecon-neuropsychologie_05`**, **`2026-12-04_veille_ai-act`** et **`2026-12-07_veille_has-actualite`**, trois livrables issus de runs morts sur leur plafond et que la liste blanche de l'auto-push (`livrables/lecons` + `sources/veille`) a emportés dans le même commit. Mesuré : `549dce3` est **local**, `origin/main` est resté à `6e4011a`, **1 commit en avance**. ⛔ **Et les deux causes du quatrième état du 06/11 demandent des gestes OPPOSÉS** : ici c'est `hook`, donc **relancer le job ne sert à rien** — il faut corriger les documents.

**Sur le fond, la leçon est propre, et c'est mesuré passe par passe.** `controle_attributions.py` rend **`VERDICT : 0 problème(s) bloquant(s)`** sur ses dix passes, **0 valeur à relire en D**, et ses **cinq pages sont LUES**, toutes très au-dessus du plancher de 3 000 caractères — Wikipedia Aphasie **50 425 car.**, SOS Handicap **26 537**, Wikipedia Troubles du langage **23 483**, MSD **14 162**, Handiconnect **12 405**. L'intégrité mesurée à la main concorde **exactement** avec le récapitulatif que le run a écrit lui-même : **102 ¶ porteurs · 5 hyperliens · 3 tableaux · marge 97** (plancher 10), **0** occurrence de `run: new TextRun`. Et les quatre structures cérébrales nommées sont **① LITTÉRAL** sur une page liée — `Broca`, `Wernicke`, `pariétal`, `sous-cortical` —, ce qui lève le point ③ que la fiche de la n°05 avait posé.

**Le contrôle d'étape 5 bis relève un motif, et c'est un vrai défaut.** Rejoué verbatim, extrait du prompt et exécuté sous `env -i` : `ℹ 5 page(s) liée(s) · 5 LUE(S) · 0 NON LUE(S)` puis **`⚠ 1 motif : ⑤ ressource listée jamais nommée dans le corps : « 5. SOS Handicap — Neuropsychologue et troubles cognitifs en … »`**. Vérifié : la cinquième ressource n'est citée **nulle part** dans le corps — c'est la règle B4, et le motif a raison.

**🔴 ET LE CRITÈRE DE PROMOTION, ÉCHU DEPUIS LA LEÇON N°3, A ÉTÉ JOUÉ AUJOURD'HUI — TROIS LEÇONS EN RETARD.** Le prompt le prescrit en toutes lettres : *« à appliquer après la leçon n°3 : relancer les cinq motifs sur les trois leçons produites, compter les faux positifs, et ne passer en bloquant que les motifs à zéro faux positif »*. Le run du jour le **dit lui-même** dans une note structurelle et propose de le faire. Joué sur les six leçons, une à la fois, espacées de douze secondes :

| Motif | 01 | 02 | 03 | 04 | 05 | 06 | Faux positifs | Promouvable ? |
|---|---|---|---|---|---|---|---|---|
| ① source mesurée muette donnée pour lue | — | **plantage** | — | — | — | — | 0 | par la lettre, oui |
| ② chiffre de test absent des pages liées | — | **plantage** | — | — | — | — | 0 | par la lettre, oui — **mais aveugle** |
| ③ les trois interdits de périmètre | **1 FP** | **plantage** | — | — | — | — | **1** | **NON** |
| ④ fonction attribuée à une structure | — | **plantage** | — | — | — | — | 0 | par la lettre, oui — **mais aveugle** |
| ⑤ ressource listée jamais nommée | — | **plantage** | — | — | — | **1 VRAI** | 0 | **OUI — le seul qui ait une dent** |

⛔ **Et le dénominateur est 5, pas 6 : la leçon n°02 fait PLANTER le contrôle.** `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xb5 in position 11`, dans `subprocess.run(…, capture_output=True, text=True)` — **sans `errors=`**. Cause prouvée et non supposée : la n°02 lie un **PDF de 3 616 392 octets** (`centre-ressource-rehabilitation.org/IMG/pdf/fonctions_cognitives.pdf`, `content_type: application/pdf`), dont les premiers octets sont `%PDF-1.5\r\n%\265` — **`0xb5` à la position 11, exactement l'octet et l'offset de la trace**. 🔴 **Un contrôle qui plante ne peut pas être promu bloquant** : il n'emporterait pas le push sur un verdict mais sur une trace de pile, et un plantage n'imprime aucun motif. **Le correctif est d'un mot** (`errors="replace"`), et il conditionne toute promotion.

**🔴 Et le faux positif du motif ③ est le plus instructif du lot : il accuse la consigne qu'il garde.** La leçon n°01 écrit *« il n'appartient pas au chef de service de **coter** ou d'interpréter le bilan, mais de poser ces questions au psychologue »* — c'est-à-dire la phrase qui **énonce l'interdit**, et le motif la relève comme une infraction à cet interdit. ⛔ **C'est exactement le défaut consigné le 07/11 pour ce parcours**, où le motif ① exigeait « non lisible » quand le prompt faisait écrire « n'est pas lisible » : *un contrôle et la consigne qu'il garde doivent nommer la même chose*. Le motif apparie le verbe `coter` sans regarder s'il est **nié**, et la négation est précisément la forme sous laquelle un interdit s'écrit.

**🔴 Trois des cinq motifs sont aveugles, et pour une seule et même cause : une liste en dur.** ② itère sur un tuple `TESTS` de **quinze entrées** où **« Token Test » ne figure pas** — la leçon publie pourtant `Token Test : 23/36` dans son extrait de bilan. ③ apparie un vocabulaire **fermé** (`cotation|coter|passation|administrer le test|barème|étalonnage|note brute|note standard`) : **un score nu de la forme `NomDuTest : N/M` passe**, puisqu'aucun de ces mots ne l'accompagne. ③ encore, pour le diagnostic, exige un **verbe** (`présente|souffre|est atteint|serait`) : les **cinq cas nommés de la leçon** sont écrits **par apposition** — *« M. D., 42 ans, AVC il y a 3 ans »*, *« Mme B., 61 ans, Alzheimer débutant »* — et sont donc invisibles. ④ enfin itère sur un tuple `STRUCT` qui **ne contient pas « hémisphère »** (0 occurrence dans tout le script), alors que la leçon attribue la prosodie, l'humour et les nuances émotionnelles à **l'hémisphère droit**. ⛔ **C'est le défaut que ce dépôt a déjà payé quatre fois** — `setup_launchd.sh`, `rattrapage_jobs.sh`, la table dossier → job de ㊳, les catégories du hook : *un motif, jamais une liste* (11/11). **Les deux motifs qui ont tenu, ① et ⑤, sont les deux seuls qui soient STRUCTURELS.**

**⚠️ Et « Token Test : 23/36 » mérite d'être nommé pour ce qu'il est : la lettre de l'interdit du parcours le proscrit.** Le prompt interdit *« aucune procédure ou cotation de test (ces matériels sont réservés aux professionnels habilités et les diffuser les invalide) »* — un score **est** une cotation. L'extrait est déclaré *« fictif à des fins pédagogiques uniquement »*, ce qui borne le risque réel : un score inventé ne diffuse ni les items ni la procédure. **Mais la fiction n'est pas ce qui l'a sauvé** : le motif est muet parce que « Token Test » manque d'un tuple, pas parce qu'il aurait reconnu un cas fictif. **Le contrôle serait tout aussi muet sur un score réel.**

**Deux affirmations ne sont portées par aucune des cinq pages, et aucun contrôle ne peut le dire.** ① **« les travaux fondateurs de Broca (1861) et Wernicke (1874) »** : `Broca` et `1861` sont **① LITTÉRAL** sur Wikipedia Aphasie, `Wernicke` est **①** sur Handiconnect, et **`1874` est ABSENT des cinq pages**. La date est très probablement juste — c'est celle de *Der aphasische Symptomencomplex* — donc le défaut est d'**attribution**, pas de vérité. ② **« prosodie »** : le mot est **absent des cinq pages**, alors que la leçon le définit dans son lexique et lui attribue un siège cérébral. ⛔ La passe D ne les voit pas, les deux chiffres n'étant pas dans un contexte d'attribution, et le motif ④ ne les voit pas non plus, pour la raison du tuple. **Entre « la page le porte » et « la page ne le porte pas », il y a ici un troisième état que rien ne regarde : personne n'a posé la question.**

**Et deux affirmations institutionnelles sont faites sans la moindre adresse.** Le pont professionnel écrit *« Le référentiel HAS 2022 demande que le projet personnalisé tienne compte des modes de communication de la personne »* et *« Dans la nomenclature SERAFIN-PH, les troubles du langage sont codifiés comme des besoins en communication »*. **Aucune des cinq ressources ne porte sur la HAS ni sur SERAFIN-PH**, et la passe A2 — « noms d'autorité sans aucune adresse » — rend **`(aucun)`**. C'est le même angle mort que la veille imac du 13/12, où `9to5Mac` était nommé sans domaine : **une autorité citée sans adresse n'est pas une adresse, donc rien ne la réclame.**

**Trois défauts de langue, dont un qui se trompe de mot dans la leçon consacrée au langage.** ① **« peinesera »** pour « peinera », dans la section Continuité. ② **« Pas une illectronisme ni un manque d'éducation »**, à propos de l'alexie : **double faute** — le genre (`illectronisme` est masculin) et le mot lui-même, l'**illectronisme** désignant l'illettrisme **numérique** quand il s'agit ici de lire des panneaux et des menus ; le terme attendu est **illettrisme**, absent des cinq pages comme du document. ③ **Les exemples de paraphasie se contredisent** : le lexique définit la paraphasie phonémique comme *« 'toit' pour 'toile' »*, deux mots proches par le son — mais la Situation A donne *« 'toit' pour 'tasse' »* et *« 'soleil' pour 'dentifrice' »*, qui ne sont ni proches par le son, ni du même champ sémantique. ⛔ **Aucun contrôle du dépôt ne lit l'orthographe d'un livrable** : `controle_orthographe.py` ne juge que `CLAUDE.md` et `JOBS.md`.

**Le rendement est le pire mesurable du parcours, et le plafond est au bord depuis quatre créneaux.** ㊳ ter rend **0,380 $ / 1 000 car. utiles** (3,9473 $ pour 10 384 car.), **rang 5/5**, médiane des autres **0,327**, avec son alerte. Et la trajectoire du job, relevée sur les **cinq logs survivants** (la purge à 30 jours a emporté celui de la n°01) : **69 · 96 · 111 · 101 · 99 %**, plafond à **4,00 $ inchangé depuis la création du 07/11/2026**. ⛔ **Deux dépassements, puis deux créneaux à moins de 4 % de la marge, et l'avertissement à 96 % du 24/11 est resté sans suite** — c'est la configuration exacte que la règle du 16/10 demande de traiter **avant** le dépassement, et elle a déjà produit ici les deux documents que ㊳ refuse aujourd'hui.

### Avocat du diable

**Le vrai sujet de cette semaine n'est pas la leçon, il est que la liste blanche de l'auto-push est un COLLECTIF.** Un document refusé par ㊳ bloque non seulement son propre push mais **celui de tous les livrables produits après lui**, puisqu'ils partent dans le même commit. C'est la cascade mesurée le 06/11 — *« un bloquant refuse le push du job qui l'a produit, puis celui de tous les jobs suivants »* —, et elle est ici **à trois documents et deux semaines**. Corriger la leçon n°05, la veille ai-act et la veille has-actualite débloquerait quatre livrables d'un coup ; ne rien faire les accumule.

**Et il faut dire ce que vaut ce rapport sur la promotion.** J'ai joué le critère et je le documente, **mais je n'ai promu aucun motif** : modifier l'Étape 5 bis est une modification du prompt, c'est-à-dire un autre ordre. La mesure est donc disponible et **rien n'a changé** — exactement l'état que ce dépôt appelle *« une alerte que personne ne lit »* si elle reste là une semaine de plus. ⚠️ Et la mesure elle-même dit que la promotion **ne peut pas se faire telle quelle** : trois des quatre motifs « promouvables par la lettre » sont aveugles sur la leçon du jour, et les promouvoir bloquants reviendrait à **figer leur cécité dans un garde**.

### Requêtes passées

Toutes hors contexte, par `aspirer.py` puis `chercher.py`, **une page à la fois, espacées de douze secondes** (règle du 12/10). Les cinq pages liées ont été aspirées en entier ; **aucune n'est entrée dans le contexte**.

| Requête | Résultat |
|---|---|
| `Broca` | **① LITTÉRAL** (Wikipedia Aphasie, Handiconnect) |
| `1861` | **① LITTÉRAL** (Wikipedia Aphasie) |
| `Wernicke` | **① LITTÉRAL** (Handiconnect) |
| `1874` | **④ ABSENT des cinq pages** |
| `dysarthrie` · `anomie` · `paraphasie` | **① LITTÉRAL** |
| `prosodie` | **④ ABSENT des cinq pages** |
| `Token Test` | **④ ABSENT** — cohérent avec un extrait fictif |
| `pariétal` · `sous-cortical` | **① LITTÉRAL** |
| `hémisphère gauche` · `hémisphère droit` | **① LITTÉRAL** |
| `illettrisme` | **④ ABSENT des cinq pages** |
| `Baddeley` · `Miyake` · `Wagner` · `Wager` · `cortex cingulaire` | **0 occurrence dans la leçon** — les points ① et ② de la fiche n°05 sont sans objet |

**Contrôles rejoués verbatim sous `env -i`** : Étape 5 bis **extraite du prompt** et jouée sur les **six** leçons (1 plantage) · `controle_attributions.py` (**exit 0**) · `controle_noms_propres.py` (**1 interrogé · 1 non retrouvé · 0 page non lue**) · `controle_livrable_du_job.py` (**exit 0**, ㊳ ter **rang 5/5**, ㊳ bis `5 testés · 5 retenus · 0 écarté`) · intégrité du `.docx` mesurée à la main · `controle_livrable_du_job.py` sur les leçons **n°04** (exit 0, déclarée) et **n°05** (**exit 1**) · `git ls-remote` pour l'état de publication · une sonde `curl` sur le PDF de la n°02 pour prouver la cause du plantage.

### Ce que STANDARD n'a pas interrogé

- **Le corrigé des exercices 1 et 3.** Le document les annonce (`Corrigé proposé`, `Éléments de réponse`) mais l'extraction ne rend aucun texte sous ces titres : ils sont probablement dans des éléments que `extract_docx.py` ne restitue pas. **Je n'ai donc pas pu vérifier si le corrigé de la Situation A qualifie correctement « 'toit' pour 'tasse' »**, qui est le point faible du lexique.
- **La date de 1874 contre une source primaire.** Je l'ai cherchée sur les cinq pages liées et elle n'y est pas ; je n'ai pas cherché ailleurs, parce que la question posée par STANDARD est l'attribution, pas la vérité historique.
- **Les affirmations HAS 2022 et SERAFIN-PH**, qu'aucune page liée ne couvre et que je n'ai pas vérifiées auprès de la HAS ni de la CNSA : les dire « non sourcées » est une mesure, les dire « fausses » n'en serait pas une.
- **Le contenu réel du PDF de la leçon n°02** : je l'ai sondé pour établir qu'il est binaire et pourquoi il fait planter le contrôle, je ne l'ai pas lu.
- **La leçon n°02 elle-même**, dont les cinq motifs n'ont donc **jamais** été joués — ni aujourd'hui, ni le jour de sa production.
- **Le prompt du job au-delà de son Étape 5 bis** : je n'ai pas relu les étapes 1 à 5, donc je ne sais pas si la structure en cinq cas nommés et l'extrait de bilan fictif y sont prescrits ou si le run les a inventés.

## Notes liées

- ⬅️ **Précédente** — [[2026-12-08_lecon-neuropsychologie_05_fonctions-executives]]
  **ses quatre points de vigilance sont gradés : deux sans objet, un respecté, et le quatrième fait aujourd'hui.** ○ **①** *« le modèle de Baddeley a QUATRE composantes »* → **sans objet** : `Baddeley` a **0 occurrence** dans la n°06, qui ne revient pas sur la mémoire de travail. ○ **②** *« ne pas écrire Miyake, Friedman & Wagner »* → **sans objet** : `Miyake`, `Wagner` et `Wager` sont à **0 occurrence**. ✅ **③** *« toute structure cérébrale nommée doit être ① sur une page lue »* → **respecté** : `Broca`, `Wernicke`, `pariétal` et `sous-cortical` sont les quatre structures nommées, et **les quatre sont ① LITTÉRAL** sur une page liée. ⚠️ **Mais le point se déplace d'un cran** : ce qui n'est porté par aucune page n'est plus la **structure**, c'est la **fonction** — la prosodie attribuée à l'hémisphère droit, `prosodie` étant **absent des cinq pages**. 🟢 **④** *« le critère de promotion est échu, le rejouer et dire motif par motif lesquels passent en bloquant »* → **FAIT aujourd'hui**, et son bilan du motif ③ (*« 0 vrai positif, 1 faux, 1 manqué »*) est **confirmé à l'identique** : 1 faux positif (`coter` dans la n°01), 0 vrai, et plusieurs manqués de plus. 📌 Et la marque d'échec posée jusqu'au **11/12** avait expiré : `TOURS_MINI=7` ne s'appliquait pas à ce créneau.
- ➡️ **Suivante** — leçon n°7 du parcours, créneau du **mardi 22/12/2026 à 8h03**. Points de vigilance, par ordre de gravité : ① **le push est bloqué et le restera** — trois documents refusés par ㊳ partent dans le même commit que la n°06 ; sans correction, la n°07 **s'ajoutera au bouchon** au lieu d'être publiée, et ce sera **quatre** livrables en attente ; ② **le plafond est à 99 % pour le quatrième créneau de suite** (69 · 96 · 111 · 101 · 99 %) et n'a pas bougé depuis le 07/11 : la décision appartient au propriétaire, mais la règle du 16/10 veut qu'on relève **avant**, et les deux dépassements ont déjà coûté deux livrables non publiés ; ③ **le contrôle 5 bis plante sur tout `.docx` qui lie un PDF** — un mot (`errors="replace"`) le répare, et sans cela aucun motif ne peut être promu bloquant ; ④ **la leçon n°07 porte sur les praxies et les gnosies**, donc elle nommera des structures (lobe pariétal, gyrus fusiforme, cortex occipital) : **le tuple `STRUCT` ne contient pas « gyrus fusiforme » ni « cortex occipital »**, donc le motif ④ y sera aveugle comme il l'a été ici ; ⑤ **n'écrire aucun score de test, même fictif** — `Token Test : 23/36` est passé parce que le tuple `TESTS` ne le contient pas, pas parce qu'il serait permis ; ⑥ **citer une page pour chaque fonction attribuée**, et pas seulement pour chaque structure : c'est l'écart que la n°06 laisse ouvert sur la prosodie ; ⑦ **relire `peinera` et `illettrisme`** — aucun contrôle du dépôt ne lit l'orthographe d'un livrable.
- 🔗 **Pont** — [[2026-12-13_veille_imac.fiche]]
  **les deux documents de la semaine butent sur le même mur, par les deux bouts opposés.** Là-bas, un run **mort à 103 %** dont l'agent a quand même **poussé** le livrable, trois minutes avant que le harnais sache qu'il avait échoué : ㊳ était **muet au moment du push** et a refusé après coup. Ici, un run **réussi** dont le livrable **ne part pas**, parce que ㊳ refuse trois documents **étrangers** embarqués par la liste blanche. ⛔ **Les deux cas disent la même chose sur ㊳ : il juge un document, et ce qu'il gouverne est un COMMIT.** Dans un sens le grain est trop fin (il laisse passer ce qui n'est pas encore jugé), dans l'autre trop gros (il retient ce qui est irréprochable). ⚠️ Et la comparaison des remèdes est nette : là-bas une déclaration au journal a suffi à lever le refus en une correction ; ici il en faut **trois**, sur trois séries différentes.
- 🗂️ **Dossier** — parcours `neuropsychologie`, **6 leçons sur 12**, clause de fermeture et limite de numérotation présentes
  **trois mesures à verser, et une à ne surtout pas verser.** ✅ **À verser** : ① **le critère de promotion de l'Étape 5 bis est JOUÉ, et son verdict est que la promotion ne peut PAS se faire telle quelle** — ③ a **1 faux positif** (il accuse la consigne qu'il garde), ①②④⑤ sont à zéro faux positif mais **②, ③ et ④ sont aveugles par liste en dur**, et le dénominateur est **5 sur 6** parce que le contrôle **plante** sur la n°02 ; ② **le correctif du plantage tient en un mot** — `errors="replace"` dans le `subprocess.run` du bloc 5 bis — et il conditionne toute promotion ; ③ **le seul motif qui ait mordu sur un vrai défaut en six leçons est ⑤** (ressource listée jamais nommée), et c'est l'un des deux seuls motifs **structurels** du lot. ⛔ **À ne pas verser** : la trajectoire budgétaire comme un simple avertissement — **69 · 96 · 111 · 101 · 99 %** avec un plafond inchangé depuis la création n'est pas une alerte, c'est **deux livrables déjà non publiés** et un troisième qui n'est passé qu'à **0,0527 $** près.
