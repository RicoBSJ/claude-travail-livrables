#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le prompt de la veille SERAFIN-PH dit-il le PÉRIMÈTRE de la phase du 1er janvier 2027 ?

Écrit le 30/12/2026.

CE QU'IL GARDE — et c'est une OMISSION DE PORTÉE, pas un fait absent.
  Mesuré le 30/12/2026 sur les 38 premières éditions de la série : « première phase »,
  « enfants et jeunes adultes » et le périmètre du 2° du I de L. 312-1 y sont à ZÉRO
  occurrence, les trois.  Or les quatre sources primaires concordent : la phase du
  1er janvier 2027 ne vise que les ESMS du 2° du I de l'article L. 312-1 du CASF
  orientés par la CDAPH (art. L. 241-5), et ce qui s'applique aux adultes sous
  compétence ARS est le CPOM à modalités tarifaires préétablies pour cinq ans
  (annexe 6 au PLFSS 2027).  Le destinataire de la note dirige un foyer d'hébergement
  pour ADULTES : une note qui écrit « la réforme se déploie au 1er janvier 2027 » sans
  nommer son périmètre lui fait lire une réforme qui le concerne.

⛔ LA CÉCITÉ EST STRUCTURELLE.  Les trois axes de controle_edition_precedente.py
   partent du journal des corrections de N-1 : ils voient un défaut CORRIGÉ qui revient,
   jamais une portée JAMAIS DITE.  Une omission n'a pas de journal (règle du 30/12).

⛔ ON EXIGE LE LITTÉRAL.  Prouver l'EFFET demanderait claude -p, du réseau et un plafond
   déjà consommé à 104 · 106 · 105 % aux trois derniers créneaux utiles — même parti que
   le garde ② de l'assertion de tableau (18/10), desarmement_git.py (27/10),
   lettres_article5.py (21/11) et source_bo.py (30/12).

⛔ LES EXIGENCES SONT POSITIVES.  On ne teste NI l'absence de « adultes », NI celle de
   « se déploie » : le prompt, ce témoin et la consignation les écrivent tous les trois
   pour en parler — un garde négatif se mord lui-même (défaut du 17/10 sur
   `run: new TextRun`).

⛔ LE PRÉDICAT EST STRUCTUREL, EN ET, JAMAIS UNE LISTE D'IDS : « tout prompt qui parle de
   SERAFIN-PH ET de son comité stratégique », 1 sur 7.  La conjonction est MESURÉE
   nécessaire — controle-livrables porte « SERAFIN-PH » sans jamais parler du comité,
   donc un prédicat sur le seul sujet accuserait un prompt conforme.  Les deux chaînes
   PRÉEXISTENT au bloc versé, donc le prédicat n'est pas satisfait par ce qu'il garde.
   La borne ④ l'exige sur un id FABRIQUÉ qui n'existe pas au dépôt : elle seule interdit
   de revenir à une liste.

🟢 LE DISCRIMINANT EST L'APPARIEMENT PAR PARAGRAPHE, pas la présence.  « les bonnes
   chaînes sont quelque part dans la section » est satisfait par l'erreur même qu'on
   garde : il suffit de rattacher la date au paragraphe des adultes pour inverser le
   sens sans changer un mot.  Chaque fait doit vivre DANS le paragraphe qui le porte.
   Le paragraphe est une unité STRUCTURELLE du bloc (⛔ / 🎯), jamais un compte de
   caractères — une fenêtre en dur est tombée le 17/11 sur deux lignes de commentaire.

🔴 ET UNE PAIRE D'APPARIEMENT A ÉTÉ ESSAYÉE PUIS ABANDONNÉE SUR MESURE, pas sur
   raisonnement : « sous compétence exclusive ou conjointe des ARS » ↔ « CPOM » NE PEUT
   PAS ÉCHOUER, le libellé du paragraphe (« CE QUI S'APPLIQUE AUX ADULTES EST LE CPOM »)
   portant déjà la cible — les deux vivent dans le MÊME paragraphe par construction.
   C'est le témoin qui l'a dit, pas la relecture, et une borne qui ne peut pas échouer
   n'est pas une borne (26/10).  Ce qui la remplace est la borne ⑯, qui garde la
   CONDITION sous laquelle l'appariement discrimine : une désignation ne doit avoir
   qu'UN paragraphe porteur, sans quoi le `any` laisserait un paragraphe conforme
   couvrir un paragraphe fautif.

⛔ ET LA FENÊTRE DE SECTION NE FUIT PAS VERS L'AVANT : la borne ⑲ déplace les chaînes
   dans la section SUIVANTE et exige un écart.  Elle n'est pas recopiée de
   compteurs_au_log.py, dont la borne d'insertion teste autre chose (règle du 27/12 :
   une borne juste pour un point d'ancrage est fausse pour un autre).
"""
import json, pathlib, re, sys

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
assert (RACINE / "jobs_config.json").exists(), (
    "RACINE est faux : %s — ce script vit DEUX crans sous outils/, il lui faut QUATRE "
    "parent (bug payé le 23/10, le 27/10 et le 11/11)" % RACINE)
CONFIG = RACINE / "jobs_config.json"

# ──8<── TRANCHE EXÉCUTÉE PAR LE TÉMOIN — ne rien recopier de ceci ailleurs ──8<──
TITRE  = "FAIT ACQUIS — LE PÉRIMÈTRE DU 1er JANVIER 2027"
SUJET  = "SERAFIN-PH"                                      # prédicat, moitié 1
COMITE = re.compile(r"comit[ée] strat[ée]gique", re.I)     # prédicat, moitié 2

PERIM  = "2° du I de l'article L. 312-1"
CDAPH  = "L. 241-5"
DISTIN = "NE VEUT PAS DIRE"            # « jeunes adultes » ≠ « adultes »
VEHIC  = ("CPOM", "cinq ans")          # ce qui s'applique aux adultes
PHASE2 = ("SECONDE PHASE", "NE L'INVENTE PAS")
EDITO  = ("MÊME phrase", "périmètre")
FAIT   = "AUCUN appel d'outil"

# appariement : (ce qui désigne, ce qui doit vivre DANS SON paragraphe)
PAIRES = (("1er JANVIER 2027 NE CONCERNE QUE", PERIM),
          (DISTIN, "POUR ENFANTS"))


def section(prompt):
    """Fenêtre STRUCTURELLE : du titre du bloc au prochain « ## »."""
    i = prompt.find(TITRE)
    if i < 0:
        return ""
    a = prompt.rfind("\n## ", 0, i)
    a = 0 if a < 0 else a + 1
    b = prompt.find("\n## ", i)
    return prompt[a:] if b < 0 else prompt[a:b]


def concerne(prompt):
    """Prédicat en ET — mesuré nécessaire, voir la docstring."""
    return SUJET in prompt and COMITE.search(prompt) is not None


def paragraphes(s):
    return [p for p in s.split("\n\n") if p.strip()]


def apparie(s):
    """LE DISCRIMINANT : chaque fait doit vivre DANS le paragraphe qui le désigne."""
    mal = []
    paras = paragraphes(s)
    for quoi, attendu in PAIRES:
        porteurs = [p for p in paras if quoi in p]
        if not porteurs:
            mal.append("« %s » n'est nommé nulle part" % quoi)
        elif not any(attendu in p for p in porteurs):
            mal.append("« %s » n'est pas apparié à « %s » DANS SON paragraphe"
                       % (quoi, attendu))
    return mal


def ecarts(prompt):
    s = section(prompt)
    if not s:
        return ["la section du périmètre est absente (titre « %s » introuvable)" % TITRE]
    e = []
    if PERIM not in s:
        e.append("le périmètre « %s » n'est pas nommé" % PERIM)
    if CDAPH not in s:
        e.append("l'orientation CDAPH (« %s ») n'est pas nommée" % CDAPH)
    if DISTIN not in s:
        e.append("la distinction « jeunes adultes » ≠ « adultes » n'est pas posée")
    for m in VEHIC:
        if m not in s:
            e.append("le véhicule des adultes est incomplet : « %s » manque" % m)
    for m in PHASE2:
        if m not in s:
            e.append("la seconde phase n'est pas bornée : « %s » manque" % m)
    for m in EDITO:
        if m not in s:
            e.append("l'obligation éditoriale est incomplète : « %s » manque" % m)
    if FAIT not in s:
        e.append("le bloc ne se déclare pas un FAIT sans appel d'outil")
    return e + apparie(s)
# ──8<── FIN DE LA TRANCHE ──8<──


FORMAT = ("  %d/%d bornes du périmètre SERAFIN-PH — la phase du 1er janvier 2027 "
          "nomme son périmètre, et les adultes relèvent du CPOM\n")


def verdict(cfg=None):
    p = json.loads((cfg or CONFIG).read_text(encoding="utf-8"))
    vus = 0
    hors = 0
    tot = 0
    for job in p["jobs"]:
        if not concerne(job["prompt"]):
            hors += 1
            continue
        vus += 1
        e = ecarts(job["prompt"])
        tot += len(e)
        for x in e:
            print("  ✗ %s : %s" % (job["id"], x))
    if vus == 0:
        print("  ⚠️  AUCUN prompt du prédicat dans la config — rien n'a été jugé")
    print("  %d prompt(s) du prédicat · %d hors prédicat · %d écart(s)" % (vus, hors, tot))
    return 1 if tot else 0


# ─────────────────────────── témoin ───────────────────────────

BLOC = """## ⚠️ FAIT ACQUIS — LE PÉRIMÈTRE DU 1er JANVIER 2027, ET IL N'EST PAS CELUI DES ADULTES (30/12/2026)

⛔ **CE QUI SE DÉPLOIE AU 1er JANVIER 2027 NE CONCERNE QUE LES ESMS DU 2° du I de l'article L. 312-1 DU CASF** — ceux qui accompagnent des mineurs ou des jeunes adultes faisant l'objet d'une orientation de la commission mentionnée à l'article L. 241-5 (CDAPH).

⛔ **« JEUNES ADULTES » NE VEUT PAS DIRE « ADULTES »** : ce sont des jeunes adultes maintenus en établissement **POUR ENFANTS** (amendement Creton).

⛔ **CE QUI S'APPLIQUE AUX ADULTES EST LE CPOM** : modalités tarifaires préétablies pour cinq ans ; les ESMS accompagnant des adultes sous compétence exclusive ou conjointe des ARS doivent signer un CPOM.

⛔ **AUCUNE SOURCE PRIMAIRE NE NOMME LA SECONDE PHASE** — ni sa date, ni son périmètre. NE L'INVENTE PAS.

🎯 Chaque fois que tu écris que la réforme se déploie, tu nommes son périmètre dans la MÊME phrase.

⛔ Ce bloc est un FAIT : il ne te demande AUCUN appel d'outil."""

TETE = ("Tu es un agent de veille sur SERAFIN-PH. Le comité stratégique se réunit.\n\n"
        "## ⚠️ FAIT ACQUIS — LES PAGES MURÉES\n\nDu texte.\n\n")
QUEUE = "\n\n## Étape 1 — Vérification des doublons\n\nDu texte.\n"


def conforme():
    return TETE + BLOC + QUEUE


def autotest():
    ko, jouees = [], []

    def borne(nom, ok, detail=""):
        jouees.append(nom)
        if not ok:
            ko.append(nom)
            if callable(detail):
                try:
                    detail = detail()
                except Exception as e:
                    detail = "%s: %s" % (type(e).__name__, e)
            print("  ✗ %s%s" % (nom, "" if not detail else " — %s" % (detail,)))

    C = conforme()

    # ① la tranche est bien à SA place : RACINE a quatre parent (assertion au module)
    borne("① RACINE a quatre parent et la config existe", CONFIG.exists(), str(RACINE))

    # ② ACCEPTÉE : un prompt hors prédicat n'est pas accusé
    borne("② ACCEPTÉE un prompt hors prédicat n'est pas jugé",
          not concerne("Une leçon de neuropsychologie, sans aucun rapport."))

    # ③ ACCEPTÉE : le prédicat est en ET — le sujet SEUL ne suffit pas
    borne("③ ACCEPTÉE prédicat en ET : SERAFIN-PH seul ne suffit pas",
          not concerne("Relis les livrables, dont la veille SERAFIN-PH de la semaine."))

    # ④ LA DÉCISIVE : un id FABRIQUÉ portant le prédicat est jugé comme les autres
    borne("④ DÉCISIVE un id fabriqué portant le prédicat est jugé",
          concerne("SERAFIN-PH et son comité stratégique.") and
          ecarts("SERAFIN-PH et son comité stratégique.") != [])

    # ⑤ le bloc gardé ne satisfait pas À LUI SEUL le prédicat
    borne("⑤ le bloc ne satisfait pas le prédicat à lui seul", not concerne(BLOC))

    # ⑥ un prompt conforme ne rend AUCUN écart
    borne("⑥ un prompt conforme rend zéro écart", ecarts(C) == [],
          lambda: str(ecarts(C)))

    # ⑦ section absente → écart NOMMÉ
    sans = C.replace(TITRE, "FAIT ACQUIS — AUTRE CHOSE")
    borne("⑦ section absente → écart nommé",
          len(ecarts(sans)) == 1 and "absente" in ecarts(sans)[0],
          lambda: str(ecarts(sans)))

    # ⑧ à ⑭ : chaque exigence retirée → écart
    for nom, quoi in (("⑧ périmètre 2°", PERIM), ("⑨ orientation CDAPH", CDAPH),
                      ("⑩ distinction jeunes adultes", DISTIN),
                      ("⑪ véhicule « cinq ans »", "cinq ans"),
                      ("⑫ seconde phase bornée", "NE L'INVENTE PAS"),
                      ("⑬ obligation éditoriale", "MÊME phrase"),
                      ("⑭ FAIT sans appel d'outil", FAIT)):
        mute = C.replace(quoi, "·" * len(quoi))
        borne("%s retiré → écart" % nom, mute != C and ecarts(mute) != [],
              lambda m=mute, q=quoi: "substitution de « %s » : %s" % (q, ecarts(m)))

    # ⑮ APPARIEMENT ① — la date rattachée au paragraphe des ADULTES
    inv = C.replace("DU 2° du I de l'article L. 312-1 DU CASF**", "DU SECTEUR**") \
           .replace("CE QUI S'APPLIQUE AUX ADULTES EST LE CPOM",
                    "CE QUI S'APPLIQUE AUX ADULTES, 2° du I de l'article L. 312-1, EST LE CPOM")
    borne("⑮ DÉCISIVE date rattachée aux adultes → écart",
          inv != C and PERIM in section(inv) and
          any("apparié" in x for x in ecarts(inv)),
          lambda: "les chaînes sont là, l'appariement doit tomber : %s" % ecarts(inv))

    # ⑯ LA CONDITION SOUS LAQUELLE `apparie` DISCRIMINE : chaque désignation ne doit
    #    avoir QU'UN paragraphe porteur — sinon le `any` laisserait un paragraphe
    #    conforme couvrir un paragraphe fautif.  Borne née d'une paire que la mesure a
    #    dite DÉCORATIVE (voir la docstring) : on garde la condition, pas la paire.
    cnt = {q: sum(1 for p in paragraphes(section(C)) if q in p) for q, _ in PAIRES}
    borne("⑯ chaque désignation appariée n'a QU'UN paragraphe porteur",
          all(n == 1 for n in cnt.values()), lambda: str(cnt))

    # ⑰ APPARIEMENT ③ — « POUR ENFANTS » retiré de son paragraphe, remis ailleurs
    dep = C.replace("maintenus en établissement **POUR ENFANTS** (amendement Creton)",
                    "maintenus en établissement (amendement Creton)") \
           .replace("⛔ **AUCUNE SOURCE", "⛔ POUR ENFANTS. **AUCUNE SOURCE")
    borne("⑰ « POUR ENFANTS » hors de son paragraphe → écart",
          dep != C and "POUR ENFANTS" in section(dep) and
          any("apparié" in x for x in ecarts(dep)),
          lambda: str(ecarts(dep)))

    # ⑱ ACCEPTÉE : de la prose intercalaire ne fait pas tomber le bloc
    pro = C.replace("(amendement Creton).",
                    "(amendement Creton).\n\n⚠️ Une remarque intercalaire, sans rapport.")
    borne("⑱ ACCEPTÉE prose intercalaire → toujours conforme",
          pro != C and ecarts(pro) == [], lambda: str(ecarts(pro)))

    # ⑲ la fenêtre NE FUIT PAS vers l'avant : les chaînes déplacées dans la section
    #    SUIVANTE ne doivent plus compter
    coupe = TETE + BLOC.split("\n\n")[0] + "\n\n## Étape 1 — Autre section\n\n" + \
        "\n\n".join(BLOC.split("\n\n")[1:]) + "\n"
    borne("⑲ la fenêtre s'arrête au prochain ## → écart",
          PERIM in coupe and ecarts(coupe) != [],
          lambda: "tout est dans le prompt mais hors section : %s" % ecarts(coupe))

    # ⑳ ACCEPTÉE : une config sans aucun prompt du prédicat le DIT
    borne("⑳ ACCEPTÉE une config sans prompt du prédicat ne rend aucun écart",
          all(not concerne(p) for p in ("Une leçon.", "Un contrôle.")))

    # ㉑ le VRAI verdict() joué de bout en bout sur une config FABRIQUÉE conforme
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "jobs_config.json"
        f.write_text(json.dumps({"jobs": [
            {"id": "faux-veille", "prompt": conforme()},
            {"id": "faux-lecon", "prompt": "Une leçon sans rapport."}]},
            ensure_ascii=False), encoding="utf-8")
        rc = verdict(f)            # le VRAI verdict, sur une config FABRIQUÉE
    borne("㉑ le VRAI verdict() sur une config fabriquée conforme → 0", rc == 0, "rc=%d" % rc)

    # ㉒ le sed est LU DANS LE HARNAIS, jamais recopié ici — une borne qui teste une
    #    COPIE de la logique ne garde rien (15/10), et une dérive de libellé des deux
    #    côtés resterait verte.  Les nombres sont FABRIQUÉS : jamais le vrai compte,
    #    sinon la borne accuserait un sed juste (défaut du 30/12 sur source_bo).
    import subprocess
    H = RACINE / "outils" / "scripts" / "non_regression.sh"
    m = re.search(r"LU_PER=\$\(sed -n '([^']*)'", H.read_text(encoding="utf-8"))
    ligne = FORMAT % (7, 9)
    lu = ""
    if m:
        lu = subprocess.run(["sed", "-n", m.group(1)], input=ligne,
                            capture_output=True, text=True).stdout.strip()
    borne("㉒ le sed LU DANS le harnais rend le dénominateur",
          m is not None and lu == "9",
          lambda: "sed introuvable dans le harnais" if not m else "lu=%r" % lu)

    print(FORMAT % (len(jouees) - len(ko), len(jouees)), end="")
    return 1 if ko else 0


if __name__ == "__main__":
    sys.exit(autotest() if "--autotest" in sys.argv else verdict())
