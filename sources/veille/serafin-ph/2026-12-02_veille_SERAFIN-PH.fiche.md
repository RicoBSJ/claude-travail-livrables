---
type: fiche-document
source: 2026-12-02_veille_SERAFIN-PH.docx
date_creation: 2026-12-02
date_veille: 2026-12-02
veille: serafin-ph
statut: veille-active
creneau: servi
publication: "oui — committée et poussée par l'agent lui-même à 08:10:53 (155abd7). CORRIGÉE le 02/12/2026 : sept substitutions, sept marqueurs datés et un journal des corrections de sept paragraphes."
tags:
  - veille/serafin-ph
  - registre/pro
  - concept/recueil-ph-2026
  - concept/sidoba
  - concept/annee-blanche
  - concept/dotation-theorique
  - concept/dotation-complementaire
  - concept/convergence-8-ans
  - concept/comite-strategique-14
  - source/handicap-gouv
  - source/cnsa
  - source/atih
  - theme/chiffre-RETRACTE-dans-CLAUDE-md-puis-republie
  - theme/mur-reel-derriere-lequel-la-page-existe
  - theme/voie-lisible-nommee-par-son-propre-journal-et-non-prise
  - theme/titre-ministeriel-faux-revenu-de-N-3
  - theme/huit-ans-compresses-en-quatre
  - theme/recapitulatif-qui-annonce-zero-quand-le-controle-dit-trois
  - theme/passe-D-a-vu-et-le-gate-la-tait
  - theme/compteurs-du-mesure-qui-ne-decrivent-pas-le-run
  - theme/96-pourcent-quatrieme-mesure-apres-relevement
  - theme/corrigee-le-jour-meme
  - theme/chiffre-instable-retire-du-journal
  - theme/journal-a-l-imparfait-qui-ne-peut-pas-bloquer
  - theme/fiche-amendee-a-l-imparfait
  - theme/ma-propre-mesure-renversee-par-un-controle
---

# 2026-12-02_veille_SERAFIN-PH

Document source : [[2026-12-02_veille_SERAFIN-PH.docx]]

## Résumé

**Le créneau a été servi, le document est publié, et son `[mesure]` ne décrit pas le run qui l'a produit.** Le log rend `is_error=False | subtype=success | stop_reason=end_turn`, exit 0, puis `coût réel 4.8154 $ / plafond 5.00 $ (96 %) | **1 tours** | **1866 ms** | out **11**`. Or le run a tourné de **08:03:02 à 08:13:02**, soit **600 secondes**, et a produit un document de **7 591 caractères** : onze jetons de sortie ne peuvent pas écrire une veille, et 1 866 ms ne sont pas dix minutes. Les trois autres mesures encore tracées de la série donnent **67, 49 et 36 tours** pour **817, 738 et 577 secondes** — ce run est hors famille sur les deux grandeurs. 🔴 **Le dépôt avait déjà mesuré trois fois que les compteurs du `[mesure]` ne prédisent pas le coût** (serafin 11/11, imac 15/11, ai-act 21/11) ; ici ils ne décrivent **pas même le run**, ce qui est un cran de plus. ⚠️ Le **coût**, lui, se comporte comme un coût réel et c'est lui qui compte : **96 % du plafond**, quatrième mesure depuis le relèvement à 5 $ du 11/11 — trajectoire **95 · 101 · 64 · 96 %**. La règle du 16/10 vise le **taux d'usage** et non l'échec, et le précédent de ce job même est net : le 95 % du 04/11 avait été consigné sans suite, le 11/11 a crevé le plafond.

**Le document est HONNÊTE sur ses murs, et il faut le dire avant tout le reste.** Les deux pages `handicap.gouv.fr` sont marquées **⚠️ et non ✅** — exactement le marquage que le motif des murs lus du 05/11 existe pour exiger, et ce motif est en conséquence **muet à bon droit** sur cette note. Le document explique le mur en prose, dit que le contenu a été consulté via navigateur et **qu'il n'est pas vérifiable par les outils automatisés du dépôt**. Il porte les **deux** lignes de récapitulatif, `👤 Noms propres` et `🔗 Liens`, là où beaucoup d'éditions n'en portent aucune. Et les comptes de caractères qu'il annonce pour ses trois sources lisibles sont **exacts au caractère**, re-mesurés un par un : **8 741**, **28 320**, **8 905**.

🟢 **MISE À JOUR DU 02/12/2026 — LE DOCUMENT EST CORRIGÉ, ET TOUT CE QUI SUIT DÉCRIT SON ÉTAT À L'AUDIT.** Sept substitutions ont été portées, chacune avec son marqueur gris daté en **dernier run de son paragraphe, hors de tout hyperlien**, et les sept libellés d'origine sont conservés dans un `📝 Journal des corrections — 2 décembre 2026` de sept paragraphes. Mesures : `document.xml` **98 466 → 106 198** o, texte **7 604 → 13 356** caractères, sha256 `58eca8644e1ae141` → `43fd9572510e035d`, et la **garde par soustraction rend le document d'avant à l'octet**. Vérifié derrière : intégrité du prompt `OK — 5 lien(s), 161 ¶ (marge 156), 4 tableau(x)` ; `controle_attributions.py` **exit 3 → exit 0** et **passe D 1 → 0**, le `244` ayant quitté le corps et `93 car.` étant exempté par ㊲ ; `controle_noms_propres.py` **3 → 2 noms interrogés**, « Request Rejected » ayant quitté l'inventaire ; `controle_integrite_livrables.py` **1 divergence, 0 bloquante** — `DIVERGENT` et non `AMPUTÉ`, le journal **ajoutant** du texte ; gate `--docs` **exit 0**. 🟢 **Et le journal est écrit à l'IMPARFAIT, ce qui le rend incapable de bloquer** : `controle_attributions.py` rend `B-FR sur le JOURNAL (aucune affirmation de portage au présent)` — la borne du 03/11 fonctionne exactement comme prévu sur des libellés fautifs conservés à dessein. ⚠️ **Et ㊳ ter tombe de 0,634 à 0,361 $ / 1 000 car. sans qu'un jeton du run ait changé**, ce qu'il dit lui-même : `ⓘ document CORRIGÉ depuis le run`. Deuxième fois en deux jours que la déclaration flatte le run qu'elle documente.

🔴 **ET UNE ERREUR DE MA MAIN DANS LA CORRECTION, ATTRAPÉE PAR UN CONTRÔLE ET NON PAR MA RELECTURE.** Mon premier journal écrivait que les murs rendent « 5729 octets bruts pour 93 caractères utiles », chiffre que j'avais mesuré une heure plus tôt. `controle_attributions.py`, rejoué derrière, a sondé les mêmes pages et rendu **5127 octets** : le gabarit embarque un **identifiant de session**, donc sa taille brute varie d'une sonde à l'autre — ce que `CLAUDE.md` écrit déjà noir sur blanc depuis le 20/11, *« un gabarit n'a pas de taille stable »*. **J'allais publier comme mesure la même classe de chiffre instable que celle que je corrigeais.** Document restauré au sha256 d'origine, patch amendé, rejoué **en entier depuis la source intacte** (règle du 25/10 : une correction partielle est pire qu'un échec), et le journal ne chiffre plus que les **93 caractères utiles**, en disant pourquoi il ne chiffre pas le brut.

🔴 **Mais sa mesure du mur ÉTAIT fausse, et le chiffre faux venait de `CLAUDE.md`, dans la phrase même qui le RÉTRACTE.** La note écrivait **trois fois** que les pages `handicap.gouv.fr` rendent « 244 octets bruts ». Mesuré ce jour, les deux pages rendent **HTTP 200 · 93 caractères utiles** — ~~5 729 octets bruts~~ → **MESURÉ ET CORRIGÉ le 02/12/2026** : la taille brute n'est **pas** une mesure stable, `controle_attributions.py` rejoué une heure plus tard ayant sondé les mêmes pages et rendu **5 127 octets**, le gabarit embarquant un identifiant de session. Leur gabarit est celui que le dépôt connaît depuis le 20/11 : `Please enable JavaScript to view the page content. Your support ID is: …`. Or `244 octets` figure dans `CLAUDE.md`, à l'intérieur de la phrase *« MA LIGNE D'AVOCAT DU DIABLE ÉTAIT FAUSSE … J'avais lu **244 octets** … remesuré par `aspirer.py`, le corps fait **6 045 octets** »* — et `CLAUDE.md` est **chargé dans le contexte du job**. Recensement sur la série : `244` apparaît **0 fois dans les huit éditions précédentes et 3 fois dans celle-ci**. ⛔ **C'est une classe neuve pour ce dépôt : une rétractation écrite dans la consignation n'est pas un garde, elle est au contraire la SOURCE de l'erreur rétractée**, parce que le mauvais nombre et le bon vivent dans la même phrase et que rien ne dit au job lequel est lequel. Même mécanique pour **« Request Rejected »**, nom de gabarit que le mur ne porte pas : **0 occurrence avant, 1 dans l'édition publiée le matin** — et `controle_noms_propres.py` l'a interrogé **comme un nom propre**.

🟢 **Et derrière les deux murs, les pages EXISTENT — vérifié dans un navigateur, ce que le balayage ne peut pas faire.** Les deux titres et les deux corps concordent avec ce que la note en dit : `Réforme tarifaire des ESMS (SERAFIN-PH) : 14e réunion du comité stratégique`, communiqué **publié le 27/03/2026**, et `… : réunion du comité stratégique`, communiqué **publié le 20/11/2025**. Le précédent du 20/11 — **une des sept pages de cette famille cachait un 404** — ne s'est donc **pas** reproduit ici. Les affirmations de la note y sont au degré littéral : `Camille Galliard-Minier`, `le 14ᵉ comité stratégique`, `au 1er janvier 2027`, `lancé à partir du 30 mars 2026`, `automne 2026` ; et sur la seconde, `Le 18 novembre 2025`, `Charlotte Parmentier-Lecocq`, `les 4 000 établissements et services`, `convergence sur 8 ans`, `360 M€, soit 90 M€ par an`, `six critères`, `À l'automne 2026 : les ESMS connaîtront leur dotation théorique`.

🔴 **ET UNE VOIE LISIBLE VERS CES PAGES ÉTAIT ÉCRITE DANS LE JOURNAL DE SA PROPRE SÉRIE, TROIS SEMAINES PLUS TÔT.** Le journal des corrections de l'édition du **11/11** nomme l'instantané `web.archive.org/web/20260518063812/…14e-reunion-du-comite-strategique`, le donne pour **lisible, mesuré à 5 761 caractères utiles le 12/11** (sa mesure, pas la mienne), et énumère ce qu'il porte au degré ① : *« 30 mars 2026 », « 14e réunion », « Camille Galliard-Minier » et « automne 2026 »*. Je l'ai ouvert : il répond, et sa substance est **identique** à la page vivante. ⚠️ **Le même journal faisait déjà ce reproche à l'édition du 11/11** — *« celle-ci s'est rabattue sur des extraits de moteur de recherche alors qu'une voie lisible existait, mesurée, dans sa propre série »*. Trois semaines plus tard, l'édition du 02/12 écrit que ces sources ne sont pas vérifiables par les outils du dépôt. C'est la règle du 21/11 — **une consigne écrite dans un journal n'est pas un garde** — et c'est la deuxième fois qu'elle se paie sur ce point précis, dans cette série.

🔴 **Deux affirmations ÉTAIENT mesurablement fausses, et les deux étaient des régressions par rapport aux éditions précédentes.** ① **Le titre ministériel.** La note écrivait *« la ministre déléguée chargée du handicap, Camille Galliard-Minier »* ; le communiqué écrit **« ministre chargée de l'Autonomie et des Personnes handicapées »**. Recensement : `ministre déléguée` vaut **1** au 11/11, **0** au 18/11, **0** au 25/11, **1** au 02/12 — un faux **revenu de N-3** ; et le titre **correct** valait **3 · 2 · 1** dans ces trois éditions pour **0** dans celle du matin. ② **La convergence de huit ans ÉTAIT compressée en quatre.** Le calendrier synthétique et le tableau de bord écrivaient tous deux `2027–2030 — Période de convergence budgétaire (8 ans)`, alors que la source distingue les deux : les **mesures nouvelles** courent de 2027 à 2030 (`360 M€, soit 90 M€ par an`) et la convergence produit pleinement ses effets **de 2030 à 2034**. 🔴 **Et N-1 avait raison** : `2030 à 2034` valait **2** occurrences au 25/11 et **0** dans l'édition du matin, `90 M€` **1** et **0**. *Le juste s'est défait* (21/11).

⛔ **Et aucun axe ne pouvait voir ni l'un ni l'autre, pour deux raisons différentes et toutes deux structurelles.** L'axe ① de `controle_edition_precedente.py` part du **journal de N-1**, et **N-1 n'a aucun journal** : l'édition du 25/11 est une note écrite à la main après un créneau manqué — `0` occurrence de la section. Le gate imprime donc `✓ aucun rejeu de l'édition précédente`, ce qui est exact et vide de sens. L'axe **①bis** du 12/11, qui regarde jusqu'à **N-4**, exige que le jeton ait été retiré **par une correction** : j'ai lu le journal du 11/11 en entier, il ne mentionne **jamais** le titre ministériel. Nous sommes donc dans la classe du **23/11** — *un faux jamais corrigé se reconduit* — avec l'aggravation que la forme juste était là et a été perdue.

🔴 **La passe D a vu le 244, et le gate l'a tue : l'un des deux silences est réparable en une ligne.** `controle_attributions.py` rend **exit 3** (pages non lues), **0 bloquant**, et dans son inventaire D : `A VERIFIER 244 -> absente des pages citees`. Mais ① le prompt de ce job **n'appelle pas `controle_attributions.py`** — **0 occurrence**, la mesure du 31/10 tient toujours —, donc D n'a **jamais tourné** au moment de la génération ; et ② le gate `--docs`, qui le lance au push, **capture** sa sortie et n'imprime que le compte de bloquants : mesuré, `grep -c 244` sur la sortie du gate rend **0**. Le seul contrôle qui a vu l'erreur a donc été rendu muet **deux fois**. C'est *une alerte que personne ne lit n'existe pas* (27/10) — le trou comblé pour la ligne des murs lus le 05/11 et pour l'alerte d'étiquette le 27/10 est **encore ouvert pour D**.

🔴 **Et la ligne `👤 Noms propres` annonçait un verdict que le contrôle ne rendait pas.** Le document écrivait `4 interrogés · 0 non retrouvés · 2 page(s) non lue(s)`. Rejoué seul : **`3 nom(s) interrogé(s) · 7 écarté(s) aux bornes · 2/5 page(s) NON LUE(s)`**, et **trois** noms non retrouvés — `Camille Galliard-Minier`, `Charlotte Parmentier-Lecocq` et `Request Rejected`. Le champ qui portait le sens était faux, et **rien ne confronte cette ligne à un rejeu** : le portage du 31/10 a fait écrire la ligne, il n'a pas fait vérifier ce qu'elle dit. ⚠️ Les deux premiers « non retrouvés » sont **légitimes** — ces noms sont sur les murs, que le contrôle nomme explicitement comme non lus —, et c'est exactement la borne ⑥ du 31/10, écrite pour ne pas accuser `Camille Galliard-Minier` sur une page muette. ⚠️ La ligne `🔗 Liens : 7 testés · 5 retenus · 2 écartés (codes : MUR×2)` est d'un autre genre : elle est **dans le document et pas dans le log**, donc ㊳ bis répond `○ le récapitulatif de son run ne dit pas combien d'URL ont été testées` — il ne lit que le log. Et elle est **ambiguë en elle-même** : elle déclare deux adresses écartées pour cause de mur quand les deux pages murées sont, elles, **présentes parmi les cinq sources**.

**Le reste des contrôles, et deux artefacts à connaître.** Intégrité du prompt rejouée verbatim : `OK — XML conforme, 5 lien(s), 153 paragraphe(s) de texte (marge 148), **4 tableau(x)**` pour un plancher de 3. ㊳ : pas de refus, le run est un succès. ㊳ ter rendait à l'audit **0.634 $ / 1 000 car. utiles**, `rang 4/4`, **médiane des autres 0.234** — soit **2,7×**, et l'alerte se levait. `controle_decompte.py` rend **exit 2**, *aucun décompte annoncé*, et ⚠️ il lit **6 entrées pour 5 sources** : le paragraphe d'explication qui commence par ⚠️ est compté comme une source — c'est la classe d'aplatissement déjà consignée en en-tête de ce contrôle. ⚠️ Enfin `édition n°29` est une **affirmation sans base** : le dossier porte **34** éditions et **aucune édition précédente n'annonce de numéro**, celle-ci étant la première.

### Avocat du diable

Il serait facile de lire cette note comme un progrès : elle marque ses murs ⚠️, elle explique pourquoi, elle porte ses deux lignes de trace, et ses trois comptes de caractères sont justes au caractère. C'est réel et c'est mieux que plusieurs éditions de l'automne. Mais la mesure dit autre chose : **le document est le plus scrupuleux de la série sur la FORME de ses réserves et le plus relâché sur leur FOND**. Il déclarait un mur non vérifiable alors qu'une voie de lecture mesurée dormait dans le journal de sa propre série ; il chiffrait ce mur avec un nombre que la consignation du dépôt rétracte explicitement ; il annonçait zéro nom non retrouvé quand le contrôle en rendait trois ; et il perdait deux justesses que l'édition précédente portait. La contre-objection honnête est que **rien de cela n'était ordonné** : le prompt n'appelle pas les attributions, aucune règle ne prescrit de chercher une archive quand une page est murée, et la ligne `👤` n'a jamais été conçue comme vérifiable. Autrement dit, ce ne sont pas des manquements du job à ses consignes — ce sont les consignes qui n'existent pas. Et la part qui est de ma main est pire que celle du job : **le chiffre faux était dans ma propre consignation, à côté du bon.**

### Mesures

| | |
|---|---|
| Run | 4,8154 $ / 5,00 $ = **96 %** · exit 0 · `subtype=success` · 08:03:02 → 08:13:02 (**600 s**) |
| `[mesure]` | `1 tours · 1866 ms · in 3 · out 11 · cache-read 160 400` — **ne décrit pas ce run** |
| Série | 95 · 101 · 64 · **96 %** ; tours 67 · 49 · 36 · **1** ; ms 816 519 · 737 997 · 576 685 · **1 866** |
| ㊳ ter | **0,634 $ / 1 000 car.** · rang 4/4 · médiane des autres **0,234** |
| Document | 7 591 car. · **4 tableaux** · 5 liens · 5 rels · aucun journal |
| Sources lisibles | 8 741 · 28 320 · 8 905 car. utiles — **les trois exacts** |
| Murs | 2 × HTTP 200 · **93 car. utiles** (annoncé : 244 ; taille brute non chiffrée, elle varie d'une sonde à l'autre) |
| Publication | `155abd7` poussé par l'agent à 08:10:53 ; le chore `984b565` du runner refusé 3× (㊳ sur la leçon neuro), débloqué à 09:11 |

### Requêtes passées

**Degré ① sur les trois pages lisibles** (9) : `Décret n° 2025-85`, `29 janvier 2025`, `RAMSECE-PH`, `SIDOBA`, `année blanche`, `1er janvier 2027`, `convergence`, `CDAPH`, `dotation complémentaire`, `CNIL`, plus **`17/12/2025`** — qui rend ① là où ma première requête `17 décembre 2025` rendait ④.

**Degré ②** : `e-PH`.

**Degré ④ sur les pages lisibles, et c'est le résultat attendu** : `4 000`, `4000`, `4 000 établissements`, `360 M€`, `360 millions`, `dotation théorique`, `dotations théoriques`, `théorique`, `14e`, `quatorzième`, `Camille Galliard-Minier`, `Charlotte Parmentier-Lecocq`, `23 mars 2026`, `18 novembre 2025` — **toutes portées par les deux pages murées**, et toutes vérifiées **au degré ①** dans le navigateur puis sur l'instantané d'archive. ⚠️ `comité stratégique` est ① sur la page principale de la CNSA, mais **jamais numéroté**.

**Vérifié hors appariement** : les deux pages murées **ouvertes dans un navigateur** (cookies refusés) et leurs titres, dates de publication et énoncés relevés ; l'**instantané d'archive du 18/05/2026** ouvert et comparé à la page vivante ; le **jour de la semaine du 27/03/2026** calculé (vendredi ⇒ « ce lundi » = **23/03/2026**, donc la date du document est une **inférence juste**, mais elle n'est écrite sur aucune source et le document ne la déclare pas comme déduite) ; le gabarit du mur **aplati** et confronté aux deux fragments de la signature `MUR` du 20/11 ; `controle_attributions.py`, `controle_decompte.py`, `controle_edition_precedente.py`, `controle_noms_propres.py`, `controle_livrable_du_job.py` sur le `.docx` ; le contrôle d'intégrité **ré-extrait du prompt** et rejoué verbatim ; le gate `--docs` lancé et sa sortie **grepée** pour savoir s'il remonte D ; recensement de `244`, `Request Rejected`, `ministre déléguée`, `90 M€`, `2030 à 2034` et du titre correct sur **les quatre dernières éditions** ; les journaux de N-1 et de N-3 **lus en entier** ; `rattrapage_jobs.sh --manques` ; `git ls-remote` contre `git rev-parse HEAD`.

### Ce que STANDARD n'a pas interrogé

Le détail des six critères de dotation complémentaire, que N-1 avait appariés un par un et que cette note ne fait que compter ; la cohérence des deux tableaux de calendrier entre eux au-delà de la ligne de convergence ; les cinq points de vigilance de la section 6 en tant que conseils opérationnels ; le périmètre ESMS adultes, donné pour « non encore arrêté » sans source ; les `~12 000 ESMS` et `~500 000 personnes` de la section 1, qui ne sont attribués à aucune page et qu'aucune des trois pages lisibles ne porte ; et la question de savoir si le `n°29` recouvre une base de comptage que je n'ai pas identifiée.

## Notes liées

- ⬅️ **Précédente** — [[2026-11-25_veille_SERAFIN-PH.fiche]] — note écrite **à la main** après un créneau manqué, donc sans log, sans coût et sans journal : c'est elle qui rend l'axe ① structurellement muet ici
- ➡️ **Suivante** — édition du **mercredi 09/12/2026 à 8h03**, à **23 jours** du déploiement
- 🔗 **Pont** — [[2026-12-01_lecon-neuropsychologie_04_memoires-systemes-multiples]] — le livrable que le commit chore de ce job a emporté nu, et dont ㊳ a refusé le push trois fois
- 🔗 **Pont** — [[2026-11-30_veille_has-actualite.fiche]] — l'autre note de la semaine dont la section d'actualité repose sur des pages que les outils du dépôt ne peuvent pas lire
- 🗂️ **Dossier** — [[SERAFIN-PH_dossier.fiche]]
