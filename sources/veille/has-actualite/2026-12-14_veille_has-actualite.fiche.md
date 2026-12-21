---
type: fiche-document
source: 2026-12-14_veille_has-actualite.docx
date_creation: 2026-12-21
date_veille: 2026-12-14
veille: has-actualite
statut: veille-ecrite-a-la-main-run-echoue
tags:
  - veille/has-actualite
  - registre/pro
  - concept/mur-anti-automate-has-403
  - concept/flux-rss-seule-porte-restee-ouverte
  - concept/date-de-mise-au-flux-n-est-pas-date-de-mise-en-ligne
  - concept/semaine-creuse-assumee
  - concept/guide-grande-precarite-03-12
  - concept/groupe-de-travail-cvs
  - source/has
  - source/flux-rss-recommandations-et-guides
  - theme/onze-adresses-jcms-onze-403
  - theme/flux-actualite-reduit-a-une-entree-de-juillet-2024
  - theme/publication-du-secteur-manquee-par-N-1
  - theme/quatre-prescriptions-de-N-1-reprises-une-a-une
  - theme/liste-de-sources-enfin-reconnue
  - theme/faux-positif-de-l-exemption-d-instrumentation
  - theme/deux-creneaux-perdus-pour-15-dollars
audit: standard
publication: "oui — le créneau du lundi 14/12/2026 à 8h30 a échoué (6,1893 $ pour 6,00 $, soit 103 %, 24 tours, error_max_budget_usd, exit 1, aucun commit, 0 contrôle tracé). Le prompt d'Étape 7 a été exécuté à la main le 21/12/2026, tous les contrôles rejoués un par un, et le .docx déclare lui-même l'échec de son run et sa relecture hors du job : ㊳ rend Accepté (exit 0)."
---

# 2026-12-14_veille_has-actualite.fiche

Document source : [[2026-12-14_veille_has-actualite.docx]]

## Résumé

**Le créneau du 14/12 n'a rien publié, et il n'est pas le seul : les deux créneaux `rbpp-pipeline` de décembre encore non servis ont coûté 15,0834 $ pour zéro fichier.** Le lundi 14/12 à 8h30, la tentative unique est morte sur son plafond — **6,1893 $ pour 6,00 $, soit 103 %**, 24 tours, 652 659 ms, `out 3 947 · cache-read 1 405 423 · cache-write 1 113 197`, `error_max_budget_usd` sur `stop_reason=tool_use`, code de sortie 1, `[git] Job en erreur — pas de commit`. Son log ne trace **aucun contrôle**. Le créneau du 21/12 a coûté **8,8941 $ en deux tentatives** et n'a rien publié non plus. Cette note est donc l'exécution **à la main** du prompt d'Étape 7, le 21/12/2026, et le `.docx` le déclare lui-même — c'est ce qui fait passer ㊳ de refus à `Accepté`.

**Le fait de la semaine n'est pas dans la fenêtre : c'est que les pages de la HAS ont cessé de répondre aux automates, et c'est mesuré sur onze adresses.** Chacune des onze adresses `has-sante.fr/jcms/…` citées ou tentées a été sondée **une par une, espacées, avec le faisceau de certificats du dépôt et un agent de navigateur complet** : **onze réponses HTTP 403**, et **onze corps de 5 338 octets** portant le même titre « Accès protégé ». Dans le même temps la **racine du domaine répond 200 avec 91 270 octets** et le **flux RSS « Recommandations et guides » répond 200 avec 42 564 caractères utiles pour 50 entrées**. Le refus porte donc sur les pages d'article, pas sur le domaine, et ce n'est pas un défaut de notre pile TLS : le faisceau était passé, et il sauvait précisément ce domaine depuis le 18/10.

**La seconde moitié de la mesure est pire que la première : le flux qui portait les appels à candidatures est vide.** Le flux « Actualité » (`p_3081656`), que le prompt prescrit pour « les actualités et les appels », répond **HTTP 200 · 3 058 octets** et ne rend plus qu'**une seule entrée, datée du 9 juillet 2024** — re-sondée seule, à seize secondes d'intervalle, avec le comptage `grep -o … | wc -l` et non `grep -c`, qui aurait rendu 1 quel que soit le nombre d'items. Autrement dit, des deux portes prescrites par le prompt, **une seule reste ouverte**, et c'est celle des publications. Les consultations publiques et les appels à candidatures ne sont plus atteignables en headless : la rubrique « Contribuer » et l'« agenda des commissions » rendent tous deux 403.

**La fenêtre elle-même est creuse, et la note le dit franchement.** Entre le 07/12/2026 et le 14/12/2026, le flux ne porte que **trois entrées** : le rapport d'évaluation sur le séquençage haut débit ciblé en pharmacogénétique (08/12), l'évaluation des techniques d'amplification des acides nucléiques dans la prise en charge des personnes migrantes (11/12), et le Flash Sécurité Patient labellisé sur les patients polytraumatisés (14/12), élaboré par le Centre hospitalier de Sens. **Aucune des trois ne relève du champ social et médico-social.** Niveau d'activité : 🟢 calme. C'est la règle 7 du prompt appliquée telle quelle — une veille honnêtement vide vaut mieux qu'une veille faussement fournie.

**Et la relecture de N-1 a trouvé une publication du secteur que cette série n'a jamais signalée.** Le guide **« Recueillir et prendre en compte le point de vue des personnes en situation de grande précarité »** est entré au flux le **03/12/2026 à 16:49** — il relève directement du secteur social et médico-social, et il est **absent de l'édition du 07/12/2026**, dont la fenêtre le couvrait : mesuré, `précarité` a **0 occurrence** dans le texte extrait des éditions du 30/11 **et** du 07/12. Il est donc porté ici en « Rappel / contexte », avec sa date, conformément à la règle 2 du prompt, et non en actualité de la semaine.

**Les quatre prescriptions de la fiche de N-1 ont été reprises une par une, et deux d'entre elles changent le verdict d'un contrôle.** ① *« Les adresses doivent être des RELATIONS, pas du texte »* : **honorée** — la note porte **21 relations externes** là où celle du 07/12 en portait **zéro** pour quatre adresses en clair. ② *« La rubrique des sources doit porter un statut par entrée »* : **honorée** — `controle_decompte.py` passe de `LISTE NON RECONNUE` (exit 2) à **`COHÉRENT` (exit 0)**, avec `✅ 2 · ⚠ 1 · ⛔ 8 · total 11` lus, et `2 ✅ ; 1 ⚠ ; 8 ⛔ ; 11 tentées` annoncés. ③ *« Les kits de la voie orale sont faux »* : **écartée, sans objet** — le sujet « aide à mourir » n'est pas repris dans cette édition, donc le vocabulaire du PDF n'a pas à l'être. ④ *« `référentiel opposable` ne doit pas être réécrit sans source »* : **honorée** — 0 occurrence dans la note.

**Tous les contrôles sortent en 0, et c'est une première depuis plusieurs éditions de cette série.** Intégrité du `.docx` : `OK — 21 liens, 40 paragraphes de texte, marge 19, 0 tableau` (assertion de tableau non applicable hors `/rbpp/`). Décompte : `COHÉRENT`, exit 0. Étape 7.6 bis : `OK`, exit 0 sur ses cinq contrôles — dates, héritages datés par leur édition, pas de projection sans source, titres des sources exacts, flux RSS lié. Attributions : **`VERDICT : 0 problème bloquant`**, exit 0. Noms propres : exit 0. ㊳ : **`Accepté`**, exit 0, la déclaration étant lue dans le document.

**Deux contrôles rendent pourtant un résultat qu'il faut lire, pas ranger.** `controle_noms_propres.py` rend *« aucun nom propre interrogeable (8 écarté(s) aux bornes) »* : il est **inerte** sur cette note — il n'a rien cherché, et un verdict vert d'une passe inerte ne vaut rien. Et la passe D signale `A VERIFIER 5 338 — absente des pages citées` : **c'est un faux positif de l'exemption ㊲**, qui écarte les nombres collés à `HTTP`, à `curl`, ou suivis de « caractères »/« car. », mais **pas ceux suivis d'« octets »** — or 5 338 est la taille de la page d'erreur, c'est-à-dire de l'instrumentation de la note, pas son contenu. Le nombre est juste, le contrôle le signale à bon droit au regard de sa borne, et sa borne est trop étroite d'un mot.

**Le rendement du run est le pire de la série, et ㊳ ter le dit avec la réserve qui convient.** `0,817 $ / 1 000 caractères utiles` pour 6,1893 $ et 7 578 caractères, **rang 4/4** des runs encore mesurables de cette série, médiane des autres **0,601**. ⚠️ Mais le chiffre est calculé sur le document **tel qu'il est aujourd'hui**, c'est-à-dire écrit à la main : il ne mesure donc **pas** ce que le run a produit, puisque le run n'a produit **rien du tout**. ㊳ ter imprime lui-même cette réserve. Le seul chiffre qui vaille est celui du log : **24 tours et 6,1893 $ pour zéro fichier**.

### Avocat du diable

**Le mur rend cette série structurellement fragile, et la note le dit sans pouvoir y remédier.** Tant que `has-sante.fr/jcms/` refuse, cette veille ne peut plus prouver une date de mise en ligne, ni lire un appel à candidatures, ni ouvrir une consultation. Elle tient sur **un seul fil** — un flux RSS — et ce flux n'est pas sous notre contrôle : l'autre flux prescrit par le prompt vient de tomber à une entrée de juillet 2024 sans que rien dans le dépôt ne l'ait vu. **Le jour où `p_3081452` suivra, cette série n'aura plus aucune source primaire automatisable**, et aucun contrôle du dépôt ne sera capable de le dire, puisque tous partent des adresses que le document liste — un document qui ne listerait plus rien passerait tous les contrôles.

### Requêtes passées

| Requête | Outil | Résultat mesuré |
|---|---|---|
| Flux `p_3081452` | `aspirer.py` | HTTP 200 · 42 564 car. utiles · 50 entrées |
| Flux `p_3081452`, items depuis le 01/12/2026 | `lire_page.py --items` | 20 entrées |
| Flux `p_3081452`, fenêtre 07→14/12 | parse RSS | **3 entrées**, toutes sanitaires |
| `prevention specialisee` dans le flux | `lire_page.py --autour` | 2 occurrences · pubDate **16/01/2025** |
| Flux `p_3081656` (Actualité) | `aspirer.py` puis `curl` seul, deux fois | HTTP 200 · 3 058 o · **1 item, 09/07/2024** |
| 11 adresses `/jcms/…` | `curl` une par une, espacées, faisceau + UA complet | **11 × HTTP 403 · 11 × 5 338 o** |
| `https://www.has-sante.fr/` | `curl` | HTTP 200 · 91 270 o |
| Flux RSS listés dans la racine | `grep -o 'Rss2\.jsp?id='` | **0** — la racine ne les expose pas |
| `précarité` dans les éditions 30/11 et 07/12 | `extract_docx.py` + `grep -ci` | **0 et 0** |
| Consultations et appels en cours | `WebSearch` ×2, domaine `has-sante.fr` | aucun appel à échéance en décembre ; CVS clos le 08/11 |
| Intégrité du `.docx` | script du prompt | OK · 21 liens · 40 ¶ · marge 19 |
| Décompte des sources | `controle_decompte.py` | **COHÉRENT**, exit 0 |
| Étape 7.6 bis | script du prompt | **OK**, exit 0 |
| Attributions | `controle_attributions.py` | **0 bloquant**, exit 0 · 8 pages non lues |
| Noms propres | `controle_noms_propres.py` | exit 0 · **aucun nom interrogeable** |
| ㊳ · ㊳ bis · ㊳ ter | `controle_livrable_du_job.py` | **Accepté** · pas de décompte de liens au log · 0,817 $/1 000 car., rang 4/4 |

### Ce que STANDARD n'a pas interrogé

- **Les onze pages refusées n'ont pas été lues dans un navigateur.** Un 403 servi à `curl` n'est pas une page morte : chacune de ces pages est probablement vivante pour un lecteur humain, et aucun de leurs contenus n'a été vérifié.
- **Les autres flux RSS de la HAS n'ont pas été recensés.** Le prompt annonce « dix flux » ; seuls les deux qu'il nomme ont été sondés, et la racine du site n'en expose aucun.
- **Le calendrier du groupe de travail CVS et le salon Solicare ne reposent que sur des extraits de recherche.** Leurs pages sont refusées ; rien dans cette note ne les donne pour vérifiés, et aucun n'est écrit entre guillemets.
- **La date de « mise en ligne » d'aucune des trois publications de la fenêtre n'a pu être lue.** Les dates portées sont celles du flux, et le prompt rappelle lui-même que les deux peuvent différer de trois jours.
- **Le PDF `rbpp_prevention_specialisee_vd.pdf` laissé par le run du 21/12 n'a pas été ouvert.** Il n'avait pas à l'être : la RBPP qu'il porte est au flux depuis le **16/01/2025** et n'appartient à aucune des deux fenêtres.

## Notes liées

- ⬅️ **Précédente** — [[2026-12-07_veille_has-actualite.fiche]]
  **ses quatre prescriptions, mesurées une par une : deux honorées avec changement de verdict, une honorée par omission, une sans objet.** ① les adresses sont devenues des relations — **0 → 21** ; ② la rubrique des sources est enfin reconnue — `controle_decompte.py` passe de **exit 2** à **exit 0** ; ④ `référentiel opposable` a **0 occurrence** ; ③ le vocabulaire « mallettes » est sans objet, le sujet n'étant pas repris. 🔴 Et sa propre édition a **manqué une publication du secteur** que son flux portait depuis le 03/12 : le guide sur le point de vue des personnes en situation de grande précarité.
- ➡️ **Suivante** — [[2026-12-21_veille_has-actualite.fiche]]
  **cinq points, et le premier n'est plus le plafond.** ① **Re-sonder le mur avant d'écrire** : si `/jcms/` répond de nouveau 200, le dire et reprendre les dates de mise en ligne sur les pages. ② **Ne jamais écrire une date de publication sans préciser qu'elle vient du flux** tant que les pages refusent. ③ **Le guide « grande précarité » du 03/12 reste hors fenêtre** : ne pas le reprendre en actualité, il est déjà au rappel de cette édition. ④ **La RBPP « Prévention spécialisée » est au flux depuis le 16/01/2025** — le run du 21/12 l'a prise pour une nouveauté et a téléchargé son PDF de 917 624 octets : ce n'en est pas une. ⑤ **Le séparateur `──────────` ferme la rubrique des sources** et c'est lui qui rend le décompte lisible : le conserver.
- 🔗 **Pont** — [[2026-12-20_veille_imac.fiche]]
  **trois jobs, trois créneaux perdus en huit jours, et le même mode d'échec inédit apparaît sur le troisième.** Le créneau imac du 20/12 a dépensé **15,9709 $ en trois tentatives** dont deux mortes **sous** le plafond sur `terminal_reason=rapid_refill_breaker` ; la tentative 1 du créneau `rbpp-pipeline` du 21/12 porte **le même mode**, avec le message d'autocompact qui s'emballe. Le recensement d'hier comptait ce mode dans **deux** fichiers de log ; il en compte **trois** aujourd'hui, sur **trois jobs différents**. Lire cela comme « le plafond est trop bas » serait la pire erreur : **la tentative 1 du 21/12 est morte à 46 % du plafond**.
- 🗂️ **Dossier** — [[HAS-actualite_dossier.fiche]]
  **à mettre à jour sur quatre points mesurés.** ① **Le régime d'adresses de la série change une troisième fois** : 8 · 13 · 6 · 6 · 5 rels jusqu'au 23/11, **0** les 30/11 et 07/12, **21** ici. ② **`rbpp-pipeline` n'a rien publié tout seul depuis le 16/11** — six créneaux, dont trois rattrapés à la main par déclaration. ③ **La note RBPP complète n'a pas tourné depuis le 09/07/2026** : le plafond de 6,00 $ n'a toujours jamais été mesuré sur le chemin à trois livrables. ④ **Le mur anti-automate de la HAS est le fait structurant de la série** : à compter du 21/12/2026, la seule source primaire lisible en headless est le flux `p_3081452`.
