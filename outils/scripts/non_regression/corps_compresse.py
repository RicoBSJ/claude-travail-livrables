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
def elements(n):
    """aplatit List, Tuple ET BinOp de listes — la forme réelle de la commande du dépôt"""
    out = []
    if isinstance(n, (ast.List, ast.Tuple)):
        for e in n.elts: out += elements(e)
    elif isinstance(n, ast.BinOp):
        out += elements(n.left) + elements(n.right)
    elif isinstance(n, ast.Constant) and isinstance(n.value, str):
        out.append(n.value)
    return out

def args_curl(src):
    """rend les listes d'arguments de tout appel qui passe 'curl', BinOp comprises"""
    lots = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Call):
            for a in list(node.args) + [k.value for k in node.keywords]:
                v = elements(a)
                if "curl" in v: lots.append(v)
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
        lots = args_curl(s)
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
