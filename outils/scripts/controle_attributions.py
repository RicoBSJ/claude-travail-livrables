#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""controle_attributions.py — test d'attribution des pages, commun à tous les parcours.

Usage : /usr/bin/python3 outils/scripts/controle_attributions.py <chemin du .docx>
Sort en 0 si aucun problème bloquant, en 1 sinon, en 2 si le fichier est illisible, en 3 si rien
ne bloque mais qu'une vérification a été IMPOSSIBLE (page non lue, 0 octet) — un 3 n'est pas un 0.

Copie CANONIQUE, extraite verbatim du bloc embarqué dans le prompt appli-ia-lecon
(jobs_config.json) le 12/09/2026 — ⚠️ ce job a été SUPPRIMÉ le 04/10/2026, son prompt
reste lisible par « git show 14541bb:jobs_config.json » — même contenu, même validation : dix-sept cas
connus, dans les deux sens, sous env -i. Historique des treize défauts du test
et de leurs corrections : outils/scripts/JOBS.md (journée du 11/09/2026) ; ⑭ le
12/09/2026, la passe A cesse d'ignorer un site nu cité comme source sans aucune page listée ;
⑮ le même jour, un guillemet droit collé à un chiffre (27") n'ouvre plus une citation ;
⑯ A4 ignore les lignes de décompte (« Sources : 6 ✅ … ») et lit « LDLC.com » comme un domaine ;
⑰ une page non lue (0 octet) ne prouve pas une absence : NON VERIFIABLE, exit 3, jamais INTERDIT ;
⑲ A4 lit les libellés des liens imprimés par extract_docx (« Nexem → nexem.fr/… ») : un lien sans domaine
   dans son libellé est quand même une adresse donnée au lecteur ;
⑳ A4 APPARIE la source nommée à l'adresse voisine (« Nexem » ↔ nexem.fr, alias d'institutions) : sur la
   même ligne la proximité suffit, sur les lignes suivantes le nom doit répondre à l'adresse ;
⑱ une page vide est retentée deux fois (5 s, 15 s) avant d'être déclarée non lue ;
㉑ un code HTTP hors 2xx (429, 503, 403) vaut page non lue : le corps d'une page d'erreur n'est pas la page ;
㉒ passe A5 : un hyperlien sans cible (relation sans Target), signalé par extract_docx, bloque ;
㉓ (13/09/2026) B APPARIE la citation à la source NOMMÉE à côté d'elle : « … » (selon consomac.fr) doit être
   sur une page de consomac.fr — trouvée sur une autre page listée, elle est MAL ATTRIBUÉE et bloque.
   Avant ㉓, une citation trouvée sur n'importe quelle page listée était OK, quelle que soit la source
   que la note lui prêtait (veille iMac du 13/09/2026 : deux phrases de Gurman prêtées à consomac.fr,
   qui n'en porte aucune — elles étaient sur 9to5mac.com et macrumors.com, et B disait OK).
㉔ (13/09/2026) B descend de huit à six mots : « Before the end of the year » (six mots) passait sous le seuil
   dans la même note. Inventaire préalable sur les 223 documents : cinq citations de six ou sept mots, toutes
   trouvées sur leur page (Enneagram Institute, react.dev, lyckowbackman.se, aapel.org, 9to5mac) — aucun faux
   positif à trier ; le plancher de 25 caractères ne cache aucune citation de six mots (vérifié à 18).
㉕ (14/09/2026) D acceptait « 1 689 » mais pas « 1 689,00 » : la borne « (?![0-9.,]) » refusait les décimales nulles
   d'une page française (consomac : « 1 689,00 € »), et l'espace insécable n'était pas neutralisée (re.escape
   n'échappe plus l'espace depuis Python 3.7 : le remplacement était du code mort). Faux positif dans la note de
   contrôle du 13/09.
㉖ (14/09/2026) passe B-FR : une citation FRANÇAISE entre guillemets, prêtée à une source nommée à côté d'elle
   (domaine, ou nom apparié aux pages listées : « par l'INSERM 2016 », « (ANESM, 2015) », « selon Unafam »),
   doit être sur une page de cette source quand cette page est en français — sinon ABSENTE DE LA SOURCE NOMMÉE,
   bloquant. Page non lue ou PDF → NON VERIFIABLE ; page en anglais → traduction possible, non tranché ; sans
   source nommée → cherchée partout, « à relire » si absente, jamais bloquant. Une citation entre crochets de
   correction (« [Corrigé le … : la première version prêtait … « mot » …] ») est exemptée : elle cite l'erreur.
   Incident : psychopathologie n°16 du 14/09/2026, « contradictoires » prêté à l'INSERM, mot absent du chapitre ;
   l'anglais avait un test depuis le 11/09, le français aucun.
㉗ (15/09/2026) trois angles morts vus sur dzogchen n°16 : une adresse à parenthèses (Wikipedia « Terma_(religion) »)
   était coupée à la parenthèse et déclarée non lue ; les diacritiques (« ḍākinīs ») rendaient une citation exacte
   introuvable ; une citation de plus de 300 caractères, ou coupée par « [...] », n'était pas lue du tout — elle
   se cherche désormais segment par segment (tous sur la même page), jusqu'à 700 caractères.
㉘ (17/09/2026) passe A6 : un lien en 404/410 est un LIEN MORT, bloquant — sauf si le document le déclare mort à
   côté de son libellé (« ⛔ 404 »). Avant, un 404 était « une page non lue » comme un 429 : astrologie n°07 a
   publié un lien mort avec un verdict à 0.
㉘ bis (20/09/2026) un ⛔ seul ne déclare pas un lien mort : la déclaration nomme le code (404/410) ou le fait
   (« lien mort », « introuvable », « n'existe plus ») — revenus-passifs n°09 marquait un 404 « ⛔ page JS-only ».
㉚ (20/09/2026) présence n'est pas parole : une citation TROUVÉE sur la page nommée peut y être dans la voix de
   l'auteur, sans guillemets — « All signs point to the M6 models being close to launch » est une phrase de
   9to5Mac, que MacRumors cite entre guillemets en la prêtant à Gurman ; la veille iMac du 20/09 l'a remise sous
   9to5Mac une semaine après la correction du 13/09, et ㉓ disait OK. B cherche désormais la phrase AVEC ses
   guillemets sur la page nommée : trouvée nue là et entre guillemets ailleurs → MAL ATTRIBUEE (reprise nue) ;
   nue partout → A RELIRE, « qui parle ? ».
㉙ (19/09/2026) passe B-NOM : une affirmation SANS guillemets prêtée à une source nommée — « selon l'IEFP »,
   « (AMF) », « d'après la CNIL », « l'INSEE indique que » — se cherche mot par mot (mots pleins de 7 lettres
   ou plus) sur les pages listées de cette source. Placement n°15 : « les biais les plus courants en France,
   selon la littérature (IEFP), sont … l'effet moutonnier » — la page de l'IEFP ne dit jamais « moutonnier » ;
   ai-act 18/09 : trois chantiers législatifs prêtés à un article qui n'en nomme aucun. B et B-FR ne cherchent
   que ce qui est entre guillemets ; un nom entre parenthèses est une attribution comme une autre.

Cinq passes : A pages nommées non listées et sites nus · A2 noms d'autorité sans
adresse · A3 identifiants (forme vérifiée, clé ISBN) · B citations anglaises de
six mots ou plus (㉔) cherchées dans les pages · B-FR citations françaises · B-NOM affirmations
prêtées à un nom sans guillemets (㉙) · C/C2 numéros de version (C2 bloquant
à moins de 80 caractères d'un domaine cité) · D valeurs chiffrées, à relire.
Lis toujours la ligne « PASSES INERTES » : une passe inerte n'a rien cherché.
"""
import sys, re, html, subprocess, time, os, unicodedata
# ⚠️ 18/10/2026 — BUNDLE DE CERTIFICATS COMPLET. Le curl d'Apple lit /etc/ssl/cert.pem, daté
#    du 16/08/2025 et sans la racine Sectigo R46 ; et has-sante.fr n'envoie pas sa chaîne
#    intermédiaire depuis la réémission de son certificat le 08/10/2026. Les 57 documents du
#    dépôt qui citent la HAS voyaient donc leurs pages en « NON LUE, curl 60 ».
#    ca_bundle rend None si le bundle de brew est absent : on retrouve alors le comportement
#    d'avant, à l'identique. Le magasin du système n'est PAS touché — voir ca/README.md.
# ⚠️ 28/11/2026 — SANS CETTE LIGNE, `python3 -I` SONDE SANS FAISCEAU, EN SILENCE.
#    `-I` implique `-P` : le dossier du script quitte sys.path, `import ca_bundle` lève
#    ModuleNotFoundError, l'except ci-dessous l'avale, et curl part SANS --cacert — donc un
#    `curl 60` sur une page qui répond 200, c'est-à-dire un FAUX verdict TLS et une source
#    valide écartée en silence. Mesuré de bout en bout sur aspirer.py : HTTP 000 · curl 60
#    avant, HTTP 200 · 7 253 car. après. Forme reprise de balayer_adresses.py:91 — pas une
#    seconde. Gardé par non_regression/isolation_import.py, qui couvre les CINQ scripts.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import ca_bundle
    CA = ca_bundle.args_curl()
    # 🆕 31/12/2026 — le détecteur de corps non textuel est IMPORTÉ, jamais recopié :
    #    quatre copies de la table d'octets magiques dériveraient en silence.
    from aspirer import compresse
except Exception as _e:
    # ⛔ ET LE REPLI SE DIT, PARCE QU'IL ÉTAIT INDISCERNABLE D'UN ÉTAT CASSÉ. `args_curl()` NE
    #    LÈVE PAS — `chemin()` rattrape OSError et rend None, d'où [] —, donc cet except
    #    n'attrape QUE l'import : un ca_bundle absent du disque ou un sys.path perdu. Muet, il
    #    rendait ces deux états indiscernables du repli légitime d'une machine sans brew.
    print("⚠️ controle_attributions.py : ca_bundle non importé (%s) — sondes SANS faisceau de certificats"
          % type(_e).__name__, file=sys.stderr)
    print("   … et SANS détecteur de corps compressé : un corps non décodé sera lu "
          "comme une page vide", file=sys.stderr)
    CA = []
    compresse = lambda _b: ""

DOCX = sys.argv[1]
EXTRACT = "/Users/utilisateur/kDrive/Claude_Travail/outils/scripts/extract_docx.py"
t = subprocess.run(["/usr/bin/python3", EXTRACT, DOCX],
                   capture_output=True, text=True).stdout
if "=== TEXTE COMPLET" not in t:
    sys.exit("EXTRACTION IMPOSSIBLE (fichier introuvable ou illisible) : " + DOCX)
sep = t.index("=== TEXTE COMPLET")
entete, corps = t[:sep], t[sep:]
# le journal des corrections cite VOLONTAIREMENT les formulations d'origine : on l'exclut
# des passes qui lisent « corps ». ⚠️ SAUF B-FR DEPUIS LE 03/11/2026 — voir CIT_SRC.
# 🔴 LA SENTINELLE EST LE TITRE, JAMAIS LA PHRASE NUE — 22/11/2026, et la mesure l'impose.
#    La coupe prenait la premiere occurrence de la PHRASE NUE « Journal des corrections ». Une note
#    qui PARLE du journal d'un AUTRE document — ce que fait par genre une note controle-livrables —
#    place donc la sentinelle dans son propre corps, et toutes les passes s'arretent la.
#    📊 MESURE SUR LES 344 DOCUMENTS, pas supposee : la phrase nue est dans 204 documents, le titre
#    dans 202, et les DEUX ou la phrase nue precede sans titre sont des notes controle-livrables qui
#    n'ont AUCUN journal — 2026-10-18 lue a 7 559 caracteres sur 12 313 (38,6 % hors de portee) et
#    2026-11-08 a 3 728 sur 7 789 (52,1 %). Meme defaut que le marqueur du 04/11, autre porteur.
#    ⚠️ ET LE CORPS NE BOUGE PAS AILLEURS : sur les 202 documents a titre il raccourcit de 2
#    caracteres — l'emoji et son espace, qui ne portent ni adresse, ni citation, ni nombre — et
#    AUCUN verdict A/A2/A3/A4 ne change. Les deux seuls qui changent sont ces deux notes, et elles
#    sont HORS du gate --docs comme du corpus de reference (livrables/lecons + sources/veille).
SENTINELLE_JRN = "\U0001F4DD Journal des corrections"
jrn = corps.find(SENTINELLE_JRN)
journal = corps[jrn:] if jrn != -1 else ""
# 04/11/2026 — LE CORPS COMPLET EST GARDE AVANT LA COUPE. L'ordre est la moitie de la garde :
#    capture APRES la coupe, « corps_plein » serait deja tronque, spans_de() rendrait [] et la
#    garde ci-dessous ne mordrait JAMAIS. C'est le defaut naif, et la borne (2) du temoin le dit.
corps_plein = corps
if jrn != -1:
    corps = corps[:jrn]
def urls_de(z, fin=r"\s"):
    """㉗ (15/09/2026) une adresse Wikipedia porte des parentheses (« Terma_(religion) ») : on ne coupe une
    parenthese fermante finale que si elle n'a pas d'ouvrante dans l'adresse."""
    out = []
    for u in re.findall(r"https?://[^" + fin + r"]+", z):
        while u and u[-1] in ")>]»" and (u[-1] != ")" or u.count("(") < u.count(")")):
            u = u[:-1]
        # ㊴ (16/10/2026) UNE PONCTUATION FINALE N'EST PAS DANS L'ADRESSE.
        #    Incident mesure sur la veille ai-act du 16/10 : la note ecrit, en francais
        #    correct, « ... ne sont pas verifiees a une source primaire
        #    (https://www.legifrance.gouv.fr, https://www.senat.fr ou
        #    https://www.assemblee-nationale.fr) ». La VIRGULE EST UN SEPARATEUR DE LISTE,
        #    et l'extraction l'avalait : A6 recevait « https://www.legifrance.gouv.fr, » et
        #    rendait « curl 3 : cause non identifiee », gonflant d'une unite le compte des
        #    pages injoignables et faisant accuser le document d'une URL malformee.
        #    ⚠️ J'AVAIS INSCRIT CE DEFAUT DANS LA FICHE COMME UN DEFAUT DU DOCUMENT. Il
        #    etait dans ce contrôle. La fiche est rectifiee le jour meme.
        #    BORNE MESUREE SUR LES 284 DOCUMENTS : dix adresses extraites se terminent par
        #    une ponctuation, et AUCUNE n'est legitime — neuf sont des extraits de code
        #    (« http://localhost:3000', », « http://localhost'); ») et une un point de fin
        #    de phrase. Le rognage est donc un gain net, jamais une perte.
        while u and u[-1] in ",;.!?:'":
            u = u[:-1]
        # et la parenthese fermante peut se retrouver en queue APRES le rognage :
        # « (https://has-sante.fr/...). » rendait « ...). » puis « ...) »
        while u and u[-1] in ")>]»" and (u[-1] != ")" or u.count("(") < u.count(")")):
            u = u[:-1]
        out.append(u)
    return out
urls = sorted(set(urls_de(entete)))
# ⑲ (12/09/2026) les LIBELLÉS des liens : extract_docx imprime « libellé → cible » ; un libellé sans
#    domaine (« Nexem ») est quand meme une adresse donnee au lecteur — A4 doit le savoir
libelles_lies = set()
lib_hote = {}      # ㉚ libelle de lien -> hote de sa cible (« 9to5Mac (23/08/2026) » -> 9to5mac.com)
for l in entete.split("\n"):
    if " → http" in l:
        lib = l.rsplit(" → ", 1)[0].strip()
        # un libelle generique (« ici », « lien », « source ») acquitterait n'importe quelle fenetre
        if len(lib) >= 4 and lib.lower() not in ("lien", "voir", "page", "site", "source", "sources", "cliquer", "ici"):
            libelles_lies.add(lib)
            lib_hote[lib] = re.sub(r"^www\.", "", re.sub(r"^https?://", "", l.rsplit(" → ", 1)[1].strip()).split("/")[0].lower())
# ⑭ une adresse ecrite EN CLAIR dans le corps (cellule « URL » d'un tableau, ligne « Source : https://… »)
#    est une adresse donnee au lecteur, meme sans lien cliquable : elle compte comme listee
urls_texte = sorted(set(urls_de(corps, r"\s>\]«»\"")))
urls = sorted(set(urls) | set(urls_texte))

# ⚠️ LES MARQUEURS DE CORRECTION SE CALCULENT, ILS NE S'APPROXIMENT PAS (26/09/2026).
#    Une exemption existait depuis le 17/09 : une citation était écartée si un « [ » non refermé
#    se trouvait dans les 300 caracteres precedents ET un « ] » dans les 400 suivants. Elle tenait
#    pour des marqueurs courts. Les marqueurs de correction font desormais 400 a 900 caracteres —
#    ils expliquent ce qui a ete mesure —, si bien que les formulations d'origine qu'ils citent
#    retombaient hors fenetre et redevenaient des attributions. Mesure du 26/09/2026 : corriger la
#    lecon placement-financier n°03 la faisait passer de 1 a 3 bloquants, uniquement a cause de la
#    trace conservee dans son propre marqueur. Quatre fois en une semaine le meme piege.
#    On calcule donc les SPANS reels, en tolerant un niveau de crochets imbriques
#    (« TypeError [ERR_UNKNOWN_FILE_EXTENSION] » vit a l'interieur d'un marqueur).
MARQUEUR = re.compile(r"\[(?:Corrigé|Corrige|Précisé|Precise|Ajouté|Ajoute|Note du|Vérifié|Verifie)\b"
                      r"[^\[\]]*(?:\[[^\]]*\][^\[\]]*)*\]", re.S)
def spans_de(z):
    """les spans des marqueurs de z. UNE seule logique, deux entrees : le corps (A..D) et
    le corps + journal (B-FR, 03/11/2026). Sur le prefixe commun les deux jeux sont
    identiques — meme regex, meme texte — donc A, A2, A3, A4, B-NOM, C2 et D ne bougent pas."""
    return [m.span() for m in MARQUEUR.finditer(z)]
SPANS = spans_de(corps)
# 🔴 GARDE DU CORPS TRONQUE PAR UN MARQUEUR — 04/11/2026, et le defaut etait le mien.
#    La coupe ci-dessus prend la PREMIERE occurrence de « Journal des corrections ». Un marqueur
#    de correction qui NOMME cette section — « libelle d'origine conserve au 📝 Journal des
#    corrections », ce que la doctrine « corrige X » invite a ecrire — place donc la sentinelle
#    AVANT la vraie section, et toutes les passes qui lisent « corps » (A, A2, A3, A4, A5, A6, B,
#    B-NOM, C, C2, D) s'arretent au marqueur. MESURE du 04/11 sur la veille SERAFIN-PH du 04/11 :
#    corps lu 2 886 caracteres au lieu de 9 854 — 70 % hors de portee —, SPANS = [] (le marqueur,
#    coupe avant son « ] », n'etait plus reconnu), et A4 repondait « (aucune) » SANS AVOIR LU la
#    ligne fautive : un VERT sur ce qu'il n'a pas lu.
#    ⚠️ ON TESTE SUR « corps_plein », PAS SUR SPANS : SPANS est calcule sur le corps DEJA tronque,
#    ou le marqueur est mutile et n'apparie plus — « dans_marqueur(jrn) » ne detecterait RIEN.
#    ⛔ BLOQUANT, et cela deroge a la regle du 14/10 (« avertir sur des editions neuves avant de
#    bloquer ») : ce motif ne juge pas un CONTENU, il juge si le controle a pu LIRE le document —
#    meme famille que le bloc « 0 nonies » du harnais (26/10), rendu bloquant aussitot pour la
#    meme raison. Un manque coute un vert sur un document non lu ; un faux refus est impossible
#    par construction, la condition signifiant toujours que le corps EST tronque par un marqueur.
#    📊 PORTEE MESUREE SUR LES 328 DOCUMENTS : 116 portent un marqueur, 196 un journal, et 0 a sa
#    premiere occurrence DANS un marqueur — donc zero faux refus, et zero verdict change.
if jrn != -1 and any(a_ <= jrn < b_ for a_, b_ in spans_de(corps_plein)):
    sys.exit("CORPS TRONQUE PAR UN MARQUEUR DE CORRECTION : le titre « %s »"
             " apparait dans un marqueur (index %d) AVANT toute vraie section de journal, donc les"
             " passes ne liraient que %d caracteres sur %d et le verdict serait un VERT sur ce"
             " qu'elles n'ont pas lu. Retire ce titre du marqueur (dis « conserve en fin de"
             " document ») : %s" % (SENTINELLE_JRN, jrn, len(corps), len(corps_plein), DOCX))
# 🔔 MENTION DU JOURNAL SANS SON TITRE — NON BLOQUANT, et 2 documents l'exercent aujourd'hui.
#    Depuis que la sentinelle est le titre, un journal dont le TITRE serait mal forme n'est plus
#    trouve : « jrn » vaut -1, le corps est lu EN ENTIER, et ses libelles d'origine — conserves
#    par doctrine, donc exactement ceux qu'une correction a denonces — deviennent des affirmations
#    du corps, que B-FR peut BLOQUER. Un detecteur muet rendrait indiscernables « ce document n'a
#    pas de journal » et « son journal n'a pas ete reconnu » : on le DIT.
#    ⛔ DETECTION POSITIVE : rien n'est imprime quand rien n'est mentionne. Et NON BLOQUANT, parce
#    que les deux cas du corpus sont LEGITIMES — des notes qui parlent du journal d'un autre
#    document — et qu'un refus punirait un document conforme (regle du 14/10).
_mentions_nues = corps_plein.count("Journal des corrections") - corps_plein.count(SENTINELLE_JRN)
if jrn == -1 and _mentions_nues > 0:
    print("MENTION DU JOURNAL SANS SON TITRE (non bloquant) : la chaine « Journal des corrections »"
          " apparait %d fois SANS le titre « %s », donc rien n'est tronque et le corps est lu EN"
          " ENTIER (%d caracteres). Si ce document a bien un journal, son titre est mal forme et"
          " ses libelles d'origine sont lus comme des affirmations du corps." % (
              _mentions_nues, SENTINELLE_JRN, len(corps)))
def dans_marqueur(i, spans=None):
    """i tombe-t-il dans un marqueur de correction ? (la trace n'est pas une attribution)"""
    return any(a <= i < b for a, b in (SPANS if spans is None else spans))
ecartes_marqueur = 0
ecartes_jrn = 0          # (03/11/2026) spans du journal qui n'AFFIRMENT rien sur une page
corps_hm = corps
for a_, b_ in SPANS:
    corps_hm = corps_hm[:a_] + " " * (b_ - a_) + corps_hm[b_:]
# ── A. une page nommee dans le CORPS doit etre listee en Ressources
#    (on s'arrete avant la section Ressources : apres, tout est un libelle de lien)
#    ⚠️ ancre sur le TITRE (emoji compris) et non sur le mot « Ressources » : ce mot
#    apparait dans les notes de correction du corps, et un find() naif tronquait la
#    lecon avant ses numeros de version (bug attrape le 11/09/2026 sur la lecon 01).
res = corps.find("\U0001F4DA Ressources")
if res == -1:
    res = corps.rfind("Ressources")
avant_res = corps[:res] if res != -1 else corps
# 🔴 ET LA PASSE A LISAIT CE CORPS MARQUEURS COMPRIS — CORRIGÉ LE 25/10/2026.
#    L'INCIDENT, mesuré le 23/10/2026 sur la veille SERAFIN-PH du 21/10. Corriger une adresse
#    fautive oblige, par la doctrine du dépôt, à conserver son libellé d'origine dans le marqueur
#    de correction ET dans le 📝 Journal des corrections. Reproduit tel quel,
#    « cnsa.fr/recueil-obligatoire-esms » ROUVRAIT le motif bloquant que la correction venait de
#    fermer — deux fois, dans le journal PUIS dans un marqueur. Mesure refaite le 25/10 sur deux
#    copies figées : l'adresse remise dans le marqueur rend « 1 bloquant · ORPH[cnsa.fr/recueil-
#    obligatoire-esms] », et le document PUBLIÉ rend 0 — autrement dit, seule la déformation du
#    libellé (une espace après le domaine) le faisait passer. Toute correction d'adresse était
#    donc condamnée à déformer l'original pour pouvoir être publiée.
#    ⚠️ B, B-FR, B-NOM et D écartent ces marqueurs depuis le 26/09 et le 11/10 ; la passe A ne le
#    faisait pas, et la ligne de CLAUDE.md qui disait le contraire était vraie pour les autres et
#    FAUSSE pour celle-ci. Ce n'est pas une exemption nouvelle, c'est la même, enfin appliquée ici.
#    🟢 ET A2, A3 ET A4 LISENT LE CORPS SANS MARQUEURS DEPUIS LE 22/11/2026 — la ligne qui
#    precedait disait « à faire quand un cas le montre », et les TROIS sont BLOQUANTES :
#    « sans_adresse » (A2), « mal_formes » (A3) et « src_sans_adresse » (A4) entrent toutes dans
#    « pb ». Un marqueur qui conserve, comme la doctrine l'exige, un nom d'autorite fautif, un
#    identifiant mal forme ou une ligne « Source : » fautive ROUVRAIT donc le motif bloquant que
#    la correction venait de fermer — l'incident du 23/10 sur la passe A, a trois passes de plus.
#    📊 MESURE SUR LES 344 DOCUMENTS : UN SEUL verdict change, la lecon hypnose n°18, dont deux
#    identifiants « PMC » vivent dans un marqueur et quittent l'inventaire A3 — ils etaient « ok »,
#    donc « pb » ne bouge sur AUCUN document. ⚠️ ET C'EST A DIRE : le cas mesure montre que
#    l'exemption AGIT, pas qu'un refus fautif existait. Ce qui la justifie est le mecanisme, deja
#    paye sur la passe A, et le SENS de l'erreur : avant_res_hm etant avant_res prive de son texte
#    de marqueur, le portage ne peut QUE retirer des signalements, jamais en ajouter — un faux
#    refus est impossible par construction, et le seul risque est de taire un defaut qui vit dans
#    un marqueur, c'est-a-dire un libelle d'origine conserve a dessein.
#    corps_hm remplace chaque marqueur par des blancs DE MÊME LONGUEUR : les indices restent
#    alignés, donc la coupe à « res », calculée sur corps, reste valide — même argument qu'en D.
avant_res_hm = corps_hm[:res] if res != -1 else corps_hm
# ⚠️ PERIMETRE DEDUIT, PAS CODE EN DUR. Une liste de domaines ecrite a la main
#    perime en silence — c'est l'incident iMac et celui de l'etape 2 de serafin-ph.
#    On accepte tout nom de domaine plausible, et on EXCLUT les noms de fichiers
#    (serveur.js, package.json, index.css...) par une liste de TLD reels.
TLD = (r"com|org|net|fr|dev|io|gov|edu|uk|au|ca|ch|be|de|es|it|eu|info|int|co"
       r"|ai|app|me|tv|us|nl|se|no|jp|cn|in|ru|br|za|nz|at|dk|fi|pl|pt|gr|il|tsadra")
# ⑭ (12/09/2026) borne de mot des deux cotes et casse ignoree : sans elles, « Amazon.fr »
#    donnait « mazon.fr », « err.message » donnait « err.me », « path.setAttribute » « path.se » —
#    tous invisibles tant que les sites nus non listes etaient ignores. Et « www. » est neutralise.
DOM = r"(?<![A-Za-z0-9-])(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+(?:" + TLD + r")(?![A-Za-z0-9-])"
def sans_www(d):
    return re.sub(r"^www\.", "", d.lower())
def cle_texte(z):
    """㉗ (15/09/2026) ponctuation, espaces ET diacritiques neutralises : « ḍākinīs » (leçon) et « dakinis »
    (Wikipedia) sont le meme mot — avant, ḍ et ā disparaissaient et la citation exacte etait NON VERIFIABLE."""
    z = unicodedata.normalize("NFKD", z)
    z = "".join(ch for ch in z if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", z.lower())
doms_res = set(sans_www(d) for d in re.findall(r"^(?:https?://)?(" + DOM + r")",
                                               "\n".join(urls), re.M | re.I))
CODE = re.compile(r"curl|wget|\bPOST\b|\bGET\b|fetch\s*\(|\bbash\b|endpoint"
                  r"|x-api-key|Authorization|Content-Type|cl\u00e9 API|api[_ ]?key"
                  r"|URL\s*:|RSS|header|requests\.|axios|npm |npx ", re.I)
SOURCE = re.compile(r"source|consult|v\u00e9rifi|d'apr\u00e8s|selon|documentation"
                    r"|r\u00e9f\u00e9rence|cit\u00e9e?s?\b", re.I)
# ⑭ un site nu est « cite comme source » s'il est ATTRIBUE — un mot d'attribution juste AVANT
#    (« source : », « selon », « d'apres », « issu de », « via », « consulte sur »), sans point entre
#    les deux, ou juste APRES (« X, consultes », « X (sources secondaires) ») — et non s'il est donne
#    en CONSIGNE au lecteur (« verifiez sur », « va la verifier », « releve la position sur astro.com »)
#    ni declare NON consulte (« decret non consulte sur legifrance ») : une consigne n'attribue rien.
#    « sans point entre les deux » = sans FIN DE PHRASE (« . » suivi d'un blanc) : les points d'un
#    domaine voisin (« Sources : handicap.gouv.fr ✅ | cnsa.fr ») ne coupent pas la liste.
ATTRIB_AVANT = re.compile(r"(?:sources?\s*(?:primaires?|secondaires?|officielles?)?\s*:|\bsources?\s+\d+\s*[—:-]"
                          r"|\bselon\b|d['’]apr[eè]s|\bissus?\s+de|\bcit[ée]e?s?\s+(?:via|sur|dans)"
                          r"|\brelev[ée]e?s?\s+(?:sur|chez)|\bconsult[ée]e?s?\b)(?:(?!\.\s).){0,60}$", re.I | re.S)
ATTRIB_APRES = re.compile(r"(?:(?!\.\s).){0,40}?\b(?:consult[ée]e?s?\b|cit[ée]e?s?\b|sources?\s+secondaires?)", re.I | re.S)
NON_CONSULT = re.compile(r"\b(?:non|pas|jamais)\s+(?:été\s+)?consult", re.I)   # « n'a pas ete consulte » aussi
IMPER = re.compile(r"\b(?:vérifie[rz]?|consultez|relève[rz]?|cherche[rz]?|va\s+(?:la\s+|le\s+)?vérifier"
                   r"|à\s+vérifier|utilise[rz]?|ouvre[rz]?|teste[rz]?|rends-toi)\b", re.I)
def attribue(avant, apres):
    av = avant[-80:]
    if ATTRIB_AVANT.search(av) and not NON_CONSULT.search(av[-60:]) and not IMPER.search(av[-60:]):
        return True
    return bool(ATTRIB_APRES.match(apres[:40])) and not NON_CONSULT.search(apres[:40])
def liste(dom):
    """le domaine, ou l'un de ses sous-domaines, a une page listee"""
    return dom in doms_res or any(d.endswith("." + dom) for d in doms_res)
nues, orphelines, sites_non_listes = set(), set(), set()
for m in re.finditer(r"(" + DOM + r")((?:/[A-Za-z0-9._~:/#@!$&*+,;=%-]*)?)", avant_res_hm, re.I):
    dom, chemin = sans_www(m.group(1)), m.group(2).rstrip("./,;:)")
    ctx = avant_res_hm[max(0, m.start() - 120): m.end() + 120]
    if not liste(dom) and not chemin:
        # ⑭ (12/09/2026) un domaine nu cite COMME SOURCE dont AUCUNE page n'est listee etait
        #    ignore en silence, alors que la meme source nommee avec un chemin bloquait :
        #    nommer moins precisement faisait passer le test. Meme exigence pour les deux.
        if not CODE.search(ctx) and attribue(avant_res_hm[max(0, m.start() - 80):m.start()], avant_res_hm[m.end():m.end() + 40]):
            sites_non_listes.add(dom)
        continue          # sinon : domaine simplement mentionne, jamais cite comme source
    if (dom.startswith("api.") or re.search(r"\.(sh|ps1|bat)$", chemin)
            or CODE.search(ctx)) and not SOURCE.search(ctx):
        continue          # valeur de configuration, pas une source (regle 11)
    if not chemin:
        nues.add(dom)
    else:
        nus = [re.sub(r"^https?://(?:www\.)?", "", u.lower()) for u in urls]
        court = (dom + chemin).lower()
        seg = [x for x in chemin.split("/") if x][-1:] or [""]
        seg = [seg[0].lower()]
        meme_dom = [u for u in nus if u.startswith(dom)]
        if not any(court in u for u in nus) and not any(seg[0] and seg[0] in u
                                                        for u in meme_dom):
            orphelines.add(dom + chemin)
print("A. RESSOURCES LISTEES : %d" % len(urls))
for u in urls:
    print("     ", u)
print("   pages citees dans le corps et ABSENTES des Ressources :")
for o in sorted(orphelines):
    print("      INTERDIT", o)
print("      (aucune)" if not orphelines else "")
print("   sites cites comme source dont AUCUNE page n'est listee (meme exigence qu'une page) :")
for o in sorted(sites_non_listes):
    print("      INTERDIT", o)
print("      (aucun)" if not sites_non_listes else "")
print("   attributions au SITE NU, a preciser en page (une page du site est listee) :",
      sorted(nues) if nues else "(aucune)")

# ── A2. AUTORITE NOMMEE SANS ADRESSE : une norme citee est une source citee
#    (defaut du 06/09 sur la lecon 01 : « Cloud Security Alliance », « OX Security »
#     nommes sans aucune URL ; meme forme que RFC/ECMA/W3C/ISO cites sans lien)
#    ⑬ deux familles distinctes : les NOMS (a adresser) et les IDENTIFIANTS
#    (qui resolvent seuls, mais dont la forme se verifie).

def cle_isbn(s):
    """True/False si la cle de controle est valide, None si ce n'est pas un ISBN."""
    d = [ch for ch in s if ch.isdigit() or ch in "Xx"]
    if len(d) == 13 and all(ch.isdigit() for ch in d):
        t = sum((1 if i % 2 == 0 else 3) * int(ch) for i, ch in enumerate(d[:12]))
        return (10 - t % 10) % 10 == int(d[12])
    if len(d) == 10:
        t = sum((10 - i) * (10 if ch in "Xx" else int(ch)) for i, ch in enumerate(d[:9]))
        return (t + (10 if d[9] in "Xx" else int(d[9]))) % 11 == 0
    return None

# noms sans identifiant : il faut une adresse
NOMS = re.compile(r"\b(DSM-5(?:-TR)?|CIM-1[01]|ICD-1[01]|W3C|IETF|ECMAScript)\b", re.I)
# identifiants qui resolvent d'eux-memes : pas d'adresse exigee, mais forme verifiee
IDENT = re.compile(r"\b(ISBN[\s:]?[\d-]{10,17}[\dXx]?|doi[\s:]?10\.\d{4,9}/[^\s,;)]+"
                   r"|PMID[\s:]?\d{6,9}|PMC\d{6,9}|arXiv[:\s]?\d{4}\.\d{4,5}"
                   r"|RFC\s?\d{3,5}|ECMA-\d{3,4}|ISO[\s/]?\d{4,5})\b", re.I)

sans_adresse = set()
section_res = corps[res:] if res != -1 else ""
couverture = re.sub(r"[^A-Za-z0-9]", "", (section_res + " " + " ".join(urls))).lower()
for m in NOMS.finditer(avant_res_hm):
    nom = re.sub(r"\s+", " ", m.group(1))
    if re.sub(r"[^A-Za-z0-9]", "", nom).lower() not in couverture:
        sans_adresse.add(nom)
identifiants, mal_formes = set(), set()
for m in IDENT.finditer(avant_res_hm):
    ident = re.sub(r"\s+", " ", m.group(1)).strip()
    ok = cle_isbn(ident) if ident.lower().startswith("isbn") else None
    if ok is False:
        mal_formes.add(ident)
    else:
        identifiants.add(ident + ("  [cle valide]" if ok else ""))
# ── A4. « Source : … » sans adresse — une source qu'on nomme et qu'on date sans la lier
#    (placement-financier n°14, 12/09/2026 : « Source : AMF, annonce…, 31/05/2026 », sans
#     lien ; la page existait, la date etait un horodatage d'impression, un dimanche).
#    Une ligne « Source : » qui nomme quelque chose doit porter un domaine, sur elle-meme
#    ou sur les deux lignes qui la suivent (le lien est souvent a la ligne).
# ⑳ (12/09/2026) APPARIEMENT : une adresse dans la fenetre ne suffit plus, il faut qu'elle soit CELLE
#    de la source nommee. Sur la meme ligne, la proximite vaut appariement (l'auteur a mis l'adresse
#    a cote du nom). Sur les deux lignes suivantes, le lien ou le domaine doit repondre au nom :
#    « Nexem » ↔ nexem.fr, « Le Media Social » ↔ lemediasocial.fr, « CNSA » ↔ cnsa.fr — ou par un
#    alias d'institution (ANESM et HAS publient sur has-sante.fr, l'OMS sur who.int, le CEPD sur
#    edpb.europa.eu). Avant ⑳, « Source : Nexem » suivie d'un lien vers lemediasocial.fr passait.
ALIAS = {"anesm": ("hassante",), "has": ("hassante",), "hautautoritedesante": ("hassante",),
         "oms": ("whoint", "icdwhoint"), "who": ("whoint",), "apa": ("psychiatryorg",),
         "cepd": ("edpbeuropaeu",), "edpb": ("edpbeuropaeu",), "cnil": ("cnilfr",),
         "commissioneuropeenne": ("europaeu",), "commission": ("europaeu",), "conseildelue": ("consiliumeuropaeu",),
         "cjue": ("curiaeuropaeu",), "legifrance": ("legifrancegouvfr",), "cnsa": ("cnsafr",),
         "dgcs": ("socialgouvfr", "handicapgouvfr"), "ministere": ("gouvfr",), "atih": ("atihsantefr",),
         "amf": ("amffranceorg",), "insee": ("inseefr",), "bloomberg": ("bloombergcom",), "gurman": ("bloombergcom",),
         "serafin": ("handicapgouvfr", "cnsafr"), "serafinph": ("handicapgouvfr", "cnsafr"),
         "pubmed": ("ncbinlmnihgov",), "pubmedcentral": ("ncbinlmnihgov",), "pmc": ("ncbinlmnihgov",),
         "iefp": ("lafinancepourtouscom",), "iapp": ("iapporg",), "servicepublic": ("servicepublicgouvfr", "servicepublicfr"),
         "banquedefrance": ("banquefrancefr",), "acpr": ("acprbanquefrancefr",), "urssaf": ("urssaffr",), "dgfip": ("impotsgouvfr",)}
def cle(t):
    t = t.lower()
    for a_, b_ in (("é", "e"), ("è", "e"), ("ê", "e"), ("à", "a"), ("ô", "o"), ("î", "i"), ("ç", "c"), ("ù", "u"), ("û", "u")):
        t = t.replace(a_, b_)
    return re.sub(r"[^a-z0-9]", "", t)
def nom_source(reste):
    """le premier segment de ce qui suit « Source : » : « HAS (Haute Autorité…) — Validé… » -> « HAS »"""
    seg = re.split(r"\s[—–]\s|\s-\s|[,;·(:\[]|\s\d{1,2}/\d{1,2}/\d{2,4}", reste.strip(), 1)[0].strip()
    return seg
# mots qui ne designent pas une source : « page principale CNSA » repond a cnsa.fr par « cnsa », pas par « page »
VIDES = {"page", "principale", "comite", "strategique", "publication", "reunion", "communique", "rapport", "note",
         "guide", "source", "sources", "via", "resume", "article", "decret", "loi", "journal", "officiel", "annonce",
         "site", "dossier", "fiche", "les", "des", "une", "sur", "pour", "dans", "avec", "par", "primaire", "secondaire",
         "officielle", "consultee", "consulte", "cadrage", "recommandation", "actualites", "actualite", "news", "blog",
         "espace", "portail", "plateforme", "presse", "service", "direction", "agence", "ministere"}
def apparie(nom, adresse):
    """le nom repond-il a l'adresse (domaine ou libelle de lien) ? Par la cle entiere, par un de ses mots
    (« ARS Bretagne » ↔ bretagne.ars.sante.fr), ou par un alias d'institution."""
    est_url = "://" in adresse or re.match(DOM, adresse, re.I)
    a_ = cle(re.sub(r"^https?://(?:www\.)?", "", adresse).split("/")[0] if est_url else adresse)
    n = cle(nom)
    if len(n) < 3 or len(a_) < 3:
        return True                      # trop court pour trancher : on ne bloque pas sur un sigle d'une lettre
    a_sans_tld = re.sub(r"(com|org|net|fr|eu|gouv|io|int)$", "", a_) or a_
    if n in a_ or (len(a_sans_tld) >= 4 and a_sans_tld in n):
        return True
    mots = [cle(w) for w in re.findall(r"[A-Za-zÀ-ÿ0-9]{3,}", nom)]
    mots = [w for w in mots if w and w not in VIDES]
    if any(w in a_ for w in mots):
        return True
    return any(al in a_ for al in ALIAS.get(n, ()) + sum((ALIAS.get(w, ()) for w in mots), ()))
lignes = avant_res_hm.split("\n")
src_sans_adresse = []
for idx, l in enumerate(lignes):
    # « Sources de données : … » (nocode-ia n°16) n'est pas une reference : seuls les
    # qualificatifs bibliographiques sont admis entre « Source » et les deux-points.
    m = re.match(r"\s*Sources?(?:\s+(?:primaires?|secondaires?|consult[ée]e?s?|utilis[ée]e?s?"
                 r"|officielles?|mobilis[ée]e?s?))*\s*:\s*(.*)$", l)
    if not m or not m.group(1).strip():
        continue                          # en-tete nu : le lien vient dessous
    # ⑯ (12/09/2026) une ligne de DECOMPTE (« Sources : 6 ✅ exploitées · 9 ⛔ ») ne nomme rien
    if re.match(r"\s*\d{1,2}\s*(?:/\s*\d{1,2})?\s*(?:[✅⚠️⛔]|sources?|exploit|tent|consult|accessibl|list[ée])", m.group(1)):
        continue
    # la LIGNE LOGIQUE : un lien pose au milieu d'une ligne la coupe en trois a l'extraction
    #    (« Source : CNSA, » / « cnsa.fr » / « — publication… ») ; on recolle les libelles de liens et
    #    les morceaux qui s'ouvrent par une ponctuation de continuation
    logique, j = l, idx + 1
    while j < len(lignes) and (lignes[j].strip() in libelles_lies
                               or (lignes[j].strip()[:1] in ("—", "–", ")", ",", "(", "·", ";") and lignes[j].strip())):
        logique += " " + lignes[j].strip(); j += 1
    nom = nom_source(m.group(1))
    def adresses(z, sans=""):
        c_ = re.findall(DOM, z, re.I) + re.findall(r"https?://[^\s)]+", z)
        c_ += [lib for lib in libelles_lies if lib not in sans and re.search(r"(?<![A-Za-zÀ-ÿ])" + re.escape(lib) + r"(?![A-Za-zÀ-ÿ])", z)]
        return c_
    # 1. les adresses SUR LA LIGNE LOGIQUE, puis 2. celles des deux lignes suivantes : dans les deux cas
    #    l'une d'elles doit REPONDRE AU NOM (⑳). « Source : page principale CNSA … à verifier sur
    #    legifrance.gouv.fr » porte un domaine, mais pas celui de la source nommee.
    sur_ligne = adresses(logique, sans=nom)
    suite = " ".join(lignes[j: j + 2])
    candidats = sur_ligne if sur_ligne else adresses(suite)
    if not candidats:
        src_sans_adresse.append(l.strip()[:120])
        continue
    # l'appariement ne s'applique qu'a une source NOMMEE : une description (« classification adaptee
    # d'un guide generaliste »), une reference d'article (« Hyndych A, Koval K (2025) » — le DOI est
    # verifie en A3) ou une source declaree NON consultee (« newsletter Gurman — non consultee, reprise
    # d'apres macrumors.com ») se contentent d'une adresse voisine
    nommee = bool(re.search(r"(?<![\w])[A-ZÀ-Ý][\wÀ-ÿ-]+", nom))
    article = bool(re.match(r"[A-ZÀ-Ý][a-zà-ÿ-]+\s+[A-Z]{1,2}\b", nom))
    #    (la mention « non consultee » doit porter sur LA source nommee : avant le premier « ; »,
    #     sinon « CNSA … ; source primaire (legifrance) non consultee » exempterait la CNSA)
    if not nommee or article or NON_CONSULT.search(m.group(1).split(";")[0][:160]):
        continue
    if any(apparie(nom, c_) for c_ in candidats):
        continue
    src_sans_adresse.append("%s   [nomme « %s », mais les adresses voisines sont : %s]" % (l.strip()[:90], nom[:40], ", ".join(candidats)[:80]))
print("A2. NOMS D'AUTORITE SANS AUCUNE ADRESSE :")
for a in sorted(sans_adresse):
    print("      INTERDIT", a, "- nommee comme source, sans adresse dans les Ressources")
print("      (aucun)" if not sans_adresse else "")
print("A4. LIGNES « Source : » QUI NOMMENT SANS LIER (aucune adresse sur la ligne, ni adresse APPARIEE au nom sur les deux suivantes) :")
for l in src_sans_adresse:
    print("      INTERDIT", l)
print("      (aucune)" if not src_sans_adresse else "")
print("A3. IDENTIFIANTS (resolvent d'eux-memes ; on verifie la FORME, pas l'adresse) :")
for a in sorted(mal_formes):
    print("      INTERDIT", a, "- CLE DE CONTROLE INVALIDE : identifiant inexistant ou mal recopie")
for a in sorted(identifiants):
    print("      ok      ", a)
print("      (aucun)" if not (identifiants or mal_formes) else "")

# ── A5. hyperliens SANS CIBLE : extract_docx les liste (㉒, 13/09/2026). Un lien qui ne mene
#    nulle part est une source nommee sans adresse — trois lecons n°01 en ont porte quatre
#    chacune pendant trois mois, lues « 0 URL » par tous les controles.
sans_cible = []
if "HYPERLIENS SANS CIBLE" in entete:
    bloc = entete.split("HYPERLIENS SANS CIBLE", 1)[1]
    sans_cible = [l.strip() for l in bloc.split("\n")[1:] if " → " in l]
print("A5. HYPERLIENS SANS CIBLE (le lecteur clique dans le vide) :")
for l in sans_cible:
    print("      INTERDIT", l[:120])
print("      (aucun)" if not sans_cible else "")

# ── aspiration des pages : texte utile ET html brut
#    le brut est indispensable : nodejs.org/en/download n'expose ses numeros de
#    version que dans sa charge JavaScript (mesure du 11/09/2026).
pages, textes, bruts = {}, {}, {}
non_textuels = []
codes = {}                                  # ㉘ dernier code HTTP de chaque adresse
# ㉞ (11/10/2026) le CODE DE SORTIE DE CURL, en plus du code HTTP : un « 000 » ne dit pas
#    pourquoi. curl le detaille — 6 le nom ne resout pas, 7 connexion refusee, 28 delai
#    depasse, 35/60 probleme TLS. Ces cas n'ont pas la meme valeur de preuve, et A6 les
#    confondait tous avec un mur passager.
sorties = {}                                # ㉞ code de sortie de curl (6 = ne resout pas)
for u in urls:
    # ⚠️ PAS de text=True : une ressource peut etre un PDF, et le decodage utf-8
    #    d'un binaire leve UnicodeDecodeError — le controle mourait alors en cours de
    #    route et rendait exit 1 SANS verdict, ce qui se lisait comme un defaut trouve.
    #    Une exception deguisee en resultat est le pire etat possible d'un test.
    #    (crash attrape le 11/09/2026 sur la lecon psychopathologie n°15, qui cite un
    #     PDF de la HAS en troisieme ressource.)
    # ⑱ (12/09/2026) RETRY : une page a 0 octet est retentee, deux fois, apres 5 puis 15 s —
    #    reseau qui flanche, delai depasse, mur qui cede a la deuxieme demande. Le 12/09 au soir,
    #    nodejs.org, MDN, code.claude.com puis neuf pages d'imac 06/09 sont revenues vides
    #    en une seule passe alors qu'elles repondaient le matin. Un retry qui rend une page
    #    est un retry ; un retry qui rend encore du vide reste NON VERIFIABLE (⑰) — jamais
    #    un « la page ne porte pas ». Le nombre d'essais est imprime avec la page.
    brut, essais = b"", 0
    for attente in (0, 5, 15):
        if attente:
            time.sleep(attente)
        essais += 1
        # ㉑ (13/09/2026) le CODE HTTP compte : une page d'erreur (429, 503, 403…) a un corps, mais ce
        #    corps n'est pas la page — la citation y est forcement « absente », et le verdict est faux.
        #    Sur hypnose n°13, deux citations exactes ont ete declarees absentes de PMC pendant une
        #    salve de 429 ; la meme commande dix minutes plus tard les trouvait. Hors 2xx : page non lue.
        rep = subprocess.run(["curl", "-s", "-L", "--compressed", "--max-time", "30", "-o", "/tmp/.controle_page", "-w", "%{http_code}"] + CA + ["-A",
                              "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                              " (KHTML, like Gecko) Chrome/126 Safari/537.36", u],
                             capture_output=True, text=True)
        code = rep.stdout.strip()[-3:]
        codes[u] = code
        sorties[u] = rep.returncode
        try:
            brut = open("/tmp/.controle_page", "rb").read()
        except FileNotFoundError:
            brut = b""
        if not code.startswith("2"):
            brut = b""                 # corps d'erreur : on ne lit rien dedans
        if brut or re.search(r"://(?:localhost|127\.0\.0\.1)", u):
            break
    if brut[:4] == b"%PDF" or u.lower().endswith(".pdf"):
        non_textuels.append(u)
        print("     %s : PDF (%d octets) — NON ANALYSE par ce test, verification a la main"
              % (u, len(brut)))
        continue
    _enc = compresse(brut)
    if _enc:
        non_textuels.append(u)
        print("     %s : corps %s NON DECODE (%d octets) — NON ANALYSE, la page n'a pas ete lue"
              % (u, _enc, len(brut)))
        continue
    raw = brut.decode("utf-8", "replace")
    r = re.sub(r"<(script|style).*?</\1>", "", raw, flags=re.S)
    r = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", r)))
    r = re.sub(r"\[\s*\d+\s*\]", " ", r)   # appels de note Wikipedia
    utile = len(r)
    pages[u] = cle_texte(r)
    textes[u] = r
    bruts[u] = raw
    locale = bool(re.search(r"://(?:localhost|127\.0\.0\.1)", u))
    if not raw:
        note = "  <-- adresse locale du projet, non aspiree" if locale else "  <-- VIDE ou HTTP %s apres %d essais : NON LUE, rien ne sera conclu sur elle (⑰, ㉑)" % (code if not locale else "-", essais)
    else:
        note = ("  <-- SOUS 3000 : facade, ou page rendue en JS ? regarde le brut" if utile < 3000 else "") \
               + ("  [obtenue au %de essai]" % essais if essais > 1 else "")
    print("     %s : %d car. utiles / %d octets bruts%s" % (u, utile, len(raw), note))

# ── A6. LIENS MORTS (㉘, 17/09/2026). Un 404 ou un 410 n'est pas un mur ni un delai : la page n'existe pas.
#    Avant ㉘, le controle le rangeait avec les 429 et les 000 (« page non lue », exit 3 au mieux), et la lecon
#    astrologie n°07 a publie imprint.co.uk/jcs/JCS10_6-7.html en 404 avec un verdict a 0 bloquant. Regle 6 de
#    tous les prompts : « 404 = ne cite pas ». Exemption : un lien que le document DECLARE mort a cote de son
#    libelle (« ⛔ 404 », « lien mort », « inaccessible ») — enneagramme n°15 declare psychologytoday en 404 —
#    est une information donnee au lecteur, pas une adresse pretendue vivante.
# ━━ ㉞ (11/10/2026) A6 APPREND LE HTTP 000, ET LE DECOUPE EN DEUX.
#    Jusqu'ici A6 ne regardait que 404/410 : un « 000 » — curl n'a RIEN obtenu — lui etait invisible, et le
#    verdict annoncait « (aucun) ». INCIDENT MESURE le 09/10/2026 sur la lecon enneagramme n°03 : deux
#    ressources listees et cliquables dont une ne resolvait plus du tout, A6 muette, 0 bloquant.
#    ⚠️ MAIS UN 000 NE DIT PAS POURQUOI, et les raisons n'ont pas la meme valeur de preuve. Mesure du
#    11/10/2026 sur cette meme lecon : psychologie-enneagramme.fr rend curl 6 — « couldn't resolve host », le
#    nom de domaine n'existe pas —, et enneade.lu rend curl 60 — « SSL certificate problem », l'hote repond
#    mais son certificat n'est pas verifiable. Le premier est aussi conclusif qu'un 404 : il n'y a PAS de
#    serveur a citer. Le second ne l'est pas du tout : un navigateur affiche un avertissement et passe, et un
#    certificat se renouvelle. Les ranger ensemble, c'est soit refuser a tort, soit ne rien dire.
#    DONC : curl 6 = BLOQUANT, comme un 404. Tout autre 000 = INJOIGNABLE, signale et NON bloquant.
#    GARDE RESEAU : si AUCUNE adresse du document n'a repondu en 2xx, ce n'est pas le document qui est en
#    cause, c'est la liaison — on ne signale rien et on le dit. Trois essais ont deja eu lieu (⑱).
#    MESURE SUR LE DEPOT (11/10/2026) : sur 394 hotes reellement lies par les 274 documents, DEUX ne
#    resolvent pas — www.davidstamile.com (enneagramme n°02) et www.growingself.com (enneagramme n°17) —, et
#    aucun des deux n'est declare : leur domaine ne vit que dans la cible du lien, jamais dans le texte.
def declare_mort(u):
    """le document declare-t-il cette adresse morte a cote de son libelle ? (㉘ bis)"""
    libs = [l.rsplit(" → ", 1)[0].strip() for l in entete.split("\n") if l.strip().endswith(u)]
    chemin_u = re.sub(r"^https?://(?:www\.)?", "", u).rstrip("/")
    for cle_u in libs + [chemin_u, chemin_u.split("/")[0]]:
        for m_ in re.finditer(re.escape(cle_u), corps):
            fen = corps[max(0, m_.start() - 200): m_.end() + 200]
            # ㉘ bis (20/09/2026) : un ⛔ seul ne declare pas un lien mort — revenus-passifs n°09 marquait
            #   plausible.io/pricing « ⛔ page JS-only » alors que l'adresse repond 404 : la raison ecrite
            #   etait fausse et le lecteur renvoye vers une erreur. La declaration doit NOMMER le fait.
            if re.search(r"404|410|lien mort|introuvable|n['’]existe plus|page supprim"
                         r"|ne r[ée]sout pas|aucune connexion|injoignable|HTTP 000", fen, re.I):
                return True
    return False

a_repondu = any(str(codes.get(u, "")).startswith("2") for u in urls)
liens_morts, injoignables = [], []
for u in urls:
    c, sortie = codes.get(u), sorties.get(u)
    if c in ("404", "410"):
        famille = "mort"
    elif c == "000" and sortie == 6:
        famille = "resout"
    elif c == "000":
        famille = "injoignable"
    else:
        continue
    if famille != "mort" and not a_repondu:
        continue                      # garde reseau : aucune 2xx du tout, la liaison est en cause
    if declare_mort(u):
        print("     (lien mort DECLARE dans le document, non bloquant : %s)" % u)
        continue
    (liens_morts if famille in ("mort", "resout") else injoignables).append((u, famille, sortie))
print("A6. LIENS MORTS (HTTP 404/410, ou nom de domaine qui ne resout pas — non declares) :")
for u, famille, sortie in liens_morts:
    if famille == "mort":
        print("      INTERDIT", u, "- HTTP", codes.get(u),
              ": la page n'existe pas, le document la cite comme vivante (㉘)")
    else:
        print("      INTERDIT", u, "- HTTP 000, curl 6 : LE NOM DE DOMAINE NE RESOUT PAS,"
              " le document le cite comme vivant (㉞)")
print("      (aucun)" if not liens_morts else "")
if not a_repondu and urls:
    print("A6 bis. AUCUNE adresse n'a repondu en 2xx : la liaison reseau est en cause, pas le document —"
          " aucun 000 n'est impute (㉞). Relance plus tard.")
elif injoignables:
    print("A6 bis. INJOIGNABLES (HTTP 000, mais le nom resout — non bloquant, %d) :" % len(injoignables))
    RAISON = {7: "connexion refusee", 28: "delai depasse", 35: "probleme TLS",
              60: "certificat non verifiable", 56: "connexion rompue", 52: "reponse vide"}
    for u, _f, sortie in injoignables:
        print("      A RELIRE  %s - curl %s : %s. Trois essais (⑱). Un certificat ou un delai n'est pas"
              " une page morte : verifie a la main." % (u, sortie, RAISON.get(sortie, "cause non identifiee")))

def ou_trouve(aiguille):
    """Citations : ponctuation et espaces neutralises des deux cotes ; une citation coupee par « […] » ou « [...] »
    se cherche segment par segment (㉗), et n'est trouvee que si TOUS ses segments le sont sur une meme page."""
    segs = [sg for sg in re.split(r"\[\s*(?:\.\.\.|…)\s*\]|…", aiguille) if len(sg.split()) >= 3]
    if len(segs) > 1:
        for u, p in pages.items():
            if all(cle_texte(sg) in p for sg in segs):
                return u, "texte, %d segments" % len(segs)
        return None, None
    n = cle_texte(aiguille)
    for u, p in pages.items():
        if n and n in p:
            return u, "texte"
    return None, None

def ou_trouve_toutes(aiguille):
    """㉓ toutes les pages qui portent la citation, pas la premiere : l'appariement a besoin de savoir
    si la page NOMMEE est parmi elles."""
    segs = [sg for sg in re.split(r"\[\s*(?:\.\.\.|…)\s*\]|…", aiguille) if len(sg.split()) >= 3]
    if len(segs) > 1:
        return [u for u, p in pages.items() if all(cle_texte(sg) in p for sg in segs)]
    n = cle_texte(aiguille)
    return [u for u, p in pages.items() if n and n in p]

def hote(u):
    return sans_www(re.sub(r"^https?://", "", u).split("/")[0])

def pages_de(dom):
    """les pages listees du domaine nomme (ou de ses sous-domaines)"""
    return [u for u in urls if hote(u) == dom or hote(u).endswith("." + dom)]

def variantes_locale(n):
    """㉟ (11/10/2026) UN NOMBRE FRANCAIS PEUT ETRE ECRIT A L'ANGLAISE SUR LA PAGE CITEE.
    La passe D cherchait la graphie du DOCUMENT, telle quelle. Une lecon francaise ecrit
    « 50,4 ans » et « 54 000 € » ; une page anglaise ecrit « 50.4 » et « 54,000 ». Le nombre est
    le MEME et la passe le declarait « absente des pages citees ».
    INCIDENT MESURE le 11/10/2026 sur la lecon astrologie-karmique n°09 du 01/10 : « 50,4 » et
    « 50,6 » — la periode orbitale de Chiron — etaient donnes pour absents, et les deux pages du
    Minor Planet Center les portent, ecrits « 50.4 » et « 50.6 ». Deux reserves, deux fausses.
    C'est le dernier des quatre defauts de passe D listes le 03/10/2026 (« percent », disait la
    note) : ce n'est pas le MOT « percent » qui manquait — la recherche ne regarde que le nombre,
    « 30 » se trouve aussi bien dans « 30 % » que dans « 30 percent » — c'est la LOCALE du nombre.
    BORNES, pour ne pas fabriquer de faux appariement :
      · separateur de milliers : seulement si le candidat porte une ESPACE (forme francaise sans
        ambiguite), et seulement vers la VIRGULE anglaise ou la forme collee.
        « 54 000 » -> « 54,000 », « 54000 ».
        ⚠️ LE POINT COMME SEPARATEUR DE MILLIERS (forme allemande, « 54.000 ») A ETE ESSAYE PUIS
        RETIRE LE 11/10/2026, sur mesure : il fabriquait DEUX faux appariements en trois documents.
        « 7 918 » etait declare trouve dans doi.org parce que la page porte « 7.918 », qui vaut
        SEPT VIRGULE NEUF-UN-HUIT ; et « 1 049 » trouve dans apple.com qui porte « 1.049 ». Dans un
        texte anglais le point est la DECIMALE : chercher le millier sous cette forme, c'est
        fabriquer un faux negatif — declarer present un nombre absent, la pire direction.
      · decimale : seulement 1 ou 2 chiffres apres la virgule. « 50,4 » -> « 50.4 ». A TROIS
        chiffres on s'abstient : « 1,234 » est une decimale en francais et un millier en anglais,
        et echanger le separateur changerait la VALEUR."""
    v = {n}
    if re.fullmatch(r"\d{1,3}(?:[ \u00a0\u202f]\d{3})+", n):
        nu = re.sub(r"[ \u00a0\u202f]", "", n)
        v.add(nu)
        v.add(",".join(re.split(r"[ \u00a0\u202f]", n)))
    m_ = re.fullmatch(r"(\d+),(\d+)", n)
    # EXACTEMENT TROIS chiffres apres la virgule : on s'abstient, et c'est la seule ambiguite reelle.
    # « 1,234 » est une decimale en francais et un GROUPE DE MILLIERS en anglais — echanger le
    # separateur changerait la valeur. A un, deux, quatre chiffres ou plus, aucun groupe de milliers
    # ne peut avoir cette longueur : l'echange est sans risque. (Borne elargie le 11/10/2026, apres
    # avoir constate que « 29,447498 » — periode siderale de Saturne, lecon astro n°07 — tombait
    # hors d'une borne a deux chiffres sans qu'aucune ambiguite ne le justifie.)
    if m_ and len(m_.group(2)) != 3:
        v.add(m_.group(1) + "." + m_.group(2))
    return v

# ⚠️ CORRIGE LE 06/12/2026 — LA BORNE DE DROITE DES NOMBRES REFUSAIT UNE PONCTUATION DE FIN DE
#    PHRASE, ET C'EST LA MEME FAMILLE QUE L'INCIDENT DU 10/10 CI-DESSOUS, DANS LA MEME FONCTION.
#    « (?![\d.,]) » interdit tout chiffre, point ou virgule apres le nombre. Le point et la virgule
#    y sont pour une raison JUSTE — « 1,699 » ne doit pas etre trouve dans « 1,699.5 » ni dans
#    « 1,699,5 », qui sont d'AUTRES valeurs — mais la classe ne distingue pas un separateur decimal
#    d'une PONCTUATION : « starts at $1,699. Education pricing » fait echouer le regard-avant, parce
#    que « (?:[.,]0+)? » ne peut pas consommer « . » suivi d'une espace (il exige des chiffres apres
#    le point). Un nombre ecrit en FIN DE PHRASE etait donc declare « absente des pages citees »
#    alors que la page LUE le porte — la direction d'erreur la plus couteuse, puisque la passe D fait
#    alors ecrire une reserve sur un chiffre JUSTE, et que c'est exactement ce que le 10/10 a fait
#    faire une fois.
#    INCIDENT MESURE : veille imac du 06/12/2026, page MacRumors du 06/11 — « starts at $1,699. » et
#    « Education pricing starts at $1,449. » absents, « $1,499 for the model » trouve, sur la MEME
#    page et dans la MEME phrase. Le discriminant n'etait pas la page, c'etait la ponctuation.
#    🟢 LA BORNE JUSTE EST « PAS DE CHIFFRE, ET PAS DE SEPARATEUR SUIVI D'UN CHIFFRE ». Elle est un
#    AFFAIBLISSEMENT STRICT de l'ancienne : tout ce que l'ancienne acceptait, la neuve l'accepte.
#    Prouve mecaniquement sur les 324 suffixes de deux caracteres (alphabet espace, point, virgule,
#    chiffres, lettres, euro, insecable, fin de chaine) : ZERO cas « ancienne trouve, neuve non ».
#    La SEULE transition possible est donc « absent -> trouve », jamais l'inverse, PAR CONSTRUCTION
#    — et c'est la preuve de non-regression, un balayage du corpus demandant le reseau sur 341
#    documents, ce qui n'est pas faisable sequentiellement.
#    ⛔ DEUX CONSTANTES ET NON UNE, SUR MESURE : « motif_v » n'a JAMAIS eu la virgule dans sa classe
#    (un numero de version ne s'ecrit pas avec une virgule), donc lui donner FIN_NOMBRE serait un
#    DURCISSEMENT — « v18 » cesserait d'etre trouve dans « v18,5 » —, c'est-a-dire la direction
#    d'erreur INVERSE, celle qui ajoute des reserves. Chaque site recoit l'affaiblissement MINIMAL
#    de SA classe, et une borne ACCEPTEE du temoin interdit de les unifier.
#    ⛔ ET LES TROIS SITES DE LA PASSE C2 NE SONT PAS TOUCHES, sur decision bornee : la meme detente
#    y rend l'ACQUITTEMENT plus facile — « la page la porte », « la page porte maintenant X » —
#    c'est-a-dire la direction du FAUX NEGATIF, que le correctif du 11/10/2026 qualifie lui-meme de
#    « plus grave que le faux positif corrige le meme jour ». Les y porter demande un balayage du
#    corpus AVEC reseau : non fait, non ordonne.
#    📌 ET UN DEFAUT VOISIN RESTE, MESURE ET NON CORRIGE : l'ESPACE n'est pas dans le regard-avant,
#    ni avant ni apres ce correctif, donc « 1 449 » est trouve dans « 1 449 000 » (francais) — un
#    faux positif dans la direction du SILENCE. Le corriger est un DURCISSEMENT, donc il demande le
#    balayage que ce correctif n'a pas pu faire.
# ⚠️ CORRIGE LE 06/12/2026 (SECOND GESTE) — L'ESPACE N'ETAIT DANS AUCUNE DES DEUX BORNES, NI
#    AVANT NI APRES LE CORRECTIF DU MATIN, DONC UN NOMBRE ETAIT TROUVE A L'INTERIEUR D'UN NOMBRE
#    GROUPE PLUS GRAND. Le defaut est BIDIRECTIONNEL, et le matin je n'en avais flague qu'une
#    moitie : « 1 449 » etait trouve dans « 1 449 000 » (a DROITE, le separateur n'est pas dans
#    le regard-avant) ET « 449 » etait trouve dans « 1 449 euros » (a GAUCHE, il n'est pas dans
#    le regard-arriere). Dans les deux cas la page ne porte PAS le nombre que le document lui
#    attribue : elle porte un nombre dont celui-ci n'est qu'un FRAGMENT. C'est un faux
#    ACQUITTEMENT, donc un silence — la direction d'erreur de la passe D qui ne se voit pas.
#    🟢 LE DISCRIMINANT EST QU'UN GROUPE DE CONTINUATION FAIT TOUJOURS EXACTEMENT TROIS CHIFFRES.
#    A droite : refuser « separateur + 3 chiffres non suivis d'un chiffre ». A gauche : refuser
#    « chiffre + separateur » juste avant, mais SEULEMENT si le premier groupe du nombre cherche
#    fait lui-meme exactement trois chiffres — sans cette condition, « 2 219 » (premier groupe a
#    UN chiffre) serait refuse dans un tableau aplati « 1 799 2 219 2 439 », ou il est une
#    cellule a part entiere et non la queue d'un nombre.
#    ⛔ ET L'ECHAPPATOIRE A QUATRE CHIFFRES N'EST PAS UN ORNEMENT : « en 2026 150 personnes » est
#    une ANNEE suivie d'un nombre, pas un nombre groupe (un groupe de tete fait 1 a 3 chiffres).
#    D'ou une ALTERNANCE de deux regards-arriere de LARGEUR FIXE (2 et 5), que Python accepte.
#    📊 DIRECTION PROUVEE PAR CONSTRUCTION : les deux ajouts sont des regards NEGATIFS, donc c'est
#    un DURCISSEMENT STRICT — l'inverse du correctif du matin. Mesure sur 524 880 appariements
#    (cinq nombres x deux prefixes x deux suffixes sur un alphabet de 18) : ZERO cas « ancien
#    absent -> neuf trouve ». La seule transition possible est « trouve -> absent », donc le
#    correctif ne peut qu'AJOUTER des reserves, jamais en retirer.
#    📊 ET L'EFFET EST MESURE SUR LE CORPUS, PAS SUPPOSE — une passe d'aspiration des 411 adresses
#    des 88 documents exposes, puis un avant/apres EXHAUSTIF hors ligne : 382 valeurs testees,
#    184 TROUVEES (donc la mesure a du pouvoir), 283 exposees aux deux bornes, et UN SEUL verdict
#    change. Les 65 adresses sans texte sont exactement celles que ce controle ne lit pas non plus
#    (43 mortes ou refusees, 13 injoignables, 5 PDF, 4 localhost du projet appli-ia).
#    🟢 LE SEUL CHANGEMENT EST UN GAIN, DOUBLEMENT : la valeur est « 000 », extraite de
#    « 1 x discoveringhypnosis.com (000 au ... » dans la note controle-livrables du 16/08/2026 —
#    c'est un CODE DE SORTIE de curl, pas un contenu, que ㊲ n'exempte pas faute du mot « HTTP » —
#    et elle etait « confirmee » par « 100 000 euros » sur une page de cotisations sociales, donc
#    par un FRAGMENT. Le durcissement transforme un faux acquittement en reserve.
#    ⚠️ ET LA MOITIE DROITE A ZERO EFFET SUR LE CORPUS : elle est PUREMENT PREVENTIVE, et il faut
#    le dire — le cas « 1 449 dans 1 449 000 », celui que j'avais flague le matin, n'a AUCUNE
#    occurrence aujourd'hui. Les deux moities ont ete mesurees SEPAREMENT (gauche 1, droite 0,
#    les deux 1), regle du 12/11.
#    ⚠️ ET L'AMBIGUITE RESIDUELLE EST IRREDUCTIBLE, PAS UN MANQUE DE TRAVAIL : aspirer.py ecrase
#    les blancs, donc deux cellules d'un tableau de prix deviennent « 2 219 439 », indiscernable
#    d'un seul nombre. Le discriminant sauve « 2 219 » dans « 1 799 2 219 » ; il ne sauve PAS
#    « 899 » dans « 1 299 899 1 099 ». C'est l'ambiguite d'aplatissement que ce depot paie deja
#    dans controle_decompte.py, controle_noms_propres.py et controle_faits_imac.py.
#    ⛔ motif_v N'EST PAS TOUCHE : un numero de version ne s'ecrit pas avec un separateur de
#    milliers, donc ces deux bornes n'y ont aucun sens.
SEP_MILLE = r"[ \u00a0\u202f]"
DEBUT_GROUPE = r"(?:(?<![0-9]" + SEP_MILLE + r")|(?<=[0-9]{4}" + SEP_MILLE + r"))"
FIN_GROUPE = r"(?!" + SEP_MILLE + r"[0-9]{3}(?![0-9]))"

FIN_NOMBRE  = r"(?![\d])(?![.,]\d)"
FIN_VERSION = r"(?![\d])(?!\.\d)"

def ou_trouve_nombre(n):
    """Nombres : recherche BORNEE. Sans bornes, 0.1.0 est 'trouve' dans 10.1.0 et
    un nombre a deux chiffres est trouve dans n'importe quelle page. Le brut est
    consulte en second : nodejs.org/en/download n'expose ses numeros de version
    que dans sa charge JavaScript (mesure du 11/09/2026)."""
    # ㉕ (14/09/2026) l'espace du nombre (normale, insecable, fine) est neutralisee ici, et « ,00 » / « .00 »
    #    apres le nombre ne le rendent pas absent : « 1 689,00 € » porte bien 1 689 (consomac, note de
    #    controle du 13/09 : faux positif).
    # ⚠️ CORRIGE LE 10/10/2026 — « \\?» AJOUTE DEVANT LA CLASSE. Le commentaire d'origine affirmait que
    #    « re.escape ne l'echappe plus depuis Python 3.7 » : c'est FAUX. La 3.7 a reduit l'ensemble des
    #    caracteres echappes, mais elle y a GARDE l'espace — re.escape("1 782") rend « 1\\ 782 » en
    #    Python 3.9.6, l'interpreteur du depot. La substitution inserait donc la classe APRES le
    #    antislash et produisait « 1\\[ \u00a0\u202f]?782 », ou « \\[ » est un crochet LITTERAL : le
    #    controle cherchait la chaine « 1[ ...]?782 », qui n'existe nulle part. Consequence : la passe D
    #    n'a JAMAIS pu confirmer un nombre a separateur de milliers depuis le 14/09/2026, et un nombre
    #    reellement absent sortait avec le MEME libelle qu'un nombre reellement present.
    #    INCIDENTS MESURES : lecon placement-financier n°17 du 03/10/2026 — « 1 300 », « 19 000 »,
    #    « 29 000 » et « 70 000 » donnes pour « absents des pages citees », les quatre presents ;
    #    n°18 du 10/10/2026 — « 1 782 » etait la SEULE reserve du document, et elle etait fausse
    #    (le nombre figure sur DEUX des pages listees), puis « 38 400 » et « 16 060 », reprises
    #    litteralement de service-public.fr, s'y sont ajoutees. 108 des 293 documents du depot portent
    #    au moins un nombre a separateur (corpus mesure le 10/10/2026 : 274 .docx).
    corps_n = re.sub(r"\\?[ \u00a0\u202f]", "[ \u00a0\u202f]?", re.escape(n))
    # le groupe de tete du nombre cherche fait-il EXACTEMENT trois chiffres ? sinon il ne peut
    # pas etre un groupe de continuation, et la borne de gauche ne s'applique pas.
    deb = DEBUT_GROUPE if re.match(r"\d{3}(?!\d)", n) else ""
    motif = re.compile(deb + r"(?<![\d.,])" + corps_n + r"(?:[.,]0+)?" + FIN_NOMBRE + FIN_GROUPE)
    motif_v = re.compile(r"(?<![\d.])v" + re.escape(n) + FIN_VERSION)
    for u, r in textes.items():
        if motif.search(r):
            return u, "texte"
    for u, raw in bruts.items():
        if motif.search(raw) or motif_v.search(raw):
            return u, "brut (rendu JS)"
    # ㉟ la graphie du document n'a rien donne : on essaie les AUTRES LOCALES du meme nombre
    for alt in sorted(variantes_locale(n) - {n}):
        deba = DEBUT_GROUPE if re.match(r"\d{3}(?!\d)", alt) else ""
        ma = re.compile(deba + r"(?<![\d.,])" + re.escape(alt) + r"(?:[.,]0+)?" + FIN_NOMBRE + FIN_GROUPE)
        for u, r in textes.items():
            if ma.search(r):
                return u, "texte, ecrit « %s »" % alt
        for u, raw in bruts.items():
            if ma.search(raw):
                return u, "brut (rendu JS), ecrit « %s »" % alt
    return None, None

# ── B. citations anglaises de 6 mots ou plus (㉔, 13/09/2026 : huit auparavant)
#    ⚠️ La passe B ne peut PAS verifier une TRADUCTION : une citation rendue en
#    francais n'est pas une sous-chaine de la page anglaise. Le filtre doit donc etre
#    large, sinon toute traduction est declaree ABSENTE a tort — c'est arrive le
#    11/09/2026 sur la lecon stoicisme n°14 (« Tu es responsable de tes jugements... »).
FR = re.compile(r"\b(de|tes|mes|ses|ma|ta|sa|nos|vos|leurs|ces|cet|quand|dont|lui|on"
                r"|toi|moi|soi|rien|tout|etre|meme|plus|moins|peu|tres|bien|mal"
                r"|le|la|les|des|du|un|une|dans|pour|qui|que|est|sont|ne|pas|avec"
                r"|sur|cette|ce|sa|son|ses|aux|par|plus|tout|nous|vous|en|mais|aussi"
                r"|alors|donc|etait|avait|etre|leur|elle|ils|si|comme|sans|sous|entre"
                r"|chaque|autre|meme|deja|à|être|même|déjà"
                r"|était)\b", re.I)
OUTILS = re.compile(r"\b(the|of|a|an|is|are|was|were|to|in|on|that|this|with|not|and"
                    r"|or|be|been|from|for|by|at|as|it|its|you|your|we|their|have|has|do"
                    r"|does|can|will|would|should|more|than|when|which|who|but|if|no|all"
                    r"|any|each|other|such|only|also|into|inside|without|before|after"
                    r"|between|during|while|about|there|these|those|them|he|she|they)\b",
                    re.I)
# ㉛ une requete SQL : un verbe SQL en TETE, puis un mot-cle de structure. Volontairement ancre
#    au debut (re.match) : une phrase anglaise qui contiendrait « from » ou « where » au milieu
#    reste une citation, seule une requete commence par SELECT/INSERT/UPDATE/DELETE/CREATE/PRAGMA.
SQL = re.compile(r"(?:SELECT|INSERT\s+INTO|UPDATE|DELETE\s+FROM|CREATE\s+(?:TABLE|INDEX|VIEW)"
                 r"|ALTER\s+TABLE|DROP\s+(?:TABLE|INDEX)|PRAGMA|WITH\s+\w+\s+AS)\b"
                 r"[\s\S]{0,400}?\b(?:FROM|INTO|SET|VALUES|WHERE|TABLE|INDEX|ON)\b", re.I)
cits = set()
# ㉓ (13/09/2026) la source NOMMEE a cote de la citation : un domaine ecrit juste apres la fermeture
#    (« (Gurman, selon consomac.fr du 26/08) »), jusqu'a la fin de la phrase ou de la ligne ; ou, juste
#    avant l'ouverture, un domaine ou un nom qui « titre », « ecrit », « rapporte » la citation
#    (« MacRumors (25/08) titre "…" »). Le nom est apparie aux domaines listes comme en A4 (⑳).
#    Un nom sans page listee ne donne rien : c'est la passe A (site nu) qui le voit.
attrib = {}
dit_par = {}    # ㉚ la note fait-elle DIRE la phrase a quelqu'un via la page (« Gurman, cité par 9to5Mac ») — ou cite-t-elle la prose de la page ?
cits_fr = {}
NOMME = re.compile(r"(?<![\wÀ-ÿ])([A-ZÀ-Ý][\wÀ-ÿ-]{2,}(?:\s+[A-ZÀ-Ý][\wÀ-ÿ-]+)?)\s*(?:\([^)]{0,40}\))?\s*"
                   r"(?:titre|écrit|rapporte|publie|annonce|indique|précise|cite)\s*:?\s*$", re.I)
CONT = ("—", "–", ")", ",", "(", "·", ";", ":")
def ligne_logique_apres(z):
    """un lien pose dans la phrase la coupe a l'extraction : on recolle les libelles de liens et les
    morceaux qui s'ouvrent par une ponctuation de continuation (meme regle qu'en A4)"""
    segs = z.split("\n")
    out = segs[0]
    for sg in segs[1:]:
        if sg.strip() in libelles_lies or (sg.strip()[:1] in CONT and sg.strip()):
            out += " " + sg.strip()
        else:
            break
    return out
def ligne_logique_avant(z):
    segs = z.split("\n")
    out = segs[-1]
    for sg in reversed(segs[:-1]):
        if sg.strip() in libelles_lies or (out.strip()[:1] in CONT and out.strip()):
            out = sg.strip() + " " + out
        else:
            break
    return out
def source_nommee(avant, apres):
    apres = re.split(r"\.\s", ligne_logique_apres(apres[:200]), 1)[0]
    doms = [sans_www(d) for d in re.findall(DOM, apres, re.I)]
    doms = [d for d in doms if pages_de(d)]
    if doms:
        return set(doms)
    avant = re.split(r"\.\s", ligne_logique_avant(avant[-140:]))[-1]
    doms = [sans_www(d) for d in re.findall(DOM, avant, re.I)]
    doms = [d for d in doms if pages_de(d)]
    if doms:
        return set(doms[-1:])            # le plus proche de l'ouverture
    # ㉚ un LIBELLE de lien dans la phrase (« Gurman, cité par 9to5Mac (23/08/2026) : "…" et "…" ») nomme la page
    #    de sa cible — meme quand une premiere citation le separe de la seconde. Le plus proche de l'ouverture.
    pos_ = [(avant.rfind(lib), lib) for lib in lib_hote if lib in avant]
    if pos_:
        return {lib_hote[max(pos_)[1]]}
    m_ = NOMME.search(avant)
    if m_:
        nom_ = m_.group(1)
        return set(hote(u) for u in urls if apparie(nom_, hote(u)) and len(cle(nom_)) >= 4)
    return set()
NOM_ATTR = re.compile(r"(?:\bselon|\bpar|d[’']apr[eè]s|\bde|\bpour|[—–(:;,])\s*(?:l[’']|la\s|le\s|les\s|du\s|des\s|un\s|une\s)?"
                      r"(?:guide\s|expertise\s|page\s|rapport\s|site\s|note\s)?([A-ZÀ-Ý][\wÀ-ÿ-]{2,}(?:\s+[A-ZÀ-Ý][\wÀ-ÿ-]+){0,2})")
def source_nommee_fr(avant, apres):
    """㉖ la source nommee d'une citation francaise : celle de ㉓ (domaines, « X titre »), plus un NOM attribue
    dans la phrase, avant ou apres (« par l'INSERM 2016 », « (ANESM, 18 décembre 2015 » , « selon Unafam »),
    apparie aux pages listees comme en A4 (⑳). Un nom sans page listee ne donne rien."""
    doms = set(source_nommee(avant, apres))
    apres_l = re.split(r"\.\s", ligne_logique_apres(apres[:200]), 1)[0]
    avant_l = re.split(r"\.\s", ligne_logique_avant(avant[-160:]))[-1]
    for z in (apres_l, avant_l):
        for m_ in NOM_ATTR.finditer(z):
            nom_ = m_.group(1)
            if len(cle(nom_)) < 3 or cle(nom_.split()[0]) in VIDES:
                continue
            doms |= set(hote(u) for u in urls if apparie(nom_, hote(u)))
    return doms
# ⑮ (12/09/2026) un guillemet droit colle a un chiffre est un POUCE (« 27" QHD »), pas une citation :
#    sur la veille iMac du 05/07, deux tailles d'ecran encadraient une ligne de tableau, lue comme
#    une citation anglaise de 8 mots « absente des pages ». Ouverture et fermeture non precedees d'un chiffre.
#    un guillemet droit OUVRANT n'est pas colle a une lettre (la fermeture de "induire" suivie de l'ouverture de
#    "covert" fabriquait la « citation » « un état hypnotique chez une tierce personne… » — hypnose n°14, 15/09/2026)
# ⚠️ LE BLOC DES MARQUEURS A ÉTÉ REMONTÉ AVANT LA PASSE A LE 25/10/2026 : il y était
#    inatteignable par elle, et par le harnais, qui n'exécute la source que jusqu'au
#    marqueur d'aspiration. MARQUEUR, SPANS, dans_marqueur(), ecartes_marqueur et
#    corps_hm sont donc définis plus haut, juste avant « ── A. ».
# ㊱ (15/10/2026) LES GUILLEMETS COURBES “ ” ENTRENT DANS B ET B-FR — PAR UN BALAYAGE
#    COMPLEMENTAIRE, ET SURTOUT PAS EN LES AJOUTANT A L'ALTERNANCE CI-DESSOUS.
#    ⚠️ LA DEMANDE PORTAIT SUR LES GUILLEMETS DROITS, ET ILS ETAIENT DEJA LA depuis
#    l'origine de cette boucle : « (?:«|(?<![\wÀ-ÿ])\") » apparie le ". Mesure du 15/10 sur
#    la lecon astrologie-karmique n°11 : ses TROIS citations anglaises entre " ont ete vues,
#    deux appariees OK (USNO, CafeAstrology) et la troisieme rendue en ㉚. CINQUIEME item de
#    chantier fonde sur une premisse fausse cette semaine, apres norm4, les marqueurs en B,
#    les 8 detections de ㉜ et ma propre liste des six gestes de suppression d'un job.
#    LE VRAI MANQUE ETAIT AILLEURS : les guillemets COURBES, ceux que Word substitue au ".
#    Recensement COMPLET sur les 283 documents, pas un echantillon : 20 en portent, et
#    QUATRE citations de six mots ou plus dans UN SEUL document — stoicisme n°04, le Manuel
#    d'Epictete — tombent hors de toute capture. Les autres etaient deja prises comme
#    sous-chaines de spans « … » : la bonne question n'est pas « ce span est-il capture a
#    l'identique » mais « un span capture le contient-il ».
#    🔴 ET LA PREMIERE VERSION DE CE PORTAGE ETAIT UNE REGRESSION, mesuree avant d'etre
#    commitee : ajouter “ ” a l'alternance fait de “ un DELIMITEUR, de sorte qu'un span
#    « Comprendre “au sens vecu” et expliquer les causes » est TRONQUE a « Comprendre “au
#    sens vecu ». 21 documents changeaient de jeu de captures, presque tous en RACCOURCISSANT
#    une capture existante — et une capture tronquee est introuvable sur sa page, donc
#    « ABSENTE » faux sur une passe BLOQUANTE. La pire direction possible.
#    D'ou ce dessin : la boucle d'origine est INTACTE, et on lui ajoute les seules citations
#    courbes qui ne CHEVAUCHENT aucune capture deja faite. Zero regression par construction.
#    BORNES, plus sures que celles du " : les courbes sont DIRECTIONNELLES — aucune ambiguite
#    avec les pouces ni les minutes d'angle, aucune garde de frontiere de mot necessaire — et
#    U+2019, l'apostrophe courbe des elisions (« l'ordre »), est un AUTRE codepoint que
#    U+201D : les elisions restent intactes. Filtre de code, exigence d'une lettre, exemption
#    des marqueurs et bornes 9-700 caracteres sont herites tels quels par la suite commune.
_CIT = re.compile(r"(?:«|(?<![\wÀ-ÿ])\")\s*([^»\"]{9,700}?)\s*(?:»|\"(?![\wÀ-ÿ]))")   # 700 : une citation hagiographique tient sur 500 caracteres (㉗)
_COURBE = re.compile(r"\u201c\s*([^\u201c\u201d]{9,700}?)\s*\u201d")
# 🔴 (03/11/2026) B-FR LIT LE CORPS *ET* LE 📝 JOURNAL DES CORRECTIONS.
#    L'INCIDENT : le journal de la veille has-actualite du 02/11 citait « entre décembre
#    2026 et début de l'année 2028 » avec l'apostrophe DROITE là où la page archivée porte
#    l'apostrophe typographique — ① LITTÉRAL contre ④ ABSENT. Mesure du jour sur ce
#    document : 3 spans entre guillemets dans le corps, 11 dans les journaux, B-FR en
#    examinait 2. Le journal etait donc A LA FOIS le seul endroit sur pour poser un
#    littéral ET le seul endroit ou un littéral FAUTIF est invisible.
#    ⚠️ BORNE 1 — SEULE LA COLLECTE VOIT LE JOURNAL. « corps » ne bouge pas : A, A2, A3,
#    A4, A5, A6, B-NOM, C, C2 et D sont inchangés, et la passe B (anglais) non plus — un
#    candidat qui commence dans le journal est ecarte de sa branche.
#    ⚠️ BORNE 2 — UN VERBE DE PORTAGE AU PRESENT, et c'est MESURE, pas choisi : la reprise
#    naive du journal fait entrer 1 006 citations neuves dans 161 documents, dont 183
#    capables de BLOQUER — ce sont les formulations d'origine que le journal conserve par
#    doctrine. Avec la borne : 49 neuves, 24 a source nommee. Le present separe ce que la
#    PAGE porte (« la page AMF écrit « … » ») de ce que le DOCUMENT portait (« cette
#    rubrique portait « … » », « la note écrivait « … » ») — l'imparfait est le temps de
#    la conservation. Negation ecartee (« la page ne dit pas « … » » est deja un constat
#    d'absence), sujet = le document ecarte, et « titre » retire de la liste : c'est un NOM
#    dans « Le titre et la date sont exacts — « … » » (faux positif mesure, psychopathologie n°14).
#    ⚠️ BORNE 3 — NON BLOQUANTES. Un balayage retrospectif ne valide pas un motif bloquant
#    (regle du 14/10) et le journal est, par construction, l'endroit ou vivent les libelles
#    fautifs : une citation du journal est verifiee et RAPPORTEE, jamais refusee.
PORTE_JRN = re.compile(r"(?i)\b(?:porte|portent|écrit|écrivent|dit|disent|annonce|annoncent|"
                       r"indique|indiquent|mentionne|mentionnent|affiche|affichent|donne|donnent|"
                       r"rend|rendent)\b"
                       # une ENUMERATION : « la page porte « A », « B » et « C » ». Sans cela
                       # seule A etait retenue — mesure du 03/11/2026 sur la veille
                       # has-actualite du 02/11, dont le journal enumere DEUX litteraux.
                       r"(?:[^.«»]{0,70}|[^.«»]{0,40}(?:«[^«»]{0,700}»[^.«»]{0,14}){1,5})$")
NEG_JRN = re.compile(r"(?i)\bn[e’']\s*\w+[^.«»]{0,40}\b(?:pas|plus|ni|jamais|aucune?)\b")
SELF_JRN = re.compile(r"(?i)\b(?:la note|cette note|la leçon|la ligne|la rubrique|la section|"
                      r"le document|le corps|le journal|la fiche|désormais|maintenant|"
                      # 🔴 MESURÉ, pas devine : ces sept porteurs sont ceux que le corpus
                      #    oppose a une page — le paragraphe de la lecon, ses syntheses, un
                      #    log de job, la sortie d'une commande, une vignette clinique. Sans
                      #    eux, 7 des 16 lignes « JOURNAL A RELIRE » accusaient un document
                      #    qui disait vrai (balayage des 26 documents affectes, 03/11/2026).
                      r"le paragraphe|la synthèse|les synthèses|le log|la commande|"
                      r"la vignette|l'exercice)\b")
def porte_jrn(g):
    """le journal AFFIRME-t-il, au present, qu'une page porte ce qui suit ?"""
    f = re.sub(r"\s+", " ", g)[-130:]
    mo = PORTE_JRN.search(f)
    if not mo: return False
    # 🔴 un verbe de portage dont l'OBJET est annonce comme un EXEMPLE ou une MENTION
    #    n'affirme rien d'une page : « donne le bon contre-exemple — « … » », « portent
    #    spontanement la mention « … » ». Mesure du 03/11/2026 : ces deux formes sont les
    #    3 dernieres lignes « A RELIRE » qui accusaient un document disant vrai, et aucune
    #    des 17 lignes « JOURNAL OK » n'en porte.
    if re.search(r"(?i)\b(?:contre-exemples?|exemples?|mentions?|libell[ée]s?|formulations?|"
                 r"intitul[ée]s?)\b", f[mo.start():]): return False
    return not NEG_JRN.search(f[max(0, mo.start() - 40):]) and not SELF_JRN.search(f[-90:])
CIT_SRC = corps + journal
SPANS_CIT = spans_de(CIT_SRC)
_DEB_JRN = len(corps)
cits_jrn, cits_corps = set(), set()
_pris = list(_CIT.finditer(CIT_SRC))
_zones = [(mm.start(), mm.end()) for mm in _pris]
_courbes = [mm for mm in _COURBE.finditer(CIT_SRC)
            if not any(a_c <= mm.start() < b_c for a_c, b_c in _zones)]
cits_courbes = len(_courbes)
for m in sorted(_pris + _courbes, key=lambda mm: mm.start()):
    c = re.sub(r"\s+", " ", m.group(1)).strip()
    if re.search(r"[<>{}=]|//|\w\(\)", c):   continue      # code, pas prose ; « ; » n'exclut plus (« in his heart; a stream of tears » — Thondup, dzogchen 16, ㉗), ni « … »
    if not re.search(r"[A-Za-zÀ-ÿ]", c):       continue
    # une citation entre crochets de correction (« [Corrigé le … : la première version citait « … »] ») cite
    # l'erreur, elle ne l'affirme pas : exemptee dans les deux langues (17/09/2026 — astrologie n°07)
    av_ = CIT_SRC[max(0, m.start() - 300):m.start()]
    if dans_marqueur(m.start(), SPANS_CIT):
        ecartes_marqueur += 1
        continue
    if m.start() >= _DEB_JRN and not porte_jrn(CIT_SRC[max(0, m.start() - 200):m.start()]):
        ecartes_jrn += 1
        continue
    if FR.search(c) or not OUTILS.search(c):
        # ㉖ citation FRANCAISE — un mot-outil francais, ou aucun mot-outil anglais (« contradictoires », un seul
        #    mot, n'a ni l'un ni l'autre : le document est francais, la citation l'est) : neuf lettres au moins,
        #    hors crochets de correction, avec sa source nommee
        lettres = len(re.findall(r"[A-Za-zÀ-ÿ]", c))
        if lettres >= 9:
            nommes_ = source_nommee_fr(CIT_SRC[max(0, m.start() - 160):m.start()], CIT_SRC[m.end():m.end() + 200])
            # la parole d'une vignette (« il répète « j'en peux plus » »), la question que la lecon propose de se
            # poser, la formulation qu'elle discute : ce sont ses propres mots, pas une citation — sans source
            # nommee, on ne les cherche pas
            parole = re.search(r"\b(?:dit|disent|répète|pense|crie|murmure|verbalis\w*|propos|phrase|question|formul\w*|"
                               r"écrit|note[sz]?|intitul\w*|appel\w*|terme|mot|expression)\b[^«»\n]{0,40}$", av_[-80:], re.I)
            if nommes_ or not parole:
                cits_fr[c] = cits_fr.get(c, set()) | nommes_
                (cits_jrn if m.start() >= _DEB_JRN else cits_corps).add(c)
        continue
    # ㉛ (27/09/2026) UNE REQUETE SQL N'EST PAS UNE CITATION ANGLAISE. Les mots-cles de SQL
    #    sont des mots anglais : « SELECT COUNT(*) as n FROM livrables WHERE slug LIKE @m » passe
    #    le filtre FR/OUTILS (« as », « from ») et se retrouve cherche sur les pages citees, ou il
    #    n'a evidemment aucune raison d'etre. CAS REEL : lecon appli-ia n°10 du 26/09/2026, deux
    #    requetes de son exercice SQL declarees ABSENTES — donc deux BLOQUANTS sur un document
    #    juste, qui empechaient de pousser sa correction. Le hook ne les avait pas vus : il passe
    #    en mode --docs, sans reseau, et la passe B ne s'exerce que dans le mode complet.
    #    Signature : un VERBE SQL en tete de requete, suivi d'un mot-cle de structure. C'est plus
    #    strict qu'une simple presence de mot-cle — « select » seul est un mot anglais courant.
    if m.start() >= _DEB_JRN:                   continue      # le journal n'entre que dans B-FR (03/11/2026)
    if SQL.match(c.strip()):                    continue
    if len(c.split()) < 6:                      continue      # anglais : six mots ou plus (㉔)
    if not c[:1].isalpha():                     continue      # (un titre francais peut commencer par un chiffre : « 6e cycle… » — B-FR l'a deja pris)
    # ⚠️ une citation est une PHRASE, pas un NOM. Un nom propre ou un intitule de
    #    produit entre guillemets n'a aucun mot-outil anglais — et n'a pas a etre
    #    cherche sur une page. Sans ce filtre, la lecon placement-financier n°13
    #    voyait signaler « Tracker CAC 40 (DR) UCITS ETF - Dist », un nom que la
    #    lecon declare elle-meme FICTIF deux lignes plus haut (11/09/2026).
    # l'attribution « — Auteur » finale n'est pas la citation : on la retire avant de
    # chercher, sinon une citation EXACTE est declaree absente (11/09/2026).
    c = re.split(r"\s+[\u2014-]\s+(?=[A-Z\u00c0-\u00dd][^.]{2,60}$)", c)[0].strip()
    if len(c.split()) >= 6:
        cits.add(c)
        attrib[c] = attrib.get(c, set()) | source_nommee(CIT_SRC[max(0, m.start() - 140):m.start()], CIT_SRC[m.end():m.end() + 200])
        av_c = CIT_SRC[max(0, m.start() - 140):m.start()]
        dit_par[c] = dit_par.get(c, False) or bool(
            re.search(r"cit[ée]e?s?\s+(?:par|dans)|rapport[ée]e?s?\s+par|\bselon\b|d[’']apr[eè]s|\bsays?\b|\bsaid\b|\bdit\b|d[ée]clar|affirm", av_c, re.I)
            and not re.search(r"titre|headline|intitul", av_c[-60:], re.I))
# ⑰ (12/09/2026) une page qui n'a PAS PU ETRE LUE (0 octet : reseau, mur, delai) n'est pas une
#    page qui ne porte pas la phrase. nodejs.org/en/download repondait 0 octet, et C2 concluait
#    « cette page NE la porte PAS » sur le vide. Sur une page non lue on ne conclut rien :
#    NON VERIFIABLE, compte a part, exit 3 s'il ne reste que cela.
non_lues = [u for u in urls if u not in non_textuels and not bruts.get(u)
            and not re.search(r"://(?:localhost|127\.0\.0\.1)", u)]      # les adresses locales du projet ne sont pas des pages
print("\nB. CITATIONS ANGLAISES DE 6 MOTS OU PLUS : %d" % len(cits))
ko_b = 0
non_verif = 0
def entre_guillemets(c, u):
    """㉚ la phrase est-elle ENTRE GUILLEMETS sur la page u (“…”, "…", «…», „…“) ? On cherche ses mots, dans l'ordre,
    precedes d'un guillemet ouvrant a moins de trois caracteres. None si la phrase n'y est pas du tout."""
    t_ = textes.get(u, "")
    mots_ = re.findall(r"[A-Za-z0-9]+", c)
    if len(mots_) < 3 or not t_:
        return None
    corps_ = r"[^A-Za-z0-9]+".join(re.escape(w) for w in mots_)
    if not re.search(corps_, t_, re.I):
        return None
    return bool(re.search(r"[“\"«„‘']\s?[^A-Za-z0-9]{0,2}" + corps_, t_, re.I))
a_relire_b = 0
for c in sorted(cits):
    u, how = ou_trouve(c)
    nommes = attrib.get(c, set())
    if os.environ.get("DEBUG"):
        print("   [debug B] %r -> trouvee %s, nommes %s, dit_par %s" % (c[:50], u, sorted(nommes), dit_par.get(c)))
    if u and nommes:
        # ㉓ la citation est trouvee : est-ce sur une page de la source que la note lui prete ?
        trouvees = ou_trouve_toutes(c)
        chez = [t_ for t_ in trouvees if any(hote(t_) == d or hote(t_).endswith("." + d) for d in nommes)]
        if chez:
            u = chez[0]
            # ㉚ presence n'est pas parole : sur la page nommee, la phrase est-elle entre guillemets ?
            g_chez = [entre_guillemets(c, t_) for t_ in chez] if dit_par.get(c) else []
            if os.environ.get("DEBUG"):
                print("   [debug ㉚] %r -> nommes %s, dit_par %s, guillemets %s" % (c[:50], sorted(nommes), dit_par.get(c), g_chez))
            if any(g_chez):
                pass
            elif g_chez and all(g is False for g in g_chez):
                ailleurs = [t_ for t_ in trouvees if t_ not in chez and entre_guillemets(c, t_)]
                if ailleurs:
                    ko_b += 1
                    print("   MAL ATTRIBUEE %s\n             -> prêtée à %s, où elle est dans la voix de l'auteur, SANS guillemets ; elle est entre guillemets sur %s (㉚ reprise nue)"
                          % (c[:76], "/".join(sorted(nommes)), ailleurs[0]))
                    continue
                a_relire_b += 1
                print("   A RELIRE %s\n             -> prêtée à %s : la phrase y est SANS guillemets, dans la voix de l'auteur — qui parle ? (㉚, non bloquant)"
                      % (c[:76], "/".join(sorted(nommes))))
                continue
        else:
            attendues = sum((pages_de(d) for d in nommes), [])
            if any(a_ in non_lues for a_ in attendues):
                non_verif += 1
                print("   NON VERIFIABLE %s\n             -> prêtée à %s, dont une page n'a pas été lue ; trouvée sur %s"
                      % (c[:76], "/".join(sorted(nommes)), trouvees[0]))
            else:
                ko_b += 1
                print("   MAL ATTRIBUEE %s\n             -> prêtée à %s (%d page(s) lue(s), aucune ne la porte) ; elle est sur %s (㉓)"
                      % (c[:76], "/".join(sorted(nommes)), len(attendues), ", ".join(trouvees)))
            continue
    if u:
        print("   OK      %s\n             -> %s (%s)%s" % (c[:76], u, how, " — prêtée à " + "/".join(sorted(nommes)) + ", appariée (㉓)" if nommes else ""))
    elif non_lues or non_textuels:
        non_verif += 1
        print("   NON VERIFIABLE %s\n             -> sur aucune page LUE ; %d page(s) non lue(s), %d PDF non analyse(s)" % (c[:76], len(non_lues), len(non_textuels)))
    else:
        ko_b += 1
        print("   ABSENTE %s\n             -> sur AUCUNE page listee" % c[:76])

# ── B-FR (㉖). Les pages francaises se reconnaissent a leurs mots-outils ; une citation francaise pretee a une
#    page anglaise peut etre une traduction : on ne tranche pas.
def page_fr(u):
    t_ = textes.get(u, "")
    return len(FR.findall(t_)) / max(1, len(t_.split())) >= 0.08
a_relire_fr = 0
hors_page = 0
# ── ㉜ (09/10/2026) UN OUVRAGE EST UNE SOURCE NOMMEE, ET IL N'A PAS DE PAGE.
#    Jusqu'ici source_nommee_fr() ne reconnaissait que des DOMAINES : une citation prêtée à
#    « — Helen Palmer, The Enneagram in Love and Work » tombait donc dans la branche « aucune source
#    nommee » et sortait en « A RELIRE », noyee parmi les consignes d'exercice et les paroles de
#    vignettes. CAS REELS, tous du 09/10/2026, tous sur le parcours Ennéagramme : la leçon n°06 citait
#    QUATRE ouvrages entre guillemets, en français, sans qu'aucun texte ait été ouvert (Riso & Hudson,
#    Naranjo, Palmer, Maitri) et le contrôle n'en signalait qu'UN comme bloquant — le seul à côté
#    duquel un domaine était nommé ; la n°05 et la n°03 en portaient une chacune, non signalées pour
#    la même raison. Un défaut sur six visible, parce que cinq attributions désignaient un livre et
#    non un site.
#    CE QUE LA PASSE FAIT MAINTENANT : elle reconnaît « — Auteur, Titre » comme une SOURCE NOMMEE
#    SANS PAGE, et le dit dans une rubrique à elle, avec le nom de la source. Elle n'est pas bloquante :
#    une citation d'ouvrage n'est pas vérifiable par cet outil, et l'exiger reviendrait à interdire de
#    citer un livre. Ce qui est attendu, c'est une DECLARATION — « reformulation », « non citée »,
#    « non consulté », « d'après », « synthèse » —, convention posée par les quatre corrections du
#    09/10/2026. Déclarée, la citation sort en OK ; non déclarée, elle est listée nommément.
#    PRECISION MESUREE le 09/10/2026 sur les 293 documents du dépôt : 8 détections, toutes réelles
#    (3 ouvrages, 3 articles de revue, 2 sites dont la page n'est pas listée), et 0 sur les quatre
#    leçons corrigées le même jour, contre 5 sur leurs copies d'avant correction. Le filtre qui donne
#    cette précision est le RETRAIT des sources dont un domaine est listé : celles-là relèvent de ㉖.
OUVRAGE_ = re.compile(r"[\u2014\u2013]\s*(?:(?:reformulation\s+)?d['\u2019]apr\u00e8s\s+)?"
                      r"((?:[A-Z\u00c9\u00c8\u00c0\u00c2\u00ce\u00d4\u00db][\w\u00c0-\u00ff'\u2019.\-]*\s*){1,6}"
                      r"(?:&\s*[A-Z\u00c9\u00c8\u00c0][\w\u00c0-\u00ff'\u2019.\-]*\s*){0,3}),\s*\u00ab?\s*"
                      r"((?:[A-Z\u00c9\u00c8\u00c0\u00c2\u00ce\u00d4\u00db][\w\u00c0-\u00ff'\u2019.\-]*"
                      r"(?:\s+(?:of|the|in|and|et|de|du|des|la|le|les)\b)?\s*){2,10})")
DECLARE_ = re.compile(r"(?i)reformulation|non cit[\u00e9e]|non consult|synth[\u00e8e]se|paraphrase"
                      r"|traduction libre|lecture de la le[\u00e7c]on|ne figure|absente")
# les troncons des domaines LISTES : « enneagraminstitute », « lionsroar », « iapp »… Une « source »
# qui les contient est un SITE, pas un ouvrage, et c'est ㉖ qui en repond.
STEMS_ = set()
for _d in doms_res | {sans_www(d_) for d_ in re.findall(r"[\w.-]+\.(?:com|org|net|fr|eu|lu|gov|edu|uk|be|ch|ca|io|se)\b", corps, re.I)}:
    for _p in _d.split("."):
        if len(_p) >= 4 and _p not in ("http", "https", "www"): STEMS_.add(cle_texte(_p))
def source_hors_page(c):
    """(auteur, titre, declaree) si la citation est pretee a une source nommee SANS page listee."""
    i = CIT_SRC.find(c)
    if i < 0: return None
    apres = CIT_SRC[i + len(c):i + len(c) + 240]
    if re.search(r"[\w.-]+\.(?:com|org|net|fr|eu|lu|gov|edu|uk|be|ch|ca|io|se)\b", apres[:140], re.I):
        return None                                  # un domaine est nomme : c'est ㉖ qui tranche
    mo = OUVRAGE_.search(apres)
    if not mo: return None
    aut, tit = mo.group(1).strip(), mo.group(2).strip()
    if len(tit.split()) < 2: return None
    blob = cle_texte(aut + tit)
    if any(st in blob for st in STEMS_): return None  # le « titre » designe un site LISTE : ㉖ aussi
    ctx = CIT_SRC[max(0, i - 220):i + len(c) + 280]
    return (aut, tit, bool(DECLARE_.search(ctx)))
print("\nB-FR. CITATIONS FRANCAISES ENTRE GUILLEMETS (9 lettres ou plus ; sans source nommee, 4 mots ou plus) : %d" % len(cits_fr))
if os.environ.get("DEBUG"):
    for c in sorted(cits_fr): print("   [debug] %r -> nommes %s" % (c[:60], sorted(cits_fr[c])))
cits_jrn -= cits_corps        # un libelle present dans le CORPS reste juge comme tel
a_relire_jrn = 0
for c in sorted(cits_fr):
    nommes = cits_fr[c]
    trouvees = ou_trouve_toutes(c)
    if c in cits_jrn:
        # (03/11/2026) citation du 📝 JOURNAL : verifiee, NON BLOQUANTE (borne 3 ci-dessus)
        if not nommes and len(c.split()) < 4:
            continue                 # meme seuil que dans le corps : un terme n'est pas une citation
        attendues_j = sum((pages_de(d) for d in nommes), [])
        chez_j = [t_ for t_ in trouvees if t_ in attendues_j] if nommes else trouvees
        if chez_j:
            print("   JOURNAL OK %s\n             -> %s — le journal dit vrai sur ce que porte cette page" % (c[:76], chez_j[0]))
        elif nommes and any(a_ in non_lues or a_ in non_textuels or len(textes.get(a_, "")) < 500 for a_ in attendues_j):
            print("   JOURNAL NON VERIFIABLE %s\n             -> prêtée à %s : page non lue, façade ou PDF — à vérifier à la main" % (c[:76], "/".join(sorted(nommes))))
        else:
            a_relire_jrn += 1
            print("   JOURNAL A RELIRE %s\n             -> le journal affirme qu'une page la porte%s, et aucune page lue ne la porte :"
                  "\n                graphie du littéral, ou mesure fausse — NON BLOQUANT (03/11/2026)"
                  % (c[:76], (" (" + "/".join(sorted(nommes)) + ")") if nommes else ""))
        continue
    if not nommes:
        hp = source_hors_page(c)
        if hp and not trouvees:
            aut_, tit_, decl_ = hp
            if decl_:
                print("   OK      %s\n             -> prêtée à %s, %s — source nommée SANS page, et la citation est DÉCLARÉE non littérale (㉜)"
                      % (c[:76], aut_, tit_))
            else:
                hors_page += 1
                print("   SOURCE NOMMÉE SANS PAGE %s\n             -> prêtée à %s, %s — ni page listée ni déclaration : cet outil ne peut pas"
                      "\n                la vérifier. Ouvre la source et cite-la, ou déclare la reformulation (㉜)"
                      % (c[:76], aut_, tit_))
            continue
        if len(c.split()) < 4:
            continue                     # un terme entre guillemets sans source nommee (« saupoudrage ») n'est pas une citation a chercher
        if trouvees:
            print("   OK      %s\n             -> %s (sans source nommée à côté)" % (c[:76], trouvees[0]))
        else:
            a_relire_fr += 1
            print("   A RELIRE %s\n             -> sur aucune page lue, et aucune source nommée à côté : traduction ou reformulation ? (non bloquant)" % c[:76])
        continue
    attendues = sum((pages_de(d) for d in nommes), [])
    chez = [t_ for t_ in trouvees if t_ in attendues]
    if chez:
        print("   OK      %s\n             -> %s — prêtée à %s, appariée (㉖)" % (c[:76], chez[0], "/".join(sorted(nommes))))
    elif any(a_ in non_lues or a_ in non_textuels or len(textes.get(a_, "")) < 500 for a_ in attendues):
        # une FACADE (moins de 500 caracteres utiles : mur, page d'attente, 2xx vide) n'est pas une page lue —
        # ipubli.inserm.fr a rendu 94 caracteres a un passage du harnais le 14/09, 89 984 au suivant
        non_verif += 1
        print("   NON VERIFIABLE %s\n             -> prêtée à %s : page non lue, façade (< 500 car.) ou PDF non analysé — à vérifier à la main%s"
              % (c[:76], "/".join(sorted(nommes)), (" ; trouvée sur " + trouvees[0]) if trouvees else ""))
    elif not any(page_fr(a_) for a_ in attendues):
        a_relire_fr += 1
        print("   A RELIRE %s\n             -> prêtée à %s, page(s) en anglais : traduction possible, non tranché (non bloquant)" % (c[:76], "/".join(sorted(nommes))))
    else:
        ko_b += 1
        print("   ABSENTE DE LA SOURCE NOMMEE %s\n             -> prêtée à %s (%d page(s) française(s) lue(s), aucune ne la porte)%s (㉖)"
              % (c[:76], "/".join(sorted(nommes)), len(attendues), (" ; elle est sur " + trouvees[0]) if trouvees else ""))

# ── B-NOM (㉙, 19/09/2026). Une affirmation sans guillemets pretee a un nom : « selon l'IEFP », « (AMF) »,
#    « d'apres la CNIL », « l'INSEE indique que ». B et B-FR ne cherchent que ce qui est entre guillemets ;
#    placement n°15 pretait a l'IEFP une hierarchie des biais que sa page ne pose pas (« moutonnier » absent),
#    ai-act 18/09 pretait a un article trois chantiers legislatifs qu'il ne nomme pas. Ici, pas de phrase exacte
#    a chercher : on prend les MOTS PLEINS de la phrase (7 lettres ou plus, hors nom de la source et mots
#    de liaison) et on regarde combien la source nommee les porte sur ses pages listees. En dessous d'un tiers,
#    la phrase n'est pas de cette page : bloquant. Entre un tiers et deux tiers : a relire. Une source sans page
#    listee n'est pas jugee ici (c'est A2 / A4).
LIAISON = {"corrige", "courant", "courants", "notamment", "egalement", "cependant", "toutefois", "principaux", "principal", "principale", "suivant", "suivante",
           "suivants", "certains", "certaines", "plusieurs", "toujours", "souvent", "pendant", "comment", "pourquoi",
           "lorsque", "environ", "ensemble", "generalement", "particulierement", "essentiellement", "notamment", "litterature",
           "exemple", "exemples", "c'est-a-dire", "cestadire", "concernant", "seulement", "actuellement", "desormais",
           "aujourdhui", "maintenant", "surtout", "davantage", "vraiment", "reellement", "directement", "immediatement",
           "rapidement", "simplement", "clairement", "necessairement", "precisement", "consulte", "consultee", "consultes",
           "verifie", "verifiee", "verifiees", "verifies", "source", "sources", "secondaire", "primaire", "officiel", "officielle"}
MARQUEUR_NOM = re.compile(
    r"(?:\b(?:selon|d[’']apr[eè]s)\s+(?:l[’']|la\s|le\s|les\s|une?\s|du\s|des\s)?(?:litt[ée]rature\s(?:de\s|sur\s)?[^,;(]{0,60}?\(?)?"
    r"([A-ZÀ-Ý][\wÀ-ÿ.-]{1,}(?:\s+[A-ZÀ-Ý][\wÀ-ÿ-]+){0,3})"
    r"|\(([A-Z][A-Z0-9-]{1,}[a-z]?)\)"
    r"|(?<![\wÀ-ÿ])([A-ZÀ-Ý][\wÀ-ÿ-]{2,}(?:\s+[A-ZÀ-Ý][\wÀ-ÿ-]+){0,2})(?:\s*\([^)]{0,60}\))?\s+(?:a\s+)?(?:indique|pr[ée]cise|rapporte|[ée]crit|souligne|estime|recense|signale|rappelle|explique|affirme|constate|observe|montre|recommande|publi[ée]|alerte|met\s+en\s+garde)\b)")
def mots_pleins(z, nom):
    exclus = set(cle(w) for w in re.findall(r"[\wÀ-ÿ-]+", nom))
    z = re.sub(DOM, " ", z, flags=re.I)                                    # un domaine n'est pas un mot de la phrase
    z = re.sub(re.escape(nom) + r"\s*\([^)]{0,60}\)", nom, z)             # « AMF (Autorité des marchés financiers) » : le developpe n'est pas un mot a chercher
    out = []
    for w in re.findall(r"[A-Za-zÀ-ÿ][\wÀ-ÿ-]{6,}", z):
        k = cle(w)
        if len(k) >= 7 and k not in LIAISON and k not in exclus and k not in out:
            out.append(k)
    return out
ko_nom = 0
a_relire_nom = 0
phrases_nom = []
# B-NOM lit le corps PRIVE de ses marqueurs : une phrase decoupee a l'interieur d'un marqueur
# ne contient pas forcement « [Corrigé le », et le filtre ci-dessous la laissait passer (26/09/2026).
for ph in re.split(r"(?<=[.!?])\s+|\n+", corps_hm):
    ph = ph.strip()
    if len(ph) < 40 or "«" in ph or "\"" in ph or "[Corrigé le" in ph or "Journal des corrections" in ph:
        continue
    for m_ in MARQUEUR_NOM.finditer(ph):
        nom_ = m_.group(1) or m_.group(2) or m_.group(3)
        if not nom_ or len(cle(nom_)) < 3 or cle(nom_.split()[0]) in VIDES or cle(nom_) in LIAISON:
            continue
        # « American Psychiatric Association (APA) », « CIM-10 (OMS) » : la parenthese developpe ou situe le NOM qui
        # la precede, elle n'attribue pas la phrase. Une attribution suit un mot ordinaire : « des épargnants (IEFP) ».
        if m_.group(2) and re.search(r"(?:[A-ZÀ-Ý][\wÀ-ÿ-]*|\d[\w-]*)\s*$", ph[:m_.start()]):
            continue
        if re.match(r"(?:Source|Sources|Lien|Page|Voir|Note|Figure|Tableau|Exercice|Situation|Scénario|Leçon|Corrigé)\b", nom_):
            continue
        attendues = [u for u in urls if apparie(nom_, hote(u)) and not re.search(r"://(?:localhost|127\.0\.0\.1)", u)]
        if not attendues:
            continue
        mots = mots_pleins(ph, nom_)
        if len(mots) < 4:
            continue
        phrases_nom.append((ph, nom_, attendues, mots))
        break                                     # une phrase, une attribution : la premiere
if ecartes_marqueur or SPANS:
    print("   (%d marqueur(s) de correction, %d citation(s) écartée(s) : une formulation citée pour\n          mémoire dans un « [Corrigé le … ] » n'est pas une attribution — elle n'a pas été cherchée)"
          % (len(SPANS), ecartes_marqueur))
print("\nB-NOM. AFFIRMATIONS SANS GUILLEMETS PRETEES A UNE SOURCE NOMMEE (« selon X », « (X) », « X indique ») : %d" % len(phrases_nom))
for ph, nom_, attendues, mots in phrases_nom:
    lues = [u for u in attendues if u not in non_lues and u not in non_textuels and len(textes.get(u, "")) >= 500]
    if not lues:
        non_verif += 1
        print("   NON VERIFIABLE %s\n             -> prêtée à %s : page(s) non lue(s), façade ou PDF" % (ph[:76], nom_))
        continue
    corpus_ = " ".join(pages[u] for u in lues)
    absents = [k for k in mots if k not in corpus_]
    part = 1 - len(absents) / len(mots)
    if part < 0.66 and not any(page_fr(u) for u in lues):
        # une phrase francaise pretee a une page ANGLAISE (Lotsawa House, Tricycle — dzogchen n°16) : ses mots
        # n'y sont pas parce que la page est dans une autre langue, pas parce qu'elle ne le dit pas. A relire.
        a_relire_nom += 1
        print("   A RELIRE %s\n             -> prêtée à %s : page(s) en anglais, %d mots pleins sur %d — traduction, non tranché (non bloquant)"
              % (ph[:76], nom_, len(mots) - len(absents), len(mots)))
        continue
    if part >= 0.66:
        print("   OK      %s\n             -> %s : %d mots pleins sur %d sur ses pages (%s)" % (ph[:76], nom_, len(mots) - len(absents), len(mots), lues[0]))
    elif part >= 0.34 or len(mots) < 6:
        # sous six mots pleins, la phrase est trop courte pour trancher (« TER < 0,5 % typique des ETF selon l'AMF » :
        # quatre mots, tous du redacteur — le chiffre, lui, releve de D) : a relire, jamais bloquant
        a_relire_nom += 1
        print("   A RELIRE %s\n             -> prêtée à %s : %d mots pleins sur %d sur ses pages — absents : %s (non bloquant)"
              % (ph[:76], nom_, len(mots) - len(absents), len(mots), ", ".join(absents)))
    else:
        ko_nom += 1
        print("   PAS SUR LA SOURCE NOMMEE %s\n             -> prêtée à %s : %d mots pleins sur %d seulement — absents : %s (㉙)"
              % (ph[:76], nom_, len(mots) - len(absents), len(mots), ", ".join(absents)))
if not phrases_nom:
    print("      (aucune)")

# ── C. numeros de version
#    un numero releve a npm show est legitime et ne vient PAS de la doc :
#    on le classe NPM au lieu de le signaler.
#    ⚠️ NON BLOQUANTE, et c'est voulu : trouver un numero quelque part parmi les
#    pages citees ne prouve NI que la lecon l'y a pris, NI qu'il s'agit du meme
#    paquet. Mesure du 11/09/2026 : « 7.0.2 » (TypeScript) et « 26.2.0 »
#    (@types/node) sont « trouves » dans la charge de nodejs.org/previous-releases,
#    qui liste des centaines de versions de Node. C est un INVENTAIRE ; c'est C2,
#    la proximite, qui juge. Une mesure locale (npm show, node -v) est legitime.
LOCAL = re.compile(r"npm\s+(show|view|list|ls|install)|package\.json|node_modules"
                   r"|node\s+-v|node\s+--version", re.I)
NPM = LOCAL
SECTION = re.compile(r"(section|RFC|§|chapitre|art\.|annexe)\s*[\d.]*$", re.I)
vers = {}
for m in re.finditer(r"\bv?(\d+\.\d+\.\d+)\b", avant_res):
    if SECTION.search(avant_res[max(0, m.start() - 40): m.start()]):
        continue        # « RFC 3986 section 5.2.4 » n'est pas un numero de version
    ctx = avant_res[max(0, m.start() - 260): m.end() + 260]
    vers.setdefault(m.group(1), LOCAL.search(ctx) is not None)
    if LOCAL.search(ctx):
        vers[m.group(1)] = True
print("\nC. INVENTAIRE DES NUMEROS DE VERSION (non bloquant) : %d" % len(vers))
for v in sorted(vers):
    u, how = ou_trouve_nombre(v)
    if u:
        print("   presente  %-12s -> %s (%s)" % (v, u, how))
    elif vers[v]:
        print("   locale    %-12s -> mesure locale annoncee (npm show / node -v) : "
              "legitime, ne vient pas de la doc" % v)
    else:
        print("   A RELIRE  %-12s -> sur aucune page citee et aucune mesure locale "
              "annoncee : dis d'ou il vient" % v)
ko_c = 0

# ── C2. version ACCOLEE a un domaine : la page de ce domaine doit la porter
#    C'est la forme exacte du defaut du 28/08 : « Vite v8.2.2 — verifiee sur
#    vite.dev/guide/ » et le libelle « vite.dev/guide/ — Getting Started (v8.2.2) ».
#    On travaille LIGNE PAR LIGNE (extract_docx met un paragraphe par ligne) et on
#    inclut la section Ressources, dont les libelles sont des affirmations.
#    ⚠️ PROXIMITE de 80 caracteres, PAS « meme ligne » : extract_docx met un
#    paragraphe entier sur une ligne, et un paragraphe de la lecon 05 contient
#    « React 19.2.8 » (test local) ET « react.dev » (citation) sans rapport entre
#    eux — le critere « meme ligne » produisait un faux positif (11/09/2026).
PROX = 80
print("\nC2. VERSIONS ACCOLEES A UN DOMAINE (a moins de %d caracteres) :" % PROX)
ko_c2 = 0
vus = set()
mentions = [(m.start(), m.end(), m.group(1), m.group(2).rstrip("./,;:)"))
            for m in re.finditer(r"(" + DOM + r")((?:/[A-Za-z0-9._~:/#@!$&*+,;=%-]*)?)",
                                 corps)]
for mv in re.finditer(r"\bv?(\d+\.\d+\.\d+)\b", corps):
    v = mv.group(1)
    if SECTION.search(corps[max(0, mv.start() - 40): mv.start()]):
        continue
    # ⚠️ SEULE la mention de domaine la PLUS PROCHE est testee. Tester toutes celles
    #    de la fenetre produisait un faux positif : dans la section Ressources, un
    #    « (v8.2.2) » collé a vite.dev/guide/ se retrouvait aussi impute au
    #    « react.dev » du libelle suivant (11/09/2026).
    proches = [(min(abs(mv.start() - e), abs(s - mv.end())), s, e, d, c)
               for (s, e, d, c) in mentions
               if abs(mv.start() - e) <= PROX or abs(s - mv.end()) <= PROX]
    if not proches:
        continue
    _, s, e, dom, chemin = min(proches)
    zone = corps[max(0, min(s, mv.start()) - 20): max(e, mv.end()) + 20]
    if LOCAL.search(zone):
        continue
    cibles = [u for u in urls
              if dom + chemin.rstrip("/") in re.sub(r"^https?://", "", u)]
    if not cibles or (dom, chemin, v) in vus:
        continue
    vus.add((dom, chemin, v))
    if all(not bruts.get(u) for u in cibles):
        non_verif += 1          # ⑰ : toutes les pages de ce domaine sont restees vides
        print("   NON VERIFIABLE %-10s pres de %-38s -> page(s) non lue(s) (0 octet) : on ne conclut rien" % (v, dom + chemin))
        continue
#    ⚠️ CORRIGE LE 06/12/2026 — LES TROIS BORNES DE DROITE DE C2 REFUSAIENT UNE PONCTUATION
#    DE FIN DE PHRASE, ET LA CONSEQUENCE N'EST PAS CELLE QUE J'AVAIS CONSIGNEE LE MATIN.
#    « (?![\d.,]) » et « (?![\d.]) » interdisent tout point apres le numero : une page qui
#    ecrit « la version courante est 8.2.2. » — point de phrase — ne se voyait PAS porter le
#    8.2.2 qu'elle porte, et le controle imprimait « cette page NE la porte PAS ».
#    🔴 ko_c2 ENTRE DANS « pb » (ligne ~1702) : c'est donc un FAUX REFUS BLOQUANT, qui coupe
#    tout push touchant le document — pas un faux negatif. Le matin j'ai ecrit que « la meme
#    detente y rend l'ACQUITTEMENT plus facile, direction du faux negatif » : le MECANISME
#    etait juste (plus de correspondances = plus d'acquittements) et la CONSEQUENCE fausse,
#    parce que je n'avais pas verifie que c'est l'ECHEC de la recherche qui bloque. Et
#    l'acquittement ajoute est VRAI : la page porte bien le numero qu'on lui attribue.
#    ⛔ UNE SEULE CONSTANTE, FIN_VERSION, AUX TROIS SITES, PARCE QUE LES TROIS APPARIENT UN
#    NUMERO DE VERSION : une version ne s'ecrit jamais avec une virgule decimale ni un
#    separateur de milliers, donc FIN_NOMBRE (qui refuse « ,chiffre ») serait un
#    DURCISSEMENT inutile ici, et DEBUT_GROUPE / FIN_GROUPE y seraient un contresens —
#    « 8.2.2,8.2.3 » est une LISTE, et le 8.2.2 y est bien la version. Chaque site recoit
#    l'affaiblissement minimal de SA classe (regle du matin, appliquee a l'autre passe).
#    📊 AFFAIBLISSEMENT STRICT AUX TROIS, prouve sur 633 appariements : 0 cas
#    « ancienne trouve, neuve non », 26 + 11 + 26 cas gagnes. La seule transition possible
#    est INTERDIT → OK/DERIVE, jamais l'inverse — aucun faux refus ne peut naitre d'ici.
#    📊 ET L'EFFET SUR LE CORPUS EST NUL, IL FAUT LE DIRE : sur les 355 documents, SEULS 4
#    exposent C2 (les lecons appli-ia 01, 04, 09 et 12) pour 8 lignes — 6 « OK la page la
#    porte » et 2 « DERIVE declaree », ko_c2 = 0 avant comme apres. Le correctif est donc
#    PUREMENT PREVENTIF, et les 6 OK prouvent que la mesure a du POUVOIR (le motif trouve
#    reellement). Garde : non_regression/passe_c2_fin_phrase.py.
    motif = re.compile(r"(?<![\d.,])" + re.escape(v) + FIN_VERSION)
    motif_v = re.compile(r"(?<![\d.])v" + re.escape(v) + FIN_VERSION)
    porte = [u for u in cibles
             if motif.search(textes[u]) or motif.search(bruts[u])
             or motif_v.search(bruts[u])]
    if porte:
        print("   OK         %-10s pres de %-38s -> la page la porte" % (v, dom + chemin))
    else:
        # ⚠️ UN SEUL ACQUITTEMENT POSSIBLE, ET IL EST EXIGEANT : la DERIVE DOCUMENTEE.
        #    La zone doit porter un marqueur de REVERIFICATION *et* un autre numero que
        #    la page, elle, porte reellement. Les deux conditions ensemble.
        #    ⚠️ N'ACQUITTE JAMAIS SUR LA SEULE PRESENCE D'UNE DATE : une premiere version
        #    le faisait, et requalifiait en note benigne le defaut meme qui a motive la
        #    regle 19 — la ligne fautive de la lecon 05 etait datee du 28/08/2026, et
        #    vite.dev/guide/ n'a JAMAIS porte le 8.2.2 qu'on lui pretait (11/09/2026).
        #    Un test qu'on ne peut pas ramener au vert finit ignore ; un test qui se laisse
        #    acquitter par une date ne sert a rien. La derive documentee tient les deux.
        large = corps[max(0, mv.start() - 400): mv.end() + 400]
        releve = re.search(r"rev[ée]rifi[ée]e?s?\s+le|remesur[ée]e?s?\s+le"
                           r"|affiche d[ée]sormais|ne (?:l[ae] |y )?(?:figure|porte) plus",
                           large, re.I)
        # ⚠️ SECOND ACQUITTEMENT, AJOUTE LE 25/09/2026 — LA DERIVE DECLAREE.
        #    Le premier acquittement (ci-dessous, `neuf`) exige que le numero de
        #    REMPLACEMENT annonce par la lecon soit encore celui de la page. Il PERIME :
        #    la lecon appli-ia n°04 ecrit, depuis le 11/09/2026, « REVERIFIEE LE
        #    11/09/2026 : la page affiche desormais v26.8.2 et le v26.7.0 n'y figure
        #    plus » — impeccable — mais nodejs.org/api/fs.html publie la doc de la
        #    version COURANTE : mesure le 25/09/2026, la page porte 26.10.0 et plus
        #    aucune trace de 26.8.2. L'acquittement est tombe, et le controle a
        #    re-accuse pendant deux semaines une ligne qui disait deja la verite.
        #    Un test qu'on ne peut pas ramener au vert finit ignore : c'est ecrit
        #    six lignes plus bas, et c'est arrive au test lui-meme.
        #    Le discriminant qui ne perime pas : la lecon DECLARE que la page ne le
        #    porte plus — ce que le controle vient precisement de mesurer, donc les
        #    deux sont D'ACCORD — ET elle porte DEUX dates distinctes, celle du releve
        #    et celle de la reverification. Le defaut du 28/08/2026 qui a motive la
        #    regle n'a ni l'un ni l'autre : « Vite v8.2.2 — verifiee sur vite.dev/guide/
        #    le 28/08/2026 » affirme que la page LA PORTE, a une seule date, et
        #    vite.dev/guide/ ne l'a jamais portee. Une date seule n'acquitte toujours pas.
        absence = re.search(r"n[’']?(?:y |e l[ae] |e )?(?:figure|porte|apparai[ts]|est)\s+plus"
                            r"|en a disparu|a disparu de|ne s[’']y trouve plus",
                            large, re.I)
        dates = set(re.findall(r"\d{2}/\d{2}/\d{4}", large))
        neuf = None
        if releve:
            # on lit d'abord APRES le marqueur : « affiche desormais v26.8.2 ». Sans cela
            #    le premier numero de la fenetre est retenu, et le message vert annonce un
            #    numero sans rapport (mesure du 11/09/2026 : 24.0.0 au lieu de 26.8.2).
            # ⚠️ APRES LE MARQUEUR, ET NULLE PART AILLEURS (resserre le 25/09/2026).
            #    Le repli « + re.findall(..., large) » cherchait dans TOUTE la fenetre de
            #    800 caracteres : sur la lecon appli-ia n°04, il acquittait la ligne
            #    url.html en annoncant « la page porte maintenant 24.0.0 » — un numero pris
            #    dans une phrase VOISINE et sans rapport (l'historique de depreciation
            #    d'url.parse(), « RÉVOCATION … v24.0.0 »), que nodejs.org/api/url.html
            #    porte effectivement dans son tableau History. La ligne etait juste, mais
            #    acquittee pour une raison fausse — et n'importe quelle ligne fautive
            #    voisine d'un numero que la page porte l'etait aussi. C'est un FAUX NEGATIF,
            #    plus grave que le faux positif corrige le meme jour : le numero de
            #    remplacement doit etre celui que la lecon ANNONCE, donc apres son marqueur.
            candidats = re.findall(r"\bv?(\d+\.\d+\.\d+)\b", large[releve.end():])
            for autre in candidats:
                if autre == v:
                    continue
                mo = re.compile(r"(?<![\d.,])" + re.escape(autre) + FIN_VERSION)
                if any(mo.search(textes[u]) or mo.search(bruts[u]) for u in cibles):
                    neuf = autre
                    break
        if neuf:
            print("   DERIVE     %-10s pres de %-38s -> la page porte maintenant %s, et la "
                  "lecon le DIT : derive documentee, pas defaut" % (v, dom + chemin, neuf))
        elif releve and absence and len(dates) >= 2:
            print("   DERIVE     %-10s pres de %-38s -> la lecon DECLARE que la page ne la "
                  "porte plus, la mesure le confirme, et deux dates l'attestent (%s) : "
                  "derive declaree, pas defaut" % (v, dom + chemin, ", ".join(sorted(dates))))
        else:
            ko_c2 += 1
            date = re.search(r"\d{2}/\d{2}/\d{4}", zone)
            print("   INTERDIT   %-10s pres de %-38s -> cette page NE la porte PAS%s"
                  % (v, dom + chemin,
                     "  [releve date du %s : verifie si la page le portait alors, "
                     "ou jamais]" % date.group(0) if date else ""))
            print("              contexte : %s" % re.sub(r"\s+", " ", zone).strip()[:120])
if not vus:
    print("   (aucune version a proximite d'un domaine cite)")

# ── D. valeurs chiffrees presentees comme venant d'une source
# ⚠️ AJOUTE LE 11/10/2026 — LA PASSE D LIT LE CORPS PRIVE DE SES MARQUEURS, comme B et B-FR.
#    B et B-FR partagent la meme boucle et ecartent les marqueurs depuis le 26/09/2026 (le
#    « continue » de dans_marqueur() tombe AVANT la branche anglaise) ; la passe D, elle, lisait
#    « avant_res », marqueurs compris. Consequence mesuree le 11/10/2026 sur la veille iMac que je
#    venais de corriger : 7 reserves en passe D, dont QUATRE venaient de mes propres marqueurs —
#    « 1 349 » et « 1 699,95 », chiffres cites POUR MEMOIRE comme libelles d'origine, et « 33 081 »
#    et « 500 559 », mesures que j'avais faites moi-meme et ecrites dans la trace. Corriger un
#    document AUGMENTAIT donc mecaniquement ses reserves D, en proportion du soin mis a conserver
#    les libelles d'origine — le contraire de ce qu'on veut encourager. Meme piege que le 26/09,
#    ou corriger la lecon placement-financier n°03 la faisait passer de 1 a 3 BLOQUANTS en passe B.
#    corps_hm est le corps avec les marqueurs remplaces par des blancs DE MEME LONGUEUR : les
#    indices restent alignes, donc la coupe a « res » (debut des Ressources), calculee sur corps,
#    reste valide.
# avant_res_hm est calculé plus haut, avec avant_res (25/10/2026).
ATTRIB = re.compile(r"(" + DOM + r")|\b(v[ée]rifi[ée]e?s?|selon|d'apr[eè]s|la doc|"
                    r"documentation|source|annonce|indique|pr[ée]cise)\b", re.I)
IGNORE = re.compile(r"^(19|20)\d\d$")          # annees
# ㊲ (16/10/2026) L'INSTRUMENTATION D'UN DOCUMENT N'EST PAS SON CONTENU.
#    Incidents mesures : la veille ai-act du 16/10/2026 rend DEUX reserves D, et les deux sont
#    l'instrumentation de la note — « 403 », tire de « ⛔ consilium.europa.eu/... — HTTP 403 »,
#    soit UN CODE DE STATUT HTTP lu comme une valeur chiffree attribuee ; et « 26 012 », le
#    compte de caracteres que la note annonce pour une de ses pages. La veille, la lecon
#    astrologie-karmique n°11 rendait SIX reserves, toutes des comptes de caracteres : 26 sur
#    les onze lecons du parcours, AUCUNE n'etant un defaut, et le rythme s'accelerait (0 a 1
#    par lecon jusqu'a la n°08, puis 7, 8 et 6) depuis le durcissement de l'etape 5 bis.
#    ⚠️ UNE PAGE NE PUBLIE JAMAIS SON PROPRE NOMBRE DE CARACTERES, ni son code de statut : ces
#    valeurs sont absentes des pages PAR CONSTRUCTION, et la passe les rangeait en
#    « A VERIFIER ... absente des pages citees ». Pire, la mesure RETOURNE le reproche : les six
#    comptes annonces par astrologie n°11 etaient justes a TROIS caracteres sur 28 469.
#    Meme remede que le 11/10 pour les marqueurs : on ecarte, et on DIT ce qu'on a ecarte.
#    BORNES, etroites et mesurees : le nombre doit etre collé a « HTTP », a « curl », ou suivi
#    de « caracteres »/« car. » — et il n'est ecarte que s'il ne figure NULLE PART AILLEURS
#    hors d'une telle annotation, exactement comme l'exemption des marqueurs. Un nombre qui
#    est a la fois une taille annoncee ET une valeur du propos reste donc verifie.
INSTRU = re.compile(r"HTTP\s*0*\d{3}\b"
                    r"|\bcurl\s+\d{1,3}\b"
                    r"|\b\d{1,3}(?:[ \u00a0\u202f]\d{3})*(?:[,.]\d+)?\s*(?:caract[eè]res?|car\.)",
                    re.I)
def instrumentation_seule(n, texte):
    """Vrai si toutes les occurrences de n sont dans une annotation d'instrumentation."""
    vu = hors = 0
    for mm in re.finditer(r"(?<![0-9])" + re.escape(n) + r"(?![0-9])", texte):
        vu += 1
        a_, b_ = max(0, mm.start() - 22), mm.end() + 20
        if not INSTRU.search(texte[a_:b_]):
            hors += 1
    return vu > 0 and hors == 0
ecartes_instru = []
# le motif est NOMME : la boucle principale et celle qui compte les valeurs ecartees doivent
# extraire exactement la meme chose, sinon le decompte de l'exemption mentirait (11/10/2026).
MOTIF_D = r"\b\d{1,3}(?:[   ]\d{3})+(?:[,.]\d+)?\b|\b\d+[,.]\d+\b|\b\d{3,6}\b"
chiffres = {}
for phrase in re.split(r"(?<=[.!?:])\s+|\n", avant_res_hm):
    if not ATTRIB.search(phrase):
        continue
    if re.search(r"\bv?\d+\.\d+\.\d+\b", phrase):
        phrase = re.sub(r"\bv?\d+\.\d+\.\d+\b", " ", phrase)   # deja traite en C
    # ⚠️ CORRIGE LE 10/10/2026 — DEUX AJOUTS A CETTE LIGNE.
    #    (a) « (?:[,.]\d+)? » : sans lui le controle TRONQUAIT le nombre qu'il allait chercher.
    #        « 16 060,24 € » donnait le candidat « 16 060 », que la recherche bornee ne retrouvait plus
    #        sur la page, puisque « 16 060 » y est suivi d'une virgule et d'un 24 — et « (?:[.,]0+)? »
    #        n'absorbe que des zeros, volontairement (« 1 300,99 » n'est pas « 1 300 »). La passe
    #        signalait donc comme absente SA PROPRE TRONCATURE. Cas reel : lecon placement-financier
    #        n°18 corrigee le 10/10/2026, qui reprend litteralement « 38 400 € x 45 % x (158 / 170)
    #        = 16 060,24 € » de service-public.fr — avec le seul correctif du separateur, « 38 400 »
    #        redevenait OK et « 16 060 » restait A VERIFIER.
    #    (b) « \u202f » : l'espace fine insecable etait absente de CETTE classe alors qu'elle est
    #        presente dans celle de ou_trouve_nombre() — un nombre ecrit avec elle n'etait meme pas
    #        extrait, donc jamais verifie.
    for m in re.finditer(MOTIF_D, phrase):
        n = m.group(0)
        if IGNORE.match(n):                     continue
        if n in ("3000", "5173", "1024", "1000"):  continue   # ports et conversions du projet
        if instrumentation_seule(n, avant_res_hm):            # ㊲ instrumentation, pas contenu
            if n not in ecartes_instru: ecartes_instru.append(n)
            continue
        chiffres.setdefault(n, phrase.strip()[:110])
# les valeurs qui n'apparaissent QUE dans un marqueur : comptees, pour que l'exemption se voie
chiffres_marq = {}
for phrase in re.split(r"(?<=[.!?:])\s+|\n", avant_res):
    if not ATTRIB.search(phrase):
        continue
    for m in re.finditer(MOTIF_D, phrase):
        n = m.group(0)
        if IGNORE.match(n) or n in ("3000", "5173", "1024", "1000"):
            continue
        # ⚠️ 16/10/2026 — SANS CE GARDE, ㊲ MENTIRAIT SUR ㉝ : cette boucle compte comme
        #    « exemption de marqueur » tout nombre present dans avant_res et absent de
        #    chiffres. Depuis ㊲, un nombre peut en etre absent parce qu'il est de
        #    l'instrumentation — il serait alors attribue au marqueur, et le temoin de la
        #    passe D porte une EXIGENCE DE LIGNE sur ce decompte. Les deux exemptions se
        #    comptent donc separement.
        if n not in chiffres and n not in ecartes_instru:
            chiffres_marq.setdefault(n, phrase.strip()[:90])
print("\nD. VALEURS CHIFFREES EN CONTEXTE D'ATTRIBUTION : %d" % len(chiffres))
if ecartes_instru:
    print("   (%d valeur(s) ecartee(s) : INSTRUMENTATION de la note, pas son contenu — code de\n"
          "          statut HTTP, code de sortie curl ou compte de caracteres annonce. Une page ne\n"
          "          publie ni son code ni sa taille : ces valeurs sont absentes PAR CONSTRUCTION\n"
          "          des pages citees (㊲, 16/10/2026) : %s)"
          % (len(ecartes_instru), ", ".join(sorted(ecartes_instru))))
if chiffres_marq:
    print("   (%d valeur(s) ecartee(s) : elles ne figurent que dans un marqueur de correction —\n          un chiffre cite POUR MEMOIRE comme libelle d'origine n'est pas une affirmation : %s)"
          % (len(chiffres_marq), ", ".join(sorted(chiffres_marq))))
ko_d = 0
for n in sorted(chiffres, key=lambda s: (len(s), s)):
    u, how = ou_trouve_nombre(n)
    if u:
        print("   OK      %-10s -> %s (%s)" % (n, u, how))
    else:
        ko_d += 1
        print("   A VERIFIER %-7s -> absente des pages citees | %s" % (n, chiffres[n]))

inertes = []
if not cits:    inertes.append("B (aucune citation anglaise de 6 mots ou plus)")
if not cits_fr: inertes.append("B-FR (aucune citation française de 9 lettres ou plus)")
if journal and not cits_jrn: inertes.append("B-FR sur le JOURNAL (aucune affirmation de portage au présent)")
if not phrases_nom: inertes.append("B-NOM (aucune affirmation prêtée à un nom sans guillemets)")
if not vers:    inertes.append("C (aucun numero de version)")
if not vus:     inertes.append("C2 (aucune version pres d'un domaine cite)")
if not chiffres: inertes.append("D (aucune valeur chiffree en contexte d'attribution)")
if non_textuels:
    print("\n>>> RESSOURCES NON ANALYSABLES (PDF) : %d — %s"
          % (len(non_textuels), "; ".join(non_textuels)))
    print(">>> Aucune citation ne peut etre confirmee sur ces pages par ce test.")
print("\n>>> PASSES INERTES SUR CE DOCUMENT : %s"
      % ("; ".join(inertes) if inertes else "aucune — les quatre ont mordu"))
print(">>> Une passe inerte n'est PAS une passe reussie : elle n'a rien cherche.")
if non_lues:
    print(">>> PAGES NON LUES (0 octet) : %d — %s" % (len(non_lues), "; ".join(non_lues)))
    print(">>> Rien n'a pu etre verifie sur elles : relance plus tard, ou verifie a la main.")
pb = len(orphelines) + len(sites_non_listes) + len(sans_adresse) + len(mal_formes) + len(src_sans_adresse) + len(sans_cible) + len(liens_morts) + ko_b + ko_nom + ko_c2
print("\nVERDICT : %d probleme(s) bloquant(s) (A + A2 + A3 + A4 + A5 + A6 + B + B-FR + B-NOM + C2)%s%s%s%s%s%s"
      % (pb, " — et %d verification(s) IMPOSSIBLE(S), pages non lues ou PDF" % non_verif if non_verif else "",
         " — et %d citation(s) francaise(s) A RELIRE (non bloquant)" % a_relire_fr if a_relire_fr else "",
         " — et %d attribution(s) sans guillemets A RELIRE (non bloquant)" % a_relire_nom if a_relire_nom else "",
         " — et %d citation(s) reprise(s) nue(s) A RELIRE (㉚, non bloquant)" % a_relire_b if a_relire_b else "",
         " — et %d citation(s) prêtée(s) à une SOURCE NOMMÉE SANS PAGE, non déclarée(s) (㉜, non bloquant)" % hors_page if hors_page else "",
         " — et %d citation(s) du JOURNAL A RELIRE (non bloquant)" % a_relire_jrn if a_relire_jrn else ""))
print("          B-FR a lu le corps ET le journal : %d citation(s) du journal retenue(s), %d span(s) du journal écarté(s) faute d'affirmation de portage"
      % (len(cits_jrn), ecartes_jrn))
print("          %d valeur(s) chiffree(s) a relire en D — a la main, D n'est pas bloquant"
      % ko_d)
sys.exit(1 if pb else (3 if non_verif else 0))
