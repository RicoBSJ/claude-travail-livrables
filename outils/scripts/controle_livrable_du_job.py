#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""controle_livrable_du_job.py — un livrable poussé vient-il d'une exécution RÉUSSIE ?

POURQUOI (16/10/2026). Le `TOURS_MINI` et le fail-fast du plafond existent pour empêcher
qu'un document sorte sans que personne l'ait vérifié : un job qui meurt laisse son travail
sur le disque, sans commit ni push, et c'est délibéré. Mais rien ne dit, au moment d'un
push MANUEL, que le document poussé vient d'une exécution morte.

Incident fondateur : la veille `ai-act` du 16/10/2026. Le job meurt sur
`error_max_budget_usd` — 3,2339 $ pour 3,00 $, 108 %, 34 tours, `stop_reason=tool_use` —
après avoir écrit un `.docx` de 17 159 octets, et sans lancer AUCUN contrôle : ni
`controle_attributions.py`, ni son étape 5 bis, ni `non_regression.sh`. Le document a été
publié le jour même après une vérification MANUELLE. C'est défendable — tout avait été
rejoué — mais cela contourne à la main le garde-fou qui existe pour ça, et « personne »,
dans « publier ce que personne n'a vérifié », c'était moi.

🔴 BLOQUANT DEPUIS LE 16/10/2026, SUR DÉCISION EXPLICITE — ET AVEC UNE EXEMPTION PAR
DÉCLARATION, SANS LAQUELLE IL SERAIT UN PIÈGE. Il s'appuie sur le run qui a produit le
fichier, un fait qui ne change JAMAIS : sans exemption, le livrable du 16/10 et chacune de
ses corrections futures seraient refusés indéfiniment, et le push de correction mené le jour
même aurait été bloqué. Le document doit donc DIRE LUI-MÊME les deux choses — ① que son
exécution a échoué ou crevé son plafond, ET ② qu'il a été relu hors du job. Une phrase dans
son journal des corrections suffit, et elle reste lisible par qui le relira, ce qu'un
avertissement de harnais n'est pas.

⚠️ CE QUE CE PASSAGE EN BLOQUANT ENFREINT, ET IL FAUT LE DIRE : la règle du 14/10/2026 veut
qu'un motif tourne en AVERTISSEMENT sur quelques éditions neuves avant de bloquer, parce
qu'un balayage rétrospectif ne mesure pas la variabilité de ce qui vient — les 73 éditions
du 12/10 précédaient toutes leur contrôle, et la 74e l'a cassé en moins de 48 h. Ici, le
motif a tourné en avertissement UNE journée, sur UN cas. Ce qui borne le risque n'est donc
pas l'observation mais l'exemption : un faux refus se lève en écrivant une phrase dans le
livrable, pas en modifiant un contrôle.

Usage : controle_livrable_du_job.py [--logs <dossier>] <doc.docx> [...]
        controle_livrable_du_job.py --table [<racine> <logs>]
Rend 1 s'il reste un document issu d'un run échoué SANS déclaration, 0 sinon. Sortie vide si
tous viennent d'un run réussi, ou si aucun log ne correspond (un document écrit à la main
n'est pas en cause).
"""
import glob, json, os, re, subprocess, sys, unicodedata, zipfile

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOGS = os.path.join(RACINE, "outils", "scripts", "logs")


# 🔴 LES DOSSIERS DES JOBS SUPPRIMÉS — AJOUTÉ LE 24/10/2026.
#    LE TROU. La table venait de jobs_config.json SEULE, donc SUPPRIMER UN JOB RENDAIT SES
#    LIVRABLES INVISIBLES à ㊳, rétroactivement et définitivement. Le contrôle ne refusait pas :
#    il ne disait PLUS RIEN — sortie vide, exit 0, et la ligne 🔗 disparaissait du hook. Mesuré
#    à la suppression d'`astrologie-karmique-lecon` le 22/10/2026 : 135 des 294 .docx du dépôt
#    vivent dans un dossier sans job. Un job supprimé ne produit plus de livrable NEUF, donc le
#    trou ne mord que sur un document CORRIGÉ — et c'est exactement ce que fait un ordre
#    « corrige X ». Corriger une leçon d'un parcours clos contournait ㊳ en entier. C'est le
#    jumeau aveugle de l'exemption par déclaration : celle-ci existe pour qu'un document corrigé
#    ne soit pas refusé à jamais ; ici il n'était JAMAIS vérifié.
#    COMMENT L'ID EST DÉDUIT, ET POURQUOI C'EST SÛR. Un dossier donne « <nom>-lecon » ou
#    « <nom>-veille », et la déduction n'est retenue QUE si logs/ porte au moins un log de ce
#    préfixe : le nom d'un log EST l'id du job qui l'a écrit, donc la table ne s'invente aucun
#    job. Les ids ne contiennent jamais « _ » et le glob exige « <id>_ » : aucun appariement par
#    préfixe sur un id plus long. Les DEUX suffixes sont essayés, celui de la racine d'abord —
#    cas mesuré : `nocode-ia-veille`, un id en « -veille » dont les leçons sont rangées dans
#    livrables/lecons/nocode-ia/.
#    ⛔ LA CONFIG GAGNE TOUJOURS : un dossier qu'elle couvre n'est jamais redéduit, donc
#    « has-actualite » reste rbpp-pipeline et ne devient pas un « has-actualite-veille » inventé.
#    ⚠️ CE QUE CELA NE RÉPARE PAS, ET IL FAUT LE DIRE. run_job.sh purge les logs à 30 jours
#    (`find "$LOG_DIR" -name "*.log" -mtime +30 -delete`). Des 135 documents aveugles, 20
#    seulement ont encore le log de leur jour : les 115 autres sont hors de portée de ㊳ quoi
#    qu'en dise la table, et une liste de dossiers écrite EN DUR n'y changerait rien non plus.
#    La portée se réduira donc d'elle-même avec les logs — mais la table, elle, n'aura plus
#    besoin d'être tenue à jour à chaque suppression. `--table` IMPRIME les dossiers qu'il ne
#    peut pas attribuer, pour que ce reste soit visible au lieu d'être silencieux.
SUFFIXES = (("livrables/lecons", "lecon", "veille"), ("sources/veille", "veille", "lecon"))
_MEMO = {}


def table(racine=None, logs=None):
    """(dossier → job, dossiers venus de la config, dossiers qu'aucun log n'attribue)."""
    racine, logs = racine or RACINE, logs or LOGS
    if (racine, logs) in _MEMO:
        return _MEMO[(racine, logs)]
    m, sans_log = {}, []
    try:
        cfg = json.load(open(os.path.join(racine, "jobs_config.json"), encoding="utf-8"))["jobs"]
    except OSError:
        cfg = []
    for j in cfg:
        liv = j.get("livrable", "")
        # 🔴 TOUS LES DOSSIERS, PAS LE PREMIER — CORRIGÉ LE 20/10/2026. La version d'origine
        #    prenait `re.search`, donc le PREMIER dossier d'un champ `livrable` qui en liste
        #    plusieurs. Celui de rbpp-pipeline est
        #    « sources/veille/rbpp/ + sources/veille/has-actualite/ + livrables/quiz/ + … » :
        #    seul `rbpp` entrait dans la table, et `has-actualite` rendait None. Conséquence
        #    mesurée : ㊳, BLOQUANT depuis le 16/10, n'a JAMAIS vu les notes d'Étape 7 de ce job
        #    — les 16 éditions has-actualite du dépôt. Une note produite par un run mort y
        #    serait partie sans que ㊳ dise un mot. `findall` ferme le trou en une ligne.
        # 🔴 ET UN CHAMP `livrable` QUI NE PORTE AUCUN DOSSIER DE TROISIÈME NIVEAU RENDAIT
        #    RIEN — CORRIGÉ LE 27/12/2026. Les trois motifs ci-dessus exigent
        #    « <prefixe>/<dossier>/ » ; or celui de controle-livrables est
        #    « livrables/controles/YYYY-MM-DD_controle-livrables.docx », où le dossier qui
        #    contient le fichier est DÉJÀ le second niveau. Conséquence MESURÉE : la table
        #    n'attribuait que 7 dossiers, `controles` n'en était pas, et ㊳ — BLOQUANT depuis
        #    le 16/10 — rendait sur ces notes une SORTIE VIDE avec exit 0. La note qui audite
        #    tous les autres livrables était le seul livrable que l'audit ne voyait pas, et
        #    c'est ce qui a laissé passer sans contradiction la publication du 27/12 20:53,
        #    issue d'un run marqué exit 7.
        # ⛔ LE QUATRIÈME MOTIF EST STRUCTUREL, JAMAIS UN PRÉFIXE EN DUR : « le dossier qui
        #    contient le fichier nommé », quel que soit son niveau. Mesuré sur les 7 champs
        #    `livrable` : il ajoute EXACTEMENT `controles` et rien d'autre — les six autres
        #    jobs rendent déjà leurs dossiers par les trois premiers motifs.
        # ⚠️ ET IL NE S'APPLIQUE QU'AUX CHEMINS QUI NOMMENT UN FICHIER `.docx` : les
        #    « livrables/quiz/ » et « livrables/infographies/ » de rbpp-pipeline n'en
        #    nomment aucun, donc ils restent hors table. C'est VOULU et mesuré : leurs
        #    19 et 37 fichiers sont des .pptx, que ce contrôle ne sait pas lire (il passe
        #    par extract_docx.py), et son exemption par déclaration suppose un texte dans
        #    le document. Les couvrir est un autre chantier, pas un oubli.
        for mot in (r"livrables/lecons/([a-z0-9-]+)/", r"sources/veille/([a-z0-9-]+)/",
                    r"lecon-([a-z0-9-]+)_NN",
                    r"(?:livrables|sources)/(?:[a-z0-9_-]+/)*?([a-z0-9-]+)/[^/\s]*\.docx"):
            for nom in re.findall(mot, liv):
                m[nom] = j["id"]
    issus = set(m)
    for sous, propre, autre in SUFFIXES:
        base = os.path.join(racine, *sous.split("/"))
        for nom in (sorted(os.listdir(base)) if os.path.isdir(base) else []):
            if nom in issus or not os.path.isdir(os.path.join(base, nom)):
                continue
            essais = [("%s-%s" % (nom, s),
                       glob.glob(os.path.join(logs, "%s-%s_*.log" % (nom, s))))
                      for s in (propre, autre)]
            retenus = [job for job, l in essais if l]
            if retenus:
                m[nom] = retenus[0]
            else:
                sans_log.append((nom, essais[0][0]))
    _MEMO[(racine, logs)] = (m, issus, sans_log)
    return _MEMO[(racine, logs)]


def jobs_par_dossier(racine=None, logs=None):
    return table(racine, logs)[0]


def imprime_table(racine=None, logs=None):
    """`--table` : la table, sa provenance, et ce qu'elle ne peut PAS attribuer."""
    m, issus, sans_log = table(racine, logs)
    supprimes = sorted(d for d in m if d not in issus)
    for d in sorted(m):
        if d in issus:
            print("  config   %-26s → %s" % (d, m[d]))
    for d in supprimes:
        n = len(glob.glob(os.path.join(logs or LOGS, "%s_*.log" % m[d])))
        print("  supprimé %-26s → %-30s (%d log(s))" % (d, m[d], n))
    for d, job in sorted(sans_log):
        print("  ○ %s : aucun log de « %s » — ㊳ reste muet sur ce dossier" % (d, job))
    print("  table : %d dossier(s) attribué(s) — %d de la config, %d de job(s) supprimé(s), "
          "%d hors de portée" % (len(m), len(m) - len(supprimes), len(supprimes), len(sans_log)))
    return 0


def job_du_document(chemin):
    """Le job dont ce document est un livrable, ou None.

    27/12/2026 — ON PREND LE DOSSIER QUI CONTIENT LE DOCUMENT, puis on le cherche dans
    la table. L'ancienne forme exigeait « livrables/lecons/<d>/ » ou « sources/veille/<d>/ »
    et ratait donc TOUT document posé au second niveau, dont les notes de
    livrables/controles/ : elle rendait None, le contrôle n'imprimait RIEN et sortait en 0.
    ⛔ La règle reste ANCRÉE sous livrables/ ou sources/ — sans cet ancrage, n'importe quel
       chemin dont le dossier parent porte le nom d'une clé de la table serait attribué.
    ⛔ Et un dossier ABSENT de la table rend toujours None : livrables/documents/ (13 .docx)
       n'appartient à aucun job, et il ne doit pas en recevoir un."""
    d = chemin.replace(os.sep, "/")
    if not re.search(r"(?:^|/)(?:livrables|sources)/", "/" + d):
        return None
    parent = os.path.basename(os.path.dirname(d))
    if not re.fullmatch(r"[a-z0-9-]+", parent or ""):
        return None
    return jobs_par_dossier().get(parent)


def run_du_jour(job, jour):
    """Le log du run qui a produit un document daté YYYY-MM-DD, s'il existe."""
    motif = os.path.join(LOGS, "%s_%s_*.log" % (job, jour.replace("-", "")))
    return sorted(glob.glob(motif))


# ⚠️ EXEMPTION PAR DÉCLARATION — AJOUTÉE LE 16/10/2026, QUAND ㊳ EST DEVENU BLOQUANT.
#    Sans elle, ㊳ bloquant serait un PIÈGE et non un garde : il s'appuie sur le run qui a
#    produit le fichier, un fait qui ne change JAMAIS. Le livrable du 16/10 — et CHACUNE de
#    ses corrections futures — seraient refusés indéfiniment ; le push de correction mené le
#    jour même aurait été bloqué. C'est l'idiome du dépôt qui donne la sortie : ㉜ et ㉞ ne
#    refusent pas ce qui est DÉCLARÉ, « ce qui est attendu, c'est une déclaration ».
#    BORNE EN « ET », PAS EN « OU » : la leçon du 14/10/2026, où une borne « ≤4 mots OU
#    dénoncée » a refusé un livrable juste et où le « ET » a tenu. Le document doit dire
#    LES DEUX : ① que l'exécution a échoué ou crevé son plafond, ET ② qu'il a été relu
#    hors du job. Un seul des deux ne suffit pas — « plafond » seul est un mot que n'importe
#    quelle note sur les budgets peut porter.
#    NFC D'ABORD : les marqueurs du dépôt s'écrivent tantôt « é » précomposé, tantôt
#    « e » + U+0301, et les variantes sans accent ne sont pas de la redondance.
ECHEC_DIT = re.compile(r"plafond de co[uû]t|d[ée]passement de (?:budget|plafond)"
                       r"|error_max_budget|mort(?:e)? sur son plafond"
                       r"|ex[ée]cution [ée]chou[ée]+|job .{0,30}est mort", re.I)
RELU_DIT = re.compile(r"relue? (?:puis|et) publi|v[ée]rifi[ée]e?s? [àa] la main"
                      r"|audit men[ée] [àa] la main|contr[ôo]les? rejou[ée]"
                      r"|relue? [àa] la main|publi[ée]e? s[ée]par[ée]ment", re.I)


# ─────────────────────────────────────────────────────────────────────────────
# 🔗 LE DÉCOMPTE DES URL ÉCARTÉES — AJOUTÉ LE 20/10/2026, ET IL N'EST PAS BLOQUANT.
#    POURQUOI. Les neuf prompts prescrivent la même vérification obligatoire des liens avant
#    publication, et jusqu'au 20/10 ils la passaient SANS le faisceau de certificats : sur un
#    site dont la chaîne est incomplète — has-sante.fr depuis le 08/10 — le test rendait 000, et
#    la table de traitement de chaque prompt écarte ce code. Une source parfaitement valide était
#    donc jetée, et RIEN ne pouvait le voir : un livrable ne garde aucune trace des liens qu'il a
#    renoncé à citer. Le trou était dans l'observabilité, pas seulement dans la commande.
#    CE QUE CELA LIT. Depuis le 20/10 chaque prompt doit écrire dans son récapitulatif une ligne
#    « 🔗 Liens : N testés · X retenus · Y écartés (codes : …) ». Ce contrôle la relève dans le log
#    du run et la REND VISIBLE, en signalant tout 000 — le seul code qui ne dit rien de la page.
#    ⚠️ NON BLOQUANT, ET DÉLIBÉRÉMENT. La règle du 14/10 veut qu'un motif avertisse sur des
#    exécutions NEUVES avant de bloquer : ici il n'y en a aucune, la consigne datant du jour même.
#    Et un décompte absent peut venir d'un prompt qui n'a rien eu à tester. Les logs ANTÉRIEURS au
#    20/10/2026 sont muets par construction : on ne leur reproche rien.
CONSIGNE = "2026-10-20"          # date de la consigne : avant elle, un log muet est normal

# 🔴 24/10/2026 — LE MOTIF EXIGEAIT LE SÉPARATEUR COLLÉ AU NOM DU CHAMP, ET IL EST RESTÉ MUET
#    SUR LE RUN QUI ÉCARTAIT LE PLUS DE LIENS. La forme d'origine demandait
#    « (\d+)\s*retenus?\s*[·|-] » : entre le mot du champ et le séparateur, rien que des blancs.
#    Le rattrapage d'ai-act du 24/10 a écrit « 🔗 Liens : 16 testés · 8 retenus DANS LA NOTE ·
#    8 écartés (codes : 403×3, 202×2, pertinence×3) » — treize caractères de trop, et le contrôle
#    a répondu que le récapitulatif ne disait pas combien d'URL avaient été testées. Il a donc été
#    inerte sur l'édition qui écartait CINQ liens sur un code HTTP, c'est-à-dire exactement le cas
#    pour lequel il a été écrit le 20/10. Rien n'a été perdu — aucun 000 parmi les codes — mais le
#    garde n'a pas gardé.
#    🔴 ET IL PERDAIT SILENCIEUSEMENT LES CODES D'UN SECOND LOG, CE QUE PERSONNE N'AVAIT VU :
#    placement-financier du 24/10 écrit « 🔗 **Liens : 6 testés · 6 retenus · 0 écarté** (codes :
#    aucun rejet) ». Le gras Markdown « ** » n'est pas un blanc : le groupe des codes échouait et,
#    étant optionnel, rendait la chaîne vide. Le décompte était lu, les codes muets.
#    LA BORNE EST MESURÉE SUR LES 59 LOGS DU DOSSIER, PAS DEVINÉE. Tolérance de caractères
#    intercalaires entre le mot d'un champ et le séparateur suivant : il en faut 13 pour le cas
#    réel, 18 pour les trois cas réels, et le balayage de 10 à 60 ne fait changer AUCUN autre
#    verdict — 2 gains, 0 régression. Plancher à 40, soit 2,2× le besoin mesuré.
#    ⚠️ CE QUI REND L'ÉLARGISSEMENT SÛR EST STRUCTUREL, PAS LE CHIFFRE : la classe
#    « [^·|\-\n] » EXCLUT LES SÉPARATEURS. La tolérance ne peut donc JAMAIS franchir un « · »
#    pour aller chercher les nombres d'un autre décompte, et le séparateur de chaque champ reste
#    le PREMIER qui suit. Mesuré : « Liens : 16 testés · sources : 12 tentées · 9 retenus ·
#    3 écartés » reste None jusqu'à une tolérance de 60. Et « \n » est exclu pour qu'un décompte
#    ne puisse pas se recoller d'une ligne à l'autre.
#    ⚠️ CE QUE LA BORNE COÛTE, ET C'EST DIT : un champ verbeux contenant un TIRET
#    (« 8 retenus hors-sujet · ») n'est pas lu, le tiret étant lui-même un séparateur accepté.
INTER = r"[^·|\-\n]{0,40}"        # entre le mot d'un champ et le séparateur qui le suit
FIN   = r"[^·|\-\n(]{0,40}"       # idem avant la parenthèse des codes : « ( » doit rester joignable
LIENS = re.compile(r"Liens\s*:\s*(\d+)\s*test[ée]s?" + INTER + r"[·|-]\s*"
                   r"(\d+)\s*retenus?" + INTER + r"[·|-]\s*"
                   r"(\d+)\s*[ée]cart[ée]s?" + FIN +
                   r"(?:\(codes?\s*:\s*([^)]*)\))?", re.I)


def liens_du_log(txt):
    """(testés, retenus, écartés, codes) si le récapitulatif porte sa ligne, sinon None."""
    m = LIENS.search(unicodedata.normalize("NFC", txt))
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), (m.group(4) or "").strip())


def liens(f):
    """Le décompte des liens du run qui a produit ce document, qu'il ait réussi ou non."""
    base = os.path.basename(f)
    m = re.match(r"(\d{4}-\d{2}-\d{2})_", base)
    job = job_du_document(f)
    if not m or not job:
        return None
    logs = run_du_jour(job, m.group(1))
    if not logs:
        return None
    txt = open(logs[-1], encoding="utf-8", errors="replace").read()
    d = {"doc": base, "job": job, "jour": m.group(1), "muet_admis": m.group(1) < CONSIGNE}
    lu = liens_du_log(txt)
    if lu:
        d.update(testes=lu[0], retenus=lu[1], ecartes=lu[2], codes=lu[3])
    return d


def declaration(f):
    """Le document dit-il LUI-MÊME que son job a échoué ET qu'il a été relu hors du job ?"""
    try:
        t = subprocess.run([sys.executable, os.path.join(RACINE, "outils", "scripts",
                                                         "extract_docx.py"), f],
                           capture_output=True, text=True, env={}).stdout
    except OSError:
        return False, False
    t = unicodedata.normalize("NFC", re.sub(r"[ \t\u00a0\u202f]+", " ", t))
    return bool(ECHEC_DIT.search(t)), bool(RELU_DIT.search(t))


# ══════════════════════════════════════════════════════════════════════════════════════════════
# ㊳ ter — LE RENDEMENT D'UN RUN, NON BLOQUANT (21/11/2026)
# ──────────────────────────────────────────────────────────────────────────────────────────────
# POURQUOI. Le 13/11/2026 le job ai-act a dépensé 5,0444 $ en 78 tours pour la plus petite note
# de sa série depuis le 17/10 — 5 316 caractères utiles TELS QUE PRODUITS — et ZÉRO hyperlien,
# ce qui rend son propre contrôle d'étape 5 bis INERTE (0 ¶ porteur de lien, aucune url à
# sonder). Rien dans le dépôt ne regardait cela : ㊳ juge si le run a ÉCHOUÉ, ㊳ bis compte les
# LIENS TESTÉS que le récapitulatif annonce, le [mesure] donne le COÛT — et personne ne
# rapprochait le coût de ce qui a été produit. Un run peut donc réussir, publier, passer tous
# les contrôles, et avoir rendu trois fois moins de texte pour deux fois plus d'argent.
# ⛔ NON BLOQUANT, ET PAS PAR PRUDENCE VAGUE : le rendement juge un CONTENU (règle du 14/10), il
#    dépend de la semaine — une semaine creuse rend légitimement une note brève —, et en
#    production un faux refus coûte un livrable non publié.
# ⛔ DÉTECTION POSITIVE, JAMAIS PAR ABSENCE : on ne dit un rendement que si le coût ET le compte
#    de caractères ont été LUS. Sans log — la purge à 30 jours de run_job.sh — on le DIT et on
#    n'accuse rien. Un garde satisfait par un état cassé est le défaut qui revient le plus ici.
# ⛔ ET LA BASE DE COMPARAISON EST DÉRIVÉE DU DISQUE, JAMAIS ÉCRITE EN DUR : une bande chiffrée
#    figée périmerait au premier durcissement de prompt, et une borne dont le spécimen est une
#    propriété vivante périme toute seule (leçon du 17/11). On compare aux runs ENCORE
#    MESURABLES de la même série, et on DIT combien ils sont — un rang sur 2 ne vaut pas un rang
#    sur 20. La purge borne donc le travail d'elle-même : 6 documents sur 27 aujourd'hui.
# 🔴 ET LE RENDEMENT D'UN DOCUMENT CORRIGÉ N'EST PAS CELUI DE SON RUN : mesuré le 21/11/2026 sur
#    la note du 13/11, corrigée le 15/11 — elle lit 7 010 caractères aujourd'hui pour 5 316
#    produits, soit +32 % de rendement APPARENT, et c'est le run qui en avait le plus besoin qui
#    en profite le plus. Un journal des corrections ajoute du texte que le run n'a pas écrit : le
#    verdict le DIT et marque la mesure « corrigé » au lieu de la taire ou de la truquer.
MESURE = re.compile(r"co[ûu]t r[ée]el ([\d.,]+) \$ / plafond ([\d.,]+) \$ "
                    r"\((\d+) %[^|]*\| (\d+) tours")
CORRIGE = re.compile(r"Journal des corrections|\[\s*(?:Corrig|Précis|Precis|Ajout)", re.I)


def texte(f):
    """Le texte du .docx, par le MÊME chemin que declaration() — jamais une seconde lecture."""
    try:
        return subprocess.run([sys.executable, os.path.join(RACINE, "outils", "scripts",
                                                            "extract_docx.py"), f],
                              capture_output=True, text=True, env={}).stdout
    except OSError:
        return ""


def utiles(t):
    """Le compte de caractères utiles QU'ANNONCE extract_docx.py — on ne le recalcule pas."""
    m = re.search(r"TEXTE COMPLET \((\d+)", t)
    return int(m.group(1)) if m else None


def liens_servis(f):
    """Les relations externes RÉELLEMENT servies dans le corps — un rel orphelin n'est pas un
    lien cliquable (règle du 25/10), et c'est ce compte que le 5 bis peut sonder."""
    try:
        with zipfile.ZipFile(f) as z:
            rels = z.read("word/_rels/document.xml.rels").decode("utf-8", "replace")
            xml = z.read("word/document.xml").decode("utf-8", "replace")
    except (OSError, KeyError, zipfile.BadZipFile):
        return None
    ext = re.findall(r'Id="([^"]+)"[^>]*TargetMode="External"', rels)
    return sum(1 for i in ext if ('r:id="%s"' % i) in xml)


def rendement(f):
    """Le coût du run rapporté à ce qu'il a produit. None si le document n'est pas attribuable."""
    base = os.path.basename(f)
    m = re.match(r"(\d{4}-\d{2}-\d{2})_", base)
    job = job_du_document(f)
    if not m or not job:
        return None
    d = {"doc": base, "job": job, "jour": m.group(1)}
    logs = run_du_jour(job, m.group(1))
    if not logs:
        d["sans_log"] = True
        return d
    d["sans_log"] = False
    mes = MESURE.search(open(logs[-1], encoding="utf-8", errors="replace").read())
    t = unicodedata.normalize("NFC", texte(f))
    car = utiles(t)
    d.update(car=car, liens=liens_servis(f), corrige=bool(CORRIGE.search(t)))
    if mes and car:
        d.update(cout=float(mes.group(1).replace(",", ".")), tours=int(mes.group(4)),
                 pct=int(mes.group(3)))
        d["par_mille"] = d["cout"] * 1000.0 / car
    return d


def comparables(f):
    """La base de comparaison, DÉRIVÉE DU DISQUE : les runs de la même série encore mesurables.
    On n'ouvre que les documents dont un log survit — la purge borne le travail d'elle-même."""
    out = []
    for g in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(f)), "*.docx"))):
        mm = re.match(r"(\d{4}-\d{2}-\d{2})_", os.path.basename(g))
        job = job_du_document(g)
        if not mm or not job or not run_du_jour(job, mm.group(1)):
            continue
        r = rendement(g)
        if r and "par_mille" in r:
            out.append(r)
    return out


def verdict(f):
    base = os.path.basename(f)
    m = re.match(r"(\d{4}-\d{2}-\d{2})_", base)
    job = job_du_document(f)
    if not m or not job:
        return None
    logs = run_du_jour(job, m.group(1))
    if not logs:
        return None                      # aucun run ce jour-là : document écrit autrement
    txt = open(logs[-1], encoding="utf-8", errors="replace").read()
    err = re.search(r"is_error=(\w+).*?subtype=(\S+)", txt)
    mes = MESURE.search(txt)
    ctrl = len(re.findall(r"controle_attributions|controle_decompte|VERDICT|non_regression", txt))
    if not err or err.group(1) != "True":
        return None                      # run réussi : rien à dire
    dit_echec, dit_relu = declaration(f)
    d = {"doc": base, "job": job, "log": os.path.basename(logs[-1]),
         "subtype": err.group(2), "controles": ctrl,
         "declare": dit_echec and dit_relu, "dit_echec": dit_echec, "dit_relu": dit_relu}
    if mes:
        d.update(cout=mes.group(1), plafond=mes.group(2), pct=mes.group(3), tours=mes.group(4))
    return d


def autotest():
    """Les bornes du motif de décompte, rejouées. Aucun réseau, aucun fichier."""
    CAS = [
        ("🔗 Liens : 12 testés · 11 retenus · 1 écarté (codes : 000)", (12, 11, 1, "000"),
         "la forme prescrite, avec un 000"),
        ("🔗 Liens : 9 testés · 9 retenus · 0 écarté", (9, 9, 0, ""),
         "sans parenthèse de codes, quand rien n'est écarté"),
        ("Liens : 20 testes · 17 retenus · 3 ecartes (codes : 403x2, 404)", (20, 17, 3, "403x2, 404"),
         "accents absents et séparateurs simples — un récapitulatif n'est pas calibré au caractère"),
        ("🔗 Liens : 5 testés - 4 retenus - 1 écarté (code : 000)", (5, 4, 1, "000"),
         "tirets au lieu des points médians"),
        # ── 24/10/2026 : les deux pertes MESURÉES sur des logs réels ──
        ("🔗 Liens : 16 testés · 8 retenus dans la note · 8 écartés (codes : 403×3, 202×2)",
         (16, 8, 8, "403×3, 202×2"),
         "champ « retenus » VERBEUX — le défaut du 24/10, ai-act écartait 8 liens et ㊳ bis se taisait"),
        ("🔗 **Liens : 6 testés · 6 retenus · 0 écarté** (codes : aucun rejet)",
         (6, 6, 0, "aucun rejet"),
         "gras Markdown avant la parenthèse — les codes étaient perdus EN SILENCE (placement-financier)"),
        ("🔗 Liens : 16 testés et tous vérifiés un par un · 8 retenus · 8 écartés", (16, 8, 8, ""),
         "premier champ verbeux : c'est un décompte légitime, il DOIT être accepté"),
        # ── les négatifs : ce que la tolérance ne doit jamais laisser passer ──
        ("Liens testés : beaucoup. Écartés : quelques-uns.", None,
         "une phrase en prose n'est PAS un décompte : on n'invente pas des nombres"),
        ("nombre de livrables contrôlés, liens testés et morts, chiffres vérifiés", None,
         "la phrase de controle-livrables qui parle de liens sans les compter"),
        ("| Liens déclarés / testés | 95 / 95 |", None,
         "le tableau Markdown de controle-livrables : ni « retenus » ni « écartés », donc pas un décompte"),
        ("🔗 Liens : 16 testés · sources : 12 tentées · 9 retenus · 3 écartés", None,
         "les nombres d'un AUTRE décompte derrière un séparateur : la tolérance ne franchit pas un « · »"),
        ("Liens : 4 testés. Sources : 9 retenus dans la note · 2 écartés", None,
         "deux phrases recollées : sans séparateur après « testés », rien n'est lu"),
    ]
    ko = 0
    for txt, attendu, pourquoi in CAS:
        obtenu = liens_du_log(txt)
        if obtenu == attendu:
            print("  ✓ %s" % pourquoi)
        else:
            ko += 1
            print("  ✗ %s — attendu %r, obtenu %r" % (pourquoi, attendu, obtenu))
    print("  %s %d/%d bornes du décompte des liens (㊳ bis) — un 000 ne reste pas invisible"
          % ("✓" if not ko else "✗", len(CAS) - ko, len(CAS)))
    return 1 if ko else 0


if __name__ == "__main__":
    # 🔁 --logs <dossier> — AJOUTÉ LE 16/11/2026, ET C'EST LA PURGE DES LOGS QUI L'EXIGE.
    #    run_du_jour() lisait LOGS, constante déduite de __file__ : aucun appelant ne pouvait
    #    donc faire juger un document sur un log FIGÉ. Or les deux témoins de ㊳ s'ancrent sur
    #    le créneau du 16/10/2026, et run_job.sh purge les logs à 30 jours — 16/10 + 30 =
    #    15/11/2026. Sans log, verdict() rend None : SORTIE VIDE et exit 0, donc le sens
    #    acceptant ne trouvait plus sa ligne et le sens refus obtenait 0 au lieu de 1. LES DEUX
    #    SENS TOMBAIENT POUR UNE SEULE CAUSE, et le harnais refusait tous les pushs du dépôt.
    #    ⛔ LE DRAPEAU N'EST JAMAIS PASSÉ EN PRODUCTION : le hook et run_job.sh appellent le
    #    contrôle sans lui, donc il ne déplace le défaut nulle part — il n'existe que pour
    #    qu'un témoin figé puisse exercer ce contrôle sans dépendre d'une horloge.
    if len(sys.argv) > 2 and sys.argv[1] == "--logs":
        LOGS = os.path.abspath(sys.argv[2])
        del sys.argv[1:3]
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--autotest":
        sys.exit(autotest())
    if sys.argv[1] == "--table":
        sys.exit(imprime_table(*sys.argv[2:4]))
    alertes = [v for v in (verdict(f) for f in sys.argv[1:]) if v]
    refuses = 0
    for a in alertes:
        marque = "✓" if a["declare"] else "⛔"
        print("  %s %s vient d'une exécution ÉCHOUÉE de %s" % (marque, a["doc"], a["job"]))
        if "cout" in a:
            print("      %s $ / %s $ (%s %%) · %s tours · %s"
                  % (a["cout"], a["plafond"], a["pct"], a["tours"], a["subtype"]))
        else:
            print("      %s" % a["subtype"])
        print("      contrôles tracés dans le log : %d%s"
              % (a["controles"], " — AUCUN : ce document n'a été vérifié par personne"
                 if a["controles"] == 0 else ""))
        if a["declare"]:
            print("      DÉCLARÉ par le document : il dit l'échec de son exécution ET sa relecture")
            print("      hors du job. Accepté — la trace est dans le livrable, pas seulement ici.")
        else:
            refuses += 1
            manque = []
            if not a["dit_echec"]: manque.append("l'échec de son exécution")
            if not a["dit_relu"]:  manque.append("sa relecture hors du job")
            print("      ⛔ REFUSÉ : le document ne DÉCLARE pas %s." % " ni ".join(manque))
            print("      Relancer le job est la voie sûre. Si le travail doit être repris à la")
            print("      main, le livrable doit le DIRE — une phrase dans son journal des")
            print("      corrections suffit, et elle restera lisible par qui le relira.")
    # 📐 LE RENDEMENT — informatif, il ne compte JAMAIS dans le code de sortie (㊳ ter, 21/11)
    for chemin in sys.argv[1:]:
        r = rendement(chemin)
        if not r:
            continue
        if r["sans_log"]:
            print("  📐 %s : rendement NON MESURABLE — aucun log du %s (purge à 30 jours)"
                  % (r["doc"], r["jour"]))
            continue
        if "par_mille" not in r:
            manque = []
            if r.get("car") is None:   manque.append("le compte de caractères")
            if "cout" not in r:        manque.append("la ligne [mesure] du log")
            print("  📐 %s : rendement NON MESURABLE — %s" % (r["doc"], " et ".join(manque)))
            continue
        base = [c for c in comparables(chemin) if c["doc"] != r["doc"]]
        rang = 1 + sum(1 for c in base if c["par_mille"] < r["par_mille"])
        print("  📐 %s : %.3f $ / 1 000 car. utiles (%s $ · %d car. · %d tours · %d %% du plafond)"
              % (r["doc"], r["par_mille"], ("%.4f" % r["cout"]), r["car"], r["tours"], r["pct"]))
        if base:
            med = sorted(c["par_mille"] for c in base)[len(base) // 2]
            print("      rang %d/%d des runs encore mesurables de cette série (médiane des autres"
                  " : %.3f)" % (rang, len(base) + 1, med))
            # 🔴 LE DISCRIMINANT N'EST PAS « LE PIRE DE LA SÉRIE » : MESURÉ LE 21/11/2026, CE
            #    DRAPEAU SE LEVAIT SUR 6 DOCUMENTS — un par série, PAR CONSTRUCTION, puisque le
            #    pire d'une série existe toujours. Il criait donc juste assez pour qu'on cesse de
            #    le lire : c'est la leçon du 27/10 (« alerte quand les exemptions passent à
            #    100 % » était déjà un état légitime du corpus). LE SIGNAL EST « LE PIRE *ET* LE
            #    PLUS RÉCENT » — autrement dit « le rendement vient de se dégrader », qui est la
            #    seule question qu'on pose à un créneau neuf. Mesuré après bornage : 0 sur 341.
            #    ET LE DÉNOMINATEUR A UN PLANCHER, pour la même raison : « pire de 2 » a une
            #    chance sur deux d'être vrai par hasard. Mesuré : le plancher à 3 autres runs
            #    retire le seul 2/2 du corpus — le bilan d'hypnose du 27/10, dont le parcours est
            #    CLOS et le job supprimé, donc il n'y a rien à surveiller — et garde les deux
            #    signalements qui ont un sens (has-actualite 16/11, imac 15/11). Le rang reste
            #    IMPRIMÉ dans tous les cas : c'est l'ALERTE qui est bornée, pas l'information.
            recent = max(c["jour"] for c in base + [r])
            if rang == len(base) + 1 and r["jour"] == recent and len(base) >= 3:
                print("      ⚠ LE RUN LE PLUS RÉCENT DE CETTE SÉRIE EN EST LE PIRE RENDEMENT"
                      " MESURABLE. Le plafond n'est peut-être plus la bonne variable :"
                      " regarder ce que le run a produit.")
        else:
            print("      aucun autre run de cette série n'est encore mesurable : pas de rang")
        if r["liens"] == 0:
            print("      ⚠ ZÉRO HYPERLIEN SERVI : le contrôle d'étape 5 bis de ce job est INERTE"
                  " (aucun ¶ porteur de lien, aucune url à sonder) — c'est l'état du 13/11/2026.")
        if r["corrige"]:
            print("      ⓘ document CORRIGÉ depuis le run : ce rendement n'est PAS celui du"
                  " run — un journal ajoute du texte que le run n'a pas écrit, et l'écart mesuré"
                  " sur le cas du 13/11 était de +32 %. Le chiffre de CE document est inconnu.")
    # 🔗 le décompte des liens — informatif, il ne compte JAMAIS dans le code de sortie
    for l in (liens(f) for f in sys.argv[1:]):
        if not l:
            continue
        if "testes" in l:
            print("  🔗 %s : %d testé(s) · %d retenu(s) · %d écarté(s)%s"
                  % (l["doc"], l["testes"], l["retenus"], l["ecartes"],
                     (" (codes : %s)" % l["codes"]) if l["codes"] else ""))
            if re.search(r"\b000\b", l["codes"]):
                print("      ⚠️ UN 000 N'EST PAS UNE PAGE MORTE : c'est une chaîne de certificats")
                print("      incomplète. A-t-il été rejoué avec --cacert \"$CA\" ? Si non, une source")
                print("      valide a pu être écartée, et le livrable n'en garde aucune trace.")
        elif not l["muet_admis"]:
            print("  ○ %s : le récapitulatif de son run ne dit pas combien d'URL ont été testées"
                  % l["doc"])
            print("      ni écartées — consigne du 20/10/2026, non bloquante. Sans ce décompte, un")
            print("      lien jeté sur un 000 reste invisible.")
    sys.exit(1 if refuses else 0)
