#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UNE TAILLE BRUTE EST UNE PROPRIETE DE LA REQUETE, PAS DE LA PAGE — 02/12/2026.

POURQUOI. Le 02/12/2026 j'ai « corrige » un chiffre JUSTE. La veille SERAFIN-PH du jour ecrivait
que handicap.gouv.fr rend « 244 octets bruts » ; j'ai sonde la meme page, lu 5 127, et conclu que
le document se trompait. LES DEUX CHIFFRES ETAIENT JUSTES — mesures le meme jour, meme URL, meme
instant, meme faisceau de certificats, seul l'agent de navigateur changeant :

    -A "Mozilla/5.0"                    → HTTP 200 ·   244 octets · 93 caracteres utiles
    -A <l'UA d'aspirer.py, len 111>     → HTTP 200 · 5 127 octets · 93 caracteres utiles

Facteur 21 sur les octets. Le gabarit anti-automate embarque un identifiant de session et s'etoffe
avec l'UA : sa TAILLE BRUTE n'est pas une propriete de la page, c'est une propriete de la REQUETE.
La seule grandeur comparable d'un outil a l'autre est le nombre de CARACTERES UTILES — 93 dans les
deux sondes, et c'est ce chiffre qui est desormais dans le document.

⛔ ET LA CONSIGNATION DU DEPOT PORTAIT LA MEME ERREUR, DANS L'AUTRE SENS. Le 20/11/2026 j'avais vu
244 octets sur une adresse de remplacement, en avais deduit « un second gabarit plus petit », puis
RETRACTE cette deduction apres avoir remesure 6 045 octets. La retractation etait fausse : le
second gabarit EXISTE, c'est la reponse a l'UA court. Les deux mesures etaient bonnes, c'est la
comparaison qui ne valait rien.

🟢 LA REGLE, BORNEE : ① ne jamais conclure qu'un chiffre est faux en le comparant a un chiffre
obtenu par un AUTRE outil ; ② la seule grandeur citable d'une page est son compte de caracteres
utiles. Une taille brute ne se cite pas.

🛡 CE QUE CE TEMOIN GARDE — l'invariant MECANIQUE sous la regle : tous les sondeurs du depot et
tous les `-A` prescrits par les prompts portent UNE SEULE valeur. Sans elle, deux chiffres du meme
pipeline sont incomparables, et c'est exactement ce qui s'est produit : AUCUN prompt ne demande une
taille a curl (mesure : les 6 lisent `%{http_code}` seul), donc le job a mesure ses octets avec
l'UA que SON prompt prescrit, et je les ai compares a ceux d'aspirer.py.

📊 ETAT MESURE AVANT LE GESTE DU 02/12/2026 :
  · sondeurs : 7 scripts, UNE SEULE valeur (len 111), identique a l'octet — cette moitie est donc
    PREVENTIVE, et c'est dit ;
  · prompts : 11 occurrences de `-A` dans 6 prompts, DEUX valeurs distinctes — 7 courts, 4 longs.
    TROIS prompts prescrivent les DEUX, dans le meme prompt : `ai-act-veille`, `controle-livrables`
    et `neuropsychologie-lecon`. Cette moitie-la MORD, et c'est elle qui a produit l'incident.
  ⚠️ ET MON PREMIER COMPTE DISAIT « 8 courts + 3 longs » : erreur d'arithmetique de ma main sur ma
    propre table de recensement. C'est le garde par SOUSTRACTION qui l'a dit, AVANT toute ecriture,
    pas ma relecture — et il l'a dit parce qu'il comparait dans l'espace du JOUR (les guillemets
    echappes du JSON) et non dans celui du prompt decode (regle du 01/11).

⛔ L'ALIGNEMENT EST MESURE SUR UN RISQUE, PAS SUPPOSE. La commande des prompts ne lit que le CODE :
15 hotes du corpus, un par les plus cites, 30 sondes sequentielles espacees de 7 s — has-sante,
cnsa, atih, eur-lex, inserm, en.wikipedia, cnil, lafinancepourtous, iapp, digital-strategy,
artificialintelligenceact, apple, consomac, amf-france, handicap.gouv — **0 code different**.

⛔ LE PREDICAT EST STRUCTUREL, JAMAIS UNE LISTE : « tout .py de outils/scripts/ qui passe -A a un
sous-processus » et « tout `-A` d'un prompt de jobs_config.json ». Une liste de noms perime au
prochain sondeur ecrit, defaut deja paye quatre fois ici (setup_launchd.sh, rattrapage_jobs.sh, la
table dossier → job de ㊳, les categories du hook). La borne ⑦ FABRIQUE un sondeur absent du depot
et exige qu'il soit deja couvert : c'est elle, et elle seule, qui interdit d'y revenir.

⛔ L'UA EST LU PAR `ast`, JAMAIS PAR MOTIF, et ce n'est pas un rafinement : ma premiere mesure par
regex a rendu DEUX valeurs pour controle_astrologie_karmique.py (un artefact a len=2) et a RATE
non_regression/tolerance_page_morte.py. Un recensement textuel n'est pas un recensement d'appels
(27/10) — et ici il etait faux dans les deux sens a la fois.

⛔ AUCUNE PROPRIETE VIVANTE DANS LE VERDICT DES BORNES : tout est fabrique en tempfile (lecon du
17/11 — une borne dont le specimen est une propriete vivante perime toute seule). Le depot reel est
juge par le second appel du harnais, `--verdict`, pas par une borne.
"""
import ast
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # outils/scripts
NR_SH = os.path.join(RACINE, "non_regression.sh")
assert os.path.basename(RACINE) == "scripts", "RACINE mal calculee : %s" % RACINE

NON_RESOLU = "<NON RÉSOLU>"


def uas_du_source(src):
    """Rend (sonde ?, {UA}) pour un source Python, lus par `ast` et non par motif.

    Un `-A` cite dans un commentaire ou une docstring n'est PAS un appel : `ast` les ignore
    par construction, ce qu'aucun motif textuel ne sait faire (27/10).
    Un UA qu'on n'a pas su resoudre est rendu comme NON_RESOLU : il doit etre DIT, jamais tu —
    un garde satisfait par ce qu'il n'a pas pu lire est le defaut qui revient le plus ici.
    """
    try:
        arbre = ast.parse(src)
    except SyntaxError:
        return False, set()
    cst = {}
    for n in ast.walk(arbre):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            try:
                cst[n.targets[0].id] = ast.literal_eval(n.value)
            except Exception:
                pass
    sonde, vus = False, set()
    for n in ast.walk(arbre):
        if not isinstance(n, (ast.List, ast.Tuple)):
            continue
        el = n.elts
        for i, e in enumerate(el):
            if isinstance(e, ast.Constant) and e.value == "-A" and i + 1 < len(el):
                sonde = True
                suiv = el[i + 1]
                if isinstance(suiv, ast.Constant) and isinstance(suiv.value, str):
                    vus.add(suiv.value)
                elif isinstance(suiv, ast.Name) and isinstance(cst.get(suiv.id), str):
                    vus.add(cst[suiv.id])
                else:
                    vus.add(NON_RESOLU)
    return sonde, vus


def sondeurs(dossier):
    """Tout .py de <dossier> et de son non_regression/ qui passe -A a un sous-processus."""
    out = {}
    for f in sorted(glob.glob(os.path.join(dossier, "*.py"))
                    + glob.glob(os.path.join(dossier, "non_regression", "*.py"))):
        try:
            src = open(f, encoding="utf-8").read()
        except OSError:
            continue
        sonde, uas = uas_du_source(src)
        if sonde:
            out[os.path.relpath(f, dossier)] = uas
    return out


def uas_des_prompts(config):
    """Tout `-A "…"` prescrit par un prompt de jobs_config.json, par job."""
    c = json.load(open(config, encoding="utf-8"))
    jobs = c["jobs"] if isinstance(c, dict) and "jobs" in c else c
    out = {}
    for j in jobs:
        occ = re.findall(r'-A\s+"((?:[^"\\]|\\.)*)"', j.get("prompt", ""))
        if occ:
            out[j["id"]] = occ          # LA LISTE BRUTE, pas un set : un nombre doit dire ce
    return out                          # qu'il compte, et trois prompts en portaient DEUX.


def verdict(config, dossier):
    """0 si une seule valeur regne sur les sondeurs ET les prompts, 1 sinon."""
    sond = sondeurs(dossier)
    prom = uas_des_prompts(config)
    ecarts = []
    if len(sond) < 2:
        print("⚠ PERIMETRE SUSPECT : %d sondeur(s) trouve(s) dans %s — un garde sur un perimetre "
              "vide rend un vert sur rien (defaut paye 4 fois)." % (len(sond), dossier))
        return 1
    # L'UA d'aspirer.py est la REFERENCE : c'est lui qui aspire le texte que les contrles lisent.
    ref = None
    for f, uas in sond.items():
        if os.path.basename(f) == "aspirer.py" and len(uas) == 1:
            ref = next(iter(uas))
    if ref is None:
        print("⚠ aspirer.py ne declare pas un UA unique : la reference est introuvable.")
        return 1
    for f, uas in sorted(sond.items()):
        for u in sorted(uas):
            if u == NON_RESOLU:
                ecarts.append("sondeur %s : un -A dont la valeur n'a PAS pu etre lue" % f)
            elif u != ref:
                ecarts.append("sondeur %s : UA len=%d au lieu de len=%d" % (f, len(u), len(ref)))
    for j, uas in sorted(prom.items()):
        for u in sorted(set(uas)):
            if u != ref:
                ecarts.append("prompt %s : -A \"%s…\" (len=%d) au lieu de l'UA des sondeurs "
                              "(len=%d)" % (j, u[:24], len(u), len(ref)))
    brut = sum(len(v) for v in prom.values())
    dist = len({u for v in prom.values() for u in v})
    print("UA DES SONDES : %d sondeur(s) · %d prompt(s) prescrivant -A · %d occurrence(s) de -A "
          "pour %d valeur(s) distincte(s) · %d ecart(s)"
          % (len(sond), len(prom), brut, dist, len(ecarts)))
    for e in ecarts:
        print("   ⛔ %s" % e)
    if not ecarts:
        print("   → une seule valeur regne : deux chiffres d'octets du pipeline sont comparables.")
    return 1 if ecarts else 0


if "--verdict" in sys.argv:
    i = sys.argv.index("--verdict")
    cfg = sys.argv[i + 1]
    dos = sys.argv[i + 2] if len(sys.argv) > i + 2 else RACINE
    sys.exit(verdict(cfg, dos))

# ─────────────────────────── le temoin fige ───────────────────────────
LIGNE = "  %d/%d bornes de la concordance des UA"
jouees, ko = [], []


def borne(nom, cond, detail=""):
    jouees.append(nom)
    if not cond:
        ko.append(nom)
        print("  ✗ %s%s" % (nom, (" — " + detail) if detail else ""))


LONG = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126 Safari/537.36")
COURT = "Mozilla/5.0"
TMP = tempfile.mkdtemp(prefix="ua_conc_")


def depot_fab(sondeurs_sup=(), prompts=()):
    """Un faux outils/scripts/ + un faux jobs_config.json, rien de vivant dedans."""
    d = tempfile.mkdtemp(dir=TMP)
    sc = os.path.join(d, "scripts")
    os.makedirs(os.path.join(sc, "non_regression"))
    open(os.path.join(sc, "aspirer.py"), "w", encoding="utf-8").write(
        'UA = %r\ndef f(u):\n    return ["curl", "-s", "-A", UA, u]\n' % LONG)
    open(os.path.join(sc, "balayer_adresses.py"), "w", encoding="utf-8").write(
        'import subprocess\ndef g(u):\n    subprocess.run(["curl", "-A", %r, u])\n' % LONG)
    for nom, corps in sondeurs_sup:
        open(os.path.join(sc, nom), "w", encoding="utf-8").write(corps)
    cfg = os.path.join(d, "jobs_config.json")
    json.dump({"jobs": [{"id": i, "prompt": p} for i, p in prompts]},
              open(cfg, "w", encoding="utf-8"))
    return cfg, sc


def joue(sondeurs_sup=(), prompts=()):
    cfg, sc = depot_fab(sondeurs_sup, prompts)
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "--verdict", cfg, sc],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


CMD_OK = 'curl -s -o /dev/null -w "%%{http_code}" -L --max-time 20 -A "%s" "$URL"' % LONG
CMD_KO = 'curl -s -o /dev/null -w "%%{http_code}" -L --max-time 20 -A "%s" "$URL"' % COURT

# ① LE PERIMETRE DES SONDEURS N'EST PAS VIDE. Quatre fois dans ce depot un garde a rendu un vert
#    sur un perimetre qu'il n'avait jamais regarde (tolerance_page_morte 23/10, coherence_skill
#    27/10, controle_integrite_livrables 11/11, mon balayage du 21/11).
S_REELS = sondeurs(RACINE)
borne("① le perimetre des sondeurs du depot n'est pas vide",
      len(S_REELS) >= 5, "%d sondeur(s)" % len(S_REELS))
# ② une seule valeur chez les sondeurs du depot — MOITIE PREVENTIVE, et c'est dit.
VALS = sorted({u for v in S_REELS.values() for u in v})
borne("② les sondeurs du depot portent UNE SEULE valeur (preventif : 1 valeur des l'origine)",
      len(VALS) == 1, "valeurs=%r" % ([len(v) for v in VALS],))
# ③ et cette valeur est celle d'aspirer.py, l'outil qui aspire le texte que les contrles lisent.
borne("③ la valeur des sondeurs est celle d'aspirer.py",
      len(VALS) == 1 and VALS[0] == LONG, "len=%r" % ([len(v) for v in VALS],))
# ④ ACCEPTEE : un script qui sonde en IMPORTANT aspirer ne declare aucun UA et n'est PAS accuse.
#    C'est le cas de controle_noms_propres.py, mesure. Sans cette borne, le garde exigerait un UA
#    de scripts qui n'en ont pas a avoir.
IMP = 'import aspirer\ndef f(u):\n    return aspirer.aspire(u)\n'
rc4, out4 = joue(sondeurs_sup=[("par_import.py", IMP)])
borne("④ ACCEPTEE : sonder en important aspirer n'est pas declarer un UA",
      rc4 == 0 and "par_import" not in out4, "rc=%d out=%r" % (rc4, out4[-200:]))
# ⑤ ACCEPTEE : un -A dans un COMMENTAIRE n'est pas un sondeur. `ast` les ignore par construction ;
#    c'est la leçon du 27/10, et ma premiere mesure par regex l'a payee le jour meme.
COM = '# exemple : curl -A "%s" "$URL"\nX = 1\n' % COURT
rc5, out5 = joue(sondeurs_sup=[("en_commentaire.py", COM)])
borne("⑤ ACCEPTEE : un -A en commentaire n'est pas un sondeur",
      rc5 == 0 and "en_commentaire" not in out5, "rc=%d out=%r" % (rc5, out5[-200:]))
# ⑥ ACCEPTEE : ni dans une docstring.
DOC = '"""La voie qui marche : curl -A "%s" "$URL"."""\nY = 2\n' % COURT
rc6, out6 = joue(sondeurs_sup=[("en_docstring.py", DOC)])
borne("⑥ ACCEPTEE : un -A en docstring n'est pas un sondeur",
      rc6 == 0 and "en_docstring" not in out6, "rc=%d out=%r" % (rc6, out6[-200:]))
# ⑦ LA BORNE DECISIVE — un sondeur FABRIQUE, absent du depot, divergent, doit etre ATTRAPE et
#    NOMME. C'est elle, et elle seule, qui interdit de remplacer le predicat par une liste de noms.
DIV = 'def f(u):\n    return ["curl", "-A", %r, u]\n' % COURT
rc7, out7 = joue(sondeurs_sup=[("sondeur_neuf.py", DIV)])
borne("⑦ un sondeur FABRIQUE divergent est attrape et NOMME (interdit la liste)",
      rc7 == 1 and "sondeur_neuf.py" in out7 and "len=11" in out7,
      "rc=%d out=%r" % (rc7, out7[-240:]))
# ⑧ ACCEPTEE : le meme sondeur fabrique, portant le BON UA, n'est pas accuse — sans quoi ⑦
#    passerait en accusant n'importe quel fichier neuf.
CONF = 'def f(u):\n    return ["curl", "-A", %r, u]\n' % LONG
rc8, out8 = joue(sondeurs_sup=[("sondeur_neuf.py", CONF)])
borne("⑧ ACCEPTEE : un sondeur neuf CONFORME n'est pas accuse",
      rc8 == 0 and "sondeur_neuf" not in out8, "rc=%d out=%r" % (rc8, out8[-200:]))
# ⑨ UN UA NON RESOLU EST DIT, PAS TU. Un garde satisfait par ce qu'il n'a pas su lire est le
#    defaut le plus recurrent de ce depot ($SEMENCE non vide, les deux photos vides, c9 sur 128).
LOC = 'def f(u, ua):\n    return ["curl", "-A", ua, u]\n'
rc9, out9 = joue(sondeurs_sup=[("ua_variable.py", LOC)])
borne("⑨ un -A dont la valeur n'est pas lisible est DIT, jamais tu",
      rc9 == 1 and "ua_variable.py" in out9 and "n'a PAS pu etre lue" in out9,
      "rc=%d out=%r" % (rc9, out9[-240:]))
# ⑩ le perimetre des prompts est enumere depuis la config, et un prompt conforme passe.
rc10, out10 = joue(prompts=[("un-veille", "Teste l'URL : " + CMD_OK)])
borne("⑩ un prompt prescrivant l'UA des sondeurs passe, et le perimetre est imprime",
      rc10 == 0 and "1 prompt(s) prescrivant -A" in out10, "rc=%d out=%r" % (rc10, out10[-220:]))
# ⑪ LA MOITIE QUI MORD : le -A court prescrit par un prompt est refuse, et le message NOMME le job
#    et la longueur. C'est l'etat mesure du depot avant le geste du 02/12 — 8 occurrences sur 11.
rc11, out11 = joue(prompts=[("un-veille", "Teste l'URL : " + CMD_KO)])
borne("⑪ un prompt prescrivant un AUTRE UA est refuse, et le job est NOMME",
      rc11 == 1 and "prompt un-veille" in out11 and "len=11" in out11,
      "rc=%d out=%r" % (rc11, out11[-240:]))
# ⑫ L'ETAT REELLEMENT MESURE LE 02/12 : les DEUX UA dans le MEME prompt. Trois prompts du depot
#    etaient dans ce cas — ai-act-veille, controle-livrables, neuropsychologie-lecon — donc deux
#    sondes prescrites de la MEME page pouvaient rendre des octets dans un rapport de 21.
rc12, out12 = joue(prompts=[("deux-ua", "D'abord : " + CMD_OK + "\nPuis : " + CMD_KO)])
borne("⑫ les DEUX UA dans le MEME prompt sont attrapes (l'etat mesure du 02/12)",
      rc12 == 1 and "prompt deux-ua" in out12, "rc=%d out=%r" % (rc12, out12[-240:]))
# ⑬ ACCEPTEE : un prompt sans aucun -A n'est pas accuse — 0 des 6 aujourd'hui, mais un job de
#    leçon futur peut n'en avoir aucun.
rc13, out13 = joue(prompts=[("sans-sonde", "Ecris la leçon, aucune URL a tester.")])
borne("⑬ ACCEPTEE : un prompt sans -A n'est pas accuse",
      rc13 == 0 and "0 prompt(s) prescrivant -A" in out13, "rc=%d out=%r" % (rc13, out13[-220:]))
# ⑭ LE VERDICT NE S'ARRETE PAS AU PREMIER : un sondeur ET un prompt divergents sont nommes TOUS
#    LES DEUX. Un garde qui tait le second ecart fait croire qu'un seul geste suffit.
rc14, out14 = joue(sondeurs_sup=[("sondeur_neuf.py", DIV)],
                   prompts=[("un-veille", "Teste : " + CMD_KO)])
borne("⑭ un ecart de sondeur ET un ecart de prompt sont nommes tous les deux",
      rc14 == 1 and "sondeur_neuf.py" in out14 and "prompt un-veille" in out14,
      "rc=%d out=%r" % (rc14, out14[-280:]))
# ⑮ LA REFERENCE EST aspirer.py, ET SON ABSENCE EST DITE. Si lui-meme divergeait ou disparaissait,
#    le garde ne doit pas se replier en silence sur la valeur majoritaire.
SANS = tempfile.mkdtemp(dir=TMP)
os.makedirs(os.path.join(SANS, "non_regression"))
open(os.path.join(SANS, "autre.py"), "w", encoding="utf-8").write(CONF)
open(os.path.join(SANS, "encore.py"), "w", encoding="utf-8").write(CONF)
cfg15 = os.path.join(SANS, "c.json")
json.dump({"jobs": []}, open(cfg15, "w", encoding="utf-8"))
r15 = subprocess.run([sys.executable, os.path.abspath(__file__), "--verdict", cfg15, SANS],
                     capture_output=True, text=True)
borne("⑮ aspirer.py absent : la reference est DITE introuvable, pas devinee",
      r15.returncode == 1 and "reference est introuvable" in r15.stdout,
      "rc=%d out=%r" % (r15.returncode, r15.stdout[-220:]))
# ⑯ LE GARDE DU HARNAIS LIT-IL LA LIGNE QUE CE TEMOIN IMPRIME ? Le sed est LU dans non_regression.sh
#    et jamais recopie : une derive de libelle dans les DEUX cotes laisserait le lot vert (15/10,
#    repaye le 11/11). L'ancre est ASCII SANS ACCENT — la derive d'un libelle accentue a fait
#    refuser TOUS les pushs le 04/11.
m_sed = re.search(r'LU_UA=\$\(sed -n "([^"]+)"', open(NR_SH, encoding="utf-8").read())
lu = ""
if m_sed:
    lu = subprocess.run(["sed", "-n", m_sed.group(1)], input=LIGNE % (16, 17),
                        capture_output=True, text=True).stdout.strip()
borne("⑯ le motif du harnais, applique a la ligne reellement imprimee, rend le DENOMINATEUR",
      bool(m_sed) and lu == "17", "motif=%s lu=%r (17 attendu)" % (bool(m_sed), lu))
# ⑰ ET LE TEMOIN NE LAISSE RIEN DERRIERE LUI : 330 dossiers /tmp avaient fui le 17/11. Le menage
#    PUIS l'exigence — une borne posee avant le menage ne garde que l'intention.
subprocess.run(["rm", "-rf", TMP])
borne("⑰ le temoin ne laisse aucun dossier temporaire", not os.path.exists(TMP), TMP)

print(LIGNE % (len(jouees) - len(ko), len(jouees)))
sys.exit(1 if ko else 0)
