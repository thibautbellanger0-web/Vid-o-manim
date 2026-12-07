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
#  VIDÉO : 1.2 – Le modèle ondulatoire de la lumière (Première spé)
# =====================================================================
# ---------- Couleurs de cette vidéo (3 couleurs d'accent, constantes) ----------
TEMPS = "#58C4DD"    # périodicité temporelle : T et ν (bleu)
LCOL = "#FF862F"     # périodicité spatiale : λ (orange)
CCOL = "#FF6F91"     # célérité c (rose)
# objets dessinés : couleurs réelles
LUM = "#E6E8EB"      # onde lumineuse « générique »
LASER = "#FF3B30"
MER = "#4FA3E0"
LIEGE = "#D9A066"
SOLEIL = "#FDB813"
TERRE = "#3D7FD9"
GRIS = "#2A2F38"

COLS = {r"\lambda": LCOL, "c": CCOL, r"\nu": TEMPS, "T": TEMPS, r"2\nu": TEMPS, r"\lambda/2": LCOL}

# ---------- Minutage : début de chaque passage lu (SRT) ----------
T = {
    # Introduction
    "titre": 0.65, "onde": 4.41, "seconde": 7.01, "mesure": 13.27, "freq": 15.57, "rel": 17.17,
    "ranger": 19.59, "rayonsX": 23.2, "radio": 24.81,
    # 1. La lumière, une onde
    "son": 26.99, "vibration": 28.47, "energie": 30.85, "matiere": 32.89, "ola": 35.35, "vague": 37.65,
    "place": 39.39, "lumiere": 42.25, "em": 45.03, "milieu": 47.41, "aucun": 49.17, "vide": 51.47,
    "celer": 56.09, "celerite": 57.97, "c": 60.3, "cval": 61.67, "km": 67.55,
    # 2. Périodicité temporelle
    "periodique": 71.75, "repete": 75.77, "bouchon": 80.01, "monte": 82.37, "fixe": 87.27,
    "reguliers": 91.87, "ptemp": 94.61, "periode": 97.25, "sec": 100.35, "frequence": 102.31,
    "freq2": 104.31, "f_son": 105.43, "nu": 107.27, "grec": 110.79, "nu_T": 113.05, "hz": 115.59,
    # 3. Périodicité spatiale
    "espace": 119.41, "avion": 122.41, "alignees": 124.99, "pareil": 128.37, "fige": 131.29,
    "motif": 133.19, "pspat": 138.37, "dist": 141.15, "lambda": 143.59, "metres": 146.01, "cretes": 147.41,
    "deux": 151.79, "temporelle": 153.93, "bouchon2": 157.75, "spatiale": 160.33, "photo2": 165.03,
    # 4. Relation λ = c / ν
    "liees": 167.35, "meca": 171.75, "suivons": 175.99, "cycle": 179.09, "premiere": 183.41,
    "avance": 186.29, "train": 191.47, "wagon": 193.53, "dvt": 198.09, "duree": 204.21,
    "vitesse_c": 206.79, "distance_l": 208.6, "lcT": 211.07, "T1nu": 215.27, "obtient": 218.3,
    "unit_l": 222.47, "unit_c": 225.49, "unit_nu": 227.75, "fixe_c": 229.33, "double": 233.91,
    "divise": 236.09, "grande": 237.61,
    # 5. Exemple : le laser rouge
    "laser": 243.12, "l633": 245.14, "calc": 248.78, "part": 251.24, "isole": 254.74, "litt": 256.42,
    "convertit": 262.34, "conv1": 265.38, "remplace1": 269.28, "conv2": 270.6, "an": 273.90,
    "an_l": 280.26, "res": 283.54, "phrase": 289.06, "oscille": 295.68,
    # 6. Couleur et longueur d'onde
    "couleur": 302.26, "oeil": 306.90, "violet": 311.36, "rouge": 313.30, "nuances": 316.00,
    "en_freq": 319.92, "f_violet": 322.70, "f_rouge": 325.46, "inverse": 328.68, "source": 333.66,
    "mono": 337.40, "seule": 340.50, "raie": 344.48, "poly": 347.56, "sodium": 350.74, "mercure": 352.46,
    "soleil": 354.84,
    # 7. Domaines des ondes électromagnétiques
    "sons": 360.60, "infra": 364.22, "pareil_l": 365.94, "oeil_l": 367.28, "nature": 370.98,
    "seules": 374.54, "uv": 377.82, "x": 384.98, "imagerie": 389.34, "gamma": 391.00, "radiot": 393.10,
    "ir": 395.08, "ir_val": 397.68, "teleco": 400.58, "mo": 402.42, "mo_val": 404.2, "four": 407.52,
    "radio_d": 409.88, "tele": 411.9, "echelle": 415.06, "appareil": 417.14, "domaine": 423.98,
    "litt2": 426.66, "remplace2": 432.10, "an2": 433.78, "an2_nu": 439.32, "res2": 441.84,
    "sur_ech": 446.42, "dom_x": 448.26, "phrase2": 449.94, "wifi": 452.44, "wifi_l": 456.76, "mo2": 458.38,
    # 8. Limites
    "limites": 461.84, "propag": 464.36, "uv_peau": 468.98, "sodium2": 474.10, "particulaire": 476.46,
    "suivante": 479.84,
    # À retenir
    "retenir": 482.56, "r_temp": 492.18, "r_spat": 501.12, "r_rel": 505.44, "r_lcT": 509.16, "r_lcnu": 511.4,
    "r_couleur": 512.68, "r_hors": 519.00, "r_final": 526.28,
    "fin": 530.74,
}
FIN_VIDEO = T["fin"] + 10.0          # 10 s de marge sur la dernière image


# ---------- Outils propres à cette vidéo ----------
def sym(s, fs=60):
    """Symbole d'une grandeur, toujours dans sa couleur (λ orange, c rose, ν et T bleus)."""
    return mx(s, COLS.get(s, WHITE), fs)


def eq(*items, fs=60, buff=0.16):
    """Ligne d'équation : chaînes LaTeX (colorées si ce sont des grandeurs) ou objets déjà construits."""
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
    """Onde sinusoïdale y = A sin(2π(x − xr)/λ − φ) tracée de x0 à x1 (φ croissant : l'onde avance vers la droite)."""
    xr = x0 if xr is None else xr
    n = n or max(16, int(abs(x1 - x0) * 14))
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append([x, y + A * math.sin(2 * PI * (x - xr) / lam - phi), 0])
    m = VMobject(stroke_color=c, stroke_width=sw)
    m.set_points_smoothly(pts)
    return m


def haut_parleur(c=SOFT):
    boite = Rectangle(width=0.35, height=0.6, stroke_color=c, stroke_width=2.5, fill_color=GRIS, fill_opacity=1)
    cone = Polygon([0.175, 0.3, 0], [0.6, 0.6, 0], [0.6, -0.6, 0], [0.175, -0.3, 0], stroke_color=c,
                   stroke_width=2.5, fill_color=GRIS, fill_opacity=1)
    return VGroup(boite, cone)


def oeil(s=1.0):
    blanc = Ellipse(width=1.0 * s, height=0.5 * s, stroke_color=WHITE, stroke_width=2.5)
    iris = Circle(radius=0.17 * s, stroke_width=0, fill_color="#6FA8DC", fill_opacity=1)
    pup = Dot(radius=0.07 * s, color="#111318")
    return VGroup(blanc, iris, pup)


def personne(x, y, c="#5B6472"):
    corps = RoundedRectangle(corner_radius=0.08, width=0.26, height=0.42, stroke_width=0, fill_color=c,
                             fill_opacity=1).move_to([x, y, 0])
    tete = Circle(radius=0.12, stroke_width=0, fill_color=LUM, fill_opacity=1).move_to([x, y + 0.36, 0])
    return VGroup(corps, tete)


def wagon(x, y, L=2.2, h=0.75):
    caisse = RoundedRectangle(corner_radius=0.1, width=L, height=h, stroke_color=SOFT, stroke_width=2,
                              fill_color="#3A4150", fill_opacity=1).move_to([x, y, 0])
    fen = VGroup(*[Rectangle(width=0.36, height=0.26, stroke_width=0, fill_color="#6B7685",
                             fill_opacity=1).move_to([x + dx, y + 0.1, 0]) for dx in (-0.6, 0, 0.6)])
    roues = VGroup(*[Circle(radius=0.13, stroke_color=SOFT, stroke_width=2, fill_color="#111318",
                            fill_opacity=1).move_to([x + dx, y - h / 2 - 0.05, 0]) for dx in (-L * 0.32, L * 0.32)])
    return VGroup(caisse, fen, roues)


def passage_niveau(x, y0, h=1.6):
    poteau = Line([x, y0, 0], [x, y0 + h, 0], color=WHITE, stroke_width=4)
    croix = VGroup(Line([x - 0.25, y0 + h - 0.15, 0], [x + 0.25, y0 + h + 0.15, 0], color="#FF5555", stroke_width=6),
                   Line([x - 0.25, y0 + h + 0.15, 0], [x + 0.25, y0 + h - 0.15, 0], color="#FF5555", stroke_width=6))
    return VGroup(poteau, croix)


def soleil_icone(r=0.7):
    disque = Circle(radius=r, stroke_width=0, fill_color=SOLEIL, fill_opacity=1)
    rayons = VGroup(*[Line(disque.get_center() + (r + 0.08) * np.array([math.cos(a), math.sin(a), 0]),
                           disque.get_center() + (r + 0.28 * r / 0.7) * np.array([math.cos(a), math.sin(a), 0]),
                           color=SOLEIL, stroke_width=3) for a in np.arange(0, TAU, TAU / 12)])
    return VGroup(disque, rayons)


def bande_visible(x0, x1, y, h, n=80):
    """Bande des couleurs du visible, de 400 nm (à gauche) à 800 nm (à droite)."""
    w = (x1 - x0) / n
    return VGroup(*[Rectangle(width=w + 0.004, height=h, stroke_width=0, fill_color=wl_color(400 + 400 * (i + 0.5) / n),
                              fill_opacity=1).move_to([x0 + w * (i + 0.5), y, 0]) for i in range(n)])


def axe_nm(x0, x1, y, fs=22, sens=1, nombres=None, lab=r"\lambda\ (\mathrm{nm})", lab_c=SOFT):
    """Échelle orientée et graduée en longueur d'onde (400 à 800 nm) entre x0 et x1.
    sens=-1 : flèche vers la gauche (pour une échelle de fréquences). Renvoie VGroup(flèche, ticks, nombres, label) + dict."""
    c = "#6B7280"
    xl = lambda l: x0 + (l - 400) / 400 * (x1 - x0)
    if sens > 0:
        fl = Arrow([x0 - 0.15, y, 0], [x1 + 0.35, y, 0], buff=0, color=c, stroke_width=2.5, tip_length=0.16,
                   max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
    else:
        fl = Arrow([x1 + 0.15, y, 0], [x0 - 0.35, y, 0], buff=0, color=c, stroke_width=2.5, tip_length=0.16,
                   max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
    ticks = VGroup(*[Line([xl(l), y - 0.07, 0], [xl(l), y + 0.07, 0], color=c, stroke_width=2) for l in range(400, 801, 100)])
    noms = {}
    nb = VGroup()
    for l in range(400, 801, 100):
        s = (nombres or {}).get(l, str(l))
        m = MathTex(s, color=SOFT, font_size=fs).next_to([xl(l), y, 0], DOWN, buff=0.16)
        noms[l] = m
        nb.add(m)
    lb = MathTex(lab, color=lab_c, font_size=fs + 4)
    if sens > 0:
        lb.next_to(fl.get_end(), RIGHT, buff=0.1)
    else:
        lb.next_to(fl.get_end(), LEFT, buff=0.1)
    return VGroup(fl, ticks, nb, lb), noms


DOMAINES = [("gamma", r"\gamma", -14, -11), ("X", "X", -11, -8), ("UV", "UV", -8, -6.4), ("vis", None, -6.4, -6.1),
            ("IR", "IR", -6.1, -3), ("MO", "micro-ondes", -3, 0), ("radio", "radio", 0, 4)]


def echelle_em(x0=-6.2, x1=5.5, y=0.0, h=0.7, fs=22):
    """Échelle des ondes électromagnétiques : blocs par domaine sur un axe de λ (m) orienté et gradué
    (échelle logarithmique, une graduation par décade). Renvoie (groupe, infos)."""
    k = (x1 - x0) / 18
    X = lambda e: x0 + (e + 14) * k
    blocs = {}
    ordre = []
    for key, lab, a, b in DOMAINES:
        if key == "vis":
            bloc = VGroup(bande_visible(X(a), X(b), y, h, n=16))
        else:
            r = Rectangle(width=X(b) - X(a), height=h, stroke_color=SOFT, stroke_width=1.5, fill_color=GRIS,
                          fill_opacity=1).move_to([(X(a) + X(b)) / 2, y, 0])
            if lab.startswith("\\"):
                t = MathTex(lab, color=WHITE, font_size=fs * 1.6)
            else:
                t = Text(lab, font_size=fs if key != "MO" else fs - 4, color=WHITE)
            ajuster(t, r.width - 0.12)
            bloc = VGroup(r, t.move_to(r))
        blocs[key] = bloc
        ordre.append(bloc)
    c = "#6B7280"
    ya = y - h / 2 - 0.22
    fl = Arrow([X(-14) - 0.1, ya, 0], [X(4) + 0.35, ya, 0], buff=0, color=c, stroke_width=2.5, tip_length=0.16,
               max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
    ticks = VGroup(*[Line([X(e), ya - 0.07, 0], [X(e), ya + 0.07, 0], color=c, stroke_width=2) for e in range(-14, 5)])
    nums = {}
    nb = VGroup()
    for e in range(-14, 5, 2):
        m = MathTex("1" if e == 0 else r"10^{%d}" % e, color=SOFT, font_size=fs).next_to([X(e), ya, 0], DOWN, buff=0.14)
        nums[e] = m
        nb.add(m)
    lb = MathTex(r"\lambda\ (\mathrm{m})", color=SOFT, font_size=fs + 4).next_to(fl.get_end(), RIGHT, buff=0.1)
    axe = VGroup(fl, ticks, nb, lb)
    lab_vis = Text("visible", font_size=fs - 2, color=WHITE).next_to(blocs["vis"], UP, buff=0.1)
    g = VGroup(*ordre, axe)
    return g, {"blocs": blocs, "ordre": ordre, "axe": axe, "nums": nums, "X": X, "ya": ya, "lab_vis": lab_vis}


def spectre_bande(x0, x1, y, h, raies=(), continu=False):
    """Spectre d'émission : fond noir et raies colorées (ou spectre continu)."""
    fond = Rectangle(width=x1 - x0, height=h, stroke_color=SOFT, stroke_width=1.5, fill_color="#05060A",
                     fill_opacity=1).move_to([(x0 + x1) / 2, y, 0])
    g = VGroup(fond)
    if continu:
        g.add(bande_visible(x0, x1, y, h, n=60))
    xl = lambda l: x0 + (l - 400) / 400 * (x1 - x0)
    traits = VGroup(*[Rectangle(width=ep, height=h - 0.04, stroke_width=0, fill_color=wl_color(l),
                                fill_opacity=1).move_to([xl(l), y, 0]) for l, ep in raies])
    g.add(traits)
    return g


def laser_icone():
    corps = RoundedRectangle(corner_radius=0.08, width=1.3, height=0.55, stroke_color=SOFT, stroke_width=2,
                             fill_color="#3A4150", fill_opacity=1)
    nez = Rectangle(width=0.14, height=0.22, stroke_width=0, fill_color=SOFT, fill_opacity=1).next_to(corps, RIGHT, buff=0)
    return VGroup(corps, nez)


def photo_mer(w=5.2, h=3.2, n=6, sw=4):
    """Photo de la mer prise d'avion : crêtes des vagues légèrement ondulées, parallèles et régulièrement espacées,
    chacune suivie d'une bande d'écume plus claire. Renvoie (VGroup(cadre, crêtes, écume), pas, abscisse(i, y))."""
    cadre = Rectangle(width=w, height=h, stroke_color=WHITE, stroke_width=3, fill_color="#2F6FA3", fill_opacity=0.9)
    pas = w / (n + 0.5)
    ond = lambda y: 0.09 * math.sin(2 * PI * y / (h * 0.55))
    absc = lambda i, y: -w / 2 + pas * (i + 0.6) + ond(y)       # abscisse de la crête i à la hauteur y (repère de la photo)
    cretes, ecume = VGroup(), VGroup()
    for i in range(n):
        ys = [-h / 2 + 0.1 + (h - 0.2) * k / 30 for k in range(31)]
        pts = [[absc(i, y), y, 0] for y in ys]
        c_ = VMobject(stroke_color="#E8F4FF", stroke_width=sw)
        c_.set_points_smoothly(pts)
        cretes.add(c_)
        ecume.add(Polygon(*pts, *[[p[0] + 0.32, p[1], 0] for p in reversed(pts)], stroke_width=0,
                          fill_color="#7FB8E6", fill_opacity=0.45))
    return VGroup(cadre, cretes, ecume), pas, absc


def icone_bouchon(s=1.0):
    """Petite mer avec un bouchon (périodicité temporelle)."""
    vague = onde(-0.8 * s, 0.8 * s, 0, 0.12 * s, 0.8 * s, 0, MER, sw=3, xr=-0.8 * s)
    b = Circle(radius=0.1 * s, stroke_color=WHITE, stroke_width=1.5, fill_color=LIEGE, fill_opacity=1).move_to([0, 0, 0])
    return VGroup(vague, b)


def icone_photo(s=1.0):
    g, _, _ = photo_mer(1.4 * s, 0.9 * s, n=4, sw=2.5)
    return VGroup(g[0], g[2], g[1])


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
        self.hdr_ex = tx("1.2 · Modèle ondulatoire de la lumière", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr_ex)

        # =============================================================
        #  INTRODUCTION
        # =============================================================
        self.at(T["titre"])
        titre = tx("Le modèle ondulatoire de la lumière", 46).move_to(UP * 1.4)
        self.p(Write(titre), rt=1.5)

        self.at(T["onde"])
        ph0 = ValueTracker(0)
        w0 = always_redraw(lambda: onde(-6.2, 6.2, -0.4, 0.6, 2.4, ph0.get_value(), LUM))
        self.p(FadeIn(w0), rt=0.8)
        self.p(ph0.animate.set_value(2 * TAU), rt=1.6, rate_func=linear)

        # « En Seconde, vous avez caractérisé une radiation par sa longueur d'onde »
        self.at(T["seconde"])
        w0.clear_updaters()
        self.p(FadeOut(titre), FadeOut(w0), rt=0.6)
        bande = bande_visible(-4.0, 4.0, 1.25, 0.7)
        axe0, _ = axe_nm(-4.0, 4.0, 0.68)
        x589 = -4.0 + (589 - 400) / 400 * 8.0
        rep = Line([x589, 0.85, 0], [x589, 1.7, 0], color=WHITE, stroke_width=5)
        lab589 = row(sym(r"\lambda", 44), mx("=", WHITE, 44), val("589", r"\mathrm{nm}", WHITE, 44)).next_to(rep, UP, buff=0.12)
        self.p(FadeIn(bande), FadeIn(axe0), rt=1.0)
        self.p(Create(rep), FadeIn(lab589, shift=DOWN * 0.1), rt=0.8)
        self.designer(lab589[0])

        # « ce qu'elle mesure »
        self.at(T["mesure"])
        self.estomper(bande, axe0, rep, lab589, rt=0.5)
        w1 = onde(-4.0, 4.0, -1.5, 0.45, 2.0, 0, LUM, xr=-4.0)      # crêtes en x = -3,5 ; -1,5 ; 0,5 ; 2,5
        fl1 = DoubleArrow([-1.5, -0.75, 0], [0.5, -0.75, 0], buff=0, color=LCOL, stroke_width=3, tip_length=0.18)
        q1 = MathTex(r"\lambda\ ?", color=LCOL, font_size=48).next_to(fl1, UP, buff=0.1)
        self.p(Create(w1), rt=0.9)
        self.p(GrowFromCenter(fl1), FadeIn(q1), rt=0.7)

        # « comment elle est liée à la fréquence par la relation λ = c / ν »
        self.at(T["freq"])
        self.vider(rt=0.8)
        self.at(T["rel"])
        rel0 = eq(r"\lambda", "=", fr("c", r"\nu", 110), fs=110).move_to(UP * 0.3)
        self.p(Write(rel0), rt=1.4)

        # « et comment cette relation permet de ranger toutes les ondes électromagnétiques »
        self.at(T["ranger"])
        self.p(rel0.animate.scale(0.5).move_to(UP * 2.15), rt=0.8)
        esc0, inf0 = echelle_em(y=0.2)
        self.p(LaggedStart(*[FadeIn(b, shift=UP * 0.1) for b in inf0["ordre"]], lag_ratio=0.15), FadeIn(inf0["axe"]), rt=1.6)
        self.at(T["rayonsX"])
        self.designer(inf0["blocs"]["X"])
        self.at(T["radio"])
        self.designer(inf0["blocs"]["radio"])

        # =============================================================
        #  1. LA LUMIÈRE, UNE ONDE
        # =============================================================
        self.at(T["son"] - 0.5)
        self.vider(rt=0.45)
        self.at(T["son"])
        self.set_q("1 · La lumière, une onde")
        hp = haut_parleur().move_to([-5.6, 1.2, 0])
        lab_son = tx("Son", 34).next_to(hp, UP, buff=0.25)
        xs = [-4.6 + 0.5 * i for i in range(21)]
        pul = ValueTracker(-6.0)
        mols = always_redraw(lambda: VGroup(*[Dot([x + 0.2 * math.exp(-((x - pul.get_value()) / 0.6) ** 2), 1.2, 0],
                                                  radius=0.08, color=SOFT) for x in xs]))
        self.p(FadeIn(hp), FadeIn(lab_son), FadeIn(mols), rt=0.8)

        self.at(T["vibration"])
        fl_p = Arrow([-2.5, 1.9, 0], [2.5, 1.9, 0], buff=0, color=WHITE, stroke_width=3)
        lab_p = tx("propagation de proche en proche", 26, SOFT).next_to(fl_p, UP, buff=0.1)
        self.p(GrowArrow(fl_p), FadeIn(lab_p), pul.animate.set_value(6.5), rt=2.2, rate_func=linear)

        self.at(T["energie"])
        e1 = phrase([(r"\checkmark", WHITE), "transporte de l'énergie"], 32)
        e2 = phrase([(r"\times", WHITE), "ne transporte pas de matière"], 32)
        VGroup(e1, e2).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([0, -0.6, 0])
        self.p(FadeIn(e1, shift=RIGHT * 0.2), rt=0.8)
        self.at(T["matiere"])
        pul.set_value(-6.0)
        i0 = 12
        anneau = always_redraw(lambda: Circle(radius=0.2, color=ABSO, stroke_width=3).move_to(
            [xs[i0] + 0.2 * math.exp(-((xs[i0] - pul.get_value()) / 0.6) ** 2), 1.2, 0]))
        self.p(FadeIn(e2, shift=RIGHT * 0.2), FadeIn(anneau), rt=0.6)
        self.p(pul.animate.set_value(6.5), rt=1.4, rate_func=linear)

        # « C'est comme une ola dans un stade »
        self.at(T["ola"] - 0.4)
        self.vider(rt=0.4)
        self.at(T["ola"])
        t_ola = tx("Comme une ola dans un stade", 36).move_to(UP * 2.4)
        gradin = Line([-6.4, -1.05, 0], [6.4, -1.05, 0], color=SOFT, stroke_width=3)
        px = [-6.0 + 0.75 * i for i in range(17)]
        vague = ValueTracker(-8.0)

        def foule():
            return VGroup(*[personne(x, -0.7 + 0.6 * math.exp(-((x - vague.get_value()) / 0.9) ** 2)) for x in px])
        gens = always_redraw(foule)
        self.p(FadeIn(t_ola), Create(gradin), FadeIn(gens), rt=1.0)

        self.at(T["vague"])
        fl_o = Arrow([-3, 1.35, 0], [3, 1.35, 0], buff=0, color=WHITE, stroke_width=3)
        lab_o = tx("la vague fait le tour des tribunes", 26, SOFT).next_to(fl_o, UP, buff=0.1)
        self.p(GrowArrow(fl_o), FadeIn(lab_o), vague.animate.set_value(8.0), rt=1.7, rate_func=linear)

        self.at(T["place"])
        vague.set_value(-8.0)
        anneau2 = always_redraw(lambda: Circle(radius=0.45, color=ABSO, stroke_width=3).move_to(
            [0, -0.55 + 0.6 * math.exp(-((0 - vague.get_value()) / 0.9) ** 2), 0]))
        lab_pl = tx("chaque spectateur reste à sa place", 30).move_to(DOWN * 1.85)
        self.p(FadeIn(anneau2), FadeIn(lab_pl), rt=0.5)
        self.p(vague.animate.set_value(8.0), rt=2.0, rate_func=linear)

        # « La lumière est elle aussi une onde… électromagnétique »
        self.at(T["lumiere"] - 0.3)
        self.vider(rt=0.4)
        l1 = tx("La lumière : une onde", 40)
        l2 = tx("électromagnétique", 40)
        VGroup(l1, l2).arrange(RIGHT, buff=0.25).move_to(UP * 2.4)
        self.p(FadeIn(l1, shift=UP * 0.1), rt=0.7)
        self.at(T["em"])
        self.p(FadeIn(l2, shift=UP * 0.1), rt=0.6)
        self.souligner(l2)

        # « contrairement au son, elle n'a besoin d'aucun milieu »
        self.at(T["milieu"])
        boxS = RoundedRectangle(corner_radius=0.15, width=4.6, height=1.6, stroke_color=SOFT, stroke_width=2).move_to([-3.3, 0.45, 0])
        dotsS = VGroup(*[Dot([-5.2 + 0.42 * i, 0.45 + 0.42 * (((i * 5) % 3) - 1), 0], radius=0.07, color=SOFT) for i in range(10)])
        tS = tx("Son : besoin d'un milieu (air, eau…)", 24).next_to(boxS, DOWN, buff=0.2)
        boxL = RoundedRectangle(corner_radius=0.15, width=4.6, height=1.6, stroke_color=SOFT, stroke_width=2).move_to([3.3, 0.45, 0])
        waveL = onde(1.4, 5.2, 0.35, 0.25, 0.95, 0, LUM, sw=3, xr=1.4)
        lab_vide = tx("vide", 20, SOFT).move_to(boxL.get_corner(UL) + np.array([0.45, -0.22, 0]))
        tL = tx("Lumière : traverse le vide", 24).next_to(boxL, DOWN, buff=0.2)
        self.p(FadeIn(boxS), FadeIn(dotsS), FadeIn(tS), rt=0.8)
        self.at(T["aucun"])
        self.p(FadeIn(boxL), Create(waveL), FadeIn(lab_vide), FadeIn(tL), rt=0.9)

        # « Elle traverse le vide… du Soleil et des étoiles »
        self.at(T["vide"])
        self.sortir(boxS, dotsS, tS, boxL, waveL, lab_vide, tL, rt=0.5)
        sol = soleil_icone(0.7).move_to([-5.45, -0.3, 0])
        terre = Circle(radius=0.45, stroke_width=0, fill_color=TERRE, fill_opacity=1).move_to([5.6, -0.3, 0])
        lab_sol = tx("Soleil", 24, SOFT).next_to(sol, DOWN, buff=0.12)
        lab_ter = tx("Terre", 24, SOFT).next_to(terre, DOWN, buff=0.12)
        etoiles = VGroup(*[Dot([x, y, 0], radius=0.025, color=WHITE) for x, y in
                           [(-3.6, 1.2), (-2.1, 1.45), (-0.4, 1.1), (1.3, 1.5), (2.9, 1.15), (4.2, 1.4),
                            (-3.0, -1.5), (-1.2, -1.75), (0.8, -1.45), (2.4, -1.8), (3.9, -1.5)]])
        front = ValueTracker(-4.55)
        wS = always_redraw(lambda: onde(-4.6, max(front.get_value(), -4.5), -0.3, 0.32, 1.2, 0, LUM, sw=4, xr=-4.6))
        self.p(FadeIn(sol), FadeIn(terre), FadeIn(lab_sol), FadeIn(lab_ter), FadeIn(etoiles), rt=0.6)
        self.add(wS)
        self.p(front.animate.set_value(5.05), rt=2.6, rate_func=linear)

        self.at(T["celer"])
        fl_c = Arrow([-2.0, 0.55, 0], [2.0, 0.55, 0], buff=0, color=WHITE, stroke_width=3)
        lab_v = tx("vitesse", 28).next_to(fl_c, UP, buff=0.12)
        self.p(GrowArrow(fl_c), FadeIn(lab_v), rt=0.8)
        self.at(T["celerite"])
        lab_cel = tx("célérité", 28).move_to(lab_v)
        self.p(Transform(lab_v, lab_cel), rt=0.6)
        self.at(T["c"])
        s_c = sym("c", 52).next_to(lab_v, RIGHT, buff=0.2)
        self.p(FadeIn(s_c, scale=1.3), rt=0.5)

        self.at(T["cval"])
        cval = eq("c", "=", val(r"3{,}00\times10^{8}", (r"\mathrm{m}", r"\cdot", r"\mathrm{s^{-1}}"), WHITE, 56), fs=56)
        km = tx("soit 300 000 km en 1 s", 30)
        VGroup(cval, km).arrange(RIGHT, buff=0.7).move_to(DOWN * 2.05)
        self.vol(s_c, cval[0], rt=0.8)
        self.p(Write(cval[1]), Write(cval[2]), rt=1.2)
        self.designer(cval[2][0])
        self.at(T["km"])
        self.p(FadeIn(km, shift=LEFT * 0.2), rt=0.7)

        # =============================================================
        #  2. PÉRIODICITÉ TEMPORELLE
        # =============================================================
        self.at(T["periodique"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["periodique"])
        self.set_q("2 · Périodicité temporelle")
        lab2 = tx("Une onde lumineuse est périodique", 34).move_to(UP * 2.3)
        ph2 = ValueTracker(0)
        w2 = always_redraw(lambda: onde(-6.0, 6.0, 0.4, 0.7, 2.4, ph2.get_value(), LUM, xr=-6.0))
        self.p(FadeIn(lab2), FadeIn(w2), rt=0.8)
        self.p(ph2.animate.set_value(2 * TAU), rt=2.4, rate_func=linear)

        self.at(T["repete"])
        w2.clear_updaters()
        motifs = VGroup(*[onde(-6.0 + 2.4 * k, -6.0 + 2.4 * (k + 1), 0.4, 0.7, 2.4, 0, ABSO, sw=7, xr=-6.0) for k in range(5)])
        self.p(LaggedStart(*[Create(m) for m in motifs], lag_ratio=0.6), rt=2.5)
        self.sortir(motifs, rt=0.5)

        # « Pensez à un bouchon qui flotte sur la mer »
        self.at(T["bouchon"] - 0.5)
        self.vider(rt=0.45)
        xb, lamm, Am, ym, Tm = -3.6, 2.2, 0.35, 0.4, 0.5
        tau = ValueTracker(0.0)

        def mer():
            s = onde(-6.4, -1.0, ym, Am, lamm, 2 * PI * tau.get_value() / Tm, MER, sw=4, xr=xb - lamm / 2)
            eau = Polygon(*[[-6.4 + 5.4 * i / 60, ym + Am * math.sin(2 * PI * ((-6.4 + 5.4 * i / 60) - (xb - lamm / 2)) / lamm
                                                                   - 2 * PI * tau.get_value() / Tm), 0] for i in range(61)],
                          [-1.0, -1.45, 0], [-6.4, -1.45, 0], stroke_width=0, fill_color=MER, fill_opacity=0.3)
            return VGroup(eau, s)
        mer_m = always_redraw(mer)
        bouchon = always_redraw(lambda: Circle(radius=0.16, stroke_color=WHITE, stroke_width=2, fill_color=LIEGE,
                                               fill_opacity=1).move_to([xb, ym + Am * math.sin(2 * PI * tau.get_value() / Tm), 0]))
        lab_b = tx("bouchon", 24, SOFT).move_to([xb, 1.3, 0])
        rep2 = repere([0, 2, 0.5], [-10, 10, 5], 4.6, 2.6, [3.3, 0.3, 0], xlab=r"t\ (\mathrm{s})", ylab=r"z\ (\mathrm{cm})",
                      xticks=[0.5, 1, 1.5, 2], yticks=[-10, -5, 0, 5, 10], xnums=[0.5, 1, 1.5, 2], ynums=[-10, 0, 10])
        ax2 = rep2[0]
        courbe = always_redraw(lambda: trace_z(ax2, tau.get_value(), Tm))
        self.p(FadeIn(mer_m), FadeIn(bouchon), FadeIn(lab_b), rt=0.8)
        self.p(FadeIn(rep2), rt=0.8)
        self.add(courbe)

        self.at(T["monte"])
        self.p(tau.animate.set_value(2.0), rt=4.6, rate_func=linear)
        mer_m.clear_updaters()
        bouchon.clear_updaters()
        courbe.clear_updaters()

        self.at(T["fixe"])
        dl = DashedLine([xb, -1.45, 0], [xb, 1.0, 0], color=WHITE, stroke_width=2)
        lab_pf = tx("point fixe", 24, SOFT).next_to(dl, DOWN, buff=0.12)
        self.p(Create(dl), FadeIn(lab_pf), rt=0.8)

        self.at(T["reguliers"])
        cretes_t = VGroup(*[Dot(ax2.c2p(0.125 + 0.5 * k, 10), radius=0.07, color=WHITE) for k in range(4)])
        self.p(LaggedStart(*[FadeIn(d, scale=1.5) for d in cretes_t], lag_ratio=0.3), rt=1.0)
        self.designer(cretes_t)

        self.at(T["ptemp"])
        lab_pt = tx("périodicité temporelle", 30).move_to([3.3, -2.15, 0])
        self.p(FadeIn(lab_pt), rt=0.6)
        self.souligner(lab_pt)

        self.at(T["periode"])
        y_T = ax2.c2p(0, 10)[1] + 0.3
        flT = DoubleArrow([ax2.c2p(0.625, 0)[0], y_T, 0], [ax2.c2p(1.125, 0)[0], y_T, 0], buff=0, color=TEMPS,
                          stroke_width=3, tip_length=0.16)
        sT = sym("T", 44).next_to(flT, UP, buff=0.08)
        self.p(GrowFromCenter(flT), FadeIn(sT), rt=0.8)
        self.designer(sT)
        self.at(T["sec"])
        uT = mx(r"(\mathrm{s})", UNIT, 36).next_to(sT, RIGHT, buff=0.12)
        self.p(FadeIn(uT), rt=0.4)
        self.designer(uT)

        # « Le nombre de répétitions par seconde, c'est la fréquence »
        self.at(T["frequence"])
        self.sortir(mer_m, bouchon, lab_b, dl, lab_pf, rt=0.5)
        fen = Rectangle(width=ax2.c2p(1, 0)[0] - ax2.c2p(0, 0)[0], height=ax2.c2p(0, 10)[1] - ax2.c2p(0, -10)[1],
                        stroke_width=0, fill_color=TEMPS, fill_opacity=0.15)
        fen.move_to([(ax2.c2p(0, 0)[0] + ax2.c2p(1, 0)[0]) / 2, ax2.c2p(0, 0)[1], 0])
        n1 = contour(MathTex("1", color=WHITE, font_size=34).move_to(ax2.c2p(0.25, -6)))
        n2 = contour(MathTex("2", color=WHITE, font_size=34).move_to(ax2.c2p(0.75, -6)))
        fA = tx("Nombre de répétitions", 30)
        fB = tx("par seconde :", 30)
        fC = tx("la fréquence", 30)
        colF = VGroup(fA, fB, fC).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([-3.7, 1.35, 0])
        self.p(FadeIn(fen), FadeIn(n1), FadeIn(n2), FadeIn(fA), FadeIn(fB), rt=0.9)
        self.at(T["freq2"])
        self.p(FadeIn(fC), rt=0.5)
        self.souligner(fC)

        self.at(T["f_son"])
        son_f = phrase(["Son : ", ("f", WHITE)], 30)
        lum_nu = phrase(["Lumière : ", (r"\nu", TEMPS)], 30)
        VGroup(son_f, lum_nu).arrange(RIGHT, buff=0.7).move_to([-3.7, -0.1, 0])
        self.p(FadeIn(son_f), rt=0.6)
        self.at(T["nu"])
        self.p(FadeIn(lum_nu), rt=0.6)
        self.designer(lum_nu[1])
        self.at(T["grec"])
        grec = tx("« nu » : lettre grecque", 22, SOFT).next_to(lum_nu, DOWN, buff=0.2)
        self.p(FadeIn(grec), rt=0.5)

        self.at(T["nu_T"])
        nuT = eq(r"\nu", "=", fr("1", "T", 64), fs=64).move_to([-4.2, -1.55, 0])
        self.p(Write(nuT[0]), Write(nuT[1]), Write(nuT[2][0]), Write(nuT[2][1]), rt=0.7)
        self.vol(sT, nuT[2][2], rt=0.8)
        self.at(T["hz"])
        uHz = mx(r"(\mathrm{Hz})", UNIT, 40).next_to(nuT, RIGHT, buff=0.25)
        self.p(FadeIn(uHz), rt=0.4)
        self.designer(uHz)

        # =============================================================
        #  3. PÉRIODICITÉ SPATIALE
        # =============================================================
        self.at(T["espace"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["espace"])
        self.set_q("3 · Périodicité spatiale")
        l3 = tx("Une onde se répète aussi dans l'espace", 34).move_to(UP * 2.4)
        self.p(FadeIn(l3), rt=0.7)

        self.at(T["avion"])
        photo, pas, absc = photo_mer()
        cx_, cy_ = -3.7, 0.2
        photo.move_to([cx_, cy_, 0])
        lab_av = tx("photo prise d'avion", 24, SOFT).next_to(photo, DOWN, buff=0.15)
        flash = photo[0].copy().set_fill(WHITE, opacity=0.85).set_stroke(width=0)
        self.p(FadeIn(photo[0]), FadeIn(photo[2]), LaggedStart(*[Create(l) for l in photo[1]], lag_ratio=0.15), FadeIn(lab_av), rt=1.2)
        self.p(FadeIn(flash), rt=0.12)
        self.p(FadeOut(flash), rt=0.5)

        self.at(T["alignees"])
        ya = -0.95                      # hauteur des flèches, dans le repère de la photo
        ecarts = VGroup(*[DoubleArrow([cx_ + absc(i, ya), cy_ + ya, 0], [cx_ + absc(i + 1, ya), cy_ + ya, 0], buff=0.05,
                                      color=WHITE, stroke_width=3, tip_length=0.12) for i in range(3)])
        self.p(LaggedStart(*[GrowFromCenter(e) for e in ecarts], lag_ratio=0.3), rt=1.2)

        self.at(T["pareil"])
        w3 = onde(0.3, 6.3, 0.0, 0.7, 2.0, 0, LUM, xr=0.3)          # crêtes en x = 0,8 ; 2,8 ; 4,8
        self.p(Create(w3), rt=1.0)
        self.at(T["fige"])
        coins = VGroup()
        for (cx, cy, dx, dy) in [(0.05, 0.95, 1, -1), (6.55, 0.95, -1, -1), (0.05, -0.95, 1, 1), (6.55, -0.95, -1, 1)]:
            coins.add(VGroup(Line([cx, cy, 0], [cx + 0.35 * dx, cy, 0], color=WHITE, stroke_width=3),
                             Line([cx, cy, 0], [cx, cy + 0.35 * dy, 0], color=WHITE, stroke_width=3)))
        lab_fige = tx("à un instant donné", 24, SOFT).move_to([3.3, -1.3, 0])
        self.p(FadeIn(coins), FadeIn(lab_fige), rt=0.7)

        self.at(T["motif"])
        motifs3 = VGroup(*[onde(0.3 + 2.0 * k, 0.3 + 2.0 * (k + 1), 0.0, 0.7, 2.0, 0, ABSO, sw=7, xr=0.3) for k in range(3)])
        self.p(LaggedStart(*[Create(m) for m in motifs3], lag_ratio=0.6), rt=2.0)
        self.sortir(motifs3, rt=0.5)

        self.at(T["pspat"])
        lab_ps = tx("périodicité spatiale", 30).move_to([3.3, -1.95, 0])
        self.p(FadeIn(lab_ps), rt=0.6)
        self.souligner(lab_ps)

        self.at(T["dist"])
        flL = DoubleArrow([2.8, 1.15, 0], [4.8, 1.15, 0], buff=0, color=LCOL, stroke_width=3, tip_length=0.16)
        self.p(GrowFromCenter(flL), rt=0.6)
        self.at(T["lambda"])
        sL = sym(r"\lambda", 48).next_to(flL, UP, buff=0.08)
        self.p(FadeIn(sL, scale=1.3), rt=0.5)
        self.designer(sL)
        self.at(T["metres"])
        uL = mx(r"(\mathrm{m})", UNIT, 36).next_to(sL, RIGHT, buff=0.12)
        self.p(FadeIn(uL), rt=0.4)
        self.at(T["cretes"])
        cretes_l = VGroup(Dot([2.8, 0.7, 0], radius=0.08, color=WHITE), Dot([4.8, 0.7, 0], radius=0.08, color=WHITE))
        self.p(FadeIn(cretes_l, scale=1.5), rt=0.5)
        self.designer(cretes_l)

        # « Une onde a donc deux périodicités »
        self.at(T["deux"] - 0.45)
        self.vider(rt=0.4)
        cadreT = RoundedRectangle(corner_radius=0.2, width=5.9, height=3.5, stroke_color=SOFT, stroke_width=2).move_to([-3.4, 0.2, 0])
        cadreL = RoundedRectangle(corner_radius=0.2, width=5.9, height=3.5, stroke_color=SOFT, stroke_width=2).move_to([3.4, 0.2, 0])
        titT = tx("Périodicité temporelle", 28).next_to(cadreT.get_top(), DOWN, buff=0.3)
        titL = tx("Périodicité spatiale", 28).next_to(cadreL.get_top(), DOWN, buff=0.3)
        icB = icone_bouchon(1.3).move_to([-4.9, -0.05, 0])
        icP = icone_photo(1.2).move_to([1.9, -0.05, 0])
        gT = row(sym("T", 60), mx(r"(\mathrm{s})", UNIT, 44)).move_to([-2.2, -0.05, 0])
        gL = row(sym(r"\lambda", 60), mx(r"(\mathrm{m})", UNIT, 44)).move_to([4.6, -0.05, 0])
        sousT = tx("au même endroit", 22, SOFT).next_to(cadreT.get_bottom(), UP, buff=0.25)
        sousL = tx("sur une photo", 22, SOFT).next_to(cadreL.get_bottom(), UP, buff=0.25)
        self.p(LaggedStart(AnimationGroup(Create(cadreT), FadeIn(titT), FadeIn(icB), FadeIn(gT), FadeIn(sousT)),
                           AnimationGroup(Create(cadreL), FadeIn(titL), FadeIn(icP), FadeIn(gL), FadeIn(sousL)),
                           lag_ratio=0.5), rt=1.5)
        self.at(T["temporelle"])
        self.designer(gT)
        self.at(T["bouchon2"])
        self.grossir(icB)
        self.at(T["spatiale"])
        self.designer(gL)
        self.at(T["photo2"])
        self.grossir(icP)

        # =============================================================
        #  4. RELATION λ = c / ν
        # =============================================================
        self.at(T["liees"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["liees"])
        self.set_q("4 · Relation λ = c / ν")
        l4 = tx("Les deux périodicités sont liées", 34).move_to(UP * 2.4)
        ph4 = ValueTracker(0.0)
        w4 = always_redraw(lambda: onde(-6.2, 6.2, 0.5, 0.75, 3.0, ph4.get_value(), LUM, xr=0.75))   # crêtes : -4,5 ; -1,5 ; 1,5 ; 4,5
        self.p(FadeIn(l4), FadeIn(w4), rt=0.8)
        self.at(T["meca"])
        note = tx("Raisonnement repris dans le chapitre « Ondes mécaniques »", 22, SOFT).move_to([0, -2.25, 0])
        self.p(FadeIn(note), rt=0.6)

        self.at(T["suivons"])
        dl4 = DashedLine([1.5, -0.4, 0], [1.5, 1.55, 0], color=SOFT, stroke_width=2)
        crB = always_redraw(lambda: Dot([-1.5 + 3.0 * ph4.get_value() / TAU, 1.25, 0], radius=0.1, color=ABSO))
        chrono = MathTex("t = 0", color=WHITE, font_size=40).move_to([5.2, 1.85, 0])
        self.p(Create(dl4), FadeIn(crB), FadeIn(chrono), rt=0.8)
        self.at(T["cycle"])
        self.p(ph4.animate.set_value(TAU), rt=3.0, rate_func=linear)
        chrono2 = row(mx("t =", WHITE, 40), sym("T", 40), buff=0.12).move_to(chrono)
        self.p(Transform(chrono, chrono2), rt=0.5)
        self.at(T["premiere"])
        self.designer(dl4)

        self.at(T["avance"])
        bL = Brace(Line([-1.5, -0.35, 0], [1.5, -0.35, 0]), DOWN, color=LCOL, buff=0.1)
        bLl = sym(r"\lambda", 48).next_to(bL, DOWN, buff=0.1)
        av = phrase(["En une période ", ("T", TEMPS), ", l'onde avance de ", (r"\lambda", LCOL)], 30).move_to([0, -1.6, 0])
        self.p(GrowFromCenter(bL), FadeIn(bLl), rt=0.7)
        self.p(FadeIn(av, shift=UP * 0.1), rt=0.8)

        # « C'est comme un train qui passe devant un passage à niveau »
        self.at(T["train"] - 0.45)
        self.vider(rt=0.45)
        rail = Line([-6.6, -0.65, 0], [6.6, -0.65, 0], color=SOFT, stroke_width=3)
        pn = passage_niveau(0.0, -0.65, 1.9)
        lab_pn = tx("passage à niveau", 24, SOFT).next_to(pn, UP, buff=0.12)
        sv = ValueTracker(0.0)
        Lw, Pw = 2.2, 2.35

        def train():
            g = VGroup()
            for k in range(8):
                xc = -Lw / 2 - k * Pw + sv.get_value()
                if -9.5 < xc < 9.5:
                    g.add(wagon(xc, -0.05, Lw))
            return g
        trn = always_redraw(train)
        trn.hors_cadre_ok = True
        self.p(Create(rail), FadeIn(trn), rt=0.8)
        self.p(FadeIn(pn), FadeIn(lab_pn), rt=0.4)

        self.at(T["wagon"])
        self.p(sv.animate.set_value(Pw), rt=2.2, rate_func=linear)
        bW = Brace(Line([0, -0.75, 0], [Pw, -0.75, 0]), DOWN, color=LCOL, buff=0.05)
        lW = phrase(["1 longueur de wagon ", (r"\leftrightarrow", WHITE), (r"\lambda", LCOL)], 26).next_to(bW, DOWN, buff=0.12)
        lW2 = phrase(["1 wagon passe pendant ", ("T", TEMPS)], 26).next_to(lW, DOWN, buff=0.18)
        self.p(GrowFromCenter(bW), FadeIn(lW), FadeIn(lW2), rt=0.7)
        self.p(sv.animate.set_value(2 * Pw), rt=1.2, rate_func=linear)

        # « distance = vitesse × durée »
        self.at(T["dvt"] - 0.45)
        self.vider(rt=0.45)
        w_d, w_v, w_t = tx("distance", 36), tx("vitesse", 36), tx("durée", 36)
        mots = row(w_d, mx("=", WHITE, 50), w_v, mx(r"\times", WHITE, 50), w_t, buff=0.35).move_to(UP * 2.0)
        self.p(Write(mots), rt=1.2)
        s_l = sym(r"\lambda", 64).next_to(w_d, DOWN, buff=0.35)
        s_cc = sym("c", 64).next_to(w_v, DOWN, buff=0.35)
        s_T = sym("T", 64).next_to(w_t, DOWN, buff=0.35)
        self.at(T["duree"])
        self.p(FadeIn(s_T, shift=DOWN * 0.2), rt=0.6)
        self.at(T["vitesse_c"])
        self.p(FadeIn(s_cc, shift=DOWN * 0.2), rt=0.6)
        self.at(T["distance_l"])
        self.p(FadeIn(s_l, shift=DOWN * 0.2), rt=0.6)

        self.at(T["lcT"])
        eq1 = eq(r"\lambda", "=", "c", r"\times", "T", fs=72).move_to([0, -0.4, 0])
        self.p(TransformFromCopy(s_l, eq1[0]), TransformFromCopy(s_cc, eq1[2]), TransformFromCopy(s_T, eq1[4]),
               Write(eq1[1]), Write(eq1[3]), rt=1.2)

        self.at(T["T1nu"])
        self.sortir(mots, s_l, s_cc, s_T, rt=0.7, extra=(eq1.animate.move_to([-2.8, 1.8, 0]),))
        eq2 = eq("T", "=", fr("1", r"\nu", 60), fs=60).move_to([3.2, 1.8, 0])
        self.p(Write(eq2), rt=0.8)

        self.at(T["obtient"])
        eq3 = eq(r"\lambda", "=", fr("c", r"\nu", 100), fs=100).move_to([0, -0.15, 0])
        self.p(ReplacementTransform(eq1[0].copy(), eq3[0]), ReplacementTransform(eq1[1].copy(), eq3[1]),
               ReplacementTransform(eq1[2].copy(), eq3[2][0]), ReplacementTransform(eq2[2][2].copy(), eq3[2][2]),
               Write(eq3[2][1]), rt=1.4)
        self.eclair(eq3, rt=1.0)

        self.at(T["unit_l"])
        uni_l = row(sym(r"\lambda", 44), tx("en", 26, SOFT), mx(r"\mathrm{m}", UNIT, 44), buff=0.15)
        uni_c = row(sym("c", 44), tx("en", 26, SOFT), mx(r"\mathrm{m\cdot s^{-1}}", UNIT, 44), buff=0.15)
        uni_n = row(sym(r"\nu", 44), tx("en", 26, SOFT), mx(r"\mathrm{Hz}", UNIT, 44), buff=0.15)
        VGroup(uni_l, uni_c, uni_n).arrange(RIGHT, buff=1.2).move_to([0, -2.1, 0])
        self.p(FadeIn(uni_l), rt=0.5)
        self.designer(eq3[0], rt=0.8)
        self.at(T["unit_c"])
        self.p(FadeIn(uni_c), rt=0.5)
        self.designer(eq3[2][0], rt=0.8)
        self.at(T["unit_nu"])
        self.p(FadeIn(uni_n), rt=0.5)
        self.designer(eq3[2][2], rt=0.8)

        # « Comme c est fixée, λ et ν varient en sens inverse »
        self.at(T["fixe_c"])
        self.sortir(eq1, eq2, uni_l, uni_c, uni_n, rt=0.8, extra=(eq3.animate.scale(0.7).move_to([0, 2.15, 0]),))
        sens1 = phrase([("c", CCOL), " fixée : ", (r"\lambda", LCOL), " et ", (r"\nu", TEMPS), " varient en sens inverse"], 30).move_to([0, 1.15, 0])
        self.p(FadeIn(sens1), rt=0.7)
        self.designer(sens1[0], rt=0.8)

        self.at(T["double"])
        wa = onde(-4.4, 6.0, -0.1, 0.4, 2.4, 0, LUM, xr=-4.4)          # crêtes : -3,8 ; -1,4 ; 1,0 ; 3,4 ; 5,8
        wb = onde(-4.4, 6.0, -1.9, 0.4, 1.2, 0, LUM, xr=-4.4)          # crêtes : -4,1 ; -2,9 ; -1,7 ; …
        la = sym(r"\nu", 48).move_to([-5.4, -0.1, 0])
        lb = sym(r"2\nu", 48).move_to([-5.4, -1.9, 0])
        fa = DoubleArrow([-1.4, 0.62, 0], [1.0, 0.62, 0], buff=0, color=LCOL, stroke_width=3, tip_length=0.14)
        fa_l = sym(r"\lambda", 40).next_to(fa, RIGHT, buff=0.12)
        fb = DoubleArrow([-2.9, -1.25, 0], [-1.7, -1.25, 0], buff=0, color=LCOL, stroke_width=3, tip_length=0.12)
        fb_l = sym(r"\lambda/2", 40).next_to(fb, UP, buff=0.08)
        self.p(Create(wa), FadeIn(la), GrowFromCenter(fa), FadeIn(fa_l), rt=1.0)
        self.p(Create(wb), FadeIn(lb), GrowFromCenter(fb), FadeIn(fb_l), rt=1.0)
        self.at(T["divise"])
        self.designer(fb_l, rt=0.8)
        self.at(T["grande"])
        sens2 = phrase(["Grande fréquence ", (r"\Longleftrightarrow", WHITE), " petite longueur d'onde"], 30).move_to(sens1)
        self.p(Transform(sens1, sens2), rt=0.8)

        # =============================================================
        #  5. EXEMPLE : LE LASER ROUGE
        # =============================================================
        self.at(T["laser"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["laser"])
        self.set_q("5 · Exemple : le laser rouge")
        las = laser_icone().move_to([-5.6, 1.5, 0])
        faisceau = Rectangle(width=2.2, height=0.12, stroke_width=0, fill_color=LASER, fill_opacity=0.9)
        faisceau.next_to(las, RIGHT, buff=0)
        self.p(FadeIn(las), GrowFromEdge(faisceau, LEFT), rt=1.0)

        fsd = 34
        dL = eq(r"\lambda", "=", val("633", r"\mathrm{nm}", WHITE, fsd), fs=fsd)
        dL2 = eq(r"\lambda", "=", val(r"633\times10^{-9}", r"\mathrm{m}", WHITE, fsd), fs=fsd)
        dC = eq("c", "=", val(r"3{,}00\times10^{8}", (r"\mathrm{m}", r"\cdot", r"\mathrm{s^{-1}}"), WHITE, fsd), fs=fsd)
        cont = VGroup(dL2, dC).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        dL.move_to(dL2, aligned_edge=LEFT)
        donnees = carte("Données", cont)
        donnees.move_to([-4.55, -0.35, 0])
        dL.move_to(dL2, aligned_edge=LEFT)
        self.at(T["l633"])
        self.p(Create(donnees[1]), FadeIn(donnees[0]), FadeIn(dL), rt=0.8)
        self.designer(dL[2][0])

        self.at(T["calc"])
        self.question(r"Calculer la fréquence $\nu$ de la radiation émise par ce laser.")

        # page de calcul (zone de droite)
        fsc = 52
        R0 = eq(r"\lambda", "=", fr("c", r"\nu", fsc), fs=fsc)
        E = eq(r"\nu", "=", fr("c", r"\lambda", fsc), fs=fsc)
        AN = eq(r"\nu", "=", frac(val(r"3{,}00\times10^{8}", (r"\mathrm{m}", r"\cdot", r"\mathrm{s^{-1}}"), WHITE, 44),
                                  val(r"633\times10^{-9}", r"\mathrm{m}", WHITE, 44)), fs=fsc)
        RR = eq(r"\nu", "=", val(r"4{,}74\times10^{14}", r"\mathrm{Hz}", RES, fsc), fs=fsc)
        page = VGroup(E, AN, RR).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        self.caser(page, top=1.95, x=2.1, w=8.2)
        R0.move_to(E, aligned_edge=LEFT)
        C1 = eq(r"\lambda", "=", val(r"633\times", (r"1\,\mathrm{nm}",), WHITE, 46), fs=46).move_to(AN, aligned_edge=LEFT)
        C2 = eq(r"\lambda", "=", val(r"633\times10^{-9}", r"\mathrm{m}", WHITE, 46), fs=46).move_to(RR, aligned_edge=LEFT)

        self.at(T["part"])
        self.p(Write(R0), rt=1.0)
        self.p(FadeIn(dC), rt=0.6)
        self.at(T["isole"])
        self.glisser([(R0[0], E[2][2]), (R0[1], E[1]), (R0[2][0], E[2][0]), (R0[2][1], E[2][1]), (R0[2][2], E[0])], rt=1.2)
        self.at(T["litt"])
        cadreE = self.encadre(E)

        self.at(T["convertit"])
        self.designer(dL[2])
        self.at(T["conv1"])
        self.p(Write(C1), rt=1.0)
        self.at(T["remplace1"])
        self.designer(C1[2][1][0])
        self.at(T["conv2"])
        self.p(Write(C2), rt=1.0)
        self.eclair(C2[2], rt=0.8)
        self.p(Transform(dL, dL2), FadeOut(C1), FadeOut(C2), rt=0.8)

        self.at(T["an"])
        tagAN = self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), Create(AN[2][1]), rt=0.5)
        self.vol(dC[2], AN[2][0], rt=1.0)
        self.at(T["an_l"])
        self.vol(dL[2], AN[2][2], rt=1.0)
        traits = self.barrer(AN[2][0][1][0], AN[2][2][1][0])
        noteHz = mx(r"\mathrm{s^{-1}} = \mathrm{Hz}", UNIT, 36).next_to(AN, RIGHT, buff=0.6)
        self.p(FadeIn(noteHz), rt=0.5)

        self.at(T["res"])
        self.p(Write(RR), rt=1.0)
        self.eclair(RR[2], RES)

        self.at(T["phrase"])
        rep5 = self.conclusion(r"La radiation du laser rouge a une fréquence $\nu = 4{,}74\times10^{14}\ \mathrm{Hz}$.")
        self.at(T["oscille"])
        osc = VGroup(tx("soit environ 474 000 milliards", 22), tx("d'oscillations par seconde", 22)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        osc.next_to(donnees, DOWN, buff=0.3).align_to(donnees, LEFT)
        self.p(FadeIn(osc, shift=LEFT * 0.2), rt=0.8)

        # =============================================================
        #  6. COULEUR ET LONGUEUR D'ONDE
        # =============================================================
        self.at(T["couleur"] - 0.45)
        self.vider(rt=0.4)
        self.cur_q = None
        self.at(T["couleur"])
        self.set_q("6 · Couleur et longueur d'onde")
        h6 = phrase(["Dans le vide, ", (r"\lambda", LCOL), " fixe la couleur"], 34).move_to(UP * 2.45)
        self.p(FadeIn(h6), rt=0.7)
        self.designer(h6[1], rt=0.8)

        bx0, bx1 = -5.6, 5.3
        xl6 = lambda l: bx0 + (l - 400) / 400 * (bx1 - bx0)
        self.at(T["oeil"])
        oe = oeil(0.8).move_to([-4.6, 1.95, 0])
        dv = tx("domaine du visible", 26).next_to(oe, RIGHT, buff=0.3)
        band6 = bande_visible(bx0, bx1, 0.9, 0.75)
        axL, numL = axe_nm(bx0, bx1, 0.3)
        self.p(FadeIn(oe), FadeIn(dv), FadeIn(band6), FadeIn(axL), rt=1.2)

        noms6 = {}
        for nom, l in [("violet", 415), ("bleu", 465), ("vert", 525), ("jaune", 575), ("orange", 623), ("rouge", 715)]:
            noms6[nom] = tx(nom, 22).move_to([xl6(l), 1.5, 0])
        self.at(T["violet"])
        self.p(FadeIn(noms6["violet"]), rt=0.4)
        self.designer(numL[400], rt=0.8)
        self.at(T["rouge"])
        self.p(FadeIn(noms6["rouge"]), rt=0.4)
        self.designer(numL[800], rt=0.8)
        self.at(T["nuances"])
        self.p(LaggedStart(*[FadeIn(noms6[n]) for n in ("bleu", "vert", "jaune", "orange")], lag_ratio=0.3), rt=1.4)

        self.at(T["en_freq"])
        axN, numN = axe_nm(bx0, bx1, -0.75, sens=-1,
                           nombres={400: r"7{,}5", 500: r"6{,}0", 600: r"5{,}0", 700: r"4{,}3", 800: r"3{,}75"},
                           lab=r"\nu\ (10^{14}\,\mathrm{Hz})", lab_c=TEMPS)
        axN[3].move_to([-6.6, -0.42, 0], aligned_edge=LEFT)      # nom de l'échelle des fréquences, au-dessus de sa flèche
        self.p(FadeIn(axN), rt=1.0)
        self.at(T["f_violet"])
        self.designer(numN[400], rt=0.9)
        self.at(T["f_rouge"])
        self.designer(numN[800], rt=0.9)
        self.at(T["inverse"])
        inv = phrase(["Violet : plus petite ", (r"\lambda", LCOL), ", plus grande ", (r"\nu", TEMPS)], 30).move_to([0, -2.0, 0])
        self.p(FadeIn(inv), rt=0.7)
        self.designer(VGroup(numL[400], numN[400]), rt=0.9)

        # Sources monochromatiques et polychromatiques
        self.at(T["source"])
        self.vider(rt=0.5)
        t6 = tx("Décrire une source de lumière", 32).move_to(UP * 2.55)
        self.p(FadeIn(t6), rt=0.6)
        sx0, sx1 = -2.4, 4.0
        yl, ys, ym_, yso = 1.45, 0.25, -0.4, -1.05
        hm = tx("Source monochromatique", 26, SOFT).move_to([0.8, 2.0, 0])
        hp6 = tx("Sources polychromatiques", 26, SOFT).move_to([0.8, 0.8, 0])
        sp_las = spectre_bande(sx0, sx1, yl, 0.42, [(633, 0.06)])
        sp_na = spectre_bande(sx0, sx1, ys, 0.42, [(498, 0.03), (515, 0.03), (568, 0.04), (589, 0.08), (615, 0.04)])
        sp_hg = spectre_bande(sx0, sx1, ym_, 0.42, [(405, 0.04), (436, 0.05), (546, 0.05), (577, 0.04), (579, 0.04)])
        sp_so = spectre_bande(sx0, sx1, yso, 0.42, continu=True)
        n_las = tx("Laser", 24).next_to(sp_las, LEFT, buff=0.3)
        n_na = tx("Lampe à sodium", 24).next_to(sp_na, LEFT, buff=0.3)
        n_hg = tx("Lampe à mercure", 24).next_to(sp_hg, LEFT, buff=0.3)
        n_so = tx("Soleil", 24).next_to(sp_so, LEFT, buff=0.3)
        axS, _ = axe_nm(sx0, sx1, -1.55, fs=20)
        r_las = tx("1 raie", 22, SOFT).next_to(sp_las, RIGHT, buff=0.3)
        bQ = Brace(VGroup(sp_na, sp_hg), RIGHT, color=SOFT, buff=0.12)
        r_q = tx("quelques raies", 22, SOFT).next_to(bQ, RIGHT, buff=0.12)
        r_so = tx("spectre continu", 22, SOFT).next_to(sp_so, RIGHT, buff=0.3)

        self.at(T["mono"])
        self.p(FadeIn(hm), FadeIn(n_las), FadeIn(sp_las), FadeIn(axS), rt=1.0)
        self.at(T["seule"])
        self.grossir(sp_las[1])
        self.at(T["raie"])
        self.p(FadeIn(r_las), rt=0.5)
        self.at(T["poly"])
        self.p(FadeIn(hp6), rt=0.6)
        self.at(T["sodium"])
        self.p(FadeIn(n_na), FadeIn(sp_na), rt=0.7)
        self.at(T["mercure"])
        self.p(FadeIn(n_hg), FadeIn(sp_hg), GrowFromCenter(bQ), FadeIn(r_q), rt=0.8)
        self.at(T["soleil"])
        self.p(FadeIn(n_so), FadeIn(sp_so), FadeIn(r_so), rt=1.0)

        # =============================================================
        #  7. DOMAINES DES ONDES ÉLECTROMAGNÉTIQUES
        # =============================================================
        self.at(T["sons"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["sons"])
        self.set_q("7 · Domaines des ondes électromagnétiques")
        fx0, fk = -5.0, 1.6
        F = lambda e: fx0 + e * fk
        cg = "#6B7280"
        blocsS = {}
        for key, lab, a, b in [("infra", "infrasons", 0, math.log10(20)), ("aud", "sons audibles", math.log10(20), math.log10(20000)),
                               ("ultra", "ultrasons", math.log10(20000), 6)]:
            r = Rectangle(width=F(b) - F(a), height=0.6, stroke_color=SOFT, stroke_width=1.5,
                          fill_color=GRIS if key != "aud" else "#3A4150", fill_opacity=1).move_to([(F(a) + F(b)) / 2, 1.75, 0])
            blocsS[key] = VGroup(r, tx(lab, 20).move_to(r))
        yf = 1.75 - 0.3 - 0.22
        flF = Arrow([F(0) - 0.1, yf, 0], [F(6) + 0.35, yf, 0], buff=0, color=cg, stroke_width=2.5, tip_length=0.16,
                    max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
        tkF = VGroup(*[Line([F(e), yf - 0.07, 0], [F(e), yf + 0.07, 0], color=cg, stroke_width=2) for e in range(7)])
        nbF = VGroup(*[MathTex(s, color=SOFT, font_size=20).next_to([F(e), yf, 0], DOWN, buff=0.14)
                       for e, s in enumerate(["1", "10", "100", "10^{3}", "10^{4}", "10^{5}", "10^{6}"])])
        lbF = MathTex(r"f\ (\mathrm{Hz})", color=SOFT, font_size=24).next_to(flF.get_end(), RIGHT, buff=0.1)
        echS = VGroup(*blocsS.values(), flF, tkF, nbF, lbF)
        nonA = VGroup(tx("non audibles", 20, SOFT).next_to(blocsS["infra"], UP, buff=0.12),
                      tx("non audibles", 20, SOFT).next_to(blocsS["ultra"], UP, buff=0.12))
        self.p(FadeIn(echS), rt=1.0)
        self.at(T["infra"])
        self.p(FadeIn(nonA), rt=0.4)
        self.p(blocsS["infra"].animate(rate_func=there_and_back).scale(1.2),
               blocsS["ultra"].animate(rate_func=there_and_back).scale(1.2), rt=0.8)

        self.at(T["pareil_l"])
        esc7, inf7 = echelle_em(y=-0.9)
        self.p(FadeIn(esc7), FadeIn(inf7["lab_vis"]), rt=1.0)
        self.at(T["oeil_l"])
        invis = [inf7["blocs"][k] for k in ("gamma", "X", "UV", "IR", "MO", "radio")]
        self.p(LaggedStart(*[Indicate(b, scale_factor=1.08, color=ABSO) for b in invis], lag_ratio=0.15), rt=1.4)

        self.at(T["nature"])
        self.sortir(echS, nonA, rt=0.8, extra=(esc7.animate.shift(UP * 1.9), inf7["lab_vis"].animate.shift(UP * 1.9)))
        n1_ = phrase(["Même nature, même célérité ", ("c", CCOL)], 28)
        n2_ = phrase(["; seules ", (r"\lambda", LCOL), " et ", (r"\nu", TEMPS), " changent"], 28)
        VGroup(n1_, n2_).arrange(RIGHT, buff=0.15).move_to(UP * 2.45)
        self.p(FadeIn(n1_), rt=0.6)
        self.at(T["seules"])
        self.p(FadeIn(n2_), rt=0.6)

        X7 = inf7["X"]
        apps = {
            "gamma": tx("radiothérapie", 20, SOFT).move_to([(X7(-14) + X7(-11)) / 2, -0.45, 0]),
            "X": tx("imagerie médicale", 20, SOFT).move_to([(X7(-11) + X7(-8)) / 2, -1.05, 0]),
            "IR": tx("télécommandes, caméras thermiques", 20, SOFT).move_to([(X7(-6.1) + X7(-3)) / 2, -0.45, 0]),
            "MO": tx("four, wifi", 20, SOFT).move_to([(X7(-3) + X7(0)) / 2, -1.05, 0]),
            "radio": tx("radio, télévision", 20, SOFT).move_to([(X7(0) + X7(4)) / 2, -0.45, 0]),
        }
        self.at(T["uv"])
        self.sortir(n1_, n2_, rt=0.4)
        self.designer(inf7["blocs"]["UV"], rt=0.8)
        self.designer(inf7["nums"][-8], rt=0.8)
        self.at(T["x"])
        self.designer(inf7["blocs"]["X"], rt=0.8)
        self.designer(inf7["nums"][-10], rt=0.8)
        self.at(T["imagerie"])
        self.p(FadeIn(apps["X"]), rt=0.5)
        self.at(T["gamma"])
        self.designer(inf7["blocs"]["gamma"], rt=0.8)
        self.at(T["radiot"])
        self.p(FadeIn(apps["gamma"]), rt=0.5)
        self.at(T["ir"])
        self.designer(inf7["blocs"]["IR"], rt=0.8)
        self.at(T["ir_val"])
        self.designer(inf7["nums"][-6], rt=0.8)
        self.at(T["teleco"])
        self.p(FadeIn(apps["IR"]), rt=0.5)
        self.at(T["mo"])
        self.designer(inf7["blocs"]["MO"], rt=0.8)
        self.at(T["mo_val"])
        mo_c = MathTex(r"10^{-2}\ \text{à}\ 10^{-1}\ \mathrm{m}", color=WHITE, font_size=26).next_to(inf7["blocs"]["MO"], UP, buff=0.12)
        self.p(FadeIn(mo_c), rt=0.5)
        self.designer(inf7["nums"][-2], rt=0.8)
        self.at(T["four"])
        self.p(FadeIn(apps["MO"]), rt=0.5)
        self.at(T["radio_d"])
        self.designer(inf7["blocs"]["radio"], rt=0.8)
        self.designer(inf7["nums"][0], rt=0.8)
        self.at(T["tele"])
        self.p(FadeIn(apps["radio"]), rt=0.5)

        # Exemple : à quel domaine appartient une radiation de fréquence donnée ?
        self.at(T["echelle"])
        self.sortir(*apps.values(), mo_c, inf7["lab_vis"], rt=0.9, extra=(esc7.animate.shift(UP * 1.45),))
        fsd = 32
        dN = eq(r"\nu", "=", val(r"3{,}00\times10^{18}", r"\mathrm{Hz}", WHITE, fsd), fs=fsd)
        dC7 = eq("c", "=", val(r"3{,}00\times10^{8}", (r"\mathrm{m}", r"\cdot", r"\mathrm{s^{-1}}"), WHITE, fsd), fs=fsd)
        cont7 = VGroup(dN, dC7).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        don7 = carte("Données", cont7)
        don7.move_to([-4.6, -0.2, 0])
        quest7 = tx("Domaine de cette radiation ?", 22).next_to(don7, DOWN, buff=0.35).align_to(don7, LEFT)
        self.at(T["appareil"])
        self.p(Create(don7[1]), FadeIn(don7[0]), FadeIn(dN), rt=0.8)
        self.designer(dN[2][0], rt=0.9)
        self.at(T["domaine"])
        self.p(FadeIn(quest7), rt=0.6)

        fsc = 50
        E7 = eq(r"\lambda", "=", fr("c", r"\nu", fsc), fs=fsc)
        AN7 = eq(r"\lambda", "=", frac(val(r"3{,}00\times10^{8}", (r"\mathrm{m}", r"\cdot", r"\mathrm{s^{-1}}"), WHITE, 42),
                                       val(r"3{,}00\times10^{18}", r"\mathrm{Hz}", WHITE, 42)), fs=fsc)
        RR7 = eq(r"\lambda", "=", val(r"1{,}00\times10^{-10}", r"\mathrm{m}", RES, fsc), fs=fsc)
        page7 = VGroup(E7, AN7, RR7).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        RR7.shift(UP * 0.35)
        self.caser(page7, top=0.85, x=2.2, w=8.0)
        self.at(T["litt2"])
        self.p(Write(E7), rt=0.9)
        cadre7 = self.encadre(E7)
        self.at(T["remplace2"])
        self.p(FadeIn(dC7), rt=0.5)
        tag7 = self.tag_an(AN7)
        self.p(Write(AN7[0]), Write(AN7[1]), Create(AN7[2][1]), rt=0.5)
        self.at(T["an2"])
        self.vol(dC7[2], AN7[2][0], rt=1.0)
        self.at(T["an2_nu"])
        self.vol(dN[2], AN7[2][2], rt=1.0)
        traits7 = self.barrer(AN7[2][0][1][2], AN7[2][2][1][0])
        note7 = mx(r"\mathrm{Hz} = \mathrm{s^{-1}}", UNIT, 34).next_to(AN7, RIGHT, buff=0.5)
        self.p(FadeIn(note7), rt=0.4)
        self.at(T["res2"])
        self.p(Write(RR7), rt=1.0)
        self.eclair(RR7[2], RES)

        self.at(T["sur_ech"])
        ya7 = inf7["axe"][1][0].get_center()[1]
        pt10 = Dot([X7(-10), ya7, 0], radius=0.1, color=ABSO)
        self.p(FadeIn(pt10, scale=1.5), rt=0.5)
        self.designer(inf7["nums"][-10], rt=0.8)
        self.at(T["dom_x"])
        self.designer(inf7["blocs"]["X"], rt=1.0)
        self.at(T["phrase2"])
        rep7 = self.conclusion("Cet appareil émet des rayons X.")

        self.at(T["wifi"])
        self.sortir(E7, cadre7, AN7, tag7, traits7, note7, RR7, rep7, don7, dC7, dN, quest7, pt10, rt=0.6)
        wf1 = row(tx("Wifi :", 32), sym(r"\nu", 50), mx("=", WHITE, 50), val(r"2{,}4\times10^{9}", r"\mathrm{Hz}", WHITE, 50), buff=0.2)
        wf2 = row(mx(r"\Longrightarrow", WHITE, 50), sym(r"\lambda", 50), mx(r"\approx", WHITE, 50), val("12", r"\mathrm{cm}", WHITE, 50), buff=0.2)
        VGroup(wf1, wf2).arrange(RIGHT, buff=0.4).move_to([0, -0.2, 0])
        self.p(FadeIn(wf1), rt=0.7)
        self.at(T["wifi_l"])
        ptW = Dot([X7(math.log10(0.125)), ya7, 0], radius=0.1, color=ABSO)
        self.p(FadeIn(wf2), FadeIn(ptW, scale=1.5), rt=0.7)
        self.at(T["mo2"])
        self.designer(inf7["blocs"]["MO"], rt=1.0)

        # =============================================================
        #  8. LIMITES DU MODÈLE
        # =============================================================
        self.at(T["limites"] - 0.45)
        self.vider(rt=0.4)
        self.at(T["limites"])
        self.set_q("8 · Limites du modèle")
        t8 = tx("Limites du modèle ondulatoire", 34).move_to(UP * 2.45)
        self.p(FadeIn(t8), rt=0.7)
        ic1 = onde(-6.2, -4.6, 1.3, 0.22, 0.55, 0, LUM, sw=3)
        r1 = phrase([(r"\checkmark", WHITE), "Il décrit très bien la propagation de la lumière"], 28)
        ic2 = soleil_icone(0.32).move_to([-5.4, 0.05, 0])
        r2 = tx("Pourquoi les UV brûlent la peau, et pas le rouge ?", 28)
        ic3 = spectre_bande(-6.2, -4.6, -1.2, 0.36, [(568, 0.03), (589, 0.06), (615, 0.03)])
        r3 = tx("Pourquoi le sodium n'émet que certaines raies ?", 28)
        for r, y in ((r1, 1.3), (r2, 0.05), (r3, -1.2)):
            r.move_to([0, y, 0]).align_to([-4.3, 0, 0], LEFT)
        self.at(T["propag"])
        self.p(FadeIn(ic1), FadeIn(r1), rt=0.8)
        self.at(T["uv_peau"])
        self.p(FadeIn(ic2), FadeIn(r2), rt=0.8)
        self.at(T["sodium2"])
        self.p(FadeIn(ic3), FadeIn(r3), rt=0.8)
        self.at(T["particulaire"])
        r4a = tx("Il faut un deuxième modèle :", 30)
        r4b = tx("le modèle particulaire", 30)
        r4c = tx("(vidéo suivante)", 24, SOFT)
        VGroup(r4a, r4b, r4c).arrange(RIGHT, buff=0.2).move_to([0, -2.25, 0])
        self.p(FadeIn(r4a), FadeIn(r4b), rt=0.7)
        self.souligner(r4b)
        self.at(T["suivante"])
        self.p(FadeIn(r4c), rt=0.5)

        # =============================================================
        #  À RETENIR
        # =============================================================
        self.at(T["retenir"] - 0.45)
        self.vider(rt=0.4)
        self.set_q("À retenir")
        fr_ = 26
        # 1. onde électromagnétique
        L1a = tx("La lumière est une onde électromagnétique ;", fr_)
        L1b = phrase(["dans le vide : ", ("c", CCOL), (r"= 3{,}00\times10^{8}\ \mathrm{m\cdot s^{-1}}", WHITE)], fr_)
        B1 = VGroup(L1a, L1b).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        # 2. deux périodicités
        L2a = phrase(["Périodicité temporelle : période ", ("T", TEMPS), " (s), fréquence ", (r"\nu = 1/T", TEMPS), " (Hz)"], fr_)
        L2b = phrase(["Périodicité spatiale : longueur d'onde ", (r"\lambda", LCOL), " (m)"], fr_)
        B2 = VGroup(L2a, L2b).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        # 3. relation
        L3a = tx("En une période, l'onde avance d'une longueur d'onde :", fr_)
        L3b1 = eq(r"\lambda", "=", "c", r"\times", "T", fs=44)
        L3b2 = eq("=", fr("c", r"\nu", 44), fs=44)
        L3b = row(L3b1, L3b2, buff=0.16)
        B3 = VGroup(L3a, L3b).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        # 4. couleurs et domaines
        L4a = phrase(["Dans le vide, ", (r"\lambda", LCOL), " fixe la couleur : de 400 nm (violet) à 800 nm (rouge)"], fr_)
        L4b = phrase(["Au-delà du visible : UV, X, ", (r"\gamma", WHITE), " | IR, micro-ondes, radio"], fr_)
        B4 = VGroup(L4a, L4b).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        blocs = VGroup(B1, B2, B3, B4).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        self.caser(blocs, top=2.85, x=0, w=10.6)
        blocs.align_to([-4.1, 0, 0], LEFT)
        icones = [onde(-6.3, -4.7, 0, 0.18, 0.5, 0, LUM, sw=3),
                  VGroup(icone_bouchon(0.75), icone_photo(0.7)).arrange(DOWN, buff=0.1),
                  VGroup(onde(-0.8, 0.8, 0, 0.16, 0.8, 0, LUM, sw=3, xr=-0.8),
                         DoubleArrow([-0.6, 0.32, 0], [0.2, 0.32, 0], buff=0, color=LCOL, stroke_width=2, tip_length=0.1)),
                  bande_visible(-0.8, 0.8, 0, 0.35, n=30)]
        for ic, B in zip(icones, (B1, B2, B3, B4)):
            ajuster(ic, 1.6, B.height)
            ic.move_to([-5.45, B.get_center()[1], 0])

        self.p(FadeIn(icones[0]), FadeIn(B1), rt=0.9)
        self.at(T["r_temp"])
        self.p(FadeIn(icones[1]), FadeIn(L2a), rt=0.8)
        self.at(T["r_spat"])
        self.p(FadeIn(L2b), rt=0.6)
        self.at(T["r_rel"])
        self.p(FadeIn(icones[2]), FadeIn(L3a), rt=0.8)
        self.at(T["r_lcT"])
        self.p(Write(L3b1), rt=0.8)
        self.at(T["r_lcnu"])
        self.p(Write(L3b2), rt=0.8)
        self.at(T["r_couleur"])
        self.p(FadeIn(icones[3]), FadeIn(L4a), rt=0.8)
        self.at(T["r_hors"])
        self.p(FadeIn(L4b), rt=0.7)
        self.at(T["r_final"])
        self.eclair(L3b, rt=1.2)
        self.at(FIN_VIDEO)


def trace_z(ax, tmax, Tm):
    """Courbe z(t) du bouchon, tracée de 0 à tmax (s)."""
    tmax = max(tmax, 0.01)
    n = max(4, int(tmax * 120))
    pts = [ax.c2p(tmax * i / n, 10 * math.sin(2 * PI * (tmax * i / n) / Tm)) for i in range(n + 1)]
    m = VMobject(stroke_color=WHITE, stroke_width=4)
    m.set_points_as_corners(pts)
    return m
