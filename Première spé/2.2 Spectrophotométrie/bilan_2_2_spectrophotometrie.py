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


# =====================================================================
#  Gestes inspirés de 3Blue1Brown (voir style-3b1b.md)
# =====================================================================
def contour(m, w=5):
    """Contour sombre derrière un texte posé sur un graphe ou un dessin (lisibilité)."""
    m.set_stroke(BLACK, width=w, background=True)
    return m




# =====================================================================
#  VIDÉO : bilan du chapitre 2.2 (Première spé) – Spectrophotométrie
#  Calée sur le SRT de l'enregistrement (6 min 47 s).
#  Charte style-3b1b.md : blanc et gris pour le neutre ; 3 couleurs d'accent seulement :
#  concentration (bleu), volume (vert), absorbance (orange) ; jaune = mises en évidence ;
#  vert vif = résultats ; or = expression littérale. Les lumières et solutions dessinées gardent
#  leurs couleurs réelles (rouge, vert, bleu, magenta…).
# =====================================================================

# ---------- Accents de cette vidéo ----------
CC_ = CONC           # concentrations C, Cm (bleu)
VV_ = VOL            # volumes (vert)
AA_ = "#FF862F"      # absorbance A (orange)
HL = ABSO            # jaune : « regardez ici »
CLAIR = "#E6E8EB"
GRIS2 = "#6B7280"
INK = "#111318"

# ---------- Couleurs réelles (lumières, solutions) ----------
ROUGE = "#FF3B30"
VERT_L = "#34C759"
BLEU_L = "#3A7BFF"
JAUNE_L = "#FFE135"
CYAN_L = "#32D4E6"
MAGENTA_L = "#FF3BD4"
SOL = "#D63AA8"       # solution colorée (magenta) dans les cuves et tubes
EAU_N = "#9ED8F7"

# ---------- Calage sur le SRT (secondes) ----------
T = {
    "titre": 0.71, "objectif": 7.55, "rappels": 13.47,
    "dissol": 17.35, "solution": 19.73, "cm_def": 21.63, "cm_rel": 28.49, "cm_unite": 30.81,
    "c_def": 34.01, "c_rel": 42.73, "c_unite": 45.51,
    "ex": 48.36, "ex_m": 49.74, "ex_v": 53.42, "conv": 56.02, "conv2": 58.92, "conv3": 62.48,
    "lit": 65.80, "an": 71.64, "res": 78.12, "rep": 81.00,
    "dil": 82.58, "prelev": 86.14, "verse": 88.40, "complete": 90.50, "idee": 94.96, "n_cons": 99.62,
    "rel_dil": 104.10, "rel_fiole": 107.60,
    "ex2": 112.76, "ex2_vf": 115.50, "ex2_cf": 117.26, "ex2_q": 119.06, "isole": 120.58,
    "an2": 129.30, "bar2": 136.96, "res2": 139.04, "rep2": 142.54,
    "lumiere": 147.90, "pourquoi": 149.38, "blanche": 152.04, "rvb": 156.68, "superpose": 162.42,
    "traverse": 166.10, "absorbe": 169.56, "arrete": 172.14, "oeil": 176.18, "magenta": 178.82,
    "parait": 181.90,
    "cercle": 186.60, "alternent": 190.72, "melanges": 193.20, "complementaires": 196.16,
    "blanc": 199.32, "vm": 202.38, "bj": 205.32, "rc": 206.80, "regle": 207.66, "trouver": 213.82,
    "spectro": 219.66, "lambda": 223.56, "cuve": 225.60, "mesure_a": 228.02, "plus": 231.22,
    "sans_unite": 234.98,
    "bl": 237.84, "dilue": 243.92, "formule": 249.82, "eps": 257.44, "l": 265.54, "c": 272.10,
    "k": 277.46, "akc": 284.14, "unites": 288.76, "k_unite": 293.14,
    "dosage": 297.82, "etalons": 302.28, "mesures": 305.84, "trace": 308.42, "droite": 311.46,
    "akc2": 315.58, "inconnue": 318.14, "a045": 321.22, "lecture": 326.06, "rejoint": 331.14,
    "calcul": 335.22, "k150": 339.02, "c_lit": 341.04, "c_an": 346.16, "c_res": 351.98, "c_rep": 356.24,
    "gamme": 361.60,
    "resume": 368.96, "r_cm": 370.60, "r_c": 374.30, "r_dil": 377.56, "r_coul": 391.06, "r_bl": 397.20,
    "r_etal": 404.64, "fin_audio": 407.30,
}


# ---------- Dessins 2D ----------
def particules(n, w, h, c=CLAIR, r=0.07, graine=1):
    """n particules réparties au hasard (reproductible) dans un rectangle w × h centré en 0."""
    import random
    rnd = random.Random(graine)
    g = VGroup()
    for _ in range(n):
        g.add(Dot([rnd.uniform(-w / 2 + r, w / 2 - r), rnd.uniform(-h / 2 + r, h / 2 - r), 0], radius=r,
                  color=c))
    return g


def becher(niveau=1.8, c=EAU_N, op=0.35, w=2.2, h=2.6):
    liq = Rectangle(width=w - 0.08, height=niveau, stroke_width=0, fill_color=c, fill_opacity=op)
    liq.move_to([0, -h / 2 + niveau / 2 + 0.04, 0])
    paroi = VGroup(Line([-w / 2, h / 2, 0], [-w / 2, -h / 2, 0]), Line([-w / 2, -h / 2, 0], [w / 2, -h / 2, 0]),
                   Line([w / 2, -h / 2, 0], [w / 2, h / 2, 0])).set_stroke(WHITE, 3)
    return VGroup(liq, paroi)


def _profil(rf, y0, y1, n=60, dr=0.0):
    """Contour fermé d'un objet de révolution vu de face : rf(y) = demi-largeur, de y0 à y1."""
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    droite = [[max(rf(y) - dr, 0.005), y, 0] for y in ys]
    gauche = [[-max(rf(y) - dr, 0.005), y, 0] for y in reversed(ys)]
    return droite + gauche


def fiole_j(c=EAU_N, op=0.35, r=0.85, niveau_col=1.0):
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


def pipette_j(c=EAU_N, op=0.6, h=2.6):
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


def cuve(c=SOL, op=0.45, w=0.9, h=1.5):
    verre = Rectangle(width=w, height=h, stroke_color=WHITE, stroke_width=3)
    liq = Rectangle(width=w - 0.08, height=h * 0.78, stroke_width=0, fill_color=c, fill_opacity=op)
    liq.align_to(verre, DOWN).shift(UP * 0.04)
    return VGroup(liq, verre)


def tube_essai(c=SOL, op=0.5, h=1.5, w=0.42):
    corps = RoundedRectangle(corner_radius=w / 2 - 0.01, width=w, height=h, stroke_color=WHITE, stroke_width=2.5)
    liq = RoundedRectangle(corner_radius=w / 2 - 0.06, width=w - 0.1, height=h * 0.6, stroke_width=0,
                           fill_color=c, fill_opacity=op)
    liq.move_to(corps.get_bottom() + UP * (h * 0.3 + 0.05))
    return VGroup(liq, corps)


def oeil(s=1.0):
    contour_ = VGroup(ArcBetweenPoints(LEFT * 0.6, RIGHT * 0.6, angle=-PI / 2),
                      ArcBetweenPoints(LEFT * 0.6, RIGHT * 0.6, angle=PI / 2)).set_stroke(WHITE, 3)
    iris = Circle(radius=0.2, stroke_width=0, fill_color=GRIS2, fill_opacity=1)
    pup = Circle(radius=0.09, stroke_width=0, fill_color=BLACK, fill_opacity=1)
    return VGroup(contour_, iris, pup).scale(s)


def rayon(debut, fin, c, w=8):
    return Line(debut, fin, color=c, stroke_width=w)


def lignes(*textes, fs=30, c=WHITE, w=LARGEUR, buff=0.14):
    return VGroup(*[tx(t, fs, c, w=w) for t in textes]).arrange(DOWN, aligned_edge=LEFT, buff=buff)


def axes2(xr, yr, xl, yl, centre):
    a = Axes(x_range=xr, y_range=yr, x_length=xl, y_length=yl, tips=True,
             axis_config={"color": GRIS2, "stroke_width": 2, "include_ticks": False})
    a.move_to(centre)
    return a


def carte_donnees(*lignes_m, titre="Données"):
    g = VGroup(*lignes_m).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
    b = SurroundingRectangle(g, color=GRIS2, buff=0.25, corner_radius=0.12, stroke_width=2)
    t = tx(titre, 22, SOFT).next_to(b, UP, buff=0.08).align_to(b, LEFT)
    return VGroup(g, b, t)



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
        q.arrange(DOWN, aligned_edge=LEFT, buff=0.14).to_edge(UP, buff=0.78).to_edge(LEFT, buff=0.45)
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
        """Souligne le mot ou la formule clé (le trait reste ; l'effacer avec le reste de la page)."""
        u = Underline(m, color=c, buff=0.06, stroke_width=3)
        self.p(Create(u), rt=rt)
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

    def deduire_formes(self, ancienne, nouvelle, *extra, rt=1.2):
        """Formule réorganisée : les symboles identiques glissent à leur nouvelle place (fractions comprises)."""
        self.p(TransformMatchingShapes(ancienne, nouvelle, path_arc=-20 * DEGREES), *extra, rt=rt)

    def construct(self):
        self.t = 0.0
        self.hdr_q = None
        self.cur_q = None
        self.sous_titre = None
        self.hdr_ex = tx("Chapitre 2.2 · Spectrophotométrie", 22, SOFT).to_corner(UL, buff=0.35)

        # ---------- Titre et objectif ----------
        self.at(T["titre"])
        TIT = VGroup(tx("Bilan · Chapitre 2.2", 32, SOFT),
                     tx("Spectrophotométrie", 72, WHITE, bold=True)).arrange(DOWN, buff=0.3)
        self.p(FadeIn(TIT, shift=UP * 0.2, lag_ratio=0.1), rt=1.5)
        self.at(T["objectif"] - 0.6)
        self.p(FadeOut(TIT), FadeIn(self.hdr_ex), rt=0.6)
        self.at(T["objectif"])
        OBJ = VGroup(tx("Objectif", 30, SOFT),
                     row(tx("Trouver la concentration", 42, WHITE, bold=True), mx("C", CC_, 64), buff=0.3),
                     tx("d'une espèce colorée", 42, WHITE, bold=True),
                     tx("grâce à la lumière qu'elle absorbe", 36, WHITE)).arrange(DOWN, buff=0.3).move_to(UP * 0.4)
        self.p(LaggedStart(*[FadeIn(l, shift=UP * 0.15) for l in OBJ], lag_ratio=0.35), rt=2.5)
        self.at(T["rappels"])
        RAP = tx("D'abord : rappels de Seconde sur les solutions", 30, SOFT).move_to(DOWN * 2.6)
        self.apparait(RAP, rt=0.6)

        # ---------- 1 · Solutions : dissolution ----------
        self.at(T["dissol"] - 1.1)
        self.vider(rt=0.6)
        self.set_q("1 · Solutions")
        self.at(T["dissol"])
        BE = becher().move_to([-4.2, 0.2, 0])
        GRAINS = particules(14, 0.9, 0.5, CLAIR, 0.07, graine=3).move_to([-4.2, 2.1, 0])
        self.p(FadeIn(BE), FadeIn(GRAINS, shift=DOWN * 0.2), rt=1.0)
        DISP = particules(14, 1.9, 1.6, CLAIR, 0.07, graine=4).move_to(BE[0])
        self.p(Transform(GRAINS, DISP), rt=1.0)
        self.at(T["solution"])
        LSOL = row(tx("soluté", 26, WHITE), mx("+", WHITE, 40), tx("solvant", 26, WHITE), mx(r"\rightarrow", WHITE, 40),
                   tx("solution", 26, WHITE, bold=True), buff=0.2).next_to(BE, DOWN, buff=0.4)
        LSOL.set_x(-3.2)
        self.apparait(LSOL, rt=0.6)
        self.at(T["cm_def"])
        TCM = tx("Concentration en masse", 36, WHITE, bold=True).move_to([1.0, 2.4, 0])
        self.p(FadeOut(LSOL), VGroup(BE, GRAINS).animate.scale(0.7).move_to([-5.4, 0.0, 0]), rt=0.6)
        self.apparait(TCM, rt=0.6)
        self.at(T["cm_rel"])
        RCM = row(mx("C_m", CC_, 96), mx("=", WHITE, 96), frac(mx("m", WHITE, 96), mx("V", VV_, 96)), buff=0.3)
        RCM.move_to([0.4, 0.9, 0])
        self.p(Write(RCM), rt=1.2)
        self.at(T["cm_unite"])
        UCM = mx(r"\text{en } \mathrm{g\cdot L^{-1}}", SOFT, 44).next_to(RCM, RIGHT, buff=0.4)
        self.p(FadeIn(UCM), rt=0.6)
        self.designer(RCM[0], rt=0.8)
        self.at(T["c_def"])
        TC = tx("Concentration en quantité de matière", 30, WHITE, bold=True).move_to([1.0, -0.75, 0])
        self.p(FadeIn(TC, shift=UP * 0.15), VGroup(TCM, RCM, UCM).animate.set_opacity(0.3), rt=0.8)
        self.at(T["c_rel"])
        RC = row(mx("C", CC_, 96), mx("=", WHITE, 96), frac(mx("n", WHITE, 96), mx("V", VV_, 96)), buff=0.3)
        RC.move_to([0.4, -2.2, 0])
        self.p(Write(RC), rt=1.2)
        self.at(T["c_unite"])
        UC = mx(r"\text{en } \mathrm{mol\cdot L^{-1}}", SOFT, 44).next_to(RC, RIGHT, buff=0.4)
        self.p(FadeIn(UC), VGroup(TCM, RCM, UCM).animate.set_opacity(1), rt=0.6)
        self.designer(RC[0], rt=0.8)

        # Exemple : concentration en masse d'une eau salée
        self.at(T["ex"] - 0.6)
        self.vider(rt=0.6)
        self.at(T["ex"])
        self.question("Exemple : 5,0 g de sel dissous dans une fiole jaugée de 250 mL. Que vaut $C_m$ ?", rt=1.0)
        self.at(T["ex_m"])
        DM = row(mx("m", WHITE, 56), mx("=", WHITE, 56), val(r"5{,}0", r"\mathrm{g}", WHITE, 56))
        DM.move_to([-4.0, 1.0, 0])
        self.apparait(DM, rt=0.6)
        self.at(T["ex_v"])
        DV = row(mx("V", VV_, 56), mx("=", WHITE, 56), val("250", r"\mathrm{mL}", WHITE, 56))
        DV.next_to(DM, DOWN, buff=0.45).align_to(DM, LEFT)
        self.apparait(DV, rt=0.6)
        self.at(T["conv"])
        CV = MathTex("V", "=", "250", r"\times", r"1\ \mathrm{mL}", font_size=56)
        CV[0].set_color(VV_)
        CV.move_to([0, -1.5, 0]).align_to([-5.4, 0, 0], LEFT)
        ETQ_C = tx("Conversion en litres", 22, SOFT).next_to(CV, UP, buff=0.15).align_to(CV, LEFT)
        self.p(FadeIn(ETQ_C), Write(CV), rt=1.0)
        self.at(T["conv2"])
        CV2 = MathTex("V", "=", "250", r"\times", r"10^{-3}\ \mathrm{L}", font_size=56)
        CV2[0].set_color(VV_)
        CV2.move_to(CV).align_to(CV, LEFT)
        self.deduire(CV, CV2, rt=0.9)
        self.at(T["conv3"])
        CV3 = row(mx("=", WHITE, 56), val(r"0{,}250", r"\mathrm{L}", WHITE, 56)).next_to(CV2, RIGHT, buff=0.25)
        self.p(Write(CV3), rt=0.8)
        # Les données se rangent dans une carte, puis le calcul
        self.at(T["lit"] - 0.9)
        DON = carte_donnees(row(mx("m", WHITE, 42), mx("=", WHITE, 42), val(r"5{,}0", r"\mathrm{g}", WHITE, 42)),
                            row(mx("V", VV_, 42), mx("=", WHITE, 42), val(r"0{,}250", r"\mathrm{L}", WHITE, 42)))
        DON.move_to([-4.6, 0.4, 0])
        restes = [m for m in self.mobjects if m not in (self.hdr_ex, self.hdr_q, self.cur_q, DM, CV, CV2, CV3)]
        self.p(ReplacementTransform(DM, DON[0][0]), FadeTransform(VGroup(CV2, CV3), DON[0][1]),
               FadeIn(DON[1]), FadeIn(DON[2]), *[FadeOut(m) for m in restes], rt=0.8)
        self.remove(CV, CV2, CV3)
        self.at(T["lit"])
        LIT = row(mx("C_m", CC_, 72), mx("=", WHITE, 72), frac(mx("m", WHITE, 72), mx("V", VV_, 72)))
        LIT.move_to([0, 0.85, 0]).align_to([-2.4, 0, 0], LEFT)
        self.p(Write(LIT), rt=1.0)
        self.encadre(LIT, rt=0.8)
        self.at(T["an"])
        AN = row(mx("C_m", CC_, 60), mx("=", WHITE, 60),
                 frac(val(r"5{,}0", r"\mathrm{g}", WHITE, 60), val(r"0{,}250", r"\mathrm{L}", WHITE, 60)))
        AN.move_to([0, -1.15, 0]).align_to(LIT, LEFT)
        self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), Write(AN[2][1]), rt=0.5)
        self.vol(DON[0][0][2], AN[2][0], rt=0.9)
        self.vol(DON[0][1][2], AN[2][2], rt=0.9)
        self.at(T["res"])
        RS = row(mx("=", WHITE, 60), val("20", (r"\mathrm{g\cdot}", r"\mathrm{L^{-1}}"), RES, 60)).next_to(AN, RIGHT,
                                                                                                        buff=0.3)
        self.p(Write(RS), rt=0.8)
        self.eclair(RS[1], RES)
        self.at(T["rep"])
        self.reponse("La concentration en masse de sel de cette solution est de 20 g/L.", rt=1.0)

        # ---------- Dilution ----------
        self.at(T["dil"] - 0.6)
        self.vider(rt=0.6)
        self.cur_q = None
        self.at(T["dil"])
        self.titre_ = tx("La dilution", 40, WHITE, bold=True).move_to(UP * 2.85)
        self.apparait(self.titre_, rt=0.6)
        BM = becher(niveau=1.6, c=CC_, op=0.45, w=1.8, h=2.0).move_to([-5.2, -1.0, 0])
        LBM = tx("solution mère", 24, SOFT).next_to(BM, DOWN, buff=0.2)
        PART_M = particules(16, 1.5, 1.3, WHITE, 0.065, graine=5).move_to(BM[0])   # soluté (vision microscopique)
        PIP = pipette_j(CC_, 0.0, h=2.4).move_to([-5.2, 0.4, 0])
        FIO = fiole_j(CC_, 0.0, r=0.8).move_to([3.2, -1.0, 0])
        LFI = tx("fiole jaugée", 24, SOFT).next_to(FIO, DOWN, buff=0.2)
        self.p(FadeIn(BM), FadeIn(PART_M), FadeIn(LBM), FadeIn(PIP), FadeIn(FIO), FadeIn(LFI), rt=1.0)
        # Prélèvement : la pipette aspire une partie du soluté
        self.at(T["prelev"])
        LPI = tx("pipette jaugée", 24, SOFT).next_to(PIP, RIGHT, buff=0.3)
        PART_P = VGroup(*PART_M[:5])
        DANS_P = particules(5, 0.2, 0.45, WHITE, 0.05, graine=7).move_to(PIP[0])
        self.p(PIP[0].animate.set_fill(CC_, opacity=0.75), FadeIn(LPI),
               *[d.animate.move_to(c).scale(0.75) for d, c in zip(PART_P, DANS_P)], rt=1.6)
        # La pipette (et son soluté) passe au-dessus de la fiole
        self.at(T["verse"])
        cible = PIP.copy().next_to(FIO[2][1], UP, buff=0.05)
        delta = cible.get_center() - PIP.get_center()
        self.p(FadeOut(LPI), PIP.animate.shift(delta), PART_P.animate.shift(delta), rt=1.0)
        # Le soluté passe dans la fiole : les mêmes particules, rien ne disparaît
        DANS_F = particules(5, 1.1, 0.75, WHITE, 0.065, graine=8).move_to(FIO[0]).shift(DOWN * 0.15)
        self.p(PIP[0].animate.set_fill(CC_, opacity=0.0), FIO[0].animate.set_fill(CC_, opacity=0.6),
               *[d.animate.move_to(c).scale(1 / 0.75) for d, c in zip(PART_P, DANS_F)], rt=1.0)
        # On complète avec de l'eau : la solution s'éclaircit, les particules s'écartent
        self.at(T["complete"])
        PISSETTE = tx("+ eau distillée", 26, EAU_N).next_to(FIO[2][1], RIGHT, buff=0.3)
        self.p(FadeOut(PIP), FadeIn(PISSETTE), rt=0.6)
        ECART_F = particules(5, 1.3, 1.0, WHITE, 0.065, graine=9).move_to(FIO[0])
        self.p(FIO[0].animate.set_fill(CC_, opacity=0.2), FIO[1].animate.set_fill(CC_, opacity=0.2),
               *[d.animate.move_to(c) for d, c in zip(PART_P, ECART_F)], rt=1.5)
        self.p(Indicate(FIO[3], color=HL, scale_factor=1.3), rt=0.8)
        self.at(T["idee"])
        IDEE = VGroup(tx("On ajoute de l'eau,", 30, WHITE), tx("pas de soluté", 30, WHITE, bold=True)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12).move_to([-1.3, 1.3, 0])
        self.apparait(IDEE, rt=0.6)
        self.souligner(IDEE[1])
        self.at(T["n_cons"])
        NC = mx(r"n_{\text{pipette}} = n_{\text{fiole}}", WHITE, 50).move_to([-1.3, 0.1, 0])
        self.p(FadeIn(NC), rt=0.6)
        # On compte : toujours les mêmes particules de soluté
        self.p(LaggedStart(*[d.animate(rate_func=there_and_back).scale(1.8) for d in PART_P], lag_ratio=0.3),
               rt=1.5)
        self.at(T["rel_dil"])
        RELD = row(mx(r"C_{\text{pipette}}", CC_, 40), mx(r"\times", WHITE, 40), mx(r"V_{\text{pipette}}", VV_, 40),
                   mx("=", WHITE, 40), mx(r"C_{\text{fiole}}", CC_, 40), mx(r"\times", WHITE, 40),
                   mx(r"V_{\text{fiole}}", VV_, 40), buff=0.15).move_to([-1.2, -3.1, 0])
        self.p(Write(VGroup(*RELD[0:3])), rt=1.2)
        self.at(T["rel_fiole"])
        self.p(Write(VGroup(*RELD[3:])), rt=1.2)
        self.eclair(RELD, rt=1.0)

        # Exemple de dilution
        self.at(T["ex2"] - 0.6)
        self.vider(rt=0.6, garder=(RELD,))
        self.at(T["ex2"])
        D1 = row(mx(r"C_{\text{pipette}}", CC_, 46), mx("=", WHITE, 46),
                 val("20", (r"\mathrm{g\cdot}", r"\mathrm{L^{-1}}"), WHITE, 46))
        D2 = row(mx(r"V_{\text{fiole}}", VV_, 46), mx("=", WHITE, 46), val("100", r"\mathrm{mL}", WHITE, 46))
        D3 = row(mx(r"C_{\text{fiole}}", CC_, 46), mx("=", WHITE, 46),
                 val("5", (r"\mathrm{g\cdot}", r"\mathrm{L^{-1}}"), WHITE, 46))
        DON2 = carte_donnees(D1, D2, D3)
        ajuster(DON2, 4.4)
        DON2.move_to([-4.4, 1.25, 0])
        self.p(FadeIn(DON2[1]), FadeIn(DON2[2]), FadeIn(D1), RELD.animate.scale(0.85).move_to([1.6, 2.45, 0]),
               rt=1.0)
        self.at(T["ex2_vf"])
        self.p(FadeIn(D2), rt=0.6)
        self.at(T["ex2_cf"])
        self.p(FadeIn(D3), rt=0.6)
        self.at(T["ex2_q"])
        Q2 = row(mx(r"V_{\text{pipette}}", VV_, 52), mx("=", WHITE, 52), mx("?", HL, 60), buff=0.2)
        Q2.next_to(DON2, DOWN, buff=0.5).align_to(DON2, LEFT)
        self.apparait(Q2, rt=0.6)
        self.at(T["isole"])
        LIT2 = row(mx(r"V_{\text{pipette}}", VV_, 56), mx("=", WHITE, 56),
                   frac(row(mx(r"C_{\text{fiole}}", CC_, 56), mx(r"\times", WHITE, 56), mx(r"V_{\text{fiole}}", VV_, 56),
                            buff=0.12),
                        mx(r"C_{\text{pipette}}", CC_, 56)), buff=0.2)
        LIT2.move_to([0, 1.2, 0]).align_to([-1.5, 0, 0], LEFT)
        self.deduire_formes(RELD.copy(), LIT2, FadeOut(RELD), rt=1.5)
        self.encadre(LIT2, rt=0.8)
        self.at(T["an2"])
        nA = val("5", (r"\mathrm{g\cdot}", r"\mathrm{L^{-1}}"), WHITE, 46)
        nB = val("100", r"\mathrm{mL}", WHITE, 46)
        dA = val("20", (r"\mathrm{g\cdot}", r"\mathrm{L^{-1}}"), WHITE, 46)
        AN2 = row(mx(r"V_{\text{pipette}}", VV_, 46), mx("=", WHITE, 46),
                  frac(row(nA, mx(r"\times", WHITE, 46), nB, buff=0.12), dA), buff=0.2)
        AN2.move_to([0, -0.9, 0]).align_to(LIT2, LEFT)
        self.tag_an(AN2)
        self.p(Write(AN2[0]), Write(AN2[1]), Write(AN2[2][1]), Write(AN2[2][0][1]), rt=0.5)
        self.vol(D3[2], nA, rt=0.8)
        self.vol(D2[2], nB, rt=0.8)
        self.vol(D1[2], dA, rt=0.8)
        self.at(T["bar2"])
        self.barrer(nA[1], dA[1], rt=0.8)
        self.at(T["res2"])
        RS2 = row(mx(r"V_{\text{pipette}}", VV_, 46), mx("=", WHITE, 46), val("25", r"\mathrm{mL}", RES, 46))
        RS2.move_to([0, -2.2, 0]).align_to(LIT2, LEFT)
        self.p(Write(RS2), rt=0.8)
        self.eclair(RS2[2], RES)
        self.at(T["rep2"])
        self.reponse("On utilise une pipette jaugée de 25 mL et une fiole jaugée de 100 mL.", rt=1.0)

        # ---------- 2 · Couleur d'une solution ----------
        self.at(T["lumiere"] - 1.1)
        self.vider(rt=0.6)
        self.set_q("2 · Couleur")
        self.at(T["lumiere"])
        TL = tx("Passons à la lumière", 40, WHITE, bold=True).move_to(UP * 2.85)
        self.apparait(TL, rt=0.6)
        self.at(T["pourquoi"])
        QP = tx("Pourquoi une solution est-elle colorée ?", 40, WHITE, bold=True).move_to(UP * 0.3)
        self.apparait(QP)
        self.at(T["blanche"])
        self.p(FadeOut(QP), rt=0.5)
        LB = tx("Lumière blanche = toutes les couleurs", 32, WHITE).move_to(UP * 1.8)
        self.apparait(LB, rt=0.6)
        self.at(T["rvb"])
        X_G, X_J = -6.0, -1.0
        RY = VGroup(rayon([X_G, 0.6, 0], [X_J, 0.6, 0], ROUGE), rayon([X_G, 0, 0], [X_J, 0, 0], VERT_L),
                    rayon([X_G, -0.6, 0], [X_J, -0.6, 0], BLEU_L))
        LRY = VGroup(tx("rouge", 26, ROUGE), tx("vert", 26, VERT_L), tx("bleu", 26, BLEU_L))
        for l, y in zip(LRY, [0.6, 0, -0.6]):
            l.next_to([X_J, y, 0], RIGHT, buff=0.25)
        self.p(LaggedStart(*[Create(r) for r in RY], lag_ratio=0.4), LaggedStart(*[FadeIn(l) for l in LRY],
                                                                                lag_ratio=0.4), rt=2.0)
        self.at(T["superpose"])
        self.p(RY[0].animate.shift(DOWN * 0.6), RY[2].animate.shift(UP * 0.6), FadeOut(LRY), rt=1.0)
        BL = rayon([X_G, 0, 0], [4.5, 0, 0], WHITE, 10)
        LBL = tx("blanc", 30, WHITE, bold=True).next_to(BL, UP, buff=0.2).shift(RIGHT * 2.0)
        self.p(ReplacementTransform(RY, BL), FadeIn(LBL), rt=1.0)

        # La solution absorbe le vert : rouge et bleu passent, l'œil voit du magenta
        self.at(T["traverse"] - 0.5)
        self.vider(rt=0.5)
        self.at(T["traverse"])
        CU = cuve(SOL, 0.45, w=1.3, h=2.4).move_to([-0.6, -0.2, 0])
        XS = CU.get_left()[0]
        XE = CU.get_right()[0]
        ENT = VGroup(rayon([-6.3, 0.3, 0], [XS, 0.3, 0], ROUGE, 6), rayon([-6.3, -0.2, 0], [XS, -0.2, 0], VERT_L, 6),
                     rayon([-6.3, -0.7, 0], [XS, -0.7, 0], BLEU_L, 6))
        LWI = lignes("Lumière blanche", "(rouge + vert + bleu)", fs=24, c=WHITE, buff=0.05).next_to(ENT, UP, buff=0.25)
        self.p(FadeIn(CU), LaggedStart(*[Create(r) for r in ENT], lag_ratio=0.15), FadeIn(LWI), rt=1.2)
        self.at(T["absorbe"])
        self.p(Indicate(ENT[1], color=VERT_L, scale_factor=1.05), rt=0.8)
        VERT_IN = rayon([XS, -0.2, 0], [XS + 0.6, -0.2, 0], VERT_L, 6)
        self.p(Create(VERT_IN), rt=0.6)
        self.at(T["arrete"])
        CROIX = Cross(VERT_IN, stroke_color=WHITE, stroke_width=4).scale(0.6)
        SORT = VGroup(rayon([XS, 0.3, 0], [XE + 2.0, 0.3, 0], ROUGE, 6), rayon([XS, -0.7, 0], [XE + 2.0, -0.7, 0],
                                                                              BLEU_L, 6))
        self.p(VERT_IN.animate.set_opacity(0.15), Create(CROIX), rt=0.6)
        self.p(LaggedStart(*[Create(r) for r in SORT], lag_ratio=0.2), rt=1.0)
        LABS = tx("Vert absorbé", 26, WHITE).next_to(CU, DOWN, buff=0.3)
        self.apparait(LABS, rt=0.5)
        self.at(T["oeil"])
        OE = oeil(1.3).move_to([5.7, -0.2, 0])
        CONV = VGroup(rayon([XE + 2.0, 0.3, 0], [OE.get_left()[0] + 0.05, 0.3, 0], ROUGE, 6),
                      rayon([XE + 2.0, -0.7, 0], [OE.get_left()[0] + 0.05, -0.7, 0], BLEU_L, 6))
        self.p(FadeIn(OE), LaggedStart(*[Create(r) for r in CONV], lag_ratio=0.2), rt=1.2)
        self.at(T["magenta"])
        SOMME = row(Circle(radius=0.28, stroke_width=0, fill_color=ROUGE, fill_opacity=1), mx("+", WHITE, 48),
                    Circle(radius=0.28, stroke_width=0, fill_color=BLEU_L, fill_opacity=1), mx("=", WHITE, 48),
                    Circle(radius=0.28, stroke_width=0, fill_color=MAGENTA_L, fill_opacity=1), buff=0.25)
        SOMME.move_to([4.2, 1.7, 0])
        self.p(FadeIn(SOMME, lag_ratio=0.2), rt=1.0)
        self.p(Indicate(SOMME[4], scale_factor=1.3, color=MAGENTA_L), rt=0.8)
        self.at(T["parait"])
        PAR = VGroup(row(tx("La solution paraît", 30, WHITE), tx("magenta", 30, MAGENTA_L, bold=True), buff=0.2),
                     row(tx("mais elle absorbe le", 30, WHITE), tx("vert", 30, VERT_L, bold=True), buff=0.2)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12).move_to([0, -2.7, 0])
        self.p(FadeOut(LABS), FadeIn(PAR), rt=0.8)

        # Le cercle chromatique
        self.at(T["cercle"] - 0.6)
        self.vider(rt=0.6)
        self.at(T["cercle"])
        TCC = tx("Le cercle chromatique", 40, WHITE, bold=True).move_to(UP * 2.85)
        self.apparait(TCC, rt=0.6)
        CENT, RC_ = np.array([-2.6, -0.45, 0]), 2.1
        COUL = [(ROUGE, "rouge"), (JAUNE_L, "jaune"), (VERT_L, "vert"), (CYAN_L, "cyan"), (BLEU_L, "bleu"),
                (MAGENTA_L, "magenta")]
        SECT, NOMS = VGroup(), VGroup()
        for i, (c, nom) in enumerate(COUL):
            ang = PI / 2 - i * TAU / 6
            s = AnnularSector(inner_radius=0.9, outer_radius=RC_, angle=TAU / 6 - 0.04,
                              start_angle=ang - TAU / 12 + 0.02, fill_color=c, fill_opacity=1, stroke_width=0).shift(CENT)
            n = tx(nom, 26, WHITE).move_to(CENT + (RC_ + 0.55) * np.array([math.cos(ang), math.sin(ang), 0]))
            SECT.add(s)
            NOMS.add(n)
        self.at(T["alternent"])
        self.p(LaggedStart(*[FadeIn(VGroup(SECT[i], NOMS[i]), scale=0.8) for i in (0, 2, 4)], lag_ratio=0.4), rt=1.5)
        self.at(T["melanges"])
        self.p(LaggedStart(*[FadeIn(VGroup(SECT[i], NOMS[i]), scale=0.8) for i in (1, 3, 5)], lag_ratio=0.4), rt=1.5)
        self.at(T["complementaires"])
        COMP = VGroup(tx("Couleurs diamétralement", 30, WHITE), tx("opposées :", 30, WHITE),
                      tx("complémentaires", 34, WHITE, bold=True)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        COMP.move_to([3.6, 1.2, 0])
        self.apparait(COMP, rt=0.8)
        self.at(T["blanc"])
        BLC = lignes("Ensemble, elles", "redonnent du blanc", fs=26, c=SOFT, buff=0.06).next_to(COMP, DOWN, buff=0.3)
        BLC.align_to(COMP, LEFT)
        self.apparait(BLC, rt=0.6)

        def diametre(i, j):
            a1 = PI / 2 - i * TAU / 6
            a2 = PI / 2 - j * TAU / 6
            p1 = CENT + 1.5 * np.array([math.cos(a1), math.sin(a1), 0])
            p2 = CENT + 1.5 * np.array([math.cos(a2), math.sin(a2), 0])
            return DoubleArrow(start=p1, end=p2, buff=0, color=WHITE, stroke_width=4, tip_length=0.2)
        self.at(T["vm"])
        D_VM = diametre(2, 5)
        self.p(GrowFromCenter(D_VM), SECT[2].animate(rate_func=there_and_back).scale(1.08),
               SECT[5].animate(rate_func=there_and_back).scale(1.08), rt=1.0)
        self.at(T["bj"])
        D_BJ = diametre(4, 1)
        self.p(GrowFromCenter(D_BJ), D_VM.animate.set_opacity(0.3), rt=0.7)
        self.at(T["rc"])
        D_RC = diametre(0, 3)
        self.p(GrowFromCenter(D_RC), D_BJ.animate.set_opacity(0.3), rt=0.7)
        self.at(T["regle"])
        REG = VGroup(tx("Une espèce colorée absorbe", 26, WHITE), tx("la couleur complémentaire", 26, WHITE, bold=True),
                     tx("de celle qu'elle diffuse.", 26, WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        REG_B = SurroundingRectangle(REG, color=WHITE, buff=0.2, corner_radius=0.12, stroke_width=2)
        REGG = VGroup(REG_B, REG).move_to([3.5, -1.6, 0])
        self.p(FadeIn(REGG), D_RC.animate.set_opacity(0.3), D_VM.animate.set_opacity(1), rt=1.0)
        self.at(T["trouver"])
        EX = row(tx("Diffuse", 24, SOFT), tx("magenta", 24, MAGENTA_L, bold=True), mx(r"\rightarrow", WHITE, 36),
                 tx("absorbe", 24, SOFT), tx("vert", 24, VERT_L, bold=True), buff=0.15)
        EX.next_to(REGG, DOWN, buff=0.3)
        self.p(FadeIn(EX), rt=0.6)
        self.eclair(D_VM, rt=1.0)

        # ---------- 3 · Le spectrophotomètre ----------
        self.at(T["spectro"] - 1.1)
        self.vider(rt=0.6)
        self.set_q("3 · Absorbance")
        self.at(T["spectro"])
        TS = tx("Le spectrophotomètre", 40, WHITE, bold=True).move_to(UP * 2.85)
        self.apparait(TS, rt=0.6)
        APP = RoundedRectangle(corner_radius=0.25, width=11.8, height=3.5, stroke_color=GRIS2, stroke_width=2)
        APP.move_to([0, 0.15, 0])
        LAPP = tx("spectrophotomètre", 22, SOFT).next_to(APP.get_corner(UL), DR, buff=0.2)
        YP = 0.75                                       # hauteur du trajet de la lumière
        LAMPE = Circle(radius=0.32, stroke_color=WHITE, stroke_width=3, fill_color="#FFF3B0", fill_opacity=0.9)
        LAMPE.move_to([-5.0, YP, 0])
        LLA = tx("lampe", 22, SOFT).next_to(LAMPE, DOWN, buff=0.2)
        CU2 = cuve(SOL, 0.35, w=0.9, h=1.5).move_to([0.5, YP - 0.15, 0])
        LCU = tx("cuve", 22, SOFT).next_to(CU2, DOWN, buff=0.15)
        DET = Rectangle(width=0.6, height=0.9, stroke_color=WHITE, stroke_width=3).move_to([2.9, YP, 0])
        LDE = tx("détecteur", 22, SOFT).next_to(DET, DOWN, buff=0.2)
        ECRAN = RoundedRectangle(corner_radius=0.12, width=2.1, height=1.0, stroke_color=AA_, stroke_width=2.5)
        ECRAN.move_to([4.75, YP, 0])
        self.p(Create(APP), FadeIn(LAPP), FadeIn(LAMPE), FadeIn(LLA), FadeIn(CU2), FadeIn(LCU), FadeIn(DET),
               FadeIn(LDE), FadeIn(ECRAN), rt=1.5)
        # Choix de la longueur d'onde : un curseur sur la bande des couleurs
        self.at(T["lambda"])
        XB0, XB1, YB = -3.5, -0.9, -0.75
        BANDE = VGroup(*[Rectangle(width=(XB1 - XB0) / 60 + 0.005, height=0.32, stroke_width=0,
                                   fill_color=wl_color(400 + 5 * k), fill_opacity=1).move_to(
            [XB0 + (k + 0.5) * (XB1 - XB0) / 60, YB, 0]) for k in range(60)])
        LAM = ValueTracker(620)

        def x_de(l):
            return XB0 + (l - 400) / 300 * (XB1 - XB0)
        CURS = always_redraw(lambda: Polygon([x_de(LAM.get_value()), YB - 0.2, 0],
                                             [x_de(LAM.get_value()) - 0.13, YB - 0.42, 0],
                                             [x_de(LAM.get_value()) + 0.13, YB - 0.42, 0],
                                             stroke_width=0, fill_color=WHITE, fill_opacity=1))
        LBA = row(tx("choix de", 22, SOFT), mx(r"\lambda", WHITE, 40), buff=0.15).next_to(BANDE, LEFT, buff=0.3)
        FAIS = always_redraw(lambda: Line(LAMPE.get_right(), [CU2.get_left()[0], YP, 0],
                                          color=wl_color(LAM.get_value()), stroke_width=6))
        self.p(FadeIn(BANDE), FadeIn(CURS), FadeIn(LBA), Create(FAIS), rt=0.8)
        self.add(FAIS, CURS)
        self.p(LAM.animate.set_value(530), rt=1.1)
        self.at(T["cuve"])
        R3 = rayon([CU2.get_right()[0], YP, 0], DET.get_left(), wl_color(530), 6).set_opacity(0.55)
        self.p(Create(R3), rt=1.0)
        self.at(T["mesure_a"])
        A_TR = ValueTracker(0.30)
        A_VAL = always_redraw(lambda: row(mx("A", AA_, 48), mx("=", WHITE, 48),
                                          DecimalNumber(A_TR.get_value(), num_decimal_places=2, font_size=48,
                                                        color=WHITE), buff=0.15).move_to(ECRAN))
        R4 = Line(DET.get_right(), ECRAN.get_left(), color=GRIS2, stroke_width=3)
        self.add(A_VAL)
        self.p(Create(R4), FadeIn(A_VAL), rt=0.8)
        self.at(T["plus"])
        self.p(A_TR.animate.set_value(0.90), CU2[0].animate.set_fill(SOL, opacity=0.9),
               R3.animate.set_opacity(0.15), rt=3.0)
        self.at(T["sans_unite"])
        SU = row(mx("A", AA_, 48), tx(": absorbance, sans unité", 30, WHITE), buff=0.2).move_to(DOWN * 2.6)
        self.apparait(SU, rt=0.6)
        self.souligner(SU[1])

        # ---------- 4 · Loi de Beer-Lambert ----------
        self.at(T["bl"] - 1.1)
        self.remove(A_VAL, FAIS, CURS)
        self.vider(rt=0.6)
        self.set_q("4 · Beer-Lambert")
        self.at(T["bl"])
        TBL = tx("La loi de Beer-Lambert", 42, WHITE, bold=True).move_to(UP * 2.85)
        self.apparait(TBL, rt=0.6)
        self.at(T["dilue"])
        PROP = row(tx("Solutions diluées :", 30, SOFT), mx("A", AA_, 48), tx("proportionnelle à", 30, WHITE),
                   mx("C", CC_, 48), buff=0.25).move_to(UP * 1.9)
        self.apparait(PROP)
        self.at(T["formule"])
        BLF = MathTex("A", "=", r"\varepsilon", r"\times", "l", r"\times", "C", font_size=120)
        BLF[0].set_color(AA_)
        BLF[6].set_color(CC_)
        BLF.move_to(UP * 0.35)
        self.p(Write(BLF), rt=1.5)
        self.at(T["eps"])
        F_E = Arrow(start=BLF[2].get_bottom() + DOWN * 1.1, end=BLF[2].get_bottom() + DOWN * 0.1, color=GRIS2,
                    buff=0, stroke_width=3, max_tip_length_to_length_ratio=0.2)
        L_E = lignes("Coefficient d'extinction molaire", "dépend de l'espèce et de λ", fs=24, c=WHITE, buff=0.06)
        L_E.next_to(F_E, DOWN, buff=0.12)
        L_E.set_x(BLF[2].get_center()[0])
        self.designer(BLF[2], echelle=1.2, rt=0.8)
        self.p(GrowArrow(F_E), FadeIn(L_E), rt=0.8)
        self.at(T["l"])
        F_L = Arrow(start=BLF[4].get_bottom() + DOWN * 1.1, end=BLF[4].get_bottom() + DOWN * 0.1, color=GRIS2,
                    buff=0, stroke_width=3, max_tip_length_to_length_ratio=0.2)
        L_L = lignes("Largeur de la cuve", "(en général 1 cm)", fs=24, c=WHITE, buff=0.06).next_to(F_L, DOWN, buff=0.12)
        L_L.set_x(BLF[4].get_center()[0])
        self.designer(BLF[4], echelle=1.3, rt=0.8)
        self.p(GrowArrow(F_L), FadeIn(L_L), FadeOut(F_E), FadeOut(L_E), rt=0.8)
        self.at(T["c"])
        F_C = Arrow(start=BLF[6].get_bottom() + DOWN * 1.1, end=BLF[6].get_bottom() + DOWN * 0.1, color=GRIS2,
                    buff=0, stroke_width=3, max_tip_length_to_length_ratio=0.2)
        L_C = lignes("Concentration", "en mol/L", fs=24, c=WHITE, buff=0.06).next_to(F_C, DOWN, buff=0.12)
        L_C.set_x(BLF[6].get_center()[0])
        self.designer(BLF[6], echelle=1.2, rt=0.8)
        self.p(GrowArrow(F_C), FadeIn(L_C), FadeOut(F_L), FadeOut(L_L), rt=0.8)
        self.at(T["k"])
        BR_K = Brace(VGroup(BLF[2], BLF[4]), UP, color=HL, buff=0.1)
        L_K = mx("k", HL, 60).next_to(BR_K, UP, buff=0.1)
        self.p(FadeOut(PROP), GrowFromCenter(BR_K), FadeIn(L_K), FadeOut(F_C), FadeOut(L_C), rt=1.0)
        self.at(T["akc"])
        BLK = MathTex("A", "=", "k", r"\times", "C", font_size=120)
        BLK[0].set_color(AA_)
        BLK[4].set_color(CC_)
        BLK.move_to(BLF)
        self.p(FadeOut(BR_K), rt=0.4)
        self.p(TransformMatchingTex(BLF, BLK, key_map={r"\varepsilon": "k"}), FadeOut(L_K), rt=1.5)
        self.eclair(BLK, rt=1.0)
        self.at(T["unites"])
        UN1 = row(mx("A", AA_, 48), tx(": sans unité", 30, WHITE), buff=0.2)
        UN2 = row(mx(r"\varepsilon,\ l,\ k", WHITE, 48), tx(": ont une unité", 30, WHITE, bold=True), buff=0.2)
        UNS = VGroup(UN1, UN2).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, -1.7, 0])
        self.p(FadeIn(UN1), FadeIn(UN2), rt=0.8)
        self.at(T["k_unite"])
        KU = row(tx("Par exemple :", 26, SOFT), mx("k", WHITE, 48), tx("en", 26, SOFT),
                 mx(r"\mathrm{L\cdot mol^{-1}}", WHITE, 48), buff=0.2).next_to(UNS, DOWN, buff=0.35)
        self.apparait(KU, rt=0.6)

        # ---------- 5 · Dosage : courbe d'étalonnage ----------
        self.at(T["dosage"] - 1.1)
        self.vider(rt=0.6)
        self.set_q("5 · Dosage")
        self.at(T["dosage"])
        TD = tx("La courbe d'étalonnage", 40, WHITE, bold=True).move_to(UP * 2.85)
        self.apparait(TD, rt=0.6)
        self.at(T["etalons"])
        CS = [1, 2, 4, 5, 6]                 # concentrations des étalons (en mmol/L)
        TUBES = VGroup(*[tube_essai(SOL, 0.12 + 0.14 * c, h=1.3, w=0.4) for c in CS]).arrange(RIGHT, buff=0.55)
        TUBES.move_to([0, 0.9, 0])
        LTU = VGroup(*[mx(r"%d" % c, CC_, 36).next_to(t, DOWN, buff=0.2) for c, t in zip(CS, TUBES)])
        UTU = mx(r"C\ (\mathrm{mmol\cdot L^{-1}})", CC_, 36).next_to(LTU, LEFT, buff=0.5)
        self.p(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in TUBES], lag_ratio=0.2), FadeIn(LTU), FadeIn(UTU),
               rt=1.5)
        self.at(T["mesures"])
        AS = [0.15 * c for c in CS]
        LAS = VGroup(*[mx(("%.2f" % a).replace(".", "{,}"), AA_, 36).next_to(l, DOWN, buff=0.25)
                       for a, l in zip(AS, LTU)])
        UAS = mx("A", AA_, 40).next_to(LAS, LEFT, buff=0.5).align_to(UTU, RIGHT)
        self.p(LaggedStart(*[FadeIn(a, shift=DOWN * 0.1) for a in LAS], lag_ratio=0.2), FadeIn(UAS), rt=1.5)
        # Le graphe : tubes et valeurs glissent pour laisser place aux axes
        self.at(T["trace"])
        AXC = axes2([0, 7, 1], [0, 1.1, 0.25], 6.6, 4.4, [-2.6, -0.65, 0])
        XL = mx(r"C\ (\mathrm{mmol\cdot L^{-1}})", CC_, 34).next_to(AXC.c2p(7, 0), DOWN, buff=0.25).shift(LEFT * 0.9)
        YL = mx("A", AA_, 44).next_to(AXC.c2p(0, 1.1), LEFT, buff=0.2)
        GRAD = VGroup(*[mx(str(c), SOFT, 28).next_to(AXC.c2p(c, 0), DOWN, buff=0.12) for c in range(1, 7)])
        GRADY = VGroup(*[mx(("%.2f" % a).replace(".", "{,}"), SOFT, 28).next_to(AXC.c2p(0, a), LEFT, buff=0.12)
                         for a in (0.30, 0.60, 0.90)])
        PTS = VGroup(*[Dot(AXC.c2p(c, a), radius=0.09, color=WHITE) for c, a in zip(CS, AS)])
        self.p(FadeOut(TUBES), FadeOut(LTU), FadeOut(UTU), Create(AXC), FadeIn(XL), FadeIn(YL), FadeIn(GRAD),
               FadeIn(GRADY), *[ReplacementTransform(a, p) for a, p in zip(LAS, PTS)], FadeOut(UAS), rt=1.8)
        self.at(T["droite"])
        DROITE = Line(AXC.c2p(0, 0), AXC.c2p(6.8, 1.02), color=AA_, stroke_width=4)
        self.p(Create(DROITE), rt=1.5)
        self.p(Indicate(Dot(AXC.c2p(0, 0), radius=0.09, color=WHITE), color=HL, scale_factor=1.8), rt=0.8)
        self.at(T["akc2"])
        EQD = contour(MathTex("A", "=", "k", r"\times", "C", font_size=52))
        EQD[0].set_color(AA_)
        EQD[4].set_color(CC_)
        EQD.move_to(AXC.c2p(4.4, 0.95))
        self.p(FadeIn(EQD), rt=0.8)
        self.at(T["inconnue"])
        TUX = tube_essai(SOL, 0.55, h=1.3, w=0.4).move_to([4.3, 1.1, 0])
        LTX = tx("solution inconnue", 24, SOFT).next_to(TUX, DOWN, buff=0.2)
        self.p(FadeIn(TUX, shift=UP * 0.2), FadeIn(LTX), rt=0.8)
        self.at(T["a045"])
        AX45 = row(mx("A", AA_, 52), mx("=", WHITE, 52), mx(r"0{,}45", WHITE, 52), buff=0.2).next_to(LTX, DOWN,
                                                                                                    buff=0.35)
        self.apparait(AX45, rt=0.6)
        self.at(T["lecture"])
        P45 = AXC.c2p(0, 0.45)
        PD = AXC.c2p(3, 0.45)
        PC = AXC.c2p(3, 0)
        L45 = mx(r"0{,}45", HL, 30).next_to(P45, LEFT, buff=0.12)
        H45 = DashedLine(P45, PD, color=HL, stroke_width=3)
        self.p(TransformFromCopy(AX45[2], L45, path_arc=60 * DEGREES), rt=1.0)
        self.p(Create(H45), rt=1.2)
        self.at(T["rejoint"])
        V45 = DashedLine(PD, PC, color=HL, stroke_width=3)
        DOTX = Dot(PD, radius=0.1, color=HL)
        L3 = mx(r"3{,}0", HL, 34).next_to(PC, DOWN, buff=0.45)
        self.p(FadeIn(DOTX, scale=0.5), rt=0.4)
        self.p(Create(V45), rt=1.2)
        self.p(FadeIn(L3, shift=DOWN * 0.1), GRAD[2].animate.set_opacity(0), rt=0.6)
        self.designer(L3, rt=0.8)

        # Calcul : C = A / k (le graphe reste à gauche, estompé)
        self.at(T["calcul"])
        GRAPHE = VGroup(AXC, XL, YL, GRAD, GRADY, PTS, DROITE, EQD, L45, H45, V45, DOTX, L3)
        self.p(FadeOut(TUX), FadeOut(LTX), FadeOut(TD), GRAPHE.animate.scale(0.8).move_to([-3.4, -0.3, 0]).set_opacity(0.35),
               AX45.animate.scale(0.85).move_to([0, 2.55, 0]).align_to([0.6, 0, 0], LEFT), rt=1.0)
        self.at(T["k150"])
        K150 = row(mx("k", WHITE, 44), mx("=", WHITE, 44), val("150", (r"\mathrm{L\cdot}", r"\mathrm{mol^{-1}}"),
                                                                 WHITE, 44), buff=0.2)
        K150.next_to(AX45, RIGHT, buff=0.6)
        self.apparait(K150, rt=0.6)
        self.at(T["c_lit"])
        LITC = row(mx("C", CC_, 56), mx("=", WHITE, 56), frac(mx("A", AA_, 56), mx("k", WHITE, 56)))
        LITC.move_to([0, 0.95, 0]).align_to([0.8, 0, 0], LEFT)
        self.deduire_formes(EQD.copy().set_opacity(1), LITC, rt=1.2)
        self.encadre(LITC, rt=0.8)
        self.at(T["c_an"])
        nC = mx(r"0{,}45", WHITE, 52)
        dC = val("150", (r"\mathrm{L\cdot}", r"\mathrm{mol^{-1}}"), WHITE, 52)
        ANC = row(mx("C", CC_, 52), mx("=", WHITE, 52), frac(nC, dC)).move_to([0, -0.95, 0]).align_to(LITC, LEFT)
        self.tag_an(ANC)
        self.p(Write(ANC[0]), Write(ANC[1]), Write(ANC[2][1]), rt=0.4)
        self.vol(AX45[2], nC, rt=0.8)
        self.vol(K150[2], dC, rt=0.8)
        self.at(T["c_res"])
        RSC = row(mx("C", CC_, 48), mx("=", WHITE, 48), mx(r"3{,}0\times10^{-3}", RES, 48),
                  mx(r"\mathrm{mol\cdot L^{-1}}", UNIT, 48), buff=0.2)
        RSC.move_to([0, -2.15, 0]).align_to(LITC, LEFT)
        self.p(Write(RSC), rt=1.0)
        self.eclair(VGroup(RSC[2], RSC[3]), RES)
        self.at(T["c_rep"])
        self.reponse("La solution inconnue a une concentration de 3,0 × 10⁻³ mol/L.", rt=1.0)
        self.at(T["gamme"])
        self.p(GRAPHE.animate.set_opacity(1), rt=0.6)
        Y1, Y2 = AXC.c2p(0, 0.15), AXC.c2p(0, 0.90)
        BG = Line(Y1, Y2, color=HL, stroke_width=10)
        LG = lignes("Gamme", "d'étalonnage", fs=22, c=HL, buff=0.04).next_to(AXC.c2p(0, 0.8), RIGHT, buff=0.3)
        self.p(Create(BG), FadeIn(LG), rt=1.0)
        self.p(Indicate(DOTX, color=HL, scale_factor=1.8), rt=0.8)

        # ---------- À retenir ----------
        self.at(T["resume"] - 1.1)
        self.vider(rt=0.6)
        self.set_q("À retenir")
        self.at(T["resume"])
        TR_ = tx("À retenir", 44, WHITE, bold=True).move_to(UP * 2.85)
        self.apparait(TR_, rt=0.5)
        RC1 = row(mx("C_m", CC_, 52), mx("=", WHITE, 52), mx(r"\dfrac{m}{V}", WHITE, 52), buff=0.15)
        RC2 = row(mx("C", CC_, 52), mx("=", WHITE, 52), mx(r"\dfrac{n}{V}", WHITE, 52), buff=0.15)
        L1 = row(RC1, RC2, buff=1.2).move_to(UP * 1.75)
        self.at(T["r_cm"])
        self.p(FadeIn(RC1), rt=0.6)
        self.at(T["r_c"])
        self.p(FadeIn(RC2), rt=0.6)
        self.at(T["r_dil"])
        RD = VGroup(tx("Dilution : la quantité de soluté se conserve", 28, WHITE),
                    mx(r"C_{\text{pipette}}\times V_{\text{pipette}} = C_{\text{fiole}}\times V_{\text{fiole}}", WHITE,
                       48)).arrange(DOWN, buff=0.15).move_to(UP * 0.45)
        self.p(FadeIn(RD), L1.animate.set_opacity(0.35), rt=0.8)
        self.at(T["r_coul"])
        MINI = VGroup(*[AnnularSector(inner_radius=0.18, outer_radius=0.42, angle=TAU / 6 - 0.05,
                                      start_angle=PI / 2 - i * TAU / 6 - TAU / 12 + 0.025, fill_color=c, fill_opacity=1,
                                      stroke_width=0) for i, (c, _) in enumerate(COUL)])
        RCO = row(MINI, tx("Une solution absorbe la couleur complémentaire de celle qu'elle diffuse", 26, WHITE),
                  buff=0.35).move_to(DOWN * 0.85)
        ajuster(RCO, 12.6)
        self.p(FadeIn(RCO), RD.animate.set_opacity(0.35), rt=0.8)
        self.at(T["r_bl"])
        FBL = MathTex("A", r"= k \times C = \varepsilon \times l \times C", font_size=52)
        FBL[0].set_color(AA_)
        RB = row(tx("Beer-Lambert (solutions diluées) :", 28, WHITE), FBL, buff=0.3).move_to(DOWN * 2.0)
        ajuster(RB, 12.6)
        self.p(FadeIn(RB), RCO.animate.set_opacity(0.35), rt=0.8)
        self.eclair(RB[1], rt=1.0)
        self.at(T["r_etal"])
        RE = tx("Courbe d'étalonnage → concentration inconnue", 26, SOFT).move_to(DOWN * 2.9)
        self.p(FadeIn(RE), VGroup(L1, RD, RCO).animate.set_opacity(1), rt=0.8)
        # Fin : marge de 10 s après la fin du SRT, à couper au montage
        self.at(T["fin_audio"])
        self.pause(10.0)
