---
type: fiche-document
source: 2026-12-28_veille_has-actualite.docx
date_creation: 2026-12-28
date_veille: 2026-12-28
veille: has-actualite
statut: veille-active
tags:
  - veille/has-actualite
  - registre/pro
  - concept/mur-anti-automate-has-403-troisieme-semaine
  - concept/flux-rss-seule-porte-restee-ouverte
  - concept/flux-actualite-gele-depuis-juillet-2024
  - concept/zero-entree-dans-la-fenetre
  - concept/heritage-date-conserve-avec-sa-source
  - source/has
  - source/flux-rss-recommandations-et-guides
  - theme/premier-creneau-qui-porte-ses-deux-compteurs-au-log
  - theme/le-run-publie-par-son-propre-chemin
  - theme/compte-de-semaines-faux-d-une-unite
  - theme/quatre-des-cinq-controles-de-l-etape-7-6-bis-inertes
  - theme/pire-rendement-mesurable-de-la-serie
  - theme/faux-positif-de-l-axe-2-rejoue
audit: standard
---

# 2026-12-28_veille_has-actualite.fiche

Document source : [[2026-12-28_veille_has-actualite.docx]]

**Audit standard** — six sondes passées une à la fois, jamais en parallèle (règle du 12/10), UA aligné à 111 caractères et faisceau de certificats, contrôles du dépôt rejoués un par un sous `env -i`, Étape 7.6 bis rejouée à la main, aucune page en contexte.

**Mise à jour du 28/12/2026 — LE DOCUMENT A ÉTÉ CORRIGÉ ET REPUBLIÉ, ET LA CORRECTION A FLATTÉ SON PROPRE RENDEMENT.** Sur ordre « corrige le compte de semaines », le mot **« Quatrième » est devenu « Troisième »** dans le seul run qui le portait, un marqueur gris italique daté le dit en fin de paragraphe — hors de tout hyperlien, rien après lui — et le libellé d'origine est conservé dans un journal des corrections ajouté avant `<w:sectPr>`. **Garde par soustraction dans l'espace du XML** : retirer exactement les trois ajouts rend l'avant au **sha256 identique** (`3649452dcc533b53`), et sur le texte extrait le corps reconstruit fait **3 482 caractères contre 3 482** — égalité exacte. 🔴 **ET LE PRIX EST IMMÉDIAT, DIT PAR LE CONTRÔLE ET NON PAR MOI** : ㊳ ter passe de **0,887 $ / 1 000 car., rang 5/5** à **0,571 $, rang 2/5**, et il l'annonce lui-même — *« document CORRIGÉ depuis le run : ce rendement n'est PAS celui du run, un journal ajoute du texte que le run n'a pas écrit »*. **Le chiffre du run reste 0,887 $ et c'est lui qui compte** ; l'alerte qui avait sauté avant publication est désormais éteinte pour une raison qui ne doit rien au run. **Les affirmations ci-dessous sont conservées au passé : elles décrivent le document tel qu'il a été produit.**

## Résumé

**🟢 PREMIER CRÉNEAU DE CETTE SÉRIE DEPUIS LE 23/11 QUI EST ALLÉ AU BOUT, ET LE PREMIER DU DÉPÔT QUI PORTE SES DEUX COMPTEURS DANS LE LOG.** Le créneau du **lundi 28/12 à 08:30:00** rend `is_error=False · subtype=success · stop_reason=end_turn · terminal_reason=completed`, **exit 0 en une tentative**, et consomme **3,0887 $ pour 6,00 $, soit 51 %** — le seul chiffre sous les 96 % du régime décrit le 27/12. La trace dit ce que les tours ne disent pas : **37 appels d'outil réels** (`Bash`×32, `WebSearch`×3, `ToolSearch`×1, `Write`×1), **UNE seule compaction** pour 39 tours (ratio 0,027), **53 627 o de résultats cumulés**, plus gros 11 446 o, et **6 scripts réellement lancés · 0 orphelin de catégorie**. 🟢 **Et ㊳ bis parle pour la première fois de la série** : sur les **cinq** éditions encore mesurables, **quatre n'ont aucun décompte dans leur log** et celle-ci rend `6 testé(s) · 2 retenu(s) · 4 écarté(s) (codes : HTTP 403 × 4)`. C'est **la mesure directe du bloc versé aux sept prompts le 27/12**, sur son tout premier créneau : le prompt de `rbpp-pipeline` porte bien les deux blocs du dépôt (`AUCUNE DÉLÉGATION À UN SOUS-AGENT` ×1, `DERNIER MESSAGE que tu écris` ×1), et **zéro appel `Agent`** figure dans sa trace.

**🔴 MAIS LE RUN A PUBLIÉ PAR SON PROPRE CHEMIN, ET LES TROIS PLANCHERS N'ONT RIEN GOUVERNÉ — LE DÉFAUT ② DU 27/12, MESURÉ EN PRODUCTION.** Le commit `d72958c` est horodaté **08:39:24**, soit **deux minutes avant** que `run_job.sh` n'atteigne sa propre étape de publication à 08:41, laquelle a répondu `[git] Rien de nouveau à committer.` ⛔ **Le garde de publication — `APPELS_MINI=12` puis `TOURS_MINI=7` OU `COUT_MINI=1,00 $` — n'a donc eu aucun avis à rendre** : il garde la porte de `run_job.sh`, et le run est sorti par la fenêtre. ⚠️ **Et ici il n'y a aucun dégât, ce qui est précisément ce qui rend le défaut difficile à voir** : 37 appels franchissent largement le plancher de 12, le coût est à 51 % du plafond, l'exit est 0 — les trois planchers auraient publié. **Le défaut n'est pas que la mauvaise décision ait été prise, c'est qu'aucune décision n'ait été demandée.**

**🔴 UN DÉFAUT MESURÉ QU'AUCUN CONTRÔLE DU DÉPÔT NE PEUT VOIR : LE COMPTE DE SEMAINES EST FAUX D'UNE UNITÉ, ET LE MESSAGE DE COMMIT LE PORTE AUSSI.** Le document **écrivait** *« Quatrième semaine sans publication du secteur social et médico-social »* et le commit `d72958c` *« 4e semaine sans publication »* ; la série en supporte **trois**. → **MESURÉ ET CORRIGÉ le 28/12/2026** dans le `.docx` ; le message de commit, lui, appartient à l'historique et n'est pas réécrit. La chaîne est mesurée édition par édition, pas déduite : ⓵ l'édition du **30/11** annonce `🟢 Notable — publication conjointe HAS/CNIL « IA en contexte de soins » (26/11/2026)`, donc sa fenêtre n'est pas creuse ; ⓶ l'édition du **07/12** annonce une **publication principale** (recommandation sur les substances létales pour l'aide à mourir), donc la sienne non plus — et le guide « grande précarité » **daté du 03/12/2026 au flux RSS, vérifié au degré ① dans le flux du jour**, tombe lui aussi dans cette fenêtre ; ⓷ les fenêtres **07-14/12**, **15-21/12** et **22-28/12** sont les trois seules sans publication du secteur, et l'édition du **21/12 écrit elle-même « Deux semaines de suite sans publication du secteur »**. Trois plus une égale quatre seulement si l'on compte la semaine du 01-07/12 — celle dont ce document dit, **trois lignes plus haut**, qu'elle portait une publication que l'édition du 07/12 avait manquée. ⛔ **La cécité est structurelle, et c'est la règle du 21/11 d'un cran plus loin** : les trois axes de `controle_edition_precedente.py` surveillent une formulation **corrigée qui revient** ou une **absence recopiée** — aucun ne compare un **compte** d'une édition à l'autre. Entre « le défaut revient » et « le juste se défait », il y a « **le compte dérive** », et rien ne le regarde.

**🟢 ET CE QUI EST JUSTE EST LA MOITIÉ QUI COMPTE : LES SIX SONDES CONCORDENT, DONT QUATRE À L'OCTET ET UNE À L'UNITÉ.** Rejouées par moi une à une, 10 à 12 s d'intervalle : le flux `p_3081452` rend **HTTP 200 · 41 525 caractères utiles** pour **41 525 annoncés — à l'unité**, **50 entrées** pour 50 annoncées, et **0 entrée dans la fenêtre 22-28/12**, vérifié deux fois. Le flux `p_3081656` rend **HTTP 200** et **une seule entrée, datée du 09/07/2024** (*« Accréditation des médecins et des équipes médicales : la HAS vient à votre rencontre »*) : le document a raison de le déclarer gelé et inapte à servir de source d'appels à candidatures. Les **quatre** adresses `/jcms/` rendent **HTTP 403 · 5 338 octets · `curl exit 0`** — la chaîne TLS est saine, donc le refus est celui du serveur et non de notre pile (règle du 18/10). Sa ligne `🔗 Liens : 6 testés · 2 retenus · 4 écartés (codes : HTTP 403 × 4)` est **vraie sur les six**, et `controle_decompte.py` la corrobore (`✅ 2 · ⛔ 4 · total 6`, **COHÉRENT**). 🟢 **Et l'héritage est honnête, puis vérifié mieux que le document ne pouvait le faire** : l'état du groupe de travail CVS (*« appel clos le 8 novembre 2026 »*, *« première réunion annoncée au 8 décembre 2026 »*) est repris **mot pour mot de l'édition du 14/12/2026, avec sa date d'édition**, et la date du guide est confirmée **au flux du jour** (`03/12/2026`) alors que sa page est 403 — le document ne pouvait l'établir qu'au second degré, je l'ai établie à la source.

**⚠️ L'ÉTAPE 7.6 BIS ANNONCE « ✅ 0 ERREUR » ET QUATRE DE SES CINQ CONTRÔLES N'ONT RIEN REGARDÉ.** Rejoués à la main sur le document : **(1)** bloc « Dernières publications » → **0 occurrence, INERTE** ; **(2)** phrase « clos le / clôture le / N séances » → **le seul qui mord, et il est CONFORME** (la phrase est précédée de *« d'après l'édition du 14/12/2026 de cette veille »*) ; **(3)** projections « probable / estimé / prochains trimestres / délai habituel / à venir dans » → **0 occurrence, INERTE** ; **(4)** titre entre guillemets sur une ligne `✅` → les deux lignes `✅` ne portent que des libellés de lien, **INERTE** ; **(5)** « aucune nouvelle RBPP » sans lier le flux Recommandations → **0 occurrence de la formule, INERTE au littéral**. ⛔ **Et (5) mérite d'être nommé, parce qu'il est contournable par reformulation** : le document écrit *« aucune publication du champ social & médico-social dans la fenêtre »*, ce qui ne déclenche rien — il lie le flux **trois fois** de lui-même, donc la substance est tenue, mais **elle l'est par discipline et non par le garde**. C'est la jumelle exacte du défaut du 21/12, où *« la dernière publication »* déclenchait (1) à tort : **le même contrôle littéral se trompe dans les deux sens selon le mot choisi.** *Une passe inerte n'est pas une passe réussie : elle n'a rien cherché.*

**⚠️ ㊳ TER ALERTE, L'ALERTE EST LÉGITIME, ET SA CAUSE EST MESURÉE.** `0,887 $ / 1 000 caractères utiles`, **rang 5/5 des runs encore mesurables de la série**, médiane des autres **0,622** — et le superlatif passe le plancher de trois runs **et** la condition « le plus récent », donc l'alerte sort : *« LE RUN LE PLUS RÉCENT DE CETTE SÉRIE EN EST LE PIRE RENDEMENT MESURABLE. Le plafond n'est peut-être plus la bonne variable. »* **3,0887 $ pour 3 482 caractères.** ⛔ **Mais la cause n'est pas une défaillance du run, elle est dans le mur** : quatre des six sources rendent 403, donc il n'y a **rien à écrire** — un document honnête sur une semaine vide est nécessairement court, et l'alternative serait de meubler. ⚠️ **Ce que le rendement mesure ici est donc le COÛT DE SONDER UN MUR**, et c'est une information réelle : 37 appels d'outil et 11 min 27 s pour établir que la HAS ne répond plus aux automates depuis trois semaines. La note le dit elle-même.

**🟢 LES SIX PRESCRIPTIONS DE LA FICHE N-1, REPRISES UNE PAR UNE ET CHACUNE MESURÉE.** ① **re-sonder le mur** → **HONORÉE**, les quatre `/jcms/` re-testées ce jour et déclarées. ② **cesser de prescrire `p_3081656` comme source d'appels** → **HONORÉE DANS LE DOCUMENT, OUVERTE DANS LE PROMPT** : la note dit que le flux *« ne peut pas servir de source d'appels à candidatures ou d'agenda »*, mais le prompt le nomme toujours (2 occurrences) comme l'un des *« dix flux RSS lisibles au curl »* **sans dire qu'il est gelé depuis juillet 2024** — un run ne peut pas corriger son propre prompt, donc la série re-mesure ce fait toutes les semaines. ③ **marque d'échec courant jusqu'au 24/12** → **EXPIRÉE**, et le run l'a identifiée comme telle. ④ **ne pas reprendre « Prévention spécialisée » comme une nouveauté** → **HONORÉE, 0 occurrence**. ⑤ **ne pas écrire « dernière publication »** → **HONORÉE, 0 occurrence** sous ses quatre graphies. ⑥ **ne pas relever le plafond de 6,00 $ malgré trois dépassements de suite** → **CONFIRMÉE PAR LA MESURE, et c'est la prescription la mieux payée des six** : le plafond n'a pas bougé et ce créneau a fini **à 51 %**. *Relever aurait remédié au mauvais défaut*, et le run qui va au bout le prouve mieux qu'un argument.

**🔴 ET L'AXE ② REJOUE UN FAUX POSITIF DÉJÀ CONSIGNÉ, PENDANT QUE L'AXE ③ POSE UNE VRAIE QUESTION À LAQUELLE J'AI RÉPONDU PAR LA MESURE.** L'axe ② signale deux formulations que *« la fiche de N-1 donne pour fautives »* — *« aucune publication du champ social & médico-social dans la fenêtre »* et *« aucun impact réglementaire ou opérationnel nouveau sur la fenêtre »*. La fiche du 21/12 ne les donne **pas** pour fautives : elle **rapporte** que l'axe ③ les avait signalées et conclut *« la question est juste et la réponse est oui »*. ⛔ **C'est le mécanisme du faux positif du 21/12, à l'identique : une fiche qui RAPPORTE la question d'un contrôle est lue comme DÉNONÇANT la formulation**, et le contrôle le dit lui-même en restant non bloquant. 🟢 **L'axe ③, lui, a raison** : la phrase *« Aucun impact réglementaire ou opérationnel nouveau sur la fenêtre »* est recopiée **mot pour mot sans mention d'héritage**, et *une absence vraie la semaine passée peut être fausse celle-ci*. **Elle est vraie** : **0 entrée du flux entre le 22 et le 28/12**, mesuré deux fois sur le flux du jour.

## Verdict des contrôles

| Contrôle | Verdict | Lecture |
|---|---|---|
| `controle_attributions.py` | ✓ **0 bloquant**, exit 0 | B-FR **OK** sur l'unique citation · **5 passes inertes** (B, B-NOM, C, C2, D) · **4 pages non lues**, nommées · 1 min 22 s |
| → exemption ㊲ sur `5 338` | 🟢 **n'a PAS rejoué** | les 2 valeurs d'instrumentation (`403`, `5 338`) sont écartées — le faux positif consigné le 21/12 ne s'est pas reproduit |
| `controle_decompte.py` | ✓ **COHÉRENT**, exit 0 | `✅ 2 · ⛔ 4 · total 6` lus pour `2 ✅ ; 4 ⛔ ; 6 tentées` annoncés · aucun mur avoué sous le plancher |
| `controle_edition_precedente.py` | ✓ exit 0 · **3 « A RELIRE »** | ① `0 signalement` sur **15 citations** du journal de N-1 · ①bis **profondeur 4** · ② **2 faux positifs du même mécanisme** · ③ **1 absence recopiée, vérifiée vraie** |
| `controle_noms_propres.py` | ✓ exit 0 · **INERTE** | *« aucun nom propre interrogeable (6 écarté(s) aux bornes) »* — et le document l'annonce : `0 · 0 · 4 page(s) non lue(s)` |
| `controle_livrable_du_job.py` **㊳** | ✓ exit 0 | le run a réussi : rien à déclarer, rien à exempter |
| **㊳ bis** (décompte des liens) | 🟢 **PARLE, pour la première fois** | `6 testé(s) · 2 retenu(s) · 4 écarté(s) (codes : HTTP 403 × 4)` — **0 des 4 créneaux précédents** ne portait ce décompte au log |
| **㊳ ter** (rendement) | ⚠ **0,887 $ / 1 000 car.** au run | **rang 5/5**, médiane des autres 0,622 — alerte légitime, cause mesurée dans le mur. **Mise à jour du 28/12/2026** : après correction le contrôle lit **0,571 $, rang 2/5** et **dit lui-même** que ce n'est pas le rendement du run |
| **Intégrité du `.docx`** | ✓ **marge 18** | **26 ¶ porteurs de texte · 8 liens · marge 18** pour un plancher de 10 · `run: new TextRun` **0 occurrence** · **0 `<w:tbl>`**, et la série n'en prescrit aucun |
| **Étape 7.6 bis** (5 contrôles) | ⚠ **1 conforme · 4 INERTES** | (2) seul mord, et il passe · (1) (3) (4) (5) n'ont rien regardé — **(5) est contournable par reformulation** |
| `hook pre-push` | ✓ `push autorisé` | le run l'a passé lui-même avant de committer |
| **Compte de semaines** | 🔴 **ÉTAIT FAUX D'UNE UNITÉ** → ✓ **corrigé le 28/12** | « quatrième » pour **trois** mesurées — **aucun contrôle du dépôt ne regarde cette classe**, le défaut a été trouvé en relisant les six éditions une par une |

## Mesures du run

| Mesure | Valeur |
|---|---|
| Créneau | **lundi 28/12/2026 08:30:00** — conforme au `cron 30 8 * * 1` |
| Coût | **3,0887 $ / 6,00 $ = 51 %** — le plafond relevé le 27/12 n'a donc pas été touché |
| Tours · durée | **39 tours** · 687 496 ms (**11 min 27 s**) |
| Appels d'outil **réels** | **37** — `Bash`×32, `WebSearch`×3, `ToolSearch`×1, `Write`×1 · **zéro `Agent`** |
| Compactions | **1** pour 37 appels — **ratio 0,027**, très au-dessous du seuil de 0,5 |
| Compteurs | in 44 · out 15 788 · cache-read 5 218 196 · cache-write 279 614 |
| Volumes lus | **53 627 o** de résultats cumulés, plus gros **11 446 o** |
| Contexte de départ | consigne **62 833 o** · instructions auto-chargées **281 427 o** |
| Diagnostic | `is_error=False · subtype=success · stop_reason=end_turn · terminal_reason=completed` |
| Sortie | **exit 0**, **1 tentative** |
| Publication | **commit `d72958c` à 08:39:24, par le run lui-même** — `run_job.sh` a trouvé *« Rien de nouveau à committer »* à 08:41 |
| `[trace]` | **6 scripts réellement lancés · 0 orphelin de catégorie** |
| Livrable | **3 482 car. utiles · 26 ¶ · 8 liens · 6 URL · 0 tableau**, écrit à 08:35:42 |
| Fiche | **créée vide par `fiches_veille.py` à 08:41**, signalée par le run et par l'audit du coffre |

### Requêtes passées

Six sondes réseau, **strictement séquentielles**, 10 à 12 s d'intervalle, UA aligné (111 caractères) et `--cacert` du faisceau. Aucune page n'est entrée en contexte.

- **Sondes HTTP** — `p_3081452` **200 · 53 987 o bruts · 41 525 car. utiles** · `p_3081656` **200 · 3 058 o · 2 207 car. utiles** (sous le plancher de 3 000, mais c'est un flux RSS à une entrée, pas une façade) · les **quatre** `/jcms/` **403 · 5 338 o · exit 0** chacune
- **① LITTÉRAL** — `Recueillir et prendre en compte le point de vue des personnes en situation de grande précarité` (flux `p_3081452`), l'**unique** citation entre guillemets du document
- **Entrées de flux** par `lire_page.py --items` — `--depuis 22/12/2026` → **0 sur 50** (deux fois) · `--depuis 01/12/2026` → **21** · `--depuis 01/11/2026` → le guide **daté 03/12/2026** · `--depuis 01/01/2024` sur le flux Actualité → **1 sur 1, le 09/07/2024**
- **Comptes dans le document** — `Prévention spécialisée` **0** · `dernière publication` / `Dernières publications` / `Dernière publication` **0** · `aucune nouvelle RBPP` **0** · `Rss2.jsp?id=p_3081452` **3**
- **Comptes dans le prompt** — `p_3081656` **2** · `AUCUNE DÉLÉGATION À UN SOUS-AGENT` **1** · `DERNIER MESSAGE que tu écris` **1**
- **Niveau d'activité annoncé** par les six éditions de la série, lu dans chaque `.docx` — c'est la mesure qui a établi le compte de **trois** semaines
- **Contrôles rejoués** sous `env -i`, un par un : `controle_decompte.py`, `controle_edition_precedente.py`, `controle_livrable_du_job.py`, `controle_noms_propres.py`, `controle_attributions.py`, puis l'intégrité du `.docx` et l'Étape 7.6 bis à la main
- **㊳ bis sur les cinq éditions** de la série, séquentiellement — c'est la mesure de l'effet du bloc du 27/12

### Ce que STANDARD n'a pas interrogé

- **Les quatre pages `/jcms/` elles-mêmes, et c'est le cœur du sujet** : elles rendent 403, donc **rien** de ce que le document en dit ne peut être confronté à elles — ni la tenue de la réunion du 8 décembre, ni l'état de la rubrique Contribuer, ni l'agenda des commissions. L'héritage est honnête et daté, mais il reste de l'héritage.
- **Les huit autres flux RSS de la HAS** : le prompt dit qu'elle en publie *« dix flux lisibles au curl »* et le document n'en teste que **deux**. Les huit autres n'ont été ni sondés ni recensés — l'un d'eux porte peut-être l'agenda des commissions que le 403 refuse.
- **Le mur lui-même, dans sa nature** : j'ai mesuré que les quatre adresses rendent 403 avec une chaîne TLS saine, pas **pourquoi**. Un en-tête, un `robots.txt` ou un pare-automate nommé départageraient « blocage délibéré des automates » et « panne de configuration », et les deux appellent des gestes opposés.
- **Les 40 autres entrées du flux Recommandations** : j'ai lu les fenêtres `--depuis`, pas les 50 titres. Une publication du secteur **mal datée au flux** passerait au travers des deux mesures.
- **Le compte de semaines dans les éditions antérieures au 30/11** : j'ai établi la chaîne sur six éditions, dont deux seulement portent un compte explicite. Si une édition plus ancienne portait déjà un compte, la dérive pourrait être plus ancienne que ce que je dis.

## Notes liées

- **⬅️ Précédente** · [[2026-12-21_veille_has-actualite.fiche]]
  **ses six prescriptions sont reprises une par une ci-dessus, et c'est la sixième qui est la mieux payée** : elle refusait de relever le plafond de 6,00 $ après trois dépassements de suite, au motif que *« le relever remédierait au mauvais défaut »* — ce créneau a fini à **51 %**. ⚠️ Et son faux positif de l'axe ② s'est **rejoué à l'identique**, par le même mécanisme : la fiche qui rapporte la question d'un contrôle est relue comme dénonçant la formulation.
- **➡️ Suivante** · édition du **lundi 04/01/2027 à 8h30**
  **cinq points, par ordre de gravité.** ① **Le compte de semaines est corrigé le 28/12/2026** — la note dit désormais « Troisième ». Si la fenêtre 29/12-04/01 est creuse elle aussi, le compte juste est **quatre**, et il peut être repris du chiffre de cette édition, qui est maintenant juste. ⚠️ **Et reprendre les libellés d'origine au journal des corrections de cette édition** plutôt qu'à la source : c'est de là que l'axe ① de `controle_edition_precedente.py` tire sa matière. ② **Le prompt nomme toujours `p_3081656` sans dire qu'il est gelé depuis juillet 2024** : c'est un geste sur le prompt, pas sur le document, et il économiserait une sonde par semaine. ③ **Re-sonder le mur** : quatrième semaine consécutive de 403 ; s'il tombe, reprendre les dates sur les pages et le dire. ④ **Le run publie par son propre chemin** et les trois planchers de `run_job.sh` ne gouvernent rien — à traiter dans le garde, pas dans le prompt. ⑤ **Ne pas écrire « aucune nouvelle RBPP »** sans lier le flux Recommandations : c'est le contrôle (5) de l'Étape 7.6 bis, et il est littéral.
- **🔗 Pont** · [[2026-12-28_veille_muse.fiche]]
  **les deux éditions du jour sont le même dépôt vu par ses deux extrêmes, et elles se répondent sur le seul point qui compte : qui a produit le fichier.** `rbpp-pipeline` est allé au bout — exit 0, **51 %** d'un plafond relevé la veille, 37 appels d'outil, une compaction, et il a publié son `.docx` lui-même. `muse-veille` n'a **jamais** rien produit : quatre créneaux, quatre morts sur le plafond (**112 · 101 · 109 · 106 %**), **17,0951 $ brûlés**, et son édition du 28/12 est écrite à la main. ⚠️ **Les deux portent pourtant les mêmes deux blocs de prompt**, versés le 26 et le 27/12 — donc l'interdiction de déléguer et l'exigence des compteurs au log **ne suffisent pas à faire aboutir un job**, elles retirent une cause. 🟢 **Et c'est ici que se mesure le bloc du 27/12** : `rbpp-pipeline` porte ses deux compteurs dans son log, ce qu'aucun de ses quatre créneaux précédents ne faisait.
- **🗂️ Dossier** · [[HAS-actualite_dossier.fiche]]
  **trois faits à y verser, les trois mesurés ce jour.** ① **Le mur anti-automate de la HAS sur `has-sante.fr/jcms/` dure depuis le 21/11/2026** et en est à sa **troisième semaine consécutive** de refus intégral : quatre adresses testées le 28/12, **HTTP 403 · 5 338 octets · `curl exit 0`** chacune, donc un refus du serveur et non un défaut de notre pile TLS. ② **Le flux `p_3081656` (Actualité) est gelé depuis le 09/07/2024** — une entrée, toujours la même : il ne peut servir ni d'agenda ni de source d'appels à candidatures, et le prompt du job le nomme encore sans le dire. ③ **Le flux `p_3081452` (Recommandations et guides) est la seule porte restée ouverte** : **HTTP 200, 41 525 caractères utiles, 50 entrées datées** le 28/12 — c'est sur lui, et sur lui seul, que le constat de semaine creuse peut être établi. ⛔ **Et ce qui n'y entre pas** : la cause du mur, qui n'est pas mesurée — un 403 dit qu'on est refusé, jamais pourquoi.
