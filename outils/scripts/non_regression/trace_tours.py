#!/usr/bin/env python3
"""Témoin de `trace_tours.py` — ce qu'une tentative de `claude -p` a RÉELLEMENT fait.

⛔ TRANSCRIPTS FABRIQUÉS, et c'est dit : les vrais vivent hors du dépôt
   (~/.claude/projects/), l'utilisateur peut les effacer, et un compte attendu sur eux
   périmerait tout seul en bloquant TOUS les pushs — ce qui est arrivé les 15, 22 et
   23/10, le 04/11 et le 22/11. Aucun réseau, aucun tiers, aucune session vivante.
⛔ RIEN N'EST RECOPIÉ : la tranche `──8<── MESURE` est LUE dans le contrôle puis
   exécutée (règle du 15/10/2026). Les deux seuls littéraux écrits ici sont les seuils,
   et une borne exige qu'ils soient ceux du contrôle.
"""
import io, json, os, pathlib, re, sys

ICI = pathlib.Path(__file__).resolve().parent
CONTROLE = ICI.parent / "trace_tours.py"
JOUEES, KO = [], []

def borne(nom, condition):
    JOUEES.append(nom)
    if not condition:
        KO.append(nom)

src = open(CONTROLE, encoding="utf-8").read()
DEB, FIN_ = "# ──8<── MESURE", "# ──8<── FIN MESURE"
borne("① la mesure est EXTRAITE du controle (les deux marqueurs sont la)",
      DEB in src and FIN_ in src and src.index(DEB) < src.index(FIN_))
tranche = src[src.index(DEB):src.index(FIN_)] if (DEB in src and FIN_ in src) else ""
G = {"json": json, "re": re}
exec(compile(tranche, str(CONTROLE), "exec"), G)
mesure, ligne_trace, alerte = G["mesure"], G["ligne_trace"], G["alerte"]
RATIO, PLANCHER = G["RATIO_ALERTE"], G["PLANCHER_OUTILS"]

# ─── fabrication d'un transcript ────────────────────────────────────────────────────
def tr(consigne="consigne du job", tours=(), compactions=0):
    """`tours` : liste de (nom_outil, octets_du_resultat)."""
    L = [json.dumps({"type": "user", "message": {"role": "user", "content": consigne}})]
    for nom, n in tours:
        L.append(json.dumps({"type": "assistant", "message": {"role": "assistant",
                 "content": [{"type": "tool_use", "name": nom}]}}))
        L.append(json.dumps({"type": "user", "message": {"role": "user",
                 "content": [{"type": "tool_result", "content": "x" * n}]}}))
    for _ in range(compactions):
        L.append(json.dumps({"type": "user", "message": {"role": "user",
                 "content": G["MARQUE_COMPACTION"] + " …"}}))
    return [l + "\n" for l in L]

c, o, tot, gros, cons = mesure(tr("ma consigne", [("Bash", 10), ("Read", 20)], 1))
borne("② une compaction est comptee", c == 1)
borne("③ les appels d'outils sont comptes PAR NOM", o == {"Bash": 1, "Read": 1})
borne("④ les octets de resultats sont cumules et le plus gros retenu",
      tot == 30 and gros == 20)
borne("⑤ la consigne est mesuree, pas recopiee", cons == len("ma consigne"))
borne("⑥ la mesure ne rend QUE des nombres et des noms d'outils (ACCEPTEE)",
      all(isinstance(x, (int, dict)) for x in (c, o, tot, gros, cons))
      and all(isinstance(k, str) and isinstance(v, int) for k, v in o.items()))

# ─── l'alerte : ratio ET plancher ───────────────────────────────────────────────────
inc = tr("c", [("Bash", 100)] * 3 + [("Read", 100)], 3)          # l'incident du 25/12
c1, o1, t1, g1, _ = mesure(inc)
a1 = alerte(c1, o1, g1)
borne("⑦ 3 compactions pour 4 appels : ALERTE, et elle designe les INSTRUCTIONS",
      a1 is not None and "POIDS DES INSTRUCTIONS" in a1)
c2, o2, t2, g2, _ = mesure(tr("c", [("Bash", 100)], 1))          # ratio 1,00, 1 outil
borne("⑧ ratio 1,00 sur UN SEUL appel : PAS d'alerte — le plancher porte tout "
      "(ACCEPTEE, decisive)", alerte(c2, o2, g2) is None)
c3, o3, t3, g3, _ = mesure(tr("c", [("Bash", 100)] * 71, 4))     # session saine mesuree
borne("⑨ 4 compactions pour 71 appels : PAS d'alerte — ratio 0,06 (ACCEPTEE)",
      alerte(c3, o3, g3) is None)
c4, o4, t4, g4, _ = mesure(tr("c", [("WebFetch", 60000)] + [("Bash", 10)] * 9, 0))
a4 = alerte(c4, o4, g4)
borne("⑩ un resultat de 60 000 o : alerte DIFFERENTE, qui designe l'acquisition",
      a4 is not None and "acquisition" in a4 and "INSTRUCTIONS" not in a4)
borne("⑪ les deux seuils sont au LITTERAL dans le controle",
      "RATIO_ALERTE = 0.5" in src and "PLANCHER_OUTILS = 4" in src
      and RATIO == 0.5 and PLANCHER == 4)
borne("⑫ la bande 0,43-0,74 est VIDE : un ratio de 0,42 sur 19 appels n'alerte pas "
      "(ACCEPTEE)", alerte(8, {"Bash": 19}, 100) is None)

# ─── une seule construction de ligne, et elle NOMME ce qu'elle a compte ──────────────
l = ligne_trace(3, {"Bash": 3, "Read": 1}, 10122, 7999, 56258, 437024)
borne("⑬ la ligne porte le prefixe [trace] et ses six nombres",
      l.startswith("[trace] tours :") and all(str(n) in l for n in
      (3, 4, 10122, 7999, 56258, 437024)) and "Bash×3" in l and "Read×1" in l)
borne("⑭ une seule fonction construit la ligne — production et temoin ne peuvent pas "
      "diverger", src.count("def ligne_trace(") == 1 and "ligne_trace(" in src)

# ─── ce que le controle DIT quand il ne peut pas mesurer ────────────────────────────
borne("⑮ sans transcript, il le DIT et n'invente aucun chiffre (ACCEPTEE)",
      "rien n'est mesuré" in src and "introuvable" in src)
borne("⑯ le dossier de transcripts est DERIVE du chemin du depot, jamais ecrit en dur",
      "re.sub(" in src and ".claude" in src and "projects" in src
      and "-Users-" not in src)

# ─── le cablage dans run_job.sh ─────────────────────────────────────────────────────
RJ = (ICI.parent / "run_job.sh").read_text(encoding="utf-8")
# ⛔ COMMENTAIRES RETIRES AVANT DE CHERCHER L'APPEL : le bloc de trace PARLE de
#    `trace_tours.py` dans son commentaire, donc un test textuel serait satisfait par sa
#    propre documentation — la coquille citee qui s'immunise elle-meme (27/10/2026), et
#    c'est le sabotage S5 qui l'a dit, pas la relecture. Meme remede que `code_seul()`
#    de categories_hook.py (11/11/2026) : un recensement d'APPELS, pas textuel.
def code_seul(texte):
    return "\n".join(l for l in texte.splitlines() if not l.lstrip().startswith("#"))
RJ_CODE = code_seul(RJ)
borne("⑰ run_job.sh APPELLE vraiment le script, commentaires retires — une fonction "
      "juste jamais appelee n'ecrit dans aucun log",
      'trace_tours.py" "$SESSION"' in RJ_CODE)
bloc = RJ[RJ.index("TRACE DES TOURS"):RJ.index("TRACE DES TOURS") + 1400] if "TRACE DES TOURS" in RJ else ""
borne("⑱ la trace NE TOUCHE PAS au code de sortie du job (ACCEPTEE)",
      bloc != "" and "EXIT=" not in bloc)
borne("⑲ l'identifiant de session est extrait du JSON final, sinon la trace le DIT",
      "session_id" in RJ and "non mesurés (identifiant de session" in RJ)

# ⛔ LE SED EST *LU DANS LE HARNAIS*, JAMAIS RECOPIE (15/10/2026), ET C'EST LA BORNE QUI
#    AURAIT ATTRAPE MON PROPRE DEFAUT : mon remplacement « \1 » avait ete ecrit par un
#    heredoc Python non brut, donc « \1 » etait devenu l'OCTET DE CONTROLE 0x01 — le sed
#    rendait un caractere invisible, le harnais lisait un denominateur qui n'etait pas un
#    nombre, et il refusait un lot VERT a 19/19 en imprimant « ✗  borne(s) jouee(s) ».
import subprocess as _sp, re as _re
_HARNAIS = (ICI.parent / "non_regression.sh").read_text(encoding="utf-8")
_m = _re.search(r"LU=\$\(sed -n '([^']*bornes trace des tours[^']*)'", _HARNAIS)
_sed = _m.group(1) if _m else ""
_essai = ("%d/%d bornes trace des tours — libelle quelconque" % (7, 11))
_lu = _sp.run(["sed", "-n", _sed], input=_essai, capture_output=True, text=True).stdout.strip() if _sed else ""
borne("⑳ le sed DU HARNAIS, lu dans le harnais, rend le DENOMINATEUR sur la ligne "
      "reellement imprimee", _sed != "" and _lu == "11")

LIGNE = ("%d/%d bornes trace des tours — ce qu'une tentative a reellement fait est "
         "mesure, et rien de son contenu n'entre dans le log"
         % (len(JOUEES) - len(KO), len(JOUEES)))
print(LIGNE)
for n in KO:
    print("  ✗ %s" % n)
sys.exit(1 if KO else 0)
