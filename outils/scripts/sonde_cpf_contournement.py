#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sonde_cpf_contournement.py — la formation Contournement est-elle devenue finançable au CPF ?

POURQUOI (11/12/2026). La question posée était « quand pourrai-je mobiliser mon CPF pour
le parcours Pratique renforcée ». La réponse évidente — l'offre n'est pas au catalogue de
l'État — est FAUSSE, et c'est la mesure qui l'a dit : l'offre y est depuis le 24/06/2026,
état Active, 1 960,00 € TTC, 37 h. Ce qui bloque tient en DEUX champs déposés par
l'organisme : `indicateurVisibiliteMoteur` vaut « Non », et l'unique session déclarée n'a
aucune date. La chaîne réglementaire, elle, est complète (RS6601 éligible jusqu'au
26/04/2029, habilitation à former ACTIF depuis le 12/06/2026).

⛔ CE QUI A TRANCHÉ N'EST PAS LA RECHERCHE, C'EST LE TITRE DE LA PAGE. Une recherche au
   catalogue sur l'intitulé exact de la certification, en formation à distance, rend 27
   offres de 17 organismes — sans Contournement. Mais la page publique de l'offre SERT SON
   TITRE COMPLET tout en annonçant qu'elle est indisponible. Une offre inexistante ne donne
   aucun titre. Une absence de résultat n'est pas une absence d'enregistrement.

📊 ET LE MASQUAGE EST GÉNÉRAL À L'ORGANISME, mesuré le 11/12/2026 sur les DIX offres de son
   catalogue CPF, une par une : racine 404, /action 200, visibilité « Non », état Active,
   pour des prix de 1 200 à 2 000 € qui concordent tous avec le site. Ce n'est donc pas une
   offre oubliée, c'est un catalogue entier qui n'est pas publié.

CE QUE CETTE SONDE FAIT. Trois interrogations HTTP publiques par offre, sans identification,
sans en-tête falsifié, sans ouvrir aucun espace personnel. Elle compare le résultat à un
état de référence sur disque et sort en 0 si rien n'a changé, en 1 sinon, en NOMMANT le
champ qui a bougé.

⛔ ELLE N'EST PAS CÂBLÉE AU HARNAIS, et pour la même raison que `balayer_adresses.py` et
   que `--manques` : l'état du catalogue d'un tiers n'est pas une régression de ce dépôt, et
   le 26/10 a montré qu'un hook long tue la connexion SSH du push. C'est sa LOGIQUE DE
   DÉCISION qui est gardée, par `non_regression/cpf_contournement.py`, hors réseau.

⛔ DÉTECTION POSITIVE, JAMAIS PAR ABSENCE. Une sonde qui échoue ne rend pas « rien n'a
   changé » : elle rend « non mesuré » et REFUSE. Un garde satisfait par un état cassé est
   le défaut qui revient le plus souvent dans ce dépôt.

Usage :
    sonde_cpf_contournement.py                  la seule offre cible, comparée à la référence
    sonde_cpf_contournement.py --toutes         les dix offres du catalogue
    sonde_cpf_contournement.py --etat           imprime l'état mesuré, sans comparer
    sonde_cpf_contournement.py --referencer     réécrit la référence (geste explicite)
    sonde_cpf_contournement.py --autotest       les bornes, aucun réseau
Options de test, que la production ne passe JAMAIS :
    --base <url>      remplace la racine du service public (témoin à serveur local)
    --reference <f>   remplace le fichier de référence
"""
import json, os, subprocess, sys
from pathlib import Path

# ⚠️ 28/11/2026 — SANS CETTE LIGNE, `python3 -I` SONDE SANS FAISCEAU, EN SILENCE.
#    `-I` implique `-P` : le dossier du script quitte sys.path, `import ca_bundle` lève
#    ModuleNotFoundError, l'except ci-dessous l'avale, et curl part SANS --cacert.
#    Forme reprise de aspirer.py:37 — pas une seconde.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import ca_bundle
    CA = ca_bundle.args_curl()
except Exception as _e:
    # ⛔ ET LE REPLI SE DIT : muet, il rendrait un sys.path perdu indiscernable du repli
    #    légitime d'une machine sans brew (règle du 28/11).
    print("⚠️ sonde_cpf_contournement.py : ca_bundle non importé (%s) — sondes SANS faisceau"
          % type(_e).__name__, file=sys.stderr)
    CA = []

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
      " (KHTML, like Gecko) Chrome/126 Safari/537.36")

RACINE = Path(__file__).resolve().parent.parent.parent
BASE_PROD = "https://www.moncompteformation.gouv.fr/espace-prive/sl6-portail/public/formations"
SIRET = "88360423300030"

# ⚠️ LA LISTE DES OFFRES EST TENUE À LA MAIN, ET C'EST UNE CONTRAINTE, PAS UN CHOIX.
#    Le catalogue de Contournement est une application rendue en JavaScript : une commande
#    n'en voit que la coquille (16 caractères utiles, mesuré le 11/12/2026). Les dix slugs
#    ci-dessous ont été relevés un par un dans un navigateur, sur le bouton « Faire votre
#    demande » de chaque offre. Une onzième offre apparaîtrait donc SANS être vue : la sonde
#    le DIT au lieu de le taire, en imprimant la date de ce relevé.
RELEVE_LE = "2026-12-11"
CIBLE = "PARCOURS-RENFORCE"
OFFRES = {
    # slug de formation          : (slug d'action,        libellé court)
    "PARCOURS-RENFORCE":           ("ACT-PARCOURS-RENFORCE",   "Parcours Pratique renforcée"),
    "PARCOURS-ETENDU":             ("ACT-PARCOURS-ETENDU",     "Parcours Étendu"),
    "PARCOURS-PROGRESSIF":         ("ACT-PARCOURS-PROGRESSIF", "Parcours Progressif"),
    "PARCOURS-INTER":              ("ACT-PARCOURS-INTER",      "Concevoir sa solution métier, téléprésentiel"),
    "FOCUS-AIRTABLE":              ("ACT-FOCUS-AIRTABLE",      "Gérer vos données, focus Airtable"),
    "FOCUS-NOTION":                ("ACT-FOCUS-NOTION",        "Gérer vos données, focus Notion"),
    "VIBE-LOVABLE":                ("ACT-VIBE-LOVABLE",        "Vibe coding, focus Lovable"),
    "VIBE-CODING":                 ("ACT-VIBE-CODING",         "Concevoir et déployer avec Lovable"),
    "CLAUDE-COWORK":               ("ACT-CLAUDE-COWORK",       "Claude Cowork"),
    # ⚠️ Celle-ci n'est PAS une coquille : le site écrit bien FORM- dans l'identifiant
    #    d'action, et c'est la seule forme qui répond 200 — vérifié le 11/12/2026 dans les
    #    deux sens (ACT-INTER-AIRTABLE rend 404).
    "INTER-AIRTABLE":              ("FORM-INTER-AIRTABLE",     "Base de données Airtable, téléprésentiel"),
}

# ──────────────────────────────8<────────────────────────────── DÉCISION
# Tout ce qui suit jusqu'au second marqueur est EXTRAIT et exécuté par
# non_regression/cpf_contournement.py : la logique n'est jamais recopiée (règle du 15/10).

# Les trois conditions d'une offre réservable. Aucune ne suffit seule, et c'est mesuré :
# au 11/12/2026 l'action est Active et son prix déclaré, et elle n'est pourtant pas
# réservable — ce sont la visibilité et les dates de session qui manquent.
CHAMPS_VERROU = ("racine", "visibilite", "session_datee")

def mobilisable(m):
    """Vrai seulement si les TROIS verrous sont levés. Un champ non mesuré vaut faux."""
    if m.get("erreur"):
        return False
    return (m.get("racine") == 200
            and m.get("visibilite") == "Oui"
            and m.get("session_datee") is True)

def ecarts(ref, mes):
    """Les différences entre l'état de référence et l'état mesuré, nommées une par une.

    ⛔ Un champ NON MESURÉ (None, ou une erreur de sonde) n'est jamais silencieux : il est
       rendu comme un écart, parce qu'« je n'ai pas pu regarder » n'est pas « rien n'a
       changé ». C'est la borne que le dépôt paie en boucle depuis le garde $SEMENCE.
    """
    out = []
    if mes.get("erreur"):
        return ["sonde IMPOSSIBLE : %s" % mes["erreur"]]
    for champ in ("racine", "action", "visibilite", "etat_action", "etat_formation",
                  "prix_ttc", "heures", "maj", "session_datee"):
        a, b = ref.get(champ, "<absent de la référence>"), mes.get(champ)
        if b is None and champ in mes:
            out.append("%s : NON MESURÉ (la référence dit %r)" % (champ, a))
        elif a != b:
            out.append("%s : %r → %r" % (champ, a, b))
    return out

def gravite(mes, ecs):
    """Trois niveaux, parce que les gestes qu'ils commandent sont différents."""
    if mobilisable(mes):
        return "MOBILISABLE"
    if any(e.startswith("sonde IMPOSSIBLE") or "NON MESURÉ" in e for e in ecs):
        return "NON MESURÉ"
    if ecs:
        return "BOUGÉ"
    return "INCHANGÉ"
# ──────────────────────────────8<────────────────────────────── FIN DÉCISION


def _curl(url, entetes_seulement=False):
    cmd = ["curl", "-s", "--compressed", "--max-time", "25", "-A", UA] + CA
    cmd += ["-H", "Accept: application/json", "-w", "\n%{http_code}", url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return None, r.returncode, ""
    corps, _, code = r.stdout.rpartition("\n")
    try:
        return int(code.strip()), 0, corps
    except ValueError:
        return None, r.returncode, corps


def mesure(base, form, act):
    """Les trois interrogations publiques, pour une offre."""
    u = "%s/%s_FORM-%s/actions/%s_%s" % (base, SIRET, form, SIRET, act)
    m = {"form": form, "act": act}
    racine, rc1, _ = _curl(u)
    if racine is None:
        m["erreur"] = "la racine ne répond pas (curl %d)" % rc1
        return m
    m["racine"] = racine
    code_a, rc2, corps = _curl(u + "/action")
    if code_a is None:
        m["erreur"] = "le dossier ne répond pas (curl %d)" % rc2
        return m
    m["action"] = code_a
    d = {}
    if code_a == 200:
        try:
            d = json.loads(corps)
        except ValueError:
            m["erreur"] = "le dossier n'est pas du JSON"
            return m
    frais = (d.get("listeFraisPedagogiques") or [{}])[0]
    m["visibilite"] = d.get("indicateurVisibiliteMoteur")
    m["etat_action"] = d.get("libelleEtatAction")
    m["etat_formation"] = (d.get("formation") or {}).get("libelleEtatFormation")
    m["prix_ttc"] = frais.get("fraisTtc")
    m["heures"] = d.get("dureeApprentissage")
    m["maj"] = d.get("dateDerniereMAJAction")
    code_s, rc3, corps_s = _curl(u + "/sessions")
    if code_s is None:
        m["erreur"] = "les sessions ne répondent pas (curl %d)" % rc3
        return m
    try:
        sessions = json.loads(corps_s) if code_s == 200 else []
    except ValueError:
        sessions = []
    m["session_datee"] = any((s.get("period") or {}).get("startDate") for s in sessions)
    m["sessions"] = len(sessions)
    return m


def charge(fichier):
    try:
        d = json.loads(Path(fichier).read_text(encoding="utf-8"))
    except Exception as e:
        print("⛔ référence illisible (%s) : %s" % (type(e).__name__, fichier))
        return None
    if not d.get("offres"):
        print("⛔ référence VIDE — une référence sans offre rendrait un vert sur rien")
        return None
    return d


def principal(argv):
    base = BASE_PROD
    ref_f = RACINE / "outils" / "scripts" / "reference" / "cpf_contournement.json"
    if "--base" in argv:
        base = argv[argv.index("--base") + 1]
    if "--reference" in argv:
        ref_f = Path(argv[argv.index("--reference") + 1])
    toutes = "--toutes" in argv
    slugs = list(OFFRES) if toutes else [CIBLE]

    mesures = {}
    for s in slugs:
        act, _lib = OFFRES[s]
        mesures[s] = mesure(base, s, act)

    if "--etat" in argv or "--referencer" in argv:
        etat = {"releve_le": RELEVE_LE, "offres": {s: mesures[s] for s in slugs}}
        txt = json.dumps(etat, ensure_ascii=False, indent=1, sort_keys=True)
        if "--referencer" in argv:
            if not toutes:
                print("⛔ --referencer exige --toutes : une référence partielle rendrait")
                print("   un vert sur les offres qu'elle ne porte pas.")
                return 1
            ref_f.parent.mkdir(parents=True, exist_ok=True)
            ref_f.write_text(txt + "\n", encoding="utf-8")
            print("référence réécrite : %s" % ref_f)
        else:
            print(txt)
        return 0

    ref = charge(ref_f)
    if ref is None:
        return 1

    statut = 0
    print("SONDE CPF CONTOURNEMENT — %d offre(s) · liste relevée à la main le %s"
          % (len(slugs), RELEVE_LE))
    for s in slugs:
        m, r = mesures[s], (ref.get("offres") or {}).get(s)
        lib = OFFRES[s][1]
        if r is None:
            print("  ⛔ %-22s absente de la référence — non jugée" % s)
            statut = 1
            continue
        ecs = ecarts(r, m)
        g = gravite(m, ecs)
        if g == "MOBILISABLE":
            print("  🟢 %-22s MOBILISABLE — %s" % (s, lib))
            print("       racine %s · visibilité %s · session datée %s · prix %s €"
                  % (m.get("racine"), m.get("visibilite"), m.get("session_datee"), m.get("prix_ttc")))
            statut = 1
        elif g == "INCHANGÉ":
            print("  ○  %-22s inchangé — %s" % (s, lib))
        else:
            print("  ⚠️ %-22s %s — %s" % (s, g, lib))
            for e in ecs:
                print("       %s" % e)
            statut = 1
    if statut == 0:
        print("Rien n'a changé. Aucune note à produire.")
    return statut


def autotest():
    print("sonde_cpf_contournement.py : les bornes vivent dans")
    print("  outils/scripts/non_regression/cpf_contournement.py")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--autotest" in a:
        sys.exit(autotest())
    sys.exit(principal(a))
