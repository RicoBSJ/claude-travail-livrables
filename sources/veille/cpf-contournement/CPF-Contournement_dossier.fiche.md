---
type: note-dossier
date_creation: 2026-12-11
veille: cpf-contournement
statut: veille-active
couverture: 2026-12-11 → en cours
tags:
  - veille/cpf-contournement
  - dossier/synthese
  - theme/decision
  - theme/financement-cpf
---

# CPF Contournement — état du dossier

Suivi de la question : **le parcours « Pratique renforcée » de Contournement est-il finançable par le Compte personnel de formation ?**

## L'essentiel en quatre lignes

**Non, pas au 11 décembre 2026 — mais l'offre existe bel et bien au catalogue de l'État.** Elle y est enregistrée depuis le **24 juin 2026**, déclarée **Active**, avec son prix de **1 960,00 € TTC** et ses **37 heures**.

**Ce qui bloque tient en deux champs du dossier déposé par l'organisme** : l'indicateur de visibilité dans le moteur est à **Non**, et l'unique session déclarée n'a **aucune date**. Ce sont des réglages de Contournement, pas une décision de l'administration.

**La chaîne réglementaire, elle, est complète** : la certification **RS6601** est éligible au CPF jusqu'au **26 avril 2029**, et l'organisme est **habilité à former** depuis le **12 juin 2026**, avec un niveau de contrôle bloquant.

**Le témoin est binaire** : la fiche publique de l'action répond **404** aujourd'hui. Le jour où elle répondra **200**, la formation sera réservable.

## Identité de l'offre

| Élément | Valeur |
|---|---|
| Intitulé déclaré | Parcours Pratique renforcée - Création d'applications internes de A à Z (Airtable, Make, Zapier, Timetonic, Notion, Chatgpt...) |
| Organisme et certificateur | CONTOURNEMENT — SIRET 88360423300030 |
| Certification | RS6601 — Numériser et optimiser un processus métier avec des outils no-code |
| Identifiant de formation | 88360423300030_FORM-PARCOURS-RENFORCE |
| Identifiant d'action | 88360423300030_ACT-PARCOURS-RENFORCE |
| Identifiant de session | 88360423300030_SES-PARCOURS-RENFORCE-01 |
| Prix | 1 633,33 € HT · **1 960,00 € TTC** · frais de certification inclus |
| Durée | **37 heures**, annoncées comme 2 mois sur le site |
| Modalité | Entièrement à distance |

## Les cinq indicateurs suivis

| Indicateur | 11/12/2026 | Valeur du jour J |
|---|---|---|
| Fiche publique de l'action | **404** `ACTION_NOT_FOUND` | 200 |
| Visibilité dans le moteur | **Non** | Oui |
| Dates de la session unique | **nulles** | renseignées |
| Présence au catalogue à distance | **absente** des 27 offres | présente |
| Dernière mise à jour du dossier | **24/06/2026 08 h 22 UTC** | date postérieure |

## Historique

| Date | Fait |
|---|---|
| 26/04/2024 | Enregistrement de la certification RS6601, pour 5 ans |
| 02/05/2024 | Début de l'éligibilité au financement |
| 15/06/2026 | France Compétences retire le SIRET 88360423300014 et ajoute le 88360423300030 |
| 12/06/2026 | Habilitation à former, état ACTIF, niveau de contrôle bloquant |
| 24/06/2026 | Création de l'action au catalogue, puis dernière mise à jour 7 minutes plus tard |
| 12/10/2026 | Première évaluation de stagiaire saisie |
| 03/11/2026 | Dernière évaluation de stagiaire saisie |
| 19/11/2026 | Dernière modification observée du catalogue, sur l'offre en téléprésentiel |
| 11/12/2026 | Première veille : offre Active mais masquée, non réservable ; les dix offres du catalogue sont dans le même état |
| 26/04/2029 | Échéance de l'enregistrement de la certification |

## Le catalogue entier, mesuré le 11/12/2026

Les dix offres CPF de Contournement, sondées une par une. **Les dix sont masquées** — visibilité à Non, fiche publique en 404, action Active.

| Offre | Visibilité | Fiche publique | Session datée | Prix TTC | Dernière MAJ |
|---|---|---|---|---|---|
| Gérer vos données, focus Airtable | Non | 404 | non | 1 200 € | aucune |
| Gérer vos données, focus Notion | Non | 404 | non | 1 450 € | aucune |
| **Parcours Pratique renforcée** | Non | 404 | non | **1 960 €** | 24/06/2026 |
| Base de données Airtable, téléprésentiel | Non | 404 | aucune session | 1 650 € | 13/07/2026 |
| Parcours Progressif | Non | 404 | non | 1 500 € | 02/10/2026 |
| Vibe coding, focus Lovable | Non | 404 | non | 1 500 € | 05/10/2026 |
| Parcours Étendu | Non | 404 | non | 1 960 € | 09/10/2026 |
| Claude Cowork | Non | 404 | **oui** | 1 700 € | 12/10/2026 |
| Concevoir et déployer avec Lovable | Non | 404 | aucune session | 1 700 € | 19/10/2026 |
| Concevoir sa solution métier, téléprésentiel | Non | 404 | **oui, 2 sessions** | 2 000 € | 19/11/2026 |

**Trois enseignements.** ① Le masquage est **général**, ce n'est pas une offre oubliée. ② Le catalogue est pourtant **entretenu** — huit mises à jour en six mois, la dernière le **19/11/2026** — donc l'immobilité de notre offre n'est pas celle de l'organisme. ③ **Les deux verrous se lèvent séparément** : deux offres ont déjà une session datée sans être visibles, donc une date posée sur notre offre serait un **signal avancé**.

## L'outil

`outils/scripts/sonde_cpf_contournement.py` — trois interrogations publiques, comparaison à `outils/scripts/reference/cpf_contournement.json`, exit 0 ou 1.

- `sonde_cpf_contournement.py` — la seule offre cible
- `sonde_cpf_contournement.py --toutes` — les dix
- `sonde_cpf_contournement.py --etat` — l'état mesuré, sans comparer
- `sonde_cpf_contournement.py --toutes --referencer` — réécrit la référence, geste explicite

Sa logique de décision est gardée par `outils/scripts/non_regression/cpf_contournement.py` — **34 bornes, serveur local, aucun tiers**. ⛔ **La sonde elle-même n'est pas câblée au harnais** : l'état du catalogue d'un tiers n'est pas une régression de ce dépôt, et un hook long tue la connexion SSH du push.

**Aucun job planifié** : la veille se relance à la main, décision du propriétaire le 11/12/2026.

## Ce qui reste à vérifier

- **Votre solde de droits CPF** et la **participation forfaitaire obligatoire** du titulaire : hors de portée, ils exigent une connexion à votre espace personnel.
- **Le document de programme** joint à l'annonce : son lien de téléchargement est signé et expire.
- **Le statut Qualiopi et le numéro de déclaration d'activité** de l'organisme : nécessairement en règle puisque l'habilitation est ACTIF, mais non lus à une source.

## Éditions

- [[2026-12-11_veille_cpf-contournement.fiche]] — première édition, état de référence
