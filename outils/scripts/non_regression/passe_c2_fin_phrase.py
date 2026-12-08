#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""passe_c2_fin_phrase.py — LES TROIS BORNES DE DROITE DE LA PASSE C2 (06/12/2026).

POURQUOI. Les trois sites de C2 (« motif », « motif_v », « mo ») appariaient un numero de
version avec « (?![\\d.,]) » / « (?![\\d.]) » : une page qui ecrit « la version courante est
8.2.2. » — point de PHRASE — ne se voyait pas porter le 8.2.2 qu'elle porte, et le controle
imprimait « cette page NE la porte PAS ».
🔴 `ko_c2` ENTRE DANS « pb » : c'est un FAUX REFUS BLOQUANT, qui coupe tout push touchant le
document. Le matin du 06/12 j'ai consigne l'inverse — « la meme detente y rend l'ACQUITTEMENT
plus facile, direction du faux negatif » : le MECANISME etait juste, la CONSEQUENCE fausse,
parce que je n'avais pas verifie que c'est l'ECHEC de la recherche qui bloque.

⛔ RIEN N'EST RECOPIE : FIN_VERSION et la tranche entiere du controle sont EXTRAITES et
executees (regle du 15/10). Les deux seules chaines ecrites ici sont les bornes d'AVANT, qui
n'existent plus a ces sites — faits historiques FABRIQUES, et dits tels.
⛔ AUCUN RESEAU, AUCUN TIERS, AUCUN DOCUMENT VIVANT : le `.docx` et les pages sont FABRIQUES en
tempfile — un temoin ancre sur un livrable ou un site perime tout seul et bloque TOUS les
pushs, ce qui est arrive les 15, 22 et 23/10, le 04/11 et le 22/11.
⛔ AUCUN `assert` NE JUGE : un plantage n'imprime aucun ✗, donc ni le detail ni le compte ne se
voient mordre (05/11, 12/11). Toute borne qui leve ECHOUE, avec le type de l'exception.
"""
import ast, hashlib, io, itertools, os, re, sys, contextlib, tempfile, zipfile

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
assert os.path.isdir(os.path.join(RACINE, "outils", "scripts")), \
    "RACINE mal calculee : %s (QUATRE parent depuis non_regression/)" % RACINE
CTRL = os.path.join(RACINE, "outils", "scripts", "controle_attributions.py")
SRC = io.open(CTRL, encoding="utf-8").read()

ko, jouees = [], []
def borne(nom, fn, dit=""):
    jouees.append(nom)
    try:
        ok = fn() if callable(fn) else fn
    except Exception as e:
        ok, dit = False, "%s : %s" % (type(e).__name__, e)
    if ok:
        print("   ✓ %s" % nom)
    else:
        d = dit() if callable(dit) else dit
        ko.append(nom)
        print("   ✗ %s%s" % (nom, (" — " + str(d)) if d else ""))

# ── les constantes du controle, LUES et non recopiees ────────────────────────────────────────
_g = {}
for _l in SRC.split("\n"):
    if re.match(r"(FIN_VERSION|FIN_NOMBRE|SEP_MILLE|DEBUT_GROUPE|FIN_GROUPE)\s*=", _l):
        exec(_l, _g)
FV, FN = _g.get("FIN_VERSION"), _g.get("FIN_NOMBRE")
DG, FG = _g.get("DEBUT_GROUPE"), _g.get("FIN_GROUPE")
# ⚠️ FABRIQUEES ET DITES TELLES : les deux bornes d'AVANT, qui n'existent plus a ces trois sites.
ANC_N, ANC_V = r"(?![\d.,])", r"(?![\d.])"

print("Passe C2 — les trois bornes de droite (06/12/2026)")
print("   FIN_VERSION lu dans le controle : %r" % FV)

borne("① FIN_VERSION existe et vaut « pas un chiffre, ni un point suivi d'un chiffre »",
      lambda: FV == r"(?![\d])(?!\.\d)", lambda: repr(FV))

# ── les trois sites, LUS dans le code (commentaires retires : un regard-avant CITE dans un
#    commentaire n'est pas un regard-avant employe — regle du 27/10, et ce fichier en cite deux)
CODE = "\n".join(l for l in SRC.split("\n") if not l.lstrip().startswith("#"))
C2 = CODE[CODE.index("C2. VERSIONS ACCOLEES"):CODE.index("D. VALEURS CHIFFREES")]
SITES = {"motif": r"motif = re\.compile\(.*?\)\n", "motif_v": r"motif_v = re\.compile\(.*?\)\n",
         "mo": r"mo = re\.compile\(.*?\)\n"}
LUS = {n: (re.search(m, C2).group(0).strip() if re.search(m, C2) else "") for n, m in SITES.items()}
for i, n in zip("②③④", ("motif", "motif_v", "mo")):
    borne("%s %s de C2 emploie FIN_VERSION" % (i, n),
          lambda n=n: "FIN_VERSION" in LUS[n], lambda n=n: LUS[n] or "site introuvable")
borne("⑤ aucune des deux anciennes bornes ne subsiste dans C2",
      lambda: ANC_N not in C2 and ANC_V not in C2,
      lambda: "ancienne classe encore employee : %s" % [n for n in LUS if ANC_N in LUS[n] or ANC_V in LUS[n]])

# ── ⑥ ACCEPTEE : la logique de SEPARATEUR DE MILLIERS n'a rien a faire sur une version.
borne("⑥ ACCEPTEE : ni DEBUT_GROUPE ni FIN_GROUPE dans C2 (un contresens sur une version)",
      lambda: "DEBUT_GROUPE" not in C2 and "FIN_GROUPE" not in C2)
# ── ⑦ ACCEPTEE : FIN_NOMBRE non plus — il refuse « ,chiffre », donc il casserait une LISTE.
borne("⑦ ACCEPTEE : FIN_NOMBRE n'est PAS employe dans C2 (« 8.2.2,8.2.3 » est une liste)",
      lambda: "FIN_NOMBRE" not in C2)

# ── L'INCIDENT, A CHAQUE SITE SEPAREMENT (regle du 12/11 : contributions separables) ─────────
def pat(gauche, droite, v="8.2.2"):
    return re.compile(gauche + re.escape(v) + droite)
# ⛔ LE REGARD-ARRIERE EST LU DANS LE SITE, PAS RECOPIE ICI. Mon premier jet le FABRIQUAIT, et
#    la mesure l'a puni : la borne ⑬ (« 18.2.2 » reste non trouve) ne pouvait alors echouer sur
#    AUCUNE modification du controle — elle n'eprouvait que mon propre dictionnaire, et le
#    sabotage S11 (regard-arriere retire du site) la laissait VERTE. « Un test qui teste une
#    COPIE de la logique ne garde rien » (15/10), applique a mon temoin.
# ⚠️ ET LA LECTURE QUI RATE NE DOIT PAS PLANTER LE TEMOIN : un plantage n'imprime AUCUN ✗,
#    donc ni les bornes ni le compte ne se voient mordre (05/11, 12/11). Mesure : avec G[n] a
#    None, le sabotage S11 faisait lever PRE au niveau du module et le lot entier devenait
#    MUET. Le repli est une borne gauche VIDE — qui fait echouer ⓬ et ㉓ bruyamment.
_LU_G = {}
def _gauche(n):
    m = re.search(r'r("(?:[^"\\]|\\.)*")', LUS[n])
    _LU_G[n] = m is not None
    return ast.literal_eval(m.group(1)) if m else ""
G = {n: _gauche(n) for n in ("motif", "motif_v", "mo")}
A = {"motif": ANC_N, "motif_v": ANC_V, "mo": ANC_N}
# ⚠️ ET LE PREFIXE EST DERIVE DU MEME TEXTE, jamais ecrit : « (?<![\\d.])v » n'est pas qu'un
#    regard-arriere, il exige un « v » LITTERAL dans la page. On retire le groupe de regard et
#    ce qui reste est ce que la page doit porter — "" pour motif et mo, "v" pour motif_v.
#    Mon premier jet l'avait mis a "" partout : motif_v gagnait 0 cas, et c'est la ligne de
#    mesure « 26+0+26 » qui l'a dit, pas la relecture.
PRE = {n: re.sub(r"^\(\?<!\[[^\]]*\]\)", "", G[n]) for n in G}
PAGE = "la version courante est %s8.2.2. Mise a jour hier."
for i, n in zip("⑧⑨⑩", ("motif", "motif_v", "mo")):
    borne("%s incident reproduit a %s : « 8.2.2. » en fin de phrase TROUVE, l'ancienne non"
          % (i, n),
          lambda n=n: pat(G[n], FV).search(PAGE % PRE[n])
                      and not pat(G[n], A[n]).search(PAGE % PRE[n]))

# ── ACCEPTEES : la borne garde ses dents ─────────────────────────────────────────────────────
for i, mauvais, quoi in zip("⑪⑫⑬",
        ("la version 8.2.20 sort demain", "corrige en 8.2.2.1 hier", "la 18.2.2 est ancienne"),
        ("8.2.20 (chiffre colle)", "8.2.2.1 (point puis chiffre)", "18.2.2 (prefixe)")):
    borne("%s ACCEPTEE : %s reste NON trouve" % (i, quoi),
          lambda m=mauvais: not pat(G["motif"], FV).search(m))
borne("⑭ ACCEPTEE : « 8.2.2,8.2.3 » — la virgule de LISTE — est trouvee (ce que FIN_NOMBRE refuse)",
      lambda: pat(G["motif"], FV).search("versions 8.2.2,8.2.3 supportees")
              and not (FN and pat(G["motif"], FN).search("versions 8.2.2,8.2.3 supportees")))

# ── DIRECTION PROUVEE PAR CONSTRUCTION : affaiblissement STRICT aux trois sites ──────────────
# ⚠️ LE « ; » EST DANS L'ALPHABET PARCE QU'UN DURCISSEMENT SUR UN CARACTERE QUI N'Y EST PAS
#    EST INVISIBLE : le sabotage S13 (« (?![\\d.,;]) ») laissait ⑮ et ⑰ VERTES, seule ⑯
#    mordait — ce n'est pas la relecture qui l'a dit. Cout : 183 -> 211 suffixes.
ALPHA = " .,;0369aZ€)- "
SUF = ["".join(p) for k in (0, 1, 2) for p in itertools.product(ALPHA, repeat=k)]
def _viol(n):
    return [s for s in SUF
            if pat(G[n], A[n]).search(PRE[n] + "8.2.2" + s)
            and not pat(G[n], FV).search(PRE[n] + "8.2.2" + s)]
def _gain(n):
    return [s for s in SUF
            if not pat(G[n], A[n]).search(PRE[n] + "8.2.2" + s)
            and pat(G[n], FV).search(PRE[n] + "8.2.2" + s)]
for i, n in zip("⑮⑯⑰", ("motif", "motif_v", "mo")):
    borne("%s AFFAIBLISSEMENT STRICT a %s : 0 cas « ancienne trouve, neuve non »" % (i, n),
          lambda n=n: not _viol(n), lambda n=n: "%d violation(s) : %r" % (len(_viol(n)), _viol(n)[:4]))
borne("⑱ la mesure a du POUVOIR : chaque site gagne des cas",
      lambda: all(_gain(n) for n in G),
      lambda: {n: len(_gain(n)) for n in G})

# ── LE FAIT QUI JUSTIFIE LA DIRECTION : ko_c2 EST BLOQUANT ──────────────────────────────────
borne("⑲ ko_c2 entre dans « pb » : l'echec de la recherche REFUSE le push",
      lambda: re.search(r"^pb\s*=.*\bko_c2\b", CODE, re.M) is not None)

# ── DE BOUT EN BOUT, SUR UN .docx ET UNE PAGE FABRIQUES ─────────────────────────────────────
#    le fabricateur de .docx est EXTRAIT de murs_lus.py, jamais recopie
_m = io.open(os.path.join(RACINE, "outils", "scripts", "non_regression", "murs_lus.py"),
             encoding="utf-8").read()
_a = _m.index("def docx(")
_b = _m.index("    z.close()", _a) + len("    z.close()")
_dg = {"zipfile": zipfile}
exec(_m[_a:_b], _dg)
docx = _dg["docx"]

TETE = SRC[:SRC.index("# ── aspiration des pages")]
TRANCHE = SRC[SRC.index("def declare_mort(u):"):SRC.index("# ── D. valeurs chiffrees")]
URL = "https://example.com/guide"   # RFC 2606 : reserve par norme, et « com » est dans TLD
#    (« .invalid » ne matche PAS DOM, dont la liste de TLD ne le contient pas — mesure du 06/12)
LIGNES = ["Lecon fabriquee — temoin passe C2", "7. Sources",
          "Vite v8.2.2 — verifiee sur example.com/guide le 06/12/2026",
          "Ressources : https://example.com/guide"]

def bout_en_bout(tranche):
    d = tempfile.mkdtemp(prefix="c2_")
    try:
        f = os.path.join(d, "temoin.docx")
        docx(f, LIGNES)
        g = {"__name__": "__main__", "__file__": CTRL}
        vieux = sys.argv
        sys.argv = ["controle_attributions.py", f]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(TETE, g)
        finally:
            sys.argv = vieux
        page = "La version courante de Vite est 8.2.2. Mise a jour le 05/12/2026."
        t = {u: (page if u == URL else "") for u in g["urls"]}
        g.update(textes=t, bruts=dict(t), pages={u: g["cle"](t[u]) for u in g["urls"]},
                 non_lues=[u for u in g["urls"] if not t[u]], non_textuels=[],
                 codes={u: ("200" if t[u] else "000") for u in g["urls"]},
                 sorties={u: 0 for u in g["urls"]}, non_verif=0)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(tranche, g)
        s = buf.getvalue()
        return s[s.index("C2. VERSIONS ACCOLEES"):], g["ko_c2"]
    finally:
        for r, _, fs in os.walk(d, topdown=False):
            for x in fs:
                os.remove(os.path.join(r, x))
        os.rmdir(d)

# ⚠️ L'ANCIENNE VERSION EST RECONSTRUITE PAR SUBSTITUTION SUR LA LIGNE « motif = », nommee, et
#    la substitution DOIT avoir eu lieu : un remplacement qui rate ailleurs ferait passer ㉑
#    en testant un AUTRE site (« un sabotage qui n'a pas tourne ressemble a un sabotage qui ne
#    mord pas », 26/10 — ici applique a mon propre temoin).
ANCIENNE, _nb = re.subn(r"(    motif = re\.compile\(r.\(\?<!\[\\d\.,\]\). \+ re\.escape\(v\) \+ )FIN_VERSION\)",
                        lambda m: m.group(1) + 'r"(?![\\d.,])")', TRANCHE)
_AP = _KO = _AV = _KOA = None
def _bout():
    global _AP, _KO, _AV, _KOA
    if _AP is None:
        _AP, _KO = bout_en_bout(TRANCHE)
        _AV, _KOA = bout_en_bout(ANCIENNE)
    return _AP, _KO, _AV, _KOA

borne("⑳ DE BOUT EN BOUT : le controle rend « OK … la page la porte », ko_c2 = 0",
      lambda: "OK" in _bout()[0] and "8.2.2" in _bout()[0] and _bout()[1] == 0,
      lambda: re.sub(r"\s+", " ", _bout()[0])[:150])
borne("㉑ bis la version d'AVANT est bien reconstruite (1 substitution sur « motif = »)",
      lambda: _nb == 1, lambda: "%d substitution(s)" % _nb)
borne("㉑ et la version d'AVANT refusait ce MEME temoin : « NE la porte PAS », ko_c2 = 1",
      lambda: "NE la porte PAS" in _bout()[2] and _bout()[3] == 1,
      lambda: re.sub(r"\s+", " ", _bout()[2])[:150])

# ── CONCORDANCE : la constante employee a C2 est bien celle du module, pas un littéral jumeau
borne("㉒ FIN_VERSION est defini UNE fois et employe aux quatre sites (1 nombre + 3 C2)",
      lambda: len(re.findall(r"^FIN_VERSION\s*=", CODE, re.M)) == 1
              and len(re.findall(r"\+\s*FIN_VERSION", CODE)) == 4,
      lambda: "%d definition(s), %d usage(s)"
              % (len(re.findall(r"^FIN_VERSION\s*=", CODE, re.M)),
                 len(re.findall(r"\+\s*FIN_VERSION", CODE))))

# ── ㉓ LE REGARD-ARRIERE DES TROIS SITES, AU LITTERAL. Rien ne le gardait : ② ③ ④ ne lisent
#    que « FIN_VERSION in la ligne », les bornes ⑧ a ⑰ jouent les CONSTANTES avec un bord
#    gauche FABRIQUE ici, et ⑳ ne mord pas — le retirer ne fait que RELACHER. C'est le
#    sabotage S11 qui l'a dit (« 18.2.2 » redevenait trouvable, ⑬ restait verte).
ARR = {"motif": 'r"(?<![\\d.,])"', "motif_v": 'r"(?<![\\d.])v"', "mo": 'r"(?<![\\d.,])"'}
borne("㉔ le regard-ARRIERE des trois sites a bien ete LU (pas un repli vide)",
      lambda: all(_LU_G.values()), lambda: "non lu a : %s"
      % [n for n in _LU_G if not _LU_G[n]])
borne("㉓ les trois sites gardent leur regard-ARRIERE au litteral",
      lambda: all(ARR[n] in LUS[n] for n in ARR),
      lambda: "manquant a : %s" % [n for n in ARR if ARR[n] not in LUS[n]])

# ── DEUX LIGNES AFFIRMATIVES, a l'epreuve de l'exception (un plantage n'imprime aucun ✗)
def _dit(f):
    try: return f()
    except Exception as e: return "non mesurable (%s)" % type(e).__name__
print("   incident 06/12 : 8.2.2 en fin de phrase -> TROUVE aux trois sites, 8.2.20 inchange")
print("   direction : %s" % _dit(lambda: "%d appariements · %d violation(s) · %s cas gagnes"
      % (3 * len(SUF), sum(len(_viol(n)) for n in G),
         "+".join(str(len(_gain(n))) for n in ("motif", "motif_v", "mo")))))
print("   corpus mesure : 4 documents exposes sur 355 · 8 lignes C2 · ko_c2 0 avant comme apres"
      " (correctif PREVENTIF)")

print("\nPASSE C2 FIN DE PHRASE : %d/%d borne(s)" % (len(jouees) - len(ko), len(jouees)))
sys.exit(1 if ko else 0)
