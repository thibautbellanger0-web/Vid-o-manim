from manim import *
import math

# =====================================================================
#  BOÎTE À OUTILS – vidéos de correction et de cours (Manim Community 0.22, rendu sur GitHub)
#  Base à copier en tête de chaque nouvelle vidéo : mise en forme, unités, puissances de 10,
#  rédaction (expression littérale encadrée, application numérique, phrase réponse),
#  calage sur le SRT (self.at), sous-titres (self.dire) pour les vidéos autonomes,
#  charte 3Blue1Brown (style-3b1b.md) : self.designer, self.grossir, self.eclair, self.souligner, self.vol,
#  self.deduire, self.estomper / self.raviver, contour.
#  Pour une nouvelle vidéo : remplir T (débuts des passages lus, d'après le SRT) puis construct().
# =====================================================================

config.background_color = "#111318"

# ---------- Code couleur (identique dans toute la vidéo) ----------
CONC = "#58C4DD"     # concentrations (bleu)
VOL = "#83C167"      # volumes (vert)
MASSE = "#FF862F"    # masses (orange)
ABSO = "#F4D03F"     # absorbance (jaune)
KCOL = "#C77DFF"     # coefficient k, epsilon (violet)
RHO = "#FF6F91"      # masse volumique (rose)
RES = "#3BE07A"      # résultats / phrases réponses (vert vif)
BOX = "#FFD166"      # cadre « expression littérale » (or)
AN_C = "#8FB3FF"     # étiquette « application numérique »
UNIT = "#C8C8C8"     # unités (gris clair)
MAGENTA = "#E040FB"
SOFT = "#9AA0A6"     # textes secondaires
SOLUTE = "#E040FB"   # soluté (particules et solution colorée)
EAU = "#4FA3E0"      # eau / solvant
SPIN = "#4FC3F7"     # spin aligné
SPIN_D = "#B39DDB"   # spin désaligné
MCOL = "#FF7B54"     # aimantation
TCOL = "#F4D03F"     # température
BCOL = "#81C784"     # champ magnétique
LAMB = "#C77DFF"     # champ moléculaire / couplage
UPC = "#4FC3F7"      # état « haut » (aligné)
DNC = "#FF8A65"      # état « bas » (anti-aligné)
XCOL = "#CE93D8"     # paramètre x = μB / k_B T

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
    # une seule formule LaTeX : nombre et unités restent sur la même ligne de base (s⁻¹ à la bonne hauteur)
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
    """Texte avec formules en ligne entre $…$ (ex. « au-dessus de $T_C$ »)."""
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


def tableau(lignes, fs=24, couleurs_tetes=None, pad_x=0.28, pad_y=0.2, couleur_grille=SOFT):
    """Petit tableau : lignes = liste de listes de chaînes LaTeX. Retourne VGroup(cellules, grille)."""
    cells = [[mx(s, WHITE, fs) for s in ligne] for ligne in lignes]
    if couleurs_tetes:
        for i, c in enumerate(couleurs_tetes):
            cells[i][0].set_color(c)
    ncol = max(len(l) for l in cells)
    colw = [max(cells[i][j].width for i in range(len(cells)) if j < len(cells[i])) + 2 * pad_x for j in range(ncol)]
    rowh = [max(c.height for c in l) + 2 * pad_y for l in cells]
    W, H = sum(colw), sum(rowh)
    grp = VGroup()
    y = H / 2
    for i, l in enumerate(cells):
        x = -W / 2
        for j, c in enumerate(l):
            c.move_to([x + colw[j] / 2, y - rowh[i] / 2, 0])
            grp.add(c)
            x += colw[j]
        y -= rowh[i]
    grille = VGroup(Rectangle(width=W, height=H, stroke_color=couleur_grille, stroke_width=2))
    y = H / 2
    for i in range(len(rowh) - 1):
        y -= rowh[i]
        grille.add(Line([-W / 2, y, 0], [W / 2, y, 0], stroke_color=couleur_grille, stroke_width=1.5))
    x = -W / 2
    for j in range(ncol - 1):
        x += colw[j]
        grille.add(Line([x, H / 2, 0], [x, -H / 2, 0], stroke_color=couleur_grille, stroke_width=1.5))
    return VGroup(grp, grille)


def carte(titre, contenu, c=ABSO):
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
    f = 0.3 + 0.7 * (wl - 380) / 40 if wl < 420 else 1.0
    return "#%02X%02X%02X" % tuple(int(255 * max(0, min(1, x * f))) for x in (r, g, b))


def spectre(x):
    """Allure du spectre d'absorption de l'éosine (document 2)."""
    return (1.13 * math.exp(-((x - 528) / 15) ** 2) + 0.33 * math.exp(-((x - 498) / 15) ** 2)
            + 0.16 * math.exp(-((x - 312) / 14) ** 2) + 0.07 * math.exp(-((x - 346) / 7) ** 2))


def trace(ax, f, x0, x1, color=WHITE, sw=4, n=240):
    """Courbe construite point par point à partir de ax.c2p."""
    pts = [ax.c2p(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]
    m = VMobject(stroke_color=color, stroke_width=sw)
    m.set_points_as_corners(pts)
    return m


def aire(ax, f, x0, x1, color, op=0.5, n=12):
    pts = [ax.c2p(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]
    return Polygon(ax.c2p(x0, 0), *pts, ax.c2p(x1, 0), stroke_width=0, fill_color=color, fill_opacity=op)


def aire_couleurs(ax, f, x0=380, x1=645, pas=5, op=0.8):
    return VGroup(*[aire(ax, f, w, w + pas, wl_color(w + pas / 2), op, n=2) for w in range(x0, x1, pas)])


# ---------- Verrerie ----------
def dosette(vol_tex, op=0.95, h=1.5):
    corps = RoundedRectangle(corner_radius=0.18, width=h * 0.45, height=h, stroke_color=WHITE,
                             stroke_width=2.5, fill_color=MAGENTA, fill_opacity=op)
    col = Rectangle(width=h * 0.18, height=h * 0.18, stroke_color=WHITE, stroke_width=2.5,
                    fill_color=MAGENTA, fill_opacity=op).next_to(corps, UP, buff=0)
    bouchon = Rectangle(width=h * 0.26, height=h * 0.14, stroke_color=WHITE, stroke_width=2,
                        fill_color=SOFT, fill_opacity=1).next_to(col, UP, buff=0)
    lab = mx(vol_tex, VOL, 26).next_to(corps, DOWN, buff=0.15)
    return VGroup(VGroup(corps, col, bouchon), lab)


def fiole(vol_tex, op=0.5, r=0.55):
    """Fiole jaugée : [0] dessin, [1] volume."""
    ballon = Circle(radius=r, stroke_color=WHITE, stroke_width=2.5, fill_color=MAGENTA, fill_opacity=op)
    col = Rectangle(width=r * 0.38, height=r * 1.9, stroke_color=WHITE, stroke_width=2.5)
    col.next_to(ballon, UP, buff=-0.04)
    liquide = Rectangle(width=r * 0.38, height=r * 1.1, stroke_width=0, fill_color=MAGENTA,
                        fill_opacity=op).align_to(col, DOWN)
    trait = Line(LEFT * r * 0.3, RIGHT * r * 0.3, color="#FF5555", stroke_width=3).move_to(liquide.get_top())
    dessin = VGroup(liquide, ballon, col, trait)
    lab = mx(vol_tex, VOL, 26).next_to(ballon, DOWN, buff=0.15)
    return VGroup(dessin, lab)


def pipette(op=0.5, h=1.8):
    tube = Rectangle(width=0.13, height=h, stroke_color=WHITE, stroke_width=2)
    liq = Rectangle(width=0.13, height=h * 0.55, stroke_width=0, fill_color=MAGENTA, fill_opacity=op).align_to(tube, DOWN)
    pointe = Polygon(tube.get_corner(DL), tube.get_corner(DR), tube.get_bottom() + DOWN * 0.25,
                     stroke_color=WHITE, stroke_width=2, fill_color=MAGENTA, fill_opacity=op)
    return VGroup(liq, tube, pointe)


# ---------- Verrerie dessinée d'après son profil réel (à préférer aux formes géométriques) ----------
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


def _nb(v):
    """Nombre au format français pour une graduation (virgule décimale)."""
    s = ("%g" % v).replace("-", "{-}").replace(".", "{,}")
    return s


def repere(xr, yr, xl, yl, centre, xlab=r"t\ (\mathrm{ms})", ylab=r"u\ (\mathrm{V})", xnums=None, ynums=None,
           xticks=None, yticks=None, fs=24, c="#6B7280"):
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


def electron(r=0.1, c="#FF6F91"):
    """Électron : petite boule avec son signe « − »."""
    d = Dot(radius=r, color=c)
    m = MathTex("-", color="#111318", font_size=40)
    m.scale_to_fit_width(1.1 * r).move_to(d)
    return VGroup(d, m)


# =====================================================================
#  Gestes inspirés de 3Blue1Brown (voir style-3b1b.md)
# =====================================================================
def contour(m, w=5):
    """Contour sombre derrière un texte posé sur un graphe ou un dessin (lisibilité)."""
    m.set_stroke(BLACK, width=w, background=True)
    return m




# ---------- Couleurs propres à cette vidéo ----------
# 3 couleurs d'accent : oxydant (bleu), réducteur (orange), électrons (rose).
# Les espèces dessinées gardent leur couleur réelle (ions cuivre bleus, cuivre rouge-orangé, permanganate violet…).
OX_ = "#58C4DD"      # oxydant
RD_ = "#FF862F"      # réducteur
EL_ = "#FF6F91"      # électrons
HL = ABSO            # mises en évidence (jaune)
GRIS2 = "#6B7280"
GRIS3 = "#2A2F38"
INK = "#111318"
DANGER = "#FF5555"
# couleurs réelles
CU_ION = "#2F7FD1"   # ions Cu2+ (bleu)
CU_MET = "#C8642F"   # cuivre métallique (rouge-orangé)
ZN_MET = "#8E98A3"   # zinc (gris)
MN_C = "#9C7AC7"     # manganèse
O_C = "#E5533D"      # oxygène
H_C = "#EEEEEE"      # hydrogène
VIOLET = "#7B2CBF"   # solution de permanganate
I2_C = "#B5832A"     # diiode (brun-jaune)

# ---------- Minutage : début de chaque passage lu, d'après le SRT ----------
T = {
    "titre": 0.39, "voir": 6.15,
    # 1 · Expérience
    "exp": 16.41, "lame": 19.13, "solution": 21.91, "cu_ions": 25.07, "trois_obs": 27.95,
    "obs1": 31.93, "cuivre": 33.87, "obs2": 39.03, "cu_disp": 42.01, "obs3": 47.07, "precip": 49.63,
    "test_zn": 53.19, "contient": 55.37,
    "atomes": 57.75, "zn_perd": 60.47, "zn_ion": 63.55, "cu_capte": 67.87, "cu_atome": 70.21, "depose": 72.97,
    "transfert": 76.89, "redox": 80.83,
    # 2 · Vocabulaire
    "mots": 85.58, "oxydant": 88.30, "ox_ici": 93.06, "reducteur": 94.56, "red_ici": 100.64, "obtient": 103.44,
    "donne": 107.08, "deux_mots": 110.82, "reduction": 113.74, "red_ex": 117.32, "oxydation": 121.10,
    "ox_ex": 124.72, "piege": 128.28, "piege2": 131.08,
    # 3 · Couple
    "couple": 136.72, "transforment": 140.70, "conjugues": 147.24, "note": 149.28, "convention": 154.76,
    "zn_couple": 160.22, "autres": 165.92, "fe": 167.98, "h2": 170.3, "i2": 172.6, "mno4": 174.96,
    # 4 · Demi-équation
    "demi": 180.31, "passage": 184.19, "ox_n": 189.99, "n": 195.05, "cu_ex": 199.03, "cu_eq": 202.99,
    "conserv": 208.75, "elements": 212.25, "un_cu": 215.81, "charges": 219.17, "ch_g": 222.09, "ch_d": 224.17,
    "ch_ok": 228.75, "egal": 232.13, "libre": 234.39, "formelle": 237.89, "deux_sens": 240.71, "d2g": 244.35,
    "zinc_ox": 246.85, "zn_eq": 251.51,
    # 5 · Milieu acide
    "acide": 256.45, "ox_h": 260.31, "couple_mn": 263.69, "couleurs": 267.15, "quatre": 271.11,
    "e1": 276.91, "mn": 286.59, "mn_ok": 287.87, "e2": 290.87, "o4": 295.09, "eau": 298.65,
    "e3": 304.45, "h8": 308.75, "h_plus": 314.15, "e4": 318.89, "ch_h": 325.15, "ch_p8": 327.79,
    "ch_m1": 331.33, "total7": 334.13, "droite": 337.13, "total2": 342.23, "passer": 345.35, "cinq": 347.59,
    "resultat": 351.41, "verif": 362.37, "v_mn": 364.57, "v_o": 368.01, "v_h": 370.53, "v_ch": 373.13,
    "conserve": 376.57,
    # 6 · Réaction
    "reaction": 378.61, "def": 384.25, "ox1": 391.35, "red2": 394.21, "red1": 397.03, "methode": 402.51,
    "t1": 405.67, "t1_ex": 409.43, "t2": 413.83, "t2_eq": 418.43, "t2_zn": 425.33, "t3": 429.45, "t3_ici": 432.83,
    "t3_ok": 436.75, "t4": 440.17, "s_elim": 442.73, "res_eq": 446.31, "verif_eq": 451.79,
    "diff": 458.89, "general": 465.03, "formule": 475.05, "jamais": 484.91,
    # 7 · Laboratoire et quotidien
    "labo": 489.39, "couleur": 494.29, "ex_coul": 496.45, "depot": 501.31, "gaz": 503.29, "test": 505.79,
    "quotidien": 511.93, "corrosion": 513.77, "antisept": 517.61, "vitc": 521.35, "piles": 522.91,
    # À retenir
    "resume": 527.09, "r_ox": 529.91, "r_red": 532.21, "r_reduit": 534.47, "r_couple": 539.39,
    "r_acide": 548.95, "r_eq": 563.79, "r_verif": 569.79, "fin_audio": 573.69,
}


# =====================================================================
#  Écritures
# =====================================================================
def eqx(*pieces, fs=60, couleurs=None):
    """Équation découpée en morceaux ; couleurs = {indice: couleur}."""
    m = MathTex(*pieces, font_size=fs)
    for i, c in (couleurs or {}).items():
        m[i].set_color(c)
    return m


def coche(c=RES, s=1.0):
    v = VMobject(stroke_color=c, stroke_width=6)
    v.set_points_as_corners([[-0.16, 0.0, 0], [-0.05, -0.13, 0], [0.2, 0.18, 0]])
    return v.scale(s)


# =====================================================================
#  Vision microscopique
# =====================================================================
# atome(), electron() : dans la boîte à outils (charge à l'intérieur de la boule, signe « − » sur l'électron)
def electron_(r=0.1):
    return electron(r, EL_)


def mol_mno4(s=1.0):
    """Ion permanganate MnO4- : [0] Mn, [1] les 4 O, [2] charge."""
    mn = atome("Mn", MN_C, r=0.27, fs=18)
    os_ = VGroup(*[atome("O", O_C, r=0.19, fs=16).move_to(0.45 * np.array([math.cos(a), math.sin(a), 0]))
                   for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)])
    ch = MathTex("-", font_size=30, color=WHITE).move_to([0.62, 0.62, 0])
    return VGroup(mn, os_, ch).scale(s)


def mol_eau(s=1.0):
    """Molécule d'eau : [0] O, [1] H, [2] H."""
    o = Circle(radius=0.17, stroke_color=WHITE, stroke_width=1.2, fill_color=O_C, fill_opacity=1)
    hs = [Circle(radius=0.1, stroke_color=WHITE, stroke_width=1, fill_color=H_C, fill_opacity=1).move_to(
        0.23 * np.array([math.cos(a), math.sin(a), 0])) for a in (-PI / 2 - 0.92, -PI / 2 + 0.92)]
    return VGroup(o, *hs).scale(s)


def h_plus(r=0.12):
    """Ion H+ : petite boule blanche avec sa charge à l'intérieur."""
    return atome(None, H_C, r=r, fs=20, charge="+", lab=INK, bord=H_C)


# =====================================================================
#  Vision macroscopique : verrerie et objets (d'après leur forme réelle)
# =====================================================================
def becher(w=2.6, h=2.8, c=CU_ION, op=0.65, niveau=0.72):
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


def lame_zinc(h=3.4, w=0.3):
    """Lame de zinc décapée : [0] métal, [1] reflet."""
    r = Rectangle(width=w, height=h, stroke_color="#C9D1D9", stroke_width=1.5, fill_color=ZN_MET, fill_opacity=1)
    reflet = Line(r.get_corner(UL) + RIGHT * 0.07 + DOWN * 0.1, r.get_corner(DL) + RIGHT * 0.07 + UP * 0.1,
                  color="#D5DBE1", stroke_width=2)
    return VGroup(r, reflet)


def depot(lame, y_bas, y_haut, c=CU_MET):
    """Dépôt irrégulier de cuivre sur la partie immergée de la lame."""
    xl, xr = lame.get_left()[0], lame.get_right()[0]
    n = 14
    ys = [y_bas + (y_haut - y_bas) * k / n for k in range(n + 1)]
    gauche = [[xl - 0.03 - 0.035 * (1 + math.sin(2.7 * k)), y, 0] for k, y in enumerate(ys)]
    droite = [[xr + 0.03 + 0.035 * (1 + math.sin(1.9 * k + 1)), y, 0] for k, y in enumerate(reversed(ys))]
    return Polygon(*gauche, *droite, stroke_width=0, fill_color=c, fill_opacity=0.95)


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


def compte_gouttes(h=1.3):
    """Pipette compte-gouttes : poire en caoutchouc et tube effilé."""
    poire = RoundedRectangle(corner_radius=0.14, width=0.32, height=0.45, stroke_width=0, fill_color="#3A3F47",
                             fill_opacity=1).move_to([0, h / 2 + 0.2, 0])
    tube = Polygon([-0.07, h / 2, 0], [0.07, h / 2, 0], [0.025, -h / 2, 0], [-0.025, -h / 2, 0], stroke_color=WHITE,
                   stroke_width=2, fill_opacity=0)
    return VGroup(tube, poire)


def precipite(tube, n=26, c=WHITE):
    """Précipité : petits grains dans la partie basse du liquide."""
    liq = tube[0]
    cx, yb, w = liq.get_center()[0], liq.get_bottom()[1], liq.width
    pts = []
    for k in range(n):
        u = (math.sin(12.9898 * k) * 43758.5453) % 1
        v = (math.sin(78.233 * k) * 12345.678) % 1
        pts.append(Dot([cx + (u - 0.5) * w * 0.7, yb + 0.08 + v * liq.height * 0.6, 0], radius=0.035, color=c))
    return VGroup(*pts)


def clou(h=1.8):
    tete = Rectangle(width=0.6, height=0.12, stroke_width=0, fill_color=ZN_MET, fill_opacity=1).move_to([0, h / 2, 0])
    tige = Polygon([-0.08, h / 2 - 0.06, 0], [0.08, h / 2 - 0.06, 0], [0.08, -h / 2 + 0.25, 0], [0, -h / 2, 0],
                   [-0.08, -h / 2 + 0.25, 0], stroke_width=0, fill_color=ZN_MET, fill_opacity=1)
    rouille = VGroup(*[Ellipse(width=0.22, height=0.16, stroke_width=0, fill_color="#8B4A2B", fill_opacity=0.95)
                       .move_to([dx, y, 0]) for dx, y in [(0.03, 0.4), (-0.02, -0.05), (0.04, -0.4), (-0.2, 0.78)]])
    return VGroup(tige, tete, rouille)


def flacon(etiq=r"\mathrm{H_2O_2}"):
    corps = RoundedRectangle(corner_radius=0.12, width=0.8, height=1.1, stroke_color=WHITE, stroke_width=2,
                             fill_color="#5A3A22", fill_opacity=1)
    col = Rectangle(width=0.3, height=0.2, stroke_color=WHITE, stroke_width=2, fill_color="#5A3A22",
                    fill_opacity=1).next_to(corps, UP, buff=0)
    bouchon = RoundedRectangle(corner_radius=0.04, width=0.38, height=0.2, stroke_width=0, fill_color=WHITE,
                               fill_opacity=1).next_to(col, UP, buff=0)
    et = Rectangle(width=0.66, height=0.42, stroke_width=0, fill_color=WHITE, fill_opacity=1).move_to(corps)
    t = MathTex(etiq, font_size=26, color=INK).move_to(et)
    return VGroup(corps, col, bouchon, et, t)


def orange_tr(r=0.55):
    peau = Circle(radius=r, stroke_width=0, fill_color="#FF9F1C", fill_opacity=1)
    chair = Circle(radius=r * 0.86, stroke_width=0, fill_color="#FFC56B", fill_opacity=1)
    quartiers = VGroup(*[Line(ORIGIN, r * 0.84 * np.array([math.cos(a), math.sin(a), 0]), color="#FFE7B8",
                              stroke_width=2.5) for a in np.linspace(0, TAU, 9)[:-1]])
    return VGroup(peau, chair, quartiers)


def pile(h=1.3):
    corps = RoundedRectangle(corner_radius=0.06, width=0.55, height=h, stroke_color=WHITE, stroke_width=2,
                             fill_color="#2F3542", fill_opacity=1)
    bande = Rectangle(width=0.55, height=h * 0.3, stroke_width=0, fill_color=RD_, fill_opacity=0.9).align_to(corps, UP)
    borne = Rectangle(width=0.2, height=0.1, stroke_width=0, fill_color="#C9D1D9", fill_opacity=1).next_to(
        corps, UP, buff=0)
    plus = MathTex("+", font_size=30, color=WHITE).move_to(bande)
    moins = MathTex("-", font_size=30, color=WHITE).move_to(corps.get_bottom() + UP * 0.2)
    return VGroup(corps, bande, borne, plus, moins)

def puiss(exp, fs=56, base_col=WHITE):
    """10 puissance (exposant) ; exp = liste de (texte LaTeX, couleur). [0] = « 10 », [1] = exposant (morceaux indexables)."""
    b = mx("10", base_col, fs)
    e = VGroup(*[mx(s, c, fs * 0.62) for s, c in exp]).arrange(RIGHT, buff=0.04)
    e.next_to(b, RIGHT, buff=0.05).align_to(b, UP).shift(UP * 0.2 * fs / 56)
    # cale invisible, symétrique de l'exposant : le CENTRE du groupe est celui du « 10 »,
    # donc dans une ligne (row) le 10 reste à la hauteur du signe =
    h = 2 * (e.get_top()[1] - b.get_center()[1])
    cale = Rectangle(width=0.001, height=h, stroke_opacity=0, fill_opacity=0).move_to(b.get_center())
    return VGroup(b, e, cale)


def chiffres(s, fs=72, col=WHITE):
    """Nombre écrit chiffre par chiffre (les espaces donnent un petit écart, la virgule est serrée)."""
    g = VGroup()
    x = 0.0
    for ch in s:
        if ch == " ":
            x += 0.18 * fs / 72
            continue
        m = mx("{,}" if ch == "," else ch, col, fs)
        if ch == ",":
            m.move_to([x + m.width / 2 + 0.02, -0.25 * fs / 72, 0])
            x += m.width + 0.06
        else:
            m.move_to([x + m.width / 2, 0, 0])
            x += m.width + 0.05 * fs / 72
        g.add(m)
    return g


# =====================================================================
# =====================================================================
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

    # ---------------- Éléments récurrents ----------------
    def set_q(self, label):
        # pastille discrète : le jaune est réservé aux mises en évidence (charte style-3b1b.md)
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
        """Fait disparaître tout l'écran sauf l'en-tête et les objets de « garder » (et leurs sous-objets)."""
        proteges = set()
        for g in (self.hdr_ex, self.hdr_q, getattr(self, "chrono", None), *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)

    def question(self, s, rt=1.2):
        lignes = s if isinstance(s, (list, tuple)) else [s]
        q = VGroup(*[txm(l, 25, WHITE, w=12.8) if "$" in l else tx(l, 25, WHITE, w=12.8) for l in lignes])
        q.arrange(DOWN, aligned_edge=LEFT, buff=0.14).to_edge(UP, buff=0.78).to_edge(LEFT, buff=0.6)
        barre_g = Line(q.get_corner(UL) + LEFT * 0.15, q.get_corner(DL) + LEFT * 0.15, color=ABSO, stroke_width=4)
        g = VGroup(barre_g, q)
        self.p(FadeIn(g, shift=RIGHT * 0.2), rt=rt)
        self.cur_q = g
        return g

    def haut(self):
        """Ordonnée du haut de la zone de travail (sous l'énoncé de la question)."""
        if self.cur_q is not None and self.cur_q in self.mobjects:
            return self.cur_q.get_bottom()[1] - 0.3
        return 3.0

    def caser(self, g, top=None, bottom=ZONE_BAS, x=0.0, w=LARGEUR):
        """Place g dans la zone de travail : réduit si besoin, colle en haut, centre en x."""
        top = self.haut() if top is None else top
        ajuster(g, w, top - bottom)
        g.shift(UP * (top - g.get_top()[1]))
        g.set_x(x)
        return g

    def a_droite(self, m, ref, buff=0.5, marge=0.35):
        """Place m à droite de ref (alignés en haut) et le réduit s'il dépasse le bord droit."""
        m.next_to(ref, RIGHT, buff=buff).align_to(ref, UP)
        dispo = config.frame_width / 2 - marge - m.get_left()[0]
        if m.width > dispo:
            m.scale_to_fit_width(dispo)
            m.next_to(ref, RIGHT, buff=buff).align_to(ref, UP)
        return m

    def morph(self, pairs, *extra, rt=1.0):
        """Une copie de chaque source « vole » vers sa cible (la cible reste intacte)."""
        fantomes, anims = [], []
        for src, cible in pairs:
            g = cible.copy()
            fantomes.append((g, cible))
            anims.append(ReplacementTransform(src.copy(), g))
        self.p(*anims, *extra, rt=rt)
        for g, cible in fantomes:
            self.remove(g)
            self.add(cible)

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
        g = VGroup(box, t).to_edge(DOWN, buff=0.28)
        lab = etiquette("Phrase réponse", RES).next_to(box, UP, buff=0.06).align_to(box, LEFT)
        self.p(Create(box), FadeIn(lab), FadeIn(t, shift=UP * 0.15), rt=rt)
        return VGroup(g, lab)

    # ---------------- Gestes inspirés de 3Blue1Brown ----------------
    def vol(self, source, cible, *extra, arc=-60 * DEGREES, rt=1.0):
        """Une copie de la source « vole » en arc jusqu'à la cible (donnée → application numérique)."""
        self.p(TransformFromCopy(source, cible, path_arc=arc), *extra, rt=rt)

    def deduire(self, ancienne, nouvelle, *extra, rt=1.5, **kw):
        """La nouvelle formule se déduit de l'ancienne : les morceaux identiques glissent à leur place.
        Les deux formules doivent être découpées en morceaux : MathTex("V", "=", "50", r"\times", ...)."""
        self.p(TransformMatchingTex(ancienne, nouvelle, path_arc=-20 * DEGREES, **kw), *extra, rt=rt)

    def designer(self, m, c=ABSO, echelle=1.1, rt=1.0):
        """« On parle de lui » : m grossit un instant (×1,1) en jaune puis revient (Indicate de 3B1B)."""
        self.p(Indicate(m, scale_factor=echelle, color=c), rt=rt)

    def grossir(self, m, *extra, f=1.25, rt=0.8):
        """Un dessin (tache, molécule, barre…) grossit un instant puis revient, en gardant ses couleurs."""
        self.p(m.animate(rate_func=there_and_back).scale(f), *extra, rt=rt)

    def eclair(self, m, c=ABSO, rt=1.0):
        """Mise en évidence brève : un cadre lumineux fait le tour de m."""
        self.p(Circumscribe(m, color=c, buff=0.1), rt=rt)

    def souligner(self, m, c=ABSO, rt=0.6):
        """Souligne le mot ou la formule clé. Le trait est rattaché à m : il disparaît (ou bouge) avec lui."""
        u = Underline(m, color=c, buff=0.06, stroke_width=3)
        self.p(Create(u), rt=rt)
        self.remove(u)
        m.add(u)
        return u

    def estomper(self, *mobs, op=0.3, rt=0.6, extra=()):
        """Met au second plan sans effacer (le point d'attention reste unique)."""
        self.p(*[m.animate.set_opacity(op) for m in mobs], *extra, rt=rt)

    def raviver(self, *mobs, rt=0.6, extra=()):
        """Rend leur pleine opacité aux objets estompés."""
        self.p(*[m.animate.set_opacity(1) for m in mobs], *extra, rt=rt)

    # =================================================================
    #  Outils propres à cette vidéo
    # =================================================================
    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    def dire(self, s, c=WHITE, fs=26, rt=0.6, lire=None):
        """Sous-titre explicatif en bas de l'écran (remplace le précédent).
        s : texte, ou liste de morceaux ; un morceau commençant par « $ » est une formule LaTeX.
        lire : temps laissé pour lire (par défaut selon la longueur du texte)."""
        if isinstance(s, str) and "$" in s:
            t = txm(s, fs, c, w=12.6)
            s = s.replace("$", "")
        elif isinstance(s, str):
            t = tx(s, fs, c, w=12.6)
        else:
            parts = [mx(m.strip("$"), c, fs * 1.45) if m.startswith("$") else Text(m, font_size=fs, color=c) for m in s]
            t = VGroup(*parts).arrange(RIGHT, buff=0.12)
            ajuster(t, 12.6)
            s = "".join(m.lstrip("$") for m in s)
        fond = SurroundingRectangle(t, color=SOFT, buff=0.18, corner_radius=0.12, stroke_width=1.5)
        fond.set_fill("#1B1F27", opacity=0.92)
        g = VGroup(fond, t).to_edge(DOWN, buff=0.3)
        anims = [FadeIn(g, shift=UP * 0.12)]
        if self.sous_titre is not None:
            anims.append(FadeOut(self.sous_titre, shift=UP * 0.12))
        self.p(*anims, rt=rt)
        self.sous_titre = g
        if lire is None:
            lire = max(1.6, 0.06 * len(s))
        else:
            lire = max(lire, 0.032 * len(s))      # laisser le temps de lire avant l'animation suivante
        self.pause(lire)
        return g

    def effacer_sous_titre(self, rt=0.4):
        if self.sous_titre is not None:
            self.p(FadeOut(self.sous_titre), rt=rt)
            self.sous_titre = None

    def vider_tout(self, rt=0.6, garder=()):
        self.vider(rt=rt, garder=garder)
        if self.sous_titre is not None and self.sous_titre not in self.mobjects:
            self.sous_titre = None

    # =================================================================
    #  Construction de la vidéo
    # =================================================================
    def apparait(self, m, rt=0.8, shift=UP * 0.15):
        self.p(FadeIn(m, shift=shift), rt=rt)
        return m

    def titre_ecran(self, s, fs=40):
        t = tx(s, fs, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(t, shift=DOWN * 0.15), rt=0.6)
        return t

    def horloge(self):
        h = ValueTracker(0)
        h.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(h)
        return h

    def puces(self, labels, y, fs=22):
        """Rangée d'étapes en pastilles, toutes à la même taille de police."""
        g = VGroup()
        for s in labels:
            t = txm(s, fs, WHITE, w=99)
            r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=0.5, stroke_color=GRIS2,
                                 stroke_width=1.5, fill_color=GRIS3, fill_opacity=1)
            g.add(VGroup(r, t.move_to(r)))
        g.arrange(RIGHT, buff=0.22).move_to([0, y, 0])
        ajuster(g, 12.6)
        return g

    def activer(self, items, k, rt=0.5):
        """Liste d'étapes : l'étape k est pleine et cerclée de jaune, les autres estompées."""
        anims = []
        for i, it in enumerate(items):
            anims.append(it.animate.set_opacity(1 if i == k else 0.35))
        self.p(*anims, rt=rt)
        self.eclair(items[k], rt=0.6)

    def construct(self):
        self.t = 0.0
        self.hdr_q = None
        self.cur_q = None
        self.sous_titre = None
        self.hdr_ex = tx("Chapitre 2.3 · Réactions d'oxydo-réduction", 22, SOFT).to_corner(UL, buff=0.4)

        # ---------- Titre ----------
        self.at(T["titre"])
        TIT = VGroup(tx("Bilan · Chapitre 2.3", 32, SOFT), tx("Réactions", 64, WHITE, bold=True),
                     tx("d'oxydo-réduction", 64, WHITE, bold=True)).arrange(DOWN, buff=0.25).move_to(UP * 0.9)
        self.p(FadeIn(TIT, shift=UP * 0.2, lag_ratio=0.1), rt=1.5)
        self.at(T["voir"])
        PRG = VGroup(txm("Oxydant et réducteur", 30, WHITE),
                     txm("Demi-équation électronique, même en milieu acide", 30, WHITE),
                     txm("Équation d'une réaction d'oxydo-réduction", 30, WHITE)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.22).move_to(DOWN * 1.9)
        for k, t_ in enumerate([T["voir"], T["voir"] + 1.9, T["voir"] + 7.3]):
            self.at(t_)
            self.p(FadeIn(PRG[k], shift=RIGHT * 0.2), rt=0.6)

        # ---------- 1 · L'expérience (vision macroscopique) ----------
        self.at(T["exp"] - 1.2)
        self.p(FadeOut(TIT), FadeOut(PRG), FadeIn(self.hdr_ex), rt=0.6)
        self.set_q("1 · Une expérience")
        self.at(T["exp"])
        XB, YB = -3.6, -0.9
        BE = becher(2.8, 2.9, CU_ION, 0.65, 0.72).move_to([XB, YB, 0])
        LAME = lame_zinc(3.3).move_to([XB, -0.5, 0])                 # position finale, dans la solution
        y_liq = BE[0].get_top()[1]
        DEP = depot(LAME[0], LAME.get_bottom()[1] + 0.03, y_liq - 0.05)
        DEP.set_fill(opacity=0)
        LAME.shift(UP * 2.4).set_opacity(0)
        self.add(LAME, DEP)                                          # sous la solution (ordre d'affichage)
        self.p(FadeIn(BE), rt=1.0)
        self.at(T["lame"])
        self.p(LAME.animate.shift(DOWN * 2.4).set_opacity(1), rt=1.4)
        LLA = txm("lame de zinc $\\mathrm{Zn}$", 26, WHITE).next_to(LAME, UP, buff=0.2)
        self.p(FadeIn(LLA), rt=0.5)
        self.at(T["solution"])
        LSO = VGroup(tx("solution de sulfate de cuivre", 24, SOFT),
                     txm("ions $\\mathrm{Cu^{2+}}$ : bleus", 24, WHITE)).arrange(DOWN, buff=0.08)
        LSO.next_to(BE, DOWN, buff=0.2)
        self.p(FadeIn(LSO), rt=0.6)
        # loupe sur la solution : les ions Cu2+ (vision microscopique)
        self.at(T["cu_ions"])
        CB = np.array([-1.2, -1.45, 0])
        BULLE = Circle(radius=0.75, stroke_color=GRIS2, stroke_width=2, fill_color="#161A21", fill_opacity=1).move_to(CB)
        PTB = np.array([XB + 0.9, YB - 0.4, 0])
        LIEN = VGroup(Circle(radius=0.14, stroke_color=GRIS2, stroke_width=2).move_to(PTB),
                      Line(PTB + RIGHT * 0.14, BULLE.get_left(), color=GRIS2, stroke_width=2))
        IONS_B = VGroup(*[atome("Cu", CU_ION, r=0.23, fs=18, charge="2+").move_to(CB + np.array([dx, dy, 0]))
                          for dx, dy in [(-0.3, 0.27), (0.27, 0.3), (-0.25, -0.3), (0.3, -0.25)]])
        self.p(Create(LIEN), FadeIn(BULLE), rt=0.6)
        self.p(LaggedStart(*[FadeIn(i, scale=0.5) for i in IONS_B], lag_ratio=0.2), rt=0.9)
        # les 3 observations
        self.at(T["trois_obs"])
        X0 = 0.3
        OBT = tx("3 observations", 30, WHITE, bold=True).move_to([0, 2.2, 0]).align_to([X0, 0, 0], LEFT)
        self.apparait(OBT, rt=0.6)
        self.at(T["obs1"])
        O1 = tx("1 · La lame se recouvre d'un dépôt rouge-orangé", 26, WHITE, w=6.2).move_to([0, 1.45, 0]).align_to(
            [X0, 0, 0], LEFT)
        self.p(FadeIn(O1, shift=RIGHT * 0.15), DEP.animate.set_fill(opacity=0.95), rt=1.9)
        self.at(T["cuivre"])
        O1b = txm("→ c'est du cuivre métallique $\\mathrm{Cu}$", 26, CU_MET).move_to([0, 1.0, 0]).align_to(
            [X0 + 0.4, 0, 0], LEFT)
        self.p(FadeIn(O1b), rt=0.5)
        self.grossir(DEP, rt=0.8)
        self.at(T["obs2"])
        O2 = tx("2 · La solution se décolore", 26, WHITE).move_to([0, 0.25, 0]).align_to([X0, 0, 0], LEFT)
        self.p(FadeIn(O2, shift=RIGHT * 0.15), BE[0].animate.set_fill("#BFD9EE", opacity=0.14), rt=2.5)
        self.at(T["cu_disp"])
        O2b = txm("→ les ions $\\mathrm{Cu^{2+}}$ disparaissent", 24, WHITE).move_to([0, -0.2, 0]).align_to(
            [X0 + 0.4, 0, 0], LEFT)
        self.p(FadeIn(O2b), LaggedStart(*[FadeOut(i, scale=0.3) for i in IONS_B], lag_ratio=0.2),
               LSO[1].animate.set_opacity(0.3), rt=1.4)
        self.at(T["obs3"])
        O3 = tx("3 · Quelques gouttes de soude", 26, WHITE).move_to([0, -0.95, 0]).align_to([X0, 0, 0], LEFT)
        TUBE = tube_essai(1.8, 0.22, "#DCE8F2", 0.25, 0.5).move_to([6.2, -2.05, 0])
        CG = compte_gouttes(1.1).move_to([6.2, -0.15, 0])
        self.p(FadeIn(O3, shift=RIGHT * 0.15), FadeIn(TUBE), FadeIn(CG), rt=0.9)
        GOUT = VGroup(*[Dot(CG.get_bottom() + DOWN * 0.05, radius=0.05, color="#DCE8F2") for _ in range(3)])
        y_l = TUBE[0].get_top()[1]
        self.p(LaggedStart(*[Succession(FadeIn(g, run_time=0.1), g.animate(run_time=0.5).move_to([6.2, y_l, 0]),
                                        FadeOut(g, run_time=0.1)) for g in GOUT], lag_ratio=0.45), rt=1.6)
        self.at(T["precip"])
        PREC = precipite(TUBE)
        O3b = tx("→ précipité blanc", 26, WHITE).move_to([0, -1.4, 0]).align_to([X0 + 0.4, 0, 0], LEFT)
        self.p(LaggedStart(*[FadeIn(d, scale=0.3) for d in PREC], lag_ratio=0.05), FadeIn(O3b), rt=2.2)
        self.at(T["test_zn"])
        O3c = txm("→ test des ions $\\mathrm{Zn^{2+}}$", 26, WHITE).move_to([0, -1.85, 0]).align_to([X0 + 0.4, 0, 0],
                                                                                                    LEFT)
        IONS_Z = VGroup(*[atome("Zn", ZN_MET, r=0.23, fs=18, charge="2+").move_to(CB + np.array([dx, dy, 0]))
                          for dx, dy in [(-0.28, 0.22), (0.3, 0.05), (-0.05, -0.35)]])
        self.p(FadeIn(O3c), LaggedStart(*[FadeIn(i, scale=0.5) for i in IONS_Z], lag_ratio=0.25), rt=1.2)
        self.at(T["contient"])
        LSZ = txm("ions $\\mathrm{Zn^{2+}}$ : incolores", 24, WHITE).move_to(LSO[1])
        self.p(FadeTransform(LSO[1], LSZ), Indicate(O3c, color=HL, scale_factor=1.08), rt=1.0)

        # ---------- À l'échelle des atomes (vision microscopique) ----------
        self.at(T["atomes"])
        MACRO = VGroup(LAME, DEP, BE)
        self.p(*[FadeOut(m) for m in (OBT, O1, O1b, O2, O2b, O3, O3b, O3c, TUBE, CG, PREC, BULLE, LIEN, IONS_Z, LSO[0],
                                      LSZ, LLA)],
               MACRO.animate.scale(0.72).move_to([-5.0, -0.4, 0]), rt=0.8)
        TA = tx("À l'échelle des atomes", 36, WHITE, bold=True).move_to(UP * 2.85)
        C = np.array([1.2, -0.15, 0])
        R = 2.3
        DISQUE = Circle(radius=R, stroke_color=GRIS2, stroke_width=2.5, fill_color="#161A21", fill_opacity=1).move_to(C)
        PS = np.array([LAME.get_right()[0], -1.0, 0])
        PET = Circle(radius=0.2, stroke_color=HL, stroke_width=2.5).move_to(PS)
        TRAITS = VGroup(Line(PS + UP * 0.2, C + R * np.array([-0.5, 0.866, 0]), color=GRIS2, stroke_width=1.5),
                        Line(PS + DOWN * 0.2, C + R * np.array([-0.5, -0.866, 0]), color=GRIS2, stroke_width=1.5))
        X_I = C[0] - 0.15                                            # surface du métal
        RESEAU = VGroup()
        pos_res = []
        for k in range(7):
            for j in range(-6, 7):
                x = X_I - 0.24 - k * 0.42
                y = C[1] + j * 0.46 + (0.23 if k % 2 else 0)
                if np.linalg.norm(np.array([x, y, 0]) - C) < R - 0.26:
                    RESEAU.add(atome(None, ZN_MET, r=0.2, bord="#5E6670").move_to([x, y, 0]))
                    pos_res.append((k, y))
        IONS = VGroup(*[atome("Cu", CU_ION, r=0.25, fs=18, charge="2+").move_to(C + np.array([dx, dy, 0]))
                        for dx, dy in [(0.55, 1.25), (1.35, 0.55), (0.7, -0.25), (1.55, -0.8), (0.75, -1.35),
                                       (1.1, 1.55)]])
        LEG = VGroup(atome(None, ZN_MET, r=0.13, bord="#5E6670"), tx("atome Zn", 22, SOFT),
                     atome(None, CU_ION, r=0.13), txm("ion $\\mathrm{Cu^{2+}}$", 22, SOFT),
                     electron_(0.12), txm("électron $e^-$", 22, EL_)).arrange(RIGHT, buff=0.15)
        for k in (2, 4):
            LEG[k].shift(RIGHT * 0.35)
        for k in (3, 5):
            LEG[k].shift(RIGHT * 0.35)
        LEG.move_to([C[0], -2.85, 0])
        self.p(FadeIn(TA), Create(PET), Create(TRAITS), FadeIn(DISQUE), rt=0.7)
        self.p(FadeIn(RESEAU, lag_ratio=0.01), LaggedStart(*[FadeIn(i, scale=0.5) for i in IONS], lag_ratio=0.1),
               FadeIn(LEG), rt=1.0)

        def surf(y):
            """Atome de la surface du métal (colonne k = 0) le plus proche de l'ordonnée y."""
            best = None
            for m in RESEAU:
                if abs(m.get_center()[0] - (X_I - 0.24)) < 0.01:
                    if best is None or abs(m.get_center()[1] - y) < abs(best.get_center()[1] - y):
                        best = m
            return best
        XC = 5.05                                                    # colonne de texte à droite du disque
        # un atome de zinc perd 2 électrons
        self.at(T["zn_perd"])
        A = surf(C[1] + 0.7)
        EA = VGroup(electron_(), electron_()).move_to(A)
        L1 = txm("$\\mathrm{Zn}$ perd 2 $e^-$", 26, WHITE).move_to([XC, 1.45, 0])
        self.p(Indicate(A, color=HL, scale_factor=1.4), FadeIn(L1), rt=0.8)
        self.p(EA[0].animate.move_to(A.get_center() + np.array([-0.3, 0.12, 0])),
               EA[1].animate.move_to(A.get_center() + np.array([-0.3, -0.12, 0])), rt=0.8)
        self.at(T["zn_ion"])
        ZN2 = atome("Zn", ZN_MET, r=0.25, fs=18, charge="2+").move_to(A)
        L1b = txm("→ ion $\\mathrm{Zn^{2+}}$", 28, WHITE).move_to([XC, 1.0, 0])
        self.p(FadeTransform(A, ZN2), FadeIn(L1b), rt=0.6)
        self.p(ZN2.animate.move_to(C + np.array([0.4, 1.78, 0])), rt=1.4)
        # un ion Cu2+ capte ces 2 électrons et devient un atome de cuivre
        self.at(T["cu_capte"])
        B = IONS[2]
        S = np.array([X_I + 0.23, C[1] - 0.35, 0])
        L2 = txm("$\\mathrm{Cu^{2+}}$ capte 2 $e^-$", 26, WHITE).move_to([XC, 0.15, 0])
        self.p(B.animate.move_to(S), EA[0].animate.move_to([X_I - 0.08, S[1] + 0.1, 0]),
               EA[1].animate.move_to([X_I - 0.08, S[1] - 0.1, 0]), FadeIn(L2), rt=1.2)
        self.p(EA.animate.move_to(S).scale(0.5), rt=0.6)
        self.remove(EA)
        self.at(T["cu_atome"])
        CU1 = atome("Cu", CU_MET, r=0.21, fs=16).move_to(S)
        L2b = txm("→ atome $\\mathrm{Cu}$", 28, CU_MET).move_to([XC, -0.3, 0])
        self.p(FadeTransform(B, CU1), FadeIn(L2b), rt=0.8)
        self.at(T["depose"])
        self.grossir(CU1, f=1.4, rt=0.8)
        # transfert d'électrons
        self.at(T["transfert"])
        FL = CurvedArrow(A.get_center() + LEFT * 0.05, S + LEFT * 0.35, angle=PI / 2.2, color=EL_, stroke_width=4)
        LT = VGroup(tx("Transfert d'électrons", 28, WHITE, bold=True, w=2.9),
                    txm("du zinc vers les ions $\\mathrm{Cu^{2+}}$", 22, WHITE, w=2.9)).arrange(DOWN, buff=0.1)
        LT.move_to([XC, -1.35, 0])
        self.p(Create(FL), FadeIn(LT), rt=1.0)
        # c'est une réaction d'oxydo-réduction : le phénomène se répète
        self.at(T["redox"])
        A2, A3 = surf(C[1] - 1.15), surf(C[1] + 1.15)
        S2, S3 = np.array([X_I + 0.23, C[1] - 0.8, 0]), np.array([X_I + 0.23, C[1] + 0.12, 0])
        B2, B3 = IONS[4], IONS[1]
        Z2 = atome("Zn", ZN_MET, r=0.25, fs=18, charge="2+").move_to(A2)
        Z3 = atome("Zn", ZN_MET, r=0.25, fs=18, charge="2+").move_to(A3)
        E2 = VGroup(electron_(), electron_()).arrange(DOWN, buff=0.1).move_to(A2)
        E3 = VGroup(electron_(), electron_()).arrange(DOWN, buff=0.1).move_to(A3)
        TR = tx("C'est une réaction d'oxydo-réduction", 36, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeOut(FL), FadeTransform(TA, TR), FadeIn(E2), FadeIn(E3), FadeTransform(A2, Z2), FadeTransform(A3, Z3),
               rt=0.7)
        self.p(Z2.animate.move_to(C + np.array([1.65, -1.2, 0])), Z3.animate.move_to(C + np.array([1.7, 1.0, 0])),
               E2.animate.move_to([X_I - 0.08, S2[1], 0]), E3.animate.move_to([X_I - 0.08, S3[1], 0]),
               B2.animate.move_to(S2), B3.animate.move_to(S3), rt=1.4)
        CU2 = atome("Cu", CU_MET, r=0.21, fs=16).move_to(S2)
        CU3 = atome("Cu", CU_MET, r=0.21, fs=16).move_to(S3)
        self.p(FadeOut(E2, scale=0.3), FadeOut(E3, scale=0.3), FadeTransform(B2, CU2), FadeTransform(B3, CU3), rt=0.7)
        self.eclair(TR, rt=0.8)
        self.grossir(DEP, rt=0.6)

        # ---------- 2 · Vocabulaire ----------
        self.at(T["mots"] - 0.4)
        self.vider(rt=0.5)
        self.set_q("2 · Vocabulaire")
        self.at(T["oxydant"])
        XO, XR = -3.3, 3.3
        TOX = tx("Oxydant", 44, OX_, bold=True).move_to([XO, 2.3, 0])
        DOX = tx("Capte un ou plusieurs électrons", 26, WHITE, w=5.6).move_to([XO, 1.6, 0])
        ION_O = atome("Cu", CU_ION, r=0.36, fs=24, charge="2+").move_to([XO + 0.5, 0.3, 0])
        EO = VGroup(electron_(0.12), electron_(0.12)).arrange(DOWN, buff=0.25).move_to([XO - 1.6, 0.3, 0])
        self.p(FadeIn(TOX), FadeIn(DOX), FadeIn(ION_O), FadeIn(EO), rt=0.8)
        self.p(EO.animate.move_to(ION_O.get_center() + LEFT * 0.42).scale(0.8), rt=1.0)
        self.at(T["ox_ici"])
        IOX = txm("Ici : $\\mathrm{Cu^{2+}}$", 30, WHITE).move_to([XO, -0.85, 0])
        self.p(FadeIn(IOX), rt=0.5)
        self.at(T["reducteur"])
        TRD = tx("Réducteur", 44, RD_, bold=True).move_to([XR, 2.3, 0])
        DRD = tx("Cède un ou plusieurs électrons", 26, WHITE, w=5.6).move_to([XR, 1.6, 0])
        AT_R = atome("Zn", ZN_MET, r=0.36, fs=24).move_to([XR - 0.5, 0.3, 0])
        ER = VGroup(electron_(0.12), electron_(0.12)).arrange(DOWN, buff=0.25).move_to(AT_R.get_center() + RIGHT * 0.42)
        self.p(FadeIn(TRD), FadeIn(DRD), FadeIn(AT_R), FadeIn(ER), rt=0.8)
        self.p(ER.animate.move_to([XR + 1.6, 0.3, 0]).scale(1.2), rt=1.0)
        self.at(T["red_ici"])
        IRD = txm("Ici : $\\mathrm{Zn}$", 30, WHITE).move_to([XR, -0.85, 0])
        self.p(FadeIn(IRD), rt=0.5)
        self.at(T["obtient"])
        MN1 = MarkupText('l\'<span fgcolor="%s"><b>O</b></span>xydant <span fgcolor="%s"><b>O</b></span>btient '
                         'des électrons' % (OX_, OX_), font_size=34, color=WHITE).move_to([0, -1.95, 0])
        self.apparait(MN1, rt=0.7)
        self.at(T["donne"])
        MN2 = MarkupText('le ré<span fgcolor="%s"><b>D</b></span>ucteur <span fgcolor="%s"><b>D</b></span>onne '
                         'des électrons' % (RD_, RD_), font_size=34, color=WHITE).move_to([0, -2.7, 0])
        self.apparait(MN2, rt=0.7)
        # réduction / oxydation
        self.at(T["deux_mots"] - 0.6)
        self.vider(rt=0.5)
        self.at(T["deux_mots"])
        TDM = tx("Ce qui arrive aux espèces", 36, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TDM), rt=0.5)
        self.at(T["reduction"])
        TRE = VGroup(tx("Réduction", 40, WHITE, bold=True), tx("= gain d'électrons", 30, WHITE)).arrange(
            DOWN, buff=0.15).move_to([XO, 1.6, 0])
        self.p(FadeIn(TRE, shift=DOWN * 0.1), rt=0.6)
        self.at(T["red_ex"])
        I1 = atome("Cu", CU_ION, r=0.34, fs=22, charge="2+").move_to([XO - 1.2, 0.1, 0])
        E1_ = VGroup(electron_(0.12), electron_(0.12)).arrange(DOWN, buff=0.2).move_to([XO - 2.3, 0.1, 0])
        FLR = Arrow([XO - 0.6, 0.1, 0], [XO + 0.6, 0.1, 0], buff=0, color=WHITE, stroke_width=3)
        AT1 = atome("Cu", CU_MET, r=0.34, fs=22).move_to([XO + 1.25, 0.1, 0])
        TX1 = txm("L'oxydant $\\mathrm{Cu^{2+}}$ est réduit en $\\mathrm{Cu}$", 26, WHITE, w=5.8).move_to([XO, -0.85, 0])
        TX1[1].set_color(OX_)
        TX1[3].set_color(RD_)
        self.p(FadeIn(I1), FadeIn(E1_), rt=0.4)
        self.p(E1_.animate.move_to(I1).scale(0.4), rt=0.6)
        self.remove(E1_)
        self.p(GrowArrow(FLR), TransformFromCopy(I1, AT1), FadeIn(TX1), rt=1.0)
        self.at(T["oxydation"])
        TOXD = VGroup(tx("Oxydation", 40, WHITE, bold=True), tx("= perte d'électrons", 30, WHITE)).arrange(
            DOWN, buff=0.15).move_to([XR, 1.6, 0])
        self.p(FadeIn(TOXD, shift=DOWN * 0.1), rt=0.6)
        self.at(T["ox_ex"])
        AT2 = atome("Zn", ZN_MET, r=0.34, fs=22).move_to([XR - 1.25, 0.1, 0])
        FLO = Arrow([XR - 0.6, 0.1, 0], [XR + 0.6, 0.1, 0], buff=0, color=WHITE, stroke_width=3)
        I2_ = atome("Zn", ZN_MET, r=0.34, fs=22, charge="2+").move_to([XR + 1.25, 0.1, 0])
        E2_ = VGroup(electron_(0.12), electron_(0.12)).arrange(DOWN, buff=0.2).move_to(I2_)
        TX2 = txm("Le réducteur $\\mathrm{Zn}$ est oxydé en $\\mathrm{Zn^{2+}}$", 26, WHITE, w=5.8).move_to(
            [XR, -0.85, 0])
        TX2[1].set_color(RD_)
        TX2[3].set_color(OX_)
        self.p(FadeIn(AT2), rt=0.4)
        self.p(GrowArrow(FLO), TransformFromCopy(AT2, I2_), FadeIn(E2_), FadeIn(TX2), rt=1.0)
        self.p(E2_.animate.shift(RIGHT * 0.9 + UP * 0.1).scale(1.2), rt=0.8)
        # le piège
        self.at(T["piege"])
        PG = tx("Attention au piège !", 32, WHITE, bold=True).move_to([0, -1.85, 0])
        self.apparait(PG, rt=0.5)
        self.eclair(PG, rt=0.8)
        self.at(T["piege2"])
        PG2 = VGroup(MarkupText('L\'<span fgcolor="%s">oxydant</span> subit une <b>réduction</b>' % OX_, font_size=30,
                                color=WHITE),
                     MarkupText('le <span fgcolor="%s">réducteur</span> subit une <b>oxydation</b>' % RD_,
                                font_size=30, color=WHITE)).arrange(DOWN, buff=0.15).move_to([0, -2.75, 0])
        self.p(FadeIn(PG2[0], shift=UP * 0.1), rt=0.7)
        self.at(T["piege2"] + 3.2)
        self.p(FadeIn(PG2[1], shift=UP * 0.1), rt=0.7)

        # ---------- 3 · Couple oxydant-réducteur ----------
        self.at(T["couple"] - 1.1)
        self.vider(rt=0.5)
        self.set_q("3 · Couple oxydant-réducteur")
        self.at(T["couple"])
        TC = tx("Couple oxydant-réducteur", 38, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TC), rt=0.5)
        self.at(T["transforment"])
        PI_ = np.array([-2.4, 1.5, 0])
        PA_ = np.array([2.4, 1.5, 0])
        ION_C = atome("Cu", CU_ION, r=0.36, fs=24, charge="2+").move_to(PI_)
        ATO_C = atome("Cu", CU_MET, r=0.36, fs=24).move_to(PA_)
        ARC_H = CurvedArrow(PI_ + RIGHT * 0.5 + UP * 0.15, PA_ + LEFT * 0.5 + UP * 0.15, angle=-PI / 3, color=WHITE,
                            stroke_width=3)
        ARC_B = CurvedArrow(PA_ + LEFT * 0.5 + DOWN * 0.15, PI_ + RIGHT * 0.5 + DOWN * 0.15, angle=-PI / 3,
                            color=WHITE, stroke_width=3)
        LH = txm("gain de 2 $e^-$", 24, EL_).next_to(ARC_H, UP, buff=0.08)
        LB = txm("perte de 2 $e^-$", 24, EL_).next_to(ARC_B, DOWN, buff=0.08)
        self.p(FadeIn(ION_C), FadeIn(ATO_C), rt=0.6)
        CHEM_H = ArcBetweenPoints(PI_ + RIGHT * 0.5 + UP * 0.15, PA_ + LEFT * 0.5 + UP * 0.15, angle=-PI / 3)
        EC = electron_(0.12).move_to(CHEM_H.get_start())
        self.p(Create(ARC_H), FadeIn(LH), rt=0.8)
        self.p(MoveAlongPath(EC, CHEM_H), Indicate(ATO_C, color=HL, scale_factor=1.25), rt=1.4)
        self.remove(EC)
        CHEM_B = ArcBetweenPoints(PA_ + LEFT * 0.5 + DOWN * 0.15, PI_ + RIGHT * 0.5 + DOWN * 0.15, angle=-PI / 3)
        EC2 = electron_(0.12).move_to(CHEM_B.get_start())
        self.p(Create(ARC_B), FadeIn(LB), rt=0.8)
        self.p(MoveAlongPath(EC2, CHEM_B), Indicate(ION_C, color=HL, scale_factor=1.25), rt=1.4)
        self.remove(EC2)
        self.at(T["conjugues"])
        LCJ = tx("conjugués", 28, WHITE, bold=True).move_to([0, 1.5, 0])
        self.apparait(LCJ, rt=0.5)
        self.at(T["note"])
        NC = eqx(r"\mathrm{Cu^{2+}}", "/", r"\mathrm{Cu}", fs=96, couleurs={0: OX_, 2: RD_}).move_to([0, -1.0, 0])
        self.p(TransformFromCopy(ION_C, NC[0]), FadeIn(NC[1]), TransformFromCopy(ATO_C, NC[2]), rt=1.2)
        LOX = tx("Ox", 30, OX_, bold=True).next_to(NC[0], UP, buff=0.2)
        LRD = tx("Red", 30, RD_, bold=True).next_to(NC[2], UP, buff=0.2)
        self.at(T["convention"])
        CVN = MarkupText('Toujours l\'<span fgcolor="%s">oxydant</span> à gauche, le <span fgcolor="%s">réducteur</span>'
                         ' à droite' % (OX_, RD_), font_size=30, color=WHITE).move_to([0, -2.05, 0])
        self.p(FadeIn(LOX), FadeIn(LRD), FadeIn(CVN), rt=0.8)
        self.designer(LOX, rt=0.7)
        self.designer(LRD, rt=0.7)
        self.at(T["zn_couple"])
        NZ = eqx(r"\mathrm{Zn^{2+}}", "/", r"\mathrm{Zn}", fs=96, couleurs={0: OX_, 2: RD_}).move_to([3.2, -1.0, 0])
        self.p(VGroup(NC, LOX, LRD).animate.shift(LEFT * 3.2), FadeIn(NZ, shift=LEFT * 0.3), rt=1.0)
        self.at(T["autres"])
        self.p(FadeOut(CVN), rt=0.4)
        AUT = tx("Autres couples à connaître", 26, SOFT).move_to([0, -2.05, 0])
        self.p(FadeIn(AUT), rt=0.4)
        COUPLES = VGroup(*[eqx(o, "/", r, fs=52, couleurs={0: OX_, 2: RD_}) for o, r in
                           [(r"\mathrm{Fe^{3+}}", r"\mathrm{Fe^{2+}}"), (r"\mathrm{H^+}", r"\mathrm{H_2}"),
                            (r"\mathrm{I_2}", r"\mathrm{I^-}"), (r"\mathrm{MnO_4^-}", r"\mathrm{Mn^{2+}}")]])
        COUPLES.arrange(RIGHT, buff=0.75).move_to([0, -2.85, 0])
        ajuster(COUPLES, 12.4)
        for cle, m in zip(["fe", "h2", "i2", "mno4"], COUPLES):
            self.at(T[cle])
            self.p(FadeIn(m, shift=UP * 0.15), rt=0.5)

        # ---------- 4 · Demi-équation électronique ----------
        self.at(T["demi"] - 1.1)
        self.vider(rt=0.5)
        self.set_q("4 · Demi-équation électronique")
        self.at(T["demi"])
        TD = tx("Demi-équation électronique", 38, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TD), rt=0.5)
        self.at(T["ox_n"])
        GEN = eqx(r"\mathrm{Ox}", "+", "n", r"\,e^-", "=", r"\mathrm{Red}", fs=88,
                  couleurs={0: OX_, 2: EL_, 3: EL_, 5: RD_}).move_to([0, 1.6, 0])
        self.p(Write(GEN), rt=1.5)
        self.at(T["n"])
        LN = tx("nombre d'électrons échangés", 24, SOFT).next_to(GEN[2:4], DOWN, buff=0.25)
        self.p(FadeIn(LN), rt=0.4)
        self.designer(GEN[2], EL_, echelle=1.3, rt=0.9)
        self.at(T["cu_ex"])
        LEX = txm("Couple $\\mathrm{Cu^{2+}}$ / $\\mathrm{Cu}$ :", 26, SOFT).move_to([-4.6, -0.35, 0])
        self.p(FadeOut(LN), FadeIn(LEX), rt=0.5)
        self.at(T["cu_eq"])
        EXC = eqx(r"\mathrm{Cu^{2+}}", "+", "2", r"\,e^-", "=", r"\mathrm{Cu}", fs=88,
                  couleurs={0: OX_, 2: EL_, 3: EL_, 5: RD_}).move_to([0.9, -0.35, 0])
        self.p(*[TransformFromCopy(GEN[i], EXC[i], path_arc=-30 * DEGREES) for i in range(6)], rt=1.5)
        # conservation des éléments et des charges
        self.at(T["conserv"])
        XG = EXC[0:4].get_center()[0]
        XD_ = EXC[5].get_center()[0]
        LC1 = tx("Éléments", 28, WHITE, bold=True).move_to([0, -1.55, 0]).align_to([-6.3, 0, 0], LEFT)
        LC2 = tx("Charges", 28, WHITE, bold=True).move_to([0, -2.45, 0]).align_to([-6.3, 0, 0], LEFT)
        self.at(T["elements"])
        self.p(FadeIn(LC1), rt=0.4)
        self.at(T["un_cu"])
        V1G = mx(r"1\ \mathrm{Cu}", WHITE, 44).move_to([XG, -1.55, 0])
        V1D = mx(r"1\ \mathrm{Cu}", WHITE, 44).move_to([XD_, -1.55, 0])
        OK1 = coche().move_to([5.6, -1.55, 0])
        self.p(FadeIn(V1G), FadeIn(V1D), rt=0.5)
        self.p(Create(OK1), rt=0.4)
        self.at(T["charges"])
        self.p(FadeIn(LC2), rt=0.4)
        V2G = mx(r"(+2)+(-2)=0", WHITE, 44).move_to([XG, -2.45, 0])
        self.at(T["charges"] + 1.3)
        self.p(Write(V2G[0]), rt=1.0)
        self.at(T["ch_d"])
        V2D = mx("0", WHITE, 44).move_to([XD_, -2.45, 0])
        self.p(FadeIn(V2D), rt=0.5)
        self.at(T["ch_ok"])
        OK2 = coche().move_to([5.6, -2.45, 0])
        self.p(Create(OK2), rt=0.4)
        # « = » et pas « → » ; les deux sens de lecture
        self.at(T["egal"] - 0.3)
        self.p(FadeOut(VGroup(GEN, LEX, LC1, LC2, V1G, V1D, V2G, V2D, OK1, OK2)), EXC.animate.move_to([0, 1.55, 0]),
               rt=0.8)
        self.designer(EXC[4], echelle=1.6, rt=0.9)
        FAUX = mx(r"\longrightarrow", WHITE, 70).move_to([0, -0.4, 0])
        CRF = Cross(FAUX, stroke_color=DANGER, stroke_width=5).scale(0.8)
        self.p(FadeIn(FAUX), rt=0.3)
        self.p(Create(CRF), rt=0.4)
        self.at(T["libre"])
        LIB = tx("Les électrons n'existent pas à l'état libre en solution", 28, WHITE).move_to([0, -1.1, 0])
        self.apparait(LIB, rt=0.6)
        self.at(T["formelle"])
        FOR = tx("→ une demi-équation est une écriture formelle", 28, WHITE, bold=True).move_to([0, -1.65, 0])
        self.apparait(FOR, rt=0.6)
        self.at(T["deux_sens"])
        Y1, Y2 = 0.8, 0.3
        FR = Arrow([EXC.get_left()[0], Y1, 0], [EXC.get_right()[0], Y1, 0], buff=0, color=WHITE, stroke_width=3)
        LFR = tx("réduction", 26, WHITE).next_to(FR, RIGHT, buff=0.2)
        self.p(VGroup(FAUX, CRF, LIB, FOR).animate.set_opacity(0.3), GrowArrow(FR), FadeIn(LFR), rt=1.0)
        self.at(T["d2g"])
        FO = Arrow([EXC.get_right()[0], Y2, 0], [EXC.get_left()[0], Y2, 0], buff=0, color=WHITE, stroke_width=3)
        LFO = tx("oxydation", 26, WHITE).next_to(FO, LEFT, buff=0.2)
        self.p(GrowArrow(FO), FadeIn(LFO), rt=1.0)
        self.at(T["zinc_ox"])
        LZO = tx("Le zinc est oxydé : on écrit sa demi-équation dans ce sens", 26, WHITE).move_to([0, -2.25, 0])
        self.p(FadeOut(VGroup(FAUX, CRF, LIB, FOR)), FadeIn(LZO), rt=0.6)
        self.at(T["zn_eq"])
        EZN = eqx(r"\mathrm{Zn}", "=", r"\mathrm{Zn^{2+}}", "+", r"2\,e^-", fs=72,
                  couleurs={0: RD_, 2: OX_, 4: EL_}).move_to([0, -3.0, 0])
        self.p(Write(EZN), rt=1.2)

        # ---------- 5 · Ajuster en milieu acide ----------
        self.at(T["acide"] - 1.1)
        self.vider(rt=0.5)
        self.set_q("5 · Milieu acide")
        self.at(T["acide"])
        TAC = tx("Ajuster une demi-équation en milieu acide", 36, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TAC), rt=0.5)
        self.at(T["couple_mn"])
        NMN = eqx(r"\mathrm{MnO_4^-}", "/", r"\mathrm{Mn^{2+}}", fs=80, couleurs={0: OX_, 2: RD_}).move_to([0, 1.55, 0])
        self.p(FadeIn(NMN, shift=UP * 0.15), rt=0.7)
        # vision macroscopique (couleurs) et microscopique (entités)
        self.at(T["couleurs"])
        BV = becher(1.5, 1.6, VIOLET, 0.85, 0.7).move_to([-2.2, -0.6, 0])
        BI = becher(1.5, 1.6, "#DCE8F2", 0.1, 0.7).move_to([2.2, -0.6, 0])
        MV = mol_mno4(0.9).move_to([-4.6, -0.5, 0])
        MI = atome("Mn", MN_C, r=0.3, fs=20, charge="2+").move_to([4.5, -0.5, 0])
        LV = txm("ion permanganate : violet", 22, WHITE).next_to(BV, DOWN, buff=0.25)
        LI = txm("ion manganèse : incolore", 22, WHITE).next_to(BI, DOWN, buff=0.25)
        self.p(FadeIn(BV), FadeIn(LV), FadeIn(MV, scale=0.6), rt=0.9)
        self.p(FadeIn(BI), FadeIn(LI), FadeIn(MI, scale=0.6), rt=0.9)
        self.at(T["quatre"])
        L4E = tx("4 étapes, toujours dans cet ordre", 30, WHITE, bold=True).move_to([0, -2.95, 0])
        self.apparait(L4E, rt=0.6)
        # les 4 étapes
        self.at(T["e1"] - 0.5)
        self.vider(rt=0.5)
        CH = self.puces(["1 · Éléments autres que O et H", "2 · O avec $\\mathrm{H_2O}$", "3 · H avec $\\mathrm{H^+}$",
                         "4 · Charges avec $e^-$"], 2.7)
        EQ = eqx(r"\mathrm{MnO_4^{-}}", "+", r"8\,\mathrm{H^+}", "+", r"5\,e^-", "=", r"\mathrm{Mn^{2+}}", "+",
                 r"4\,\mathrm{H_2O}", fs=64, couleurs={0: OX_, 4: EL_, 6: RD_}).move_to([0, -0.3, 0])
        Y_M = 1.2
        MOD = mol_mno4(0.95).move_to([EQ[0].get_center()[0], Y_M, 0])
        IMN = atome("Mn", MN_C, r=0.27, fs=18, charge="2+").move_to([EQ[6].get_center()[0], Y_M, 0])
        EAUX = VGroup(*[mol_eau(0.95) for _ in range(4)]).arrange_in_grid(2, 2, buff=0.18).move_to(
            [EQ[8].get_center()[0], Y_M, 0])
        HP = VGroup(*[h_plus() for _ in range(8)]).arrange_in_grid(2, 4, buff=0.07).move_to(
            [EQ[2].get_center()[0], Y_M, 0])
        ELS = VGroup(*[electron_(0.12) for _ in range(5)]).arrange(RIGHT, buff=0.1).move_to(
            [EQ[4].get_center()[0], Y_M, 0])
        XG = EQ[0:5].get_center()[0]
        XD_ = EQ[6:9].get_center()[0]
        X_OK = 5.4
        LIG_Y = [-1.45, -1.95, -2.45, -2.95]
        LBL = VGroup(*[tx(s, 26, WHITE, bold=True).move_to([0, y, 0]).align_to([-6.3, 0, 0], LEFT)
                       for s, y in zip(["Mn", "O", "H", "Charges"], LIG_Y)])

        def nb(s, x, y):
            return mx(s, WHITE, 40).move_to([x, y, 0])
        self.at(T["e1"])
        self.p(FadeIn(CH), rt=0.5)
        self.activer(CH, 0)
        self.p(Write(VGroup(EQ[0], EQ[5], EQ[6])), FadeIn(MOD, scale=0.6), FadeIn(IMN, scale=0.6), rt=1.2)
        self.at(T["mn"])
        self.grossir(MOD[0], IMN.animate(rate_func=there_and_back).scale(1.35), f=1.35, rt=0.9)
        self.at(T["mn_ok"])
        MG, MD = nb("1", XG, LIG_Y[0]), nb("1", XD_, LIG_Y[0])
        OKM = coche().move_to([X_OK, LIG_Y[0], 0])
        self.p(FadeIn(LBL[0]), FadeIn(MG), FadeIn(MD), rt=0.5)
        self.p(Create(OKM), rt=0.4)
        # étape 2 : O avec H2O
        self.at(T["e2"])
        self.activer(CH, 1)
        self.at(T["o4"])
        OG, OD = nb("4", XG, LIG_Y[1]), nb("0", XD_, LIG_Y[1])
        self.p(FadeIn(LBL[1]), FadeIn(OG), FadeIn(OD), rt=0.5)
        self.p(*[o.animate(rate_func=there_and_back).scale(1.4) for o in MOD[1]], rt=0.9)
        self.at(T["eau"])
        self.p(*[TransformFromCopy(MOD[1][k][0], EAUX[k][0], path_arc=-50 * DEGREES) for k in range(4)], rt=1.4)
        OD2 = nb("4", XD_, LIG_Y[1])
        OKO = coche().move_to([X_OK, LIG_Y[1], 0])
        self.p(FadeIn(VGroup(*[VGroup(e[1], e[2]) for e in EAUX])), Write(VGroup(EQ[7], EQ[8])),
               FadeTransform(OD, OD2), rt=1.0)
        self.p(Create(OKO), rt=0.4)
        # étape 3 : H avec H+
        self.at(T["e3"])
        self.activer(CH, 2)
        self.at(T["h8"])
        HG, HD = nb("0", XG, LIG_Y[2]), nb("8", XD_, LIG_Y[2])
        HS = VGroup(*[VGroup(e[1], e[2]) for e in EAUX])
        self.p(FadeIn(LBL[2]), FadeIn(HG), FadeIn(HD), rt=0.5)
        self.p(*[h.animate(rate_func=there_and_back).scale(1.6) for e in EAUX for h in (e[1], e[2])], rt=0.9)
        self.at(T["h_plus"])
        HLIST = [h for e in EAUX for h in (e[1], e[2])]
        self.p(*[TransformFromCopy(HLIST[k], HP[k], path_arc=50 * DEGREES) for k in range(8)], rt=1.4)
        HG2 = nb("8", XG, LIG_Y[2])
        OKH = coche().move_to([X_OK, LIG_Y[2], 0])
        self.p(Write(VGroup(EQ[1], EQ[2])), FadeTransform(HG, HG2), rt=0.8)
        self.p(Create(OKH), rt=0.4)
        # étape 4 : charges avec e-
        self.at(T["e4"])
        self.activer(CH, 3)
        self.at(T["ch_h"])
        self.designer(EQ[2], rt=0.8)
        Y_CH = -0.95
        C8 = mx("+8", WHITE, 32).move_to([EQ[2].get_center()[0], Y_CH, 0])
        CM1 = mx("-1", WHITE, 32).move_to([EQ[0].get_center()[0], Y_CH, 0])
        C2 = mx("+2", WHITE, 32).move_to([EQ[6].get_center()[0], Y_CH, 0])
        C0 = mx("0", WHITE, 32).move_to([EQ[8].get_center()[0], Y_CH, 0])
        self.at(T["ch_p8"])
        self.p(FadeIn(C8, shift=UP * 0.1), rt=0.5)
        self.at(T["ch_m1"])
        self.p(FadeIn(CM1, shift=UP * 0.1), rt=0.5)
        self.at(T["total7"])
        QG = nb("+7", XG, LIG_Y[3])
        self.p(FadeIn(LBL[3]), FadeIn(QG), rt=0.6)
        self.at(T["droite"])
        self.p(FadeIn(C2, shift=UP * 0.1), FadeIn(C0, shift=UP * 0.1), rt=0.6)
        self.at(T["total2"])
        QD = nb("+2", XD_, LIG_Y[3])
        self.p(FadeIn(QD), rt=0.5)
        self.at(T["passer"])
        self.designer(QG, rt=0.7)
        self.designer(QD, rt=0.7)
        self.at(T["cinq"])
        C5 = mx("-5", EL_, 32).move_to([EQ[4].get_center()[0], Y_CH, 0])
        self.p(LaggedStart(*[FadeIn(e, scale=0.3) for e in ELS], lag_ratio=0.15), Write(VGroup(EQ[3], EQ[4])),
               FadeIn(C5), rt=1.3)
        QG2 = nb("+2", XG, LIG_Y[3])
        OKQ = coche().move_to([X_OK, LIG_Y[3], 0])
        self.p(FadeTransform(QG, QG2), rt=0.6)
        self.p(Create(OKQ), rt=0.4)
        # la demi-équation ajustée
        self.at(T["resultat"])
        CADRE = SurroundingRectangle(EQ, color=RES, buff=0.2, corner_radius=0.1, stroke_width=4)
        self.p(FadeOut(VGroup(C8, CM1, C2, C0, C5)), Create(CADRE), rt=0.8)
        self.eclair(EQ, rt=1.0)
        # dernière vérification
        self.at(T["verif"])
        self.p(FadeOut(CH), rt=0.4)
        TV = tx("Dernière vérification", 34, WHITE, bold=True).move_to(UP * 2.7)
        self.p(FadeIn(TV), rt=0.5)
        for cle, grp in [("v_mn", VGroup(LBL[0], MG, MD, OKM)), ("v_o", VGroup(LBL[1], OG, OD2, OKO)),
                         ("v_h", VGroup(LBL[2], HG2, HD, OKH)), ("v_ch", VGroup(LBL[3], QG2, QD, OKQ))]:
            self.at(T[cle])
            self.designer(grp, rt=0.9)
        self.at(T["conserve"])
        TCS = tx("Tout est conservé !", 34, RES, bold=True).move_to(UP * 2.7)
        self.p(FadeTransform(TV, TCS), rt=0.6)

        # ---------- 6 · Réaction d'oxydo-réduction ----------
        self.at(T["reaction"] - 1.2)
        self.vider(rt=0.5)
        self.set_q("6 · Équation de la réaction")
        self.at(T["reaction"])
        TRX = tx("Équation de la réaction", 38, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TRX), rt=0.5)
        self.at(T["def"])
        DEF = VGroup(MarkupText('Transfert d\'électrons entre le <span fgcolor="%s">réducteur</span> d\'un couple'
                                % RD_, font_size=30, color=WHITE),
                     MarkupText('et l\'<span fgcolor="%s">oxydant</span> d\'un autre couple' % OX_, font_size=30,
                                color=WHITE)).arrange(DOWN, buff=0.12).move_to([0, 1.8, 0])
        self.apparait(DEF, rt=0.8)
        self.at(T["ox1"])
        GR = eqx(r"\mathrm{Ox_1}", "+", r"\mathrm{Red_2}", r"\longrightarrow", r"\mathrm{Red_1}", "+",
                 r"\mathrm{Ox_2}", fs=88, couleurs={0: OX_, 2: RD_, 4: RD_, 6: OX_}).move_to([0, -0.1, 0])
        self.p(Write(GR[0:3]), rt=1.0)
        self.at(T["red2"])
        FE = CurvedArrow(GR[2].get_top() + UP * 0.1, GR[0].get_top() + UP * 0.1, angle=PI / 2.5, color=EL_,
                         stroke_width=4)
        LFE = txm("$e^-$", 30, EL_).next_to(FE, UP, buff=0.05)
        self.p(Create(FE), FadeIn(LFE), rt=0.9)
        self.at(T["red1"])
        self.p(Write(GR[3:7]), rt=1.2)
        yb = GR.get_bottom()[1]

        def crochet(i, j, dy, lab):
            a, b = GR[i].get_bottom()[0], GR[j].get_bottom()[0]
            v = VMobject(stroke_color=GRIS2, stroke_width=2.5)
            v.set_points_as_corners([[a, yb - 0.1, 0], [a, yb - dy, 0], [b, yb - dy, 0], [b, yb - 0.1, 0]])
            t = tx(lab, 22, SOFT).next_to([(a + b) / 2, yb - dy, 0], DOWN, buff=0.08)
            return VGroup(v, t)
        CR1 = crochet(0, 4, 0.35, "couple 1")
        CR2 = crochet(2, 6, 0.95, "couple 2")
        self.p(Create(CR1[0]), FadeIn(CR1[1]), rt=0.7)
        self.p(Create(CR2[0]), FadeIn(CR2[1]), rt=0.7)
        LAPS = txm("$\\mathrm{Ox_1}$ réagit avec $\\mathrm{Red_2}$ : ils donnent $\\mathrm{Red_1}$ et $\\mathrm{Ox_2}$",
                   28, WHITE).move_to([0, -2.9, 0])
        self.p(FadeIn(LAPS), rt=0.6)
        # la méthode en 4 temps : étapes en pastilles (même police pour toutes), équations alignées à gauche
        self.at(T["methode"] - 0.3)
        self.vider(rt=0.5)
        TME = tx("La méthode en 4 temps", 38, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TME), rt=0.5)
        self.at(T["t1"])
        ETP = self.puces(["1 · Réactifs", "2 · Demi-équations", "3 · Autant d'$e^-$ cédés que captés",
                          "4 · Addition"], 2.75)
        self.p(FadeOut(TME), FadeIn(ETP), rt=0.5)
        self.activer(ETP, 0)
        self.at(T["t1_ex"])
        IC_O = atome("Cu", CU_ION, r=0.32, fs=22, charge="2+").move_to([-2.4, 1.75, 0])
        IC_R = atome("Zn", ZN_MET, r=0.32, fs=22).move_to([1.4, 1.75, 0])
        LIO = tx("oxydant", 26, OX_).next_to(IC_O, RIGHT, buff=0.25)
        LIR = tx("réducteur", 26, RD_).next_to(IC_R, RIGHT, buff=0.25)
        self.p(FadeIn(IC_O, scale=0.6), FadeIn(LIO), FadeIn(IC_R, scale=0.6), FadeIn(LIR), rt=0.8)
        self.at(T["t2"])
        self.activer(ETP, 1)
        X_L = -3.6                                   # bord gauche commun des équations
        E1 = eqx(r"\mathrm{Cu^{2+}}", "+", r"2\,e^-", "=", r"\mathrm{Cu}", fs=60, couleurs={0: OX_, 2: EL_, 4: RD_})
        E1.move_to([0, 0.85, 0]).align_to([X_L, 0, 0], LEFT)
        E2 = eqx(r"\mathrm{Zn}", "=", r"\mathrm{Zn^{2+}}", "+", r"2\,e^-", fs=60, couleurs={0: RD_, 2: OX_, 4: EL_})
        E2.move_to([0, 0.1, 0]).align_to([X_L, 0, 0], LEFT)
        X_LAB = max(E1.get_right()[0], E2.get_right()[0]) + 0.6
        self.at(T["t2_eq"])
        self.p(Write(E1), rt=1.2)
        self.at(T["t2_zn"])
        self.p(Write(E2), rt=1.2)
        self.at(T["t3"])
        self.activer(ETP, 2)
        self.at(T["t3_ici"])
        LCA = txm("2 $e^-$ captés", 26, WHITE).move_to([0, 0.85, 0]).align_to([X_LAB, 0, 0], LEFT)
        LCE = txm("2 $e^-$ cédés", 26, WHITE).move_to([0, 0.1, 0]).align_to([X_LAB, 0, 0], LEFT)
        self.p(FadeIn(LCA), FadeIn(LCE), rt=0.6)
        self.p(Indicate(E1[2], color=EL_, scale_factor=1.2), Indicate(E2[4], color=EL_, scale_factor=1.2), rt=0.9)
        self.at(T["t3_ok"])
        LOK = tx("2 = 2 : pas besoin de multiplier", 26, WHITE).move_to([0, -0.42, 0]).align_to([X_L, 0, 0], LEFT)
        self.apparait(LOK, rt=0.5)
        self.at(T["t4"])
        self.activer(ETP, 3)
        BAR = Line([X_L - 0.2, -0.85, 0], [X_LAB + 2.4, -0.85, 0], color=GRIS2, stroke_width=2)
        SUM = eqx(r"\mathrm{Cu^{2+}}", "+", r"2\,e^-", "+", r"\mathrm{Zn}", "=", r"\mathrm{Cu}", "+",
                  r"\mathrm{Zn^{2+}}", "+", r"2\,e^-", fs=60, couleurs={0: OX_, 2: EL_, 4: RD_, 6: RD_, 8: OX_, 10: EL_})
        ajuster(SUM, 9.8)
        SUM.move_to([0, -1.4, 0]).align_to([X_L, 0, 0], LEFT)
        self.p(Create(BAR), TransformFromCopy(E1[0], SUM[0]), TransformFromCopy(E1[1], SUM[1]),
               TransformFromCopy(E1[2], SUM[2]), TransformFromCopy(E1[3], SUM[5]), TransformFromCopy(E1[4], SUM[6]),
               TransformFromCopy(E2[0], SUM[4]), TransformFromCopy(E2[2], SUM[8]), TransformFromCopy(E2[3], SUM[9]),
               TransformFromCopy(E2[4], SUM[10]), FadeIn(SUM[3]), FadeIn(SUM[7]), rt=1.3)
        self.at(T["s_elim"])
        self.barrer(SUM[2], SUM[10], rt=0.8)
        self.at(T["res_eq"])
        FIN = eqx(r"\mathrm{Cu^{2+}}", "+", r"\mathrm{Zn}", r"\longrightarrow", r"\mathrm{Cu}", "+", r"\mathrm{Zn^{2+}}",
                  fs=64, couleurs={0: OX_, 2: RD_, 4: RD_, 6: OX_})
        FIN.move_to([0, -2.3, 0]).align_to([X_L, 0, 0], LEFT)
        CFIN = SurroundingRectangle(FIN, color=RES, buff=0.18, corner_radius=0.1, stroke_width=4)
        self.p(Write(FIN), rt=1.2)
        self.p(Create(CFIN), rt=0.6)
        self.eclair(FIN, rt=0.9)
        self.at(T["verif_eq"])
        VER = row(txm("$\\mathrm{Cu}$ : 1 et 1", 24, WHITE), txm("$\\mathrm{Zn}$ : 1 et 1", 24, WHITE),
                  tx("charges : +2 et +2", 24, WHITE), buff=0.6)
        VER.next_to(CFIN, DOWN, buff=0.18).align_to(CFIN, LEFT)
        OKF = coche(s=0.8).next_to(VER, RIGHT, buff=0.25)
        self.p(FadeIn(VER), rt=0.8)
        self.p(Create(OKF), rt=0.4)
        # si les nombres d'électrons diffèrent
        self.at(T["diff"] - 0.6)
        self.vider(rt=0.5)
        self.at(T["diff"])
        TDF = tx("Si les nombres d'électrons diffèrent", 36, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TDF), rt=0.5)
        G5 = VGroup(*[electron_(0.13) for _ in range(5)]).arrange(RIGHT, buff=0.15).move_to([-2.6, 1.75, 0])
        G1 = electron_(0.13).move_to([2.2, 1.75, 0])
        L5 = tx("captés", 24, SOFT).next_to(G5, DOWN, buff=0.15)
        L1_ = tx("cédé", 24, SOFT).next_to(G1, DOWN, buff=0.15)
        self.at(T["diff"] + 2.6)
        self.p(FadeIn(G5, lag_ratio=0.2), FadeIn(L5), FadeIn(G1), FadeIn(L1_), rt=1.0)
        G1b = VGroup(*[electron_(0.13) for _ in range(5)]).arrange(RIGHT, buff=0.15).move_to([2.6, 1.75, 0])
        X5 = mx(r"\times 5", WHITE, 44).next_to(G1b, RIGHT, buff=0.3)
        self.at(T["diff"] + 4.6)
        self.p(FadeIn(X5), *[TransformFromCopy(G1, g) for g in G1b], FadeOut(G1), L1_.animate.next_to(G1b, DOWN, buff=0.15),
               rt=1.0)
        EGAL = mx("=", WHITE, 52).move_to([0, 1.75, 0])
        self.p(FadeIn(EGAL), rt=0.4)
        self.at(T["general"])
        H1 = eqx(r"\mathrm{Ox_1}", "+", r"n_1\,e^-", "=", r"\mathrm{Red_1}", fs=56, couleurs={0: OX_, 2: EL_, 4: RD_})
        H1.move_to([0, 0.45, 0]).align_to([-4.2, 0, 0], LEFT)
        H2 = eqx(r"\mathrm{Red_2}", "=", r"\mathrm{Ox_2}", "+", r"n_2\,e^-", fs=56, couleurs={0: RD_, 2: OX_, 4: EL_})
        H2.move_to([0, -0.4, 0]).align_to([-4.2, 0, 0], LEFT)
        X_M = max(H1.get_right()[0], H2.get_right()[0]) + 0.8
        M1 = mx(r"(\times\, n_2)", SOFT, 44).move_to([0, 0.45, 0]).align_to([X_M, 0, 0], LEFT)
        M2 = mx(r"(\times\, n_1)", SOFT, 44).move_to([0, -0.4, 0]).align_to([X_M, 0, 0], LEFT)
        self.p(Write(H1), rt=1.0)
        self.at(T["general"] + 4.2)
        self.designer(H1[2], EL_, rt=0.8)
        self.at(T["general"] + 7.6)
        self.p(Write(H2), rt=1.0)
        self.designer(H2[4], EL_, rt=0.8)
        self.p(FadeIn(M1, shift=LEFT * 0.2), FadeIn(M2, shift=LEFT * 0.2), rt=0.6)
        self.at(T["formule"])
        FORM = eqx("n_2", r"\,\mathrm{Ox_1}", "+", "n_1", r"\,\mathrm{Red_2}", r"\longrightarrow", "n_2",
                   r"\,\mathrm{Red_1}", "+", "n_1", r"\,\mathrm{Ox_2}", fs=64, couleurs={1: OX_, 4: RD_, 7: RD_, 10: OX_})
        FORM.move_to([0, -1.55, 0])
        self.p(Write(FORM), rt=4.0)
        CFO = SurroundingRectangle(FORM, color=BOX, buff=0.2, corner_radius=0.1, stroke_width=4)
        self.p(Create(CFO), rt=0.6)
        self.at(T["jamais"])
        JAM = txm("Jamais d'électrons $e^-$ dans l'équation de la réaction", 30, WHITE).move_to([0, -2.85, 0])
        self.apparait(JAM, rt=0.6)
        self.eclair(JAM, rt=1.0)

        # ---------- 7 · Au laboratoire et au quotidien (vision macroscopique) ----------
        self.at(T["labo"] - 1.1)
        self.vider(rt=0.5)
        self.set_q("7 · Au labo et au quotidien")
        self.at(T["labo"])
        TLB = tx("Comment repérer une oxydo-réduction ?", 36, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TLB), rt=0.5)
        XS = [-4.8, -1.6, 1.6, 4.8]
        Y_IC, Y_CAP = 0.75, -0.95
        self.at(T["couleur"])
        TUBES = VGroup(*[tube_essai(1.3, 0.16, c, op, 0.62) for c, op in [(CU_ION, 0.8), (VIOLET, 0.85),
                                                                             (I2_C, 0.85)]]).arrange(RIGHT, buff=0.35)
        TUBES.move_to([XS[0], Y_IC + 0.1, 0])
        CAP1 = tx("Changement de couleur", 24, WHITE, bold=True, w=3.0).move_to([XS[0], Y_CAP, 0])
        self.p(FadeIn(TUBES, lag_ratio=0.2), FadeIn(CAP1), rt=0.9)
        self.at(T["ex_coul"])
        LTU = VGroup(*[mx(s, SOFT, 26).next_to(t, DOWN, buff=0.12) for s, t in
                       zip([r"\mathrm{Cu^{2+}}", r"\mathrm{MnO_4^-}", r"\mathrm{I_2}"], TUBES)])
        self.p(LaggedStart(*[FadeIn(l) for l in LTU], lag_ratio=0.4), rt=1.4)
        self.at(T["depot"])
        LM = lame_zinc(1.7, 0.26).move_to([XS[1], Y_IC, 0])
        DM = depot(LM[0], LM.get_bottom()[1] + 0.05, LM.get_center()[1] + 0.2)
        CAP2 = tx("Dépôt métallique", 24, WHITE, bold=True, w=3.0).move_to([XS[1], Y_CAP, 0])
        self.p(FadeIn(LM), rt=0.4)
        self.p(FadeIn(DM), FadeIn(CAP2), rt=0.8)
        self.at(T["gaz"])
        H = self.horloge()
        TG = tube_essai(1.7, 0.22, "#DCE8F2", 0.22, 0.65).move_to([XS[2], Y_IC, 0])
        y_b, y_h = TG[0].get_bottom()[1] + 0.1, TG[0].get_top()[1] - 0.05
        BUL = VGroup()
        for k in range(7):
            b = Circle(radius=0.04 + 0.012 * (k % 3), stroke_color=WHITE, stroke_width=1.5)
            dx = (-0.08, 0.06, -0.02, 0.09, -0.07, 0.03, 0.0)[k]
            b.add_updater(lambda m, k=k, dx=dx: m.move_to(
                [XS[2] + dx, y_b + ((H.get_value() * 0.55 + k / 7) % 1) * (y_h - y_b), 0]))
            BUL.add(b)
        CAP3 = tx("Dégagement gazeux", 24, WHITE, bold=True, w=3.0).move_to([XS[2], Y_CAP, 0])
        self.p(FadeIn(TG), FadeIn(BUL), FadeIn(CAP3), rt=0.8)
        self.at(T["test"])
        TT_ = tube_essai(1.7, 0.22, "#DCE8F2", 0.22, 0.6).move_to([XS[3], Y_IC, 0])
        PT = precipite(TT_)
        CAP4 = tx("Test d'ions", 24, WHITE, bold=True, w=3.0).move_to([XS[3], Y_CAP, 0])
        DET4 = VGroup(txm("$\\mathrm{Zn^{2+}}$ + soude :", 22, SOFT), tx("précipité blanc", 22, SOFT)).arrange(
            DOWN, buff=0.06).next_to(CAP4, DOWN, buff=0.15)
        self.p(FadeIn(TT_), FadeIn(CAP4), rt=0.5)
        self.p(LaggedStart(*[FadeIn(d, scale=0.3) for d in PT], lag_ratio=0.05), FadeIn(DET4), rt=1.5)
        # au quotidien
        self.at(T["quotidien"] - 0.3)
        for b in BUL:
            b.clear_updaters()
        H.clear_updaters()
        self.vider(rt=0.5)
        TQ = tx("Partout autour de nous", 36, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TQ), rt=0.5)
        self.at(T["corrosion"])
        IC1 = clou(1.8).move_to([XS[0], Y_IC, 0])
        Q1 = VGroup(tx("Corrosion", 26, WHITE, bold=True),
                    MarkupText('le métal (<span fgcolor="%s">réducteur</span>)' % RD_, font_size=22, color=SOFT),
                    tx("est oxydé", 22, SOFT)).arrange(DOWN, buff=0.08).move_to([XS[0], Y_CAP - 0.3, 0])
        self.p(FadeIn(IC1, shift=UP * 0.15), FadeIn(Q1), rt=0.8)
        self.at(T["antisept"])
        IC2 = VGroup(flacon(r"\mathrm{H_2O_2}"), flacon(r"\mathrm{I_2}")).arrange(RIGHT, buff=0.3).move_to([XS[1], Y_IC, 0])
        Q2 = VGroup(tx("Antiseptiques", 26, WHITE, bold=True),
                    txm("eau oxygénée, diiode $\\mathrm{I_2}$", 22, SOFT, w=3.0),
                    tx("oxydants", 22, OX_)).arrange(DOWN, buff=0.08).move_to([XS[1], Y_CAP - 0.3, 0])
        self.p(FadeIn(IC2, shift=UP * 0.15), FadeIn(Q2), rt=0.8)
        self.at(T["vitc"])
        IC3 = orange_tr(0.6).move_to([XS[2], Y_IC, 0])
        Q3 = VGroup(tx("Vitamine C", 26, WHITE, bold=True), tx("réducteur", 22, RD_)).arrange(
            DOWN, buff=0.08).move_to([XS[2], Y_CAP - 0.15, 0])
        self.p(FadeIn(IC3, shift=UP * 0.15), FadeIn(Q3), rt=0.8)
        self.at(T["piles"])
        IC4 = pile(1.4).move_to([XS[3], Y_IC, 0])
        Q4 = VGroup(tx("Piles", 26, WHITE, bold=True), tx("transfert d'électrons", 22, EL_)).arrange(
            DOWN, buff=0.08).move_to([XS[3], Y_CAP - 0.15, 0])
        self.p(FadeIn(IC4, shift=UP * 0.15), FadeIn(Q4), rt=0.8)

        # ---------- À retenir : une petite image à côté de chaque idée ----------
        self.at(T["resume"] - 0.6)
        self.vider(rt=0.6)
        self.set_q("À retenir")
        TRE_ = tx("À retenir", 44, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TRE_), rt=0.4)
        X_IC, X_TX = -5.7, -4.9
        i1 = atome("Cu", CU_ION, r=0.26, fs=18, charge="2+")
        ICO1 = VGroup(electron_(0.12).next_to(i1, LEFT, buff=0.12), i1)
        a2 = atome("Zn", ZN_MET, r=0.2, fs=15)
        ICO2 = VGroup(a2, Arrow(a2.get_right(), a2.get_right() + RIGHT * 0.45, buff=0.05, color=WHITE, stroke_width=2,
                                max_tip_length_to_length_ratio=0.35),
                      atome("Zn", ZN_MET, r=0.24, fs=18, charge="2+").next_to(a2, RIGHT, buff=0.55))
        ICO3 = VGroup(atome("Cu", CU_ION, r=0.24, fs=18, charge="2+"), mx(r"\rightleftharpoons", WHITE, 36),
                      atome("Cu", CU_MET, r=0.2, fs=15)).arrange(RIGHT, buff=0.12)
        ICO4 = mol_mno4(0.6)
        e5 = electron_(0.13)
        ICO5 = VGroup(e5, Cross(e5, stroke_color=DANGER, stroke_width=4).scale(2.4))
        ICO6 = coche(s=1.4)
        R1 = MarkupText('Un <span fgcolor="%s">oxydant</span> capte des électrons, un <span fgcolor="%s">réducteur</span>'
                        ' en cède' % (OX_, RD_), font_size=28, color=WHITE)
        R2 = MarkupText('L\'<span fgcolor="%s">oxydant</span> est réduit, le <span fgcolor="%s">réducteur</span> est oxydé'
                        % (OX_, RD_), font_size=28, color=WHITE)
        R3 = row(tx("Couple Ox / Red :", 28, WHITE),
                 eqx(r"\mathrm{Ox}", "+", r"n\,e^-", "=", r"\mathrm{Red}", fs=44, couleurs={0: OX_, 2: EL_, 4: RD_}),
                 buff=0.3)
        R4 = txm("Milieu acide : éléments, puis O avec $\\mathrm{H_2O}$, H avec $\\mathrm{H^+}$, charges avec $e^-$", 28,
                 WHITE, w=11.4)
        R5 = tx("Autant d'électrons cédés que captés, aucun électron dans l'équation", 28, WHITE, w=11.4)
        R6 = tx("Toujours vérifier la conservation des éléments et des charges", 28, WHITE, w=11.4)
        LIGNES_R = []
        for i, (ic, r) in enumerate([(ICO1, R1), (ICO2, R2), (ICO3, R3), (ICO4, R4), (ICO5, R5), (ICO6, R6)]):
            y = 2.0 - 0.85 * i
            ajuster(ic, 0.95, 0.6)
            ic.move_to([X_IC, y, 0])
            ajuster(r, 11.4, 0.75)
            r.move_to([0, y, 0]).align_to([X_TX, 0, 0], LEFT)
            LIGNES_R.append(VGroup(ic, r))
        for cle, ligne in zip(["r_ox", "r_reduit", "r_couple", "r_acide", "r_eq", "r_verif"], LIGNES_R):
            self.at(T[cle])
            self.p(FadeIn(ligne[0], scale=0.6), FadeIn(ligne[1], shift=RIGHT * 0.2), rt=0.6)
        self.designer(LIGNES_R[5][1], rt=0.9)
        # Fin : marge de 10 s après la fin du SRT, à couper au montage
        self.at(T["fin_audio"])
        self.pause(10.0)
