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


# =====================================================================
#  Gestes inspirés de 3Blue1Brown (voir style-3b1b.md)
# =====================================================================
def contour(m, w=5):
    """Contour sombre derrière un texte posé sur un graphe ou un dessin (lisibilité)."""
    m.set_stroke(BLACK, width=w, background=True)
    return m




# =====================================================================
#  VIDÉO : bilan du chapitre 1.1 (Seconde) – Émission et propagation du son
#  Calée sur le SRT de l'enregistrement (5 min 31 s).
#  Charte style-3b1b.md : blanc et gris pour le neutre ; 3 couleurs d'accent seulement :
#  célérité v (bleu), durées T et Δt (vert), fréquence f (orange) ; jaune = mises en évidence ;
#  vert vif = résultats ; or = expression littérale. Tout en 2D (rendu rapide).
# =====================================================================

VC_ = CONC           # célérité, vitesse (bleu)
TC_ = VOL            # durées : période T, Δt (vert)
FC_ = "#FF862F"      # fréquence f (orange)
HL = ABSO            # jaune : « regardez ici »
CLAIR = "#E6E8EB"
GRIS2 = "#6B7280"
GRIS3 = "#3A3F48"
INK = "#111318"
DANGER = "#FF5555"

T = {
    "titre": 0.46, "naissance": 8.20, "vibration": 10.42, "membrane": 14.40, "cordes_voc": 15.20,
    "minuscules": 17.44, "caisse": 20.90, "amplifie": 22.44, "selectionne": 25.02,
    "propag": 28.51, "pousse": 31.47, "proche": 37.59, "oscillent": 41.01, "sur_place": 44.31,
    "ola": 46.37, "ola_vague": 48.31, "supporter": 50.29,
    "mecanique": 53.41, "milieu": 55.79, "exemples": 57.51, "vide": 61.29, "lune": 67.19,
    "vitesse": 73.55, "v340": 76.17, "eau": 84.17, "solides": 85.59, "depend": 88.29,
    "lumiere": 92.61, "million": 95.09, "orage": 100.91, "eclair": 102.37, "tonnerre": 105.27,
    "ex3s": 108.01, "lit": 113.71, "an": 119.37, "res": 127.95, "rep": 130.13,
    "voir": 134.41, "micro": 137.37, "ecran": 140.47, "motif": 142.41, "periodique": 145.81,
    "periode_T": 148.13, "T_s": 153.51, "freq": 155.97, "hz": 158.59, "rel_f": 162.05,
    "reperer": 167.93, "point": 170.77, "sommet": 173.29, "suit": 175.19, "un_motif": 181.03,
    "attention": 184.89, "descend": 187.11, "precis": 191.81,
    "ex4": 197.29, "motifs4": 199.59, "T_an": 202.85, "T_sci": 210.47,
    "f_lit": 216.31, "f_an": 222.01, "f_res": 228.89, "f_rep": 231.53,
    "hauteur": 235.29, "aigu": 238.25, "grave": 240.99, "la440": 244.61,
    "timbre": 250.27, "meme_periode": 254.75, "forme": 257.17, "timbre_mot": 258.47,
    "oreille": 260.93, "audible": 262.79, "infra": 268.03, "ultra": 270.93,
    "amplitude": 274.87, "intense": 277.09, "niveau": 278.97, "sonometre": 281.23,
    "non_prop": 284.75, "double": 287.25, "zero_db": 292.35, "danger": 295.41,
    "resume": 302.03, "r_vib": 302.93, "r_prop": 305.29, "r_lum": 312.15, "r_per": 314.75,
    "r_haut": 320.93, "r_audible": 325.91, "r_db": 328.61, "fin_audio": 331.37,
}


# ---------- Signaux ----------
def motif(th):
    """Signal périodique non sinusoïdal (période 2π) : un seul sommet le plus haut par motif."""
    return 0.75 * math.sin(th) + 0.35 * math.sin(2 * th + 0.9) + 0.12 * math.sin(3 * th + 0.3)


def guitare(th):
    return 0.7 * math.sin(th) + 0.3 * math.sin(2 * th + 0.4) + 0.2 * math.sin(3 * th + 1.1)


def piano(th):
    return 0.85 * math.sin(th) + 0.12 * math.sin(3 * th) + 0.08 * math.sin(5 * th + 0.7)


# ---------- Dessins 2D ----------
def haut_parleur(s=1.0):
    corps = Rectangle(width=0.45, height=0.7, stroke_color=WHITE, stroke_width=2.5, fill_color=GRIS3,
                      fill_opacity=1)
    pav = Polygon([0.225, 0.35, 0], [0.75, 0.75, 0], [0.75, -0.75, 0], [0.225, -0.35, 0], stroke_color=WHITE,
                  stroke_width=2.5, fill_color=GRIS3, fill_opacity=1)
    membrane = Line([0.75, 0.72, 0], [0.75, -0.72, 0], color=CLAIR, stroke_width=4)
    return VGroup(corps, pav, membrane).scale(s)


def micro(s=1.0):
    tete = RoundedRectangle(corner_radius=0.22, width=0.45, height=0.75, stroke_color=WHITE, stroke_width=2.5,
                            fill_color=GRIS3, fill_opacity=1)
    grille = VGroup(*[Line([-0.15, y, 0], [0.15, y, 0], color=GRIS2, stroke_width=1.5) for y in (0.15, 0.0, -0.15)])
    pied = Line([0, -0.38, 0], [0, -0.85, 0], color=WHITE, stroke_width=3)
    return VGroup(tete, grille, pied).scale(s)


def oreille(s=1.0):
    ext = ArcBetweenPoints([0.0, 0.7, 0], [0.05, -0.7, 0], angle=-1.9 * PI / 2).set_stroke(WHITE, 3)
    inte = ArcBetweenPoints([0.0, 0.3, 0], [0.05, -0.25, 0], angle=-1.6 * PI / 2).set_stroke(WHITE, 2.5)
    return VGroup(ext, inte).scale(s)


def eclair(s=1.0):
    pts = [[0, 0.9, 0], [-0.35, 0.05, 0], [-0.05, 0.05, 0], [-0.3, -0.9, 0], [0.35, 0.2, 0], [0.05, 0.2, 0],
           [0.3, 0.9, 0]]
    return Polygon(*pts, stroke_width=0, fill_color="#FFF3B0", fill_opacity=1).scale(s)


def bonhomme(s=1.0, c=CLAIR):
    tete = Circle(radius=0.16, stroke_width=0, fill_color=c, fill_opacity=1).move_to([0, 0.55, 0])
    corps = Line([0, 0.38, 0], [0, -0.1, 0], color=c, stroke_width=4)
    jambes = VGroup(Line([0, -0.1, 0], [-0.15, -0.5, 0], color=c, stroke_width=4),
                    Line([0, -0.1, 0], [0.15, -0.5, 0], color=c, stroke_width=4))
    return VGroup(tete, corps, jambes).scale(s)


def lune(s=1.0):
    disque = Circle(radius=1.0, stroke_width=0, fill_color="#B8BCC4", fill_opacity=1)
    crat = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#9096A0", fill_opacity=1).move_to([x, y, 0])
                    for x, y, r in [(-0.35, 0.3, 0.2), (0.3, -0.25, 0.25), (0.25, 0.45, 0.1), (-0.3, -0.45, 0.12)]])
    return VGroup(disque, crat).scale(s)


def lignes(*textes, fs=30, c=WHITE, w=LARGEUR, buff=0.14):
    return VGroup(*[tx(t, fs, c, w=w) for t in textes]).arrange(DOWN, aligned_edge=LEFT, buff=buff)


def axes2(xr, yr, xl, yl, centre, tips=True):
    a = Axes(x_range=xr, y_range=yr, x_length=xl, y_length=yl, tips=tips,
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
        """Compteur de temps qui avance aussi pendant les attentes (pour les animations continues)."""
        h = ValueTracker(0)
        h.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(h)
        return h

    def construct(self):
        self.t = 0.0
        self.hdr_q = None
        self.cur_q = None
        self.sous_titre = None
        self.hdr_ex = tx("Chapitre 1.1 · Émission et propagation du son", 22, SOFT).to_corner(UL, buff=0.4)

        # ---------- Titre ----------
        self.at(T["titre"])
        TIT = VGroup(tx("Bilan · Chapitre 1.1", 32, SOFT), tx("Émission et propagation", 64, WHITE, bold=True),
                     tx("du son", 64, WHITE, bold=True)).arrange(DOWN, buff=0.25)
        self.p(FadeIn(TIT, shift=UP * 0.2, lag_ratio=0.1), rt=1.5)

        # ---------- 1 · Émission ----------
        self.at(T["naissance"] - 1.1)
        self.p(FadeOut(TIT), FadeIn(self.hdr_ex), rt=0.6)
        self.set_q("1 · Émission")
        self.at(T["naissance"])
        TN = self.titre_ecran("Comment naît un son ?")
        # Corde de guitare qui vibre
        self.at(T["vibration"])
        X1, X2, YC = -5.6, -0.6, 0.6
        CHEV = VGroup(Dot([X1, YC, 0], radius=0.08, color=CLAIR), Dot([X2, YC, 0], radius=0.08, color=CLAIR))
        H = self.horloge()
        AMP = ValueTracker(0.35)
        CORDE = always_redraw(lambda: FunctionGraph(
            lambda x: YC + AMP.get_value() * math.sin(PI * (x - X1) / (X2 - X1)) * math.cos(2 * PI * 4 * H.get_value()),
            x_range=[X1, X2], color=WHITE, stroke_width=4))
        LCO = tx("corde de guitare", 26, SOFT).next_to([(X1 + X2) / 2, YC - 0.6, 0], DOWN, buff=0.1)
        VIB = tx("Vibration rapide", 36, WHITE, bold=True).move_to([3.4, 1.4, 0])
        self.p(FadeIn(CHEV), Create(CORDE), FadeIn(LCO), FadeIn(VIB, shift=UP * 0.1), rt=1.0)
        # Haut-parleur dont la membrane vibre
        self.at(T["membrane"])
        HP = haut_parleur(1.0).move_to([2.6, -0.6, 0])
        HP[2].add_updater(lambda m: m.set_x(HP[1].get_right()[0] + 0.06 * math.sin(2 * PI * 5 * H.get_value())))
        LHP = tx("membrane de haut-parleur", 24, SOFT).next_to(HP, DOWN, buff=0.25)
        self.p(FadeIn(HP), FadeIn(LHP), rt=0.6)
        self.at(T["cordes_voc"])
        LCV = tx("cordes vocales", 24, SOFT).next_to(LHP, DOWN, buff=0.2)
        self.p(FadeIn(LCV), rt=0.5)
        self.at(T["minuscules"])
        self.p(AMP.animate.set_value(0.06), rt=1.2)
        FAI = VGroup(tx("Vibrations minuscules", 30, WHITE), tx("→ son faible", 30, WHITE)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.1).move_to([-3.1, -1.9, 0])
        self.apparait(FAI, rt=0.6)
        # Caisse de résonance : le son est amplifié
        self.at(T["caisse"] - 0.4)
        HP[2].clear_updaters()
        self.p(FadeOut(VGroup(HP, LHP, LCV, VIB, FAI)), rt=0.4)
        CAISSE = VGroup(Ellipse(width=5.4, height=2.2, stroke_color=CLAIR, stroke_width=3, fill_color="#5A4632",
                                fill_opacity=0.6),
                        Circle(radius=0.38, stroke_color=CLAIR, stroke_width=2.5, fill_color=INK, fill_opacity=1))
        CAISSE.move_to([(X1 + X2) / 2, YC, 0])
        CAISSE[1].shift(RIGHT * 0.4)
        LCA = tx("caisse de résonance", 26, WHITE, bold=True).next_to(CAISSE, DOWN, buff=0.2)
        self.p(FadeIn(CAISSE), FadeOut(LCO), FadeIn(LCA), rt=0.8)
        self.bring_to_front(CORDE, CHEV)
        self.at(T["amplifie"])
        ONDES = VGroup(*[Arc(radius=0.6 + 0.45 * k, angle=PI / 2, start_angle=-PI / 4, stroke_color=WHITE,
                             stroke_width=4 - 0.5 * k).move_arc_center_to([X2 + 0.3, YC, 0]) for k in range(5)])
        AMPL = tx("Elle amplifie le son", 32, WHITE, bold=True).move_to([3.9, 1.6, 0])
        self.p(LaggedStart(*[Create(o) for o in ONDES], lag_ratio=0.2), FadeIn(AMPL), rt=1.5)
        self.at(T["selectionne"])
        SEL = tx("et sélectionne certaines fréquences", 26, SOFT, w=5.6).next_to(AMPL, DOWN, buff=0.25)
        self.apparait(SEL, rt=0.6)

        # ---------- 2 · Propagation ----------
        self.at(T["propag"] - 1.1)
        self.remove(CORDE)
        self.vider(rt=0.6, garder=(H,))
        self.set_q("2 · Propagation")
        self.at(T["propag"])
        TP = self.titre_ecran("Comment le son arrive-t-il à nos oreilles ?", fs=36)
        HP2 = haut_parleur(1.0).move_to([-6.0, 0.9, 0])
        OR = oreille(1.0).move_to([6.2, 0.9, 0])
        XS = HP2.get_right()[0] + 0.15
        XO = 5.6
        COLS, LIGS = 24, 5
        PAS = (XO - XS) / COLS
        C_ONDE = 3.0            # vitesse d'avance du front à l'écran (unités par seconde)
        T0 = ValueTracker(1e9)  # instant de départ de la vibration (en temps d'horloge)
        A_M = 0.12

        def depl(x0):
            t = H.get_value() - T0.get_value() - (x0 - XS) / C_ONDE
            return A_M * math.sin(2 * PI * 1.2 * t) if t > 0 else 0.0
        MOLS = VGroup()
        for i in range(LIGS):
            for j in range(COLS):
                x0 = XS + (j + 0.5) * PAS + (0.08 if i % 2 else -0.08)
                y0 = 0.9 + (i - (LIGS - 1) / 2) * 0.34
                d = Dot([x0, y0, 0], radius=0.07, color=CLAIR)
                d.add_updater(lambda m, x0=x0, y0=y0: m.move_to([x0 + depl(x0), y0, 0]))
                MOLS.add(d)
        HP2[2].add_updater(lambda m: m.set_x(HP2[1].get_right()[0]
                                             + 0.06 * math.sin(2 * PI * 1.2 * max(H.get_value() - T0.get_value(), 0))))
        LMOL = tx("molécules d'air", 24, SOFT).next_to(MOLS, DOWN, buff=0.25)
        self.p(FadeIn(HP2), FadeIn(OR), FadeIn(MOLS), FadeIn(LMOL), rt=1.0)
        self.at(T["pousse"])
        T0.set_value(H.get_value())
        self.pause(0.1)
        self.at(T["proche"])
        PP = tx("La vibration se transmet de proche en proche", 32, WHITE, bold=True).move_to(DOWN * 1.2)
        self.apparait(PP)
        # Une molécule repérée : elle oscille sur place
        self.at(T["oscillent"])
        REP = MOLS[2 * COLS + 9]
        x_rep = XS + 9.5 * PAS + (-0.08)
        REP.set_color(HL)
        REP.scale(1.5)
        GUIDE = DashedLine([x_rep, 0.9 - 0.8, 0], [x_rep, 0.9 + 0.8, 0], color=HL, stroke_width=2)
        self.p(FadeOut(PP), Create(GUIDE), Indicate(REP, color=HL, scale_factor=1.6), rt=1.0)
        self.at(T["sur_place"])
        OSC = VGroup(tx("Les molécules ne voyagent pas :", 30, WHITE),
                     tx("elles oscillent sur place", 30, WHITE, bold=True)).arrange(DOWN, buff=0.1).move_to(DOWN * 1.4)
        self.apparait(OSC, rt=0.6)
        # La ola : la vague avance, les supporters restent à leur place
        self.at(T["ola"])
        SUP = VGroup()
        for k in range(16):
            xk = -5.4 + k * 0.72
            b = bonhomme(0.7).move_to([xk, -2.6, 0])
            b.add_updater(lambda m, xk=xk: m.move_to(
                [xk, -2.6 + 0.35 * math.exp(-((xk - (-6.5 + 2.4 * ((H.get_value() - T0.get_value()) % 6.0))) ** 2) / 0.4),
                 0]))
            SUP.add(b)
        LOLA = tx("une ola", 24, SOFT).next_to(SUP, LEFT, buff=0.2).shift(UP * 0.1)
        self.p(FadeOut(OSC), VGroup(MOLS, LMOL).animate.set_opacity(0.35), FadeIn(SUP), rt=1.0)
        self.at(T["ola_vague"])
        FV = Arrow(start=[-3.0, -1.5, 0], end=[3.0, -1.5, 0], color=WHITE, buff=0, stroke_width=4,
                   max_tip_length_to_length_ratio=0.06)
        LFV = tx("la vague avance", 26, WHITE).next_to(FV, UP, buff=0.1)
        self.p(GrowArrow(FV), FadeIn(LFV), rt=0.8)
        self.at(T["supporter"])
        LSU = tx("chaque supporter reste à sa place", 26, WHITE, bold=True).next_to(FV, DOWN, buff=0.15)
        LSU.shift(DOWN * 0.0)
        self.p(FadeIn(LSU), rt=0.6)
        # Onde mécanique : besoin d'un milieu matériel
        self.at(T["mecanique"])
        for b in SUP:
            b.clear_updaters()
        self.p(FadeOut(SUP), FadeOut(FV), FadeOut(LFV), FadeOut(LSU), VGroup(MOLS, LMOL).animate.set_opacity(1),
               rt=0.6)
        OM = tx("Le son est une onde mécanique", 34, WHITE, bold=True).move_to(DOWN * 1.2)
        self.apparait(OM, rt=0.6)
        self.at(T["milieu"])
        MM = tx("Il a besoin d'un milieu matériel", 30, WHITE).next_to(OM, DOWN, buff=0.25)
        self.apparait(MM, rt=0.6)
        self.souligner(MM)
        self.at(T["exemples"])
        EXM = tx("air · eau · solide", 28, SOFT).next_to(MM, DOWN, buff=0.25)
        self.apparait(EXM, rt=0.5)
        # Le vide : plus de molécules, plus de son
        self.at(T["vide"])
        self.p(FadeOut(VGroup(OM, MM, EXM)), FadeOut(LMOL), rt=0.5)
        for d in MOLS:
            d.clear_updaters()
        self.p(FadeOut(MOLS, lag_ratio=0.02), FadeOut(GUIDE), rt=1.0)
        LVI = VGroup(tx("Dans le vide :", 34, WHITE, bold=True), tx("pas de molécules → pas de son", 32, WHITE)).arrange(
            DOWN, buff=0.15).move_to([0, 0.9, 0])
        BARRE_O = Cross(OR, stroke_color=DANGER, stroke_width=5).scale(0.8)
        self.p(FadeIn(LVI), Create(BARRE_O), rt=0.8)
        self.at(T["lune"])
        LU = lune(0.85).move_to([-2.6, -1.9, 0])
        LLU = VGroup(tx("Sur la Lune : pas d'atmosphère,", 28, WHITE), tx("les sons ne se propagent pas", 28, WHITE)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.1).next_to(LU, RIGHT, buff=0.5)
        self.p(FadeIn(LU, shift=UP * 0.2), FadeIn(LLU), rt=1.0)

        # ---------- 3 · Vitesse ----------
        self.at(T["vitesse"] - 1.1)
        HP2[2].clear_updaters()
        self.vider(rt=0.6, garder=(H,))
        self.set_q("3 · Vitesse")
        self.at(T["vitesse"])
        TV = self.titre_ecran("À quelle vitesse se propage le son ?")
        self.at(T["v340"])
        V340 = VGroup(row(mx("v", VC_, 96), mx(r"\approx", WHITE, 96), mx("340", WHITE, 96),
                          mx(r"\mathrm{m\cdot s^{-1}}", UNIT, 72), buff=0.3),
                      tx("dans l'air, à 20 °C", 30, SOFT)).arrange(DOWN, buff=0.3).move_to(UP * 0.9)
        self.p(Write(V340[0]), FadeIn(V340[1]), rt=1.5)
        self.designer(V340[0][2], rt=0.9)
        # Plus vite dans l'eau et dans les solides
        self.at(T["eau"])
        X0B, ECH_V = -3.0, 6.3 / 6000          # longueur des barres proportionnelle à la célérité

        def barre_v(y, v, vtex, nom):
            L = v * ECH_V
            r = Rectangle(width=L, height=0.5, stroke_width=0, fill_color=VC_, fill_opacity=0.85)
            r.move_to([X0B + L / 2, y, 0])
            n = tx(nom, 30, WHITE).next_to([X0B, y, 0], LEFT, buff=0.3)
            vv = row(mx(r"\approx", WHITE, 40), val(vtex, r"\mathrm{m\cdot s^{-1}}", WHITE, 40), buff=0.12)
            vv.next_to(r, RIGHT, buff=0.25)
            return VGroup(r, n, vv)
        BA = barre_v(0.0, 340, "340", "air")
        BE = barre_v(-0.9, 1500, r"1\,500", "eau")
        BS = barre_v(-1.8, 5900, r"5\,900", "solides (acier)")
        self.p(V340.animate.scale(0.6).move_to([-3.8, 1.8, 0]), FadeIn(BA[1]), GrowFromEdge(BA[0], LEFT),
               FadeIn(BE[1]), GrowFromEdge(BE[0], LEFT), FadeIn(BA[2], shift=RIGHT * 0.15),
               FadeIn(BE[2], shift=RIGHT * 0.15), rt=1.2)
        self.at(T["solides"])
        self.p(FadeIn(BS[1]), GrowFromEdge(BS[0], LEFT), rt=1.2)
        self.p(FadeIn(BS[2], shift=RIGHT * 0.15), rt=0.5)
        self.designer(BS[2][1][0], VC_, rt=0.8)
        self.at(T["depend"])
        DEP = tx("La célérité dépend du milieu et de la température", 28, WHITE).move_to(DOWN * 2.85)
        self.apparait(DEP, rt=0.6)
        # Comparaison avec la lumière
        self.at(T["lumiere"])
        self.p(FadeOut(VGroup(BA, BE, BS, DEP)), V340.animate.scale(1 / 0.6 * 0.8).move_to([-3.2, 1.0, 0]), rt=0.8)
        CL = VGroup(row(mx("c", WHITE, 77), mx("=", WHITE, 77), mx(r"300\,000", WHITE, 77),
                        mx(r"\mathrm{km\cdot s^{-1}}", UNIT, 58), buff=0.25),
                    tx("lumière", 28, SOFT)).arrange(DOWN, buff=0.25).move_to([3.2, 1.0, 0])
        self.p(FadeIn(CL[0]), FadeIn(CL[1]), rt=1.0)
        self.at(T["million"])
        MIL = tx("≈ 1 million de fois plus rapide", 34, WHITE, bold=True).move_to(DOWN * 1.8)
        self.apparait(MIL, rt=0.6)
        self.designer(CL[0][2], rt=0.9)
        # L'orage : la lumière arrive tout de suite, le son plus tard
        self.at(T["orage"] - 0.5)
        self.p(FadeOut(V340), FadeOut(CL), FadeOut(MIL), FadeOut(TV), rt=0.5)
        self.at(T["orage"])
        SOL = Line([-6.5, -1.6, 0], [6.5, -1.6, 0], color=GRIS2, stroke_width=2)
        NUAGE = VGroup(*[Circle(radius=r, stroke_width=0, fill_color=GRIS3, fill_opacity=1).move_to([x, y, 0])
                         for x, y, r in [(-5.4, 2.0, 0.5), (-4.8, 2.25, 0.6), (-4.2, 2.0, 0.5), (-4.8, 1.8, 0.45)]])
        OBS = bonhomme(1.0).move_to([4.8, -1.05, 0])
        LOB = tx("observateur", 22, SOFT).next_to(OBS, DOWN, buff=0.35)
        self.p(FadeIn(SOL), FadeIn(NUAGE), FadeIn(OBS), FadeIn(LOB), rt=0.8)
        self.at(T["eclair"])
        ECL = eclair(1.0).move_to([-4.8, 0.6, 0])
        FLASH = Line([-4.5, 0.6, 0], [4.6, -0.6, 0], color="#FFF3B0", stroke_width=6)
        CH = ValueTracker(0.0)
        CHRONO = always_redraw(lambda: row(mx(r"\Delta t =", TC_, 52),
                                           DecimalNumber(CH.get_value(), num_decimal_places=1, font_size=52),
                                           mx(r"\mathrm{s}", UNIT, 52), buff=0.15).move_to([0, 2.6, 0]))
        self.p(FadeIn(ECL, scale=1.3), Create(FLASH), rt=0.4)
        self.p(FadeOut(FLASH), FadeIn(CHRONO), rt=0.4)
        self.add(CHRONO)
        self.at(T["eclair"] + 0.8)
        FRONT = Arc(radius=0.1, angle=PI / 2, start_angle=-PI / 4, stroke_color=WHITE, stroke_width=4)
        FRONT.move_arc_center_to([-4.6, 0.0, 0])
        FRONT_FIN = Arc(radius=9.2, angle=0.4, start_angle=-0.2, stroke_color=WHITE, stroke_width=4)
        FRONT_FIN.move_arc_center_to([-4.6, 0.0, 0])
        self.p(Transform(FRONT, FRONT_FIN), CH.animate.set_value(3.0), rate_func=linear, rt=3.0)
        LTO = tx("tonnerre !", 30, WHITE, bold=True).next_to(OBS, UP, buff=0.3)
        self.p(FadeIn(LTO), FadeOut(FRONT), Indicate(OBS, color=HL), rt=0.6)
        # Calcul de la distance de l'orage
        self.at(T["ex3s"] - 0.5)
        self.remove(CHRONO)
        self.vider(rt=0.5, garder=(H,))
        self.at(T["ex3s"])
        self.question("Le tonnerre arrive 3 s après l'éclair. À quelle distance est l'orage ?", rt=1.0)
        DON = carte_donnees(row(mx("v", VC_, 46), mx("=", WHITE, 46), val("340", (r"\mathrm{m\cdot}", r"\mathrm{s^{-1}}"),
                                                                         WHITE, 46)),
                            row(mx(r"\Delta t", TC_, 46), mx("=", WHITE, 46), val("3", r"\mathrm{s}", WHITE, 46)))
        DON.move_to([-4.6, 0.6, 0])
        self.p(FadeIn(DON), rt=0.8)
        self.at(T["lit"])
        LIT = row(mx("d", WHITE, 80), mx("=", WHITE, 80), mx("v", VC_, 80), mx(r"\times", WHITE, 80),
                  mx(r"\Delta t", TC_, 80), buff=0.2).move_to([0, 1.0, 0]).align_to([-1.6, 0, 0], LEFT)
        self.p(Write(LIT), rt=1.0)
        self.encadre(LIT, rt=0.8)
        self.at(T["an"])
        nV = val("340", (r"\mathrm{m\cdot}", r"\mathrm{s^{-1}}"), WHITE, 60)
        nT = val("3", r"\mathrm{s}", WHITE, 60)
        AN = row(mx("d", WHITE, 60), mx("=", WHITE, 60), nV, mx(r"\times", WHITE, 60), nT, buff=0.2)
        AN.move_to([0, -0.8, 0]).align_to(LIT, LEFT)
        self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), Write(AN[3]), rt=0.4)
        self.vol(DON[0][0][2], nV, rt=0.8)
        self.vol(DON[0][1][2], nT, rt=0.8)
        self.barrer(nV[1][1], nT[1][0], rt=0.8)
        self.at(T["res"])
        RS = row(mx("d", WHITE, 60), mx("=", WHITE, 60), val(r"1\,020", r"\mathrm{m}", RES, 60), buff=0.2)
        RS.move_to([0, -2.0, 0]).align_to(LIT, LEFT)
        self.p(Write(RS), rt=0.8)
        self.eclair(RS[2], RES)
        self.at(T["rep"])
        self.reponse("L'orage est à environ 1 km.", rt=1.0)

        # ---------- 4 · Période et fréquence ----------
        self.at(T["voir"] - 1.1)
        self.cur_q = None
        self.vider(rt=0.6, garder=(H,))
        self.set_q("4 · Période et fréquence")
        self.at(T["voir"])
        TS = self.titre_ecran("Comment « voir » un son ?")
        # Signal du microphone (période 2,5 ms), affiché dans un repère orienté et gradué
        P = 2.5

        def sig(t):
            return motif(TAU * t / P)
        self.at(T["micro"])
        MIC = micro(1.0).move_to([-5.6, 0.3, 0])
        ECR = RoundedRectangle(corner_radius=0.15, width=9.0, height=3.6, stroke_color=GRIS2, stroke_width=2)
        ECR.move_to([1.9, 0.2, 0])
        FIL = Line(MIC.get_bottom(), [ECR.get_left()[0], -0.6, 0], color=GRIS2, stroke_width=2)
        LMI = tx("microphone", 22, SOFT).next_to(MIC, UP, buff=0.2)
        self.p(FadeIn(MIC), FadeIn(LMI), Create(FIL), Create(ECR), rt=1.2)
        self.at(T["ecran"])
        RS_ = repere([0, 10.5, 1], [-1.2, 1.2, 0.5], 6.4, 2.2, [1.6, 0.3, 0], xticks=range(0, 11),
                     xnums=[0, 2, 4, 6, 8, 10], yticks=[-1, 0, 1], ynums=[-1, 0, 1], fs=22)
        AXS = RS_[0]
        SIG = AXS.plot(sig, x_range=[0, 10, 0.01], color=WHITE, stroke_width=3)
        self.p(FadeIn(RS_[1]), Create(SIG), rt=1.5)
        self.at(T["motif"])
        MOTIFS = VGroup(*[AXS.plot(sig, x_range=[k * P, (k + 1) * P, 0.01], color=HL, stroke_width=5)
                          for k in range(4)])
        self.p(LaggedStart(*[ShowPassingFlash(m.copy(), time_width=0.6) for m in MOTIFS], lag_ratio=0.5), rt=2.5)
        self.at(T["periodique"])
        LPE = tx("Le signal est périodique", 30, WHITE, bold=True).move_to(DOWN * 2.3)
        self.apparait(LPE, rt=0.6)
        # Période T
        self.at(T["periode_T"])
        BT = BraceBetweenPoints(AXS.c2p(P, 0.95), AXS.c2p(2 * P, 0.95), UP, color=TC_)
        LT = mx("T", TC_, 48).next_to(BT, UP, buff=0.06)
        self.p(FadeOut(LPE), Create(MOTIFS[1]), GrowFromCenter(BT), FadeIn(LT), rt=1.0)
        DT = tx("Période T : durée du plus petit motif qui se répète", 28, WHITE).move_to(DOWN * 2.3)
        self.apparait(DT, rt=0.6)
        self.at(T["T_s"])
        UT = tx("(en s)", 26, SOFT).next_to(DT, RIGHT, buff=0.2)
        self.p(FadeIn(UT), rt=0.4)
        self.at(T["freq"])
        DF = tx("Fréquence f : nombre de motifs par seconde", 28, WHITE).move_to(DOWN * 2.85)
        self.p(FadeIn(DF, shift=UP * 0.1), VGroup(DT, UT).animate.set_opacity(0.4), rt=0.6)
        self.at(T["hz"])
        UF = tx("(en Hz)", 26, SOFT).next_to(DF, RIGHT, buff=0.2)
        self.p(FadeIn(UF), rt=0.4)
        self.at(T["rel_f"])
        self.p(FadeOut(VGroup(DT, UT, DF, UF)), rt=0.4)
        FT = row(mx("f", FC_, 80), mx("=", WHITE, 80), frac(mx("1", WHITE, 80), mx("T", TC_, 80)), buff=0.25)
        FT.move_to(DOWN * 2.7)
        self.p(Write(FT), rt=1.0)
        self.eclair(FT, rt=1.0)

        # Repérer une période : méthode sur un signal non sinusoïdal
        self.at(T["reperer"] - 0.6)
        self.vider(rt=0.6, garder=(H,))
        self.at(T["reperer"])
        TR = self.titre_ecran("Comment repérer une période ?")
        RM_ = repere([0, 6.5, 0.5], [-1.2, 1.2, 0.5], 10.4, 3.0, [-0.3, 0.2, 0], xticks=[k * 0.5 for k in range(14)],
                     xnums=range(0, 7), yticks=[-1, 0, 1], ynums=[-1, 0, 1])
        AXM = RM_[0]
        SM = AXM.plot(sig, x_range=[0, 6.5, 0.01], color=WHITE, stroke_width=4)
        self.p(FadeIn(RM_[1]), Create(SM), rt=1.5)
        self.at(T["point"])
        TS0 = 0.633 * P / TAU                        # le sommet le plus haut du motif
        P0 = Dot(AXM.c2p(TS0, sig(TS0)), radius=0.11, color=HL)
        self.at(T["sommet"])
        self.p(FadeIn(P0, scale=0.3), rt=0.5)
        self.p(Indicate(P0, color=HL, scale_factor=1.8), rt=0.7)
        self.at(T["suit"])
        CHEMIN = AXM.plot(sig, x_range=[TS0, TS0 + P, 0.01], color=HL, stroke_width=6)
        MOB = Dot(AXM.c2p(TS0, sig(TS0)), radius=0.11, color=HL)
        HAUT = DashedLine(AXM.c2p(0, sig(TS0)), AXM.c2p(6.5, sig(TS0)), color=GRIS2, stroke_width=2)
        self.p(Create(HAUT), rt=0.5)
        self.p(Create(CHEMIN), MoveAlongPath(MOB, CHEMIN), rate_func=linear, rt=3.5)
        self.at(T["un_motif"])
        BT2 = BraceBetweenPoints(AXM.c2p(TS0, 1.0), AXM.c2p(TS0 + P, 1.0), UP, color=TC_)
        LT2 = mx("T", TC_, 56).next_to(BT2, UP, buff=0.08)
        UM = tx("Un motif complet", 28, WHITE, bold=True).move_to(DOWN * 2.4)
        self.p(GrowFromCenter(BT2), FadeIn(LT2), FadeIn(UM), Indicate(MOB, color=HL, scale_factor=1.8), rt=1.0)
        # Attention : même hauteur, mais pas même sens
        self.at(T["attention"])
        self.p(FadeOut(VGroup(CHEMIN, MOB, P0, HAUT, BT2, LT2, UM)), rt=0.5)
        TM, TD = 6.09 * P / TAU, 3.46 * P / TAU     # passages par 0 : en montant, puis en descendant
        NIV = DashedLine(AXM.c2p(0, 0), AXM.c2p(6.5, 0), color=GRIS2, stroke_width=2)
        PA = Dot(AXM.c2p(TM, 0), radius=0.11, color=HL)
        LPA = tx("monte", 22, WHITE).next_to(PA, UL, buff=0.08)
        self.p(Create(NIV), FadeIn(PA, scale=0.3), FadeIn(LPA), rt=0.8)
        self.at(T["descend"])
        PB = Dot(AXM.c2p(TD + P, 0), radius=0.11, color=WHITE)
        LPB = tx("descend", 22, WHITE).next_to(PB, UR, buff=0.08)
        CRB = Cross(PB, stroke_color=DANGER, stroke_width=5).scale(2.2)
        self.p(FadeIn(PB, scale=0.3), FadeIn(LPB), rt=0.6)
        self.p(Create(CRB), rt=0.5)
        PC_ = Dot(AXM.c2p(TM + P, 0), radius=0.11, color=HL)
        BT3 = BraceBetweenPoints(AXM.c2p(TM, 1.0), AXM.c2p(TM + P, 1.0), UP, color=TC_)
        LT3 = mx("T", TC_, 52).next_to(BT3, UP, buff=0.08)
        self.p(FadeIn(PC_, scale=0.3), GrowFromCenter(BT3), FadeIn(LT3), rt=1.0)
        AT = tx("Même hauteur ET même sens", 30, WHITE, bold=True).move_to(DOWN * 2.6)
        self.apparait(AT, rt=0.6)
        # Plus précis : plusieurs périodes
        self.at(T["precis"])
        self.p(FadeOut(VGroup(NIV, PA, LPA, PB, LPB, CRB, PC_, BT3, LT3, AT)), rt=0.5)
        PR = tx("Plus précis : mesurer plusieurs périodes, puis diviser", 28, WHITE).move_to(DOWN * 2.6)
        self.apparait(PR, rt=0.6)

        # Exemple : 4 motifs durent 10 ms (sommets à 1 ; 3,5 ; 6 ; 8,5 et 11 ms)
        def sig4(t):
            return motif(TAU * (t - 1) / P + 0.633)
        self.at(T["ex4"] - 0.6)
        self.vider(rt=0.6, garder=(H,))
        self.at(T["ex4"])
        RE_ = repere([0, 12, 1], [-1.2, 1.2, 0.5], 10.4, 2.2, [-0.2, 1.25, 0], xticks=range(0, 13),
                     xnums=range(0, 13, 1), yticks=[-1, 0, 1], ynums=[-1, 0, 1], fs=22)
        AXE = RE_[0]
        SE = AXE.plot(sig4, x_range=[0, 12, 0.01], color=WHITE, stroke_width=3)
        self.p(FadeIn(RE_[1]), Create(SE), rt=1.2)
        self.at(T["motifs4"])
        PTS4 = VGroup(*[Dot(AXE.c2p(1 + k * P, sig4(1)), radius=0.08, color=HL) for k in range(5)])
        B4 = BraceBetweenPoints(AXE.c2p(1, 0.95), AXE.c2p(11, 0.95), UP, color=TC_)
        L4 = row(mx(r"4\,T", TC_, 46), mx("=", WHITE, 46), val("10", r"\mathrm{ms}", WHITE, 46), buff=0.15)
        L4.next_to(B4, UP, buff=0.06)
        self.p(LaggedStart(*[FadeIn(d, scale=0.3) for d in PTS4], lag_ratio=0.3), rt=1.2)
        self.p(GrowFromCenter(B4), FadeIn(L4), rt=0.8)
        # T = 10 ms / 4 = 2,5 ms, puis conversion en secondes
        self.at(T["T_an"])
        TAN = row(mx("T", TC_, 56), mx("=", WHITE, 56),
                  frac(val("10", r"\mathrm{ms}", WHITE, 56), mx("4", WHITE, 56)), mx("=", WHITE, 56),
                  val(r"2{,}5", r"\mathrm{ms}", WHITE, 56), buff=0.2)
        TAN.move_to([0, -1.3, 0]).align_to([-4.6, 0, 0], LEFT)
        self.p(Write(VGroup(TAN[0], TAN[1], TAN[2][1], TAN[2][2])), rt=0.6)
        self.vol(L4[2], TAN[2][0], rt=0.8)
        self.p(Write(VGroup(TAN[3], TAN[4])), rt=0.8)
        self.at(T["T_sci"])
        CV = MathTex("T", "=", r"2{,}5", r"\times", r"1\ \mathrm{ms}", font_size=56)
        CV[0].set_color(TC_)
        CV.move_to([0, -2.7, 0]).align_to(TAN, LEFT)
        self.p(Write(CV), rt=0.8)
        CV2 = MathTex("T", "=", r"2{,}5", r"\times", r"10^{-3}\ \mathrm{s}", font_size=56)
        CV2[0].set_color(TC_)
        CV2.move_to(CV).align_to(CV, LEFT)
        self.deduire(CV, CV2, rt=1.0)
        # f = 1 / T
        self.at(T["f_lit"] - 0.6)
        DON2 = carte_donnees(row(mx("T", TC_, 44), mx("=", WHITE, 44),
                                 val(r"2{,}5\times10^{-3}", r"\mathrm{s}", WHITE, 44)))
        DON2.move_to([-4.3, 1.0, 0])
        restes = [m for m in self.mobjects if m not in (self.hdr_ex, self.hdr_q, CV2, H)]
        self.p(FadeTransform(CV2, DON2[0][0]), FadeIn(DON2[1]), FadeIn(DON2[2]), *[FadeOut(m) for m in restes],
               rt=0.6)
        self.at(T["f_lit"])
        LITF = row(mx("f", FC_, 80), mx("=", WHITE, 80), frac(mx("1", WHITE, 80), mx("T", TC_, 80)), buff=0.2)
        LITF.move_to([0, 1.0, 0]).align_to([-0.8, 0, 0], LEFT)
        self.p(Write(LITF), rt=1.0)
        self.encadre(LITF, rt=0.8)
        self.at(T["f_an"])
        dF = val(r"2{,}5\times10^{-3}", r"\mathrm{s}", WHITE, 56)
        ANF = row(mx("f", FC_, 56), mx("=", WHITE, 56), frac(mx("1", WHITE, 56), dF), buff=0.2)
        ANF.move_to([0, -0.95, 0]).align_to(LITF, LEFT)
        self.tag_an(ANF)
        self.p(Write(VGroup(ANF[0], ANF[1], ANF[2][0], ANF[2][1])), rt=0.5)
        self.vol(DON2[0][0][2], dF, rt=0.9)
        self.at(T["f_res"])
        RF = row(mx("f", FC_, 60), mx("=", WHITE, 60), val("400", r"\mathrm{Hz}", RES, 60), buff=0.2)
        RF.move_to([0, -2.3, 0]).align_to(LITF, LEFT)
        self.p(Write(RF), rt=0.8)
        self.eclair(RF[2], RES)
        self.at(T["f_rep"])
        self.p(VGroup(LITF, ANF, RF, DON2).animate.shift(UP * 0.25), rt=0.4)
        self.reponse("Le son a une fréquence de 400 Hz.", rt=1.0)

        # ---------- 5 · Hauteur et timbre ----------
        self.at(T["hauteur"] - 1.1)
        self.vider(rt=0.6, garder=(H,))
        self.set_q("5 · Hauteur et timbre")
        self.at(T["hauteur"])
        TH = self.titre_ecran("La fréquence fixe la hauteur du son")
        FQ = ValueTracker(300)
        RH_ = repere([0, 10, 1], [-1.2, 1.2, 0.5], 10.0, 2.4, [-0.3, 0.55, 0], xticks=range(0, 11),
                     xnums=range(0, 11, 2), yticks=[-1, 0, 1], ynums=[-1, 0, 1])
        AXH = RH_[0]
        ONDE = always_redraw(lambda: AXH.plot(lambda t: math.sin(TAU * FQ.get_value() * t / 1000),
                                              x_range=[0, 10, 0.01], color=WHITE, stroke_width=3))
        AFF = always_redraw(lambda: row(mx("f", FC_, 52), mx("=", WHITE, 52),
                                        DecimalNumber(FQ.get_value(), num_decimal_places=0, font_size=52),
                                        mx(r"\mathrm{Hz}", UNIT, 52), buff=0.15).move_to([0, -1.75, 0]))
        self.p(FadeIn(RH_[1]), Create(ONDE), FadeIn(AFF), rt=1.0)
        self.add(ONDE, AFF)
        self.at(T["aigu"])
        LAI = tx("aigu", 40, WHITE, bold=True).move_to([4.6, -1.75, 0])
        self.p(FQ.animate.set_value(900), FadeIn(LAI), rt=2.0)
        self.at(T["grave"])
        LGR = tx("grave", 40, WHITE, bold=True).move_to([-4.6, -1.75, 0])
        self.p(FQ.animate.set_value(150), FadeIn(LGR), LAI.animate.set_opacity(0.3), rt=2.0)
        self.at(T["la440"])
        LLA = tx("La du diapason", 32, WHITE).move_to(DOWN * 2.75)
        self.p(FQ.animate.set_value(440), FadeOut(LAI), FadeOut(LGR), FadeIn(LLA), rt=2.0)
        self.designer(LLA, rt=0.8)
        # Le timbre : même période, formes différentes
        self.at(T["timbre"] - 0.5)
        self.remove(ONDE, AFF)
        self.vider(rt=0.5, garder=(H,))
        self.at(T["timbre"])
        TT = self.titre_ecran("Même note, sons différents")
        RG_ = repere([0, 7.5, 0.5], [-1.2, 1.2, 0.5], 8.0, 1.6, [0.6, 1.3, 0], xticks=[k * 0.5 for k in range(16)],
                     yticks=[-1, 0, 1], ynums=[-1, 0, 1], fs=20)
        RP_ = repere([0, 7.5, 0.5], [-1.2, 1.2, 0.5], 8.0, 1.6, [0.6, -1.1, 0], xticks=[k * 0.5 for k in range(16)],
                     xnums=range(0, 8), yticks=[-1, 0, 1], ynums=[-1, 0, 1], fs=20)
        AXG, AXP = RG_[0], RP_[0]
        SG = AXG.plot(lambda t: guitare(TAU * t / P), x_range=[0, 7.5, 0.01], color=WHITE, stroke_width=3)
        SP = AXP.plot(lambda t: piano(TAU * t / P), x_range=[0, 7.5, 0.01], color=WHITE, stroke_width=3)
        LG = tx("guitare", 28, SOFT).move_to([-5.2, 1.3, 0])
        LP = tx("piano", 28, SOFT).move_to([-5.2, -1.1, 0])
        self.p(FadeIn(RG_[1]), Create(SG), FadeIn(LG), rt=1.2)
        self.p(FadeIn(RP_[1]), Create(SP), FadeIn(LP), rt=1.2)
        self.at(T["meme_periode"])
        GUIDES = VGroup(*[DashedLine(AXG.c2p(k * P, 1.2), AXP.c2p(k * P, -1.2), color=TC_, stroke_width=2)
                          for k in range(1, 3)])
        LMP = mx("T", TC_, 44).next_to(GUIDES, UP, buff=0.05)
        self.p(LaggedStart(*[Create(g) for g in GUIDES], lag_ratio=0.3), FadeIn(LMP), rt=1.0)
        self.at(T["forme"])
        self.p(Indicate(SG, color=HL, scale_factor=1.02), Indicate(SP, color=HL, scale_factor=1.02), rt=1.0)
        self.at(T["timbre_mot"])
        LTI = tx("C'est le timbre", 38, WHITE, bold=True).move_to(DOWN * 2.85)
        self.apparait(LTI, rt=0.6)
        self.souligner(LTI)

        # ---------- 6 · L'oreille ----------
        self.at(T["oreille"] - 1.1)
        self.vider(rt=0.6, garder=(H,))
        self.set_q("6 · L'oreille")
        self.at(T["oreille"])
        TO = self.titre_ecran("Et notre oreille ?")
        # Échelle des fréquences (logarithmique) : infrasons, audible, ultrasons
        X_L, X_R, Y_E = -6.0, 5.6, 0.4

        def x_f(f):
            return X_L + math.log10(f) / 6 * (X_R - X_L)       # de 1 Hz à 1 MHz
        AXF = Arrow([X_L, Y_E, 0], [X_R + 0.5, Y_E, 0], buff=0, color=GRIS2, stroke_width=2.5, tip_length=0.16,
                    max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
        GR = VGroup(*[VGroup(Line([x_f(f), Y_E - 0.08, 0], [x_f(f), Y_E + 0.08, 0], color=GRIS2, stroke_width=2),
                             mx(lab, SOFT, 30).next_to([x_f(f), Y_E, 0], DOWN, buff=0.15))
                      for f, lab in [(1, r"1\ \mathrm{Hz}"), (20, r"20\ \mathrm{Hz}"), (1000, r"1\ \mathrm{kHz}"),
                                     (20000, r"20\ \mathrm{kHz}"), (1e6, r"1\ \mathrm{MHz}")]])
        LFR = mx("f", FC_, 44).next_to(AXF.get_end(), UP, buff=0.12)
        self.p(GrowArrow(AXF), FadeIn(GR), FadeIn(LFR), rt=1.0)
        self.at(T["audible"])
        ZA = Rectangle(width=x_f(20000) - x_f(20), height=0.6, stroke_width=0, fill_color=WHITE, fill_opacity=0.85)
        ZA.move_to([(x_f(20) + x_f(20000)) / 2, Y_E + 0.45, 0])
        LZA = tx("sons audibles", 30, INK, bold=True).move_to(ZA)
        self.p(GrowFromCenter(ZA), FadeIn(LZA), rt=1.0)
        OR2 = oreille(0.8).next_to(ZA, UP, buff=0.3)
        self.p(FadeIn(OR2), rt=0.5)
        self.at(T["infra"])
        ZI = Rectangle(width=x_f(20) - X_L, height=0.6, stroke_width=0, fill_color=GRIS3, fill_opacity=1)
        ZI.move_to([(X_L + x_f(20)) / 2, Y_E + 0.45, 0])
        LZI = tx("infrasons", 24, WHITE).move_to(ZI)
        self.p(GrowFromEdge(ZI, RIGHT), FadeIn(LZI), rt=0.8)
        self.at(T["ultra"])
        ZU = Rectangle(width=X_R - x_f(20000), height=0.6, stroke_width=0, fill_color=GRIS3, fill_opacity=1)
        ZU.move_to([(x_f(20000) + X_R) / 2, Y_E + 0.45, 0])
        LZU = tx("ultrasons", 24, WHITE).move_to(ZU)
        self.p(GrowFromEdge(ZU, LEFT), FadeIn(LZU), rt=0.8)
        # Amplitude et niveau d'intensité sonore
        self.at(T["amplitude"] - 0.5)
        self.vider(rt=0.5, garder=(H,))
        self.at(T["amplitude"])
        RA1 = repere([0, 7.5, 0.5], [-1.2, 1.2, 0.5], 4.4, 1.5, [-3.6, 1.5, 0], xticks=[k * 0.5 for k in range(16)],
                     yticks=[-1, 0, 1], ynums=[-1, 0, 1], fs=20)
        RA2 = repere([0, 7.5, 0.5], [-1.2, 1.2, 0.5], 4.4, 1.5, [-3.6, -0.9, 0], xticks=[k * 0.5 for k in range(16)],
                     xnums=range(0, 8, 2), yticks=[-1, 0, 1], ynums=[-1, 0, 1], fs=20)
        AX1, AX2 = RA1[0], RA2[0]
        S1 = AX1.plot(lambda t: 0.35 * math.sin(TAU * t / P), x_range=[0, 7.5, 0.01], color=WHITE, stroke_width=3)
        S2 = AX2.plot(lambda t: 1.0 * math.sin(TAU * t / P), x_range=[0, 7.5, 0.01], color=WHITE, stroke_width=3)
        L1 = tx("faible amplitude", 22, SOFT).next_to(RA1, DOWN, buff=0.1)
        L2 = tx("grande amplitude", 22, SOFT).next_to(RA2, DOWN, buff=0.1)
        self.p(FadeIn(RA1[1]), Create(S1), FadeIn(L1), FadeIn(RA2[1]), Create(S2), FadeIn(L2), rt=1.5)
        self.at(T["intense"])
        INT = tx("plus intense", 26, WHITE, bold=True).next_to(L2, DOWN, buff=0.15)
        self.p(FadeIn(INT), Indicate(S2, color=HL, scale_factor=1.03), rt=0.8)
        # Échelle des niveaux d'intensité sonore (en dB), orientée vers le haut
        self.at(T["niveau"])
        Y0, Y1, XD = -2.7, 2.0, 1.3

        def y_db(L):
            return Y0 + L / 130 * (Y1 - Y0)
        ECH = Arrow([XD, Y0, 0], [XD, Y1 + 0.4, 0], buff=0, color=GRIS2, stroke_width=3, tip_length=0.16,
                    max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=50)
        GRD = VGroup(*[VGroup(Line([XD - 0.08, y_db(L), 0], [XD + 0.08, y_db(L), 0], color=GRIS2, stroke_width=2),
                              mx(str(L), SOFT, 30).next_to([XD, y_db(L), 0], LEFT, buff=0.15))
                       for L in range(0, 131, 20)])
        LL = row(mx("L", WHITE, 44), mx(r"(\mathrm{dB})", UNIT, 36), buff=0.1).next_to(ECH.get_end(), RIGHT, buff=0.15)
        self.p(GrowArrow(ECH), FadeIn(GRD), FadeIn(LL), rt=1.0)
        self.at(T["sonometre"])
        SONO = VGroup(RoundedRectangle(corner_radius=0.1, width=0.7, height=1.2, stroke_color=WHITE, stroke_width=2.5,
                                       fill_color=GRIS3, fill_opacity=1),
                      Rectangle(width=0.5, height=0.3, stroke_width=0, fill_color="#9EE6A0", fill_opacity=1))
        SONO[1].shift(UP * 0.25)
        SONO.move_to([3.6, 1.75, 0])
        LSO = tx("sonomètre", 24, SOFT).next_to(SONO, RIGHT, buff=0.25)
        self.p(FadeIn(SONO), FadeIn(LSO), rt=0.6)
        self.at(T["non_prop"])
        NP = tx("Échelle non proportionnelle :", 28, WHITE, bold=True, w=4.6).move_to([0, -0.7, 0]).align_to(
            [2.0, 0, 0], LEFT)
        self.apparait(NP, rt=0.6)
        self.at(T["double"])
        DBL = VGroup(tx("intensité × 2", 28, WHITE), tx("→ seulement + 3 dB", 28, WHITE)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.1).next_to(NP, DOWN, buff=0.2).align_to(NP, LEFT)
        self.apparait(DBL, rt=0.6)
        self.at(T["zero_db"])
        Z0 = Dot([XD, y_db(0), 0], radius=0.09, color=HL)
        LZ0 = tx("seuil d'audibilité", 24, WHITE).next_to([XD, y_db(0), 0], RIGHT, buff=0.3)
        self.p(FadeIn(Z0, scale=0.3), FadeIn(LZ0), rt=0.6)
        self.designer(LZ0, rt=0.8)
        self.at(T["danger"])
        ZD = Rectangle(width=0.36, height=y_db(130) - y_db(85), stroke_width=0, fill_color=DANGER, fill_opacity=0.75)
        ZD.move_to([XD, (y_db(85) + y_db(130)) / 2, 0])
        LD = VGroup(tx("Danger au-delà de 85 dB", 26, WHITE, bold=True, w=4.6),
                    tx("(exposition prolongée)", 22, SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        LD.next_to([XD, y_db(85), 0], RIGHT, buff=0.5)
        self.p(GrowFromEdge(ZD, DOWN), FadeIn(LD), VGroup(NP, DBL).animate.set_opacity(0.35), rt=1.0)
        self.eclair(ZD, DANGER)

        # ---------- À retenir : une petite image à côté de chaque idée ----------
        self.at(T["resume"] - 0.6)
        H.clear_updaters()
        self.vider(rt=0.6)
        self.set_q("À retenir")
        TRE = tx("À retenir", 44, WHITE, bold=True).move_to(UP * 2.85)
        self.p(FadeIn(TRE), rt=0.4)
        X_IC, X_TX = -5.7, -4.9
        hp_ = haut_parleur(0.4)
        IC1 = VGroup(hp_, *[Arc(radius=0.18 + 0.14 * k, angle=PI / 2, start_angle=-PI / 4, stroke_color=WHITE,
                                stroke_width=2.5).move_arc_center_to(hp_.get_right() + LEFT * 0.05) for k in range(2)])
        IC2 = VGroup(*[Dot([0.11 * i + 0.05 * math.sin(1.3 * i), 0.13 * j, 0], radius=0.04, color=CLAIR)
                       for i in range(8) for j in range(3)])
        IC3 = eclair(0.6)
        mini = FunctionGraph(lambda x: 0.22 * motif(TAU * x / 0.45), x_range=[0, 0.9, 0.005], color=WHITE,
                             stroke_width=2.5)
        IC4 = VGroup(mini, Line([0.16, -0.3, 0], [0.61, -0.3, 0], color=TC_, stroke_width=4))
        IC5 = FunctionGraph(lambda x: 0.2 * math.sin(TAU * (1.2 * x + 3.2 * x * x)), x_range=[0, 0.9, 0.005],
                            color=WHITE, stroke_width=2.5)
        IC6 = oreille(0.7)
        IC7 = VGroup(Rectangle(width=0.2, height=0.6, stroke_color=GRIS2, stroke_width=2, fill_color=GRIS3,
                               fill_opacity=1),
                     Rectangle(width=0.2, height=0.2, stroke_width=0, fill_color=DANGER, fill_opacity=1))
        IC7[1].align_to(IC7[0], UP)
        R1 = tx("Un son naît d'une vibration", 28, WHITE)
        R2 = tx("Il se propage de proche en proche dans la matière, jamais dans le vide", 28, WHITE, w=11.4)
        R3 = row(mx(r"v \approx 340\ \mathrm{m\cdot s^{-1}}", WHITE, 42),
                 tx("dans l'air, bien moins vite que la lumière", 28, WHITE), buff=0.3)
        R4 = row(tx("Son périodique :", 28, WHITE), mx("f", FC_, 44), mx("=", WHITE, 44),
                 mx(r"\dfrac{1}{T}", WHITE, 40), buff=0.2)
        R5 = tx("La fréquence fixe la hauteur, la forme du signal fixe le timbre", 28, WHITE, w=11.4)
        R6 = tx("On entend de 20 Hz à 20 kHz", 28, WHITE)
        R7 = tx("Au-delà de 85 dB, on protège ses oreilles", 28, WHITE)
        LIGNES_R = []
        for i, (ic, r) in enumerate([(IC1, R1), (IC2, R2), (IC3, R3), (IC4, R4), (IC5, R5), (IC6, R6), (IC7, R7)]):
            y = 2.0 - 0.8 * i
            ajuster(ic, 0.9, 0.55)
            ic.move_to([X_IC, y, 0])
            ajuster(r, 11.4, 0.75)
            r.move_to([0, y, 0]).align_to([X_TX, 0, 0], LEFT)
            LIGNES_R.append(VGroup(ic, r))
        cles = [T["r_vib"], T["r_prop"], T["r_lum"] - 2.6, T["r_per"], T["r_haut"], T["r_audible"], T["r_db"]]
        for t_, ligne in zip(cles, LIGNES_R):
            self.at(t_)
            self.p(FadeIn(ligne[0], scale=0.6), FadeIn(ligne[1], shift=RIGHT * 0.2), rt=0.6)
        self.designer(LIGNES_R[6][1], DANGER, rt=0.9)
        # Fin : marge de 10 s après la fin du SRT, à couper au montage
        self.at(T["fin_audio"])
        self.pause(10.0)
