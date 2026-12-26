"""Bibliothèque d'objets dessinés : un seul fichier, un objet = une fonction.
Contient les objets des vidéos déjà validées. Le chantier 3 redessinera ici, un par un, ceux qui en ont besoin
(bécher, tube à essai, pipette…) : garder les mêmes noms et le même ordre des morceaux [0], [1]…"""
import math
import numpy as np
from manim import *
from .da import *
from .textes import mx


# ---------- Lumière et ondes ----------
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


def onde(x0, x1, y, A, lam, phi=0.0, c=LUM, sw=4, xr=None, n=None):
    """Onde LISSE y = A sin(2π(x − xr)/λ − φ), de x0 à x1 (φ croissant : elle avance vers la droite).
    Pour une onde qui avance : ValueTracker sur φ + always_redraw (jamais k(x − ct) avec t grand)."""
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


def axe_nm(x0, x1, y, fs=22):
    """Échelle orientée et graduée en longueur d'onde (400 à 800 nm) sous une bande de x0 à x1."""
    c = GRIS_AXES
    xl = lambda l: x0 + (l - 400) / 400 * (x1 - x0)
    fl = Arrow([x0 - 0.15, y, 0], [x1 + 0.35, y, 0], buff=0, color=c, stroke_width=2.5, tip_length=0.16,
               max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
    ticks = VGroup(*[Line([xl(l), y - 0.07, 0], [xl(l), y + 0.07, 0], color=c, stroke_width=2) for l in range(400, 801, 100)])
    nb = VGroup(*[MathTex(str(l), color=SOFT, font_size=fs).next_to([xl(l), y, 0], DOWN, buff=0.16) for l in range(400, 801, 100)])
    lb = MathTex(r"\lambda\ (\mathrm{nm})", color=SOFT, font_size=fs + 4).next_to(fl.get_end(), RIGHT, buff=0.1)
    return VGroup(fl, ticks, nb, lb)


# ---------- Graphes ----------
def trace(ax, f, x0, x1, color=WHITE, sw=4, n=240):
    """Courbe construite point par point à partir de ax.c2p."""
    pts = [ax.c2p(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]
    m = VMobject(stroke_color=color, stroke_width=sw)
    m.set_points_as_corners(pts)
    return m


def aire(ax, f, x0, x1, color, op=0.5, n=12):
    """Aire sous la courbe f, de x0 à x1."""
    pts = [ax.c2p(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]
    return Polygon(ax.c2p(x0, 0), *pts, ax.c2p(x1, 0), stroke_width=0, fill_color=color, fill_opacity=op)


def aire_couleurs(ax, f, x0=380, x1=645, pas=5, op=0.8):
    """Aire sous la courbe, colorée selon la longueur d'onde (nm)."""
    return VGroup(*[aire(ax, f, w, w + pas, wl_color(w + pas / 2), op, n=2) for w in range(x0, x1, pas)])


# ---------- Verrerie (d'après le profil réel) ----------
def _profil(rf, y0, y1, n=60, dr=0.0):
    """Contour fermé d'un objet de révolution vu de face : rf(y) = demi-largeur, de y0 à y1."""
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    droite = [[max(rf(y) - dr, 0.005), y, 0] for y in ys]
    gauche = [[-max(rf(y) - dr, 0.005), y, 0] for y in reversed(ys)]
    return droite + gauche


def fiole_jaugee(c=EAU, op=0.35, r=0.85, niveau_col=1.0):
    """Fiole jaugée dessinée d'après son profil réel : fond plat, panse ronde, long col.
    [0] liquide de la panse, [1] liquide du col (jusqu'au trait), [2] VGroup(verre, repère du col), [3] trait de jauge."""
    R = r
    yc, rn = 0.75 * R, 0.16 * R
    ys = yc + 1.25 * R                              # fin de l'épaule (raccord panse / col)
    yj = ys
    H = yj + 2.1 * R                               # haut du col
    yt = yj + 1.35 * R                             # trait de jauge

    def rf(y):
        if y <= yc:                                # bas de la panse : sphère tronquée (fond plat)
            return math.sqrt(max(R * R - (y - yc) ** 2, 0))
        if y <= ys:                                # épaule en poire jusqu'au col
            u = (y - yc) / (ys - yc)
            return rn + (R - rn) * ((1 + math.cos(PI * u)) / 2) ** 0.9
        r_ = rn
        if y > H - 0.12:
            r_ += (y - (H - 0.12)) * 0.25          # léger évasement du col
        return r_
    verre = Polygon(*_profil(rf, 0, H, 90), stroke_color=WHITE, stroke_width=2.5, fill_opacity=0)
    liq_b = Polygon(*_profil(rf, 0.04, yj - 0.05, 60, 0.05), stroke_width=0, fill_color=c, fill_opacity=op)
    liq_c = Polygon(*_profil(rf, yj - 0.05, yj - 0.05 + (yt - yj) * niveau_col, 10, 0.04), stroke_width=0,
                    fill_color=c, fill_opacity=op)
    col = Rectangle(width=2 * rn, height=H - yj, stroke_width=0, fill_opacity=0).move_to([0, (yj + H) / 2, 0])
    trait = Line([-rn - 0.12, yt, 0], [rn + 0.12, yt, 0], color=WHITE, stroke_width=2.5)
    g = VGroup(liq_b, liq_c, VGroup(verre, col), trait)
    g.shift(DOWN * H / 2)
    return g


def pipette_jaugee(c=EAU, op=0.6, h=2.6):
    """Pipette jaugée d'après son profil réel : pointe effilée, tube fin, renflement allongé, trait de jauge.
    [0] liquide (jusqu'au trait), [1] verre, [2] trait."""
    rt, rb = 0.05, 0.19
    yb0, yb1 = 0.30 * h, 0.62 * h                  # renflement

    def rf(y):
        if y < 0.12 * h:
            return 0.018 + (rt - 0.018) * y / (0.12 * h)
        if yb0 <= y <= yb1:
            u = (y - yb0) / (yb1 - yb0)
            return rt + (rb - rt) * math.sin(PI * u) ** 0.6
        return rt
    ytr = 0.80 * h
    verre = Polygon(*_profil(rf, 0, h, 120), stroke_color=WHITE, stroke_width=2, fill_opacity=0)
    liq = Polygon(*_profil(rf, 0.02, ytr, 100, 0.025), stroke_width=0, fill_color=c, fill_opacity=op)
    trait = Line([-rt - 0.1, ytr, 0], [rt + 0.1, ytr, 0], color=WHITE, stroke_width=2)
    g = VGroup(liq, verre, trait)
    g.shift(DOWN * h / 2)
    return g


def _rf_tube(r):
    def rf(y):
        return math.sqrt(max(r * r - (r - y) ** 2, 0)) if y < r else r
    return rf


def tube_essai(h=1.8, r=0.22, c=WHITE, op=0.25, niveau=0.55):
    """Tube à essai (fond rond, ouvert en haut) : [0] liquide, [1] verre."""
    rf = _rf_tube(r)
    P = _profil(rf, 0, h, 50)
    n = len(P) // 2
    ouvert = P[n:] + P[:n]                            # du haut à gauche vers le haut à droite
    verre = VMobject(stroke_color=WHITE, stroke_width=2.5)
    verre.set_points_as_corners([[ouvert[0][0] - 0.06, h + 0.02, 0]] + ouvert + [[ouvert[-1][0] + 0.06, h + 0.02, 0]])
    liq = Polygon(*_profil(rf, 0.03, niveau * h, 40, 0.035), stroke_width=0, fill_color=c, fill_opacity=op)
    g = VGroup(liq, verre)
    g.shift(DOWN * h / 2)
    return g


def becher(w=2.6, h=2.8, c=EAU, op=0.65, niveau=0.72):
    """Bécher : [0] liquide, [1] verre (avec bec), [2] graduations."""
    x0, x1, y0, y1 = -w / 2, w / 2, -h / 2, h / 2
    rc = 0.18
    verre = VMobject(stroke_color=WHITE, stroke_width=3)
    verre.set_points_as_corners([[x0 - 0.16, y1 + 0.1, 0], [x0, y1 - 0.06, 0], [x0, y0 + rc, 0],
                                 [x0 + rc * 0.3, y0 + rc * 0.3, 0], [x0 + rc, y0, 0], [x1 - rc, y0, 0],
                                 [x1 - rc * 0.3, y0 + rc * 0.3, 0], [x1, y0 + rc, 0], [x1, y1, 0]])
    yl = y0 + niveau * h
    liq = Polygon([x0 + 0.05, yl, 0], [x0 + 0.05, y0 + rc, 0], [x0 + rc, y0 + 0.05, 0], [x1 - rc, y0 + 0.05, 0],
                  [x1 - 0.05, y0 + rc, 0], [x1 - 0.05, yl, 0], stroke_width=0, fill_color=c, fill_opacity=op)
    grad = VGroup(*[Line([x1 - 0.3, y0 + h * k / 5, 0], [x1 - 0.08, y0 + h * k / 5, 0], color=GRIS2,
                         stroke_width=1.5) for k in (1, 2, 3)])
    return VGroup(liq, verre, grad)


# ---------- Repère orienté et gradué ----------
def _nb(v):
    """Nombre au format français pour une graduation (virgule décimale)."""
    s = ("%g" % v).replace("-", "{-}").replace(".", "{,}")
    return s


def repere(xr, yr, xl, yl, centre, xlab=r"t\ (\mathrm{ms})", ylab=r"u\ (\mathrm{V})", xnums=None, ynums=None,
           xticks=None, yticks=None, fs=24, c=GRIS_AXES):
    """Repère ORIENTÉ (flèches) et GRADUÉ, axes en bas et à gauche (comme un écran d'oscilloscope).
    Retourne VGroup(ax, decor) : tracer avec ax.plot / ax.c2p ; afficher le tout (ou decor seul).
    xticks / yticks : positions des graduations ; xnums / ynums : celles qui portent un nombre."""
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


# ---------- Vision microscopique ----------
def atome(sym, c, r=0.24, fs=20, charge=None, lab=WHITE, bord=WHITE):
    """Atome ou ion monoatomique : boule colorée, symbole ET charge à l'intérieur (ex. Cu²⁺).
    Le texte est réduit s'il ne tient pas dans la boule."""
    d = Circle(radius=r, stroke_color=bord, stroke_width=1.5, fill_color=c, fill_opacity=1)
    g = VGroup(d)
    if sym or charge:
        s = (r"\mathrm{%s}" % sym if sym else "") + (r"^{%s}" % charge if charge else "")
        t = MathTex(s, font_size=fs, color=lab)
        if t.width > 1.62 * r:
            t.scale_to_fit_width(1.62 * r)
        g.add(t.move_to(d))
    return g


def electron(r=0.1, c=ROSE):
    """Électron : petite boule avec son signe « − »."""
    d = Dot(radius=r, color=c)
    m = MathTex("-", color=FOND, font_size=40)
    m.scale_to_fit_width(1.1 * r).move_to(d)
    return VGroup(d, m)


def coche(c=RES, s=1.0):
    """Coche « c'est équilibré »."""
    v = VMobject(stroke_color=c, stroke_width=6)
    v.set_points_as_corners([[-0.16, 0.0, 0], [-0.05, -0.13, 0], [0.2, 0.18, 0]])
    return v.scale(s)


# ---------- Optique géométrique ----------
def lentille(x, y0, h, conv=True, c=LENT, sw=3.5):
    """Lentille mince (convention française) : flèches vers l'extérieur si convergente, vers l'intérieur sinon."""
    tige = Line([x, y0 - h, 0], [x, y0 + h, 0], color=c, stroke_width=sw)
    g = VGroup(tige)
    a = 0.17
    for s in (1, -1):
        bout = np.array([x, y0 + s * h, 0])
        d = -s if conv else s
        ch = VMobject(stroke_color=c, stroke_width=sw)
        ch.set_points_as_corners([bout + np.array([-a, d * a, 0]), bout, bout + np.array([a, d * a, 0])])
        g.add(ch)
    return g


def rayon(pts, c, sw=3, fleches=True):
    """Rayon lumineux : ligne brisée + petite flèche au milieu de chaque segment. [0] ligne, [1] flèches."""
    P = [np.array(p, dtype=float) for p in pts]
    ligne = VMobject(stroke_color=c, stroke_width=sw)
    ligne.set_points_as_corners(P)
    marques = VGroup()
    if fleches:
        for a, b in zip(P[:-1], P[1:]):
            d = b - a
            L = np.linalg.norm(d)
            if L < 1.6:
                continue
            u = d / L
            n = np.array([-u[1], u[0], 0])
            m = (a + b) / 2
            tri = Polygon(m + u * 0.12, m - u * 0.08 + n * 0.08, m - u * 0.08 - n * 0.08,
                          stroke_width=0, fill_color=c, fill_opacity=1)
            marques.add(tri)
    return VGroup(ligne, marques)


def angle_arc(centre, a0, a1, r, c=ANG, sw=3):
    """Arc d'angle de a0 à a1 (radians)."""
    return Arc(radius=r, start_angle=a0, angle=a1 - a0, arc_center=np.array(centre, dtype=float), color=c,
               stroke_width=sw)


def point_foyer(x, y0, nom, dessous=True, c=SOFT):
    """Foyer et son nom."""
    d = Dot([x, y0, 0], radius=0.05, color=c)
    t = mx(nom, c, 28).next_to(d, DOWN if dessous else UP, buff=0.12)
    return VGroup(d, t)


def oeil(xo, yo, R):
    """Œil schématique : [0] globe, [1] cristallin, [2] rétine. Renvoie (dessin, x du cristallin, x de la rétine)."""
    xP = xo - 0.85 * R
    globe = Circle(radius=R, stroke_color=LENT, stroke_width=3).move_to([xo, yo, 0])
    crist = Ellipse(width=0.2 * R, height=0.65 * R, stroke_color=LENT, stroke_width=2.5, fill_color=LENT,
                    fill_opacity=0.15).move_to([xP, yo, 0])
    retine = Arc(radius=R, start_angle=-0.95, angle=1.9, arc_center=[xo, yo, 0], color="#C0392B", stroke_width=6)
    return VGroup(globe, crist, retine), xP, xo + R


# ---------- Points et lueurs ----------
def lueur(m, c=LUEUR, force=0.7, n=4, w=5):
    """Lueur derrière m : copies sans remplissage, traits de plus en plus larges et transparents (z_index -1).
    Pour un résultat, préférer self.briller(m), qui la fait pulser."""
    g = VGroup()
    for i in range(n, 0, -1):
        cp = m.copy()
        cp.clear_updaters()
        cp.set_fill(opacity=0)
        cp.set_stroke(c, width=w * i, opacity=min(1.0, 0.14 * force / i ** 0.6))
        g.add(cp)
    g.set_z_index(-1)
    return g


def point_lumineux(c=ABSO, r=0.07, halo=0.6, n=12):
    """Point vif + halo de même couleur : marque LA valeur courante sur un graphe ou un axe. [0] halo, [1] point."""
    disques = VGroup(*[Circle(radius=halo * (k + 1) / n, stroke_width=0, fill_color=c,
                              fill_opacity=min(0.9, 0.8 / (k + 2) ** 2 * 3)) for k in range(n)])
    return VGroup(disques, Dot(radius=r, color=c))


def fondu_bords(g, marge=1.5, op=1.0, suivre=False):
    """Une grille ou une série s'éteint progressivement vers les bords de l'écran (jamais coupée net).
    suivre=True : recalculé à chaque image (objets qui bougent). Ne remplit jamais un contour."""
    for s in g:
        for x in s.get_family():
            if not hasattr(x, "_op_base"):
                x._op_base = (x.get_fill_opacity(), x.get_stroke_opacity())

    def maj(m):
        for s in m:
            cx, cy = s.get_center()[:2]
            d = min(config.frame_width / 2 - abs(cx), config.frame_height / 2 - abs(cy))
            f = op * max(0.0, min(1.0, d / marge))
            for x in s.get_family():
                bf, bs = x._op_base
                x.set_fill(opacity=bf * f, family=False)
                x.set_stroke(opacity=bs * f, family=False)
    maj(g)
    if suivre:
        g.add_updater(maj)
    return g
