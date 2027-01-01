#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UNE TAILLE ÉCRITE DANS UNE CONSIGNATION EST-ELLE UNE TAILLE QUE LE FICHIER A VRAIMENT EUE ?

🔴 L'INCIDENT (01→02/01/2027). Le bilan de l'allègement du `CLAUDE.md` a publié trois tailles
   FAUSSES — `CLAUDE.md` « 218 895 o », `JOBS.md` « 2 716 253 o », leur somme « 2 935 148 o » —
   parce qu'elles avaient été lues sur le DISQUE avant que la consignation ne s'écrive
   elle-même. Une descente qui se consigne modifie ce qu'elle mesure. La correction posée le
   lendemain était CIRCULAIRE à son tour (« les deux commits qui encadrent le geste » : celui
   d'après n'existe pas quand on écrit), et la forme juste tient en deux places — dans le
   fichier on n'écrit que ce que l'écrire ne change pas ; la taille PUBLIÉE va dans le MESSAGE
   de commit, que `git cat-file -s :<fichier>` rend depuis l'INDEX avant que le commit existe.

⛔ CE QUE CE GARDE VÉRIFIE, ET POURQUOI C'EST CELA. Une rangée de tableau dont le libellé est
   `CLAUDE.md` ou `outils/scripts/JOBS.md` et qui porte au moins deux tailles en octets doit
   satisfaire : ① les deux tailles sont des tailles que CE fichier a RÉELLEMENT eues à un
   commit du dépôt ; ② l'écart annoncé, s'il y en a un, est bien leur différence.

🔴 ET L'ARITHMÉTIQUE NE DÉTECTE RIEN — C'EST MESURÉ, PAS RAISONNÉ. La rangée fautive de
   l'incident est INTERNEMENT COHÉRENTE : 321 159 − 218 895 = 102 264, exactement l'écart
   annoncé ; de même 2 509 625 → 2 716 253 = +206 628. Un garde qui ne vérifierait que la
   soustraction aurait déclaré les trois lignes conformes. Seule la CONFRONTATION À GIT les
   sépare, et c'est la borne ④.

📊 MESURÉ SUR LE DÉPÔT AVANT D'ÊTRE ÉCRIT : 4 rangées portent la signature structurelle,
   2 sont fautives (les tailles « après » ne sont d'AUCUN commit : 0 occurrence sur les 200
   tailles historiques de `CLAUDE.md` et les 376 de `JOBS.md`), 2 sont justes (220 606 et
   2 719 378 existent, une fois chacune). ZÉRO faux positif — sous réserve de l'exemption
   ci-dessous, qui est MESURÉE NÉCESSAIRE et non prudentielle.

⛔ L'EXEMPTION EST MESURÉE NÉCESSAIRE. La doctrine du dépôt CONSERVE une valeur fautive
   visible : les deux rangées de l'incident sont donc toujours dans `JOBS.md`, à dessein. Sans
   exemption, ce garde REFUSERAIT un dépôt CONFORME — le piège payé cinq fois ici (15, 22,
   23/10, 04/11, 22/11), où un témoin a bloqué TOUS les pushs. L'exemption est bornée EN ET :
   le paragraphe qui SUIT immédiatement le tableau doit ① déclarer que les lignes ci-dessus
   sont fausses ET ② porter une date. Les deux sont nécessaires (bornes ⑥ et ⑦).

⛔ LA FENÊTRE EST STRUCTURELLE, JAMAIS UN COMPTE DE LIGNES (règle du 17/11). On lit le
   paragraphe qui suit la FIN DU TABLEAU, et lui seul : table → ligne vide → paragraphe →
   ligne vide. Une déclaration posée APRÈS le tableau suivant n'exempte pas celui d'avant
   (borne ⑧). Sans cette borne, la fenêtre courait jusqu'à la fin du fichier — 96 lignes ici —
   et n'importe quelle déclaration égarée aurait exempté en silence.

⛔ LES EXIGENCES SONT POSITIVES. On ne teste PAS l'absence de la formulation circulaire :
   `JOBS.md` la CONSERVE à dessein, et ce fichier même la cite pour en parler. Un garde négatif
   se mordrait lui-même (borne ⑬) — la classe d'erreur déjà payée par ㉕ de
   `passe_d_fin_phrase.py` et par le prédicat de `corps_compresse.py`.

⛔ DÉTECTION POSITIVE. Si `git` ne répond pas, ou si l'ensemble des tailles historiques est
   VIDE (clone superficiel), le garde DIT « non vérifiable » et n'accuse RIEN (borne ⑫). Un
   zéro n'est jamais déduit d'une absence.

⛔ BLOQUANT dès le premier jour, et cela ne déroge pas à la règle du 14/10 : il ne juge aucun
   CONTENU, il juge si un chiffre écrit est VÉRIFIABLE contre le dépôt.

⚠️ CE QU'IL NE VOIT PAS, ET C'EST DIT :
   • la rangée « somme des deux » n'est pas jugée. Sa seule vérification possible est
     arithmétique — et la somme fautive de l'incident est JUSTE (218 895 + 2 716 253 =
     2 935 148). Un contrôle qui ne peut pas séparer le cas qui l'a motivé est décoratif ;
   • une taille écrite en PROSE hors tableau n'est pas jugée : le recensement du dépôt en
     relève 79, dont la quasi-totalité sont des tailles de PROMPT, de `.docx` ou d'écriture de
     cache — un prédicat large aurait accusé des dizaines de chiffres légitimes ;
   • une taille juste mais attribuée au MAUVAIS état (avant/après échangés) passe, les deux
     valeurs existant toutes deux ;
   • il exige le littéral de la règle dans `CLAUDE.md` ; il ne prouve pas qu'on l'applique.

POUR ANNULER : retirer l'appel de `non_regression.sh` et la ligne `ATTENDU_TC`. Ce fichier est
inoffensif sans eux.
"""

import io, pathlib, re, subprocess, sys

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
SUIVIS = {"CLAUDE.md": "CLAUDE.md", "JOBS.md": "outils/scripts/JOBS.md"}

# ───────── la mécanique ─────────

NOMBRE = re.compile(r"(\d[\d \u00a0\u202f]*\d|\d)\s*(?:o\b|octets?\b)")
RANGEE = re.compile(r"^\|\s*`([^`]+)`\s*\|")
ENTETE = re.compile(r"^\|\s*(?:\||-)")          # « | | avant | » ou « |---|---| »
DECLAR = re.compile(r"ci-dessus\s+(?:sont|est)\s+fauss?es?\b", re.I)
DATE = re.compile(r"\b\d\d/\d\d/\d{4}\b")


def entier(s):
    return int(re.sub(r"[ \u00a0\u202f]", "", s))


def tailles_historiques(rel, racine=None):
    """Toutes les tailles de blob que ce chemin a eues, sur toutes les branches.

    Rend None si git n'a pas pu répondre : une absence de mesure n'est pas un zéro.
    """
    r = racine or RACINE
    try:
        h = subprocess.run(["git", "log", "--all", "--format=%H", "--", rel],
                           cwd=str(r), capture_output=True, text=True)
        if h.returncode != 0:
            return None
        req = "".join("%s:%s\n" % (x, rel) for x in h.stdout.split())
        if not req:
            return None
        b = subprocess.run(["git", "cat-file", "--batch-check=%(objectsize)"],
                           cwd=str(r), input=req, capture_output=True, text=True)
        if b.returncode != 0:
            return None
    except OSError:
        return None
    t = set(int(x) for x in b.stdout.split() if x.isdigit())
    return t or None


def paragraphe_suivant(lignes, i):
    """Le paragraphe qui suit la FIN du tableau portant la ligne i. Fenêtre STRUCTURELLE.

    On sort du tableau (lignes commençant par « | »), on saute les lignes vides, puis on rend
    le paragraphe contigu. Rien au-delà : une déclaration posée après le tableau SUIVANT
    n'exempte pas celui d'avant.
    """
    j = i
    while j < len(lignes) and lignes[j].startswith("|"):
        j += 1
    while j < len(lignes) and not lignes[j].strip():
        j += 1
    k = j
    while k < len(lignes) and lignes[k].strip() and not lignes[k].startswith("|"):
        k += 1
    return "\n".join(lignes[j:k])


def exemptee(lignes, i):
    """La rangée est-elle déclarée fautive et conservée à dessein ? Borne EN ET."""
    p = paragraphe_suivant(lignes, i)
    return bool(DECLAR.search(p)) and bool(DATE.search(p))


def rangees(txt):
    """(index 0-based, libellé, [tailles]) pour chaque rangée de tableau d'un fichier suivi."""
    out = []
    lignes = txt.split("\n")
    for i, l in enumerate(lignes):
        m = RANGEE.match(l)
        if not m:
            continue
        lib = m.group(1)
        if lib not in SUIVIS.values():
            continue
        nbs = [entier(x.group(1)) for x in NOMBRE.finditer(l)]
        if len(nbs) < 2:
            continue
        out.append((i, lib, nbs))
    return out


def juger(txt, hist):
    """Rend (signalements, examinées). hist : {chemin relatif -> set|None}."""
    lignes = txt.split("\n")
    sig, vus = [], 0
    for i, lib, nbs in rangees(txt):
        h = hist.get(lib)
        if h is None:
            sig.append((i + 1, lib, "NON VÉRIFIABLE (git muet pour %s)" % lib, nbs))
            continue
        vus += 1
        if exemptee(lignes, i):
            continue
        for rang, n in (("avant", nbs[0]), ("après", nbs[1])):
            if n not in h:
                sig.append((i + 1, lib,
                            "taille « %s » INVENTÉE : %d n'est la taille de %s à AUCUN commit"
                            % (rang, n, lib), nbs))
        if len(nbs) >= 3 and nbs[2] != abs(nbs[1] - nbs[0]):
            sig.append((i + 1, lib,
                        "écart annoncé %d, mesuré %d" % (nbs[2], abs(nbs[1] - nbs[0])), nbs))
    return sig, vus


# ───────── les bornes ─────────

def bornes():
    jouees, ko = [], []

    def borne(nom, cond):
        jouees.append(nom)
        if not cond:
            ko.append(nom)

    H = {"CLAUDE.md": {100, 200, 300}, "outils/scripts/JOBS.md": {1000, 2000}}

    def tab(avant, apres, ecart=None, apres_texte=""):
        l = "| `CLAUDE.md` | %s o | %s o |" % (avant, apres)
        if ecart is not None:
            l += " **%s o** |" % ecart
        return "| | avant | après | écart |\n|---|---|---|\n" + l + "\n" + apres_texte

    # ① une rangée dont les deux tailles sont historiques est ACCEPTÉE  — À ACCEPTER
    s, _ = juger(tab(100, 200, 100), H)
    borne("① deux tailles historiques : acceptée", s == [])

    # ② la taille « après » inventée est REFUSÉE — le cas de l'incident
    s, _ = juger(tab(100, 218895, 218795), H)
    borne("② taille « après » inventée : refusée",
          len(s) == 1 and "INVENTÉE" in s[0][2] and "après" in s[0][2])

    # ③ la taille « avant » inventée est REFUSÉE aussi — l'autre colonne
    s, _ = juger(tab(999, 200, 799), H)
    borne("③ taille « avant » inventée : refusée",
          len(s) == 1 and "INVENTÉE" in s[0][2] and "avant" in s[0][2])

    # ④ LA BORNE DÉCISIVE : l'écart JUSTE ne sauve pas une taille inventée.
    #    C'est la forme exacte de l'incident : 321 159 − 218 895 = 102 264, arithmétique exacte.
    s, _ = juger(tab(100, 999, 899), H)
    borne("④ écart arithmétiquement juste : n'excuse PAS une taille inventée",
          len(s) == 1 and "INVENTÉE" in s[0][2])

    # ⑤ une rangée déclarée fausse AVEC sa date est EXEMPTÉE — À ACCEPTER, mesurée nécessaire
    s, _ = juger(tab(100, 999, 899,
                     "\n🔴 Les trois lignes ci-dessus sont fausses. Corrigé le 02/01/2027.\n"), H)
    borne("⑤ rangée déclarée fausse et datée : exemptée (À ACCEPTER)", s == [])

    # ⑥ l'exemption exige la DATE
    s, _ = juger(tab(100, 999, 899,
                     "\n🔴 Les trois lignes ci-dessus sont fausses.\n"), H)
    borne("⑥ déclaration sans date : n'exempte pas", len(s) == 1)

    # ⑦ l'exemption exige la DÉCLARATION
    s, _ = juger(tab(100, 999, 899, "\nCorrigé le 02/01/2027.\n"), H)
    borne("⑦ date sans déclaration : n'exempte pas", len(s) == 1)

    # ⑧ PORTÉE : une déclaration posée après le tableau SUIVANT n'exempte pas celui d'avant
    deux = (tab(100, 999, 899)
            + "\n| | avant | après | écart |\n|---|---|---|\n| `CLAUDE.md` | 100 o | 200 o |\n"
            + "\nLes lignes ci-dessus sont fausses. Corrigé le 02/01/2027.\n")
    s, _ = juger(deux, H)
    borne("⑧ déclaration au-delà du tableau suivant : n'exempte pas",
          len(s) == 1 and s[0][0] == 3)

    # ⑨ un libellé qui n'est pas un fichier suivi n'est pas jugé — À ACCEPTER
    s, _ = juger("| `jobs_config.json` | 100 o | 777 o | **677 o** |\n", H)
    borne("⑨ autre fichier : pas jugé (À ACCEPTER)", s == [])

    # ⑩ un nombre SANS unité d'octet n'est pas une taille — À ACCEPTER (les comptes de lignes)
    s, _ = juger("| `CLAUDE.md` | 475 lignes | 476 lignes |\n", H)
    borne("⑩ nombre sans unité : pas une taille (À ACCEPTER)", s == [])

    # ⑪ une rangée à une seule taille n'est pas jugée
    s, _ = juger("| `CLAUDE.md` | 999 o |\n", H)
    borne("⑪ une seule taille : pas jugée", s == [])

    # ⑫ DÉTECTION POSITIVE : git muet → « non vérifiable », aucune accusation
    s, vus = juger(tab(100, 999, 899), {"CLAUDE.md": None})
    borne("⑫ git muet : non vérifiable, pas d'accusation",
          len(s) == 1 and "NON VÉRIFIABLE" in s[0][2] and vus == 0)

    # ⑬ EXIGENCES POSITIVES : la formulation circulaire CONSERVÉE n'accuse personne — À ACCEPTER
    s, _ = juger(tab(100, 200, 100,
                     "\nOn mesure `git cat-file -s <commit>:<fichier>` sur les deux commits "
                     "qui encadrent le geste.\n"), H)
    borne("⑬ la formulation circulaire conservée n'accuse personne (À ACCEPTER)", s == [])

    # ⑭ le séparateur de milliers insécable est lu comme un nombre
    l = "| `CLAUDE.md` | 2\u202f00\u00a00 o | 300 o |"
    borne("⑭ séparateur insécable lu", entier("2\u202f00\u00a00") == 2000
          and [entier(x.group(1)) for x in NOMBRE.finditer(l)] == [2000, 300])

    # ⑮ un écart FAUX est refusé même avec deux tailles historiques
    s, _ = juger(tab(100, 300, 999), H)
    borne("⑮ écart faux : refusé", len(s) == 1 and "écart annoncé" in s[0][2])

    # ───── le littéral de la règle, dans CLAUDE.md. On exige la lettre : prouver l'effet
    #       demanderait de fabriquer un commit, et la règle porte sur une façon d'écrire.
    try:
        CL = io.open(str(RACINE / "CLAUDE.md"), encoding="utf-8").read()
    except OSError:
        CL = ""
    borne("⑯ CLAUDE.md dit qu'on n'écrit que ce que l'écrire ne change pas",
          "on n'écrit que ce que l'écrire ne change pas" in CL)
    borne("⑰ CLAUDE.md donne la forme INDEX `git cat-file -s :<fichier>`",
          "git cat-file -s :<fichier>" in CL)
    borne("⑱ CLAUDE.md nomme l'INDEX", "INDEX" in CL)
    borne("⑲ CLAUDE.md dit que le résidu est à DIRE et jamais à poursuivre",
          re.search(r"résidu.{0,40}DIRE.{0,40}jamais à poursuivre", CL, re.S) is not None)

    # ⑳ LE `sed` DU HARNAIS, appliqué à la ligne RÉELLEMENT imprimée. Ancre ASCII sans
    #    accent : la dérive d'un libellé accentué a fait refuser TOUS les pushs le 04/11.
    #    Et c'est le DÉNOMINATEUR qu'on capture, jamais le nombre de réussies (26/10) :
    #    un lot amputé doit faire bouger le chiffre que le harnais lit.
    _ligne = "  %d/%d bornes de la taille consignee\n" % (len(jouees) - len(ko), len(jouees) + 1)
    _sed = r"s/.* [0-9]\{1,\}\/\([0-9]\{1,\}\) bornes de la taille.*/\1/p"
    _lu = subprocess.run(["sed", "-n", _sed], input=_ligne,
                         capture_output=True, text=True).stdout.strip()
    borne("⑳ le sed du harnais capture le dénominateur", _lu == str(len(jouees) + 1))

    # ───── ㉑ ㉒ LE VRAI `verdict()`, DE BOUT EN BOUT, SUR UN DÉPÔT FABRIQUÉ.
    #       On ne recopie pas la logique : on lance la fonction de production, plomberie git
    #       comprise — c'est la seule façon de prouver que la confrontation au dépôt marche.
    #       Le vrai dépôt n'est jamais touché.
    import contextlib, os, tempfile
    with tempfile.TemporaryDirectory(prefix="taille_consignee_") as d:
        dd = pathlib.Path(d)
        (dd / "outils" / "scripts").mkdir(parents=True)
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        g = lambda *a: subprocess.run(["git", *a], cwd=d, capture_output=True, env=env)
        g("init", "-q", "-b", "main")
        # un CLAUDE.md de taille CONNUE, commité : sa taille devient historique
        corps = "x" * 500
        io.open(str(dd / "CLAUDE.md"), "w", encoding="utf-8").write(corps)
        io.open(str(dd / "outils" / "scripts" / "JOBS.md"), "w", encoding="utf-8").write("y")
        g("add", "-A"); g("commit", "-q", "-m", "un")
        vraie = len(corps.encode())
        # ㉑ une rangée qui cite CETTE taille passe
        io.open(str(dd / "outils" / "scripts" / "JOBS.md"), "w", encoding="utf-8").write(
            "| | avant | apres |\n|---|---|\n| `CLAUDE.md` | %d o | %d o |\n" % (vraie, vraie))
        g("add", "-A"); g("commit", "-q", "-m", "deux")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            c1 = verdict(dd)
        borne("㉑ vrai verdict sur un dépôt fabriqué : une taille réelle passe",
              c1 == 0 and "0 signalement" in buf.getvalue())
        # ㉒ la même rangée avec une taille que ce dépôt n'a JAMAIS eue : refus nommé
        io.open(str(dd / "outils" / "scripts" / "JOBS.md"), "w", encoding="utf-8").write(
            "| | avant | apres |\n|---|---|\n| `CLAUDE.md` | %d o | 424242 o |\n" % vraie)
        g("add", "-A"); g("commit", "-q", "-m", "trois")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            c2 = verdict(dd)
        borne("㉒ vrai verdict : une taille d'aucun commit fait REFUSER, et il la nomme",
              c2 == 1 and "424242" in buf.getvalue() and "INVENT" in buf.getvalue())

    return jouees, ko


def verdict(racine=None):
    """Le verdict réel. `racine` n'est passée QUE par la borne ㉑ : la production ne la passe
    jamais, et un dépôt fabriqué permet de jouer ce verdict sans toucher le vrai dépôt."""
    r = racine or RACINE
    hist = {rel: tailles_historiques(rel, r) for rel in SUIVIS.values()}
    for rel, t in hist.items():
        print("  %-24s %s" % (rel, ("%d taille(s) historique(s)" % len(t)) if t
                              else "NON VÉRIFIABLE (git muet)"))
    total, bloquants = 0, 0
    for rel in SUIVIS.values():
        try:
            txt = io.open(str(r / rel), encoding="utf-8").read()
        except OSError:
            print("  ⚠ %s illisible — non vérifiable" % rel)
            continue
        lignes = txt.split("\n")
        rgs = rangees(txt)
        total += len(rgs)
        sig, _ = juger(txt, hist)
        for i, lib, _n in rgs:
            print("    %s l.%-6d %-24s %s" % (rel.split("/")[-1], i + 1, lib,
                                              "exemptée (déclarée fausse et datée)"
                                              if exemptee(lignes, i) else "jugée"))
        for l, lib, quoi, _n in sig:
            if "NON VÉRIFIABLE" in quoi:
                print("    ⓘ %s l.%d — %s" % (rel.split("/")[-1], l, quoi))
            else:
                print("    ✗ %s l.%d — %s" % (rel.split("/")[-1], l, quoi))
                bloquants += 1
    print("  TAILLES CONSIGNÉES : %d rangée(s) · %d signalement(s) bloquant(s)"
          % (total, bloquants))
    return 1 if bloquants else 0


if __name__ == "__main__":
    # Idiome du dépôt : `--autotest` joue les BORNES, sans argument on rend le VERDICT sur le
    # dépôt réel. Le harnais appelle les deux, et lit le DÉNOMINATEUR de la première ligne.
    if "--autotest" in sys.argv[1:]:
        jouees, ko = bornes()
        for n in ko:
            print("  ✗ %s" % n)
        print("  %d/%d bornes de la taille consignée" % (len(jouees) - len(ko), len(jouees)))
        sys.exit(1 if ko else 0)
    sys.exit(verdict())
