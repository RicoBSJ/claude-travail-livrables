#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
31/12/2026 — UN CORPS QUI N'EST PAS DU TEXTE NE SE COMPTE PAS EN CARACTÈRES.

Garde les deux moitiés du correctif d'`aspirer.py` :
  ① `curl` NÉGOCIE la compression (`--compressed`), donc il la décode lui-même ;
  ② et si un corps arrive quand même compressé, la DÉTECTION POSITIVE sur l'octet
     magique refuse de l'appeler « lu », au lieu de le décoder en « replace » et de
     compter la bouillie.

🔴 NÉ D'UN DÉFAUT DE NOTRE PROPRE INSTRUMENT DE MESURE, mesuré le 31/12/2026 sur
   journal-officiel.gouv.fr : le serveur a renvoyé du gzip alors que curl ne négociait
   rien, `brut.decode("utf-8", "replace")` a DÉTRUIT l'octet magique — `1f ef bf bd`
   au lieu de `1f 8b`, irrécupérable (BadGzipFile, zlib error, deflate error) — et
   `aspirer.py` a annoncé « HTTP 200 · 40273 car. utiles », AU-DESSUS du plancher de
   3000, dont 17 640 caractères de remplacement.
⛔ LE PLANCHER RENDAIT DONC LE VERDICT INVERSE. Son rôle entier est de séparer « page
   lue » de « page NON lue » (règle du 12/10 : une page muette rend indiscernables une
   citation absente et une citation non lue) ; ici il disait « lue » sur des octets
   binaires. C'est la classe que ce dépôt paie en boucle — un garde satisfait par un
   état cassé — et cette fois elle touchait l'outil de mesure lui-même.

⛔ RIEN N'EST RECOPIÉ : `MAGIES` est lu par `ast` dans `aspirer.py` et l'expression de
   détection est EXTRAITE du fichier puis ÉVALUÉE (règle du 15/10 : un test qui teste une
   COPIE de la logique ne garde rien).
⛔ AUCUN RÉSEAU, AUCUN TIERS, corps FABRIQUÉS ici — donc ce lot ne peut périmer ni sur la
   panne d'un site ni sur la correction d'un livrable, ce qui a bloqué TOUS les pushs les
   15, 22 et 23/10, le 04/11 et le 22/11.
⛔ `--compressed` EST LU PAR `ast`, EN APLATISSANT LES `BinOp` : la commande du dépôt
   s'écrit `["curl", …] + CA + ["-A", UA, u]`, donc un recenseur qui n'apparie que
   `ast.List` rend ZÉRO sur un fichier qui appelle curl — défaut que j'ai commis à la
   main en mesurant l'ampleur, le 31/12, avant d'écrire ceci. Un prédicat qui ne
   reconnaît qu'une forme de ce qu'il cherche est aveugle aux autres (11/11).
⚠️ PORTÉE BORNÉE ET DITE : la borne de bout en bout — « aucun `.txt` n'est écrit » — est
   STRUCTURELLE (elle lit la branche de refus par `ast`), parce qu'un vrai bout en bout
   demanderait un serveur local et un port. Les trois sens ONT été mesurés à la main sur
   un serveur local le 31/12 (gzip annoncé → 3603 car. utiles contre 118 avant ; gzip non
   annoncé → refusé, `.brut` décompressable ; texte clair → identique), et c'est consigné.
⚠️ RÉSIDU DIT : brotli n'a PAS d'octet magique, donc un corps `br` non négocié échappe à
   la table ; c'est le compte de caractères de remplacement IMPRIMÉ qui le rend visible,
   et la borne ⑫ interdit d'en faire un seuil — un Latin-1 servi en UTF-8 en porte
   légitimement quelques-uns, et AUCUNE mesure du dépôt ne borne cette densité.
"""
import ast, pathlib, re, sys, warnings
warnings.filterwarnings("ignore", category=SyntaxWarning)

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
assert (RACINE / "jobs_config.json").exists(), \
    "RACINE mal calculée : %s (le bug payé 5 fois — tolerance_page_morte 23/10, " \
    "coherence_skill 27/10, controle_integrite_livrables 11/11, publication_appels 27/12)" % RACINE
SCRIPTS = RACINE / "outils" / "scripts"
ASP = SCRIPTS / "aspirer.py"
SRC = ASP.read_text(encoding="utf-8")

ko, jouees = [], []
def borne(n, ok, quoi, detail=""):
    jouees.append(n)
    try:
        v = ok() if callable(ok) else ok
    except Exception as e:
        v = False; detail = "%s: %s" % (type(e).__name__, e)
    if not v:
        d = detail() if callable(detail) else detail
        ko.append("%s %s%s" % (n, quoi, (" — %s" % d) if d else ""))

# ───────── ce qui est LU dans aspirer.py, jamais recopié ─────────
def elements(n, tbl=None, prof=0):
    """aplatit List, Tuple, BinOp ET LES NOMS AFFECTÉS à une liste.
    `tbl` : nom -> [(ligne, valeur)] de la portée courante. Sans elle, la forme
    `cmd = ["curl", …]` puis `run(cmd + [u])` rend ZÉRO — le défaut du 31/12/2026."""
    out = []
    if prof > 4:
        return out
    if isinstance(n, (ast.List, ast.Tuple)):
        for e in n.elts: out += elements(e, tbl, prof + 1)
    elif isinstance(n, ast.BinOp):
        out += elements(n.left, tbl, prof + 1) + elements(n.right, tbl, prof + 1)
    elif isinstance(n, ast.Constant) and isinstance(n.value, str):
        out.append(n.value)
    elif isinstance(n, ast.Name) and tbl:
        # ⛔ la DERNIÈRE affectation AVANT la ligne de l'usage : un `cmd` réaffecté plus
        #    bas ne décrit pas CET appel-ci.
        c = [(l, v) for l, v in tbl.get(n.id, []) if l <= getattr(n, "lineno", 10 ** 9)]
        if c:
            out += elements(max(c, key=lambda x: x[0])[1], tbl, prof + 1)
    elif isinstance(n, ast.Attribute):
        out.append("<%s>" % ast.unparse(n))      # os.devnull : LISIBLE sans être évalué
    return out

def _affectations(corps):
    t = {}
    for st in corps:
        if isinstance(st, ast.Assign) and isinstance(st.value, (ast.List, ast.Tuple, ast.BinOp)):
            for tg in st.targets:
                if isinstance(tg, ast.Name):
                    t.setdefault(tg.id, []).append((st.lineno, st.value))
    return t

def _collecte(node, tbl, out):
    """descend en maintenant la portée : une FONCTION a la SIENNE."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        loc = dict(tbl); loc.update(_affectations(node.body))
        for ch in node.body: _collecte(ch, loc, out)
        return
    if isinstance(node, ast.Call) and lanceur(node):
        out.append((node, tbl))
    for ch in ast.iter_child_nodes(node):
        _collecte(ch, tbl, out)

# ⛔ UN SONDEUR EST UN FICHIER QUI *LANCE* CURL, PAS UN FICHIER QUI ÉCRIT LE MOT.
#    Sans cette restriction, ce témoin S'ACCUSE LUI-MÊME : ses bornes fabriquées CITENT des
#    commandes curl pour en parler, et le recensement les lisait comme des sondes — la
#    coquille citée qui s'immunise elle-même (27/10), ici à l'envers. Mesuré le 31/12/2026 :
#    il rendait 14 appels pour 9 réels et refusait le push sur corps_compresse.py.
LANCEURS = ("run", "Popen", "check_output", "check_call", "call", "popen", "system")

def lanceur(node):
    """-> True quand CET appel exécute un processus (subprocess.run, run, Popen…)."""
    f = node.func
    nom = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
    return nom in LANCEURS

def corps_jete(v):
    """-> True quand la commande envoie le corps à la poubelle : `-o` suivi de devnull.
    ⛔ POSITIONNEL, jamais « devnull apparaît quelque part » : un appel qui NOMME
       /dev/null ailleurs lit quand même son corps."""
    for i, e in enumerate(v[:-1]):
        if e == "-o" and ("devnull" in v[i + 1] or v[i + 1] == "/dev/null"):
            return True
    return False

def args_curl(src, lire_seulement=False):
    """rend les listes d'arguments de tout appel qui passe 'curl' — BinOp ET noms affectés.
    ⛔ La table des affectations est PAR PORTÉE : deux fonctions d'un même fichier portent
       un `cmd` homonyme, et une table de module leur attribuerait la MÊME commande, la
       dernière écrite. Défaut commis à la main le 31/12/2026 EN MESURANT L'AMPLEUR : il
       donnait à `car_utiles` la commande de l'autre fonction, donc il aurait accusé un
       fichier CONFORME.
    `lire_seulement` écarte les appels qui jettent le corps (`-o os.devnull`) : ils ne
       décodent rien, donc la compression ne les concerne pas — 1 appel sur 9 au dépôt."""
    out = []
    a = ast.parse(src)
    mod = _affectations(a.body)
    for ch in a.body:
        _collecte(ch, mod, out)
    lots, vus = [], set()
    for node, tbl in out:
        if id(node) in vus:
            continue
        for x in list(node.args) + [k.value for k in node.keywords]:
            v = elements(x, tbl)
            if "curl" in v:
                vus.add(id(node))
                if not (lire_seulement and corps_jete(v)):
                    lots.append(v)
    return lots

def magies(src):
    """lit la table MAGIES par ast, où qu'elle vive dans l'arbre"""
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Assign) and any(
                getattr(t, "id", "") == "MAGIES" for t in node.targets):
            return ast.literal_eval(node.value)
    return None

def expr_detection(src):
    """EXTRAIT l'expression de détection — jamais une copie.
    Elle vit dans le CORPS de compresse(), hissé au niveau module le 31/12 pour que les
    quatre autres sondeurs l'IMPORTENT au lieu de recopier la table."""
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.FunctionDef) and node.name == "compresse":
            for st in node.body:
                if isinstance(st, ast.Return) and st.value is not None:
                    return ast.unparse(st.value)
    return ""

def branche_refus(src):
    """rend le corps de la branche `if enc:` lu par ast"""
    for node in ast.walk(ast.parse(src)):
        if (isinstance(node, ast.If) and isinstance(node.test, ast.Name)
                and node.test.id == "enc"):
            return ast.unparse(node)
    return ""

TABLE = magies(SRC)
LOTS  = args_curl(SRC)
EXPR  = expr_detection(SRC)
REFUS = branche_refus(SRC)

def detecte(corps):
    """joue l'expression RÉELLE d'aspirer.py"""
    # ⚠️ TOUT dans les globals : une expression generatrice cree sa propre portee et ne
    #    voit PAS le mapping de locaux — `brut` y serait un NameError (defaut a moi, 31/12,
    #    dit par la borne et non par la relecture).
    return eval(EXPR, {"next": next, "len": len, "MAGIES": TABLE, "brut": corps})

# ───────── corps FABRIQUÉS ici ─────────
import gzip as _gz
CLAIR = b"<html><body>" + b"<p>Du texte francais tout a fait ordinaire.</p>" * 40 + b"</body></html>"
GZIP  = _gz.compress(CLAIR)

# ───────── les bornes ─────────
borne("\u2460", lambda: isinstance(TABLE, tuple) and len(TABLE) >= 6,
      "MAGIES n'est pas lue dans aspirer.py", lambda: "lu : %r" % (TABLE,))
borne("\u2461", lambda: all(isinstance(m, bytes) and m and isinstance(n, str) and n
                           for m, n in TABLE),
      "une entree de MAGIES n'est pas (bytes non vide, nom)")
borne("\u2462", lambda: bool(LOTS) and any("--compressed" in v for v in LOTS),
      "curl ne negocie PAS la compression (--compressed absent des arguments)",
      lambda: "lots lus : %r" % (LOTS,))
borne("\u2463", lambda: all("--compressed" in v for v in LOTS),
      "un appel curl d'aspirer.py reste sans --compressed")
borne("\u2464", lambda: bool(EXPR),
      "l'expression de detection n'a pas ete EXTRAITE : la borne testerait une copie")

borne("\u2465", lambda: detecte(GZIP) == "gzip", "un corps gzip n'est pas detecte")
borne("\u2466", lambda: detecte(b"BZh91AY&SY" + b"\x00" * 30) == "bzip2",
      "un corps bzip2 n'est pas detecte")
borne("\u2467", lambda: detecte(b"\x28\xb5\x2f\xfd" + b"\x00" * 30) == "zstd",
      "un corps zstd n'est pas detecte")
borne("\u2468", lambda: detecte(b"\x78\x9c" + b"\x00" * 30) == "zlib",
      "un corps zlib 78 9c n'est pas detecte")
borne("\u2469", lambda: detecte(b"\x78\xda" + b"\x00" * 30) == "zlib",
      "un corps zlib 78 da n'est pas detecte")
borne("\u246a", lambda: detecte(b"PK\x03\x04" + b"\x00" * 30) == "zip",
      "un conteneur zip n'est pas detecte")

# ACCEPTÉES — chacune interdit un elargissement
borne("\u246b", lambda: detecte(CLAIR) == "",
      "ACCEPTEE : une page HTML claire est ACCUSEE")
borne("\u246c", lambda: detecte(b"xylophone et autres mots en x") == "",
      "ACCEPTEE : un corps commencant par 'x' est accuse — l'octet 0x78 SEUL ne suffit pas")
borne("\u246d", lambda: detecte(b"") == "",
      "ACCEPTEE : un corps VIDE accuse quelque chose — la detection doit etre POSITIVE")
borne("\u246e", lambda: detecte(
          "<html><body>caf\ufffd et cr\ufffdme br\ufffdl\ufffde</body></html>".encode("utf-8")) == "",
      "ACCEPTEE : un corps portant des caracteres de remplacement est REFUSE — "
      "c'est le Latin-1 servi en UTF-8, et aucune mesure ne borne cette densite")
def corps_aspire():
    """la source de la seule fonction aspire() — l'ordre des branches s'y juge, pas au fichier"""
    for node in ast.walk(ast.parse(SRC)):
        if isinstance(node, ast.FunctionDef) and node.name == "aspire":
            return ast.unparse(node)
    return ""
ASPIRE = corps_aspire()
borne("\u246f", lambda: bool(ASPIRE) and 0 <= ASPIRE.find("%PDF") < ASPIRE.find("compresse(brut)"),
      "ACCEPTEE : DANS aspire(), la branche PDF ne precede plus l'appel au detecteur — un PDF "
      "serait pris pour un conteneur au lieu d'etre signale comme PDF",
      lambda: "PDF a %d, detecteur a %d" % (ASPIRE.find("%PDF"), ASPIRE.find("compresse(brut)")))

# la branche de refus fait bien ce qu'elle annonce
borne("\u2470", lambda: bool(REFUS) and "return" in REFUS,
      "la branche de refus ne rend pas la main : le .txt serait ecrit quand meme")
borne("\u2471", lambda: "ftxt" not in REFUS,
      "la branche de refus ecrit un .txt : quelque chose pourrait etre apparie contre "
      "une lecture qui n'a pas eu lieu")
borne("\u2472", lambda: "'wb'" in REFUS or '"wb"' in REFUS,
      "la branche de refus n'ecrit pas les octets BRUTS : le corps ne serait plus "
      "decompressable a la main")
borne("\u2473", lambda: re.search(r'perdus = txt\.count\("\\ufffd"\)', SRC) is not None
                        and "abime" in SRC,
      "le compte de caracteres de remplacement n'est plus imprime : c'est le seul signal "
      "visible pour ce que la table d'octets magiques ne couvre pas (brotli)")

# ───────── recensement NON BLOQUANT des autres sondeurs ─────────
AUTRES = []
for p in sorted(SCRIPTS.glob("*.py")) + sorted(SCRIPTS.glob("non_regression/*.py")):
    if p.name == "aspirer.py":
        continue
    try:
        s = p.read_text(encoding="utf-8")
        lots = args_curl(s, lire_seulement=True)
    except (SyntaxError, OSError):
        continue
    if not (lots and ".decode(" in s):
        continue
    manque = []
    if not all("--compressed" in v for v in lots):
        manque.append("--compressed")
    if "compresse" not in s:
        manque.append("le detecteur partage")
    if manque:
        AUTRES.append("%s (%s)" % (p.name, " et ".join(manque)))

# ⛔ BLOQUANT depuis le 31/12/2026, et c'est la regle du 11/11 appliquee telle quelle : a
#    0 orphelin, laisser le recensement non bloquant garantissait qu'il repourrisse. Il ne
#    juge AUCUN contenu — il juge si un sondeur negocie la compression et partage le
#    detecteur —, donc il ne deroge pas au 14/10.
borne("\u3251", lambda: AUTRES == [],
      "un sondeur decode un corps sans negocier la compression ou sans le detecteur partage",
      lambda: ", ".join(AUTRES))
# ⛔ UNE SEULE table dans tout le depot : quatre copies deriveraient en silence, classe deja
#    payee par le plancher de 3 000 porte par cinq fichiers.
def tables():
    n = 0
    for p in sorted(SCRIPTS.glob("*.py")) + sorted(SCRIPTS.glob("non_regression/*.py")):
        try: a = ast.parse(p.read_text(encoding="utf-8"))
        except (SyntaxError, OSError): continue
        for node in ast.walk(a):
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "MAGIES"
                                                    for t in node.targets):
                n += 1
    return n
borne("\u3252", lambda: tables() == 1,
      "la table des octets magiques est definie plusieurs fois — une seconde implementation "
      "deriverait en silence", lambda: "%d definition(s)" % tables())
# ⛔ STRUCTUREL, jamais une liste de quatre noms : tout fichier qui APPELLE compresse() doit
#    l'IMPORTER d'aspirer, sinon il leve NameError a l'execution. Une liste figee se perimerait
#    au prochain sondeur ecrit — defaut deja paye quatre fois ici.
def appelle_sans_importer():
    manque = []
    for p in sorted(SCRIPTS.glob("*.py")) + sorted(SCRIPTS.glob("non_regression/*.py")):
        if p.name in ("aspirer.py", "corps_compresse.py"):
            continue
        try: a_ = ast.parse(p.read_text(encoding="utf-8"))
        except (SyntaxError, OSError): continue
        appelle = any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "compresse"
                      for n in ast.walk(a_))
        if not appelle:
            continue
        importe = any(isinstance(n, ast.ImportFrom) and n.module == "aspirer"
                      and any(al.name == "compresse" for al in n.names) for n in ast.walk(a_))
        if not importe:
            manque.append(p.name)
    return manque
borne("\u3253", lambda: appelle_sans_importer() == [],
      "un sondeur APPELLE compresse() sans l'IMPORTER d'aspirer — NameError a l'execution",
      lambda: ", ".join(appelle_sans_importer()))

# ───────── le PRÉDICAT lui-même : quatre bornes FABRIQUÉES, dites telles ─────────
# ⛔ Elles ne portent sur AUCUN fichier du dépôt : un prédicat se prouve sur des formes
#    qu'on écrit, pas sur celles qui existent aujourd'hui — sinon il est vert sur rien.
_AFF = (
    "import subprocess\n"
    "def sonde(u):\n"
    "    cmd = ['curl', '-s', '--compressed', '-o', 'f', u]\n"
    "    return subprocess.run(cmd + [u])\n")
borne("\u3255", lambda: any("curl" in v for v in args_curl(_AFF)),
      "la forme par AFFECTATION (cmd = [...] puis run(cmd + [u])) reste INVISIBLE — "
      "le defaut du 31/12/2026",
      lambda: "lots : %r" % (args_curl(_AFF),))

_DEUX = (
    "import subprocess, os\n"
    "def lit(u):\n"
    "    cmd = ['curl', '-sL', '--compressed', u]\n"
    "    return subprocess.run(cmd)\n"
    "def jette(u):\n"
    "    cmd = ['curl', '-s', '-o', os.devnull, u]\n"
    "    return subprocess.run(cmd)\n")
def _par_portee():
    L = args_curl(_DEUX)
    return len(L) == 2 and sum("--compressed" in v for v in L) == 1
# ⚠️ ELLE N'EST PAS SÉPARABLE, ET C'EST DIT (règle du 12/11) : deux mécanismes la
#    satisfont — la table PAR PORTÉE et le filtre « affectation ANTÉRIEURE à l'usage » —
#    et chacun suffit seul sur ce témoin. Mesuré sur le dépôt le 31/12/2026 : ZÉRO fonction
#    réaffecte un nom de commande (le filtre de ligne ne corrige donc rien aujourd'hui) et
#    NEUF fichiers partagent un nom entre deux fonctions, dont le `cmd` de
#    `tolerance_page_morte.py` (`car_utiles` et `code_http`) — c'est la PORTÉE qui y décide.
#    Elle garde donc la CONJONCTION, pas la portée seule, et les trois sabotages le DISENT :
#    « antériorité retirée, portée gardée » laisse le lot VERT · « portée retirée, table de
#    module RÉCURSIVE » le laisse VERT aussi, et le prédicat reste juste sur le cas réel de
#    `tolerance_page_morte.py` · seul « la résolution des Name désarmée » la fait tomber,
#    avec ㉕ et ㉗. ⚠️ Et mon premier sabotage de la portée n'a rien prouvé : il retirait le
#    `loc.update` SANS rendre la table de module récursive, donc il supprimait la résolution
#    entière au lieu de ne retirer que la portée — un sabotage qui n'implémente pas la
#    sémantique qu'il annonce ressemble à une borne qui ne mord pas (05/11).
borne("\u3256", _par_portee,
      "deux `cmd` homonymes rendent la MEME commande — ni la portee ni l'anteriorite ne "
      "tiennent, donc un fichier conforme serait accuse",
      lambda: "lots : %r" % (args_curl(_DEUX),))

borne("\u3257", lambda: len(args_curl(_DEUX, lire_seulement=True)) == 1
                         and "--compressed" in args_curl(_DEUX, lire_seulement=True)[0],
      "l'appel qui JETTE son corps (-o os.devnull) n'est pas ecarte — il ne decode rien, "
      "donc la compression ne le concerne pas",
      lambda: "lots : %r" % (args_curl(_DEUX, lire_seulement=True),))

# ACCEPTÉE : `devnull` ailleurs que derrière `-o` ne fait PAS jeter le corps — sans cette
# borne, l'exemption se lirait « le mot devnull quelque part » et tairait de vrais sondeurs.
borne("\u3258", lambda: not corps_jete(["curl", "--data", "/dev/null", "-o", "f", "u"])
                         and corps_jete(["curl", "-o", "<os.devnull>", "u"]),
      "l'exemption du corps jete n'est pas POSITIONNELLE",
      lambda: "data=%s devnull=%s" % (corps_jete(["curl", "--data", "/dev/null", "-o", "f", "u"]),
                                      corps_jete(["curl", "-o", "<os.devnull>", "u"])))

# ACCEPTÉE, et c'est la borne qui porte la restriction aux lanceurs : une liste ["curl", …]
# qui n'est passée à AUCUN lanceur n'est PAS une sonde. Sans elle, ce fichier — et tout
# témoin qui cite une commande — serait accusé par le garde qu'il porte.
_CITE = ("def parle():\n"
         "    exemple = ['curl', '-s', 'https://exemple.fr']\n"
         "    return len(exemple)\n")
borne("\u3259", lambda: args_curl(_CITE) == [],
      "une commande curl CITEE sans etre lancee est comptee comme une sonde",
      lambda: "lots : %r" % (args_curl(_CITE),))

FORMAT = "%d/%d bornes du corps compresse — un corps qui n'est pas du texte ne se compte pas en caracteres"

def autotest():
    print(FORMAT % (len(jouees) - len(ko), len(jouees)))
    for l in ko:
        print("  \u2717 %s" % l)
    if AUTRES:
        print("  \u24d8 %d autre(s) sondeur(s) decodent un corps SANS --compressed, "
              "non bloquant : %s" % (len(AUTRES), ", ".join(AUTRES)))
    else:
        print("  \u2713 aucun autre sondeur ne decode un corps sans --compressed")
    return 1 if ko else 0

# ㉑ — le sed DU HARNAIS, lu dans le harnais, applique a la ligne reellement imprimee
def borne_sed():
    H = SCRIPTS / "non_regression.sh"
    try:
        t = H.read_text(encoding="utf-8")
    except OSError:
        return False, "non_regression.sh illisible"
    m = re.search(r"LU_CMP=\$\(sed -n '([^']*)'", t)
    if not m:
        return False, "le sed LU_CMP est absent du harnais"
    import subprocess
    ligne = FORMAT % (7, 9)          # nombres FABRIQUES
    r = subprocess.run(["sed", "-n", m.group(1)], input=ligne + "\n",
                       capture_output=True, text=True)
    return r.stdout.strip() == "9", "lu='%s' pour un denominateur de 9" % r.stdout.strip()

if __name__ == "__main__":
    if "--autotest" in sys.argv:
        v, d = borne_sed()
        borne("\u3254", v, "le sed du harnais ne rend pas le DENOMINATEUR", d)
        sys.exit(autotest())
    print(__doc__)
