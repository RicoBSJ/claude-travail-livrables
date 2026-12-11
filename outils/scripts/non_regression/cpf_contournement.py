#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cpf_contournement.py — la sonde CPF sait-elle encore dire « réservable » ?

Garde la LOGIQUE DE DÉCISION de `outils/scripts/sonde_cpf_contournement.py` :
les trois verrous d'une offre réservable, la nomination des écarts, et les quatre
niveaux de gravité.

⛔ AUCUN TIERS, AUCUN RÉSEAU SORTANT. Les bornes de bout en bout tournent sur un serveur
   HTTP LOCAL, forme reprise de balayer_adresses.py. Ce lot ne peut donc PAS périmer sur
   la panne d'un site ni sur une décision de Contournement — contrairement aux témoins qui
   ont bloqué TOUS les pushs du dépôt les 15, 22 et 23/10, le 04/11 et le 22/11.

⛔ RIEN N'EST RECOPIÉ. La tranche de décision est EXTRAITE du script entre ses deux
   marqueurs et exécutée (règle du 15/10 : un test qui teste une COPIE de la logique ne
   garde rien).
"""
import http.server, json, os, re, shutil, socket, subprocess, sys, tempfile, threading
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent.parent.parent
SONDE = RACINE / "outils" / "scripts" / "sonde_cpf_contournement.py"
assert SONDE.is_file(), "sonde introuvable — RACINE mal calculée : %s" % RACINE

SRC = SONDE.read_text(encoding="utf-8")
PY = sys.executable or "/usr/bin/python3"

ok, ko, jouees = [], [], []
def borne(nom, cond, detail=""):
    jouees.append(nom)
    (ok if cond else ko).append(nom)
    if not cond:
        print("  ✗ %s%s" % (nom, (" — " + detail) if detail else ""))

# ── extraction de la tranche de décision ────────────────────────────────────
MARQ = "──────────────────────────────8<──────────────────────────────"
parts = SRC.split(MARQ)
tranche = parts[1] if len(parts) >= 3 else ""
# la ligne du premier marqueur se termine par « DÉCISION » : on retire ce reliquat
tranche = tranche.split("\n", 1)[1] if tranche.startswith(" DÉCISION") else tranche
g = {"__name__": "_tranche"}
erreur_exec = ""
try:
    exec(compile(tranche, "<tranche sonde>", "exec"), g)
except Exception as e:
    erreur_exec = "%s: %s" % (type(e).__name__, e)

borne("① la tranche de décision est extraite et s'exécute",
      not erreur_exec and all(k in g for k in ("CHAMPS_VERROU", "mobilisable", "ecarts", "gravite")),
      erreur_exec or "fonctions manquantes : %s" % [k for k in ("CHAMPS_VERROU", "mobilisable", "ecarts", "gravite") if k not in g])

if erreur_exec or "mobilisable" not in g:
    print("%d/%d bornes de la sonde CPF" % (len(ok), len(jouees)))
    sys.exit(1)

mobilisable, ecarts, gravite = g["mobilisable"], g["ecarts"], g["gravite"]
CHAMPS_VERROU = g["CHAMPS_VERROU"]

OUVERT = {"racine": 200, "action": 200, "visibilite": "Oui", "etat_action": "Active",
          "etat_formation": "Active", "prix_ttc": 1960.0, "heures": 37,
          "maj": "2027-01-05T09:00:00Z", "session_datee": True, "sessions": 1}
FERME = {"racine": 404, "action": 200, "visibilite": "Non", "etat_action": "Active",
         "etat_formation": "Active", "prix_ttc": 1960.0, "heures": 37,
         "maj": "2026-06-24T08:22:31.845842Z", "session_datee": False, "sessions": 1}

def var(base, **kw):
    d = dict(base); d.update(kw); return d

# ── les trois verrous ───────────────────────────────────────────────────────
borne("② les trois verrous levés = MOBILISABLE", mobilisable(OUVERT) is True)
borne("③ ACCEPTÉE : l'état réel du 11/12/2026 n'est PAS mobilisable", mobilisable(FERME) is False)
borne("④ ACCEPTÉE : racine 200 SEULE ne suffit pas",
      mobilisable(var(FERME, racine=200)) is False)
borne("⑤ ACCEPTÉE : visibilité Oui SEULE ne suffit pas",
      mobilisable(var(FERME, visibilite="Oui")) is False)
borne("⑥ ACCEPTÉE : une session datée SEULE ne suffit pas",
      mobilisable(var(FERME, session_datee=True)) is False)
borne("⑦ deux verrous sur trois ne suffisent pas",
      mobilisable(var(FERME, racine=200, visibilite="Oui")) is False
      and mobilisable(var(FERME, racine=200, session_datee=True)) is False
      and mobilisable(var(FERME, visibilite="Oui", session_datee=True)) is False)
borne("⑧ une sonde en erreur n'est JAMAIS mobilisable",
      mobilisable(var(OUVERT, erreur="la racine ne répond pas (curl 6)")) is False)
borne("⑨ un champ de verrou NON MESURÉ n'est pas mobilisable",
      mobilisable(var(OUVERT, visibilite=None)) is False
      and mobilisable(var(OUVERT, session_datee=None)) is False)
# concordance : les trois champs nommés par CHAMPS_VERROU sont bien ceux que la fonction lit
dur = []
for c in CHAMPS_VERROU:
    if mobilisable(var(OUVERT, **{c: None})) is not False:
        dur.append(c)
borne("⑩ CHAMPS_VERROU nomme exactement les champs que mobilisable() lit",
      not dur, "ces champs sont annoncés comme verrous et n'en sont pas : %s" % dur)

# ── la nomination des écarts ────────────────────────────────────────────────
borne("⑪ deux états identiques ne rendent AUCUN écart", ecarts(FERME, FERME) == [])
e = ecarts(FERME, var(FERME, prix_ttc=2100.0))
borne("⑫ un prix qui change est nommé, et lui seul",
      len(e) == 1 and e[0].startswith("prix_ttc"), repr(e))
e = ecarts(FERME, var(FERME, visibilite="Oui", racine=200, session_datee=True))
borne("⑬ trois champs qui changent sont nommés tous les trois", len(e) == 3, repr(e))
e = ecarts(FERME, var(FERME, visibilite=None))
borne("⑭ ACCEPTÉE : un champ mesuré à None est dit NON MESURÉ, pas égal",
      len(e) == 1 and "NON MESURÉ" in e[0], repr(e))
e = ecarts(FERME, {"erreur": "les sessions ne répondent pas (curl 28)"})
borne("⑮ une sonde impossible rend UNE ligne qui le dit, et rien d'autre",
      len(e) == 1 and e[0].startswith("sonde IMPOSSIBLE"), repr(e))
borne("⑯ un champ absent de la référence est signalé, jamais tu",
      any("absent de la référence" in x for x in ecarts({}, var(FERME))))

# ── les quatre niveaux ──────────────────────────────────────────────────────
borne("⑰ gravité INCHANGÉ quand rien ne bouge", gravite(FERME, []) == "INCHANGÉ")
borne("⑱ gravité BOUGÉ quand un champ a changé", gravite(FERME, ecarts(FERME, var(FERME, prix_ttc=9.0))) == "BOUGÉ")
borne("⑲ gravité NON MESURÉ prime sur BOUGÉ",
      gravite(var(FERME, visibilite=None), ecarts(FERME, var(FERME, visibilite=None))) == "NON MESURÉ")
borne("⑳ gravité MOBILISABLE prime sur tout",
      gravite(OUVERT, ecarts(FERME, OUVERT)) == "MOBILISABLE")

# ── bout en bout, sur un serveur LOCAL ──────────────────────────────────────
SIRET = "88360423300030"
CIBLE = re.search(r'^CIBLE\s*=\s*"([^"]+)"', SRC, re.M)
CIBLE = CIBLE.group(1) if CIBLE else "PARCOURS-RENFORCE"
ACT = re.search(r'"%s":\s*\("([^"]+)"' % re.escape(CIBLE), SRC)
ACT = ACT.group(1) if ACT else "ACT-" + CIBLE
# ⚠️ Ces deux valeurs sont LUES dans la sonde et non recopiées : le jour où elle change
#    d'offre cible, les bornes de bout en bout la suivent au lieu de tester du vide.
borne("㉑ le slug cible et son action sont LUS dans la sonde, pas recopiés",
      bool(re.search(r'^CIBLE\s*=\s*"', SRC, re.M))
      and bool(re.search(r'"%s":\s*\("' % re.escape(CIBLE), SRC)),
      "cible=%r act=%r — relecture impossible, les bornes de bout en bout porteraient sur du vide"
      % (CIBLE, ACT))

ETAT = {"visible": False, "datee": False, "prix": 1960.0, "muet": False}
PREFIXE = "/%s_FORM-%s/actions/%s_%s" % (SIRET, CIBLE, SIRET, ACT)

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _envoie(self, code, obj=None):
        corps = b"" if obj is None else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)
    def do_GET(self):
        if ETAT["muet"]:
            self.close_connection = True
            return
        chemin = self.path.split("?")[0]
        if chemin == PREFIXE:
            return self._envoie(200 if ETAT["visible"] else 404,
                                {"ok": 1} if ETAT["visible"] else {"functionnalKey": "ACTION_NOT_FOUND"})
        if chemin == PREFIXE + "/action":
            return self._envoie(200, {
                "indicateurVisibiliteMoteur": "Oui" if ETAT["visible"] else "Non",
                "libelleEtatAction": "Active", "dureeApprentissage": 37,
                "dateDerniereMAJAction": "2026-06-24T08:22:31.845842Z",
                "formation": {"libelleEtatFormation": "Active"},
                "listeFraisPedagogiques": [{"fraisTtc": ETAT["prix"], "fraisHt": 1633.33}]})
        if chemin == PREFIXE + "/sessions":
            per = {"startDate": "2027-02-01", "endDate": "2027-02-04"} if ETAT["datee"] else {"startDate": None, "endDate": None}
            return self._envoie(200, [{"sessionNumber": "S1", "period": per}])
        return self._envoie(404, {"functionnalKey": "NOT_FOUND"})

srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:%d" % srv.server_address[1]

tmp = Path(tempfile.mkdtemp(prefix="cpf_temoin_"))
REF = tmp / "ref.json"
REF.write_text(json.dumps({"releve_le": "2026-12-11", "offres": {CIBLE: {
    "form": CIBLE, "act": ACT, "racine": 404, "action": 200, "visibilite": "Non",
    "etat_action": "Active", "etat_formation": "Active", "prix_ttc": 1960.0,
    "heures": 37, "maj": "2026-06-24T08:22:31.845842Z",
    "session_datee": False, "sessions": 1}}}, ensure_ascii=False), encoding="utf-8")

def lance(ref=None, extra=()):
    cmd = [PY, str(SONDE), "--base", BASE, "--reference", str(ref or REF)] + list(extra)
    r = subprocess.run(cmd, capture_output=True, text=True,
                       env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin"})
    return r.returncode, r.stdout + r.stderr

code, sortie = lance()
borne("㉒ bout en bout : l'état de référence rend exit 0 et le dit",
      code == 0 and "Rien n'a changé" in sortie, "exit=%d %s" % (code, sortie[-300:]))

ETAT.update(visible=True, datee=True)
code, sortie = lance()
borne("㉓ bout en bout : les trois verrous levés rendent exit 1 et MOBILISABLE",
      code == 1 and "MOBILISABLE" in sortie, "exit=%d %s" % (code, sortie[-300:]))

ETAT.update(visible=True, datee=False)
code, sortie = lance()
borne("㉔ ACCEPTÉE : visible mais sans date n'est PAS mobilisable, et c'est dit BOUGÉ",
      code == 1 and "MOBILISABLE" not in sortie and "BOUGÉ" in sortie,
      "exit=%d %s" % (code, sortie[-300:]))

ETAT.update(visible=False, datee=False, prix=2100.0)
code, sortie = lance()
borne("㉕ un prix qui bouge est signalé sans déclarer mobilisable",
      code == 1 and "prix_ttc" in sortie and "MOBILISABLE" not in sortie,
      "exit=%d %s" % (code, sortie[-300:]))
ETAT["prix"] = 1960.0

ETAT["muet"] = True
code, sortie = lance()
borne("㉖ DÉTECTION POSITIVE : un service muet refuse, il ne rend pas « inchangé »",
      code == 1 and "Rien n'a changé" not in sortie,
      "exit=%d %s" % (code, sortie[-300:]))
ETAT["muet"] = False

VIDE = tmp / "vide.json"
VIDE.write_text('{"offres": {}}', encoding="utf-8")
code, sortie = lance(ref=VIDE)
borne("㉗ une référence VIDE refuse — un périmètre vide rendrait un vert sur rien",
      code == 1 and "VIDE" in sortie, "exit=%d %s" % (code, sortie[-300:]))

ABS = tmp / "absente.json"
code, sortie = lance(ref=ABS)
borne("㉘ une référence illisible refuse en le disant",
      code == 1 and "illisible" in sortie, "exit=%d %s" % (code, sortie[-300:]))

code, sortie = lance(extra=["--referencer"])
borne("㉙ --referencer sans --toutes refuse : une référence partielle rendrait un vert",
      code == 1 and "--toutes" in sortie, "exit=%d %s" % (code, sortie[-300:]))

# ── la RACINE du script, et la référence réelle ─────────────────────────────
# ⚠️ On n'en COMPTE PAS les .parent : mon premier jet en exigeait deux et accusait un
#    script juste (la sonde vit dans outils/scripts/, il en faut trois). On EXÉCUTE le
#    calcul tel qu'il est écrit, et on vérifie qu'il retombe sur la racine du dépôt —
#    c'est le bug de RACINE que ce dépôt a déjà payé quatre fois.
m = re.search(r'^RACINE\s*=\s*(Path\(__file__\)\.resolve\(\)(?:\.parent)+)', SRC, re.M)
racine_calc = None
if m:
    gg = {"Path": Path, "__file__": str(SONDE)}
    try:
        racine_calc = eval(m.group(1), gg)
    except Exception:
        racine_calc = None
borne("㉚ la RACINE calculée par la sonde retombe sur la racine du dépôt",
      racine_calc is not None and (racine_calc / "outils" / "scripts" / SONDE.name).is_file()
      and (racine_calc / "jobs_config.json").is_file(),
      "RACINE calculée = %r" % (str(racine_calc) if racine_calc else None))
REF_REELLE = RACINE / "outils" / "scripts" / "reference" / "cpf_contournement.json"
try:
    d = json.loads(REF_REELLE.read_text(encoding="utf-8"))
    n = len(d.get("offres") or {})
except Exception:
    n = 0
borne("㉛ la référence réelle existe et porte les dix offres du catalogue", n == 10,
      "%d offre(s) dans %s" % (n, REF_REELLE))
slugs_src = set(re.findall(r'^\s{4}"([A-Z0-9-]+)":\s*\("', SRC, re.M))
borne("㉜ les offres de la référence sont exactement celles que la sonde connaît",
      slugs_src and slugs_src == set((d.get("offres") or {}).keys()) if n else False,
      "sonde=%s référence=%s" % (sorted(slugs_src), sorted((d.get("offres") or {}).keys()) if n else []))

# ── le garde de compte du harnais lit-il la ligne que ce témoin imprime VRAIMENT ?
# ⚠️ Mon premier jet de ce sed s'ancrait sur « .* » : la ligne commence en colonne 1, donc
#    il ne lisait RIEN et le harnais refusait un lot SAIN — le défaut du 04/11 sur
#    ATTENDU_CT, refait. Le sed est LU dans non_regression.sh, jamais recopié : une dérive
#    dans les deux laisserait ce lot vert (règle du 15/10, payée le 11/11 sur ma borne ⑩).
LIGNE = "%d/%d bornes de la sonde CPF — une offre n'est réservable que si les TROIS verrous sont levés" % (len(ok) + 1, len(jouees) + 1)
HARN = (RACINE / "outils" / "scripts" / "non_regression.sh").read_text(encoding="utf-8")
msed = re.search(r"LU_CPF=\$\(sed -n '([^']+)'", HARN)
lu = ""
if msed:
    p = subprocess.run(["sed", "-n", msed.group(1)], input=LIGNE + "\n",
                       capture_output=True, text=True)
    lu = p.stdout.strip()
borne("㉞ le sed du harnais lit le DÉNOMINATEUR sur la ligne réellement imprimée",
      bool(msed) and lu == str(len(jouees) + 1),
      "sed=%r lu=%r attendu=%r" % (msed.group(1) if msed else None, lu, str(len(jouees) + 1)))

srv.shutdown()
shutil.rmtree(tmp, ignore_errors=True)
borne("㉝ le témoin ne laisse aucun dossier temporaire derrière lui", not tmp.exists(), str(tmp))

print("%d/%d bornes de la sonde CPF — une offre n'est réservable que si les TROIS verrous sont levés"
      % (len(ok), len(jouees)))
sys.exit(1 if ko else 0)
