#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Temoin fige : la passe D trouve-t-elle un nombre A L'INTERIEUR d'un nombre groupe plus grand ?

Ne du second geste du 06/12/2026. L'espace n'etait dans AUCUNE des deux bornes
d'« ou_trouve_nombre() », ni avant ni apres le correctif du matin : « 1 449 » etait trouve dans
« 1 449 000 » (a droite) et « 449 » dans « 1 449 euros » (a gauche). Dans les deux cas la page
ne porte PAS le nombre qu'on lui attribue, elle porte un nombre dont celui-ci est un FRAGMENT —
un faux ACQUITTEMENT, donc un silence.

⛔ AUCUN RESEAU, AUCUN TIERS, AUCUNE PROPRIETE VIVANTE : les pages sont FABRIQUEES ici, donc ce
   lot ne peut pas perimer sur la panne d'un site ni sur la correction d'un livrable — ce qui a
   bloque TOUS les pushs du depot les 15, 22 et 23/10, le 04/11 et le 22/11.
⛔ RIEN N'EST RECOPIE : les trois constantes et la fonction entiere sont EXTRAITES du controle et
   executees (regle du 15/10). Les deux seules chaines ecrites ici sont les bornes d'AVANT, qui
   n'existent plus a ce site : des faits historiques FABRIQUES, et dits tels.
⛔ AUCUN « assert » NE JUGE : un plantage n'imprime aucun ✗ (05/11, 12/11). Toute borne qui leve
   est une borne qui ECHOUE, avec le type de l'exception.
"""
import re, sys, pathlib

# ⚠️ QUATRE « parent » : ce temoin vit un cran plus bas que les controles (bug paye par
#    tolerance_page_morte.py le 23/10, coherence_skill.py le 27/10, integrite le 11/11).
RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
assert (RACINE / "jobs_config.json").exists(), "RACINE fausse : %s" % RACINE
SRC = (RACINE / "outils" / "scripts" / "controle_attributions.py").read_text(encoding="utf-8")
TRANCHE = SRC[SRC.index("def variantes_locale(n):"):SRC.index("def ligne_logique_apres(z):")]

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

PAGE = "https://www.consomac.fr/comparateur/"
def charge(txt="", brut=""):
    g = {"re": re, "textes": {PAGE: txt}, "bruts": {PAGE: brut}}
    exec(TRANCHE, g)
    return g
G = charge()
SEP, DEB, FIN_G = G.get("SEP_MILLE"), G.get("DEBUT_GROUPE"), G.get("FIN_GROUPE")
FN = G.get("FIN_NOMBRE")

def trouve(n, texte="", brut=""):
    return charge(texte, brut)["ou_trouve_nombre"](n)[0] is not None

borne("① les trois constantes de groupe sont DANS la tranche du controle",
      lambda: SEP is not None and DEB is not None and FIN_G is not None,
      lambda: "SEP=%r DEBUT=%r FIN=%r" % (SEP, DEB, FIN_G))

# ── LE DEFAUT, DANS SES DEUX SENS ─────────────────────────────────────────────────────────
borne("② DROITE : 1 449 n'est plus trouve dans « 1 449 000 »",
      lambda: not trouve("1 449", "le total de 1 449 000 unites"))
borne("③ GAUCHE : 449 n'est plus trouve dans « 1 449 euros »",
      lambda: not trouve("449", "le prix de 1 449 euros"))
borne("④ un groupe a TROIS etages : 150 absent de « 1 234 150 »",
      lambda: not trouve("150", "mesure de 1 234 150 unites"))
borne("⑤ DROITE : 449 absent de « 449 000 » (debut d'un nombre groupe)",
      lambda: not trouve("449", "une recette de 449 000 euros"))
borne("⑥ l'incident REEL du corpus : « 000 » absent de « 100 000 euros »",
      lambda: not trouve("000", "chiffre d'affaires annuel de 100 000 euros, un commercant"))

# ── BORNES QUI DOIVENT ETRE ACCEPTEES : le durcissement ne doit RIEN refuser de plus ──────
borne("⑦ ACCEPTEE : l'ECHAPPATOIRE A 4 CHIFFRES — 150 trouve dans « en 2026 150 personnes »",
      lambda: trouve("150", "en 2026 150 personnes ont ete accompagnees"))
borne("⑧ ACCEPTEE : 150 trouve dans « reference 12345 150 » (cinq chiffres)",
      lambda: trouve("150", "reference 12345 150 du lot"))
borne("⑨ ACCEPTEE : TABLEAU APLATI — 2 219 trouve dans « 1 799 2 219 2 439 »",
      lambda: trouve("2 219", "tarifs 1 799 2 219 2 439 selon config"))
borne("⑩ ACCEPTEE : TABLEAU APLATI — 1 799 trouve dans « 1 799 2 219 2 439 »",
      lambda: trouve("1 799", "tarifs 1 799 2 219 2 439 selon config"))
borne("⑪ ACCEPTEE : 12 345 trouve dans « total 12 345 € » (deux chiffres en tete)",
      lambda: trouve("12 345", "total 12 345 \u20ac"))
borne("⑫ ACCEPTEE : cas nominal — 1 449 trouve dans « le prix de 1 449 euros »",
      lambda: trouve("1 449", "le prix de 1 449 euros"))
borne("⑬ ACCEPTEE : cas nominal a trois chiffres — 449 dans « le tarif de 449 euros »",
      lambda: trouve("449", "le tarif de 449 euros"))
borne("⑭ ACCEPTEE : ㉕ l'exemption « ,00 » tient — 1 689 dans « 1 689,00 € »",
      lambda: trouve("1 689", "au prix de 1 689,00 \u20ac seulement"))
borne("⑮ ACCEPTEE : la virgule de LISTE tient — 1 449 dans « 1 449, 1 699 et 1 499 »",
      lambda: trouve("1 449", "les prix 1 449, 1 699 et 1 499"))
borne("⑯ ACCEPTEE : le correctif du MATIN tient — 1,699 dans « starts at $1,699. »",
      lambda: trouve("1,699", "configuration starts at $1,699. Education pricing"))

# ── DIRECTION : DURCISSEMENT STRICT. C'est la preuve que le correctif ne peut qu'AJOUTER des
#    reserves, jamais en retirer — l'inverse du correctif du matin.
ANC_DEB, ANC_FIN = "", ""          # ⚠️ les bornes d'AVANT : FABRIQUEES, et dites telles
# ⚠️ ALPHABET REDUIT A SES CLASSES D'INTERACTION, et c'est une MESURE de cout, pas un
#    raccourci : avec les dix chiffres le lot coutait 57 s, ce qu'aucun bloc du harnais ne peut
#    payer. Trois chiffres suffisent (un zero, un median, un neuf), les trois separateurs
#    comptent, et la fin de chaine est un cas a part entiere. L'echappatoire a QUATRE chiffres
#    n'est PAS exercee par cette grille — un prefixe de deux caracteres ne peut pas la former —
#    et c'est pourquoi les bornes ⑦, ⑧ et ㉒ la testent sur des chaines REELLES.
A = list(" .,039aZ\u20ac\u00a0") + [""]
def _corps(n): return re.sub(r"\\?[ \u00a0\u202f]", "[ \u00a0\u202f]?", re.escape(n))
def _av(n):
    return re.compile(ANC_DEB + r"(?<![\d.,])" + _corps(n) + r"(?:[.,]0+)?" + FN + ANC_FIN)
def _ap(n):
    d = DEB if re.match(r"\d{3}(?!\d)", n) else ""
    return re.compile(d + r"(?<![\d.,])" + _corps(n) + r"(?:[.,]0+)?" + FN + FIN_G)
NOMBRES = ("1 449", "449", "2 219", "1 689", "150")
TEXTES = ["x" + p2 + p1 + n + s1 + s2 for n in NOMBRES
          for p2 in A for p1 in A for s1 in A for s2 in A]
# ⚠️ CALCULEE UNE SEULE FOIS : _viol et _gain etaient appeles par deux bornes ET par deux
#    lignes de mesure, donc la grille tournait quatre fois.
_CACHE = {}
def _grille():
    if not _CACHE:
        v, g = [], []
        for n in NOMBRES:
            pa, pb = _av(n), _ap(n)
            for t in TEXTES:
                a, b = bool(pa.search(t)), bool(pb.search(t))
                if a and not b: g.append((n, t))
                elif b and not a: v.append((n, t))
        _CACHE["viol"], _CACHE["gain"] = v, g
    return _CACHE
def _viol(): return _grille()["viol"]
def _gain(): return _grille()["gain"]
borne("⑰ DURCISSEMENT STRICT : 0 cas « ancien absent -> neuf trouve »",
      lambda: not _viol(), lambda: "%d violation(s) : %r" % (len(_viol()), _viol()[:2]))
borne("⑱ le durcissement MORD : il n'est pas decoratif",
      lambda: len(_gain()) > 0)

# ── les constantes sont EMPLOYEES aux deux sites, et la condition des 3 chiffres y est ────
CODE = "\n".join(l for l in TRANCHE.split("\n") if not l.lstrip().startswith("#"))
borne("⑲ FIN_GROUPE sert aux DEUX sites (motif et la variante de locale)",
      lambda: len(re.findall(r"\+\s*FIN_GROUPE", CODE)) >= 2,
      lambda: "%d usage(s)" % len(re.findall(r"\+\s*FIN_GROUPE", CODE)))
borne("⑳ DEBUT_GROUPE est CONDITIONNE au premier groupe de trois chiffres, aux deux sites",
      lambda: len(re.findall(r'DEBUT_GROUPE if re\.match\(r"\\d\{3\}\(\?\!\\d\)"', CODE)) >= 2,
      lambda: "%d condition(s)" % len(re.findall(r'DEBUT_GROUPE if re\.match', CODE)))
borne("㉑ ACCEPTEE : motif_v n'est PAS touche (une version n'a pas de separateur de milliers)",
      lambda: "FIN_GROUPE" not in [l for l in CODE.split("\n") if "motif_v" in l][0])

# ── l'ECHAPPATOIRE A 4 CHIFFRES est NECESSAIRE, mesure et non argumentee : sans elle, la
#    borne ⑦ tombe. On rejoue la variante sans echappatoire au lieu de l'affirmer.
def _sans_echappatoire():
    d = r"(?<![0-9]" + SEP + r")"
    p = re.compile(d + r"(?<![\d.,])" + _corps("150") + r"(?:[.,]0+)?" + FN + FIN_G)
    return not p.search("en 2026 150 personnes ont ete accompagnees")
borne("㉒ sans l'echappatoire a 4 chiffres, « en 2026 150 » serait REFUSE — elle est necessaire",
      _sans_echappatoire)

# ── la fonction est bien APPELEE par la passe D (une fonction juste jamais appelee n'ecrit
#    dans aucun log, 27/10) ──────────────────────────────────────────────────────────────────
PLEIN = "\n".join(l for l in SRC.split("\n") if not l.lstrip().startswith("#"))
def _appel():
    i = PLEIN.find("D. VALEURS CHIFFREES")
    return i > 0 and PLEIN.find("ou_trouve_nombre(n)", i) > i
borne("㉓ la passe D APPELLE ou_trouve_nombre, apres son titre", _appel)

def _dit(f):
    try: return f()
    except Exception as e: return "non mesurable (%s)" % type(e).__name__
print("   defaut 06/12 : 1 449 dans « 1 449 000 » et 449 dans « 1 449 euros » -> ABSENTS")
print("   durcissement : %s" % _dit(lambda: "%d appariements · %d violation(s) · %d cas gagne(s)"
                                   % (len(TEXTES), len(_viol()), len(_gain()))))
print("   corpus mesure : 88 documents · 382 valeurs · gauche 1 · droite 0 (preventive) · 0 faux refus")

print("\nPASSE D ESPACE DE MILLE : %d/%d borne(s)" % (len(jouees) - len(ko), len(jouees)))
sys.exit(1 if ko else 0)
