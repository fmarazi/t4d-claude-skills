#!/usr/bin/env python3
"""Transforme un fichier JSON en diagramme HTML autonome et interactif.

    python scripts/diagramme.py mon-schema.json sortie.html
    python scripts/diagramme.py mon-schema.json sortie.html --charte ma-charte.json --svg --png

Python 3.9+, sans aucune bibliotheque a installer. --png demande Chrome ou Chromium.
Code de sortie : 0 = cree (lire les avertissements), 1 = erreur a corriger, rien n'est ecrit.
"""
import argparse, base64, html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
ASSETS = ICI.parent / "assets"
TYPES = ("architecture", "processus", "organigramme", "sequence", "chronologie")
ROLES = ("standard", "principal", "accent", "donnee", "externe")
FORMES = ("carte", "decision", "terminal")
T = {
    "fr": {"standard": "Élément", "principal": "Élément clé", "accent": "Point d'attention", "donnee": "Données",
           "externe": "Externe", "theme": "Clair / sombre", "moins": "Réduire", "plus": "Agrandir", "ajuster": "Ajuster",
           "svg": "Télécharger en SVG", "png": "Télécharger en PNG", "visite": "Visite guidée", "prec": "Précédent",
           "suiv": "Suivant", "fermer": "Fermer", "texte": "Version texte du diagramme", "elements": "Éléments",
           "liens": "Liens", "aide": "Cliquez sur un élément pour voir ses liens.", "source": "Source : ",
           "recoit": "Reçoit de", "envoie": "Va vers", "etape": "Étape", "pointille": "Lien secondaire", "zone": "Diagramme, zone défilante"},
    "en": {"standard": "Element", "principal": "Key element", "accent": "Watch point", "donnee": "Data",
           "externe": "External", "theme": "Light / dark", "moins": "Zoom out", "plus": "Zoom in", "ajuster": "Fit",
           "svg": "Download SVG", "png": "Download PNG", "visite": "Guided tour", "prec": "Previous",
           "suiv": "Next", "fermer": "Close", "texte": "Text version of the diagram", "elements": "Elements",
           "liens": "Links", "aide": "Click an element to see its links.", "source": "Source: ",
           "recoit": "Receives from", "envoie": "Goes to", "etape": "Step", "pointille": "Secondary link", "zone": "Diagram, scrollable area"},
}
ICONES = {  # traits simples, dessines sur une grille de 24
    "personne": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8M4 21c0-4 3.5-6.5 8-6.5s8 2.5 8 6.5",
    "equipe": "M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7M2.5 20c0-3.6 2.9-5.6 6.5-5.6s6.5 2 6.5 5.6M16 4.6a3.3 3.3 0 0 1 0 6M18 14.8c2.2.8 3.5 2.6 3.5 5.2",
    "ecran": "M3 5h18v11H3zM9 20h6M12 16v4",
    "mobile": "M7 2.5h10v19H7zM11 18.5h2",
    "serveur": "M4 4h16v7H4zM4 13h16v7H4zM7.5 7.5h.01M7.5 16.5h.01M11 7.5h5M11 16.5h5",
    "base": "M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3",
    "nuage": "M7 19a4.5 4.5 0 0 1-.4-9A6 6 0 0 1 18 9.5a4.8 4.8 0 0 1-.5 9.5z",
    "document": "M6 2.5h8l4.5 4.5v14.5H6zM14 2.5V7h4.5M9 12h6M9 16h6",
    "message": "M4 4h16v12H10l-5 4.5V16H4zM8 8.5h8M8 12h5",
    "courriel": "M3 5h18v14H3zM3 6l9 7 9-7",
    "reseau": "M12 3v6M5 21v-5h14v5M12 9v7M9 3h6v5H9zM2.5 18h5v4h-5zM16.5 18h5v4h-5z",
    "cle": "M8 15.5a4.5 4.5 0 1 1 3.7-7L21 8.500v4h-3v3h-3.500v-3h-2.600A4.500 4.500 0 0 1 8 15.500M7.500 11h.01",
    "bouclier": "M12 2.500l8 3v6c0 5-3.300 8.300-8 10-4.700-1.700-8-5-8-10v-6zM8.500 12l2.500 2.500 4.500-5",
    "outil": "M12 8.500a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7M12 2.500v3M12 18.500v3M2.500 12h3M18.500 12h3M5.300 5.300l2.100 2.100M16.600 16.600l2.100 2.100M5.300 18.700l2.100-2.100M16.600 7.400l2.100-2.100",
    "ia": "M11 3c.9 5.200 2.800 7.100 8 8-5.200.9-7.100 2.800-8 8-.9-5.200-2.800-7.100-8-8 5.200-.9 7.100-2.800 8-8M19 15.500c.4 2.100 1 2.700 3 3-2 .4-2.600 1-3 3-.4-2-1-2.600-3-3 2-.3 2.600-.9 3-3",
    "calendrier": "M4 5h16v16H4zM4 10h16M8 2.500v4M16 2.500v4",
    "argent": "M3 6h18v12H3zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6M6 9.500v5M18 9.500v5",
    "lieu": "M12 21.500c4.500-5 7-8.500 7-12a7 7 0 1 0-14 0c0 3.500 2.500 7 7 12M12 12a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5",
    "energie": "M13 2.500L5 14h6l-1 7.500L19 10h-6z",
    "graphique": "M4 3v18h17M8 17v-5M13 17V7M18 17v-8",
}


class Erreur(Exception):
    pass


# ---------------------------------------------------------------- couleurs
def rvb(c):
    c = str(c).strip().lstrip("#")
    if len(c) == 3:
        c = "".join(x * 2 for x in c)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", c):
        raise Erreur(f"Couleur invalide dans la charte : « {c} ». Écrivez-la comme #1F2A5C.")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def hexa(t):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(x))) for x in t)


def melange(a, b, part_b):
    return hexa([x * (1 - part_b) + y * part_b for x, y in zip(rvb(a), rvb(b))])


def luminance(c):
    v = [x / 255 for x in rvb(c)]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contraste(a, b):
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + .05) / (y + .05)


def lisible(c, fond, mini):
    """Rapproche c du noir ou du blanc jusqu'au contraste voulu sur ce fond."""
    vers = "#000000" if luminance(fond) > .18 else "#FFFFFF"
    for i in range(21):
        r = melange(c, vers, i / 20)
        if contraste(r, fond) >= mini:
            return r
    return vers


def palette(ch, sombre, avis, pastilles=False):
    p, a = hexa(rvb(ch["principale"])), hexa(rvb(ch["accent"]))
    if sombre:
        fond = melange(p, "#0B0D12", .78)
        surface, texte = melange(fond, "#FFFFFF", .07), "#F4F4F6"
    else:
        fond, surface = hexa(rvb(ch.get("fond", "#FFFFFF"))), hexa(rvb(ch.get("surface", "#FFFFFF")))
        texte = lisible(ch.get("texte", "#1D2130"), fond, 7)
    pp = lisible(p, fond, 3)

    def dessus(c, nom):
        t = "#FFFFFF" if contraste("#FFFFFF", c) >= 4.5 else lisible(p, c, 4.5)
        if contraste(t, c) < 4.5:
            t = "#000000" if contraste("#000000", c) > contraste("#FFFFFF", c) else "#FFFFFF"
        if not sombre and t != "#FFFFFF" and (pastilles or nom == "principale"):
            avis.append(f"Couleur {nom} {c} : le blanc n'y serait pas assez lisible, le texte passe en {t}.")
        return t
    fond_accent = melange(surface, a, .20 if not sombre else .28)
    fond_donnee = melange(surface, p if not sombre else "#8FA0E8", .10 if not sombre else .18)
    return {"fond": fond, "surface": surface, "texte": texte,
            "doux": lisible(melange(texte, fond, .35), melange(fond, texte, .06), 4.5),
            "trait": lisible(melange(texte, fond, .45), fond, 3), "bord": melange(texte, fond, .72),
            "zone": melange(fond, texte, .045), "zonebord": melange(fond, texte, .16),
            "principale": pp if sombre else p, "principalebord": pp, "surprincipale": dessus(pp if sombre else p, "principale"),
            "accent": lisible(a, fond, 3), "pastille": a, "surpastille": dessus(a, "accent"),
            "fondaccent": fond_accent, "fonddonnee": fond_donnee,
            "titre": texte if sombre else lisible(p, fond, 4.5)}


# ---------------------------------------------------------------- texte
ETROIT, LARGE = set("iljtfrI.,;:!'|()[]1 -/’"), set("mwMWOQ@%&—œŒ")


def largeur(s, corps, gras=False):
    n = sum(.34 if c in ETROIT else .92 if c in LARGE else .71 if c.isupper() else .575 for c in s)
    return n * corps * (1.07 if gras else 1)


def couper(s, corps, maxi, gras=False):
    lignes = []
    for para in str(s).split("\n"):
        ligne = ""
        for mot in para.split(" "):
            while largeur(mot, corps, gras) > maxi and len(mot) > 4:  # mot plus long que la carte
                k = len(mot)
                while k > 3 and largeur(mot[:k] + "-", corps, gras) > maxi:
                    k -= 1
                if ligne:
                    lignes.append(ligne)
                    ligne = ""
                lignes.append(mot[:k] + "-")
                mot = mot[k:]
            essai = (ligne + " " + mot).strip() if ligne else mot
            if largeur(essai, corps, gras) <= maxi:
                ligne = essai
            else:
                lignes.append(ligne)
                ligne = mot
        lignes.append(ligne)
    return [x for x in lignes if x] or [""]


def ech(s):
    return html.escape(str(s), quote=True)


def n(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def txt(x, y, s, corps, coul, gras=0, ancre="start", police="corps"):
    fam = ' font-family="var(--ptitre)"' if police == "titre" else ""
    return (f'<text x="{n(x)}" y="{n(y)}" font-size="{corps}" fill="var(--{coul})"'
            f'{f" font-weight=%s" % chr(34) + str(gras) + chr(34) if gras else ""} text-anchor="{ancre}"{fam}>{ech(s)}</text>')


# ---------------------------------------------------------------- lecture et controle
def liste(d, cle):
    v = d.get(cle, [])
    if not isinstance(v, list) or any(not isinstance(x, dict) for x in v):
        raise Erreur(f"« {cle} » doit être une liste d'objets.")
    return v


def controler(d, avis):
    if not isinstance(d, dict):
        raise Erreur("Le fichier doit contenir un objet JSON.")
    err = []
    connus = {"type", "langue", "titre", "sous_titre", "source", "mention", "direction", "zones", "elements", "liens", "parcours", "legende"}
    for k in d:
        if k not in connus:
            avis.append(f"Champ inconnu ignoré : « {k} ».")
    if d.get("type") not in TYPES:
        err.append(f"« type » doit être l'un de : {', '.join(TYPES)}.")
    if d.get("langue", "fr") not in T:
        err.append("« langue » doit être fr ou en.")
    if not str(d.get("titre", "")).strip():
        err.append("« titre » est obligatoire.")
    if d.get("direction", "horizontal") not in ("horizontal", "vertical"):
        err.append("« direction » doit être horizontal ou vertical.")
    els, liens, zones, vus = liste(d, "elements"), liste(d, "liens"), liste(d, "zones"), set()
    zid = {z.get("id") for z in zones}
    if any(not z.get("id") or not z.get("titre") for z in zones):
        err.append("Chaque zone a besoin d'un « id » et d'un « titre ».")
    if not els:
        err.append("Ajoutez au moins un élément.")
    for i, e in enumerate(els, 1):
        ou = f"Élément {i} ({e.get('id', 'sans id')})"
        if not isinstance(e.get("id"), str) or not e["id"] or not str(e.get("titre", "")).strip():
            err.append(f"{ou} : « id » et « titre » sont obligatoires.")
            continue
        if e["id"] in vus:
            err.append(f"{ou} : cet id est déjà utilisé.")
        vus.add(e["id"])
        for cle, choix, defaut in (("role", ROLES, "standard"), ("forme", FORMES, "carte")):
            if e.get(cle, defaut) not in choix:
                err.append(f"{ou} : « {cle} » doit être l'un de : {', '.join(choix)}.")
        if e.get("icone") and e["icone"] not in ICONES:
            err.append(f"{ou} : icône inconnue « {e['icone']} ». Choix : {', '.join(ICONES)}.")
        if zones and d.get("type") in ("architecture", "processus") and e.get("zone") not in zid:
            err.append(f"{ou} : « zone » doit être l'une de : {', '.join(map(str, zid))}.")
        if e.get("lien") and not re.match(r"https?://", str(e["lien"])):
            err.append(f"{ou} : « lien » doit commencer par https://.")
        if d.get("type") == "chronologie" and not e.get("date"):
            err.append(f"{ou} : « date » est obligatoire dans une chronologie.")
        if len(str(e["titre"])) > 45:
            avis.append(f"{ou} : titre long ({len(e['titre'])} caractères). Visez 30, le reste va dans « detail ».")
        if len(str(e.get("texte", ""))) > 80:
            avis.append(f"{ou} : texte long. Gardez une ligne ou deux, le reste va dans « detail ».")
    for i, l in enumerate(liens, 1):
        l.setdefault("id", f"l{i}")
        for b in ("de", "vers"):
            if l.get(b) not in vus:
                err.append(f"Lien {i} : « {b} » vise « {l.get(b)} », qui n'existe pas.")
        if l.get("style", "plein") not in ("plein", "pointille"):
            err.append(f"Lien {i} : « style » doit être plein ou pointille.")
        if l.get("de") == l.get("vers") and d.get("type") != "sequence":
            err.append(f"Lien {i} : un élément ne peut pas pointer vers lui-même ici.")
        if len(str(l.get("texte", ""))) > 32:
            avis.append(f"Lien {i} : étiquette longue. Visez 20 caractères.")
        if l["id"] in vus:
            err.append(f"Lien {i} : l'id « {l['id']} » est déjà utilisé.")
        vus.add(l["id"])
    for i, p in enumerate(liste(d, "parcours"), 1):
        if not p.get("titre") or not isinstance(p.get("montrer"), list) or not p["montrer"]:
            err.append(f"Parcours, étape {i} : « titre » et « montrer » (liste d'ids) sont obligatoires.")
            continue
        for x in p["montrer"]:
            if x not in vus:
                err.append(f"Parcours, étape {i} : « {x} » n'existe pas.")
    if d.get("type") == "organigramme":
        for e in els:
            if sum(l.get("vers") == e.get("id") for l in liens) > 1:
                err.append(f"Organigramme : « {e.get('id')} » a plusieurs parents. Utilisez le type processus.")
    if err:
        raise Erreur("\n".join(err))
    if len(els) > 20:
        avis.append(f"{len(els)} éléments : au-delà de 20, un diagramme se lit mal. Pensez à le couper en deux.")
    if d["type"] not in ("chronologie",):
        for e in els:
            if len(els) > 1 and not any(e["id"] in (l["de"], l["vers"]) for l in liens):
                avis.append(f"« {e['id']} » n'est relié à rien. Est-ce voulu ?")
    inconnus = [e["id"] for e in els if "?" in str(e.get("texte", "")) or str(e["titre"]).strip() == "?"]
    if inconnus:
        avis.append("Valeurs à compléter (« ? ») : " + ", ".join(inconnus))


# ---------------------------------------------------------------- cartes
class Carte:
    def __init__(s, e, w, indent):
        s.e, s.w, s.forme = e, w, e.get("forme", "carte")
        s.centre = s.forme != "carte" or not indent
        s.ico = e.get("icone") if not s.centre else None
        s.marge = 34 if s.forme == "decision" else 16
        s.dx = 34 if s.ico else 0
        s.recalc()

    def recalc(s):
        dispo = s.w - 2 * s.marge - s.dx
        s.lt = couper(s.e["titre"], 14.5, dispo, True)
        s.ls = couper(s.e["texte"], 12.5, dispo) if s.e.get("texte") else []
        s.h = max(54, 24 + 18 * len(s.lt) + (16 * len(s.ls) + 3 if s.ls else 0))

    def svg(s, x, y, date=None):
        e, w, h, r = s.e, s.w, s.h, s.e.get("role", "standard")
        fond, bord, ct, cs, ep, tirets = {
            "standard": ("surface", "bord", "texte", "doux", 1.4, ""), "principal": ("principale", "principalebord", "surprincipale", "surprincipale", 1.4, ""),
            "accent": ("fondaccent", "accent", "texte", "texte", 2.2, ""), "donnee": ("fonddonnee", "trait", "texte", "texte", 1.4, ""),
            "externe": ("fond", "trait", "texte", "doux", 1.5, ' stroke-dasharray="6 4"')}[r]
        st = f'fill="var(--{fond})" stroke="var(--{bord})" stroke-width="{ep}"{tirets}'
        if s.forme == "decision":
            f = f'<path class="forme" d="M{n(x)} {n(y+h/2)}L{n(x+20)} {n(y)}H{n(x+w-20)}L{n(x+w)} {n(y+h/2)}L{n(x+w-20)} {n(y+h)}H{n(x+20)}Z" {st} stroke-linejoin="round"/>'
        else:
            f = f'<rect class="forme" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(h/2 if s.forme == "terminal" else 10)}" {st}/>'
        o = [f]
        haut = y + (h - 18 * len(s.lt) - (16 * len(s.ls) + 3 if s.ls else 0)) / 2
        if s.ico:
            o.append(f'<path transform="translate({n(x+14)} {n(haut-2)})" d="{ICONES[s.ico]}" fill="none" stroke="var(--{ct if r != "accent" else "accent"})" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')
        tx, an = (x + w / 2, "middle") if s.centre else (x + s.marge + s.dx, "start")
        for i, l in enumerate(s.lt):
            o.append(txt(tx, haut + 14 + 18 * i, l, 14.5, ct, 650, an))
        for i, l in enumerate(s.ls):
            o.append(txt(tx, haut + 18 * len(s.lt) + 15 + 16 * i, l, 12.5, cs, 0, an))
        nom = ". ".join(str(v) for v in (e.get("date"), e["titre"], e.get("texte")) if v)
        return f'<g class="el" data-id="{ech(e["id"])}" tabindex="0" role="button" aria-label="{ech(nom)}">{"".join(o)}</g>'


def chemin(pts, r=9):
    """Ligne brisee aux angles arrondis."""
    q = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - q[-1][0]) + abs(p[1] - q[-1][1]) > .2:
            q.append(p)
    i = 1
    while i < len(q) - 1:
        a, b, c = q[i - 1], q[i], q[i + 1]
        if (abs(a[0] - b[0]) < .2 and abs(b[0] - c[0]) < .2) or (abs(a[1] - b[1]) < .2 and abs(b[1] - c[1]) < .2):
            q.pop(i)
        else:
            i += 1
    d = f"M{n(q[0][0])} {n(q[0][1])}"
    for a, b, c in zip(q, q[1:], q[2:]):
        la, lc = abs(a[0]-b[0]) + abs(a[1]-b[1]), abs(c[0]-b[0]) + abs(c[1]-b[1])
        k = min(r, la / 2, lc / 2)
        p1 = [b[j] + (a[j] - b[j]) / la * k for j in (0, 1)]
        p2 = [b[j] + (c[j] - b[j]) / lc * k for j in (0, 1)]
        d += f"L{n(p1[0])} {n(p1[1])}Q{n(b[0])} {n(b[1])} {n(p2[0])} {n(p2[1])}"
    return d + f"L{n(q[-1][0])} {n(q[-1][1])}", q


def pointe(a, b):
    """Triangle dont la pointe est en b, en venant de a."""
    lg = max(((b[0]-a[0])**2 + (b[1]-a[1])**2) ** .5, .01)
    ux, uy = (b[0]-a[0]) / lg, (b[1]-a[1]) / lg
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in (
        (b[0], b[1]), (b[0]-9*ux+4.6*uy, b[1]-9*uy-4.6*ux), (b[0]-9*ux-4.6*uy, b[1]-9*uy+4.6*ux))) + "Z"


def etiquette(cx, cy, lignes):
    w, h = max(largeur(l, 12) for l in lignes) + 12, 15 * len(lignes) + 5
    return (f'<rect x="{n(cx-w/2)}" y="{n(cy-h/2)}" width="{n(w)}" height="{n(h)}" rx="5" fill="var(--fond)"/>'
            + "".join(txt(cx, cy - h/2 + 14 + 15*i, l, 12, "texte", 500, "middle") for i, l in enumerate(lignes)))


def lien_svg(l, pts, fleche=True, eti=None):
    d, q = chemin(pts)
    t = ' stroke-dasharray="6 5"' if l.get("style") == "pointille" else ""
    s = f'<path class="trace" d="{d}" fill="none" stroke="var(--trait)" stroke-width="1.7"{t}/>'
    if fleche:
        s += f'<path d="{pointe(q[-2], q[-1])}" fill="var(--trait)"/>'
    return f'<g class="li" data-id="{ech(l["id"])}" data-de="{ech(l["de"])}" data-vers="{ech(l["vers"])}">{s}{eti or ""}</g>'


# ---------------------------------------------------------------- graphe en couches
def placer(voulu, poids, sep, bas, haut):
    """Positions les plus proches des voeux, dans l'ordre et sans chevauchement."""
    dec, k = [0], 0
    for x in sep:
        k += x
        dec.append(k)
    blocs = []
    for v, p, o in zip(voulu, poids, dec):
        blocs.append([(v - o) * p, p, 1])
        while len(blocs) > 1 and blocs[-2][0] / blocs[-2][1] > blocs[-1][0] / blocs[-1][1]:
            b = blocs.pop()
            blocs[-1] = [x + y for x, y in zip(blocs[-1], b)]
    z = [s / p for s, p, c in blocs for _ in range(c)]
    return [min(max(x, bas), haut - dec[-1]) + o if haut is not None else x + o for x, o in zip(z, dec)]


def graphe(d):
    els, liens, arbre = d["elements"], d["liens"], d["type"] == "organigramme"
    vert = d.get("direction", "vertical" if arbre else "horizontal") == "vertical"
    ordre_z = [z["id"] for z in d.get("zones", [])] if not arbre else []
    zones = {z["id"]: z for z in d.get("zones", [])} if ordre_z else {}
    indent = any(e.get("icone") for e in els)
    W = 184 if arbre else 204
    cartes = {e["id"]: Carte(e, W, indent) for e in els}
    ids = [e["id"] for e in els]
    # 1. sens de lecture : les liens qui reviennent en arriere sont inverses pour le calcul
    suite, etat, inverse = {i: [] for i in ids}, {}, set()
    for l in liens:
        suite[l["de"]].append(l)
    for depart in ids:
        if depart in etat:
            continue
        etat[depart], pile = 1, [(depart, iter(suite[depart]))]
        while pile:
            noeud, it = pile[-1]
            for l in it:
                v = l["vers"]
                if etat.get(v) == 1:
                    inverse.add(l["id"])
                elif v not in etat:
                    etat[v] = 1
                    pile.append((v, iter(suite[v])))
                    break
            else:
                etat[noeud] = 2
                pile.pop()
    ar = [(l, *((l["vers"], l["de"]) if l["id"] in inverse else (l["de"], l["vers"]))) for l in liens]
    rang = {i: 0 for i in ids}
    for _ in ids:
        for _, a, b in ar:
            rang[b] = max(rang[b], rang[a] + 1)
    for i in ids:  # une entree isolee se rapproche de ce qu'elle alimente
        s = [rang[b] for _, a, b in ar if a == i]
        if s and not any(b == i for _, a, b in ar):
            rang[i] = min(s) - 1
    R = max(rang.values()) + 1
    # 2. points de passage pour les liens longs
    couche = [[] for _ in range(R)]
    zone = {e["id"]: e.get("zone") for e in els}
    for i in ids:
        couche[rang[i]].append(i)
    seg, chaines = [], {}
    for l, a, b in ar:
        ch = [a]
        for r in range(rang[a] + 1, rang[b]):
            p = ("passage", l["id"], r)
            zone[p] = zone[b]
            couche[r].append(p)
            ch.append(p)
        ch.append(b)
        chaines[l["id"]] = ch
        seg += [(l["id"], x, y) for x, y in zip(ch, ch[1:])]
    nz = {z: i for i, z in enumerate(ordre_z)}
    bande = lambda x: nz.get(zone[x], 0)
    avant, apres = {}, {}
    for _, x, y in seg:
        apres.setdefault(x, []).append(y)
        avant.setdefault(y, []).append(x)

    # 3. ordre dans chaque couche : moins de croisements
    def croisements(cs):
        pos, t = {x: i for c in cs for i, x in enumerate(c)}, 0
        par = [[] for _ in range(R)]
        for _, x, y in seg:
            par[rang_de(x)].append((pos[x], pos[y]))
        for p in par:
            t += sum((a[0] - b[0]) * (a[1] - b[1]) < 0 for i, a in enumerate(p) for b in p[i+1:])
        return t
    rang_de = lambda x: rang[x] if isinstance(x, str) else x[2]
    couche = [sorted(c, key=bande) for c in couche]
    best, score = [c[:] for c in couche], croisements(couche)
    for tour in range(24):
        for r in (range(1, R) if tour % 2 == 0 else range(R - 2, -1, -1)):
            vois, autre = (avant, couche[r-1]) if tour % 2 == 0 else (apres, couche[r+1])
            pos = {x: i for i, x in enumerate(autre)}
            ici = {x: i for i, x in enumerate(couche[r])}
            cle = lambda x: sum(pos[v] for v in vois[x]) / len(vois[x]) if vois.get(x) else ici[x]
            couche[r].sort(key=lambda x: (bande(x), cle(x)))
        s = croisements(couche)
        if s < score:
            best, score = [c[:] for c in couche], s
    couche = best
    # 4. taille des cartes selon le nombre de liens et d'etiquettes
    eti = {l["id"]: couper(l["texte"], 12, 132) for l in liens if l.get("texte")}
    def taille_eti(i):
        w, h = max(largeur(x, 12) for x in eti[i]) + 12, 15 * len(eti[i]) + 5
        return (h, w) if vert else (w, h)  # (le long du flux, en travers)
    pas = {}
    # une decision n'a qu'une pointe par cote, sauf si des etiquettes ou un retour s'y melangeraient
    mixte = {(s[1 if c == "s" else 2], c) for s in seg if s[0] in inverse for c in "se"}
    mixte |= {(s[2], "e") for s in seg if s[0] in eti and s[0] not in inverse and sum(t[2] == s[2] for t in seg) > 1}
    unique = lambda x, cote: arbre or (cartes[x].forme == "decision" and not vert and (x, cote) not in mixte)
    for i in ids:
        for cote, vois in (("s", [s for s in seg if s[1] == i]), ("e", [s for s in seg if s[2] == i])):
            larg = [taille_eti(s[0])[1] + 6 for s in vois if s[0] in eti and
                    (cote == "e") == (s[0] not in inverse)]
            pas[i, cote] = max([18] + larg)
            besoin = 0 if unique(i, cote) else pas[i, cote] * (len(vois) - 1) + 30
            c = cartes[i]
            if vert and besoin > c.w:
                c.w = besoin
                c.recalc()
            elif not vert:
                c.h = max(c.h, besoin)
    if not vert:  # hauteurs alignees dans une meme couche
        for c in couche:
            v = [cartes[x] for x in c if isinstance(x, str)]
            if v and max(k.h for k in v) - min(k.h for k in v) <= 20:
                m = max(k.h for k in v)
                for k in v:
                    k.h = m
    trav = lambda x: 22 if not isinstance(x, str) else (cartes[x].w if vert else cartes[x].h)
    long_ = lambda x: 0 if not isinstance(x, str) else (cartes[x].h if vert else cartes[x].w)
    ecart = 22 if arbre else 28
    sep = lambda a, b: (trav(a) + trav(b)) / 2 + (ecart if isinstance(a, str) or isinstance(b, str) else 0)
    # 5. position en travers
    tete, bord = (0 if vert else 30), 18
    nb = max(len(ordre_z), 1)
    groupes = [[[x for x in c if bande(x) == b] for b in range(nb)] for c in couche]
    lim, y = [], 0
    for b in range(nb):
        besoin = max([sum(sep(p, q) for p, q in zip(g[b], g[b][1:])) + trav(g[b][0])/2 + trav(g[b][-1])/2 for g in groupes if g[b]] or [40])
        if vert and zones:
            besoin = max(besoin, largeur(zones[ordre_z[b]]["titre"], 13, True) + 10)
        lim.append((y + tete + bord, y + tete + bord + besoin))
        y += tete + 2 * bord + besoin + 14
    V = {}
    for g in groupes:
        for b in range(nb):
            v = (lim[b][0] + lim[b][1]) / 2 - sum(sep(p, q) for p, q in zip(g[b], g[b][1:])) / 2
            for i, x in enumerate(g[b]):
                v += sep(g[b][i-1], x) if i else 0
                V[x] = v
    poids = lambda x, y: 6 if not isinstance(x, str) and not isinstance(y, str) else 2 if isinstance(x, str) != isinstance(y, str) else 1
    for tour in range(60):
        fin = tour > 50
        for r in (range(R) if tour % 2 == 0 else range(R - 1, -1, -1)):
            for b in range(nb):
                g = groupes[r][b]
                if not g:
                    continue
                vx, px = [], []
                for x in g:
                    v = [(V[k], poids(x, k)) for k in apres.get(x, [])]
                    if not arbre or not v:
                        v += [(V[k], poids(x, k)) for k in avant.get(x, [])] if not arbre or fin or tour % 2 == 0 else []
                    s = sum(p for _, p in v)
                    vx.append(sum(a * p for a, p in v) / s if s else V[x])
                    px.append(s or .5)
                s = [sep(p, q) for p, q in zip(g, g[1:])]
                bas, haut = (lim[b][0] + trav(g[0])/2, lim[b][1] - trav(g[-1])/2) if zones else (0, None)
                for x, v in zip(g, placer(vx, px, s, bas, haut)):
                    V[x] = v
    if not zones:
        m = min(V[x] - trav(x)/2 for x in V)
        V = {x: v - m for x, v in V.items()}
        lim = [(0, max(V[x] + trav(x)/2 for x in V))]
    if arbre:  # chaque parent au centre de ses enfants
        enf = {i: [l["vers"] for l in liens if l["de"] == i] for i in ids}
        def larg_a(i):
            return max(trav(i), sum(larg_a(x) + ecart for x in enf[i]) - ecart)
        def poser(i, x0):
            x = x0 + (larg_a(i) - (sum(larg_a(e) + ecart for e in enf[i]) - ecart)) / 2
            for e in enf[i]:
                poser(e, x)
                x += larg_a(e) + ecart
            V[i] = (V[enf[i][0]] + V[enf[i][-1]]) / 2 if enf[i] else x0 + larg_a(i) / 2
        x = 0
        for i in ids:
            if not any(l["vers"] == i for l in liens):
                poser(i, x)
                x += larg_a(i) + ecart
        lim = [(0, x - ecart)]
    V = {x: round(v) for x, v in V.items()}
    # 6. points d'attache
    port = {}
    for i in ids:
        for cote, vois in (("s", sorted((s for s in seg if s[1] == i), key=lambda s: V[s[2]])),
                           ("e", sorted((s for s in seg if s[2] == i), key=lambda s: V[s[1]]))):
            k = len(vois)
            for j, s in enumerate(vois):
                port[s, cote] = V[i] + (0 if unique(i, cote) else (j - (k-1)/2) * pas[i, cote])
    for s in seg:
        port.setdefault((s, "s"), V[s[1]])
        port.setdefault((s, "e"), V[s[2]])
    seul = {(x, c): sum(s[1 if c == "s" else 2] == x for s in seg) == 1 for x in V for c in "se"}
    for s in seg:  # petits decalages : on redresse le trait
        a, b = port[s, "s"], port[s, "e"]
        if a != b and abs(a - b) <= 16:
            if isinstance(s[2], str) and seul[s[2], "e"] and cartes[s[2]].forme != "decision" and not arbre:
                port[s, "e"] = a
            elif isinstance(s[1], str) and seul[s[1], "s"] and cartes[s[1]].forme != "decision" and not arbre:
                port[s, "s"] = b
    # 7. couloirs entre les couches
    couloir, larg_c, nbc, res_eti = {}, [], [], []
    for r in range(R - 1):
        ss = [s for s in seg if rang_de(s[1]) == r]
        tourne = [s for s in ss if abs(port[s, "s"] - port[s, "e"]) > .5]
        cle = {s: (s[1] if isinstance(s[1], str) and unique(s[1], "s") else s) for s in tourne}
        gauche = {}
        def avant_(a, b):
            if cle[a] != cle[b]:
                gauche.setdefault(cle[b], set()).add(cle[a])
        for i, a in enumerate(tourne):
            for b in tourne[i+1:]:
                if cle[a] == cle[b]:
                    continue
                for x, y in ((a, b), (b, a)):  # y arrive a la hauteur d'ou part x : x doit tourner d'abord
                    if abs(port[y, "e"] - port[x, "s"]) < 7:
                        autre_ = abs(port[x, "e"] - port[y, "s"]) < 7
                        if autre_ and x is a and isinstance(y[2], str) and not unique(y[2], "e"):
                            port[y, "e"] += 9
                        avant_(x, y)
                ia, ib = sorted((port[a, "s"], port[a, "e"])), sorted((port[b, "s"], port[b, "e"]))
                if ia[0] < ib[1] + 6 and ib[0] < ia[1] + 6:
                    da, db = port[a, "e"] > port[a, "s"], port[b, "e"] > port[b, "s"]
                    if da == db:
                        a_dabord = (port[a, "s"] > port[b, "s"]) == da
                        avant_(a, b) if a_dabord else avant_(b, a)
                    elif cle[a] not in gauche.get(cle[b], ()) and cle[b] not in gauche.get(cle[a], ()):
                        avant_(a, b)
        num = {}
        def rangc(k, vus=()):
            if k in num:
                return num[k]
            v = max([rangc(g, vus + (k,)) + 1 for g in gauche.get(k, ()) if g not in vus and g != k] or [0])
            num[k] = v
            return v
        for s in tourne:
            couloir[s] = rangc(cle[s])
        nbc.append(max(num.values(), default=-1) + 1)
        ap = max([taille_eti(s[0])[0] for s in ss if s[0] in eti and s[0] not in inverse and s[2] == chaines[s[0]][-1]] or [0])
        av = max([taille_eti(s[0])[0] for s in ss if s[0] in inverse and s[0] in eti and s[1] == chaines[s[0]][0]] or [0])
        res_eti.append((av + 14 if av else 0, ap + 14 if ap else 0))
        larg_c.append(max(56, 24 + res_eti[-1][0] + 15 * max(nbc[-1] - 1, 0) + res_eti[-1][1] + 28))
    # 8. position le long du flux
    ep = [max([long_(x) for x in c] or [0]) for c in couche]
    u0 = (40 if zones and vert else 16 if zones else 0)
    U, u = [], u0
    for r in range(R):
        U.append(u)
        u += ep[r] + (larg_c[r] if r < R - 1 else 0)
    fin_u = u + (16 if zones else 0)
    P = (lambda a, b: (b, a)) if vert else (lambda a, b: (a, b))
    pos = {i: (V[i] - cartes[i].w/2, U[rang[i]]) if vert else (U[rang[i]], V[i] - cartes[i].h/2) for i in ids}
    out = []
    fin_v = (lim[-1][1] + bord) if zones else lim[0][1]
    for b, z in enumerate(ordre_z):
        a, c = lim[b][0] - bord - tete, lim[b][1] + bord
        x, y0 = P(0, a)
        w, h = P(fin_u, c - a)
        out.append(f'<rect x="{n(x)}" y="{n(y0)}" width="{n(w)}" height="{n(h)}" rx="14" fill="var(--zone)" stroke="var(--zonebord)"/>'
                   + txt(x + 16, y0 + 24, zones[z]["titre"], 13, "doux", 650))
    for l, a, b in ar:
        ch, pts = chaines[l["id"]], []
        for x, y in zip(ch, ch[1:]):
            s, r = (l["id"], x, y), rang_de(x)
            p1, p2 = port[s, "s"], port[s, "e"]
            debut = U[r] + (long_(x) if isinstance(x, str) else 0)
            creux = lambda k, q: 0 if vert or not isinstance(k, str) or cartes[k].forme != "decision" else 40 * abs(q - V[k]) / cartes[k].h
            pts.append(P(debut - creux(x, p1), p1))
            if s in couloir:
                m = U[r] + ep[r] + 24 + res_eti[r][0] + 15 * couloir[s]
                pts += [P(m, p1), P(m, p2)]
            pts.append(P(U[r+1] + creux(y, p2), p2))
        e = None
        if l["id"] in eti:
            la = taille_eti(l["id"])[0]
            if l["id"] in inverse:
                cu, cv = U[rang[a]] + long_(a) + 16 + la/2, port[(l["id"], ch[0], ch[1]), "s"]
            else:
                cu, cv = U[rang[b]] - 16 - la/2, port[(l["id"], ch[-2], ch[-1]), "e"]
            e = etiquette(*P(cu, cv), eti[l["id"]])
        if l["id"] in inverse:
            pts.reverse()
        out.append(lien_svg(l, pts, not arbre, e))
    out += [cartes[i].svg(*pos[i]) for i in ids]
    return P(fin_u, fin_v), "".join(out)


# ---------------------------------------------------------------- sequence
def sequence(d):
    els, liens = d["elements"], d["liens"]
    ids, W = [e["id"] for e in els], 172
    cartes = [Carte(e, W, any(x.get("icone") for x in els)) for e in els]
    H = max(c.h for c in cartes)
    for c in cartes:
        c.h = H
    k = {x: i for i, x in enumerate(ids)}
    esp = [212] * (len(ids) - 1)
    for l in liens:
        a, b = sorted((k[l["de"]], k[l["vers"]]))
        if l.get("texte") and b - a == 1:
            esp[a] = max(esp[a], min(largeur(l["texte"], 12.5) + 44, 270))
    X = [W / 2]
    for e in esp:
        X.append(X[-1] + e)
    y, out, larg = H + 18, [], X[-1] + W / 2
    for l in liens:
        a, b = X[k[l["de"]]], X[k[l["vers"]]]
        moi = a == b
        lt = couper(l["texte"], 12.5, 190 if moi else abs(a - b) - 34) if l.get("texte") else []
        y += 14 + 16 * len(lt)
        if moi:
            pts = [(a, y), (a + 34, y), (a + 34, y + 22), (a, y + 22)]
            t = "".join(txt(a + 44, y + 15 - 8*(len(lt)-1) + 16*i, x, 12.5, "texte", 500) for i, x in enumerate(lt))
            larg = max(larg, a + 48 + max([largeur(x, 12.5) for x in lt] or [0]))
            haut = y
            y += 22
        else:
            pts, haut = [(a, y), (b, y)], y - 16 * len(lt)
            t = "".join(etiquette((a+b)/2, y - 13 - 16*(len(lt)-1-i), [x]) for i, x in enumerate(lt))
        out.append(lien_svg(l, pts, True, t))
        y += 14
    bas = y + 14
    vies = "".join(f'<path d="M{n(x)} {n(H)}V{n(bas)}" stroke="var(--bord)" stroke-width="1.5" stroke-dasharray="3 5"/>' for x in X)
    return (larg, bas), vies + "".join(out) + "".join(c.svg(x - W/2, 0) for c, x in zip(cartes, X))


# ---------------------------------------------------------------- chronologie
def chronologie(d):
    els, vert, W = d["elements"], d.get("direction") == "vertical", 214
    cartes = [Carte(e, 300 if vert else W, any(x.get("icone") for x in els)) for e in els]
    def pastille(x, y, e, ancre):
        s = str(e["date"])
        w = largeur(s, 12.5, True) + 20
        x0 = {"middle": x - w/2, "end": x - w, "start": x}[ancre]
        return f'<rect x="{n(x0)}" y="{n(y-12)}" width="{n(w)}" height="24" rx="12" fill="var(--pastille)"/>' + txt(x0 + w/2, y + 4.5, s, 12.5, "surpastille", 700, "middle"), w
    out = []
    if vert:
        g = max(largeur(str(e["date"]), 12.5, True) for e in els) + 20
        ax, y = g + 22, 0
        for c in cartes:
            m = y + c.h / 2
            out.append((m, pastille(g, m, c.e, "end")[0] + f'<circle cx="{n(ax)}" cy="{n(m)}" r="6" fill="var(--fond)" stroke="var(--principalebord)" stroke-width="3"/>' + c.svg(ax + 24, y)))
            y += c.h + 22
        axe = f'<path d="M{n(ax)} {n(out[0][0])}V{n(out[-1][0])}" stroke="var(--trait)" stroke-width="2.5"/>'
        return (ax + 324, y - 22), axe + "".join(s for _, s in out)
    hh, hb = max(c.h for c in cartes[::2]), max([c.h for c in cartes[1::2]] or [0])
    Y, pas = hh + 44, max(W / 2 + 12, max(largeur(str(e["date"]), 12.5, True) for e in els) + 34)
    for i, c in enumerate(cartes):
        x = W / 2 + i * pas
        haut = i % 2 == 0
        c.h = hh if haut else hb
        y = Y - 44 - c.h if haut else Y + 44
        out.append(f'<path d="M{n(x)} {n(Y-44 if haut else Y+44)}V{n(Y)}" stroke="var(--trait)" stroke-width="1.5"/>' + pastille(x, Y, c.e, "middle")[0] + c.svg(x - W/2, y))
    fin = W + (len(els) - 1) * pas
    axe = f'<path d="M{n(W/2)} {n(Y)}H{n(fin - W/2)}" stroke="var(--trait)" stroke-width="2.5"/>'
    return (fin, Y + (44 + hb if hb else 14)), axe + "".join(out)


# ---------------------------------------------------------------- page
def logo_uri(ch, base):
    if not ch.get("logo"):
        return None
    f = (base / ch["logo"]).resolve()
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml"}.get(f.suffix.lower())
    if not mime or not f.is_file():
        raise Erreur(f"Logo introuvable ou format non pris en charge (png, jpg, svg) : {ch['logo']}")
    return f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()


def composer(d, ch, base, avis):
    L = T[d.get("langue", "fr")]
    (w, h), corps = {"sequence": sequence, "chronologie": chronologie}.get(d["type"], graphe)(d)
    clair, sombre = palette(ch, False, avis, d["type"] == "chronologie"), palette(ch, True, avis)
    M, w, h = 24, w + 48, h + 48
    logo = logo_uri(ch, base)
    # en-tete et pied presents dans les fichiers exportes, hors cadre dans la page
    we = max(w, 520)
    dx = (we - w) / 2
    lt = couper(d["titre"], 24, we - 48 - (70 if logo else 0), True)
    ls = couper(d["sous_titre"], 14, we - 48 - (70 if logo else 0)) if d.get("sous_titre") else []
    ht = 30 + 30 * len(lt) + 20 * len(ls)
    pied = [x for x in (d.get("mention"), d.get("source") and L["source"] + d["source"], ch.get("signature")) if x]
    lp = [x for p in pied for x in couper(p, 12, we - 48)]
    # legende
    roles = [r for r in ROLES if any(e.get("role", "standard") == r for e in d["elements"])]
    leg = d.get("legende", {})
    puces = [(r, leg.get(r, L[r])) for r in roles if r in leg or r not in ("standard", "principal")]
    if any(l.get("style") == "pointille" for l in d["liens"]) and leg.get("pointille"):
        puces.append(("pointille", leg["pointille"]))
    lx, ly, leg_svg = 24, h + 16, []
    for r, nom in puces:
        lw = largeur(nom, 12.5) + 42
        if lx + lw > we - 20 and lx > 24:
            lx, ly = 24, ly + 24
        fond, bord, ti = {"standard": ("surface", "bord", ""), "principal": ("principale", "principalebord", ""), "accent": ("fondaccent", "accent", ""),
                          "donnee": ("fonddonnee", "trait", ""), "externe": ("fond", "trait", ' stroke-dasharray="4 3"'), "pointille": (0, 0, 0)}[r]
        leg_svg.append((f'<path d="M{n(lx)} {n(ly)}h18" stroke="var(--trait)" stroke-width="1.7" stroke-dasharray="5 4"/>' if r == "pointille" else
                        f'<rect x="{n(lx)}" y="{n(ly-7)}" width="18" height="14" rx="4" fill="var(--{fond})" stroke="var(--{bord})" stroke-width="1.5"{ti}/>')
                       + txt(lx + 25, ly + 4.5, nom, 12.5, "texte"))
        lx += lw
    yb = (ly + 24) if puces else h
    hp = yb - h + (18 * len(lp) + 16 if lp else 0)
    entete = "".join(txt(24, -ht + 38 + 30*i, x, 24, "titre", 800, "start", "titre") for i, x in enumerate(lt)) + \
        "".join(txt(24, -ht + 34 + 30*len(lt) + 20*i, x, 14, "doux") for i, x in enumerate(ls))
    if logo:
        entete += f'<image href="{logo}" x="{n(we-24-56)}" y="{n(-ht+16)}" width="56" height="44" preserveAspectRatio="xMaxYMid meet"/>'
    bas = "".join(leg_svg) + "".join(txt(24, yb + 16 + 18*i, x, 12, "doux") for i, x in enumerate(lp))
    complet = f"0 {n(-ht)} {n(we)} {n(ht + h + hp)}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" id="dessin" viewBox="{n(dx)} 0 {n(w)} {n(h)}" width="{n(w)}" height="{n(h)}" data-complet="{complet}" '
           f'font-family="var(--pcorps)" role="group" aria-label="{ech(d["titre"])}">'
           f'<rect x="0" y="{n(-ht)}" width="{n(we)}" height="{n(ht+h+hp)}" fill="var(--fond)"/>'
           f'<g aria-hidden="true">{entete}{bas}</g><g transform="translate({n(M+dx)} {M})">{corps}</g></svg>')
    if w / h > 3.2 and w > 1100:
        avis.append("Diagramme très large. Essayez \"direction\": \"vertical\" pour un téléphone ou une page A4.")
    return {"svg": svg, "clair": clair, "sombre": sombre, "w": w, "h": h, "logo": logo, "puces": puces, "L": L,
            "complet": (we, ht + h + hp), "pied": pied}


def polices(ch):
    sain = lambda s: re.sub(r"[^\w ,\-]", "", str(s))
    sec = "system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif"
    return {"pcorps": f"{sain(ch.get('police_texte', 'Inter'))}, {sec}", "ptitre": f"{sain(ch.get('police_titre', 'Inter'))}, {sec}"}


def svg_seul(c, ch):
    vals = {**c["clair"], **polices(ch)}
    s = re.sub(r"var\(--(\w+)\)", lambda m: vals[m[1]], c["svg"])
    w, h = c["complet"]
    vb = re.search(r'data-complet="([^"]+)"', s)[1]
    s = re.sub(r'viewBox="[^"]+" width="[^"]+" height="[^"]+" data-complet="[^"]+"', f'viewBox="{vb}" width="{n(w)}" height="{n(h)}"', s, count=1)
    return re.sub(r' (tabindex|role|class|id)="[^"]*"', "", s)


def page(d, c, ch):
    L, e = c["L"], ech
    vars_ = lambda p: ";".join(f"--{k}:{v}" for k, v in p.items())
    noms = {x["id"]: x["titre"] for x in d["elements"]}
    zones = {z["id"]: z["titre"] for z in d.get("zones", [])}
    donnees = {"elements": {x["id"]: {k: str(x[k]) for k in ("titre", "texte", "detail", "lien", "date") if x.get(k)} for x in d["elements"]},
               "parcours": d.get("parcours", []), "L": L}
    fichier = re.sub(r"[^a-z0-9]+", "-", d["titre"].lower().translate(str.maketrans("àâäéèêëîïôöùûüç", "aaaeeeeiioouuuc"))).strip("-")[:60] or "diagramme"
    donnees["fichier"] = fichier
    texte = "".join(f"<li><b>{e(x['titre'])}</b>" + "".join(f" — {e(v)}" for v in (x.get("date"), zones.get(x.get("zone")), x.get("texte"), x.get("detail")) if v) + "</li>" for x in d["elements"])
    tl = "".join(f"<li>{e(noms[l['de']])} → {e(noms[l['vers']])}{' : ' + e(l['texte']) if l.get('texte') else ''}</li>" for l in d["liens"])
    puces = "".join(f'<li><span class="puce {r}"></span>{e(t)}</li>' for r, t in c["puces"])
    gab = (ASSETS / "page.html").read_text(encoding="utf-8")
    remp = {"LANGUE": d.get("langue", "fr"), "TITRE": e(d["titre"]), "SOUS": f"<p>{e(d['sous_titre'])}</p>" if d.get("sous_titre") else "",
            "LOGO": f'<img src="{c["logo"]}" alt="">' if c["logo"] else "", "CLAIR": vars_(c["clair"]), "SOMBRE": vars_(c["sombre"]),
            "POLICES": vars_(polices(ch)), "SVG": c["svg"], "LEGENDE": f'<ul class="legende">{puces}</ul>' if puces else "",
            "PIED": "".join(f"<p>{e(x)}</p>" for x in c["pied"]), "ELEMENTS": texte, "LIENS": f"<h3>{L['liens']}</h3><ul>{tl}</ul>" if tl else "",
            "VISITE": f'<button type="button" id="visite" class="fort">{L["visite"]}</button>' if d.get("parcours") else "",
            "DONNEES": json.dumps(donnees, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"),
            **{"T_" + k.upper(): e(v) for k, v in L.items()}}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: remp[m[1]], gab)


def navigateur():
    for x in (os.environ.get("CHROME_PATH"), "google-chrome", "chromium", "chromium-browser", "chrome", "msedge",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if x and (shutil.which(x) or Path(x).is_file()):
            return shutil.which(x) or x
    for r in (Path.home() / ".cache/ms-playwright", Path("/opt/pw-browsers")):
        for f in sorted(r.glob("chromium*/chrome-linux*/chrome")) if r.is_dir() else []:
            return str(f)


def main():
    a = argparse.ArgumentParser(description="JSON -> diagramme HTML autonome et interactif")
    a.add_argument("entree")
    a.add_argument("sortie")
    a.add_argument("--charte", default="indigo-ocre", help="nom dans assets/chartes ou chemin d'un fichier .json")
    a.add_argument("--svg", action="store_true", help="ecrit aussi un .svg modifiable")
    a.add_argument("--png", action="store_true", help="ecrit aussi un .png (Chrome requis)")
    o = a.parse_args()
    avis = []
    try:
        try:
            d = json.loads(Path(o.entree).read_text(encoding="utf-8-sig"))
            f = Path(o.charte) if o.charte.endswith(".json") else ASSETS / "chartes" / (o.charte + ".json")
            ch = json.loads(f.read_text(encoding="utf-8-sig"))
        except FileNotFoundError as x:
            raise Erreur(f"Fichier introuvable : {x.filename}")
        except json.JSONDecodeError as x:
            raise Erreur(f"JSON invalide, ligne {x.lineno} : {x.msg}")
        if not ch.get("principale") or not ch.get("accent"):
            raise Erreur("La charte a besoin d'une couleur « principale » et d'une couleur « accent ».")
        for k in ("elements", "liens"):
            d.setdefault(k, []) if isinstance(d, dict) else None
        controler(d, avis)
        c = composer(d, ch, f.parent, avis)
        s = Path(o.sortie)
        s.write_text(page(d, c, ch), encoding="utf-8")
        print(f"Créé : {s} ({n(c['w'])} x {n(c['h'])}, {len(d['elements'])} éléments, {len(d['liens'])} liens)")
        if o.svg or o.png:
            seul = svg_seul(c, ch)
            if o.svg:
                s.with_suffix(".svg").write_text(seul, encoding="utf-8")
                print(f"Créé : {s.with_suffix('.svg')}")
        if o.png:
            nav = navigateur()
            if not nav:
                avis.append("PNG non créé : Chrome introuvable. Utilisez le bouton PNG de la page.")
            else:
                w, h = (int(x + .999) for x in c["complet"])
                with tempfile.TemporaryDirectory() as t:
                    p = Path(t) / "p.html"
                    p.write_text(f'<!doctype html><meta charset="utf-8"><style>*{{margin:0}}html{{overflow:hidden}}svg{{display:block}}</style>{seul}', encoding="utf-8")
                    png = s.with_suffix(".png").resolve()
                    subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=2",
                                    f"--user-data-dir={t}/u", f"--window-size={w},{h}", f"--screenshot={png}", p.as_uri()], capture_output=True, timeout=90)
                    print(f"Créé : {png.name}") if png.is_file() else avis.append("PNG non créé : Chrome a échoué.")
    except Erreur as x:
        print("ERREUR\n" + "\n".join("- " + l for l in str(x).split("\n")), file=sys.stderr)
        return 1
    print("\n".join("Avertissement : " + x for x in dict.fromkeys(avis)) or "Aucun avertissement.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
