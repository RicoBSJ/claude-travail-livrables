---
type: fiche-document
source: 2026-12-04_veille_ai-act.docx
date_creation: 2026-12-04
date_veille: 2026-12-04
veille: ai-act
statut: veille-non-publiee
tags:
  - veille/ai-act
  - registre/perso
  - concept/ba-bb-entrees-en-vigueur-2-decembre-2026
  - concept/ai-office-premieres-demandes-gpai
  - concept/guide-cnil-has-ia-en-contexte-de-soins
  - concept/deux-liens-morts-publies-en-200
  - concept/plafond-7-dollars-creve-deux-fois-non-consigne
  - concept/n-1-avait-corrige-le-lien-mort
---

# 2026-12-04_veille_ai-act.fiche

Document source : [[2026-12-04_veille_ai-act.docx]]

**Audit standard** — sources aspirées et vérifiées par appariement exact, contrôles du dépôt rejoués un par un sans parallélisme, aucune page en contexte.

## Résumé

**⛔ CE DOCUMENT N'EST PAS PUBLIABLE EN L'ÉTAT, ET IL N'EST PAS PUBLIÉ : il est non suivi par git, parce que son run est mort à 100 % de son plafond avant d'avoir lancé un seul contrôle.** Le créneau du vendredi 04/12 a consommé **7,0041 $ pour 7,00 $**, `subtype=error_max_budget_usd`, `stop_reason=tool_use`, **exit 1**, `[git] Job en erreur — pas de commit`, et `controle_livrable_du_job.py` relève **0 contrôle tracé dans le log** : *ce document n'a été vérifié par personne*. Le `.docx` existe pourtant, écrit à **09:11**, soit douze minutes avant la mort du run à 09:23 — un livrable complet de 7 986 caractères utiles, 4 tableaux et 9 relations externes, abandonné en pleine vérification. C'est la cinquième fois que ce motif se répète sur ce dépôt, et la quatrième sur ce job même.

**🔴 DEUX LIENS MORTS SONT PUBLIÉS COMME VIVANTS, ET C'EST LE SEUL DÉFAUT VRAIMENT GRAVE DE CETTE ÉDITION.** Le tableau des sources annonce `✅ HTTP 200 — 25 942 car. utiles (consultée le 04/12/2026)` pour `cnil.fr/fr/questions-reponses-sur-le-reglement-europeen-sur-lintelligence-artificielle-ia-act` et `⚠ HTTP 200 — 2 764 car. utiles` pour `ai-act-service-desk.ec.europa.eu/en/timeline`. **Les deux rendent HTTP 404**, mesuré par moi, une adresse à la fois, espacées de 8 s, UA aligné et faisceau de certificats — et `curl` sort en **0** avec un corps réel de 70 983 et 27 563 octets, donc ce sont bien des pages d'erreur et non un défaut de transport. La passe A6 les refuse (`㉘ : la page n'existe pas, le document la cite comme vivante`), et c'est l'un des **2 problèmes bloquants** du contrôle d'attributions. ⚠️ **Et un code HTTP ne s'excuse pas par l'agent de navigateur** : la règle portée au dépôt le 02/12 dit qu'une taille brute dépend de la requête, mais la même mesure a montré que **le code, lui, est stable** — 15 hôtes, 30 sondes, 0 code différent. Un 404 ici est un 404.

**🔴 ET L'ADRESSE DE LA CNIL N'EST PAS UN QUASI-MANQUÉ : C'EST UN SLUG PLAUSIBLE QUI N'EXISTE PAS.** La vraie page est `cnil.fr/fr/entree-en-vigueur-du-reglement-europeen-sur-lia-les-premieres-questions-reponses-de-la-cnil`, mesurée à **HTTP 200 · 129 507 octets** — une forme **entièrement différente**, pas un tiret perdu. La règle du 25/10 demande de chercher le **contenu** avant de conclure à une source inventée, et c'est ce que `WebSearch` a fait : le contenu existe, sous une autre adresse. Il en va de même de la frise, dont deux équivalents vivants répondent 200 (`artificialintelligenceact.eu/implementation-timeline/` et la racine `ai-act-service-desk.ec.europa.eu/en`). **Le prompt interdit explicitement de reconstruire une URL de mémoire ; ces deux lignes en sont la démonstration.**

**🔴 ET LE PLUS INSTRUCTIF EST QUE N-1 AVAIT DÉJÀ CORRIGÉ CE LIEN, DANS SON PROPRE CORPS, ET QUE PERSONNE N'A PU VOIR LA RÉGRESSION.** L'édition du 27/11 écrit noir sur blanc, dans son tableau des sources, *« Calendrier officiel de déploiement — AI Act Service Desk /AI-Act-timeline renvoie HTTP 404 (URL périmée) »*, et dans sa ligne de décompte *« AI Act Service Desk /AI-Act-timeline : HTTP 404 (URL obsolète, remplacée par digital-strategy.ec.europa.eu) »* — elle avait donc **abandonné le service-desk pour `digital-strategy.ec.europa.eu/en/policies/eu-ai-act`**, qui marche. Le 04/12 a **repris une URL de service-desk**, aussi morte, et a republié pour elle le chiffre **2 764**, qui figure dans l'édition du **20/11** et nulle part ailleurs de la série : il est **hérité de N-2**, pas mesuré, alors que la ligne annonce « consultée le 04/12/2026 ». ⛔ **Et aucun axe de `controle_edition_precedente.py` ne pouvait l'attraper** : l'axe ① part du **journal des corrections de N-1**, or le 27/11 n'a jamais été corrigé et n'a donc pas de journal ; l'axe ①bis cherche des jetons retirés par une correction, même problème ; l'axe ② lit la fiche de N-1 mais ne retient que les citations de six mots, et une URL n'en est pas une. C'est la classe du 23/11 **d'un cran plus loin** : non pas « un faux jamais corrigé se reconduit », mais **« un correctif que N-1 a fait et écrit dans son corps se défait, et rien ne le voit »**.

**🔴 ET LES TROIS AUTRES TAILLES ANNONCÉES SONT FAUSSES, DONT UNE D'UN FACTEUR CINQ — trois lectures indépendantes et concordantes.** Le communiqué `digital-strategy.ec.europa.eu` est annoncé à **18 218 car. utiles** et mesuré à **3 657 · 3 662 · 3 662** par l'étape 5 bis, le contrôle d'attributions et `aspirer.py` ; `artificialintelligenceact.eu/prohibited-ai-practices/` est annoncé à **16 535** et mesuré à **26 194 · 26 210 · 26 210**. Les trois lectures emploient la même grandeur — le **nombre de caractères utiles**, la seule comparable d'un outil à l'autre selon la règle du 02/12 — et s'accordent à **0,1 % près**. Deux mesures du tableau sont en revanche **justes** : `cnil.fr/fr/intelligence-artificielle` annoncé **7 978** et mesuré **7 978**, à l'unité, et `iapp.org/news` annoncé **4 188** pour **4 180** mesuré, écart normal sur une page d'index. ⚠️ **Il faut dire ce que je ne peux pas exclure** : que ces pages aient servi davantage à 09:11 qu'à 18h. Un facteur cinq sur un communiqué de presse n'est pas une édition plausible, mais c'est un argument, pas une mesure — **ce qui tranche, c'est les deux 404**, parce qu'un code est stable là qu'une taille ne l'est pas.

**🟢 ET IL FAUT DIRE CE QUI MARCHE, PARCE QU'UN GARDE QUI TIENT MÉRITE D'ÊTRE CONSIGNÉ AUTANT QU'UN DÉFAUT : LES DIX LETTRES DE L'ARTICLE 5 §1 SONT JUSTES.** `(a)` manipulation subliminale · `(b)` vulnérabilités · `(c)` notation sociale · `(d)` prédiction des infractions · `(e)` collecte non ciblée d'images faciales · `(f)` émotions au travail et dans l'éducation · `(g)` classification biométrique · `(h)` identification biométrique à distance en temps réel · `(ba)` hypertrucages sexuels non consentis · `(bb)` contenus pédocriminels — **concordance exacte, les dix, avec la table mesurée au degré ① le 21/11/2026** sur `artificialintelligenceact.eu`. C'est la **deuxième** édition à en bénéficier et la première après l'échéance qu'elles décrivent : le bloc versé au prompt par `lettres_article5.py` tient, et le fond de la note — entrée en vigueur de `(ba)` et `(bb)` le 2 décembre 2026, premières demandes d'information de l'AI Office aux fournisseurs GPAI, guide conjoint CNIL + HAS « IA en contexte de soins » du 27 novembre — est juste et correctement attribué : les passes B et B-FR rendent **OK** sur les quatre citations dont la page est lisible.

**🔴 ET LE PLAFOND DE 7,00 $ POSÉ LE 21/11 A ÉTÉ CREVÉ DEUX FOIS, DONT UNE QUI N'EST CONSIGNÉE NULLE PART.** Le créneau du **27/11** a coûté **7,0173 $ pour 7,00 $, soit 100 %**, 75 tours, `tool_use`, exit 1, `pas de commit` — et ce dépassement est à **zéro occurrence dans `CLAUDE.md` comme dans `JOBS.md`**, tandis que la fiche du 27/11, dont le tableau « Mesures du run » ne porte **aucune ligne de coût**, le passe sous silence et qualifie le document d'« exécution manuelle ». Trajectoire complète du job : **61 · 66 · 92 · 101 %** à 5 $, **76 · 97 %** à 6 $, puis **100 · 100 %** à 7 $. Autrement dit *le coût suit le plafond* — mesuré pour la cinquième fois sur ce dépôt — et le relèvement du 21/11, justifié par un avertissement à 97 %, a été **intégralement repris dès le premier run complet**. ⚠️ Et le précédent interdit d'attendre : c'est exactement parce que le **92 % du 06/11** avait été laissé sans suite que le 13/11 a crevé le plafond.

**🟡 ET LA FICHE DE N-1 POSAIT CINQ POINTS DE VIGILANCE POUR CETTE ÉDITION : UN SEUL EST TRAITÉ.** ① vérifier que `(ba)` et `(bb)` sont effectivement entrés en vigueur le 2 décembre → **fait, au degré ①**. ② état des lignes directrices de l'Office de l'IA → **zéro occurrence**. ③ suivi du Digital Omnibus, position du Parlement au T1 2027 → **zéro**. ④ statut du Digital Fairness Act, proposition van Sparrentak → **zéro**. ⑤ FRIA, appel aux déployeurs testeurs **fermé le 4 décembre 2026**, bilan de participation → la note parle du FRIA deux fois, mais seulement de l'échéance du 15 janvier 2027, **jamais de la clôture du jour même**. C'est la troisième démonstration de la règle du 21/11 : **une consigne écrite dans une fiche n'est pas un garde**, et cette fois quatre sur cinq sont tombées.

**🟡 TROIS DÉFAUTS MINEURS, ET UNE DÉCLARATION DU DOCUMENT QUI EST FAUSSE SUR SES TROIS NOMBRES.** ① Le tableau de bord écrit « **2 décembre 2026 ← AUJOURD'HUI** » dans une note titrée « 4 décembre 2026 » et couvrant la fenêtre « 27 novembre – 4 décembre » : deux jours en arrière, et **aucun contrôle du dépôt ne peut le voir**, le motif demanderait de confronter une annotation de tableau à la date du titre. ② La ligne `👤 Noms propres : 5 interrogés · 0 non retrouvés · 0 page(s) non lue(s)` est démentie par le contrôle qu'elle rapporte, qui rend **2 interrogés · 2 non retrouvés · 2 pages sur 6 non lues** — c'est le premier cas mesuré où cette ligne, que ce dépôt sait être une auto-déclaration que rien ne confronte, est effectivement fausse. ③ B-NOM signale `A RELIRE` sur « Il est co-produit par l'autorité de contrôle des données personnelles (CNIL) » — 6 mots pleins sur 10 retrouvés, les absents étant `coproduit`, `qualite`, `sanitaire`, `medicosocial` : l'affirmation est une **synthèse** de la page CNIL plus qu'une reprise, non bloquante.

**⛔ ET LE RISQUE LE PLUS CONCRET EST UNE DATE : CE DOCUMENT NON VÉRIFIÉ SERA PUBLIÉ SAMEDI MATIN SI RIEN N'EST FAIT.** `run_job.sh:477` fait un `git add sources/veille livrables/lecons …` **en bloc**, donc le premier job qui réussit et committe emportera ce `.docx` non suivi avec son propre livrable. Le prochain créneau de la liste blanche est **`muse-veille`, samedi 06/12 à 8h03**, soit dans environ **38 heures** — le job créé aujourd'hui même. C'est la classe du 06/11, mesurée quatre fois : **« ne pas publier » n'est pas un état passivement tenable**, un livrable non suivi dans un dossier de la liste blanche est un livrable en attente de publication par quelqu'un d'autre.

## Verdict des contrôles

| Contrôle | Verdict |
|---|---|
| `controle_livrable_du_job.py` ㊳ | ⛔ **REFUSÉ** — 7,0041 $ / 7,00 $ (100 %), 1 tour, `error_max_budget_usd`, **0 contrôle tracé**, aucune déclaration d'échec dans le document |
| ㊳ ter (rendement) | ⚠️ **rang 6/6 des runs mesurables de la série** — 0,877 $ / 1 000 car. utiles contre une médiane de 0,501 ; *le run le plus récent en est le pire rendement* |
| ㊳ bis (décompte des liens) | ○ le log ne porte **aucun** récapitulatif : le run est mort avant de l'écrire. Correct, et sans rapport avec la cécité au gras `**Liens**` |
| `controle_attributions.py` | ⛔ **2 bloquants** — A6 : `ai-act-service-desk…/en/timeline` et `cnil.fr/…questions-reponses…` en **HTTP 404**, cités comme vivants (㉘). Plus 3 pages non lues, 1 B-FR `NON VERIFIABLE`, 1 B-NOM `A RELIRE`, 1 valeur à relire en D |
| `controle_ai_act.py` (5 bis) | ⛔ **NOTE REFUSÉE** — 5 tailles annoncées fausses : 18 218 vs 3 657 (×2), 25 942 vs 2 937, 16 535 vs 26 194, 2 764 vs 859 |
| `controle_decompte.py` | ✅ **cohérent** — liste ✅ 5 · ⚠ 1 · ⛔ 2 = 8 testés, 6 retenus, 2 écartés ; aucun décompte d'édition annoncé (exit 2, normal pour cette série) |
| `controle_edition_precedente.py` | ✅ **OK sur les trois axes** — 0 rejeu. ⚠️ Et c'est précisément ce vert qui est trompeur : voir la régression du lien mort ci-dessus |
| `controle_noms_propres.py` | ⚠️ 2 non retrouvés, **les deux faux positifs** : « Annexe III » est une référence légale française confrontée à des pages anglaises, « Pertinence ESSMS » est un **titre de section du document**, recollé par l'aplatissement des runs |
| Lettres de l'article 5 §1 | ✅ **les dix sont justes**, concordance exacte avec la table mesurée au degré ① le 21/11 |
| Intégrité du `.docx` | ✅ XML conforme, 4 tableaux, 9 relations externes, 7 986 caractères utiles |

## Mesures du run

| | |
|---|---|
| Créneau | vendredi 04/12/2026, 09:03:00 → **09:23:48** |
| Coût | **7,0041 $ / 7,00 $ — 100 % du plafond**, `subtype=error_max_budget_usd` |
| Compteurs | **1 tour** · 1 231 406 ms (20 min 31 s) · in 3 · out 2 951 · cache-read 10 688 · cache-write 162 828 |
| Fin | `stop_reason=tool_use` · **exit 1**, 1 tentative · `[git] Job en erreur — pas de commit` |
| Prompt | 55 789 octets |
| Livrable | 14 241 octets, écrit à **09:11**, **non suivi par git** |
| Marque d'échec | posée, valable 72 h — `TOURS_MINI=7` s'appliquera jusqu'au 07/12 09:23, donc **pas** au créneau du 11/12 |
| Trajectoire du plafond | **61 · 66 · 92 · 101 %** (à 5 $) · **76 · 97 %** (à 6 $) · **100 · 100 %** (à 7 $) |
| Dépassement non consigné | **27/11 : 7,0173 $ / 7,00 $, 100 %, 75 tours** — 0 occurrence dans `CLAUDE.md` et `JOBS.md` |

⚠️ **Les compteurs du `[mesure]` ne disent rien d'utile sur ce run, une fois de plus** : « 1 tour » et un cache-read de 10 688 sont incompatibles avec un document de 14 241 octets portant 4 tableaux et 8 URL testées, écrit huit minutes après le démarrage. Ce qui a été facturé n'est pas dans le log — même conclusion que serafin le 11/11, imac le 15/11 et ai-act le 21/11.

### Requêtes passées

Toutes hors contexte, par `aspirer.py` + `chercher.py` + `lire_page.py --autour`, et **séquentiellement** : un verdict réseau ne vaut que rejoué seul.

- **Sondes HTTP, une par une, espacées de 8 s**, UA aligné (len 111) et `--cacert` : `ai-act-service-desk.ec.europa.eu/en/timeline` → **404** · `cnil.fr/fr/questions-reponses-sur-le-reglement-europeen-sur-lintelligence-artificielle-ia-act` → **404** · `cnil.fr/fr/entree-en-vigueur-du-reglement-europeen-sur-lia-les-premieres-questions-reponses-de-la-cnil` → **200, 129 507 o** · `artificialintelligenceact.eu/implementation-timeline/` → **200** · `ai-act-service-desk.ec.europa.eu/en` → **200**.
- **Tailles utiles par `aspirer.py`** : `digital-strategy…/eu-ban-ai-nudification-apps-starts-apply` → **3 662** · `artificialintelligenceact.eu/prohibited-ai-practices/` → **26 210**.
- **Balayage des 24 éditions de la série** sur les cinq chiffres annoncés : `2 764` présent dans l'édition du **20/11** et nulle part ailleurs ; `18 218`, `16 535`, `25 942` et `4 188` **propres au 04/12**.
- **Continuité avec N-1 et sa fiche** : six motifs cherchés dans le corps du 04/12 — `lignes directrices` 0, `Digital Omnibus` 0, `Digital Fairness` 0, `van Sparrentak` 0, `FRIA` 2, `déployeurs` 0.
- **Lettres de l'article 5** : les dix extraites du texte et confrontées une à une à la table du 21/11.
- **Portée du faux positif de ㊳ ter** : les **341** `.docx` du dépôt parcourus, classés par présence d'un marqueur, d'un journal en prose daté, ou de la phrase « Aucune correction ».
- `WebSearch` : « CNIL questions réponses règlement européen intelligence artificielle AI Act », pour chercher le **contenu** avant de conclure à une source inventée.

### Ce que STANDARD n'a pas interrogé

- **Si les pages servaient davantage à 09:11 qu'en fin de journée.** Les trois lectures concordantes sont toutes du soir. Le trancher demanderait un instantané d'archive daté du 4 décembre au matin, et **l'Internet Archive est un second tiers vivant** : la règle du 28/11 interdit d'en faire dépendre un verdict. Les deux 404 suffisent à conclure sans lui.
- **Le fond des deux faits non vérifiables.** La citation traduite « l'interdiction UE des applications d'IA de nudification commence à s'appliquer » sort en `NON VERIFIABLE` : elle est prêtée à quatre hôtes dont trois non lus, et c'est une **traduction française d'un titre anglais** présentée entre guillemets — forme que B-FR ne peut pas prouver au degré ①. Le titre anglais, lui, est apparié.
- **Les quatre points de vigilance de N-1 restés sans réponse** (lignes directrices de l'Office de l'IA, Digital Omnibus, Digital Fairness Act, clôture FRIA du 4 décembre). Je constate leur absence, je n'ai pas fait la veille à la place du job.
- **Le dossier thématique.** Ni `AI-Act_dossier.fiche` ni les éditions antérieures au 20/11 n'ont été relus ; le balayage de série n'a porté que sur les cinq chiffres annoncés.
- **La cause réelle du coût.** Les compteurs du log sont incohérents avec le livrable produit, et ce qui paie — appels d'outils et de recherche — n'y est pas mesurable. Je dis que les compteurs ne l'expliquent pas ; je ne dis pas ce qui l'explique.

## Notes liées

- **⬅️ Précédente** · [[2026-11-27_veille_ai-act.fiche]]
  **elle avait corrigé le lien mort, et le 04/12 l'a défait.** Son corps écrit *« AI Act Service Desk /AI-Act-timeline renvoie HTTP 404 (URL périmée) »* et bascule sur `digital-strategy.ec.europa.eu/en/policies/eu-ai-act` ; le 04/12 revient à une URL de service-desk, aussi morte. ⚠️ Et sa propre table « Mesures du run » **ne porte aucune ligne de coût**, alors que son créneau automatique a crevé le plafond à **100 % (7,0173 $)** : c'est cette omission qui a laissé le dépassement invisible une semaine.
- **➡️ Suivante** · édition du **vendredi 11/12/2026**. Points de vigilance, par ordre de gravité : ① **republier les deux URL mortes est le défaut à ne pas refaire** — la page CNIL vit sous `entree-en-vigueur-du-reglement-europeen-sur-lia-les-premieres-questions-reponses-de-la-cnil`, la frise sous `artificialintelligenceact.eu/implementation-timeline/` ou la page de politique retenue par le 27/11 ; ② **ne jamais réécrire une taille héritée comme « consultée le JJ/MM »** — le `2 764` vient du 20/11 ; ③ reprendre les quatre points tombés (lignes directrices de l'Office de l'IA, Digital Omnibus, Digital Fairness Act, bilan de la clôture FRIA du 04/12) ; ④ lignes directrices de l'Office de l'IA sur les interdictions `(ba)`/`(bb)`, parues ou non après le 2 décembre ; ⑤ premières réactions à l'application effective des deux interdictions.
- **🔗 Pont** · [[2026-11-20_veille_ai-act.fiche]]
  **c'est de cette édition que vient le chiffre `2 764`**, et son contexte y est « JS, contenu lisible » — une page rendue en JavaScript, donc déjà un cas douteux. Deux semaines plus tard, l'URL est morte et le chiffre survit, présenté comme une mesure du jour. **Un chiffre hérité doit porter sa provenance** : la formule du dépôt est « d'après l'édition du JJ/MM/AAAA de cette veille », et elle manque ici.
- **🗂️ Dossier** · [[AI-Act_dossier.fiche]]
  **trois faits à verser, les trois au degré ①.** ① Les interdictions `(ba)` hypertrucages sexuels non consentis et `(bb)` contenus pédocriminels **s'appliquent depuis le 2 décembre 2026**, source `digital-strategy.ec.europa.eu` (communiqué « EU ban on AI 'nudification' apps starts to apply »). ② L'**AI Office** a adressé le 2 décembre ses **premières demandes formelles d'information** aux fournisseurs de modèles GPAI (degré ②, résumé IAPP). ③ La **CNIL et la HAS** ont publié conjointement le **27 novembre 2026** le guide *« IA en contexte de soins : accompagner le bon usage »*, `cnil.fr/fr/intelligence-artificielle` à **7 978 car. utiles** — le seul chiffre du tableau des sources qui soit juste à l'unité, et **le fait le plus directement opposable en ESSMS** : co-produit par la HAS, il peut être attendu lors d'une évaluation.
