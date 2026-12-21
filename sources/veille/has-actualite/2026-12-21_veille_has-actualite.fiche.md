---
type: fiche-document
source: 2026-12-21_veille_has-actualite.docx
date_creation: 2026-12-21
date_veille: 2026-12-21
veille: has-actualite
statut: veille-ecrite-a-la-main-run-echoue
tags:
  - veille/has-actualite
  - registre/pro
  - concept/mur-anti-automate-has-403
  - concept/flux-rss-seule-porte-restee-ouverte
  - concept/treize-entrees-un-seul-jour
  - concept/semaine-creuse-assumee
  - concept/rbpp-prevention-specialisee-janvier-2025
  - source/has
  - source/flux-rss-recommandations-et-guides
  - theme/deux-creneaux-de-decembre-pour-quinze-dollars-et-zero-fichier
  - theme/rapid-refill-breaker-trois-jobs-en-quatre-jours
  - theme/compteurs-geles-douze-logs-sept-jobs
  - theme/trente-huit-ne-lit-que-la-premiere-mesure
  - theme/rang-de-rendement-inverse-par-la-cecite-de-trente-huit
  - theme/run-qui-chasse-une-rbpp-de-vingt-trois-mois
  - theme/faux-positif-de-l-exemption-d-instrumentation
  - theme/mon-libelle-a-fait-refuser-ma-propre-note
audit: standard
publication: "oui — le créneau du lundi 21/12/2026 à 8h30 a fait DEUX tentatives pour 8,8941 $ et n'a rien publié : la première est morte SOUS son plafond (2,7738 $, 46 %, rapid_refill_breaker), la seconde a été coupée par lui (6,1203 $ pour 6,00 $, 102 %, error_max_budget_usd, exit 1), 0 contrôle tracé. Le prompt d'Étape 7 a été exécuté à la main le 21/12/2026, tous les contrôles rejoués, et le .docx déclare l'échec de son run et sa relecture hors du job : ㊳ rend Accepté (exit 0)."
---

# 2026-12-21_veille_has-actualite.fiche

Document source : [[2026-12-21_veille_has-actualite.docx]]

## Résumé

**Les deux créneaux `rbpp-pipeline` de décembre encore non servis ont coûté 15,0834 $ et n'ont produit aucun fichier.** Le 14/12, une tentative unique à **6,1893 $ pour 6,00 $, soit 103 %**. Le 21/12, **deux tentatives pour 8,8941 $** : la première **morte SOUS son plafond**, à **2,7738 $ soit 46 %**, huit tours, 215 835 ms, sur `terminal_reason=rapid_refill_breaker` avec le message d'autocompact qui se remplit trois fois de suite ; la seconde coupée par le plafond, **6,1203 $ soit 102 %**, en **deux tours** et 789 536 ms, `error_max_budget_usd`, code de sortie 1, `[git] Job en erreur — pas de commit`. **Relever le plafond n'aurait pas sauvé la première**, et c'est la mesure qui le dit : elle est morte avec 3,23 $ de marge.

**Le mode `rapid_refill_breaker` est apparu sur trois jobs différents en quatre jours, et le recensement d'hier est déjà périmé.** Mesuré sur **tous** les logs du dépôt : il figure dans **trois fichiers pour quatre occurrences** — `ai-act-veille` du 18/12 (1), `imac-veille` du 20/12 (2), `rbpp-pipeline` du 21/12 (1). La fiche de l'édition imac du 20/12, écrite hier, en comptait **deux fichiers** : ce n'est donc pas un incident isolé d'un job, c'est un mode qui se répand. ⚠️ Et il ne se lit pas comme un dépassement : les trois tentatives concernées meurent à **34 %, 65 % et 46 %** de leur plafond.

**L'autre signature, elle, touche les sept jobs du dépôt, et aucune n'avait été recensée à cette échelle.** `cache-read 10688` apparaît dans **douze logs** — `rbpp-pipeline` ×2, `neuropsychologie-lecon` ×2, `muse-veille` ×2, `imac-veille` ×2, `controle-livrables` ×2, `serafin-ph-veille` ×1, `ai-act-veille` ×1 : **les sept jobs, sans exception**. Les douze portent `in 3`, de **un à quatre tours**, et les douze sont **à 100 % ou au-dessus de leur plafond** (100 · 100 · 101 · 101 · 102 · 102 · 103 · 106 · 106 · 109 · 111 · 114 %). La tentative 2 du 21/12 en fait partie. Lire ces douze runs comme « le plafond est trop bas » serait la pire erreur : un run qui facture son plafond entier en **deux tours** et trois jetons d'entrée ne consomme pas, il bute sur autre chose.

**㊳ a menti sur le coût de ce créneau, et il l'a fait dans le sens flatteur — c'est la deuxième matérialisation en deux jours.** Il annonce `2.7738 $ / 6.00 $ (46 %) · 8 tours · success` et classe ce run **rang 1/5, le MEILLEUR rendement de la série, à 0,396 $ / 1 000 caractères**. Il ne lit que la **première** ligne `[mesure]` du log. Le coût réel du créneau est **8,8941 $**, soit **1,268 $ / 1 000 caractères** pour 7 012 caractères utiles — c'est-à-dire **le PIRE de la série**, médiane des autres 0,622. Le facteur est de **3,2**, et le rang s'inverse d'un bout à l'autre du classement. ⚠️ Il affiche de surcroît `success` comme sous-type d'une tentative que son propre log donne pour `is_error=True`.

**La fenêtre est creuse, et pour une raison lisible d'un coup d'œil : les treize entrées portent la même date.** Entre le 15/12/2026 et le 21/12/2026, le flux « Recommandations et guides » ne porte que **treize entrées, toutes mises au flux le 18/12/2026** — **douze évaluations d'actes professionnels**, dont **onze de proctologie** et une d'endomicroscopie confocale pancréatique, plus **une fiche de bon usage sur les médicaments biosimilaires**. **Aucune ne relève du champ social et médico-social.** Niveau d'activité : 🟢 calme, deuxième semaine consécutive.

**La fenêtre annoncée commence au 15/12 et non au 14/12, et ce n'est pas une approximation.** Le prompt prescrit J-7 à J, soit 14→21/12 ; le Flash Sécurité Patient du 14/12 appartient déjà à la fenêtre de l'édition du 14/12/2026, qui s'arrêtait à lui. Annoncer 15→21 et l'appliquer, c'est respecter la règle 2 — *la fenêtre annoncée doit être exacte* — sans compter deux fois la même publication.

**Les cinq prescriptions de la fiche de N-1 sont toutes honorées.** ① *Re-sonder le mur avant d'écrire* : fait, il est **inchangé** — les adresses `has-sante.fr/jcms/` rendent HTTP 403 et la même page d'accès protégé de 5 338 octets, la racine répond 200 pour 91 270 octets, le flux `p_3081452` répond 200 pour 42 564 caractères utiles. ② *Ne jamais écrire une date de publication sans dire qu'elle vient du flux* : fait, le paragraphe d'avertissement le dit et les deux lignes de rappel commencent par « Entrée au flux RSS de la HAS le … ». ③ *Le guide « grande précarité » du 03/12 reste hors fenêtre* : fait, il est au rappel et renvoie à l'édition du 14/12/2026. ④ *La RBPP « Prévention spécialisée » est au flux depuis le 16/01/2025* : fait, elle est au rappel avec sa date et la mention que le run l'a prise pour une nouveauté. ⑤ *Conserver le séparateur* : fait, et c'est toujours lui qui ferme la rubrique des sources.
📋 Fiche de N-1 : `2026-12-14_veille_has-actualite.fiche.md` · 5 point(s) prescrit(s) · 5 honoré(s) · 0 écarté(s).

**Ce que le run avait réellement cherché est consigné, parce que son dossier d'aspiration a survécu.** `/tmp/has_20261221/` contient, écrits entre 08:36 et 08:44 : le flux Recommandations, une page de l'OMEDIT Île-de-France, une **newsletter « L'Actu de la HAS » datée du 5 février 2025**, et un PDF de **917 624 octets** nommé `rbpp_prevention_specialisee_vd.pdf`. Autrement dit, le run a pris pour une nouveauté une recommandation **entrée au flux le 16 janvier 2025** et a dépensé son créneau dessus. Le dédoublonnage de l'Étape 1 ne pouvait pas l'arrêter : il porte sur les **noms de fichiers** de `sources/veille/rbpp/`, et aucune note n'a jamais été consacrée à cette RBPP.

**Tous les contrôles sortent en 0.** Intégrité : `OK — 16 liens, 35 paragraphes de texte, marge 19`. Décompte : **`COHÉRENT`**, exit 0, `✅ 2 · ⚠ 1 · ⛔ 5 · total 8` lus pour `2 ✅ ; 1 ⚠ ; 5 ⛔ ; 8 tentées` annoncés. Étape 7.6 bis : **`OK`**, exit 0. Attributions : **`0 problème bloquant`**, exit 0, **6 pages non lues**. Noms propres : exit 0 — et il est **inerte**, « aucun nom propre interrogeable, 7 écartés aux bornes ». ㊳ : **`Accepté`**, exit 0.

**La relecture d'édition sort en 0 et pose trois questions, dont une est un faux positif mesuré.** Son axe ① est **inerte** : la note du 14/12 n'a aucun journal de corrections, donc il n'y a aucune formulation dénoncée à voir revenir — `0 citation d'origine, 0 jeton distinctif`. Son axe ② signale que cette édition reprend six mots d'une formulation que la fiche de N-1 « donne pour fautive » : c'est le **titre** du guide sur le point de vue des personnes en situation de grande précarité, voisin dans la fiche du mot qui dit que l'édition du 07/12 l'avait **manqué**. La formulation n'est pas fautive, c'est le reproche qui l'est : **faux positif**, et le contrôle le dit lui-même en restant non bloquant. Son axe ③ relève **deux phrases d'absence recopiées mot pour mot** — « aucune publication du champ social & médico-social dans la fenêtre » et « aucun impact réglementaire ou opérationnel nouveau sur la fenêtre ». La question est juste et la réponse est oui : les deux ont été **revérifiées sur le flux du jour**, fenêtre 15→21/12, treize entrées, aucune du secteur.

**Deux défauts sont à moi, et c'est le contrôle qui les a dits.** ① Ma première version écrivait *« la dernière publication du secteur »* dans la rubrique des impacts : le contrôle d'Étape 7.6 bis l'a lue comme l'ouverture d'un bloc **« Dernières publications »** et a refusé la note en exigeant que les deux dates qui suivaient soient portées par leurs pages — pages qui rendent 403. **Le mécanisme avait raison, la cible était fausse.** Corrigé en nommant la chose autrement (« la publication du secteur la plus récente ») et, dans les deux notes, en faisant commencer les lignes de rappel par « Entrée au flux RSS de la HAS le … », qui est plus exact que « JJ/MM/AAAA — ». ② La passe D signale `A VERIFIER 5 338 — absente des pages citées` : **faux positif de l'exemption ㊲**, qui écarte les nombres collés à `HTTP`, à `curl` ou suivis de « caractères »/« car. », mais **pas ceux suivis d'« octets »** — or 5 338 est la taille de la page d'erreur, c'est-à-dire l'instrumentation de la note, pas son contenu.

### Avocat du diable

**Les deux notes de cette semaine passent tous les contrôles, et c'est précisément ce qui devrait inquiéter.** Elles tiennent sur **un seul fil** — le flux `p_3081452` — et tous les gardes du dépôt partent des adresses que le document **liste lui-même** : une édition future qui ne listerait plus rien, parce que le flux aurait suivi `p_3081656` dans le silence, sortirait **verte sur toutes les passes**, exactement comme celle du 07/12 sortait verte avec quatre adresses en clair et zéro relation. Le seul garde qui aurait vu quelque chose est `controle_decompte.py`, et il ne compte que la cohérence d'une liste avec elle-même. **Rien dans ce dépôt ne mesure si une veille a encore une source.**

### Requêtes passées

| Requête | Outil | Résultat mesuré |
|---|---|---|
| Flux `p_3081452` | `aspirer.py` | HTTP 200 · 42 564 car. utiles · 50 entrées |
| Fenêtre 15→21/12 dans le flux | parse RSS | **13 entrées**, toutes du 18/12 |
| Répartition des 13 | parse RSS | 12 actes (11 proctologie) + 1 fiche bon usage |
| `prevention specialisee`, pubDate | parse RSS | **16/01/2025**, pas une nouveauté |
| Flux `p_3081656` (Actualité) | `curl`, `grep -o … \| wc -l` | HTTP 200 · 3 058 o · **1 item, 09/07/2024** |
| 5 adresses `/jcms/…` de cette note | `curl` une par une, espacées | **5 × HTTP 403 · 5 × 5 338 o** |
| `rapid_refill_breaker` dans tous les logs | `grep -l` + `grep -o \| wc -l` | **3 fichiers · 4 occurrences · 3 jobs** |
| `cache-read 10688` dans tous les logs | `grep -l` | **12 logs · 7 jobs · 12 fois ≥ 100 % du plafond** |
| Dossier d'aspiration du run | `ls -la /tmp/has_20261221` | PDF de 917 624 o + page OMEDIT + newsletter de **02/2025** |
| Intégrité du `.docx` | script du prompt | OK · 16 liens · 35 ¶ · marge 19 |
| Décompte des sources | `controle_decompte.py` | **COHÉRENT**, exit 0 |
| Étape 7.6 bis | script du prompt | **REFUSÉ** puis **OK** après correction du libellé |
| Attributions | `controle_attributions.py` | **0 bloquant**, exit 0 · 6 pages non lues |
| Noms propres | `controle_noms_propres.py` | exit 0 · **aucun nom interrogeable** |
| ㊳ · ㊳ ter | `controle_livrable_du_job.py` | **Accepté** · **0,396 $/1 000 car. annoncé contre 1,268 $ réel** |

### Ce que STANDARD n'a pas interrogé

- **Le PDF `rbpp_prevention_specialisee_vd.pdf` n'a pas été ouvert.** Il pèse 917 624 octets et porte une RBPP du secteur que le dépôt n'a jamais traitée ; rien ici ne dit ce qu'il contient, seulement qu'il date de janvier 2025.
- **La cause du mode `rapid_refill_breaker` n'est pas élucidée.** `run_job.sh` ne journalise pas les commandes qu'un run exécute : les quatre occurrences restent **non imputables**, et c'est la même limite que celle relevée le 18/12 puis le 20/12.
- **La signature `cache-read 10688` n'est pas expliquée.** Douze logs, sept jobs, toujours `in 3` : le recensement est fait, le mécanisme ne l'est pas.
- **Aucune page de la HAS n'a été ouverte dans un navigateur.** Les 403 sont probablement servis à l'automate seulement ; rien ici ne le vérifie.
- **Les huit autres flux RSS annoncés par le prompt n'ont pas été trouvés.** La racine du site n'expose aucune adresse `Rss2.jsp`.

## Notes liées

- ⬅️ **Précédente** — [[2026-12-14_veille_has-actualite.fiche]]
  **ses cinq prescriptions sont honorées, et la première a changé de statut en cours de route.** Le mur qu'elle avait mesuré est **inchangé** au 21/12 ; les dates sont toutes données pour ce qu'elles sont, des mises au flux ; les deux publications hors fenêtre qu'elle signalait sont au rappel et non en actualité ; le séparateur qui rend la liste des sources lisible est conservé. 🔴 Et c'est elle qui avait trouvé la publication du secteur que l'édition du 07/12 avait manquée — le guide « grande précarité » du 03/12.
- ➡️ **Suivante** — édition du **lundi 28/12/2026 à 8h30**
  **six points.** ① **Re-sonder le mur** : si `/jcms/` répond de nouveau 200, le dire et reprendre les dates de mise en ligne sur les pages. ② **Re-sonder `p_3081656`** : s'il reste à une entrée de juillet 2024, le prompt doit cesser de le prescrire comme source des appels à candidatures. ③ **La marque d'échec posée le 21/12 à 08:48 court jusqu'au 24/12** : `TOURS_MINI=7` s'appliquera à tout rattrapage d'ici là. ④ **Ne pas reprendre « Prévention spécialisée » comme une nouveauté** : elle est au flux depuis le 16/01/2025. ⑤ **Ne pas écrire « dernière publication »** dans le corps : le contrôle d'Étape 7.6 bis lit cette formule comme l'ouverture d'un bloc « Dernières publications » et exige que les dates qui suivent soient portées par leurs pages. ⑥ **Le plafond de 6,00 $ a été crevé trois fois de suite** (30/11, 14/12, 21/12) — mais deux de ces trois runs ont des compteurs gelés et un troisième est mort à 46 % : le relever remédierait au mauvais défaut.
- 🔗 **Pont** — [[2026-12-20_veille_imac.fiche]]
  **la cécité de ㊳ sur les runs à plusieurs tentatives se matérialise pour la deuxième fois en deux jours, et dans les deux sens.** Hier, sur imac, il lisait la tentative 1 d'un créneau à trois tentatives et annonçait **0,525 $/1 000 car. quand le réel était 3,055** — facteur **5,8**, rang flatté. Aujourd'hui, sur `rbpp-pipeline`, il annonce **0,396 $ contre 1,268 $ réel** — facteur **3,2**, et il classe **meilleur de la série** un run qui en est le **pire**. ⚠️ Ce n'est plus une piste : c'est un défaut qui fausse, deux jours de suite, la seule mesure de rendement du dépôt.
- 🗂️ **Dossier** — [[HAS-actualite_dossier.fiche]]
  **à mettre à jour sur quatre points mesurés.** ① **La série a deux éditions écrites à la main le même jour**, les 14 et 21/12, après deux créneaux perdus pour **15,0834 $**. ② **Le mur anti-automate de la HAS est le fait structurant de la série depuis le 21/12/2026** : seul le flux `p_3081452` reste lisible en headless. ③ **Le régime d'adresses passe de 0 relation (30/11 et 07/12) à 21 puis 16** — et c'est la fiche du 07/12 qui l'avait prescrit. ④ **`rbpp-pipeline` n'a rien publié tout seul depuis le 16/11** : sept créneaux, dont quatre rattrapés à la main par déclaration.
