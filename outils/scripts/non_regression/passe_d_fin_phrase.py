#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Temoin fige : la passe D voit-elle un nombre ecrit en FIN DE PHRASE ?

Ne de l'incident du 06/12/2026. La borne de droite de « ou_trouve_nombre() » s'ecrivait
« (?![\\d.,]) » : le point et la virgule y sont pour une raison JUSTE — « 1,699 » ne doit pas
etre trouve dans « 1,699.5 », qui est une AUTRE valeur — mais la classe ne distingue pas un
separateur decimal d'une PONCTUATION. « starts at $1,699. Education pricing » faisait donc
echouer le regard-avant, et la passe D declarait « absente des pages citees » un nombre que la
page LUE porte, dans la MEME phrase que « $1,499 for the model », qui passait. Direction
d'erreur la plus couteuse : une reserve ecrite sur un chiffre JUSTE.

⛔ AUCUN RESEAU, AUCUN TIERS, AUCUNE PROPRIETE VIVANTE : les pages sont FABRIQUEES ici, donc ce
   lot ne peut pas perimer sur la panne d'un site ni sur la correction d'un livrable — ce qui a
   bloque TOUS les pushs du depot les 15, 22 et 23/10, le 04/11 et le 22/11.
⛔ RIEN N'EST RECOPIE : les deux constantes et la fonction entiere sont EXTRAITES du controle et
   executees (regle du 15/10 — un test qui teste une COPIE de la logique ne garde rien). La seule
   chaine ecrite ici est l'ANCIENNE borne, qui n'existe plus a ce site du controle : c'est un fait
   historique FABRIQUE, et il est dit tel.
⛔ AUCUN « assert » NE JUGE : un plantage n'imprime aucun ✗, donc ni le detail ni le compte ne se
   voient mordre (regles du 05/11 et du 12/11). Toute borne qui leve est une borne qui ECHOUE,
   avec son nom et le type de l'exception.
"""
import re, sys, pathlib

# ⚠️ QUATRE « parent » : ce temoin vit un cran plus bas que les controles. Le bug de RACINE a ete
#    paye par tolerance_page_morte.py (23/10), coherence_skill.py (27/10) et
#    controle_integrite_livrables.py (11/11) — d'ou l'assertion, et non le comptage a l'oeil.
RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
assert (RACINE / "jobs_config.json").exists(), "RACINE fausse : %s" % RACINE
SRC = (RACINE / "outils" / "scripts" / "controle_attributions.py").read_text(encoding="utf-8")

# ── tranche REELLE du controle : variantes_locale + les deux constantes + ou_trouve_nombre ──
TRANCHE = SRC[SRC.index("def variantes_locale(n):"):SRC.index("def ligne_logique_apres(z):")]

# ⚠️ L'ANCIENNE borne, FABRIQUEE et dite telle : c'est l'etat du controle avant le 06/12/2026.
#    Elle ne sert qu'a prouver que la neuve est un AFFAIBLISSEMENT STRICT, jamais a juger.
ANC_N, ANC_V = r"(?![\d.,])", r"(?![\d.])"

jouees, ko = [], []
def borne(nom, fn, dit=""):
    jouees.append(nom)
    try:
        bon = bool(fn())
    except Exception as e:
        bon, dit = False, "%s: %s" % (type(e).__name__, e)
    if not bon:
        ko.append(nom)
        if callable(dit):
            try: dit = dit()
            except Exception as e: dit = "%s: %s" % (type(e).__name__, e)
        print("  ✗ %s%s" % (nom, (" — " + dit) if dit else ""))

def charge(txt=None, brut=None):
    g = {"re": re, "textes": dict(txt or {}), "bruts": dict(brut or {})}
    exec(TRANCHE, g)
    return g

G = charge()
FN, FV = G.get("FIN_NOMBRE"), G.get("FIN_VERSION")
PAGE = "https://www.macrumors.com/roundup/imac/"

def trouve(n, texte="", brut=""):
    g = charge({PAGE: texte}, {PAGE: brut})
    return g["ou_trouve_nombre"](n)[0] is not None

def pat(n, fin):
    corps = re.sub(r"\\?[   ]", "[   ]?", re.escape(n))
    return re.compile(r"(?<![\d.,])" + corps + r"(?:[.,]0+)?" + fin)

# ── la tranche porte-t-elle encore les constantes ? BORNE, pas assert ──────────────────────
borne("① les deux constantes sont DANS la tranche du controle",
      lambda: FN is not None and FV is not None,
      "FIN_NOMBRE=%r FIN_VERSION=%r" % (FN, FV))

# ── l'INCIDENT REEL : trois nombres, UNE phrase, UNE page ─────────────────────────────────
PHRASE = ("The 24-inch iMac starts at $1,499 for the model with a 10-core GPU, and the top "
          "configuration starts at $1,699. Education pricing starts at $1,449. Latest MacBook "
          "Pro models are also updated.")
borne("② 1,699 en fin de phrase est TROUVE (incident)", lambda: trouve("1,699", PHRASE))
borne("③ 1,449 en fin de phrase est TROUVE (incident)", lambda: trouve("1,449", PHRASE))
borne("④ 1,499 suivi d'un mot reste TROUVE (non-regression)", lambda: trouve("1,499", PHRASE))

# ── bornes qui doivent etre ACCEPTEES : la detente n'elargit RIEN de plus ──────────────────
borne("⑤ ACCEPTEE : 1,699 absent de 1,6995 (chiffre colle)",
      lambda: not trouve("1,699", "le tarif de 1,6995 dollars"))
borne("⑥ ACCEPTEE : 1,699 absent de 1,699.5 (decimale anglaise)",
      lambda: not trouve("1,699", "le tarif de 1,699.5 dollars"))
borne("⑦ ACCEPTEE : 1,699 absent de 1,699,5 (decimale francaise)",
      lambda: not trouve("1,699", "le tarif de 1,699,5 dollars"))
borne("⑧ ACCEPTEE : 1,449 absent de 1,449.09 (centimes non nuls)",
      lambda: not trouve("1,449", "le tarif de 1,449.09 dollars"))
borne("⑨ ACCEPTEE : le regard-ARRIERE est intact — 449 absent de « 1,449. »",
      lambda: not trouve("449", "le tarif de 1,449. Suite du texte"))

# ── ㉕ (14/09/2026) l'exemption « ,00 » / « .00 » est PRESERVEE ───────────────────────────
borne("⑩ ㉕ 1 689 est trouve dans « 1 689,00 € »",
      lambda: trouve("1 689", "au prix de 1 689,00 € seulement"))
borne("⑪ ㉕ 1,449 est trouve dans « 1,449.00 »",
      lambda: trouve("1,449", "au prix de 1,449.00 dollars"))

# ── gains annexes de la meme detente ──────────────────────────────────────────────────────
borne("⑫ la virgule de LISTE ne masque plus le nombre",
      lambda: trouve("1 449", "les prix 1 449, 1 699 et 1 499"))
borne("⑬ un nombre en FIN DE CHAINE reste trouve", lambda: trouve("8,15", "le total atteint 8,15"))
borne("⑭ un nombre francais en fin de phrase est trouve",
      lambda: trouve("2 674", "mesure sur 2 674. Fin."))

# ── MONOTONIE : la neuve accepte TOUT ce que l'ancienne acceptait. C'est la preuve de
#    non-regression, et elle remplace un balayage du corpus que le reseau interdit
#    (341 documents, sequentiel obligatoire, 26 min pour 1 378 adresses le 20/11).
ALPHA = list(" .,0123456789aZ€ ") + [""]
SUF = ["x 1,699" + a + b for a in ALPHA for b in ALPHA]
def _viol():
    return [s for s in SUF if pat("1,699", ANC_N).search(s) and not pat("1,699", FN).search(s)]
def _gain():
    return [s for s in SUF if not pat("1,699", ANC_N).search(s) and pat("1,699", FN).search(s)]
borne("⑮ MONOTONIE sur %d suffixes : 0 cas « ancienne trouve, neuve non »" % len(SUF),
      lambda: not _viol(), lambda: "%d violation(s)" % len(_viol()))
borne("⑯ la detente GAGNE des cas : elle n'est pas decorative", lambda: len(_gain()) > 0)

# ── les constantes sont LUES dans le controle, et le site corrige n'a plus de litteral ────
CODE = "\n".join(l for l in TRANCHE.split("\n") if not l.lstrip().startswith("#"))
FONC = CODE.split("def ou_trouve_nombre")[-1]
borne("⑰ FIN_NOMBRE sert aux DEUX sites de nombre (motif et la variante de locale)",
      lambda: len(re.findall(r"\+\s*FIN_NOMBRE", CODE)) >= 2,
      "%d usage(s)" % len(re.findall(r"\+\s*FIN_NOMBRE", CODE)))
borne("⑱ aucun regard-avant de nombre LITTERAL ne subsiste dans ou_trouve_nombre",
      lambda: ANC_N not in FONC and ANC_V not in FONC)

# ── ACCEPTEE : les deux constantes restent DISTINCTES. Les unifier serait un DURCISSEMENT. ─
borne("⑲ ACCEPTEE : FIN_VERSION n'est PAS FIN_NOMBRE (la virgule)", lambda: FV != FN)
borne("⑳ ACCEPTEE : v18 reste trouve dans « v18,5 » (une version n'a pas de virgule)",
      lambda: trouve("18", "", "Requires Node v18,5 or later"))
borne("㉑ une version en FIN DE PHRASE est trouvee dans le brut",
      lambda: trouve("18.2.0", "", "<p>Requires Node v18.2.0.</p>"))
borne("㉒ ACCEPTEE : 18.2.0 absent de v18.2.03", lambda: not trouve("18.2.0", "", "v18.2.03"))

# ── NON-SEPARABILITE MESUREE, et elle est DITE au lieu d'etre vendue comme un gain :
#    tout suffixe ou l'affaiblissement de FIN_VERSION change le verdict de motif_v est DEJA
#    change par motif. L'affaiblissement de motif_v est donc PREVENTIF (regle du 12/11 :
#    mesurer la contribution de chaque borne separement, meme contre soi).
def _mv(fin, s):
    return re.compile(r"(?<![\d.])v" + re.escape("18.2.0") + fin).search(s)
def _seul():
    return [s for s in ("v18.2.0" + a + b for a in ALPHA for b in ALPHA)
            if (not _mv(ANC_V, s)) and _mv(FV, s) and not pat("18.2.0", FN).search(s)]
# ⚠️ le libelle ne CALCULE rien : un nom evalue hors du try plante au lieu d'imprimer un ✗.
borne("㉓ l'affaiblissement de motif_v est PREVENTIF : motif couvre tous ses cas",
      lambda: not _seul(), lambda: "%d cas non couverts : %r" % (len(_seul()), _seul()[:3]))

# ── la fonction est bien APPELEE par la passe D : une fonction juste jamais appelee n'ecrit
#    dans aucun log (regle du 27/10). On exige l'appel ET qu'il suive le titre de la passe D.
PLEIN = "\n".join(l for l in SRC.split("\n") if not l.lstrip().startswith("#"))
def _appel():
    i = PLEIN.find("D. VALEURS CHIFFREES")
    return i > 0 and PLEIN.find("ou_trouve_nombre(n)", i) > i
borne("㉔ la passe D APPELLE ou_trouve_nombre, apres son titre", _appel)

# ── CONCORDANCE : aucune QUATRIEME forme de regard-avant de nombre dans le controle entier.
# 🔴 CORRIGE LE 06/12/2026, LE SOIR : les trois sites de la passe C2 ont ETE portes a
#    FIN_VERSION, et les deux anciennes classes ont donc QUITTE « CONNUES » — c'est ce qui
#    fait de ㉕ le garde contre un RETOUR a l'ancienne borne, en plus de ⑤ de
#    non_regression/passe_c2_fin_phrase.py. Ce que disait ce commentaire le matin — « A
#    DESSEIN, la meme detente y rendrait l'ACQUITTEMENT plus facile, faux negatif » — etait
#    juste sur le MECANISME et faux sur la CONSEQUENCE : `ko_c2` entre dans « pb », donc
#    l'echec de la recherche BLOQUE le push, et l'acquittement ajoute est VRAI.
# ⚠️ RECENSEMENT D'USAGES, PAS TEXTUEL (regle du 27/10) : un regard-avant CITE dans un
#    commentaire ou une docstring n'est pas un regard-avant employe — la ligne 34 du controle
#    cite « (?![0-9.,]) » pour en parler, et un test textuel accusait sa propre documentation,
#    le piege de la coquille citee qui s'immunise elle-meme. On ne releve donc que les lignes
#    qui COMPILENT un motif. Formes connues : les deux anciennes classes (passe C2, a dessein),
#    les trois morceaux des deux constantes, et la classe chiffres-seuls de ㊲.
CONNUES = (r"(?![\d])", r"(?![.,]\d)", r"(?!\.\d)", r"(?![0-9])")
USAGES = [l for l in PLEIN.split("\n") if "re.compile" in l or "re.finditer" in l]
# ⚠️ ON RELEVE TOUS LES REGARDS-AVANT, PUIS ON FILTRE SUR « parle-t-il de CHIFFRES ? ».
#     Un motif qui n'accepte qu'une liste de classes connues est AVEUGLE a une forme neuve —
#     c'est le defaut du 11/11 (« un predicat qui ne reconnait qu'une forme de ce qu'il cherche
#     est aveugle aux autres »), et c'est le sabotage S5 qui l'a dit, pas la relecture : une
#     QUATRIEME classe « (?![\d,;]) » posee au site C2 laissait le lot VERT.
#     Mesure sur le controle le 06/12 au soir, APRES le port de C2 : 3 regards-avant compiles,
#     dont 1 de nombre — la classe chiffres-seuls de ㊲ —, les deux anciennes ayant disparu.
#     « (?![\wÀ-ÿ]) » et « (?!\.\s) » sont ecartes : ils ne nomment aucun chiffre.
FORMES = [f for l in USAGES for f in re.findall(r"\(\?![^)]*\)", l)
          if "\\d" in f or "0-9" in f]
def _inconnues():
    return sorted({f for f in FORMES if f not in CONNUES})
borne("㉕ aucune QUATRIEME forme de regard-avant : %d inconnue(s)" % len(_inconnues()),
      lambda: not _inconnues(), lambda: repr(_inconnues()[:4]))
print("   recensement : %d regard(s)-avant compile(s) · ancienne classe employee %d fois"
      " (0 attendu depuis le port de C2) · constantes employees %d fois"
      % (len(FORMES), sum(f in (ANC_N, ANC_V) for f in FORMES),
         len(re.findall(r"\+\s*FIN_(?:NOMBRE|VERSION)", PLEIN))))

# ── TROIS LIGNES AFFIRMATIVES, parce qu'une borne qui passe ne dit RIEN : sans elles le log ne
#    garde aucune trace de ce qui a ete mesure, et « une alerte que personne ne lit n'existe pas »
#    (27/10). Le harnais les exige au LITTERAL, ancres ASCII sans accent (la derive d'un libelle
#    accentue a fait refuser tous les pushs le 04/11).
# ⚠️ ET CES LIGNES NE DOIVENT PAS POUVOIR TUER LE TEMOIN : sur un controle dont les constantes
#    ont disparu, elles levaient et le compte final n'etait PLUS imprime — le harnais refusait
#    alors sur ATTENDU_PD au lieu de refuser sur les bornes, c'est-a-dire avec le mauvais
#    diagnostic. Un plantage masque le garde qu'on teste (12/11), y compris le sien.
def _dit(f):
    try: return f()
    except Exception as e: return "non mesurable (%s)" % type(e).__name__
print("   incident 06/12 : 1,699 et 1,449 en fin de phrase -> TROUVES, 1,499 inchange")
print("   monotonie : %s" % _dit(lambda: "%d suffixe(s) testes · %d violation(s) · %d cas gagne(s)"
                                % (len(SUF), len(_viol()), len(_gain()))))

print("\nPASSE D FIN DE PHRASE : %d/%d borne(s)" % (len(jouees) - len(ko), len(jouees)))
sys.exit(1 if ko else 0)
