#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""aspirer.py — aspire une page vers le DISQUE et ne rend qu'un compte-rendu de trois lignes.

POURQUOI (15/10/2026). Les contrôles du dépôt aspirent 394 hôtes sans qu'une seule page
n'entre dans le contexte de Claude : ils ne rendent que des verdicts. Mais quand Claude
vérifie une citation « mot pour mot » à la main, il réouvre la page et son texte entre,
lui, dans le contexte — 600 000 à 900 000 caractères pour une fiche du Minor Planet
Center, 744 580 octets pour growingself.com. Mesure : une seule de ces pages vaut plus de
tokens que tout le reste d'une session.

Et ce n'est pas seulement cher, c'est MOINS FIABLE : les quatre quasi-fausses accusations
du 13 et 14/10/2026 — « left prefrontal » contre « left side of the prefrontal cortex »,
« neuf facteurs » contre « moins de 9 facteurs », « Acceptation » contre « outil
d'acceptation », « identify their type » contre « able to accurately predict » — viennent
toutes d'une lecture humaine d'un dump. Un appariement exact ne rate pas une casse.

Usage :  aspirer.py <url> [<url>…] [--dossier D] [--frais]
Rend, par page : code HTTP, code de sortie curl, octets bruts, caractères utiles, et les
deux chemins (texte aplati, brut). Le texte se cherche ensuite avec chercher.py.

La logique réseau est celle de controle_attributions.py, volontairement à l'identique :
même UA, trois essais (0 s, 5 s, 15 s), hors 2xx = page NON LUE (⑰, ㉑), plancher de
façade à 3 000 caractères utiles, PDF non analysé.
"""
import hashlib, html, os, re, subprocess, sys, time, unicodedata
# ⚠️ 28/11/2026 — SANS CETTE LIGNE, `python3 -I` SONDE SANS FAISCEAU, EN SILENCE.
#    `-I` implique `-P` : le dossier du script quitte sys.path, `import ca_bundle` lève
#    ModuleNotFoundError, l'except ci-dessous l'avale, et curl part SANS --cacert — donc
#    un `curl 60` sur une page qui répond 200, c'est-à-dire un FAUX verdict TLS, et une
#    source valide écartée en silence (le défaut du 18/10, par une autre porte).
#    Mesuré avant correctif : CA = [] sous -I, CA = ['--cacert', …] sans.
#    Forme reprise de balayer_adresses.py:91 — pas une seconde.
#    ⛔ L'insert en position 0 crée un risque de masquage d'un module standard : mesuré
#    NUL aujourd'hui (24 .py de outils/scripts/ contre 232 modules standard, 0 collision),
#    et c'est la borne ④ de non_regression/isolation_import.py qui garde que cela le reste.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import ca_bundle
    CA = ca_bundle.args_curl()      # ⚠️ 18/10/2026, voir ca/README.md : chaîne complète, rien n'est désactivé
except Exception as _e:
    # ⛔ ET LE REPLI SE DIT, PARCE QU'IL ÉTAIT INDISCERNABLE D'UN ÉTAT CASSÉ.
    #    `args_curl()` NE LÈVE PAS : `chemin()` rattrape OSError et rend None, d'où [] —
    #    mesuré le 28/11 en masquant brew ET ca/. Cet except n'attrape donc QUE l'import,
    #    c'est-à-dire un ca_bundle absent du disque ou un sys.path perdu. Muet, il rendait
    #    ces deux états indiscernables du repli légitime : un garde satisfait par un état
    #    cassé, le défaut qui revient le plus souvent ici.
    print("⚠️ aspirer.py : ca_bundle non importé (%s) — sondes SANS faisceau de certificats"
          % type(_e).__name__, file=sys.stderr)
    CA = []

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
      " (KHTML, like Gecko) Chrome/126 Safari/537.36")

# 🔴 31/12/2026 — UN CORPS QUI N'EST PAS DU TEXTE NE SE COMPTE PAS EN CARACTÈRES.
#    Mesuré sur journal-officiel.gouv.fr : le serveur a renvoyé du gzip alors que curl
#    ne negociait rien, le decode "replace" ci-dessous a DÉTRUIT l'octet magique
#    (1f ef bf bd au lieu de 1f 8b, irrécupérable : BadGzipFile, zlib error), et la page
#    a été annoncée « 40273 car. utiles » — AU-DESSUS du plancher de 3000 — alors que
#    17 640 de ces caractères étaient des caractères de remplacement. Le plancher, dont
#    tout le rôle est de séparer « page lue » de « page NON lue », rendait le verdict
#    INVERSE : avec --compressed la même page rend 1154 caractères utiles, donc SOUS le
#    plancher, donc correctement signalée comme un mur.
#    ⛔ DÉTECTION POSITIVE sur l'octet magique, jamais par densité : 0 des 32 pages
#    aspirées présentes sur le disque ne commence par l'un d'eux (la seule qui matchait
#    est le corps mangé lui-même), donc zéro faux positif mesuré.
#    ⛔ On écrit les octets BRUTS — décompressables à la main — et AUCUN .txt : rien ne
#    peut ainsi être apparié contre une lecture qui n'a pas eu lieu.
#    ⚠️ RÉSIDU DIT : brotli n'a PAS d'octet magique, donc un corps `br` non négocié
#    échapperait à cette table ; c'est le compte de caractères de remplacement imprimé
#    plus bas qui le rend visible, sans bloquer — un Latin-1 servi en UTF-8 en porte
#    légitimement quelques-uns, et aucune mesure du dépôt ne borne cette densité.
MAGIES = ((b"\x1f\x8b", "gzip"), (b"BZh", "bzip2"), (b"\x28\xb5\x2f\xfd", "zstd"),
      (b"\x78\x9c", "zlib"), (b"\x78\xda", "zlib"), (b"PK\x03\x04", "zip"))


def compresse(brut):
    """Rend le nom de l'encodage si le corps n'est PAS du texte, sinon "".
    ⛔ UNE SEULE implémentation pour tout le dépôt : les quatre autres sondeurs
       l'IMPORTENT au lieu de recopier la table — quatre copies dériveraient en
       silence, classe déjà payée par le plancher de 3 000 porté par cinq fichiers.
       Le témoin non_regression/corps_compresse.py garde qu'il n'y en a qu'une."""
    return next((n for m, n in MAGIES if brut[:len(m)] == m), "")


def dossier_defaut():
    # le scratchpad de la session si on le connaît, sinon un cache local gitignoré
    s = os.environ.get("CLAUDE_SCRATCHPAD") or os.environ.get("TMPDIR") or "/tmp"
    return os.path.join(s, "pages")

def aplati(raw):
    r = re.sub(r"<(script|style).*?</\1>", "", raw, flags=re.S)
    r = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", r)))
    return re.sub(r"\[\s*\d+\s*\]", " ", r)          # appels de note Wikipedia

def aspire(u, dest, frais=False):
    nom = hashlib.sha1(u.encode()).hexdigest()[:16]
    ftxt, fbrut = os.path.join(dest, nom + ".txt"), os.path.join(dest, nom + ".brut")
    if os.path.exists(ftxt) and not frais:
        n = len(open(ftxt, encoding="utf-8").read())
        print("  ♻ %s\n     déjà aspirée · %d car. utiles · %s" % (u, n, ftxt))
        return
    brut, essais, code, rc = b"", 0, "000", 0
    for attente in (0, 5, 15):
        if attente:
            time.sleep(attente)
        essais += 1
        tmp = os.path.join(dest, nom + ".tmp")
        rep = subprocess.run(["curl", "-s", "-L", "--compressed", "--max-time", "30", "-o", tmp,
                              "-w", "%{http_code}"] + CA + ["-A", UA, u],
                             capture_output=True, text=True)
        code, rc = rep.stdout.strip()[-3:], rep.returncode
        try:
            brut = open(tmp, "rb").read()
        except FileNotFoundError:
            brut = b""
        if not code.startswith("2"):
            brut = b""                               # un corps d'erreur n'est pas la page
        if brut:
            break
    for t in (os.path.join(dest, nom + ".tmp"),):
        if os.path.exists(t):
            os.remove(t)
    if not brut:
        print("  ✗ %s\n     HTTP %s · curl %d · %d essais · NON LUE : rien ne sera conclu "
              "d'elle (⑰, ㉑)" % (u, code, rc, essais))
        return
    if brut[:4] == b"%PDF" or u.lower().endswith(".pdf"):
        open(fbrut, "wb").write(brut)
        print("  ⚠ %s\n     PDF, %d octets · NON APLATI, vérification à la main · %s"
              % (u, len(brut), fbrut))
        return
    enc = compresse(brut)
    if enc:
        open(fbrut, "wb").write(brut)
        print("  \u2717 %s\n     HTTP %s \u00b7 %d octets de %s NON D\u00c9COD\u00c9S \u00b7 NON LUE : "
              "aucun .txt \u00e9crit, rien ne sera conclu d'elle\n     %s"
              % (u, code, len(brut), enc, fbrut))
        return
    raw = brut.decode("utf-8", "replace")
    txt = unicodedata.normalize("NFC", aplati(raw))
    open(ftxt, "w", encoding="utf-8").write(txt)
    open(fbrut, "w", encoding="utf-8").write(raw)
    facade = "  ⚠ SOUS 3000 : façade, ou page rendue en JS ? regarde le brut" if len(txt) < 3000 else ""
    # Signal VISIBLE pour ce que la table d'octets magiques ne couvre pas (brotli). Non bloquant.
    perdus = txt.count("\ufffd")
    abime = ("\n     ⚠ %d caractère(s) de remplacement : corps mal décodé ? regarde le brut"
             % perdus) if perdus else ""
    print("  ✓ %s\n     HTTP %s · %d octets bruts · %d car. utiles%s%s\n     %s"
          % (u, code, len(brut), len(txt), facade, abime, ftxt))

if __name__ == "__main__":
    args = [a for a in sys.argv[1:]]
    frais = "--frais" in args
    args = [a for a in args if a != "--frais"]
    dest = dossier_defaut()
    if "--dossier" in args:
        i = args.index("--dossier")
        dest = args[i + 1]
        args = args[:i] + args[i + 2:]
    if not args:
        sys.exit(__doc__)
    os.makedirs(dest, exist_ok=True)
    for u in args:
        aspire(u, dest, frais)
