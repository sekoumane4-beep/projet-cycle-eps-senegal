"""Générateur Projet de Cycle + Fiches pédagogiques EPS (modèle Sénégal).
Arguments : fichier JSON des données, dossier de sortie.
Produit : <nom>.pdf (A4 paysage, 1 séance = nouvelle page) et <nom>.docx (modifiable).
Bibliothèques : weasyprint, python-docx, matplotlib.
"""
import json, sys, os, re, html, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches

NAVY, GREEN, RED, YEL = "#0f1b2d", "#0b7a3e", "#c8102e", "#f4c300"
COUL = {"bleu": "#1f5fd6", "rouge": "#d62828", "vert": "#2a9d4b", "orange": "#f08c00",
        "violet": "#7b2cbf", "noir": "#222222", "jaune": "#e0b000"}

# ---------------------------------------------------------------- schémas
def _eleves_positions(e):
    n = int(e.get("n", 6)); x, y = e["x"], e["y"]; L = e.get("largeur", 20)
    d = e.get("disposition", "ligne")
    if n == 1: return [(x, y)]
    if d == "colonne": return [(x, y - L / 2 + i * L / (n - 1)) for i in range(n)]
    if d in ("cercle", "demi-cercle"):
        a0, a1 = (0, 2 * math.pi * (n - 1) / n) if d == "cercle" else (math.pi, 2 * math.pi)
        if d == "demi-cercle" and e.get("ouverture", "haut") == "bas": a0, a1 = 0, math.pi
        return [(x + L / 2 * math.cos(a0 + (a1 - a0) * i / (n - 1)),
                 y + L / 2 * math.sin(a0 + (a1 - a0) * i / (n - 1)) * 0.8) for i in range(n)]
    if d == "quinconce":
        c = math.ceil(n / 2)
        return [(x - L / 2 + (i % c) * L / max(c - 1, 1) + (L / (2 * max(c - 1, 1)) if i >= c else 0),
                 y + (4 if i >= c else -4)) for i in range(n)]
    return [(x - L / 2 + i * L / (n - 1), y) for i in range(n)]

def _terrain(ax, t):
    W, H = 100, 60
    if t in ("basket", "hand", "volley", "foot"):
        ax.add_patch(patches.Rectangle((5, 5), 90, 50, fc="#f6e7c8", ec="#7a5c2e", lw=1.2))
        ax.plot([50, 50], [5, 55], color="#7a5c2e", lw=1)
        if t == "volley": ax.plot([50, 50], [3, 57], color=NAVY, lw=3)
        elif t == "basket":
            ax.add_patch(patches.Circle((50, 30), 6, fc="none", ec="#7a5c2e"))
            for cx in (5, 95):
                ax.add_patch(patches.Wedge((cx, 30), 16, -90 if cx == 5 else 90, 90 if cx == 5 else 270, fc="none", ec="#7a5c2e"))
        elif t == "hand":
            for cx in (5, 95):
                ax.add_patch(patches.Wedge((cx, 30), 14, -90 if cx == 5 else 90, 90 if cx == 5 else 270, fc="none", ec="#7a5c2e"))
        else:
            ax.add_patch(patches.Circle((50, 30), 7, fc="none", ec="#7a5c2e"))
            for x0 in (5, 82): ax.add_patch(patches.Rectangle((x0, 18), 13, 24, fc="none", ec="#7a5c2e"))
    elif t == "piste":
        ax.add_patch(patches.Rectangle((3, 12), 94, 36, fc="#e9a07a", ec="#8a4b2c"))
        for i in range(1, 6): ax.plot([3, 97], [12 + i * 6, 12 + i * 6], color="white", lw=0.8)
    elif t == "fosse":
        ax.add_patch(patches.Rectangle((3, 22), 62, 16, fc="#e9a07a", ec="#8a4b2c"))
        ax.add_patch(patches.Rectangle((70, 18), 27, 24, fc="#f1dc9b", ec="#a88a3a"))
        ax.text(83.5, 30, "FOSSE", ha="center", va="center", fontsize=8, color="#7a5c2e", weight="bold")
    elif t == "tapis":
        ax.add_patch(patches.Rectangle((3, 3), 94, 54, fc="#eef3f8", ec="#9fb3c8", lw=1))
    else:
        ax.add_patch(patches.Rectangle((3, 3), 94, 54, fc="#f3f6f2", ec="#b9c4b5", lw=1, ls="--"))

def dessiner_schema(spec, chemin):
    fig, ax = plt.subplots(figsize=(2.6, 1.56), dpi=220)
    ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off"); ax.set_aspect("equal")
    _terrain(ax, spec.get("terrain", "libre"))
    used = set()
    for e in spec.get("elements", []):
        t = e.get("type")
        if t == "zone":
            ax.add_patch(patches.FancyBboxPatch((e["x"], e["y"]), e["l"], e["h"], boxstyle="round,pad=0.5",
                         fc=COUL.get(e.get("couleur", "vert"), "#2a9d4b"), alpha=.18, ec=COUL.get(e.get("couleur", "vert")), lw=1))
            if e.get("label"): ax.text(e["x"] + e["l"] / 2, e["y"] + e["h"] - 2.5, e["label"], ha="center", va="top", fontsize=8, weight="bold", color=NAVY)
        elif t == "tapis":
            ax.add_patch(patches.Rectangle((e["x"], e["y"]), e.get("l", 14), e.get("h", 6), fc="#8fb8e8", ec="#2f5f99", lw=.8)); used.add("Tapis")
            if e.get("label"): ax.text(e["x"] + e.get("l", 14) / 2, e["y"] + e.get("h", 6) / 2, e["label"], ha="center", va="center", fontsize=7, weight="bold", color=NAVY)
        elif t == "fleche":
            st = e.get("style", "course")
            kw = dict(arrowstyle="-|>", mutation_scale=8, lw=1.1)
            if st == "passe": kw.update(color="#d62828", ls=(0, (3, 2)))
            elif st == "retour": kw.update(color="#666666", ls=(0, (1, 1.5)))
            elif st == "rotation": kw.update(color="#7b2cbf", connectionstyle="arc3,rad=0.35")
            else: kw.update(color=NAVY)
            ax.add_patch(patches.FancyArrowPatch(tuple(e["de"]), tuple(e["a"]), **kw))
            used.add({"passe": "Passe/ballon", "retour": "Retour", "rotation": "Rotation"}.get(st, "Déplacement"))
            if e.get("label"):
                mx, my = (e["de"][0] + e["a"][0]) / 2, (e["de"][1] + e["a"][1]) / 2
                ax.text(mx, my + 2, e["label"], ha="center", fontsize=7.5, weight="bold", color=NAVY)
        elif t == "eleves":
            c = COUL.get(e.get("couleur", "bleu"), "#1f5fd6")
            for (px, py) in _eleves_positions(e): ax.add_patch(patches.Circle((px, py), 1.6, fc=c, ec="white", lw=.4))
            used.add("Élèves")
            if e.get("label"): ax.text(e["x"], e["y"] - (e.get("largeur", 20) / 2 + 3 if e.get("disposition") == "colonne" else 4.5), e["label"], ha="center", fontsize=8, weight="bold", color=c)
        elif t == "prof":
            ax.add_patch(patches.Circle((e["x"], e["y"]), 2.4, fc=RED, ec="white", lw=.6))
            ax.text(e["x"], e["y"], "P", ha="center", va="center", fontsize=6, color="white", weight="bold"); used.add("Prof")
        elif t == "plot":
            ax.add_patch(patches.RegularPolygon((e["x"], e["y"]), 3, radius=1.8, fc="#f08c00", ec="#9a5a00", lw=.4)); used.add("Plot")
        elif t == "coupelles":
            for p in e["points"]: ax.add_patch(patches.Circle(tuple(p), 0.9, fc=YEL, ec="#9a7a00", lw=.4))
            used.add("Coupelle")
        elif t == "cerceau":
            ax.add_patch(patches.Circle((e["x"], e["y"]), 2.2, fc="none", ec="#2a9d4b", lw=1.2)); used.add("Cerceau")
        elif t == "ballon":
            ax.add_patch(patches.Circle((e["x"], e["y"]), 1.3, fc="white", ec="#333", lw=.6)); used.add("Ballon")
        elif t == "haie":
            ax.plot([e["x"], e["x"]], [e["y"] - 2.5, e["y"] + 2.5], color="#333", lw=2); used.add("Haie/obstacle")
        elif t == "texte":
            ax.text(e["x"], e["y"], e["texte"], ha="center", va="center", fontsize=e.get("taille", 8), color=NAVY, weight="bold")
    fig.savefig(chemin, bbox_inches="tight", pad_inches=.02); plt.close(fig)
    return used

# ---------------------------------------------------------------- texte
def logo_html(E, h):
    return f'<div style="flex:0 0 auto"><img src="{E["logo"]}" style="height:{h}mm"></div>' if E.get("logo") else ""

def nom_filigrane(p):
    return re.sub(r"\s*\(.*?\)", "", p).upper()

def fmt(t):
    if t is None: return ""
    if isinstance(t, list): t = "\n".join("• " + str(x) for x in t)
    s = html.escape(str(t))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return s.replace("\n", "<br>")

def plain_runs(t):
    """[(texte, gras)] pour Word."""
    if t is None: return [("", False)]
    if isinstance(t, list): t = "\n".join("• " + str(x) for x in t)
    out = []
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", str(t))):
        if part: out.append((part, i % 2 == 1))
    return out or [("", False)]

# ---------------------------------------------------------------- HTML / PDF
CSS = """
@page { size: A4 landscape; margin: 9mm 9mm 13mm 9mm;
  @bottom-left { content: string(pied); font: 7.5pt 'DejaVu Sans'; color:#555; }
  @bottom-right { content: "Page " counter(page) " / " counter(pages); font: 7.5pt 'DejaVu Sans'; color:#555; } }
body { font-family: 'DejaVu Sans', sans-serif; font-size: 7.6pt; color:#1b1b1b; margin:0; }
.wm { position: fixed; top: 42%; left: 8%; width: 84%; text-align:center; transform: rotate(-24deg);
  font-size: 54pt; font-weight: bold; color: rgba(11,122,62,0.10); letter-spacing: 6pt; white-space: nowrap; z-index:-1; }
.pied { string-set: pied content(); height:0; overflow:hidden; font-size:0; }
.nouvelle { page-break-before: always; }
.carte { border:1.3px solid #0f1b2d; border-radius:6px; overflow:hidden; margin-bottom:5px; }
.drapeau { display:flex; height:4px; } .drapeau span { flex:1; } .drapeau .v{background:#0b7a3e} .drapeau .j{background:#f4c300} .drapeau .r{background:#c8102e}
.ent { display:flex; padding:5px 8px; gap:8px; align-items:flex-start; }
.ent .g { flex:1.1; } .ent .m { flex:2; text-align:center; } .ent .d { flex:1.2; text-align:right; }
.ent .m.f { text-align:left; }
.badge { display:inline-block; background:#0b7a3e; color:#fff; font-weight:bold; border-radius:9px; padding:1px 8px; font-size:7pt; }
.titre { font-size:10.5pt; font-weight:bold; color:#0f1b2d; margin-top:2px; }
.sous { font-size:7.4pt; color:#333; }
.ent b { color:#0f1b2d; }
.bande { background:#eef7f1; border-top:1px solid #cfe5d7; padding:3px 8px; font-size:7.2pt; display:flex; justify-content:space-between; }
.enchain { background:#eef7f1; border-top:1px solid #cfe5d7; padding:3px 8px; font-size:7.3pt; }
.enchain .badge { margin-right:6px; }
.sec { page-break-after: avoid; background:#0f1b2d; color:#fff; font-weight:bold; font-size:8.6pt; letter-spacing:.4pt; padding:4px 8px; border-radius:4px; margin:6px 0 4px; }
.blocs { display:flex; gap:6px; }
.bloc { flex:1; border:1px solid #d9e1ea; border-radius:5px; padding:4px 6px; background:#fbfcfe; }
.bloc h4 { margin:0 0 2px; font-size:7.3pt; color:#0f1b2d; text-transform:uppercase; }
.para { border:1px solid #d9e1ea; border-radius:5px; padding:4px 7px; background:#f7fbf8; }
.oti { border:1.5px solid #0b7a3e; border-radius:5px; padding:4px 7px; background:#eef7f1; margin-bottom:4px; }
table { width:100%; border-collapse:collapse; }
table.g th { background:#e9eef4; color:#0f1b2d; text-align:left; font-size:7.2pt; padding:3px 4px; border:1px solid #cdd6e0; }
table.g tr { page-break-inside: avoid; }
table.g td { border:1px solid #d9e1ea; padding:3px 4px; vertical-align:top; }
table.g td.bar { text-align:center; font-weight:bold; color:#0b7a3e; white-space:nowrap; }
.obj { border:1px solid #d9e1ea; border-radius:5px; padding:3px 7px; margin-bottom:4px; background:#fbfcfe; font-size:7.4pt; }
table.f thead th { background:#0f1b2d; color:#fff; font-size:6.9pt; padding:3px 3px; text-align:left; border:1px solid #0f1b2d; }
table.f td { border:1px solid #cfd8e2; padding:2px 3px; vertical-align:top; font-size:6.9pt; line-height:1.18; }
table.f td.ph { font-weight:bold; color:#0f1b2d; background:#f2f5f9; width:8%; }
table.f td.do { text-align:center; font-weight:bold; }
table.f td.co { color:#8b1020; }
table.f td.fo img { width:auto; max-width:100%; height:23mm; display:block; margin:0 auto 2px; }
table.f tr { page-break-inside: avoid; }
table.f td.enc { background:#f3faf5; }
.keep { page-break-inside: avoid; }
.obs { margin-top:4px; font-size:7pt; color:#444; }
table.an td { height:13px; }
.visa { display:flex; justify-content:space-between; margin-top:8px; font-size:7.5pt; }
.sec::before { content:"■ "; color:#f4c300; }
table.g tr:nth-child(even) td { background:#f6f9fc; }
table.f td.do { color:#0b7a3e; }
table.f td.co::before { content:"▶ "; color:#c8102e; font-size:6pt; }
.garde { height:178mm; border:2px solid #0f1b2d; border-radius:10px; overflow:hidden; display:flex; flex-direction:column; }
.garde .drapeau { height:9px; }
.garde .haut { display:flex; justify-content:space-between; padding:10px 16px; font-size:9pt; }
.garde .centre { flex:1; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; padding:0 30px; }
.garde .etoile { font-size:28pt; color:#0b7a3e; }
.garde .t1 { font-size:13pt; letter-spacing:3pt; color:#0b7a3e; font-weight:bold; }
.garde .t2 { font-size:30pt; font-weight:bold; color:#0f1b2d; margin:6px 0 4px; }
.garde .t3 { font-size:12pt; color:#333; }
.garde .oc { margin-top:14px; border:1.5px solid #0b7a3e; background:#eef7f1; border-radius:8px; padding:8px 14px; font-size:9pt; max-width:210mm; }
.garde .bas { display:flex; justify-content:space-between; gap:12px; padding:10px 16px; background:#0f1b2d; color:#fff; font-size:9pt; }
.garde .bas b { color:#f4c300; }
"""
PHASE_COUL = [("#1f5fd6", "#eaf1fd"), ("#e07b00", "#fff3e3"), ("#0b7a3e", "#e8f5ee"), ("#7b2cbf", "#f3ebfb")]
COLS = [("PHASES", 8), ("1. INTENTIONS ÉDUCATIVES", 12), ("2. OBJECTIFS OPÉRATIONNELS", 12),
        ("3. SITUATIONS PÉDAGOGIQUES", 21), ("4. FORMATIONS / ÉVOLUTIONS", 17), ("5. CRITÈRES DE RÉUSSITE", 11),
        ("6. DOSAGE", 6), ("7. CONSIGNES", 13)]

def en_tete_cycle(E, sous_titre):
    return f"""<div class="carte"><div class="drapeau"><span class="v"></span><span class="j"></span><span class="r"></span></div><div class="ent">
{logo_html(E, 15)}<div class="g"><b>RÉPUBLIQUE DU SÉNÉGAL</b><br><i>Un Peuple – Un But – Une Foi</i><br><b>Ministère de l'Éducation Nationale</b><br>
IA : <b>{fmt(E['ia'])}</b> • IEF : <b>{fmt(E['ief'])}</b></div>
<div class="m"><span class="badge">{fmt(sous_titre)}</span><div class="titre">{fmt(E['apsa']).upper()}</div>
<div class="sous">Année scolaire : {fmt(E.get('annee_scolaire',''))}</div></div>
<div class="d"><b>{fmt(E['etablissement'])}</b><br>Professeur : <b>{fmt(E['professeur'])}</b><br>
Classe : <b>{fmt(E['classe'])}</b> ({fmt(E['effectif'])} élèves : {fmt(E['garcons'])} G / {fmt(E['filles'])} F)<br>
Cycle : <b>{fmt(E['nb_seances'])} séances × {fmt(E['duree'])}</b></div></div>
<div class="bande"><span><b>Domaine I.O. :</b> {fmt(E.get('domaine_io',''))}</span><span><b>Matériel :</b> {fmt(E['materiel'])}</span></div></div>"""

LEG = {"Prof": '<span style="color:#c8102e">●</span> Professeur', "Élèves": '<span style="color:#1f5fd6">●</span> Élèves',
  "Plot": '<span style="color:#f08c00">▲</span> Plot', "Coupelle": '<span style="color:#e0b000">●</span> Coupelle',
  "Tapis": '<span style="color:#8fb8e8">■</span> Tapis', "Cerceau": '<span style="color:#2a9d4b">○</span> Cerceau',
  "Ballon": '○ Ballon', "Haie/obstacle": '<b>|</b> Haie / obstacle', "Déplacement": '<span style="color:#0f1b2d">→</span> Déplacement',
  "Passe/ballon": '<span style="color:#d62828">⇢</span> Passe / trajet du ballon', "Retour": '<span style="color:#666">⇢</span> Retour',
  "Rotation": '<span style="color:#7b2cbf">↻</span> Rotation des groupes'}

def blocs(lst):
    return '<div class="blocs">' + "".join(f'<div class="bloc"><h4>{fmt(b.get("titre",""))}</h4>{fmt(b.get("texte",""))}</div>' for b in lst) + "</div>"

def html_document(D, imgdir):
    E, P, S = D["entete"], D["projet_cycle"], D["seances"]
    n = int(E.get("nb_seances", len(S))); apsa = E["apsa"]
    h = [f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="wm">{fmt(nom_filigrane(E["professeur"]))}</div>']
    h.append(f'<div class="pied">Projet de cycle {fmt(apsa)} — {fmt(E["classe"])} | {fmt(E["etablissement"])} | {fmt(E["professeur"])}</div>')
    h.append(f'''<div class="garde"><div class="drapeau"><span class="v"></span><span class="j"></span><span class="r"></span></div>
<div class="haut"><div><b>RÉPUBLIQUE DU SÉNÉGAL</b><br><i>Un Peuple – Un But – Une Foi</i><br>Ministère de l'Éducation Nationale</div>
<div style="text-align:right">IA : <b>{fmt(E['ia'])}</b><br>IEF : <b>{fmt(E['ief'])}</b><br><b>{fmt(E['etablissement'])}</b></div></div>
<div class="centre">{(f'<img src="{E["logo"]}" style="height:36mm;margin-bottom:6px">' if E.get("logo") else '<div class="etoile">★</div>')}<div class="t1">PROJET PÉDAGOGIQUE DE CYCLE ET FICHES DE SÉANCE</div>
<div class="t2">{fmt(apsa).upper()}</div><div class="t3">Classe de <b>{fmt(E['classe'])}</b> · {fmt(E['effectif'])} élèves ({fmt(E['garcons'])} G / {fmt(E['filles'])} F) · {fmt(E['nb_seances'])} séances × {fmt(E['duree'])}</div>
<div class="oc"><b>Objectif du cycle :</b> {fmt(P['objectif_cycle'])}</div></div>
<div class="bas"><span>Professeur : <b>{fmt(E['professeur'])}</b></span><span>Année scolaire : <b>{fmt(E.get('annee_scolaire',''))}</b></span><span>Contenu : projet de cycle · {n} fiches de séance{' · annexes' if D.get('annexes') else ''}</span></div></div>''')
    h.append('<div class="nouvelle"></div>')
    h.append(en_tete_cycle(E, "PROJET PÉDAGOGIQUE DE CYCLE"))
    h.append(f'<div class="sec">I. ANALYSE DE L\'ACTIVITÉ ({fmt(apsa).upper()})</div>' + blocs(P["analyse"]))
    h.append(f'<div class="sec">II. CARACTÉRISTIQUES (GÉNÉRALES ET OBSERVÉES) ET BESOINS DES ÉLÈVES ({fmt(E["classe"]).upper()})</div>' + blocs(P["caracteristiques"]))
    h.append(f'<div class="sec">III. CONSÉQUENCES PÉDAGOGIQUES</div><div class="para">{fmt(P["consequences"])}</div>')
    h.append(f'<div class="sec">IV. RESSOURCES ET CONTRAINTES</div><div class="para">{fmt(P["ressources"])}</div>')
    h.append('<div class="sec">V. OBJECTIFS DU CYCLE ET DES SÉANCES</div>')
    if P.get("objectif_general"): h.append(f'<div class="obj"><b>Objectif général (I.O.) :</b> {fmt(P["objectif_general"])}</div>')
    h.append(f'<div class="oti"><b>OBJECTIF DU CYCLE :</b> {fmt(P["objectif_cycle"])}</div>')
    h.append('<table class="g"><tr><th style="width:9%">Séance</th><th style="width:28%">Thème / Nature</th><th>Objectif de la séance</th></tr>')
    for r in P["progression"]:
        h.append(f'<tr><td><b>Séance {r["seance"]}/{n}</b></td><td>{fmt(r.get("theme",""))}</td><td>{fmt(r["objectif"])}</td></tr>')
    h.append('</table>')
    h.append('<div class="keep"><div class="sec">VI. GRILLE D\'ÉVALUATION SOMMATIVE (/20 POINTS)</div><table class="g"><tr><th style="width:24%">Domaine / Critère</th><th style="width:8%">Barème</th><th>Indicateurs, niveaux de maîtrise et barème chiffré</th></tr>')
    for r in P["evaluation"]:
        h.append(f'<tr><td><b>{fmt(r["domaine"])}</b></td><td class="bar">{fmt(r["bareme"])}</td><td>{fmt(r["indicateurs"])}</td></tr>')
    h.append('</table></div>')
    if P.get("evaluation_note"): h.append(f'<div class="obs">{fmt(P["evaluation_note"])}</div>')
    h.append('<div class="keep"><div class="sec">VII. GRILLE D\'OBSERVATION ET DE REMÉDIATION</div><table class="g"><tr><th>Habiletés</th><th>Critères de réussite</th><th>Erreurs fréquentes</th><th>Remédiations</th></tr>')
    for r in P["observation"]:
        h.append(f'<tr><td><b>{fmt(r["habilete"])}</b></td><td>{fmt(r["criteres"])}</td><td>{fmt(r["erreurs"])}</td><td>{fmt(r["remediations"])}</td></tr>')
    h.append('</table></div>')
    for s in S:
        k = s["numero"]
        h.append(f'<div class="nouvelle"></div><div class="pied">Fiche pédagogique {fmt(apsa)} — Séance {k}/{n} | {fmt(E["classe"])} | {fmt(E["professeur"])}</div>')
        h.append(f"""<div class="carte"><div class="drapeau"><span class="v"></span><span class="j"></span><span class="r"></span></div><div class="ent">
{logo_html(E, 11)}<div class="g"><b>MEN SÉNÉGAL • IA {fmt(E['ia']).upper()}</b><br>IEF : <b>{fmt(E['ief'])}</b><br>{fmt(E['etablissement'])}</div>
<div class="m f"><span class="badge">FICHE DE SÉANCE N° {k} / {n}</span> <b style="font-size:9pt">{fmt(apsa).upper()}</b><br>
<b>Thème :</b> {fmt(s.get('theme',''))}<br><b>Objectif de la séance :</b> {fmt(s['objectif'])}</div>
<div class="d"><b>{fmt(E['professeur'])}</b><br>Classe : <b>{fmt(E['classe'])}</b> ({fmt(E['effectif'])} él. : {fmt(E['garcons'])} G / {fmt(E['filles'])} F)<br>
Durée : <b>{fmt(s.get('duree', E['duree']))}</b><br>Matériel : {fmt(s.get('materiel', E['materiel']))}</div></div>
<div class="enchain"><b>Objectif du cycle :</b> {fmt(P['objectif_cycle'])}</div>""")
        if s.get("enchainement"):
            h.append(f'<div class="enchain"><span class="badge">CPS 2E ÉD.</span><b>Mini-enchaînement cumulatif obligatoire :</b> {fmt(s["enchainement"])}</div>')
        legende = set()
        h.append('</div><table class="f"><thead><tr>' + "".join(f'<th style="width:{w}%">{c}</th>' for c, w in COLS) + '</tr></thead><tbody>')
        for pi, ph in enumerate(s["phases"]):
            lignes = ph["lignes"]
            for li, L in enumerate(lignes):
                img = ""
                if L.get("schema"):
                    fn = f"s{k}_p{pi}_l{li}.png"; legende |= dessiner_schema(L["schema"], os.path.join(imgdir, fn))
                    img = f'<img src="{os.path.join(imgdir, fn)}">'
                cls = ' class="enc"' if L.get("enchainement") else ""
                h.append("<tr>")
                if li == 0:
                    nom = f'{pi+1}. {fmt(ph["nom"]).upper()}' + (f'<br><span style="font-weight:normal">({fmt(ph["sous_titre"])})</span>' if ph.get("sous_titre") else "")
                    nom += f'<br><span style="font-weight:normal;color:#555">{ph["duree_min"]} min</span>' if ph.get("duree_min") else ""
                    fc, bc = PHASE_COUL[pi % 4]
                    h.append(f'<td class="ph" rowspan="{len(lignes)}" style="background:{bc};color:{fc};border-left:4px solid {fc}">{nom}</td>')
                h.append(f'<td{cls}>{fmt(L.get("intentions"))}</td><td{cls}>{fmt(L.get("objectifs"))}</td><td{cls}>{fmt(L.get("situations"))}</td>'
                         f'<td class="fo">{img}{fmt(L.get("formations"))}</td><td{cls}>{fmt(L.get("criteres"))}</td>'
                         f'<td class="do">{fmt(L.get("dosage"))}</td><td class="co">{fmt(L.get("consignes"))}</td></tr>')
        h.append('</tbody></table>')
        if legende: h.append('<div class="obs"><b>Légende des schémas :</b> ' + "   ".join(LEG[x] for x in LEG if x in legende) + '</div>')
        h.append('<div class="obs">Observations : ' + "." * 230 + '</div>')
    for a in D.get("annexes", []):
        h.append(f'<div class="nouvelle"></div><div class="pied">{fmt(a["titre"])} — {fmt(E["classe"])} | {fmt(E["professeur"])}</div>')
        h.append(f'<div class="carte"><div class="drapeau"><span class="v"></span><span class="j"></span><span class="r"></span></div><div class="ent">{logo_html(E, 13)}<div class="g"><b>{fmt(E["etablissement"])}</b><br>IA : {fmt(E["ia"])} • IEF : {fmt(E["ief"])}</div>'
                 f'<div class="m"><span class="badge">ANNEXE</span><div class="titre">{fmt(a["titre"])}</div></div><div class="d">Classe : <b>{fmt(E["classe"])}</b><br>{fmt(apsa)}</div></div></div>')
        if a.get("intro"): h.append(f'<div class="para">{fmt(a["intro"])}</div><br>')
        T = a.get("tableau")
        if T:
            h.append('<table class="g an"><tr>' + "".join(f"<th>{fmt(c)}</th>" for c in T["colonnes"]) + "</tr>")
            for r in T.get("lignes", []): h.append("<tr>" + "".join(f"<td>{fmt(c)}</td>" for c in r) + "</tr>")
            for i in range(T.get("lignes_vides", 0)):
                h.append("<tr>" + "".join(f"<td>{(str(i + 1 + len(T.get('lignes', []))).zfill(2) if j == 0 and T.get('numeroter') else '')}</td>" for j in range(len(T["colonnes"]))) + "</tr>")
            h.append("</table>")
        if a.get("texte_fin"): h.append(f'<div class="obs">{fmt(a["texte_fin"])}</div>')
        h.append(f'<div class="visa"><span>Visa du Professeur d\'EPS : <b>{fmt(E["professeur"])}</b></span><span>Visa du Coordonnateur EPS / Chef d\'établissement : ....................................</span></div>')
    h.append("</body></html>")
    return "".join(h)

# ---------------------------------------------------------------- WORD
def construire_docx(D, imgdir, chemin):
    from docx import Document
    from docx.shared import Pt, Mm, RGBColor
    from docx.enum.section import WD_ORIENT, WD_SECTION
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement, parse_xml
    E, P, S = D["entete"], D["projet_cycle"], D["seances"]; n = int(E.get("nb_seances", len(S))); apsa = E["apsa"]
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(8)
    st.paragraph_format.space_after = Pt(1); st.paragraph_format.space_before = Pt(0)

    def widths(t, mm):
        t.autofit = False
        grid = t._tbl.tblGrid
        for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
            if i < len(mm): gc.set(qn("w:w"), str(int(mm[i] * 56.7)))
        for row in t.rows:
            for i, w in enumerate(mm): row.cells[i].width = Mm(w)

    def shade(cell, hexc):
        tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
        s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexc); tcPr.append(s)

    def write(cell_or_par, t, bold=False, color=None, size=None, align=None):
        p = cell_or_par.paragraphs[0] if hasattr(cell_or_par, "paragraphs") else cell_or_par
        if align: p.alignment = align
        for txt, b in plain_runs(t):
            for j, line in enumerate(txt.split("\n")):
                if j: p.add_run().add_break()
                r = p.add_run(line); r.bold = bold or b
                if color: r.font.color.rgb = RGBColor.from_string(color)
                if size: r.font.size = Pt(size)
        return p

    def setup(sec, pied):
        sec.orientation = WD_ORIENT.LANDSCAPE; sec.page_width, sec.page_height = Mm(297), Mm(210)
        for m in ("left_margin", "right_margin"): setattr(sec, m, Mm(9))
        sec.top_margin, sec.bottom_margin = Mm(9), Mm(12)
        sec.footer.is_linked_to_previous = False; sec.header.is_linked_to_previous = False
        f = sec.footer.paragraphs[0]; f.text = ""
        r = f.add_run(pied + "    —    Page "); r.font.size = Pt(7)
        for code in ("PAGE",):
            r1 = f.add_run(); r1.font.size = Pt(7)
            for tag, txt in (("begin", None), (None, code), ("end", None)):
                if tag:
                    el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), tag); r1._r.append(el)
                else:
                    el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = txt; r1._r.append(el)
        hp = sec.header.paragraphs[0]; hp.text = ""
        filigrane_image(hp)
        return
        wm = (f'<w:r xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:v="urn:schemas-microsoft-com:vml" '
              f'xmlns:o="urn:schemas-microsoft-com:office:office"><w:pict><v:shape id="wm{id(sec)}" type="#_x0000_t136" '
              f'style="position:absolute;margin-left:0;margin-top:0;width:620pt;height:90pt;rotation:336;z-index:-251654144;'
              f'mso-position-horizontal:center;mso-position-horizontal-relative:margin;mso-position-vertical:center;mso-position-vertical-relative:margin" '
              f'fillcolor="#0f1b2d" stroked="f"><v:fill opacity="5%"/><v:textpath style="font-family:Arial;font-size:1pt;font-weight:bold" '
              f'string="{html.escape(nom_filigrane(E["professeur"]))}"/></v:shape></w:pict></w:r>')
        hp._p.append(parse_xml(wm))

    wm_png = os.path.join(imgdir, "_filigrane.png")
    if not os.path.exists(wm_png):
        from PIL import Image, ImageDraw, ImageFont
        txt = nom_filigrane(E["professeur"])
        try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 150)
        except Exception: font = ImageFont.load_default()
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        x0, y0, x1, y1 = tmp.textbbox((0, 0), txt, font=font)
        im = Image.new("RGBA", (x1 - x0 + 60, y1 - y0 + 60), (255, 255, 255, 0))
        ImageDraw.Draw(im).text((30 - x0, 30 - y0), txt, font=font, fill=(11, 122, 62, 34))
        im.rotate(24, expand=True).save(wm_png)

    def filigrane_image(par):
        run = par.add_run(); run.add_picture(wm_png, width=Mm(230))
        inline = run._r.find(".//" + qn("wp:inline"))
        ext = inline.find(qn("wp:extent")); cx, cy = ext.get("cx"), ext.get("cy")
        graphic = inline.find(qn("a:graphic"))
        docpr = inline.find(qn("wp:docPr"))
        anchor = parse_xml(
            '<wp:anchor xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
            'distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="0" behindDoc="1" locked="1" layoutInCell="1" allowOverlap="1">'
            '<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:align>center</wp:align></wp:positionH>'
            '<wp:positionV relativeFrom="page"><wp:align>center</wp:align></wp:positionV>'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/></wp:anchor>')
        anchor.append(docpr)
        anchor.append(parse_xml('<wp:cNvGraphicFramePr xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"/>'))
        anchor.append(graphic)
        inline.getparent().replace(inline, anchor)

    def bandeau(texte):
        t = doc.add_table(rows=1, cols=1); c = t.cell(0, 0); shade(c, "0F1B2D")
        write(c, texte, bold=True, color="FFFFFF", size=8.5)

    def table(entetes, lignes, largeurs=None, entete_fill="E9EEF4", entete_col="0F1B2D"):
        t = doc.add_table(rows=1, cols=len(entetes)); t.style = "Table Grid"
        for i, x in enumerate(entetes):
            shade(t.rows[0].cells[i], entete_fill); write(t.rows[0].cells[i], x, bold=True, color=entete_col, size=7.5)
        trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
        for L in lignes:
            cells = t.add_row().cells
            for i, x in enumerate(L): write(cells[i], x)
        widths(t, largeurs or [279 / len(entetes)] * len(entetes))
        return t

    def entete_tab(gauche, milieu, droite):
        t = doc.add_table(rows=1, cols=3); t.style = "Table Grid"
        for i, x in enumerate((gauche, milieu, droite)):
            write(t.cell(0, i), x, align=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT][i])
        widths(t, [70, 140, 69])
        if E.get("logo"):
            t.cell(0, 0).paragraphs[0].insert_paragraph_before().add_run().add_picture(E["logo"], height=Mm(11))
        return t

    setup(doc.sections[0], f"{E['etablissement']} | {E['classe']} | {E['professeur']}")
    g = doc.add_table(rows=1, cols=1); gc = g.cell(0, 0); shade(gc, "EEF7F1"); widths(g, [279])
    write(gc, f"RÉPUBLIQUE DU SÉNÉGAL — Un Peuple – Un But – Une Foi\nMinistère de l'Éducation Nationale   •   IA : {E['ia']}   •   IEF : {E['ief']}\n{E['etablissement']}", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    if E.get("logo"):
        lp = doc.add_paragraph(); lp.alignment = WD_ALIGN_PARAGRAPH.CENTER; lp.add_run().add_picture(E["logo"], height=Mm(32))
    for txt, sz, col in [("" if E.get("logo") else "\n\n★", 28, "0B7A3E"), ("PROJET PÉDAGOGIQUE DE CYCLE & FICHES DE SÉANCE", 14, "0B7A3E"), (apsa.upper(), 30, "0F1B2D"),
                         (f"Classe de {E['classe']} · {E['effectif']} élèves ({E['garcons']} G / {E['filles']} F) · {E['nb_seances']} séances × {E['duree']}", 12, "333333"),
                         (f"\nObjectif du cycle : {P['objectif_cycle']}", 10, "0B7A3E"),
                         (f"\n\nProfesseur : {E['professeur']}      Année scolaire : {E.get('annee_scolaire','')}", 12, "0F1B2D")]:
        write(doc.add_paragraph(), txt, bold=True, color=col, size=sz, align=WD_ALIGN_PARAGRAPH.CENTER)
    sec0 = doc.add_section(WD_SECTION.NEW_PAGE); setup(sec0, f"Projet de cycle {apsa} — {E['classe']} | {E['etablissement']} | {E['professeur']}")
    entete_tab(f"**RÉPUBLIQUE DU SÉNÉGAL**\nUn Peuple – Un But – Une Foi\n**Ministère de l'Éducation Nationale**\nIA : **{E['ia']}** • IEF : **{E['ief']}**",
               f"**PROJET PÉDAGOGIQUE DE CYCLE**\n**{apsa.upper()}**\nAnnée scolaire : {E.get('annee_scolaire','')}\nDomaine I.O. : {E.get('domaine_io','')}",
               f"**{E['etablissement']}**\nProfesseur : **{E['professeur']}**\nClasse : **{E['classe']}** ({E['effectif']} élèves : {E['garcons']} G / {E['filles']} F)\nCycle : **{E['nb_seances']} séances × {E['duree']}**\nMatériel : {E['materiel']}")
    def sec_blocs(titre, lst):
        bandeau(titre); t = doc.add_table(rows=1, cols=len(lst)); t.style = "Table Grid"
        for i, b in enumerate(lst): write(t.cell(0, i), (f"**{b['titre'].upper()}**\n" if b.get("titre") else "") + str(b.get("texte", "")))
        widths(t, [279 / len(lst)] * len(lst))
    sec_blocs(f"I. ANALYSE DE L'ACTIVITÉ ({apsa.upper()})", P["analyse"])
    sec_blocs(f"II. CARACTÉRISTIQUES (GÉNÉRALES ET OBSERVÉES) ET BESOINS DES ÉLÈVES", P["caracteristiques"])
    sec_blocs("III. CONSÉQUENCES PÉDAGOGIQUES", [{"titre": "", "texte": P["consequences"] if isinstance(P["consequences"], str) else "\n".join("• " + x for x in P["consequences"])}])
    sec_blocs("IV. RESSOURCES ET CONTRAINTES", [{"titre": "", "texte": P["ressources"] if isinstance(P["ressources"], str) else "\n".join("• " + x for x in P["ressources"])}])
    bandeau("V. OBJECTIFS DU CYCLE ET DES SÉANCES")
    if P.get("objectif_general"): write(doc.add_paragraph(), f"**Objectif général (I.O.) :** {P['objectif_general']}")
    write(doc.add_paragraph(), f"**OBJECTIF DU CYCLE :** {P['objectif_cycle']}", color="0B7A3E")
    table(["Séance", "Thème / Nature", "Objectif de la séance"], [[f"Séance {r['seance']}/{n}", r.get("theme", ""), r["objectif"]] for r in P["progression"]], [25, 75, 179])
    bandeau("VI. GRILLE D'ÉVALUATION SOMMATIVE (/20 POINTS)")
    table(["Domaine / Critère", "Barème", "Indicateurs, niveaux de maîtrise et barème chiffré"], [[r["domaine"], r["bareme"], r["indicateurs"]] for r in P["evaluation"]], [65, 22, 192])
    if P.get("evaluation_note"): write(doc.add_paragraph(), P["evaluation_note"], size=7)
    bandeau("VII. GRILLE D'OBSERVATION ET DE REMÉDIATION")
    table(["Habiletés", "Critères de réussite", "Erreurs fréquentes", "Remédiations"], [[r["habilete"], r["criteres"], r["erreurs"], r["remediations"]] for r in P["observation"]], [50, 76, 76, 77])

    W = [22, 33, 33, 59, 47, 31, 17, 37]
    for s in S:
        k = s["numero"]
        sec = doc.add_section(WD_SECTION.NEW_PAGE); setup(sec, f"Fiche pédagogique {apsa} — Séance {k}/{n} | {E['classe']} | {E['professeur']}")
        entete_tab(f"**MEN SÉNÉGAL • IA {E['ia'].upper()}**\nIEF : **{E['ief']}**\n{E['etablissement']}",
                   f"**FICHE DE SÉANCE N° {k} / {n} — {apsa.upper()}**\n**Thème :** {s.get('theme','')}\n**Objectif de la séance :** {s['objectif']}",
                   f"**{E['professeur']}**\nClasse : **{E['classe']}** ({E['effectif']} él. : {E['garcons']} G / {E['filles']} F)\nDurée : **{s.get('duree', E['duree'])}**\nMatériel : {s.get('materiel', E['materiel'])}")
        p = doc.add_paragraph(); write(p, f"**Objectif du cycle :** {P['objectif_cycle']}", size=7.5)
        if s.get("enchainement"): write(doc.add_paragraph(), f"**CPS 2e éd. — Mini-enchaînement cumulatif obligatoire :** {s['enchainement']}", color="0B7A3E")
        leg = set()
        t = doc.add_table(rows=1, cols=8); t.style = "Table Grid"
        for i, (c, _) in enumerate(COLS):
            shade(t.rows[0].cells[i], "0F1B2D"); write(t.rows[0].cells[i], c, bold=True, color="FFFFFF", size=6.8)
        trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
        for pi, ph in enumerate(s["phases"]):
            first = None
            for li, L in enumerate(ph["lignes"]):
                cells = t.add_row().cells
                if li == 0:
                    first = cells[0]; fc, bc = PHASE_COUL[pi % 4]; shade(first, bc[1:].upper())
                    write(first, f"**{pi+1}. {ph['nom'].upper()}**" + (f"\n({ph['sous_titre']})" if ph.get("sous_titre") else "") + (f"\n{ph['duree_min']} min" if ph.get("duree_min") else ""))
                else:
                    first = first.merge(cells[0])
                vals = [L.get("intentions"), L.get("objectifs"), L.get("situations"), None, L.get("criteres"), L.get("dosage"), L.get("consignes")]
                for i, v in enumerate(vals, start=1):
                    if i == 4:
                        if L.get("schema"):
                            fn = os.path.join(imgdir, f"s{k}_p{pi}_l{li}.png")
                            leg |= dessiner_schema(L["schema"], fn)
                            cells[4].paragraphs[0].add_run().add_picture(fn, height=Mm(21))
                            write(cells[4].add_paragraph(), L.get("formations"), size=7)
                        else: write(cells[4], L.get("formations"), size=7)
                    else:
                        write(cells[i], v, color="8B1020" if i == 7 else None, bold=(i == 6), size=7,
                              align=WD_ALIGN_PARAGRAPH.CENTER if i == 6 else None)
        widths(t, W)
        if leg:
            txt = {"Prof": "● rouge = Professeur", "Élèves": "● = Élèves", "Plot": "▲ = Plot", "Coupelle": "● jaune = Coupelle", "Tapis": "■ = Tapis",
                   "Cerceau": "○ vert = Cerceau", "Ballon": "○ = Ballon", "Haie/obstacle": "| = Haie/obstacle", "Déplacement": "→ = Déplacement",
                   "Passe/ballon": "⇢ rouge = Passe", "Retour": "⇢ gris = Retour", "Rotation": "↻ violet = Rotation"}
            write(doc.add_paragraph(), "**Légende des schémas :** " + "   ".join(txt[x] for x in txt if x in leg), size=7)
        write(doc.add_paragraph(), "Observations : " + "." * 200, size=7)
    for a in D.get("annexes", []):
        sec = doc.add_section(WD_SECTION.NEW_PAGE); setup(sec, f"{a['titre']} — {E['classe']} | {E['professeur']}")
        entete_tab(f"**{E['etablissement']}**\nIA : {E['ia']} • IEF : {E['ief']}", f"**ANNEXE**\n**{a['titre']}**", f"Classe : **{E['classe']}**\n{apsa}")
        if a.get("intro"): write(doc.add_paragraph(), a["intro"])
        T = a.get("tableau")
        if T:
            lignes = [list(map(str, r)) for r in T.get("lignes", [])]
            for i in range(T.get("lignes_vides", 0)):
                lignes.append([(str(i + 1 + len(T.get("lignes", []))).zfill(2) if (j == 0 and T.get("numeroter")) else "") for j in range(len(T["colonnes"]))])
            table(T["colonnes"], lignes)
        if a.get("texte_fin"): write(doc.add_paragraph(), a["texte_fin"], size=7)
        write(doc.add_paragraph(), f"\nVisa du Professeur d'EPS : **{E['professeur']}**          Visa du Coordonnateur EPS / Chef d'établissement : ........................")
    doc.save(chemin)

# ---------------------------------------------------------------- main
def main():
    src, out = sys.argv[1], sys.argv[2]
    D = json.load(open(src, encoding="utf-8"))
    os.makedirs(out, exist_ok=True); imgdir = os.path.abspath(os.path.join(out, "_schemas")); os.makedirs(imgdir, exist_ok=True)
    E = D["entete"]
    if E.get("logo"): E["logo"] = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(src)), E["logo"]))
    import unicodedata
    nom = unicodedata.normalize("NFKD", f"Projet_Cycle_{E['apsa']}_{E['classe']}").encode("ascii", "ignore").decode()
    base = re.sub(r"[^A-Za-z0-9_-]+", "_", nom).strip("_")
    from weasyprint import HTML
    page = html_document(D, imgdir)
    open(os.path.join(out, base + ".html"), "w", encoding="utf-8").write(page)
    HTML(string=page, base_url=out).write_pdf(os.path.join(out, base + ".pdf"))
    construire_docx(D, imgdir, os.path.join(out, base + ".docx"))
    print(os.path.join(out, base + ".pdf")); print(os.path.join(out, base + ".docx"))

if __name__ == "__main__":
    main()
