#!/usr/bin/env python3
"""27/12/2026 — LE GARDE DE PUBLICATION DÉCIDE-T-IL SUR LES APPELS D'OUTIL RÉELS ?

Garde la troisième branche du garde de `run_job.sh` : le nombre d'appels d'outil lu
dans le transcript par `trace_tours.py --appels`.

🔴 POURQUOI CE TÉMOIN EXISTE À CÔTÉ DU RUNNER. `non_regression_runner.sh` couvre les
   décisions de publication sur des JSON FABRIQUÉS — mais ses dépôts jetables n'ont
   AUCUN transcript, donc `APPELS` y est toujours inconnu et la branche retombe sur
   tours OU coût. Les 17 scénarios du runner ne peuvent donc PAS exercer cette branche :
   mesuré, ils restent verts à l'identique après son ajout. Sans ce témoin, la branche
   serait verte sur rien (règle du 26/10).

⛔ RIEN N'EST RECOPIÉ : le garde et les trois constantes sont EXTRAITS de `run_job.sh`
   puis exécutés (règle du 15/10). Une copie de la logique ne garde rien.
⛔ AUCUN RÉSEAU, AUCUN TIERS, AUCUNE SESSION VIVANTE : le transcript du test est
   FABRIQUÉ en tempfile. Un témoin ancré sur une session réelle périmerait à la purge
   des transcripts et bloquerait TOUS les pushs (15, 22, 23/10, 04/11, 22/11, 16/11).
"""
import hashlib, json, os, pathlib, re, subprocess, sys, tempfile

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
assert (RACINE / "jobs_config.json").is_file(), "RACINE mal calculée : %s" % RACINE
RUN = RACINE / "outils" / "scripts" / "run_job.sh"
TRACE = RACINE / "outils" / "scripts" / "trace_tours.py"

ko, jouees = [], []
def borne(nom, cond, detail=""):
    jouees.append(nom)
    try:
        bon = bool(cond)
    except Exception as e:
        bon = False
        detail = "%s: %s" % (type(e).__name__, e)
    if not bon:
        ko.append(nom)
        print("  ✗ %s%s" % (nom, (" — %s" % detail) if detail else ""))

SRC = RUN.read_text(encoding="utf-8")

# ── les trois constantes, LUES et non recopiées ────────────────────────────────
def const(nom):
    m = re.search(r'^%s="?([0-9.]+)"?\s*$' % nom, SRC, re.M)
    return m.group(1) if m else None
TM, CM, AM = const("TOURS_MINI"), const("COUT_MINI"), const("APPELS_MINI")

borne("① les trois constantes sont LISIBLES dans run_job.sh",
      TM and CM and AM, "TOURS_MINI=%s COUT_MINI=%s APPELS_MINI=%s" % (TM, CM, AM))
borne("② APPELS_MINI est DANS la bande vide mesurée (8 ; 16) — ACCEPTEE",
      AM is not None and 8 < float(AM) < 16,
      "APPELS_MINI=%s : hors bande, le seuil n'est plus celui qu'on a mesuré" % AM)

# ── le garde, EXTRAIT puis exécuté ─────────────────────────────────────────────
d = SRC.find('      case "$TOURS" in')
f = SRC.find("      fi\n", d)
BLOC = SRC[d:f + len("      fi\n")] if d >= 0 and f > d else ""
borne("③ le garde a été EXTRAIT de run_job.sh (non recopié)",
      len(BLOC) > 400 and "APPELS_MINI" in BLOC, "%d octets extraits" % len(BLOC))

def juge(tours, cout, appels):
    """Rend 1 si le garde refuse de publier, 0 s'il publie."""
    sh = ("#!/bin/bash\nTOURS_MINI=%s\nCOUT_MINI=\"%s\"\nAPPELS_MINI=%s\n"
          "LOG=/dev/null\nATTEMPT=1\nJOB_ID=t\nSUSPECT_PARTIEL=0\n"
          'TOURS="%s"; COUT="%s"; APPELS="%s"\n%s\necho "$SUSPECT_PARTIEL"\n'
          % (TM, CM, AM, tours, cout, appels, BLOC))
    with tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False) as fh:
        fh.write(sh); p = fh.name
    try:
        r = subprocess.run(["bash", p], capture_output=True, text=True)
        return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "PLANTAGE"
    finally:
        os.unlink(p)

# ── les appels DÉCIDENT quand ils sont connus ──────────────────────────────────
CAS = [
    ("④ le run réel du 27/12 20:20 (1 tour annoncé, 66 appels) PUBLIE", "1", "5.4372", "66", "0"),
    ("⑤ 50 appels (imac 27/12) PUBLIE", "1", "4.0631", "50", "0"),
    ("⑥ 16 appels, run PEU CHER (0,50 $) PUBLIE quand même — ACCEPTEE", "1", "0.50", "16", "0"),
    ("⑦ au plancher exact (12 appels) PUBLIE", "1", "5.00", "12", "0"),
    ("⑧ juste SOUS le plancher (8 appels) REFUSE", "1", "5.00", "8", "1"),
    ("⑨ un DÉLÉGUÉ cher (1 appel, 6,17 $) est REFUSÉ MALGRÉ le coût — DECISIVE", "1", "6.1721", "1", "1"),
    ("⑩ une mort précoce (4 appels, 2,77 $) est REFUSÉE malgré le coût", "1", "2.7738", "4", "1"),
    ("⑪ un doublon (2 appels) REFUSE", "3", "0.15", "2", "1"),
]
for nom, t, c, a, att in CAS:
    r = juge(t, c, a)
    borne(nom, r == att, "rendu %s, attendu %s" % (r, att))

# ── appels INCONNUS : on retombe sur tours OU coût, à l'identique ──────────────
REPLI = [
    ("⑫ appels inconnus + coût suffisant : PUBLIE (repli) — ACCEPTEE", "1", "5.4372", "", "0"),
    ("⑬ appels inconnus + tours suffisants : PUBLIE (repli) — ACCEPTEE", "9", "0.4298", "", "0"),
    ("⑭ appels inconnus + ni l'un ni l'autre : REFUSE", "3", "0.15", "", "1"),
    ("⑮ aucune mesure du tout : REFUSE", "", "", "", "1"),
    ("⑯ appels NON NUMÉRIQUES = inconnus, jamais zéro — ACCEPTEE", "1", "5.4372", "abc", "0"),
]
for nom, t, c, a, att in REPLI:
    r = juge(t, c, a)
    borne(nom, r == att, "rendu %s, attendu %s" % (r, att))

# ── la plomberie : trace_tours.py --appels ─────────────────────────────────────
# ⛔ transcript FABRIQUÉ : aucune session vivante dans le verdict.
def faux_transcript(n_outils):
    d = tempfile.mkdtemp(prefix="tr_appels_")
    proj = pathlib.Path(d) / "projects" / "-faux-projet"
    proj.mkdir(parents=True)
    sid = "0000ffff-0000-0000-0000-00000000beef"
    lignes = []
    for i in range(n_outils):
        lignes.append(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Bash", "id": "t%d" % i, "input": {"command": "true"}}]}}))
    (proj / ("%s.jsonl" % sid)).write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return d, sid

import importlib.util
spec = importlib.util.spec_from_file_location("tt", TRACE)
tt = importlib.util.module_from_spec(spec); spec.loader.exec_module(tt)

d, sid = faux_transcript(23)
try:
    vrai = tt.dossier_transcripts
    tt.dossier_transcripts = lambda racine=None: pathlib.Path(d) / "projects" / "-faux-projet"
    borne("⑰ appels() rend le compte d'un transcript fabriqué", tt.appels(sid) == 23,
          "rendu %r, attendu 23" % tt.appels(sid))
    borne("⑱ appels() rend None — jamais 0 — pour une session absente — ACCEPTEE",
          tt.appels("session-inexistante") is None, "rendu %r" % tt.appels("session-inexistante"))
    tt.dossier_transcripts = vrai
finally:
    import shutil; shutil.rmtree(d, ignore_errors=True)
borne("⑲ le dossier fabriqué est nettoyé", not pathlib.Path(d).exists())

# ── le câblage, par RECENSEMENT D'APPELS et non textuel ────────────────────────
def code_seul(txt):
    return "\n".join(re.sub(r"#.*$", "", l) for l in txt.splitlines())
CODE = code_seul(SRC)
borne("⑳ run_job.sh passe RÉELLEMENT --appels à trace_tours.py",
      re.search(r'trace_tours\.py"?\s+"\$SESSION"\s+--appels\s+"\$APPELS_F"', CODE) is not None)
borne("㉑ le bloc de la trace ne touche toujours pas à $EXIT (borne ⑱ du 26/12)",
      "EXIT=" not in BLOC and "EXIT=" not in (
          CODE[CODE.find("trace_tours.py"):CODE.find("trace_tours.py") + 400]))
borne("㉒ le fichier temporaire des appels est NETTOYÉ",
      re.search(r'rm -f .*"\$APPELS_F"', CODE) is not None)

# ── le sed DU HARNAIS, lu et appliqué à la ligne qu'on imprime VRAIMENT ────────
# Règle du 04/11 : un garde de compte doit être essayé sur la ligne qu'il va réellement
# lire. Faux, il bloque TOUS les pushs ; inversé, il accepte tout. On LIT le sed dans
# non_regression.sh au lieu de le recopier — une copie dériverait en silence (15/10).
NR = (RACINE / "outils" / "scripts" / "non_regression.sh").read_text(encoding="utf-8")
m = re.search(r"LU_AP=\$\(sed -n '([^']+)'", NR)
LIGNE = "  %d/%d bornes du garde de publication sur les appels d'outil" % (len(jouees) + 1, len(jouees) + 1)
lu = ""
if m:
    r = subprocess.run(["sed", "-n", m.group(1)], input=LIGNE + "\n", capture_output=True, text=True)
    lu = r.stdout.strip()
borne("㉓ le sed DU HARNAIS rend le DÉNOMINATEUR de la ligne réellement imprimée",
      m is not None and lu == str(len(jouees) + 1), "lu=%r, attendu %r" % (lu, str(len(jouees) + 1)))

print("  %d/%d bornes du garde de publication sur les appels d'outil" % (len(jouees) - len(ko), len(jouees)))
sys.exit(1 if ko else 0)
