#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""delegation_interdite.py — LA CONSIGNE INTERDIT-ELLE DE REDÉLÉGUER LE JOB À UN SOUS-AGENT ?

🔴 26/12/2026 — NÉ D'UN JOB QUI S'EST REDÉLÉGUÉ TROIS SAMEDIS DE SUITE ET A CREVÉ SON
PLAFOND LES TROIS FOIS. Les créneaux `muse-veille` des 12, 19 et 26/12 ont appelé l'outil
`Agent` (`general-purpose`) au premier tour et sont morts sur `error_max_budget_usd` ; le
26/12 à 4,2221 $ pour 4,00 $, en 3 tours, `stop_reason=tool_use`, la session principale
n'ayant fait que DEUX appels d'outil. Mesuré sur les transcripts, pas supposé.

⛔ DEUX MÉCANISMES, ET LE SECOND EST LE PIRE :
  ① un sous-agent démarre À FROID : il réécrit tout le contexte en cache au lieu de le lire
     — le 26/12 a écrit 2 485 382 jetons pour 785 403 lus (ratio 0,32), quand le seul
     créneau sans délégation du mois en a lu 13 953 993 pour 2 133 297 écrits (ratio 6,5) ;
  ② la délégation RÉÉCRIT LA CONSIGNE DE MÉMOIRE et en perd les deux tiers : 22 445 octets
     de prompt pour 6 512 à 7 449 octets réellement transmis — donc celui qui travaille le
     fait sans le faisceau TLS, sans le plancher de liens, sans les contrôles à appeler.

⛔ ON EXIGE LE LITTÉRAL, PAS L'EFFET. Prouver qu'un run ne délègue pas demanderait
`claude -p`, du réseau et un plafond déjà crevé quatre fois. Même parti que le garde ② de
l'assertion de tableau (18/10), `desarmement_git.py` (27/10), `lettres_article5.py` (21/11)
et `faits_imac.py` (22/11).

⛔ LES EXIGENCES SONT POSITIVES, ET C'EST UNE NÉCESSITÉ, PAS UN STYLE. On ne teste PAS
l'absence du mot « Agent » : le prompt, ce témoin et les consignations l'écrivent tous les
trois pour en parler, donc un garde négatif se mordrait lui-même — le défaut du 17/10 sur
`run: new TextRun`.

⛔ LE PRÉDICAT EST STRUCTUREL, JAMAIS UN ID. « les prompts qui suivent Muse Charm » :
1 sur 7 aujourd'hui, et la chaîne PRÉEXISTE au bloc inséré (première phrase du prompt),
donc le prédicat n'est pas satisfait par lui. Un id figé périmerait à la première
suppression de job, ce qui a bloqué TOUS les pushs les 15, 22 et 23/10.

⚠️ CE QU'IL NE GARDE PAS, ET IL FAUT LE DIRE : les SIX autres prompts délèguent aussi —
mesuré sur 35 transcripts, 22 appels `Agent`, `neuropsychologie-lecon` 4 fois sur 4 — et ce
garde ne porte que sur muse, qui est la portée de l'ordre reçu. Le porter aux six demande
sa propre mesure et son propre ordre.

Usage :
    delegation_interdite.py              # verdict sur jobs_config.json → exit 0/1
    delegation_interdite.py --autotest   # bornes figées, aucun réseau
"""
import json, pathlib, re, sys

RACINE = pathlib.Path(__file__).resolve().parent.parent.parent.parent
assert (RACINE / "jobs_config.json").exists(), (
    "RACINE mal calculée : %s — ce script vit dans outils/scripts/non_regression/, "
    "donc QUATRE parent. Le bug de tolerance_page_morte.py (23/10), coherence_skill.py "
    "(27/10) et controle_integrite_livrables.py (11/11)." % RACINE)

# ──8<── TRANCHE EXÉCUTÉE PAR LE TÉMOIN — ne rien recopier de ceci ailleurs ──8<──
PREDICAT = "Muse Charm"          # préexiste au bloc : première phrase du prompt
MARQUEUR = "AUCUNE DÉLÉGATION À UN SOUS-AGENT"
OUTIL    = "`Agent`"             # l'outil doit être NOMMÉ, pas seulement sous-entendu
PERMIS   = "Ce qui reste permis"  # sans quoi l'interdit se lit « n'emploie aucun outil »
FAIT     = "il ne te demande AUCUN appel d'outil"


def section(prompt):
    """La tranche de tête : du début du prompt au PREMIER titre « ## ».

    ⛔ STRUCTURELLE, jamais un nombre de caractères : une fenêtre en dur est tombée le
    17/11 sur deux lignes de commentaire ajoutées (categories_hook ㊽)."""
    i = prompt.find("\n## ")
    return prompt if i < 0 else prompt[:i]


def ecarts(prompt):
    """Les exigences non satisfaites par un prompt DU PRÉDICAT. Liste de libellés."""
    manque = []
    tete = section(prompt)
    if MARQUEUR not in prompt:
        manque.append("l'interdiction n'est pas écrite (« %s »)" % MARQUEUR)
    elif MARQUEUR not in tete:
        # présente, mais après le premier titre : elle serait lue trop tard — la
        # délégation a lieu AU PREMIER TOUR.
        manque.append("l'interdiction est écrite APRÈS le premier titre « ## » : "
                      "elle arrive trop tard, la délégation a lieu au premier tour")
    if OUTIL not in prompt:
        manque.append("l'outil %s n'est pas NOMMÉ : « pas de sous-agent » laisse "
                      "l'appel ouvert" % OUTIL)
    if PERMIS not in prompt:
        manque.append("rien ne dit CE QUI RESTE PERMIS : l'interdit se lirait "
                      "« n'emploie aucun outil »")
    if FAIT not in prompt:
        manque.append("le bloc ne se déclare pas comme un FAIT sans appel d'outil : "
                      "un tour de plus coûte ~3 %% sur ce job")
    return manque


def verdict(config):
    """→ (code de sortie, lignes). Détection POSITIVE : un prompt hors prédicat
    n'est jamais accusé, et une config sans prompt concerné le DIT."""
    jobs = json.loads(pathlib.Path(config).read_text(encoding="utf-8"))["jobs"]
    vus, lignes, ko = 0, [], 0
    for j in jobs:
        p = j.get("prompt", "")
        if PREDICAT not in p:
            continue
        vus += 1
        m = ecarts(p)
        if m:
            ko += 1
            for x in m:
                lignes.append("  ⛔ %s : %s" % (j["id"], x))
        else:
            lignes.append("  ✓ %s : délégation interdite, en tête, outil nommé, "
                          "permis dits, fait non procédural" % j["id"])
    if vus == 0:
        lignes.append("  ○ AUCUN prompt ne suit « %s » — rien n'est vérifié, et c'est DIT "
                      "(un vert muet serait un garde satisfait par l'absence)" % PREDICAT)
    lignes.append("DÉLÉGATION INTERDITE : %d prompt(s) du prédicat sur %d · %d écart(s)"
                  % (vus, len(jobs), ko))
    return (1 if ko else 0), lignes
# ──8<── FIN DE LA TRANCHE ──8<──


# ════════════════════════════════════════════════════════════════════════════
#  TÉMOIN — prompts FABRIQUÉS, aucun réseau, aucun tiers, aucune propriété vivante
#  dans le verdict des bornes (leçon du 17/11 : un spécimen réel qui dit aujourd'hui
#  ce qu'on veut vérifier est un piège à retardement). Le dépôt réel est jugé par le
#  SECOND appel du harnais, sur le verdict.
# ════════════════════════════════════════════════════════════════════════════
BON = (
    "Tu es expert de l'assistant Muse de Meta et de son accessoire Muse Charm.\n\n"
    "⛔ **TU EXÉCUTES CE JOB TOI-MÊME. AUCUNE DÉLÉGATION À UN SOUS-AGENT.** N'appelle ni "
    "l'outil `Agent`, ni `Task`. ✅ **Ce qui reste permis** : `Bash`, `Read`, `WebSearch`. "
    "⛔ Ce bloc est un FAIT : il ne te demande AUCUN appel d'outil.\n\n"
    "## Étape 1\nFais la veille.\n")


def cfg(tmp, prompts):
    """Écrit une config fabriquée. prompts = [(id, prompt), …]."""
    p = tmp / "jobs_config.json"
    p.write_text(json.dumps({"jobs": [{"id": i, "prompt": t} for i, t in prompts]},
                            ensure_ascii=False, indent=2), encoding="utf-8")
    return p


def autotest():
    import tempfile, subprocess
    ko, jouees = [], []

    def borne(nom, cond, detail=""):
        jouees.append(nom)
        if not cond:
            ko.append(nom)
            print("  ✗ %s%s" % (nom, (" — " + detail) if detail else ""))

    def rc(prompts, tmp):
        return verdict(cfg(tmp, prompts))

    with tempfile.TemporaryDirectory(prefix="deleg_") as d:
        tmp = pathlib.Path(d)

        # ── le prédicat ───────────────────────────────────────────────────────
        borne("① le prédicat retient un prompt qui suit Muse Charm", PREDICAT in BON)
        borne("② le prédicat PRÉEXISTE au bloc : il est dans la 1re phrase",
              PREDICAT in BON.split("\n")[0])
        hors = "Tu es expert du SERAFIN-PH. Aucune délégation n'est mentionnée.\n## Étape 1\n"
        c, l = rc([("serafin-ph-veille", hors)], tmp)
        borne("③ ACCEPTÉE : un prompt HORS prédicat n'est pas accusé", c == 0,
              "exit %d — %s" % (c, l[-1]))
        borne("③ bis : et le verdict DIT qu'il n'a rien vérifié",
              any("AUCUN prompt ne suit" in x for x in l))

        # ── le cas nominal ────────────────────────────────────────────────────
        c, l = rc([("muse-veille", BON)], tmp)
        borne("④ un prompt conforme passe", c == 0, "exit %d" % c)
        borne("⑤ et le verdict le NOMME", any("✓ muse-veille" in x for x in l))
        borne("⑥ le dénominateur compte TOUS les jobs, pas seulement le prédicat",
              "1 prompt(s) du prédicat sur 1" in l[-1], l[-1])

        # ── chaque exigence, séparément ───────────────────────────────────────
        c, l = rc([("muse-veille", BON.replace(MARQUEUR, "pas de sous-traitance"))], tmp)
        borne("⑦ l'interdiction absente REFUSE", c == 1 and
              any("n'est pas écrite" in x for x in l), "exit %d" % c)
        tard = BON.replace("## Étape 1\n", "## Étape 1\n⛔ **%s**\n" % MARQUEUR, 1)
        tard = tard.replace("TU EXÉCUTES CE JOB TOI-MÊME. %s.**" % MARQUEUR,
                            "TU EXÉCUTES CE JOB TOI-MÊME.**", 1)
        # ⚠️ une construction de témoin DOIT prouver qu'elle a modifié le texte : sinon
        #    elle ressemble à une borne qui ne mord pas (26/10).
        borne("⑧ préalable : la construction a bien DÉPLACÉ l'interdiction",
              tard != BON and tard.count(MARQUEUR) == 1 and
              MARQUEUR not in section(tard),
              "%d occurrence(s), en tête : %s" % (tard.count(MARQUEUR),
                                                 MARQUEUR in section(tard)))
        c, l = rc([("muse-veille", tard)], tmp)
        borne("⑧ l'interdiction écrite APRÈS le premier titre REFUSE — elle arrive "
              "trop tard, la délégation a lieu au premier tour",
              c == 1 and any("trop tard" in x for x in l), "exit %d" % c)
        c, l = rc([("muse-veille", BON.replace(OUTIL, "l'outil de délégation"))], tmp)
        borne("⑨ l'outil `Agent` non NOMMÉ REFUSE", c == 1 and
              any("n'est pas NOMM" in x for x in l), "exit %d" % c)
        c, l = rc([("muse-veille", BON.replace(PERMIS, "Au passage"))], tmp)
        borne("⑩ sans « ce qui reste permis », REFUSE : l'interdit se lirait "
              "« n'emploie aucun outil »", c == 1 and
              any("RESTE PERMIS" in x for x in l), "exit %d" % c)
        c, l = rc([("muse-veille", BON.replace(FAIT, "lis-le"))], tmp)
        borne("⑪ le bloc qui ne se déclare pas FAIT sans appel d'outil REFUSE",
              c == 1 and any("FAIT" in x for x in l), "exit %d" % c)

        # ── la fenêtre est STRUCTURELLE ───────────────────────────────────────
        gonfle = BON.replace("Muse Charm.\n", "Muse Charm.\n" + ("Commentaire. " * 400) + "\n", 1)
        c, _ = rc([("muse-veille", gonfle)], tmp)
        borne("⑫ ACCEPTÉE : 4 800 caractères insérés AVANT le bloc ne le font pas "
              "tomber — la fenêtre est structurelle, pas un compte de caractères",
              c == 0, "exit %d" % c)
        borne("⑬ et `section()` s'arrête bien au premier « ## »",
              section(BON).rstrip().endswith("AUCUN appel d'outil.")
              and "Étape 1" not in section(BON) and len(section(BON)) < len(BON),
              "fin=%r" % section(BON)[-40:])

        # ── plusieurs prompts ─────────────────────────────────────────────────
        c, l = rc([("serafin-ph-veille", hors), ("muse-veille", BON)], tmp)
        borne("⑭ un prompt conforme à côté d'un prompt hors prédicat : exit 0 sur 2 jobs",
              c == 0 and "1 prompt(s) du prédicat sur 2" in l[-1], l[-1])
        c, l = rc([("a", BON), ("b", BON.replace(OUTIL, "x"))], tmp)
        borne("⑮ deux prompts du prédicat : le fautif seul est accusé",
              c == 1 and sum(1 for x in l if x.startswith("  ⛔")) == 1, "%s" % l)

        # ── le dépôt réel, par le VRAI verdict ────────────────────────────────
        reel = RACINE / "jobs_config.json"
        c, l = rc([("x", BON)], tmp)   # garde que rc() marche encore
        c2, l2 = verdict(reel)
        borne("⑯ le VRAI jobs_config.json passe le VRAI verdict", c2 == 0,
              "exit %d — %s" % (c2, l2[-1] if l2 else "(rien)"))
        borne("⑰ et il y trouve EXACTEMENT un prompt du prédicat",
              "1 prompt(s) du prédicat sur" in l2[-1], l2[-1])

        # ── le sed du harnais, LU dans le harnais ─────────────────────────────
        h = (RACINE / "outils" / "scripts" / "non_regression.sh").read_text(
            encoding="utf-8", errors="replace")
        m = re.search(r"LU_DEL=\$\(sed -n '([^']*)'", h)
        borne("⑱ le harnais lit le dénominateur par un sed — et on le LIT ici au lieu "
              "de le recopier (15/10)", m is not None,
              "aucun sed LU_DEL dans non_regression.sh")
        if m:
            import subprocess as _sp
            ligne = "%d/%d bornes de delegation interdite\n" % (len(jouees) - len(ko), len(jouees))
            lu = _sp.run(["sed", "-n", m.group(1)], input=ligne,
                         capture_output=True, text=True).stdout.strip()
            borne("⑲ et ce sed, appliqué à la ligne RÉELLEMENT imprimée, rend le "
                  "DÉNOMINATEUR", lu == str(len(jouees)), "lu=%r" % lu)

    print("  %d/%d bornes de delegation interdite — la consigne interdit de redeleguer "
          "le job a un sous-agent" % (len(jouees) - len(ko), len(jouees)))
    return 1 if ko else 0


if __name__ == "__main__":
    if "--autotest" in sys.argv:
        sys.exit(autotest())
    code, lignes = verdict(RACINE / "jobs_config.json")
    for x in lignes:
        print(x)
    sys.exit(code)
