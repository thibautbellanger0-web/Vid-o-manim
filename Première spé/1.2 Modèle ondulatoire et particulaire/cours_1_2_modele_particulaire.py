from manim import *
import math

# =====================================================================
#  BOÎTE À OUTILS – vidéos de correction et de cours (Manim Community 0.22, rendu sur GitHub)
#  Charte 3Blue1Brown (style-3b1b.md) : self.designer, self.grossir, self.eclair, self.souligner, self.vol,
#  self.deduire, self.estomper / self.raviver, contour.
# =====================================================================

config.background_color = "#111318"

# ---------- Code couleur du projet ----------
CONC = "#58C4DD"
VOL = "#83C167"
MASSE = "#FF862F"
ABSO = "#F4D03F"     # jaune : réservé aux mises en évidence
RHO = "#FF6F91"
RES = "#3BE07A"      # résultats / phrases réponses (vert vif)
BOX = "#FFD166"      # cadre « expression littérale » (or)
AN_C = "#8FB3FF"
UNIT = "#C8C8C8"     # unités (gris clair)
MAGENTA = "#E040FB"
SOFT = "#9AA0A6"     # textes secondaires
EAU = "#4FA3E0"

# ---------- Zones de l'écran ----------
ZONE_BAS = -2.55     # bas de la zone de travail (en dessous : phrase réponse)
LARGEUR = 13.2       # largeur utile


# =====================================================================
#  Outils de mise en forme
# =====================================================================
def tx(s, fs=28, c=WHITE, w=LARGEUR, bold=False):
    t = Text(s, font_size=fs, color=c, weight=BOLD if bold else NORMAL)
    if t.width > w:
        t.scale_to_fit_width(w)
    return t


def mx(s, c=WHITE, fs=40):
    return MathTex(s, color=c, font_size=fs)


def val(num, unit, c=WHITE, fs=40):
    """Valeur + unité. unit : texte LaTeX ou tuple de morceaux (pour barrer un morceau).
    val(...)[0] = nombre ; val(...)[1] = unité ; val(...)[1][i] = i-ème morceau de l'unité."""
    parts = unit if isinstance(unit, tuple) else (unit,)
    m = MathTex(num + r"\,", *parts, font_size=fs)
    m[0].set_color(c)
    for k in range(1, len(parts) + 1):
        m[k].set_color(UNIT)
    return VGroup(m[0], VGroup(*[m[k] for k in range(1, len(parts) + 1)]))


def frac(n, d, c=WHITE):
    """Fraction construite à la main : [0] numérateur, [1] barre, [2] dénominateur."""
    w = max(n.width, d.width) + 0.2
    bar = Line(LEFT * w / 2, RIGHT * w / 2, color=c, stroke_width=3)
    return VGroup(n, bar, d).arrange(DOWN, buff=0.12)


def row(*m, buff=0.18):
    return VGroup(*m).arrange(RIGHT, buff=buff)


def barre(m, c="#FF5555"):
    return Line(m.get_corner(DL) + DL * 0.03, m.get_corner(UR) + UR * 0.03, color=c, stroke_width=5)


def txm(s, fs=26, c=WHITE, w=LARGEUR):
    """Texte avec formules en ligne entre $…$."""
    morceaux = s.split("$")
    parts = []
    for k, m in enumerate(morceaux):
        if not m.strip():
            continue
        parts.append(MathTex(m, color=c, font_size=fs * 1.45) if k % 2 else Text(m.strip(), font_size=fs, color=c))
    g = VGroup(*parts).arrange(RIGHT, buff=0.12)
    if g.width > w:
        g.scale_to_fit_width(w)
    return g


def ajuster(m, w=LARGEUR, h=None):
    """Réduit m s'il dépasse la largeur w ou la hauteur h (jamais d'agrandissement)."""
    if m.width > w:
        m.scale_to_fit_width(w)
    if h is not None and m.height > h:
        m.scale_to_fit_height(h)
    return m


def etiquette(s, c):
    """Petite étiquette arrondie (« Expression littérale », « Application numérique »…)."""
    t = Text(s, font_size=16, color=c)
    r = RoundedRectangle(corner_radius=0.08, width=t.width + 0.25, height=t.height + 0.16,
                         stroke_color=c, stroke_width=1.5, fill_color=c, fill_opacity=0.12)
    return VGroup(r, t.move_to(r))


def carte(titre, contenu, c=SOFT):
    """Document présenté comme une carte (cadre arrondi + titre)."""
    cadre = SurroundingRectangle(contenu, color=SOFT, buff=0.3, corner_radius=0.15, stroke_width=2)
    t = tx(titre, 22, c).next_to(cadre, UP, buff=0.12).align_to(cadre, LEFT).shift(RIGHT * 0.15)
    return VGroup(t, cadre, contenu)


def wl_color(wl):
    """Couleur approximative d'une longueur d'onde visible (nm)."""
    if wl < 440:
        r, g, b = -(wl - 440) / 60, 0.0, 1.0
    elif wl < 490:
        r, g, b = 0.0, (wl - 440) / 50, 1.0
    elif wl < 510:
        r, g, b = 0.0, 1.0, -(wl - 510) / 20
    elif wl < 580:
        r, g, b = (wl - 510) / 70, 1.0, 0.0
    elif wl < 645:
        r, g, b = 1.0, -(wl - 645) / 65, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0
    if wl < 420:
        f = 0.3 + 0.7 * (wl - 380) / 40
    elif wl > 700:
        f = 0.3 + 0.7 * (800 - wl) / 100
    else:
        f = 1.0
    return "#%02X%02X%02X" % tuple(int(255 * max(0, min(1, x * f))) for x in (r, g, b))


def _nb(v):
    """Nombre au format français pour une graduation (virgule décimale)."""
    return ("%g" % v).replace("-", "{-}").replace(".", "{,}")


def repere(xr, yr, xl, yl, centre, xlab=r"t\ (\mathrm{ms})", ylab=r"u\ (\mathrm{V})", xnums=None, ynums=None,
           xticks=None, yticks=None, fs=24, c="#6B7280"):
    """Repère ORIENTÉ (flèches) et GRADUÉ, axes en bas et à gauche.
    Retourne VGroup(ax, decor) : tracer avec ax.c2p."""
    ax = Axes(x_range=xr, y_range=yr, x_length=xl, y_length=yl, tips=False,
              axis_config={"stroke_opacity": 0, "include_ticks": False})
    ax.move_to(centre)
    x0, x1, y0, y1 = xr[0], xr[1], yr[0], yr[1]
    O = ax.c2p(x0, y0)
    kw = dict(buff=0, color=c, stroke_width=2.5, tip_length=0.16, max_tip_length_to_length_ratio=0.5,
              max_stroke_width_to_length_ratio=50)
    fx = Arrow(O, ax.c2p(x1, y0) + RIGHT * 0.35, **kw)
    fy = Arrow(O, ax.c2p(x0, y1) + UP * 0.3, **kw)
    decor = VGroup(fx, fy)
    for x in (xticks or []):
        decor.add(Line(ax.c2p(x, y0) + DOWN * 0.06, ax.c2p(x, y0) + UP * 0.06, color=c, stroke_width=2))
    for y in (yticks or []):
        decor.add(Line(ax.c2p(x0, y) + LEFT * 0.06, ax.c2p(x0, y) + RIGHT * 0.06, color=c, stroke_width=2))
    for x in (xnums or []):
        decor.add(MathTex(_nb(x), color=SOFT, font_size=fs).next_to(ax.c2p(x, y0), DOWN, buff=0.14))
    for y in (ynums or []):
        decor.add(MathTex(_nb(y), color=SOFT, font_size=fs).next_to(ax.c2p(x0, y), LEFT, buff=0.14))
    if xlab:
        decor.add(MathTex(xlab, color=SOFT, font_size=fs + 2).next_to(fx.get_end(), RIGHT, buff=0.1))
    if ylab:
        decor.add(MathTex(ylab, color=SOFT, font_size=fs + 2).next_to(fy.get_end(), RIGHT, buff=0.12))
    return VGroup(ax, decor)


def contour(m, w=5):
    """Contour sombre derrière un texte posé sur un graphe ou un dessin (lisibilité)."""
    m.set_stroke(BLACK, width=w, background=True)
    return m


def puiss(exp, fs=56, base_col=WHITE):
    """10 puissance (exposant) ; exp = liste de (texte LaTeX, couleur)."""
    b = mx("10", base_col, fs)
    e = VGroup(*[mx(s, c, fs * 0.62) for s, c in exp]).arrange(RIGHT, buff=0.04)
    e.next_to(b, RIGHT, buff=0.05).align_to(b, UP).shift(UP * 0.2 * fs / 56)
    h = 2 * (e.get_top()[1] - b.get_center()[1])
    cale = Rectangle(width=0.001, height=h, stroke_opacity=0, fill_opacity=0).move_to(b.get_center())
    return VGroup(b, e, cale)


# =====================================================================


# =====================================================================
#  VIDÉO : 1.2 – Le modèle particulaire de la lumière (Première spé)
# =====================================================================
# ---------- Couleurs de cette vidéo (3 couleurs d'accent, constantes) ----------
ENER = "#FF6F91"     # énergie ΔE (rose)
TEMPS = "#58C4DD"    # fréquence ν (bleu)
LCOL = "#FF862F"     # longueur d'onde λ (orange)
# objets dessinés : couleurs réelles
LUM = "#E6E8EB"
LASER = "#FF3B30"
SOLEIL = "#FDB813"
GRIS = "#2A2F38"
VERRE = "#CFE8FF"
EAU_P = "#8FC8FF"
ROUGE_X = "#FF5555"

COLS = {r"\Delta E": ENER, r"\nu": TEMPS, r"\lambda": LCOL}

# ---------- Minutage : début de chaque passage lu (SRT) ----------
T = {
    # Introduction
    "titre": 0.58, "prec": 2.32, "rel": 8.76, "matiere": 12.18, "paquets": 16.30, "niveaux": 20.48, "couleurs": 24.32,
    # 1. Le photon
    "ondul": 29.80, "revanche": 34.14, "peau": 39.74, "atome_e": 41.72, "planck": 45.30, "paquets2": 51.24,
    "pluie": 55.84, "loin": 57.80, "goutte": 59.56, "photons": 61.86, "def": 64.94, "charge": 67.48, "quantum": 70.24,
    "visages": 74.26, "dualite": 79.34, "pratique": 82.38, "onde_prop": 86.28, "echanges": 89.10,
    # 2. Énergie d'un photon
    "dE": 92.24, "pasE": 99.02, "delta": 103.52, "emis": 105.70, "variation": 108.30, "notation": 113.18,
    "joules": 118.52, "hz": 121.08, "h": 122.45, "h_val": 127.04, "nu_c": 134.00, "hc": 136.62, "c_val": 142.36,
    "l_m": 147.06, "deux_ecr": 148.96, "plus": 152.42, "courte": 154.78, "violet": 159.16, "uv": 162.82, "x": 165.76,
    # 3. Exemple : le laser rouge
    "laser": 169.26, "nu_val": 172.80, "calc": 176.70, "litt": 179.54, "remplace": 184.56, "an_h": 187.42,
    "an_nu": 192.80, "res": 196.76, "phrase": 202.14, "minuscule": 207.88, "ev": 215.28, "convertir": 221.20,
    "c1": 225.88, "remplace_ev": 231.24, "c2": 234.02, "res_ev": 240.88, "phrase_ev": 244.80,
    "danger": 249.80, "uv3": 253.14, "molecule": 258.70, "rouge": 261.50, "pingpong": 265.64, "pierre": 267.40,
    "lampe": 270.10, "conclu": 274.44,
    # 4. Quantification de l'énergie des atomes
    "lumiere_ok": 280.24, "matiere2": 281.76, "bohr": 284.14, "importe": 291.58, "valeurs": 294.80, "escalier": 298.00,
    "jamais": 299.80, "quantifiee": 301.74, "niveau": 304.54, "diag": 310.58, "trait": 312.52, "hydro": 314.60,
    "e1": 316.28, "e2": 320.52, "e3": 322.60, "e4": 324.60, "zero": 328.40, "resserrent": 330.58, "negatives": 333.16,
    "arrache": 335.14, "retenu": 337.76, "fond": 341.18, "excites": 346.72, "redescend": 349.80,
    # 5. Émission
    "relier": 353.32, "transition": 356.74, "choc": 360.18, "emission": 364.42, "e3e2": 368.54, "redesc": 370.46,
    "variation_a": 374.74, "e2e3": 378.90, "negative": 381.56, "perd": 384.54, "positive": 386.90, "abs": 389.96,
    "ecart": 395.20, "disparait": 399.94, "photon_e": 402.52, "emporte": 404.14, "radiation": 407.36, "isolant": 409.54,
    "lambda_f": 414.02, "calcul": 419.86, "energie_ph": 424.96, "litt1": 427.16, "an1": 431.98, "abs188": 442.02,
    "res188": 449.80, "joules2": 454.14, "remplace2": 458.52, "res_j": 464.20, "longueur": 469.64, "litt2": 471.04,
    "an2": 475.84, "an2_c": 480.80, "an2_de": 485.14, "res_l": 487.60, "nm": 491.58, "phrase_l": 495.54,
    "mesure": 504.56, "fixes": 510.68, "raie_r": 519.04, "raie_b": 523.84, "spectres": 529.66, "chaque": 533.78,
    "sodium": 537.30, "code": 539.54,
    # 6. Absorption
    "absorption": 545.42, "monter": 549.28, "positif": 554.50, "abs2": 561.18, "condition": 565.52, "distrib": 571.20,
    "hydro2": 577.68, "ph188": 580.46, "absorbe": 584.72, "ph200": 588.22, "plus_que": 590.44, "e4_abs": 592.68,
    "aucun": 595.26, "exactement": 599.60, "spectre_abs": 603.44, "noires": 606.00, "colorees": 607.36,
    # À retenir
    "retenir": 610.64, "r_dual": 612.70, "r_photon": 617.26, "r_freq": 624.52, "r_quant": 629.80, "r_emis": 635.18,
    "r_dE": 640.72, "r_lambda": 649.02,
    "fin": 652.12,
}
FIN_VIDEO = T["fin"] + 10.0          # 10 s de marge sur la dernière image


# ---------- Outils propres à cette vidéo ----------
def sym(s, fs=60):
    """Symbole d'une grandeur, toujours dans sa couleur (ΔE rose, ν bleu, λ orange)."""
    return mx(s, COLS.get(s, WHITE), fs)


def eq(*items, fs=60, buff=0.16):
    return row(*[sym(s, fs) if isinstance(s, str) else s for s in items], buff=buff)


def fr(n, d, fs=60):
    return frac(sym(n, fs) if isinstance(n, str) else n, sym(d, fs) if isinstance(d, str) else d)


def phrase(items, fs=30, w=LARGEUR):
    """Phrase mêlant texte (chaînes) et formules colorées ((latex, couleur))."""
    parts = []
    for it in items:
        if isinstance(it, tuple):
            parts.append(MathTex(it[0], color=it[1], font_size=fs * 1.45))
        else:
            parts.append(Text(it, font_size=fs, color=WHITE))
    g = VGroup(*parts).arrange(RIGHT, buff=0.12)
    return ajuster(g, w)


def onde(x0, x1, y, A, lam, phi=0.0, c=LUM, sw=4, xr=None, n=None):
    xr = x0 if xr is None else xr
    n = n or max(16, int(abs(x1 - x0) * 14))
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append([x, y + A * math.sin(2 * PI * (x - xr) / lam - phi), 0])
    m = VMobject(stroke_color=c, stroke_width=sw)
    m.set_points_smoothly(pts)
    return m


def photon(a, b, c=LUM, lam=0.35, A=0.16, sw=3):
    """Photon : petit paquet d'onde (enveloppe en cloche) avec une flèche, de a vers b."""
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    d = b - a
    L = float(np.linalg.norm(d))
    u = d / L
    nr = np.array([-u[1], u[0], 0.0])
    pts = []
    n = 90
    for i in range(n + 1):
        s = L * i / n
        env = math.exp(-((s - L * 0.45) / (L * 0.3)) ** 2)
        pts.append(a + u * s + nr * A * env * math.sin(2 * PI * s / lam))
    w = VMobject(stroke_color=c, stroke_width=sw)
    w.set_points_smoothly(pts)
    tip = Arrow(b - u * 0.32, b + u * 0.04, buff=0, color=c, stroke_width=sw, tip_length=0.15,
                max_tip_length_to_length_ratio=0.6, max_stroke_width_to_length_ratio=50)
    return VGroup(w, tip)


def bande_visible(x0, x1, y, h, n=80):
    w = (x1 - x0) / n
    return VGroup(*[Rectangle(width=w + 0.004, height=h, stroke_width=0, fill_color=wl_color(400 + 400 * (i + 0.5) / n),
                              fill_opacity=1).move_to([x0 + w * (i + 0.5), y, 0]) for i in range(n)])


def spectre_bande(x0, x1, y, h, raies=(), continu=False):
    """Spectre : fond noir et raies colorées (émission), ou fond continu et raies noires (absorption)."""
    fond = Rectangle(width=x1 - x0, height=h, stroke_color=SOFT, stroke_width=1.5, fill_color="#05060A",
                     fill_opacity=1).move_to([(x0 + x1) / 2, y, 0])
    g = VGroup(fond)
    if continu:
        g.add(bande_visible(x0, x1, y, h, n=60))
    xl = lambda l: x0 + (l - 400) / 400 * (x1 - x0)
    g.add(VGroup(*[Rectangle(width=ep, height=h - 0.04, stroke_width=0,
                             fill_color="#05060A" if continu else wl_color(l), fill_opacity=1).move_to([xl(l), y, 0])
                   for l, ep in raies]))
    return g


def axe_nm(x0, x1, y, fs=20):
    c = "#6B7280"
    xl = lambda l: x0 + (l - 400) / 400 * (x1 - x0)
    fl = Arrow([x0 - 0.15, y, 0], [x1 + 0.35, y, 0], buff=0, color=c, stroke_width=2.5, tip_length=0.16,
               max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
    ticks = VGroup(*[Line([xl(l), y - 0.07, 0], [xl(l), y + 0.07, 0], color=c, stroke_width=2) for l in range(400, 801, 100)])
    nb = VGroup(*[MathTex(str(l), color=SOFT, font_size=fs).next_to([xl(l), y, 0], DOWN, buff=0.14) for l in range(400, 801, 100)])
    lb = MathTex(r"\lambda\ (\mathrm{nm})", color=SOFT, font_size=fs + 4).next_to(fl.get_end(), RIGHT, buff=0.1)
    return VGroup(fl, ticks, nb, lb)


def laser_icone():
    corps = RoundedRectangle(corner_radius=0.08, width=1.3, height=0.55, stroke_color=SOFT, stroke_width=2,
                             fill_color="#3A4150", fill_opacity=1)
    nez = Rectangle(width=0.14, height=0.22, stroke_width=0, fill_color=SOFT, fill_opacity=1).next_to(corps, RIGHT, buff=0)
    return VGroup(corps, nez)


def soleil_icone(r=0.7):
    disque = Circle(radius=r, stroke_width=0, fill_color=SOLEIL, fill_opacity=1)
    rayons = VGroup(*[Line(disque.get_center() + (r + 0.08) * np.array([math.cos(a), math.sin(a), 0]),
                           disque.get_center() + (r + 0.28 * r / 0.7 + 0.04) * np.array([math.cos(a), math.sin(a), 0]),
                           color=SOLEIL, stroke_width=3) for a in np.arange(0, TAU, TAU / 12)])
    return VGroup(disque, rayons)


def nuage(s=1.0):
    return VGroup(*[Circle(radius=r * s, stroke_width=0, fill_color="#5B6472", fill_opacity=1).move_to([x * s, y * s, 0])
                    for x, y, r in [(-0.5, 0, 0.35), (0, 0.15, 0.45), (0.5, 0, 0.35), (0, -0.1, 0.35)]])


def molecule():
    a = Circle(radius=0.22, stroke_color=WHITE, stroke_width=1.5, fill_color="#7E8794", fill_opacity=1).move_to([-0.55, 0, 0])
    b = Circle(radius=0.26, stroke_color=WHITE, stroke_width=1.5, fill_color="#5B6472", fill_opacity=1).move_to([0, 0.1, 0])
    c = Circle(radius=0.22, stroke_color=WHITE, stroke_width=1.5, fill_color="#7E8794", fill_opacity=1).move_to([0.55, 0, 0])
    l1 = Line(a.get_center(), b.get_center(), color=WHITE, stroke_width=4)
    l2 = Line(b.get_center(), c.get_center(), color=WHITE, stroke_width=4)
    return VGroup(l1, l2, a, b, c)


# ---------- Diagramme de niveaux d'énergie de l'atome d'hydrogène ----------
AXX = -5.55                # abscisse de l'axe des énergies
XFIN = -2.65               # fin des traits de niveau
NIV = {1: -13.6, 2: -3.39, 3: -1.51, 4: -0.85}
VALS = {1: r"{-}13{,}6", 2: r"{-}3{,}39", 3: r"{-}1{,}51", 4: r"{-}0{,}85"}


def yE(E):
    """Ordonnée d'un niveau (axe coupé entre E₁ et E₂)."""
    return -2.3 if E < -10 else -1.55 + (E + 3.39) * 0.95


def diagramme():
    c = "#6B7280"
    fl = Arrow([AXX, -2.5, 0], [AXX, 2.15, 0], buff=0, color=c, stroke_width=2.5, tip_length=0.16,
               max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
    lab = MathTex(r"E\ (\mathrm{eV})", color=SOFT, font_size=28).next_to(fl.get_end(), UP, buff=0.08)
    trou = Rectangle(width=0.2, height=0.16, stroke_width=0, fill_color="#111318", fill_opacity=1).move_to([AXX, -1.95, 0])
    coupure = VGroup(trou, Line([AXX - 0.12, -2.07, 0], [AXX + 0.12, -1.95, 0], color=c, stroke_width=2.5),
                     Line([AXX - 0.12, -1.95, 0], [AXX + 0.12, -1.83, 0], color=c, stroke_width=2.5))
    traits, noms, vals = {}, {}, {}
    for n, E in NIV.items():
        traits[n] = Line([AXX, yE(E), 0], [XFIN, yE(E), 0], color=WHITE, stroke_width=3)
        noms[n] = MathTex(r"E_{%d}" % n, color=WHITE, font_size=34).next_to(traits[n], RIGHT, buff=0.15)
        vals[n] = MathTex(VALS[n], color=SOFT, font_size=24).next_to([AXX, yE(E), 0], LEFT, buff=0.15)
    hauts = VGroup(*[DashedLine([AXX, yE(E), 0], [XFIN, yE(E), 0], color=SOFT, stroke_width=1.5) for E in (-0.54, -0.38, -0.28)])
    zero = DashedLine([AXX, yE(0), 0], [XFIN, yE(0), 0], color=WHITE, stroke_width=2)
    v0 = MathTex("0", color=SOFT, font_size=24).next_to([AXX, yE(0), 0], LEFT, buff=0.15)
    return {"axe": VGroup(fl, lab, coupure), "traits": traits, "noms": noms, "vals": vals, "hauts": hauts,
            "zero": zero, "v0": v0}


def electron_sur(n, x):
    e = electron(r=0.13, c=WHITE)
    return e.move_to([x, yE(NIV[n]), 0])


def electron(r=0.1, c="#FF6F91"):
    """Électron : petite boule avec son signe « − »."""
    d = Dot(radius=r, color=c)
    m = MathTex("-", color="#111318", font_size=40)
    m.scale_to_fit_width(1.1 * r).move_to(d)
    return VGroup(d, m)


class Correction(Scene):
    # ---------------- Calage sur l'audio ----------------
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def at(self, t):
        """Attend jusqu'à l'instant t (en secondes) de l'audio."""
        if t > self.t + 0.02:
            self.wait(t - self.t)
            self.t = t

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    # ---------------- Éléments récurrents ----------------
    def set_q(self, label):
        # pastille discrète : le jaune est réservé aux mises en évidence
        t = Text(label, font_size=20, color="#E6E8EB", weight=BOLD)
        r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=t.height + 0.2,
                             stroke_width=0, fill_color="#2A2F38", fill_opacity=1)
        chip = VGroup(r, t.move_to(r)).next_to(self.hdr_ex, RIGHT, buff=0.3)
        if self.hdr_q is None:
            self.p(FadeIn(chip, shift=LEFT * 0.2), rt=0.5)
        else:
            self.p(ReplacementTransform(self.hdr_q, chip), rt=0.5)
        self.hdr_q = chip

    def vider(self, rt=0.6, garder=()):
        """Fait disparaître tout l'écran sauf l'en-tête et les objets de « garder »."""
        proteges = set()
        for g in (self.hdr_ex, self.hdr_q, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)

    def question(self, s, rt=1.2):
        lignes = s if isinstance(s, (list, tuple)) else [s]
        q = VGroup(*[txm(l, 25, WHITE, w=12.8) if "$" in l else tx(l, 25, WHITE, w=12.8) for l in lignes])
        q.arrange(DOWN, aligned_edge=LEFT, buff=0.14).to_edge(UP, buff=0.95).to_edge(LEFT, buff=0.6)
        barre_g = Line(q.get_corner(UL) + LEFT * 0.15, q.get_corner(DL) + LEFT * 0.15, color=ABSO, stroke_width=4)
        g = VGroup(barre_g, q)
        self.p(FadeIn(g, shift=RIGHT * 0.2), rt=rt)
        self.cur_q = g
        return g

    def caser(self, g, top=3.0, bottom=ZONE_BAS, x=0.0, w=LARGEUR):
        """Place g dans la zone de travail : réduit si besoin, colle en haut, centre en x."""
        ajuster(g, w, top - bottom)
        g.shift(UP * (top - g.get_top()[1]))
        g.set_x(x)
        return g

    def barrer(self, *mobs, rt=0.6):
        """Barre les unités qui se simplifient."""
        traits = VGroup(*[barre(m) for m in mobs])
        self.p(LaggedStart(*[Create(l) for l in traits], lag_ratio=0.3), rt=rt)
        return traits

    def encadre(self, eq, rt=1.0):
        rect = SurroundingRectangle(eq, color=BOX, buff=0.2, corner_radius=0.08, stroke_width=4)
        lab = etiquette("Expression littérale", BOX).next_to(rect, UP, buff=0.06).align_to(rect, LEFT)
        self.p(Create(rect), FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return VGroup(rect, lab)

    def tag_an(self, m, rt=0.4):
        lab = etiquette("Application numérique", SOFT).next_to(m, UP, buff=0.08).align_to(m, LEFT)
        self.p(FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return lab

    def reponse(self, s, rt=1.8, fs=23):
        t = txm(s, fs, RES, w=12.0) if "$" in s else tx(s, fs, RES, w=12.0)
        box = SurroundingRectangle(t, color=RES, buff=0.2, corner_radius=0.12, stroke_width=3)
        box.set_fill(RES, opacity=0.08)
        g = VGroup(box, t).to_edge(DOWN, buff=0.4)
        lab = etiquette("Phrase réponse", RES).next_to(box, UP, buff=0.06).align_to(box, LEFT)
        self.p(Create(box), FadeIn(lab), FadeIn(t, shift=UP * 0.15), rt=rt)
        return VGroup(g, lab)

    def conclusion(self, s, rt=1.0, fs=24):
        """Vidéos de cours et bilans : phrase de conclusion en blanc, sans cadre ni étiquette « Phrase réponse »
        (l'étiquette « Phrase réponse » est réservée aux corrections d'exercices)."""
        t = txm(s, fs, WHITE, w=12.4) if "$" in s else tx(s, fs, WHITE, w=12.4)
        t.to_edge(DOWN, buff=0.55)
        self.p(FadeIn(t, shift=UP * 0.15), rt=rt)
        return t

    # ---------------- Gestes inspirés de 3Blue1Brown ----------------
    def vol(self, source, cible, *extra, arc=-60 * DEGREES, rt=1.0):
        """Une copie de la source « vole » en arc jusqu'à la cible."""
        self.p(TransformFromCopy(source, cible, path_arc=arc), *extra, rt=rt)

    def glisser(self, paires, nouveaux=(), anciens=(), rt=1.4):
        """Une formule se déduit d'une autre : les morceaux communs glissent à leur place,
        les nouveaux morceaux apparaissent, les anciens disparaissent (TransformMatchingTex à la main)."""
        anims = [ReplacementTransform(a, b, path_arc=-20 * DEGREES) for a, b in paires]
        anims += [FadeIn(m) for m in nouveaux] + [FadeOut(m) for m in anciens]
        self.p(*anims, rt=rt)

    def _dans_scene(self, m):
        fam = set()
        for t in self.mobjects:
            fam.update(id(x) for x in t.get_family())
        return id(m) in fam

    def _morceaux(self, m):
        """Les morceaux de m réellement présents à l'écran (m lui-même s'il y est en entier).
        Animer un groupe formé pour l'occasion l'ajouterait à la scène en retirant ses morceaux de leurs groupes :
        ils disparaîtraient ensuite (paliers d'un diagramme, graduations…)."""
        if self._dans_scene(m):
            return [m]
        out = []
        for s_ in m.submobjects:
            out += self._morceaux(s_)
        return out

    def designer(self, m, c=ABSO, echelle=1.1, rt=1.0):
        """« On parle de lui » : m grossit un instant (×1,1) en jaune puis revient."""
        self.p(*[Indicate(x, scale_factor=echelle, color=c) for x in self._morceaux(m)], rt=rt)

    def grossir(self, m, *extra, f=1.25, rt=0.8):
        """Un dessin grossit un instant puis revient, en gardant ses couleurs."""
        self.p(*[x.animate(rate_func=there_and_back).scale(f) for x in self._morceaux(m)], *extra, rt=rt)

    def sortir(self, *mobs, rt=0.6, extra=()):
        """Fait disparaître des objets, y compris ceux dont les morceaux ont été ajoutés un à un
        (un FadeOut du groupe seul laisserait ces morceaux à l'écran)."""
        fam = set()
        for t in self.mobjects:
            fam.update(id(x) for x in t.get_family())
        anims, vus = [], set()
        for m in mobs:
            ids = set(id(x) for x in m.get_family())
            cibles = [t for t in self.mobjects if id(t) in ids]      # m lui-même et ses morceaux ajoutés un à un
            if not cibles and id(m) in fam:
                cibles = [m]                                        # m est un morceau d'un groupe affiché
            for c_ in cibles:
                if id(c_) not in vus:
                    vus.add(id(c_))
                    anims.append(FadeOut(c_))
        if anims or extra:
            self.p(*anims, *extra, rt=rt)

    def eclair(self, m, c=ABSO, rt=1.0):
        """Mise en évidence brève : un cadre lumineux fait le tour de m."""
        self.p(Circumscribe(m, color=c, buff=0.1), rt=rt)

    def souligner(self, m, c=ABSO, rt=0.6):
        """Souligne le mot clé. Le trait est rattaché à m : il disparaît (ou bouge) avec lui."""
        u = Underline(m, color=c, buff=0.06, stroke_width=3)
        self.p(Create(u), rt=rt)
        self.remove(u)
        m.add(u)
        return u

    def estomper(self, *mobs, op=0.2, rt=0.6, extra=()):
        """Met au second plan sans effacer."""
        self.p(*[m.animate.set_opacity(op) for m in mobs], *extra, rt=rt)

    def raviver(self, *mobs, rt=0.6, extra=()):
        self.p(*[m.animate.set_opacity(1) for m in mobs], *extra, rt=rt)

    # =================================================================
    #  LA VIDÉO
    # =================================================================
    def construct(self):
        self.t = 0.0
        self.hdr_q = None
        self.cur_q = None
        self.hdr_ex = tx("1.2 · Modèle particulaire de la lumière", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr_ex)

        # =============================================================
        #  INTRODUCTION
        # =============================================================
        self.at(T["titre"])
        titre = tx("Le modèle particulaire de la lumière", 46).move_to(UP * 1.6)
        self.p(Write(titre), rt=1.4)

        self.at(T["prec"])
        w0 = onde(-4.5, 4.5, -0.3, 0.6, 2.4, 0, LUM, xr=-4.5)        # crêtes : -3,9 ; -1,5 ; 0,9 ; 3,3
        fl0 = DoubleArrow([-1.5, 0.55, 0], [0.9, 0.55, 0], buff=0, color=LCOL, stroke_width=3, tip_length=0.16)
        l0 = sym(r"\lambda", 44).next_to(fl0, UP, buff=0.08)
        n0 = phrase(["fréquence ", (r"\nu", TEMPS)], 28).move_to([0, -1.45, 0])
        self.p(Create(w0), rt=1.2)
        self.p(FadeIn(n0), rt=0.5)
        self.p(GrowFromCenter(fl0), FadeIn(l0), rt=0.6)
        self.at(T["rel"])
        rel = eq(r"\lambda", "=", fr("c", r"\nu", 60), fs=60).move_to([0, -2.4, 0]).shift(RIGHT * 0.0)
        self.p(Write(rel), rt=1.0)

        self.at(T["matiere"])
        self.vider(rt=0.6)
        t0 = tx("Quand la lumière rencontre la matière…", 36).move_to(UP * 2.3)
        self.p(FadeIn(t0), rt=0.7)
        self.at(T["paquets"])
        i1 = VGroup(*[photon([-5.6 + 0.9 * k, 1.0, 0], [-5.0 + 0.9 * k, 1.0, 0], LUM, lam=0.18, A=0.12, sw=2.5) for k in range(3)])
        t1 = tx("La lumière transporte son énergie par petits paquets", 26).next_to(i1, RIGHT, buff=0.5)
        self.p(FadeIn(i1), FadeIn(t1), rt=0.8)
        self.at(T["niveaux"])
        i2 = VGroup(*[Line([-5.6, -0.55 + 0.22 * k, 0], [-3.4, -0.55 + 0.22 * k, 0], color=WHITE, stroke_width=2.5)
                      for k in (0, 2, 3)])
        t2 = tx("L'énergie d'un atome ne prend que certaines valeurs", 26).next_to(i2, RIGHT, buff=0.5).align_to(t1, LEFT)
        self.p(FadeIn(i2), FadeIn(t2), rt=0.8)
        self.at(T["couleurs"])
        i3 = VGroup(*[Rectangle(width=0.08, height=0.5, stroke_width=0, fill_color=wl_color(l), fill_opacity=1).move_to([x, -1.85, 0])
                      for l, x in ((450, -5.3), (530, -4.7), (600, -4.2), (656, -3.7))])
        fond3 = Rectangle(width=2.2, height=0.5, stroke_color=SOFT, stroke_width=1.5, fill_color="#05060A", fill_opacity=1).move_to([-4.5, -1.85, 0])
        t3 = tx("Chaque atome émet et absorbe ses propres couleurs", 26).next_to(fond3, RIGHT, buff=0.5).align_to(t1, LEFT)
        self.p(FadeIn(fond3), FadeIn(i3), FadeIn(t3), rt=0.8)

        # =============================================================
        #  1. LE PHOTON
        # =============================================================
        self.at(T["ondul"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["ondul"])
        self.set_q("1 · Le photon")
        r1 = phrase([(r"\checkmark", WHITE), "Modèle ondulatoire : décrit bien la propagation"], 30).move_to([0, 2.3, 0])
        self.p(FadeIn(r1), rt=0.7)
        self.at(T["revanche"])
        r2 = tx("Mais il n'explique pas les échanges d'énergie avec la matière :", 26).move_to([0, 1.35, 0])
        self.p(FadeIn(r2), rt=0.7)
        self.at(T["peau"])
        sol = soleil_icone(0.45).move_to([-3.2, -0.6, 0])
        peau = Rectangle(width=2.0, height=0.35, stroke_width=0, fill_color="#E8B79A", fill_opacity=1).move_to([-3.2, -1.75, 0])
        fls = Arrow(sol.get_bottom() + DOWN * 0.05, peau.get_top(), buff=0.05, color=SOLEIL, stroke_width=3)
        lab_p = tx("le soleil brûle la peau", 24, SOFT).next_to(peau, DOWN, buff=0.15)
        self.p(FadeIn(sol), FadeIn(peau), GrowArrow(fls), FadeIn(lab_p), rt=0.9)
        self.at(T["atome_e"])
        at_ = Circle(radius=0.45, stroke_color=WHITE, stroke_width=2.5, fill_color=GRIS, fill_opacity=1).move_to([3.0, -1.1, 0])
        noy = Dot([3.0, -1.1, 0], radius=0.09, color=SOFT)
        pha = photon([0.9, -1.1, 0], [2.45, -1.1, 0], LASER, lam=0.25)
        phe = photon([3.55, -1.1, 0], [5.1, -1.1, 0], LASER, lam=0.25)
        lab_a = tx("un atome absorbe ou émet de la lumière", 24, SOFT).next_to(at_, DOWN, buff=0.45)
        self.p(FadeIn(at_), FadeIn(noy), FadeIn(pha), FadeIn(phe), FadeIn(lab_a), rt=0.9)

        self.at(T["planck"])
        self.vider(rt=0.5)
        hist = tx("Début du XXe siècle : Planck, puis Einstein", 30).move_to([0, 2.3, 0])
        self.p(FadeIn(hist), rt=0.7)
        self.at(T["paquets2"])
        wc = onde(-6.0, 6.0, 1.0, 0.3, 0.6, 0, LUM, sw=3)
        lab_c = tx("flot continu ?", 24, SOFT).next_to(wc, DOWN, buff=0.2)
        self.p(Create(wc), FadeIn(lab_c), rt=0.9)
        dec = ValueTracker(0.0)
        paquets = always_redraw(lambda: VGroup(*[photon([-6.2 + 1.6 * k + dec.get_value(), 1.0, 0],
                                                        [-5.2 + 1.6 * k + dec.get_value(), 1.0, 0], LUM, lam=0.3, A=0.25)
                                                 for k in range(8) if -6.3 < -6.2 + 1.6 * k + dec.get_value() < 5.6]))
        lab_q = tx("par petits paquets", 24).move_to(lab_c)
        self.p(FadeOut(wc), FadeIn(paquets), Transform(lab_c, lab_q), rt=0.9)
        self.p(dec.animate.set_value(1.6), rt=1.4, rate_func=linear)

        # « Un peu comme la pluie »
        self.at(T["pluie"])
        nu1 = nuage(1.0).move_to([-3.4, -0.35, 0])
        pl_loin = VGroup(*[Line([x, -0.75, 0], [x - 0.15, -2.3, 0], color=EAU_P, stroke_width=2, stroke_opacity=0.7)
                           for x in np.arange(-4.1, -2.6, 0.16)])
        self.p(FadeIn(nu1), FadeIn(pl_loin), rt=0.8)
        self.at(T["loin"])
        tl = tx("de loin : un flot continu", 24, SOFT).move_to([-3.4, -2.55, 0])
        self.p(FadeIn(tl), rt=0.5)
        self.at(T["goutte"])
        chute = ValueTracker(0.0)
        gouttes_xy = [(2.3, 0.0), (2.9, 0.45), (3.5, 0.15), (4.1, 0.6), (4.7, 0.3), (2.6, 0.9), (3.8, 1.0), (4.4, -0.3)]
        gouttes = always_redraw(lambda: VGroup(*[Dot([x, -0.6 - ((y + chute.get_value()) % 1.6), 0], radius=0.07, color=EAU_P)
                                                 for x, y in gouttes_xy]))
        tp_ = tx("de près : goutte par goutte", 24, SOFT).move_to([3.5, -2.55, 0])
        self.p(FadeIn(gouttes), FadeIn(tp_), rt=0.6)
        self.p(chute.animate.set_value(1.6), rt=1.6, rate_func=linear)
        self.at(T["photons"])
        lab_ph = tx("des photons", 30).next_to(lab_c, DOWN, buff=0.15)
        self.p(FadeIn(lab_ph), rt=0.5)
        self.souligner(lab_ph)

        # Définition du photon
        self.at(T["def"] - 0.45)
        self.vider(rt=0.4)
        php = photon([-5.8, 0.4, 0], [-3.4, 0.4, 0], LUM, lam=0.4, A=0.35, sw=4)
        lab_php = tx("photon", 28).next_to(php, DOWN, buff=0.25)
        d1 = tx("une particule sans masse", 32)
        d2 = tx("sans charge électrique", 32)
        d3 = tx("qui transporte un quantum d'énergie", 32)
        defs = VGroup(d1, d2, d3).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([1.6, 0.4, 0])
        self.p(FadeIn(php), FadeIn(lab_php), FadeIn(d1), rt=0.8)
        self.at(T["charge"])
        self.p(FadeIn(d2), rt=0.6)
        self.at(T["quantum"])
        self.p(FadeIn(d3), rt=0.6)
        self.souligner(d3)

        # Dualité onde-corpuscule
        self.at(T["visages"] - 0.4)
        self.vider(rt=0.4)
        wv = onde(-6.0, -1.0, 0.3, 0.45, 1.25, 0, LUM, xr=-6.0)
        pv = VGroup(*[photon([1.0 + 1.75 * k, 0.3, 0], [2.4 + 1.75 * k, 0.3, 0], LUM, lam=0.3, A=0.25) for k in range(3)])
        tv1 = tx("une onde", 30).next_to(wv, UP, buff=0.4)
        tv2 = tx("un ensemble de particules", 30).next_to(pv, UP, buff=0.4)
        self.p(Create(wv), FadeIn(tv1), rt=0.9)
        self.p(FadeIn(pv), FadeIn(tv2), rt=0.8)
        self.at(T["dualite"])
        dual = tx("la dualité onde-corpuscule", 36).move_to([0, 2.35, 0])
        self.p(FadeIn(dual), rt=0.6)
        self.souligner(dual)
        self.at(T["onde_prop"])
        u1 = tx("→ propagation", 28).next_to(wv, DOWN, buff=0.6)
        self.p(FadeIn(u1), rt=0.6)
        self.at(T["echanges"])
        u2 = tx("→ échanges d'énergie avec la matière", 23).next_to(pv, DOWN, buff=0.6)
        self.p(FadeIn(u2), rt=0.6)

        # =============================================================
        #  2. L'ÉNERGIE D'UN PHOTON
        # =============================================================
        self.at(T["dE"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["dE"])
        self.set_q("2 · Énergie d'un photon")
        F1 = eq(r"\Delta E", "=", "h", r"\times", r"\nu", fs=110).move_to([0, 0.6, 0])
        self.p(Write(F1), rt=1.4)
        self.eclair(F1, rt=1.0)

        self.at(T["pasE"])
        self.p(F1.animate.scale(0.6).move_to([0, 2.15, 0]), rt=0.8)
        self.designer(F1[0], rt=0.8)
        self.at(T["delta"])
        dlt = phrase([(r"\Delta", WHITE), " : « variation »"], 30).move_to([0, 1.05, 0])
        self.p(FadeIn(dlt), rt=0.6)
        self.at(T["emis"])
        atS = Circle(radius=0.5, stroke_color=WHITE, stroke_width=2.5, fill_color=GRIS, fill_opacity=1).move_to([-4.0, -0.8, 0])
        latS = tx("atome", 24, SOFT).next_to(atS, DOWN, buff=0.15)
        phS = photon([-3.35, -0.8, 0], [0.2, -0.8, 0], LUM, lam=0.35, A=0.22)
        self.p(FadeIn(atS), FadeIn(latS), rt=0.5)
        self.p(Create(phS), rt=0.9)
        self.at(T["variation"])
        vA = phrase(["énergie de l'atome : ", (r"-\Delta E", ENER)], 26).next_to(latS, DOWN, buff=0.2)
        vP = phrase(["énergie du photon : ", (r"\Delta E", ENER)], 26).move_to([-1.6, 0.05, 0])
        self.p(FadeIn(vA), rt=0.6)
        self.p(FadeIn(vP), rt=0.6)
        self.at(T["notation"])
        self.designer(vA[1], rt=0.8)
        self.designer(vP[1], rt=0.8)

        # Unités et constante de Planck
        self.at(T["joules"] - 0.4)
        self.sortir(dlt, atS, latS, phS, vA, vP, rt=0.4)
        uE = row(sym(r"\Delta E", 44), tx("en", 26, SOFT), mx(r"\mathrm{J}", UNIT, 44), buff=0.15)
        uN = row(sym(r"\nu", 44), tx("en", 26, SOFT), mx(r"\mathrm{Hz}", UNIT, 44), buff=0.15)
        uH = row(mx("h", WHITE, 44), tx(": constante de Planck", 26, SOFT), buff=0.15)
        VGroup(uE, uN, uH).arrange(RIGHT, buff=1.0).move_to([0, 0.95, 0])
        self.p(FadeIn(uE), rt=0.5)
        self.designer(F1[0], rt=0.8)
        self.at(T["hz"])
        self.p(FadeIn(uN), rt=0.5)
        self.designer(F1[4], rt=0.8)
        self.at(T["h"])
        self.p(FadeIn(uH), rt=0.5)
        self.designer(F1[2], rt=0.8)
        self.at(T["h_val"])
        hval = eq("h", "=", val(r"6{,}63\times10^{-34}", (r"\mathrm{J}", r"\cdot", r"\mathrm{s}"), WHITE, 50), fs=50).move_to([0, 0.0, 0])
        self.p(Write(hval), rt=1.2)

        # Deuxième écriture : ΔE = h × c / λ
        self.at(T["nu_c"])
        self.sortir(uE, uN, uH, rt=0.4, extra=(F1.animate.move_to([-3.3, 2.15, 0]),
                                                hval.animate.scale(0.75).move_to([-6.5, -2.15, 0], aligned_edge=LEFT)))
        nuc = eq(r"\nu", "=", fr("c", r"\lambda", 50), fs=50).move_to([3.3, 2.15, 0])
        self.p(Write(nuc), rt=0.8)
        self.at(T["hc"])
        F2 = eq(r"\Delta E", "=", fr(eq("h", r"\times", "c", fs=80), r"\lambda", 80), fs=80).move_to([0, 0.35, 0])
        self.p(ReplacementTransform(F1[0].copy(), F2[0]), ReplacementTransform(F1[1].copy(), F2[1]),
               ReplacementTransform(F1[2].copy(), F2[2][0][0]), Write(F2[2][0][1]),
               ReplacementTransform(nuc[2][0].copy(), F2[2][0][2]), Create(F2[2][1]),
               ReplacementTransform(nuc[2][2].copy(), F2[2][2]), rt=1.5)
        self.at(T["c_val"])
        cval = eq("c", "=", val(r"3{,}00\times10^{8}", (r"\mathrm{m}", r"\cdot", r"\mathrm{s^{-1}}"), WHITE, 38), fs=38).move_to([6.5, -2.15, 0], aligned_edge=RIGHT)
        self.p(FadeIn(cval), rt=0.6)
        self.designer(F2[2][0][2], rt=0.8)
        self.at(T["l_m"])
        uL = row(sym(r"\lambda", 38), tx("en", 24, SOFT), mx(r"\mathrm{m}", UNIT, 38), buff=0.15)
        uL.move_to([(hval.get_right()[0] + cval.get_left()[0]) / 2, -2.15, 0])
        self.p(FadeIn(uL), rt=0.5)

        # Ce que disent les deux écritures
        self.at(T["deux_ecr"])
        self.sortir(hval, cval, uL, nuc, rt=0.5, extra=(F2.animate.scale(0.75).move_to([2.6, 2.05, 0]), F1.animate.move_to([-3.0, 2.05, 0])))
        self.at(T["plus"])
        g1 = phrase([(r"\nu", TEMPS), (r"\nearrow", WHITE), "  donc  ", (r"\Delta E", ENER), (r"\nearrow", WHITE)], 30).move_to([-3.0, 0.75, 0])
        self.p(FadeIn(g1), rt=0.7)
        self.at(T["courte"])
        g2 = phrase([(r"\lambda", LCOL), (r"\searrow", WHITE), "  donc  ", (r"\Delta E", ENER), (r"\nearrow", WHITE)], 30).move_to([2.6, 0.75, 0])
        self.p(FadeIn(g2), rt=0.7)
        # photons de plus en plus énergétiques
        echx = [(-5.0, 700, 0.55, "rouge"), (-1.8, 410, 0.38, "violet"), (1.4, 300, 0.26, "UV"), (4.6, 100, 0.13, "X")]
        phs = {}
        for x, l, lam_, nom in echx:
            cc = wl_color(l) if l >= 400 else ("#B39DDB" if nom == "UV" else LUM)
            phs[nom] = VGroup(photon([x - 1.2, -0.75, 0], [x + 1.2, -0.75, 0], cc, lam=lam_, A=0.28, sw=3),
                              tx("photon " + nom, 24, SOFT).move_to([x, -1.35, 0]))
        fen_ = Arrow([-5.6, -2.0, 0], [5.6, -2.0, 0], buff=0, color=ENER, stroke_width=3)
        lab_en = tx("énergie du photon de plus en plus grande", 24, SOFT).next_to(fen_, DOWN, buff=0.12)
        self.at(T["violet"])
        self.p(FadeIn(phs["rouge"]), FadeIn(phs["violet"]), rt=0.8)
        self.at(T["uv"])
        self.p(FadeIn(phs["UV"]), rt=0.6)
        self.at(T["x"])
        self.p(FadeIn(phs["X"]), GrowArrow(fen_), FadeIn(lab_en), rt=0.9)

        # =============================================================
        #  3. EXEMPLE : LE LASER ROUGE
        # =============================================================
        self.at(T["laser"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["laser"])
        self.set_q("3 · Exemple : le laser rouge")
        las = laser_icone().move_to([-5.6, 1.35, 0])
        fais = Rectangle(width=2.2, height=0.12, stroke_width=0, fill_color=LASER, fill_opacity=0.9).next_to(las, RIGHT, buff=0)
        self.p(FadeIn(las), GrowFromEdge(fais, LEFT), rt=1.0)
        fsd = 28
        dN = eq(r"\nu", "=", val(r"4{,}74\times10^{14}", r"\mathrm{Hz}", WHITE, fsd), fs=fsd)
        dH = eq("h", "=", val(r"6{,}63\times10^{-34}", (r"\mathrm{J}", r"\cdot", r"\mathrm{s}"), WHITE, fsd), fs=fsd)
        dV = row(mx(r"1\ \mathrm{eV}", WHITE, fsd), mx("=", WHITE, fsd), val(r"1{,}60\times10^{-19}", r"\mathrm{J}", WHITE, fsd))
        cont = VGroup(dN, dH, dV).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        don = carte("Données", cont)
        don.move_to([-6.45, -0.55, 0], aligned_edge=LEFT)
        self.at(T["nu_val"])
        self.p(Create(don[1]), FadeIn(don[0]), FadeIn(dN), FadeIn(dH), rt=0.8)
        self.designer(dN[2][0], rt=0.9)
        self.at(T["calc"])
        self.question(r"Calculer l'énergie $\Delta E$ d'un photon de ce laser.")

        fsc = 50
        E = eq(r"\Delta E", "=", "h", r"\times", r"\nu", fs=fsc)
        AN = eq(r"\Delta E", "=", val(r"6{,}63\times10^{-34}", (r"\mathrm{J}", r"\cdot", r"\mathrm{s}"), WHITE, 42),
                r"\times", val(r"4{,}74\times10^{14}", r"\mathrm{Hz}", WHITE, 42), fs=fsc)
        RR = eq(r"\Delta E", "=", val(r"3{,}14\times10^{-19}", r"\mathrm{J}", RES, fsc), fs=fsc)
        page = VGroup(E, AN, RR).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        self.caser(page, top=1.7, x=2.75, w=7.4)
        self.at(T["litt"])
        self.p(Write(E), rt=1.0)
        cadreE = self.encadre(E)
        self.at(T["an_h"])
        tgA = self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), Write(AN[3]), rt=0.5)
        self.vol(dH[2], AN[2], rt=1.0)
        self.at(T["an_nu"])
        self.vol(dN[2], AN[4], rt=1.0)
        traitsA = self.barrer(AN[2][1][2], AN[4][1][0])
        nHz = mx(r"\mathrm{s}\times\mathrm{Hz} = 1", UNIT, 30).next_to(AN, DOWN, buff=0.15).align_to(AN, RIGHT)
        self.p(FadeIn(nHz), rt=0.4)
        self.at(T["res"])
        self.p(Write(RR), rt=1.0)
        self.eclair(RR[2], RES)
        self.at(T["phrase"])
        rep1 = self.conclusion(r"Un photon de ce laser transporte une énergie $\Delta E = 3{,}14\times10^{-19}\ \mathrm{J}$.")

        # Conversion en électronvolts
        self.at(T["minuscule"])
        self.sortir(E, cadreE, AN, tgA, traitsA, nHz, rep1, rt=0.6, extra=(RR.animate.move_to(E, aligned_edge=LEFT),))
        self.designer(RR[2][0], rt=0.9)
        self.at(T["ev"])
        self.p(FadeIn(dV), rt=0.6)
        self.designer(dV, rt=0.9)
        fsk = 46
        K1 = eq(fr(sym(r"\Delta E", fsk), mx(r"1\ \mathrm{eV}", WHITE, fsk)), "=",
                fr(val(r"3{,}14\times10^{-19}", r"\mathrm{J}", WHITE, 40), mx(r"1\ \mathrm{eV}", WHITE, 40)), fs=fsk)
        K2 = eq(fr(sym(r"\Delta E", fsk), mx(r"1\ \mathrm{eV}", WHITE, fsk)), "=",
                fr(val(r"3{,}14\times10^{-19}", r"\mathrm{J}", WHITE, 40), val(r"1{,}60\times10^{-19}", r"\mathrm{J}", WHITE, 40)),
                "=", mx(r"1{,}96", WHITE, fsk), fs=fsk)
        K3 = eq(r"\Delta E", "=", val(r"1{,}96", r"\mathrm{eV}", RES, 50), fs=50)
        pageK = VGroup(K1, K2, K3).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.caser(pageK, top=RR.get_bottom()[1] - 0.45, x=2.75, w=7.4)
        self.at(T["c1"])
        self.p(Write(K1[0]), Write(K1[1]), Create(K1[2][1]), FadeIn(K1[2][2]), rt=0.7)
        self.vol(RR[2], K1[2][0], rt=0.9)
        self.at(T["remplace_ev"])
        self.designer(K1[2][2], rt=0.9)
        self.at(T["c2"])
        self.p(Write(K2[0]), Write(K2[1]), Create(K2[2][1]), rt=0.6)
        self.vol(K1[2][0], K2[2][0], rt=0.9)
        self.vol(dV[2], K2[2][2], rt=1.0)
        traitsJ = self.barrer(K2[2][0][1][0], K2[2][2][1][0])
        self.p(Write(K2[3]), Write(K2[4]), rt=0.8)
        self.at(T["res_ev"])
        self.p(Write(K3), rt=0.9)
        self.eclair(K3[2], RES)
        self.at(T["phrase_ev"])
        rep2 = self.conclusion(r"Un photon de ce laser rouge transporte une énergie $\Delta E = 1{,}96\ \mathrm{eV}$.")

        # Pourquoi certaines radiations sont dangereuses
        self.at(T["danger"] - 0.45)
        self.vider(rt=0.4)
        self.cur_q = None
        tdg = tx("Pourquoi certaines radiations sont dangereuses", 32).move_to([0, 2.45, 0])
        self.p(FadeIn(tdg), rt=0.6)
        self.at(T["uv3"])
        kb = 0.95
        bR = Rectangle(width=1.96 * kb, height=0.4, stroke_width=0, fill_color=LASER, fill_opacity=0.9)
        bU = Rectangle(width=3 * 1.96 * kb, height=0.4, stroke_width=0, fill_color="#B39DDB", fill_opacity=0.9)
        bR.move_to([-3.2, 1.45, 0], aligned_edge=LEFT)
        bU.move_to([-3.2, 0.8, 0], aligned_edge=LEFT)
        nR = tx("photon rouge", 24).next_to(bR, LEFT, buff=0.25)
        nU = tx("photon UV", 24).next_to(bU, LEFT, buff=0.25).align_to(nR, RIGHT)
        vR = val(r"1{,}96", r"\mathrm{eV}", ENER, 32).next_to(bR, RIGHT, buff=0.2)
        vU = mx(r"\approx 3\times1{,}96\ \mathrm{eV}", ENER, 32).next_to(bU, RIGHT, buff=0.2)
        self.p(GrowFromEdge(bR, LEFT), FadeIn(nR), FadeIn(vR), rt=0.7)
        self.p(GrowFromEdge(bU, LEFT), FadeIn(nU), FadeIn(vU), rt=0.9)
        self.at(T["molecule"])
        mol = molecule().move_to([2.2, -1.1, 0])
        lab_mol = tx("molécule de la peau", 22, SOFT).next_to(mol, DOWN, buff=0.2)
        phU = photon([-2.6, -1.0, 0], [1.4, -1.0, 0], "#B39DDB", lam=0.22, A=0.2)
        self.p(FadeIn(mol), FadeIn(lab_mol), rt=0.5)
        self.p(Create(phU), rt=0.7)
        mol_cassee = molecule().move_to([2.2, -1.1, 0])
        mol_cassee[1].set_opacity(0)
        mol_cassee[4].shift(RIGHT * 0.45 + UP * 0.25)
        self.p(FadeOut(phU), Transform(mol, mol_cassee), rt=0.6)

        # Analogie : balles de ping-pong et pierre
        self.at(T["rouge"] - 0.3)
        self.sortir(mol, lab_mol, rt=0.3)
        vitre = Rectangle(width=0.18, height=2.0, stroke_color=VERRE, stroke_width=2, fill_color=VERRE, fill_opacity=0.25).move_to([3.0, -1.0, 0])
        lab_v = tx("vitre", 22, SOFT).next_to(vitre, DOWN, buff=0.15)
        self.p(FadeIn(vitre), FadeIn(lab_v), rt=0.5)
        rebond = ValueTracker(0.0)
        ys_b = [-0.3, -0.75, -1.2, -1.65]

        def balles():
            s = rebond.get_value()
            g = VGroup()
            for k, y in enumerate(ys_b):
                u = (s - 0.15 * k) % 1.0
                x = -1.5 + 4.25 * (2 * u if u < 0.5 else 2 - 2 * u)
                g.add(Circle(radius=0.12, stroke_color=SOFT, stroke_width=1, fill_color=WHITE, fill_opacity=1).move_to([x, y, 0]))
            return g
        bl = always_redraw(balles)
        self.at(T["pingpong"])
        lab_b = tx("1 000 balles de ping-pong", 24).move_to([-3.6, -0.6, 0])
        self.p(FadeIn(bl), FadeIn(lab_b), rt=0.5)
        self.p(rebond.animate.set_value(1.0), rt=1.2, rate_func=linear)
        bl.clear_updaters()
        self.at(T["pierre"])
        self.p(FadeOut(bl), rt=0.3)
        pierre = Polygon([-0.25, -0.15, 0], [0.05, -0.3, 0], [0.3, -0.05, 0], [0.15, 0.25, 0], [-0.2, 0.2, 0],
                         stroke_color=SOFT, stroke_width=1.5, fill_color="#7E8794", fill_opacity=1).move_to([-1.4, -1.0, 0])
        lab_s = tx("1 pierre", 24).move_to([-3.6, -1.5, 0])
        self.p(FadeIn(pierre), FadeIn(lab_s), rt=0.4)
        self.p(pierre.animate.move_to([2.6, -1.0, 0]), rt=0.6)
        fissures = VGroup(*[Line([3.0, -1.0, 0], [3.0 + 0.5 * math.cos(a), -1.0 + 0.5 * math.sin(a), 0], color=WHITE, stroke_width=2)
                            for a in (0.4, 1.3, 2.2, 3.4, 4.3, 5.4)])
        self.p(Create(fissures), rt=0.4)
        self.at(T["lampe"])
        lamp = tx("Des heures sous une lampe rouge : pas de coup de soleil", 26, SOFT).move_to([0, 0.15, 0])
        self.p(FadeIn(lamp), rt=0.6)
        self.at(T["conclu"])
        concl = VGroup(phrase(["Plus ", (r"\nu", TEMPS), " est grande, plus le photon est énergétique :"], 28),
                       tx("la radiation est plus dangereuse", 28)).arrange(DOWN, buff=0.2).move_to([0, -0.6, 0])
        self.sortir(vitre, lab_v, pierre, fissures, lab_b, lab_s, lamp, rt=0.4)
        self.p(FadeIn(concl), rt=0.6)
        self.eclair(concl, rt=1.0)

        # =============================================================
        #  4. QUANTIFICATION DE L'ÉNERGIE DES ATOMES
        # =============================================================
        self.at(T["lumiere_ok"] - 0.3)
        self.vider(rt=0.4)
        self.at(T["matiere2"])
        self.set_q("4 · Énergie des atomes")
        self.at(T["bohr"])
        bohr = tx("1913 · Niels Bohr", 32).move_to([0, 2.35, 0])
        self.p(FadeIn(bohr), rt=0.7)
        self.at(T["importe"])
        q1 = tx("Un atome ne peut pas avoir n'importe quelle énergie", 28).move_to([0, 1.45, 0])
        self.p(FadeIn(q1), rt=0.7)
        self.at(T["valeurs"])
        q2 = tx("seulement certaines valeurs bien précises", 28).next_to(q1, DOWN, buff=0.3)
        self.p(FadeIn(q2), rt=0.6)
        self.at(T["escalier"])
        ex0, ey0, ew, eh = -6.2, -2.4, 0.8, 0.5
        pts_e = [[ex0, ey0, 0]]
        for k in range(5):
            pts_e += [[ex0 + ew * k, ey0 + eh * (k + 1), 0], [ex0 + ew * (k + 1), ey0 + eh * (k + 1), 0]]
        pts_e += [[ex0 + ew * 5, ey0, 0]]
        marches = Polygon(*pts_e, stroke_color=SOFT, stroke_width=2.5, fill_color=GRIS, fill_opacity=1)
        bille = Circle(radius=0.15, stroke_width=0, fill_color=LUM, fill_opacity=1).move_to([ex0 + ew * 1.5, ey0 + eh * 2 + 0.15, 0])
        self.p(FadeIn(marches), FadeIn(bille), rt=0.8)
        self.at(T["jamais"])
        # bille « entre deux marches » : à mi-hauteur entre la 3e et la 4e marche, impossible
        fant = Circle(radius=0.15, stroke_color=LUM, stroke_width=2, fill_color=LUM, fill_opacity=0.25).move_to(
            [ex0 + ew * 2.5, ey0 + eh * 3.5, 0])
        croix = VGroup(Line(fant.get_corner(UL), fant.get_corner(DR), color=ROUGE_X, stroke_width=4),
                       Line(fant.get_corner(UR), fant.get_corner(DL), color=ROUGE_X, stroke_width=4))
        self.p(FadeIn(fant), Create(croix), rt=0.6)
        self.at(T["quantifiee"])
        q3 = phrase(["L'énergie de l'atome est ", "quantifiée"], 32).move_to([2.6, -1.3, 0])
        self.p(FadeIn(q3), rt=0.6)
        self.souligner(q3[1])

        # Diagramme de niveaux d'énergie
        self.at(T["niveau"] - 0.4)
        self.vider(rt=0.4)
        D = diagramme()
        tr = D["traits"]
        self.p(FadeIn(D["axe"]), *[Create(tr[n]) for n in NIV], rt=1.0)
        self.p(*[FadeIn(D["noms"][n]) for n in NIV], rt=0.6)
        lab_n = phrase(["niveaux d'énergie ", (r"E_n", WHITE)], 28).move_to([1.4, 2.3, 0], aligned_edge=LEFT)
        self.p(FadeIn(lab_n), rt=0.5)
        self.at(T["diag"])
        lab_d = tx("diagramme de niveaux d'énergie", 24, SOFT).next_to(lab_n, DOWN, buff=0.25).align_to(lab_n, LEFT)
        self.p(FadeIn(lab_d), rt=0.5)
        self.at(T["trait"])
        self.p(LaggedStart(*[Indicate(tr[n], color=ABSO, scale_factor=1.03) for n in NIV], lag_ratio=0.2), rt=1.2)
        self.at(T["hydro"])
        lab_h = tx("Atome d'hydrogène", 28).next_to(lab_d, DOWN, buff=0.35).align_to(lab_n, LEFT)
        self.p(FadeIn(lab_h), rt=0.5)
        for n, cle in ((1, "e1"), (2, "e2"), (3, "e3"), (4, "e4")):
            self.at(T[cle])
            self.p(FadeIn(D["vals"][n], shift=RIGHT * 0.1), rt=0.4)
            self.designer(D["noms"][n], rt=0.7)
        self.at(T["zero"])
        self.p(Create(D["hauts"]), Create(D["zero"]), FadeIn(D["v0"]), rt=0.8)
        self.at(T["resserrent"])
        self.designer(VGroup(tr[3], tr[4], D["hauts"]), rt=1.0)
        self.at(T["negatives"])
        self.sortir(lab_n, lab_d, lab_h, rt=0.4)
        lab_0 = tx("électron arraché à l'atome", 22, SOFT).next_to(D["zero"], RIGHT, buff=0.2)
        self.p(FadeIn(lab_0), rt=0.5)
        self.at(T["arrache"])
        self.designer(lab_0, rt=0.9)
        self.at(T["retenu"])
        ret = VGroup(tx("Plus l'énergie est basse,", 24), tx("plus l'électron est retenu par le noyau", 24)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        ret.move_to([-1.2, -0.45, 0], aligned_edge=LEFT)
        self.p(FadeIn(ret), rt=0.6)
        self.at(T["fond"])
        lab_f = tx("état fondamental (le plus stable)", 24).next_to(D["noms"][1], RIGHT, buff=0.3)
        self.p(FadeIn(lab_f), rt=0.6)
        self.designer(tr[1], rt=0.8)
        self.at(T["excites"])
        self.sortir(ret, rt=0.3)
        bEx = Brace(VGroup(D["noms"][2], D["noms"][4]), RIGHT, color=SOFT, buff=0.15)
        lab_ex = tx("états excités, instables", 24).next_to(bEx, RIGHT, buff=0.15)
        self.p(GrowFromCenter(bEx), FadeIn(lab_ex), rt=0.7)

        # =============================================================
        #  5. ÉMISSION DE LUMIÈRE
        # =============================================================
        self.at(T["relier"] - 0.4)
        self.sortir(ret, lab_f, bEx, lab_ex, lab_0, rt=0.4)
        self.set_q("5 · Émission de lumière")
        self.at(T["transition"])
        tt = phrase(["Passage d'un niveau à un autre : une ", "transition"], 28).move_to([2.4, 2.2, 0])
        self.p(FadeIn(tt), rt=0.6)
        self.souligner(tt[1])
        self.at(T["choc"])
        ch_at = Circle(radius=0.35, stroke_color=WHITE, stroke_width=2, fill_color=GRIS, fill_opacity=1).move_to([0.6, 1.0, 0])
        ch_e = electron(r=0.1, c=WHITE).move_to([-1.0, 1.0, 0])
        ch_f = Arrow([-0.85, 1.0, 0], [0.2, 1.0, 0], buff=0, color=SOFT, stroke_width=2.5, tip_length=0.14)
        ch_t = tx("choc d'une particule", 22, SOFT).next_to(ch_at, RIGHT, buff=0.3)
        self.p(FadeIn(ch_at), FadeIn(ch_e), GrowArrow(ch_f), FadeIn(ch_t), rt=0.8)
        self.at(T["emission"])
        ab_t = tx("ou émission / absorption de lumière", 22, SOFT).next_to(ch_t, DOWN, buff=0.35).align_to(ch_t, LEFT)
        ab_p = photon([-1.0, ab_t.get_y(), 0], [0.5, ab_t.get_y(), 0], LUM, lam=0.22, A=0.14)
        self.p(FadeIn(ab_p), FadeIn(ab_t), rt=0.6)

        self.at(T["e3e2"])
        self.sortir(ch_at, ch_e, ch_f, ch_t, ab_t, ab_p, tt, rt=0.4)
        xa = -3.2
        eA = electron_sur(3, xa)
        self.p(FadeIn(eA, scale=1.5), rt=0.5)
        self.designer(D["noms"][3], rt=0.8)
        self.at(T["redesc"])
        flD = DashedLine([xa, yE(NIV[3]) - 0.2, 0], [xa, yE(NIV[2]) + 0.2, 0], color=SOFT, stroke_width=2)
        self.p(Create(flD), rt=0.6)
        self.designer(D["noms"][2], rt=0.8)

        self.at(T["variation_a"])
        va1 = phrase(["Variation d'énergie de l'atome :"], 26).move_to([2.4, 1.25, 0])
        va2 = mx(r"E_{\mathrm{finale}} - E_{\mathrm{initiale}} = E_2 - E_3", WHITE, 42).next_to(va1, DOWN, buff=0.25)
        self.p(FadeIn(va1), rt=0.5)
        self.p(Write(va2), rt=1.2)
        self.at(T["negative"])
        va3 = mx(r"E_2 - E_3 < 0", WHITE, 42).next_to(va2, DOWN, buff=0.3)
        va4 = tx("l'atome perd de l'énergie", 22, SOFT)
        VGroup(va3, va4).arrange(RIGHT, buff=0.35).next_to(va2, DOWN, buff=0.3)
        self.p(FadeIn(va3), rt=0.6)
        self.at(T["perd"])
        self.p(FadeIn(va4), rt=0.5)
        self.at(T["positive"])
        va5 = tx("Or l'énergie d'un photon est toujours positive :", 22).next_to(va3, DOWN, buff=0.45).set_x(2.4)
        self.p(FadeIn(va5), rt=0.6)
        self.at(T["abs"])
        fa = eq(r"\Delta E", "=", mx(r"|E_2 - E_3|", WHITE, 52), fs=52).next_to(va5, DOWN, buff=0.3)
        self.p(Write(fa), rt=1.0)
        self.eclair(fa, rt=1.0)
        self.at(T["ecart"])
        bE = Brace(Line([XFIN, yE(NIV[2]), 0], [XFIN, yE(NIV[3]), 0]), RIGHT, color=ENER, buff=0.15)
        bE.move_to([-4.75, (yE(NIV[2]) + yE(NIV[3])) / 2, 0])
        bEl = sym(r"\Delta E", 34).next_to(bE, RIGHT, buff=0.1)
        self.p(GrowFromCenter(bE), FadeIn(bEl), rt=0.7)

        self.at(T["disparait"])
        self.sortir(va1, va2, va3, va4, va5, rt=0.4, extra=(fa.animate.move_to([2.4, 1.5, 0]),))
        self.at(T["photon_e"])
        y3, y2 = yE(NIV[3]), yE(NIV[2])
        phE = photon([xa + 0.25, (y3 + y2) / 2, 0], [xa + 1.25, (y3 + y2) / 2 - 0.45, 0], LASER, lam=0.28, A=0.15)
        self.p(eA.animate.move_to([xa, y2, 0]), Create(phE), FadeOut(flD), rt=1.2)
        self.at(T["emporte"])
        lab_ph = sym(r"\Delta E", 30).next_to(phE, RIGHT, buff=0.1)
        self.p(FadeIn(lab_ph), rt=0.5)
        self.designer(lab_ph, rt=0.8)

        self.at(T["radiation"])
        fl1 = eq(r"\Delta E", "=", fr(eq("h", r"\times", "c", fs=52), r"\lambda", 52), fs=52).move_to([2.4, -0.4, 0])
        self.p(Write(fl1), rt=1.0)
        self.at(T["isolant"])
        self.designer(fl1[2][2], rt=0.8)
        self.at(T["lambda_f"])
        fl2 = eq(r"\lambda", "=", fr(eq("h", r"\times", "c", fs=52), r"\Delta E", 52), fs=52).move_to([2.4, -2.0, 0])
        self.glisser([(fl1[0].copy(), fl2[2][2]), (fl1[2][2].copy(), fl2[0]), (fl1[1].copy(), fl2[1]),
                      (fl1[2][0].copy(), fl2[2][0]), (fl1[2][1].copy(), fl2[2][1])], rt=1.3)
        self.eclair(fl2, rt=1.0)

        # ---- Calcul de la longueur d'onde émise (E₃ → E₂) ----
        self.at(T["calcul"] - 0.4)
        self.sortir(fa, fl1, fl2, phE, lab_ph, rt=0.4)
        qc = phrase(["Longueur d'onde émise lors de la transition ", (r"E_3 \rightarrow E_2", WHITE)], 24).move_to([2.6, 2.45, 0])
        qc2 = VGroup()
        self.p(FadeIn(qc), rt=0.7)
        fsc = 44
        E1_ = eq(r"\Delta E", "=", mx(r"|E_2 - E_3|", WHITE, fsc), fs=fsc)
        AN1 = eq(r"\Delta E", "=", mx(r"|", WHITE, fsc), val(r"{-}3{,}39", r"\mathrm{eV}", WHITE, fsc), mx("-", WHITE, fsc),
                 mx("(", WHITE, fsc), val(r"{-}1{,}51", r"\mathrm{eV}", WHITE, fsc), mx(")", WHITE, fsc), mx(r"|", WHITE, fsc), fs=fsc, buff=0.1)
        R1 = eq(r"\Delta E", "=", mx(r"|{-}1{,}88\ \mathrm{eV}|", WHITE, fsc), "=", val(r"1{,}88", r"\mathrm{eV}", RES, fsc), fs=fsc)
        pageA = VGroup(E1_, AN1, R1).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        self.caser(pageA, top=1.25, x=2.6, w=7.6)
        self.at(T["litt1"])
        self.p(Write(E1_), rt=0.9)
        cad1 = self.encadre(E1_)
        self.at(T["an1"])
        tg1 = self.tag_an(AN1)
        self.p(Write(AN1[0]), Write(AN1[1]), Write(AN1[2]), Write(AN1[4]), Write(AN1[5]), Write(AN1[7]), Write(AN1[8]), rt=0.6)
        self.vol(D["vals"][2], AN1[3][0], rt=1.0)
        self.p(FadeIn(AN1[3][1]), rt=0.2)
        self.vol(D["vals"][3], AN1[6][0], rt=1.0)
        self.p(FadeIn(AN1[6][1]), rt=0.2)
        self.at(T["abs188"])
        self.p(Write(R1[0]), Write(R1[1]), Write(R1[2]), rt=0.8)
        self.at(T["res188"])
        self.p(Write(R1[3]), Write(R1[4]), rt=0.8)
        self.eclair(R1[4], RES)

        self.at(T["joules2"] - 0.3)
        J0 = eq(r"\Delta E", "=", val(r"1{,}88", r"\mathrm{eV}", RES, fsc), fs=fsc)
        J1 = eq(r"\Delta E", "=", val(r"1{,}88\times", (r"1\ \mathrm{eV}",), WHITE, fsc), fs=fsc)
        J2 = eq(r"\Delta E", "=", mx(r"1{,}88\times", WHITE, fsc), val(r"1{,}60\times10^{-19}", r"\mathrm{J}", WHITE, fsc), "=",
                val(r"3{,}01\times10^{-19}", r"\mathrm{J}", RES, fsc), fs=fsc)
        pageB = VGroup(J0, J1, J2).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.caser(pageB, top=1.25, x=2.6, w=7.6)
        self.sortir(E1_, cad1, AN1, tg1, R1[0], R1[1], R1[2], R1[3], rt=0.4,
                    extra=(ReplacementTransform(R1[4], J0[2]),))
        self.p(FadeIn(J0[0]), FadeIn(J0[1]), rt=0.3)
        self.p(Write(J1), rt=0.9)
        self.at(T["remplace2"])
        self.designer(J1[2][1][0], rt=0.8)
        self.p(Write(J2[0]), Write(J2[1]), Write(J2[2]), rt=0.6)
        self.vol(J1[2][1][0], J2[3], rt=1.0)
        self.at(T["res_j"])
        self.p(Write(J2[4]), Write(J2[5]), rt=0.8)
        self.eclair(J2[5], RES)

        # λ = h × c / ΔE
        self.at(T["longueur"] - 0.3)
        self.sortir(J0, J1, J2[0], J2[1], J2[2], J2[3], J2[4], rt=0.4)
        dE_c = eq(r"\Delta E", "=", val(r"3{,}01\times10^{-19}", r"\mathrm{J}", WHITE, 30), fs=30)
        dH_c = eq("h", "=", val(r"6{,}63\times10^{-34}", (r"\mathrm{J}", r"\cdot", r"\mathrm{s}"), WHITE, 30), fs=30)
        dC_c = eq("c", "=", val(r"3{,}00\times10^{8}", (r"\mathrm{m}", r"\cdot", r"\mathrm{s^{-1}}"), WHITE, 30), fs=30)
        donC = VGroup(dE_c, dH_c, dC_c).arrange(RIGHT, buff=0.5)
        cadC = SurroundingRectangle(donC, color=SOFT, buff=0.18, corner_radius=0.12, stroke_width=1.5)
        gC = VGroup(cadC, donC)
        ajuster(gC, 7.8)
        gC.move_to([2.6, 1.75, 0])
        self.p(Create(cadC), FadeIn(dH_c), FadeIn(dC_c), ReplacementTransform(J2[5], dE_c[2]), FadeIn(dE_c[0]), FadeIn(dE_c[1]), rt=0.8)
        fsl = 44
        E2_ = eq(r"\lambda", "=", fr(eq("h", r"\times", "c", fs=fsl), r"\Delta E", fsl), fs=fsl)
        AN2 = eq(r"\lambda", "=", frac(row(val(r"6{,}63\times10^{-34}", (r"\mathrm{J}", r"\cdot", r"\mathrm{s}"), WHITE, 36), mx(r"\times", WHITE, 36),
                                           val(r"3{,}00\times10^{8}", (r"\mathrm{m}", r"\cdot", r"\mathrm{s^{-1}}"), WHITE, 36), buff=0.12),
                                       val(r"3{,}01\times10^{-19}", r"\mathrm{J}", WHITE, 36)), fs=fsl)
        R2 = eq(r"\lambda", "=", val(r"6{,}61\times10^{-7}", r"\mathrm{m}", WHITE, fsl), "=",
                val(r"661\times10^{-9}", r"\mathrm{m}", WHITE, fsl), "=", val("661", r"\mathrm{nm}", RES, fsl), fs=fsl)
        pageC = VGroup(E2_, AN2, R2).arrange(DOWN, aligned_edge=LEFT, buff=0.9)
        R2.shift(UP * 0.4)
        self.caser(pageC, top=0.6, x=2.6, w=7.6)
        self.at(T["litt2"])
        self.p(Write(E2_), rt=0.8)
        cad2 = self.encadre(E2_, rt=0.8)
        self.at(T["an2"])
        tg2 = self.tag_an(AN2)
        self.p(Write(AN2[0]), Write(AN2[1]), Write(AN2[2][0][1]), Create(AN2[2][1]), rt=0.5)
        self.vol(dH_c[2], AN2[2][0][0], rt=1.0)
        self.at(T["an2_c"])
        self.vol(dC_c[2], AN2[2][0][2], rt=1.0)
        self.at(T["an2_de"])
        self.vol(dE_c[2], AN2[2][2], rt=1.0)
        traitsL = self.barrer(AN2[2][0][0][1][0], AN2[2][2][1][0], AN2[2][0][0][1][2], AN2[2][0][2][1][2])
        self.at(T["res_l"])
        self.p(Write(R2[0]), Write(R2[1]), Write(R2[2]), rt=0.9)
        self.at(T["nm"])
        self.p(Write(R2[3]), Write(R2[4]), Write(R2[5]), Write(R2[6]), rt=1.0)
        self.eclair(R2[6], RES)
        self.at(T["phrase_l"])
        rep3 = self.conclusion(r"Lors de la transition $E_3 \rightarrow E_2$, l'hydrogène émet une radiation rouge de longueur d'onde $\lambda = 661\ \mathrm{nm}$.")
        self.at(T["mesure"])
        mes = tx("valeur mesurée : 656 nm (écart dû aux arrondis)", 22, SOFT).next_to(R2, DOWN, buff=0.18).align_to(R2, LEFT)
        self.p(FadeIn(mes), rt=0.6)

        # Raies de l'hydrogène
        self.at(T["fixes"] - 0.4)
        self.sortir(gC, E2_, cad2, AN2, tg2, traitsL, R2, rep3, mes, qc, qc2, bE, bEl, rt=0.5)
        tf = VGroup(tx("Niveaux fixes, donc écarts fixes :", 28), tx("seulement certaines radiations", 28)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        tf.move_to([2.4, 2.2, 0])
        self.p(FadeIn(tf), rt=0.7)
        sx0, sx1 = -0.5, 5.1
        xl_ = lambda l: sx0 + (l - 400) / 400 * (sx1 - sx0)
        spH = spectre_bande(sx0, sx1, 0.55, 0.5)
        axH = axe_nm(sx0, sx1, 0.1)
        labH = tx("spectre d'émission de l'hydrogène", 22, SOFT).next_to(spH, UP, buff=0.12)
        self.p(FadeIn(spH), FadeIn(axH), FadeIn(labH), rt=0.8)
        self.at(T["raie_r"])
        e2b = electron_sur(3, -4.4)
        self.p(FadeIn(e2b, scale=1.5), rt=0.4)
        f32 = Arrow([-4.4, yE(NIV[3]) - 0.14, 0], [-4.4, yE(NIV[2]) + 0.14, 0], buff=0, color=wl_color(656), stroke_width=4, tip_length=0.18)
        rR = Rectangle(width=0.06, height=0.46, stroke_width=0, fill_color=wl_color(656), fill_opacity=1).move_to([xl_(656), 0.55, 0])
        self.p(GrowArrow(f32), e2b.animate.move_to([-4.4, yE(NIV[2]), 0]), FadeIn(rR), rt=1.0)
        lR = mx(r"656\ \mathrm{nm}", wl_color(656), 26).next_to(rR, DOWN, buff=0.55)
        self.p(FadeIn(lR), rt=0.4)
        self.at(T["raie_b"])
        e4b = electron_sur(4, -4.0)
        self.p(FadeIn(e4b, scale=1.5), rt=0.4)
        f42 = Arrow([-4.0, yE(NIV[4]) - 0.14, 0], [-4.0, yE(NIV[2]) + 0.14, 0], buff=0, color=wl_color(486), stroke_width=4, tip_length=0.18)
        rB = Rectangle(width=0.06, height=0.46, stroke_width=0, fill_color=wl_color(486), fill_opacity=1).move_to([xl_(486), 0.55, 0])
        self.p(GrowArrow(f42), e4b.animate.move_to([-4.0, yE(NIV[2]), 0]), FadeIn(rB), rt=1.0)
        lB = mx(r"\approx 490\ \mathrm{nm}", wl_color(486), 26).next_to(rB, DOWN, buff=0.55)
        self.p(FadeIn(lB), rt=0.4)
        rV = VGroup(*[Rectangle(width=0.05, height=0.46, stroke_width=0, fill_color=wl_color(l), fill_opacity=1).move_to([xl_(l), 0.55, 0])
                      for l in (434, 410)])
        self.p(FadeIn(rV), rt=0.6)
        self.at(T["chaque"])
        spNa = spectre_bande(sx0, sx1, -1.4, 0.4, [(498, 0.03), (515, 0.03), (568, 0.04), (589, 0.08), (615, 0.04)])
        spHg = spectre_bande(sx0, sx1, -2.05, 0.4, [(405, 0.04), (436, 0.05), (546, 0.05), (577, 0.04), (579, 0.04)])
        nNa = tx("sodium", 22, SOFT).next_to(spNa, LEFT, buff=0.2)
        nHg = tx("mercure", 22, SOFT).next_to(spHg, LEFT, buff=0.2)
        self.p(FadeIn(spNa), FadeIn(nNa), rt=0.6)
        self.at(T["sodium"])
        self.p(FadeIn(spHg), FadeIn(nHg), rt=0.6)
        self.at(T["code"])
        cb = tx("comme un code-barres", 26).next_to(tf, DOWN, buff=0.2).align_to(tf, LEFT)
        self.p(FadeIn(cb), rt=0.6)
        self.grossir(spH, rt=0.9)

        # =============================================================
        #  6. ABSORPTION DE LUMIÈRE
        # =============================================================
        self.at(T["absorption"] - 0.4)
        self.sortir(tf, spH, axH, labH, rR, rB, rV, lR, lB, spNa, spHg, nNa, nHg, cb, f32, f42, e2b, e4b, eA, rt=0.4)
        self.set_q("6 · Absorption de lumière")
        ta = tx("L'absorption : le chemin inverse", 30).move_to([2.4, 2.3, 0])
        self.p(FadeIn(ta), rt=0.6)
        self.at(T["monter"])
        m1 = VGroup(phrase(["Monter de ", (r"E_1", WHITE), " à ", (r"E_2", WHITE), " (plus élevé) :"], 24),
                    tx("l'atome reçoit de l'énergie", 24)).arrange(DOWN, buff=0.12).move_to([2.4, 1.45, 0])
        self.p(FadeIn(m1), rt=0.7)
        self.at(T["positif"])
        m2 = mx(r"E_2 - E_1 > 0", WHITE, 42).move_to([2.4, 0.6, 0])
        self.p(FadeIn(m2), rt=0.6)
        self.at(T["abs2"])
        m3 = eq(r"\Delta E", "=", mx(r"|E_2 - E_1| = E_2 - E_1", WHITE, 46), fs=46).move_to([2.4, -0.1, 0])
        self.p(Write(m3), rt=1.0)
        self.at(T["condition"])
        m4 = phrase(["Condition : le photon apporte exactement ", (r"\Delta E", ENER)], 24).move_to([2.4, -0.85, 0])
        self.p(FadeIn(m4), rt=0.7)
        self.souligner(m4[0])
        self.at(T["distrib"])
        boite = RoundedRectangle(corner_radius=0.08, width=0.9, height=1.2, stroke_color=SOFT, stroke_width=2, fill_color=GRIS, fill_opacity=1).move_to([-0.6, -1.9, 0])
        fente = Rectangle(width=0.08, height=0.35, stroke_width=0, fill_color="#111318", fill_opacity=1).move_to([-0.4, -1.65, 0])
        dis_t = VGroup(tx("un distributeur qui n'accepte", 22, SOFT), tx("que l'appoint exact :", 22, SOFT),
                       tx("ni plus, ni moins", 22, SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.1).next_to(boite, RIGHT, buff=0.3)
        self.p(FadeIn(boite), FadeIn(fente), FadeIn(dis_t), rt=0.7)

        # Deux atomes sur E₂
        self.at(T["hydro2"])
        self.sortir(m1, m2, m4, boite, fente, dis_t, rt=0.4, extra=(m3.animate.move_to([2.4, 1.55, 0]),))
        xA, xB = -4.3, -3.3
        aA = electron_sur(2, xA)
        aB = electron_sur(2, xB)
        self.p(FadeIn(aA, scale=1.5), FadeIn(aB, scale=1.5), rt=0.6)
        g23 = mx(r"E_3 - E_2 = 1{,}88\ \mathrm{eV}", WHITE, 34).move_to([3.3, 0.85, 0])
        g24 = mx(r"E_4 - E_2 = 2{,}54\ \mathrm{eV}", WHITE, 34).next_to(g23, DOWN, buff=0.25)
        self.p(FadeIn(g23), FadeIn(g24), rt=0.6)
        self.at(T["ph188"])
        A1, B1 = np.array([1.0, 0.6, 0]), np.array([xB + 0.15, yE(NIV[2]), 0])
        u1 = (B1 - A1) / np.linalg.norm(B1 - A1)
        pos1 = ValueTracker(0.0)
        ph1 = always_redraw(lambda: photon(A1 + u1 * pos1.get_value(), A1 + u1 * (pos1.get_value() + 1.3),
                                           wl_color(661), lam=0.26, A=0.15))
        l188 = tx("photon de 1,88 eV", 22).move_to([2.3, -0.3, 0])
        self.p(FadeIn(ph1), FadeIn(l188), rt=0.5)
        self.designer(g23, rt=0.8)
        self.p(pos1.animate.set_value(float(np.linalg.norm(B1 - A1)) - 1.3), FadeOut(l188), rt=1.2, rate_func=linear)
        self.at(T["absorbe"])
        ph1.clear_updaters()
        self.p(FadeOut(ph1), aB.animate.move_to([xB, yE(NIV[3]), 0]), rt=0.9)
        ok1 = MathTex(r"\checkmark", color=WHITE, font_size=40).next_to(g23, RIGHT, buff=0.3)
        self.p(FadeIn(ok1), rt=0.4)

        self.at(T["ph200"])
        A2, B2 = np.array([1.6, -2.4, 0]), np.array([xA, yE(NIV[2]), 0])
        u2 = (B2 - A2) / np.linalg.norm(B2 - A2)
        pos2 = ValueTracker(0.0)
        ph2 = always_redraw(lambda: photon(A2 + u2 * pos2.get_value(), A2 + u2 * (pos2.get_value() + 1.3),
                                           wl_color(620), lam=0.24, A=0.15))
        l200 = tx("photon de 2,00 eV", 22).move_to([2.6, -2.05, 0])
        self.p(FadeIn(ph2), FadeIn(l200), rt=0.5)
        self.at(T["plus_que"])
        cmp_ = mx(r"1{,}88 < 2{,}00 < 2{,}54", WHITE, 36).next_to(g24, DOWN, buff=0.3)
        self.p(FadeIn(cmp_), rt=0.6)
        self.at(T["aucun"])
        non = MathTex(r"\times", color=ROUGE_X, font_size=44).next_to(cmp_, RIGHT, buff=0.3)
        self.p(FadeIn(non), FadeOut(l200), rt=0.4)
        self.p(pos2.animate.set_value(float(np.linalg.norm(B2 - A2)) + 0.2), rt=1.8, rate_func=linear)
        ph2.clear_updaters()
        lsans = tx("il traverse l'atome sans effet", 22, SOFT).next_to(cmp_, DOWN, buff=0.3)
        self.p(FadeOut(ph2), FadeIn(lsans), rt=0.5)

        # Spectre d'absorption
        self.at(T["exactement"] - 0.3)
        self.sortir(ta, m3, g23, g24, ok1, cmp_, non, lsans, rt=0.4)
        tx_ = VGroup(tx("Un atome absorbe exactement", 26), tx("les radiations qu'il peut émettre", 26)).arrange(DOWN, buff=0.12).move_to([2.0, 2.25, 0])
        self.p(FadeIn(tx_), rt=0.7)
        sx0, sx1 = -1.2, 5.1
        spE = spectre_bande(sx0, sx1, 1.0, 0.5, [(656, 0.06), (486, 0.06), (434, 0.05), (410, 0.05)])
        spA = spectre_bande(sx0, sx1, -0.5, 0.5, [(656, 0.07), (486, 0.07), (434, 0.06), (410, 0.06)], continu=True)
        axA = axe_nm(sx0, sx1, -1.05)
        nE = tx("émission", 22, SOFT).next_to(spE, DOWN, buff=0.12)
        self.p(FadeIn(spE), FadeIn(nE), rt=0.6)
        self.at(T["spectre_abs"])
        nA = tx("absorption (lumière blanche à travers le gaz)", 22, SOFT).next_to(axA, DOWN, buff=0.55)
        self.p(FadeIn(spA[0]), FadeIn(spA[1]), FadeIn(axA), FadeIn(nA), rt=0.8)
        self.at(T["noires"])
        self.p(FadeIn(spA[2]), rt=0.6)
        self.at(T["colorees"])
        guides = VGroup(*[DashedLine([sx0 + (l - 400) / 400 * (sx1 - sx0), 0.72, 0], [sx0 + (l - 400) / 400 * (sx1 - sx0), -0.22, 0],
                                     color=SOFT, stroke_width=1.5) for l in (656, 486, 434, 410)])
        self.p(Create(guides), rt=0.8)

        # =============================================================
        #  À RETENIR
        # =============================================================
        self.at(T["retenir"] - 0.4)
        self.vider(rt=0.4)
        self.set_q("À retenir")
        fr_ = 25
        L1 = tx("La lumière : à la fois une onde et un ensemble de particules, les photons", fr_)
        B1 = VGroup(L1)
        L2a = phrase(["Énergie d'un photon : ", (r"\Delta E", ENER), (r"= h\times", WHITE), (r"\nu", TEMPS), ("=", WHITE),
                      (r"\dfrac{h\times c}{\lambda}", WHITE)], fr_)
        L2b = phrase(["Plus ", (r"\nu", TEMPS), " est grande, plus le photon est énergétique et la radiation dangereuse"], fr_)
        B2 = VGroup(L2a, L2b).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        L3 = tx("L'énergie d'un atome est quantifiée : niveaux d'énergie", fr_)
        B3 = VGroup(L3)
        L4a = tx("Descendre d'un niveau : émission d'un photon ; monter : absorption", fr_)
        L4b = row(phrase([(r"\Delta E", ENER), (r"= |E_2 - E_1|", WHITE)], fr_),
                  phrase([(r"\lambda", LCOL), (r"= \dfrac{h\times c}{\Delta E}", WHITE)], fr_), buff=1.0)
        B4 = VGroup(L4a, L4b).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        blocs = VGroup(B1, B2, B3, B4).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        self.caser(blocs, top=2.85, x=0, w=10.6)
        blocs.align_to([-4.1, 0, 0], LEFT)
        ic1 = VGroup(onde(-0.8, 0.0, 0, 0.15, 0.4, 0, LUM, sw=3, xr=-0.8), photon([0.15, 0, 0], [0.85, 0, 0], LUM, lam=0.18, A=0.1, sw=2))
        ic2 = photon([-0.8, 0, 0], [0.8, 0, 0], ENER, lam=0.25, A=0.18, sw=3)
        ic3 = VGroup(*[Rectangle(width=0.4, height=0.2 * (k + 1), stroke_color=SOFT, stroke_width=1.5, fill_color=GRIS,
                                 fill_opacity=1).move_to([-0.6 + 0.4 * k, 0.1 * (k + 1), 0]) for k in range(4)])
        ic4 = VGroup(Line([-0.7, -0.3, 0], [0.7, -0.3, 0], color=WHITE, stroke_width=2.5),
                     Line([-0.7, 0.3, 0], [0.7, 0.3, 0], color=WHITE, stroke_width=2.5),
                     Arrow([-0.3, 0.3, 0], [-0.3, -0.3, 0], buff=0, color=LASER, stroke_width=3, tip_length=0.12),
                     Arrow([0.3, -0.3, 0], [0.3, 0.3, 0], buff=0, color=LASER, stroke_width=3, tip_length=0.12))
        icones = [ic1, ic2, ic3, ic4]
        for ic, B in zip(icones, (B1, B2, B3, B4)):
            ajuster(ic, 1.6, max(B.height, 0.5))
            ic.move_to([-5.45, B.get_center()[1], 0])
        self.at(T["r_dual"])
        self.p(FadeIn(ic1), FadeIn(B1), rt=0.8)
        self.at(T["r_photon"])
        self.p(FadeIn(ic2), FadeIn(L2a), rt=0.8)
        self.at(T["r_freq"])
        self.p(FadeIn(L2b), rt=0.7)
        self.at(T["r_quant"])
        self.p(FadeIn(ic3), FadeIn(B3), rt=0.7)
        self.at(T["r_emis"])
        self.p(FadeIn(ic4), FadeIn(L4a), rt=0.8)
        self.at(T["r_dE"])
        self.p(FadeIn(L4b), rt=0.8)
        self.eclair(L4b[0], rt=1.0)
        self.at(T["r_lambda"])
        self.eclair(L4b[1], rt=1.0)
        self.at(FIN_VIDEO)
