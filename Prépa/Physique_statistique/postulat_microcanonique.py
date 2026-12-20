# =====================================================================
#  PRÉPA – Physique statistique : système isolé, postulat fondamental et ensemble microcanonique.
#  (Diu et al., Éléments de physique statistique, chap. II, § I, avec les rappels du chap. I : § II, III.A, III.B.3, IV.B.)
#  Vidéo autonome sous-titrée, sans son (charte 3B1B v2, style-3b1b.md). Fil rouge : N = 8 spins 1/2 dans un champ B.
#  1. Micro et macro : état microscopique (liste des flèches, état propre de H), 256 états, mélange statistique, moyenne.
#  2. Ensemble et ergodicité : un système qui évolue (temps passé dans chaque k) et un ensemble de copies, mêmes fréquences.
#  3. Entropie statistique : S = −k Σ P ln P, jauge, maximum k ln M à l'équiprobabilité.
#  4. Postulat : paramètres extérieurs / variables internes, niveaux et δE, états accessibles (Ω = 56), P = 1/Ω,
#     probabilité d'une propriété par comptage, ensemble microcanonique, pourquoi ce postulat, désordre maximum.
#  5. Entropie microcanonique : S* = k ln Ω, ln Ω ∝ N (tableau, Stirling), rôle négligeable de δE, S*(E) des spins,
#     additivité (tableau Ω1 × Ω2), ordres de grandeur ; à retenir.
#  Couleurs d'accent : spin ↑ (bleu), spin ↓ (orange), nombre d'états / entropie (rose).
#  Jaune : mises en évidence ; vert : résultats ; or : expressions encadrées. Une seule classe Scene.
# =====================================================================
from manim import *
import math
import numpy as np

config.background_color = "#111318"
if config.frame_rate < 30:
    config.frame_rate = 30

# ---------- Couleurs (les mêmes dans les 3 vidéos) ----------
KC = "#58C4DD"      # vecteur d'onde k, ondes, réseau de l'espace des k (bleu)
EN = "#FF862F"      # énergie, niveaux (orange)
NB = "#FF6F91"      # nombre d'états, Φ, ρ (rose)
ABSO = "#F4D03F"    # mises en évidence (jaune)
RES = "#3BE07A"     # résultats (vert)
OR = "#E3B23C"      # cadres des expressions littérales (or)
UNIT = "#C8C8C8"
SOFT = "#9AA0A6"
GRILLE = "#6B7280"
LUEUR = "#FFB86B"
ROUGE = "#FF5555"
LARGEUR = 13.2


# =====================================================================
#  Outils de mise en forme (boîte à outils)
# =====================================================================
def tx(s, fs=28, c=WHITE, w=LARGEUR, bold=False):
    t = Text(s, font_size=fs, color=c, weight=BOLD if bold else NORMAL, line_spacing=0.9)
    if t.width > w:
        t.scale_to_fit_width(w)
    return t


def mx(s, c=WHITE, fs=40):
    return MathTex(s, color=c, font_size=fs)


def row(*m, buff=0.18):
    return VGroup(*m).arrange(RIGHT, buff=buff)


def ajuster(m, w=LARGEUR, h=None):
    if m.width > w:
        m.scale_to_fit_width(w)
    if h is not None and m.height > h:
        m.scale_to_fit_height(h)
    return m


def txm(s, fs=26, c=WHITE, w=LARGEUR):
    morceaux = s.split("$")
    parts = []
    for k, m in enumerate(morceaux):
        if not m.strip():
            continue
        parts.append(MathTex(m, color=c, font_size=fs * 1.45) if k % 2 else Text(m.strip(), font_size=fs, color=c))
    return ajuster(VGroup(*parts).arrange(RIGHT, buff=0.12), w)


def contour(m, w=5):
    m.set_stroke(BLACK, width=w, background=True)
    return m


def lueur(m, c=LUEUR, force=0.7, n=4, w=5):
    g = VGroup()
    for i in range(n, 0, -1):
        cp = m.copy()
        cp.clear_updaters()
        cp.set_fill(opacity=0)
        cp.set_stroke(c, width=w * i, opacity=min(1.0, 0.14 * force / i ** 0.6))
        g.add(cp)
    g.set_z_index(-1)
    return g


def _nb(v):
    return ("%g" % v).replace("-", "{-}").replace(".", "{,}")


def repere(xr, yr, xl, yl, centre, xlab, ylab, xnums=None, ynums=None, xticks=None, yticks=None, fs=22, c=GRILLE):
    """Repère orienté et gradué (axes en bas et à gauche). Retourne VGroup(ax, decor)."""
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
    decor.add(MathTex(xlab, color=SOFT, font_size=fs + 2).next_to(fx.get_end(), RIGHT, buff=0.1))
    decor.add(MathTex(ylab, color=SOFT, font_size=fs + 2).next_to(fy.get_end(), RIGHT, buff=0.12))
    return VGroup(ax, decor)


def axes_k(centre, demi_x, demi_y, labx=r"k_x", laby=r"k_y", c=GRILLE, fs=28):
    """Axes de l'espace des k (croix fléchée centrée sur l'origine)."""
    O = np.array(centre, dtype=float)
    kw = dict(buff=0, color=c, stroke_width=2.5, tip_length=0.16, max_tip_length_to_length_ratio=0.5,
              max_stroke_width_to_length_ratio=50)
    fx = Arrow(O + LEFT * demi_x, O + RIGHT * (demi_x + 0.25), **kw)
    fy = Arrow(O + DOWN * demi_y, O + UP * (demi_y + 0.25), **kw)
    lx = MathTex(labx, color=SOFT, font_size=fs).next_to(fx.get_end(), DOWN, buff=0.12).shift(LEFT * 0.1)
    ly = MathTex(laby, color=SOFT, font_size=fs).next_to(fy.get_end(), RIGHT, buff=0.12)
    return VGroup(fx, fy, lx, ly)


def opacite_bord(p, centre, rx, ry, marge=0.9):
    """1 au centre d'un panneau, s'éteint vers ses bords (la série ne s'arrête jamais net)."""
    dx = rx - abs(p[0] - centre[0])
    dy = ry - abs(p[1] - centre[1])
    return max(0.0, min(1.0, min(dx, dy) / marge))


def reseau(centre, ax_, ay_, nx, ny, rx, ry, r=0.05, c=KC, marge=0.9):
    """Points (ℓx, ℓy) de l'espace des k, pas ax_ et ay_, qui s'éteignent vers les bords du panneau.
    Retourne (VGroup de points, liste des couples (ℓx, ℓy))."""
    pts, idx = VGroup(), []
    for i in range(-nx, nx + 1):
        for j in range(-ny, ny + 1):
            p = np.array(centre, dtype=float) + np.array([i * ax_, j * ay_, 0.0])
            op = opacite_bord(p, centre, rx, ry, marge)
            if op <= 0.02:
                continue
            d = Dot(p, radius=r, color=c).set_opacity(op)
            d.op0 = op
            pts.add(d)
            idx.append((i, j))
    return pts, idx


def segment_dans_rect(u, c, O, x0, x1, y0, y1):
    """Segment de la droite {r : u·(r − O) = c} découpé par le rectangle [x0, x1] × [y0, y1] (None si vide)."""
    ux, uy = u
    pts = []
    if abs(uy) > 1e-9:
        for x in (x0, x1):
            y = O[1] + (c - ux * (x - O[0])) / uy
            if y0 - 1e-9 <= y <= y1 + 1e-9:
                pts.append((x, y))
    if abs(ux) > 1e-9:
        for y in (y0, y1):
            x = O[0] + (c - uy * (y - O[1])) / ux
            if x0 - 1e-9 <= x <= x1 + 1e-9:
                pts.append((x, y))
    uniq = []
    for p in pts:
        if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 1e-6 for q in uniq):
            uniq.append(p)
    if len(uniq) < 2:
        return None
    a, b = max(((p, q) for p in uniq for q in uniq), key=lambda pq: (pq[0][0] - pq[1][0]) ** 2 + (pq[0][1] - pq[1][1]) ** 2)
    if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 < 1e-6:
        return None
    return [a[0], a[1], 0], [b[0], b[1], 0]


def fronts(kx, ky, rect, O=None, phi=0.0, c=KC, sw=3.0, creux=True):
    """Fronts d'onde de e^{i(k·(r−O) − φ)} dans un rectangle (x0, x1, y0, y1) :
    crêtes (phase multiple de 2π) en trait plein, creux (phase π) en trait fin estompé."""
    x0, x1, y0, y1 = rect
    O = (x0, y0) if O is None else O
    k = math.hypot(kx, ky)
    g = VGroup()
    if k < 1e-6:
        return g
    u = (kx / k, ky / k)
    coins = [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]
    proj = [u[0] * (p[0] - O[0]) + u[1] * (p[1] - O[1]) for p in coins]
    lam = 2 * PI / k
    m0 = math.floor((min(proj) * k + phi) / (2 * PI)) - 1
    m1 = math.ceil((max(proj) * k + phi) / (2 * PI)) + 1
    for m in range(m0, m1 + 1):
        for demi, est_creux in ((0.0, False), (0.5, True)):
            if est_creux and not creux:
                continue
            cc = ((m + demi) * 2 * PI - phi) / k
            s = segment_dans_rect(u, cc, O, x0, x1, y0, y1)
            if s is None:
                continue
            if est_creux:
                g.add(Line(*s, color=c, stroke_width=sw * 0.45, stroke_opacity=0.35))
            else:
                g.add(Line(*s, color=c, stroke_width=sw))
    return g


def fleche(a, b, c=WHITE, sw=4, tip=0.2):
    return Arrow(a, b, buff=0, color=c, stroke_width=sw, tip_length=tip, max_tip_length_to_length_ratio=0.35,
                 max_stroke_width_to_length_ratio=50)


def fleche_vide(p, c=WHITE):
    """Point d'appui quand une flèche a une longueur nulle."""
    return Dot(p, radius=0.001, color=c).set_opacity(0)


def point_lumineux(c=ABSO, r=0.07, halo=0.5, n=10):
    """Équivalent du GlowDot de 3B1B : point vif + halo de même couleur (valeur courante sur un graphe)."""
    disques = VGroup(*[Circle(radius=halo * (k + 1) / n, stroke_width=0, fill_color=c,
                              fill_opacity=min(0.9, 0.8 / (k + 2) ** 2 * 3)) for k in range(n)])
    return VGroup(disques, Dot(radius=r, color=c))


def accolade(m, s, direction=DOWN, c=WHITE, fs=30):
    b = Brace(m, direction, buff=0.08, color=SOFT)
    t = MathTex(s, color=c, font_size=fs)
    b.put_at_tip(t)
    return VGroup(b, t)


# =====================================================================
class Base:
    TITRE = ""

    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    def demarrer(self):
        self.t = 0.0
        self.sous_titre = None
        self.chip = None
        self.hdr = tx(self.TITRE, 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)

    def partie(self, s):
        """Pastille grise de partie, à droite de l'en-tête (le jaune reste aux mises en évidence)."""
        t = Text(s, font_size=20, color="#E6E8EB", weight=BOLD)
        r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=t.height + 0.2,
                             stroke_width=0, fill_color="#2A2F38", fill_opacity=1)
        chip = VGroup(r, t.move_to(r))
        dispo = config.frame_width / 2 - 0.45 - (self.hdr.get_right()[0] + 0.3)
        if chip.width > dispo:
            chip.scale_to_fit_width(dispo)
        chip.next_to(self.hdr, RIGHT, buff=0.3)
        if self.chip is None:
            self.p(FadeIn(chip, shift=LEFT * 0.2), rt=0.5)
        else:
            self.p(ReplacementTransform(self.chip, chip), rt=0.5)
        self.chip = chip

    def vider(self, rt=0.8, garder=()):
        proteges = set()
        for g in (self.hdr, self.sous_titre, self.chip, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            for x in m.get_family():
                x.clear_updaters()
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)
        for m in mobs:
            self.remove(m)

    def sortir(self, *mobs, rt=0.6):
        fam = set()
        for t in self.mobjects:
            fam.update(id(x) for x in t.get_family())
        anims, vus = [], set()
        for m in mobs:
            ids = set(id(x) for x in m.get_family())
            cibles = [t for t in self.mobjects if id(t) in ids]
            if not cibles and id(m) in fam:
                cibles = [m]
            for c_ in cibles:
                if id(c_) not in vus:
                    vus.add(id(c_))
                    for x in c_.get_family():
                        x.clear_updaters()
                    anims.append(FadeOut(c_))
        if anims:
            self.p(*anims, rt=rt)

    def ligne(self, s, fs):
        return txm(s, fs, WHITE, w=12.6) if "$" in s else tx(s, fs, WHITE, w=12.6)

    def dire(self, s, rt=0.6, lire=None, fs=25):
        """Sous-titre (deux lignes au-delà de 78 caractères). lire : temps laissé pour lire."""
        brut = s.replace("$", "")
        if len(brut) > 78:
            dedans, coupes = False, []
            for k, ch in enumerate(s):
                if ch == "$":
                    dedans = not dedans
                elif ch == " " and not dedans:
                    coupes.append(k)
            k = min(coupes, key=lambda c: abs(len(s[:c].replace("$", "")) - len(brut) / 2)) if coupes else None
            t = VGroup(self.ligne(s[:k], fs), self.ligne(s[k + 1:], fs)).arrange(DOWN, buff=0.12) if k else self.ligne(s, fs)
        else:
            t = self.ligne(s, fs)
        fond = SurroundingRectangle(t, color=SOFT, buff=0.18, corner_radius=0.12, stroke_width=1.5)
        fond.set_fill("#1B1F27", opacity=0.92)
        g = VGroup(fond, t).to_edge(DOWN, buff=0.4).set_z_index(10)
        anims = [FadeIn(g, shift=UP * 0.12)]
        if self.sous_titre is not None:
            anims.append(FadeOut(self.sous_titre, shift=UP * 0.12))
        self.p(*anims, rt=rt)
        self.sous_titre = g
        lire = max(1.6, 0.06 * len(brut)) if lire is None else max(lire, 0.035 * len(brut))
        self.pause(lire)
        return g

    def effacer_sous_titre(self, rt=0.4):
        if self.sous_titre is not None:
            self.p(FadeOut(self.sous_titre), rt=rt)
            self.sous_titre = None

    def encadre(self, m, c=OR, rt=0.6, buff=0.15):
        r = SurroundingRectangle(m, color=c, buff=buff, stroke_width=2.5)
        self.p(Create(r), rt=rt)
        return r

    def entourer(self, m, c=ABSO, rt=0.6, buff=0.12):
        r = SurroundingRectangle(m, color=c, buff=buff, stroke_width=2)
        self.p(Create(r), rt=rt)
        return r

    def designer(self, m, c=ABSO, rt=0.8):
        self.p(Indicate(m, scale_factor=1.1, color=c), rt=rt)

    def grossir(self, m, f=1.25, rt=0.8):
        self.p(m.animate(rate_func=there_and_back).scale(f), rt=rt)

    def briller(self, m, c=LUEUR, force=1.0, periode=2.4, rt=0.8):
        g = lueur(m, c, 0.7 * force)
        base = [x.get_stroke_opacity() for x in g]
        horloge = [0.0]

        def pulser(x, dt):
            horloge[0] += dt
            f = 0.78 + 0.22 * math.sin(2 * PI * horloge[0] / periode)
            for y, b in zip(x, base):
                y.set_stroke(opacity=b * f)
        g.add_updater(pulser)
        self.p(FadeIn(g), rt=rt)
        return g

    def deduire(self, a, b, rt=1.4):
        self.p(TransformMatchingTex(a, b, path_arc=-20 * DEGREES), rt=rt)

    def retenir_pages(self, pages, suite):
        """Écran « À retenir » sur plusieurs pages : formule colorée à gauche, idée à droite."""
        self.dire("À retenir.", lire=0.6)
        for k, lignes in enumerate(pages):
            n = len(lignes)
            pas = min(1.05, 5.0 / max(n, 1))
            for i, (f, t, c) in enumerate(lignes):
                y = 2.35 - pas * i
                gf = mx(f, c, 34)
                ajuster(gf, 4.8, pas * 0.85)
                gf.move_to([-3.6, y, 0])
                gt = (txm(t, 20, WHITE, w=6.8) if "$" in t else tx(t, 20, WHITE, w=6.8)).move_to([3.0, y, 0]).align_to([-0.7, 0, 0], LEFT)
                self.p(FadeIn(gf, shift=RIGHT * 0.1), FadeIn(gt), rt=0.6)
                self.pause(1.6)
            if k < len(pages) - 1:
                self.pause(2.0)
                self.vider()
        self.dire(suite, lire=2.6)
        self.pause(2.5)
        self.effacer_sous_titre()
        self.pause(3.0)

    def retenir(self, lignes, suite, garder_k=None):
        """Écran « À retenir » : formule colorée à gauche, idée à droite."""
        self.dire("À retenir.", lire=0.6)
        groupes = []
        n = len(lignes)
        pas = min(0.95, 4.8 / max(n, 1))
        for i, (f, t, c) in enumerate(lignes):
            y = 2.3 - pas * i
            gf = mx(f, c, 34)
            ajuster(gf, 4.6, pas * 0.85)
            gf.move_to([-3.6, y, 0])
            gt = (txm(t, 20, WHITE, w=6.6) if "$" in t else tx(t, 20, WHITE, w=6.6)).move_to([3.0, y, 0]).align_to([-0.6, 0, 0], LEFT)
            self.p(FadeIn(gf, shift=RIGHT * 0.1), FadeIn(gt), rt=0.6)
            groupes.append(VGroup(gf, gt))
            self.pause(1.4)
        self.dire(suite, lire=2.6)
        if garder_k is not None:
            self.p(*[g.animate.set_opacity(0.25) for k, g in enumerate(groupes) if k not in garder_k], rt=0.6)
            self.entourer(VGroup(*[groupes[k] for k in garder_k]), buff=0.15)
        self.pause(2.5)
        self.effacer_sous_titre()
        self.pause(3.0)


class Nombre(DecimalNumber):
    """Nombre qui défile, avec une virgule décimale (format français)."""

    def __init__(self, *a, **k):
        k.setdefault("group_with_commas", False)
        super().__init__(*a, **k)

    def _string_to_mob(self, string, mob_class=None, **kw):
        m = super()._string_to_mob("{,}" if string == "." else string, mob_class, **kw)
        m.est_virgule = (string == ".")
        return m

    def _set_submobjects_from_number(self, number):
        super()._set_submobjects_from_number(number)
        for s in self.submobjects:
            if getattr(s, "est_virgule", False):
                s.shift(DOWN * s.height * 0.45)


# =====================================================================
#  Système isolé : postulat fondamental, ensemble et entropie microcanoniques (Diu, chap. II, § I)
# =====================================================================
import random
from math import comb

UPC = "#4FC3F7"     # spin ↑ (aligné avec B, énergie −μB)
DNC = "#FF8A65"     # spin ↓ (opposé à B, énergie +μB)
NS = 8              # nombre de spins de l'exemple
ND = 3              # nombre de spins ↓ (énergie fixée)
TOUTES = sorted([tuple(bool((m >> (NS - 1 - i)) & 1) for i in range(NS)) for m in range(2 ** NS)],
                key=lambda c: (sum(1 for s in c if not s), [not s for s in c]))   # True = ↑ ; tri par nombre de ↓
ACCESS = [c for c in TOUTES if sum(1 for s in c if not s) == ND]


def nb_bas(c):
    return sum(1 for s in c if not s)


def spin(haut, centre, h=0.62, sw=7):
    centre = np.array(centre, dtype=float)
    a, b = (centre + DOWN * h / 2, centre + UP * h / 2) if haut else (centre + UP * h / 2, centre + DOWN * h / 2)
    return Arrow(a, b, buff=0, color=UPC if haut else DNC, stroke_width=sw, tip_length=0.2 * h / 0.62,
                 max_tip_length_to_length_ratio=0.45, max_stroke_width_to_length_ratio=50)


def rangee(cfg, centre, pas=0.85, h=0.62, sw=7):
    centre = np.array(centre, dtype=float)
    n = len(cfg)
    return VGroup(*[spin(cfg[i], centre + RIGHT * pas * (i - (n - 1) / 2), h, sw) for i in range(n)])


def code_barre(cfg, w=0.4, h=0.17):
    """État microscopique en miniature : une barre bleue (↑) ou orange (↓) par spin."""
    n = len(cfg)
    bw = w / n
    return VGroup(*[Rectangle(width=bw * 0.86, height=h, stroke_width=0, fill_color=UPC if s else DNC, fill_opacity=1)
                    .move_to([bw * (i - (n - 1) / 2), 0, 0]) for i, s in enumerate(cfg)])


def grille_etats(cfgs, centre, ncol=16, dx=0.44, dy=0.22, w=0.38, h=0.15):
    g = VGroup()
    nl = math.ceil(len(cfgs) / ncol)
    for q, c in enumerate(cfgs):
        i, j = q % ncol, q // ncol
        g.add(code_barre(c, w, h).move_to(np.array(centre) + np.array([dx * (i - (ncol - 1) / 2), -dy * (j - (nl - 1) / 2), 0])))
    return g


def tableau(lignes, fs=24, pad_x=0.28, pad_y=0.2, couleur_grille=SOFT):
    """Petit tableau (boîte à outils) : lignes = liste de listes de chaînes LaTeX. Retourne VGroup(cellules, grille)."""
    cells = [[mx(s, WHITE, fs) for s in ligne] for ligne in lignes]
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


class Microcanonique(Base, Scene):
    TITRE = "Prépa · Physique statistique · Ensemble microcanonique"

    def construct(self):
        self.demarrer()
        self.rnd = random.Random(7)
        # 1. Micro et macro
        self.systeme_spins()
        self.etat_macro()
        # 2. Ensemble statistique et principe ergodique
        self.ensemble_ergodique()
        # 3. Entropie statistique
        self.entropie_statistique()
        # 4. Le postulat fondamental
        self.parametres()
        self.accessibles()
        self.postulat()
        self.discussion()
        # 5. Entropie microcanonique
        self.entropie_micro()
        self.ordre_N()
        self.role_dE()
        self.courbe_S()
        self.additivite()
        self.partie("À retenir")
        self.retenir_pages(
            [
                [
                    (r"(\ell)", "état microscopique : un état propre de l'hamiltonien (ici, la liste des 8 flèches)", UPC),
                    (r"\{P_\ell\}", "état macroscopique : un mélange statistique, une probabilité par état $(\\ell)$", WHITE),
                    (r"P_\ell=\lim\frac{\mathcal{N}_\ell}{\mathcal{N}}", "ensemble statistique ; ergodicité : moyenne d'ensemble = moyenne dans le temps", WHITE),
                    (r"S=-k\sum_\ell P_\ell\ln P_\ell", "manque d'information ; maximale ($k\\ln M$) si équiprobabilité", NB),
                ],
                [
                    (r"E\leq E_\ell\leq E+\delta E", "états accessibles : compatibles avec les paramètres extérieurs", WHITE),
                    (r"P_\ell=\frac{1}{\Omega}", "postulat : tous les états accessibles sont équiprobables", NB),
                    (r"S^*=k\ln\Omega", "entropie microcanonique ; $\\ln\\Omega$ de l'ordre de N", NB),
                    (r"S^*=k\ln\rho(E,x)", "δE ne compte pas ; $S^*$ ne dépend que des paramètres extérieurs", NB),
                    (r"S^*=S_1^*+S_2^*", "systèmes séparément isolés : les Ω se multiplient, les S s'additionnent", NB),
                ],
            ],
            "Prochaine vidéo : deux systèmes en contact, et la température microcanonique.",
        )

    # =================================================================
    #  1. Micro et macro
    # =================================================================
    def systeme_spins(self):
        self.partie("1 · Micro et macro")
        cfg0 = (True, True, False, True, True, False, True, False)
        yR = 1.2
        R = rangee(cfg0, [0.3, yR, 0])
        nums = VGroup(*[mx(str(i + 1), SOFT, 24).next_to(R[i], DOWN, buff=0.15) for i in range(NS)])
        fB = fleche([-4.6, yR - 0.6, 0], [-4.6, yR + 0.7, 0], WHITE, 6, 0.22)
        lB = mx(r"\vec B", WHITE, 40).next_to(fB, LEFT, buff=0.15)
        self.p(GrowArrow(fB), FadeIn(lB), rt=0.6)
        self.p(LaggedStart(*[GrowArrow(a) for a in R], lag_ratio=0.12), FadeIn(nums), rt=1.4)
        self.dire("Notre exemple : N = 8 spins 1/2, fixés aux nœuds d'un cristal (on peut les numéroter), dans un champ magnétique $\\vec B$.", lire=2.6)
        leg = VGroup(row(spin(True, ORIGIN, 0.45, 6), mx(r":\ -\mu B", UPC, 34), buff=0.2),
                     row(spin(False, ORIGIN, 0.45, 6), mx(r":\ +\mu B", DNC, 34), buff=0.2)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        leg.move_to([5.4, yR + 0.1, 0])
        self.p(FadeIn(leg), rt=0.6)
        self.dire("Chaque spin a 2 états : ↑, parallèle au champ, d'énergie −μB ; ↓, antiparallèle, d'énergie +μB (μ : moment magnétique).", lire=2.6)
        fE = mx(r"E = \mu B\,(n_\downarrow - n_\uparrow) = \mu B\,(2n_\downarrow - N)", WHITE, 42).move_to([0, -0.6, 0])
        self.p(Write(fE), rt=1.2)
        self.dire("Les spins n'interagissent pas : l'énergie totale ne dépend que du nombre $n_\\downarrow$ de spins retournés.", lire=2.2)
        nE = Nombre(-2, num_decimal_places=0, font_size=40, color=WHITE)
        lE = row(mx(r"E_\ell =", WHITE, 40), nE, mx(r"\mu B", WHITE, 40), buff=0.12).move_to([0, -1.6, 0])
        self.p(FadeIn(lE), rt=0.5)
        self.dire("La liste des 8 flèches, c'est l'état microscopique (ℓ) : un état propre de l'hamiltonien, d'énergie $E_\\ell$ bien définie.",
                  lire=2.6)
        cfg = list(cfg0)
        for i in (0, 5, 3, 7, 2):
            cfg[i] = not cfg[i]
            self.p(Transform(R[i], spin(cfg[i], R[i].get_center()), path_arc=PI), rt=0.7)
            nE.set_value(2 * nb_bas(cfg) - NS)
            self.pause(0.4)
        self.dire("2 états par spin, 8 spins : $2^8 = 256$ états microscopiques. Pour une mole de spins, $2^{6\\times10^{23}}$.", lire=2.4)
        self.dire("Impossible de savoir dans lequel se trouve le système : il faudrait mesurer chaque spin. Notre information est très incomplète.",
                  lire=2.6)
        self.vider()

    def etat_macro(self):
        G = grille_etats(TOUTES, [-2.9, 0.25, 0])
        self.p(LaggedStart(*[FadeIn(b) for b in G], lag_ratio=0.004), rt=2.0)
        lg = tx("Les 256 états microscopiques", 22, SOFT).next_to(G, UP, buff=0.2)
        self.p(FadeIn(lg), rt=0.5)
        self.dire("Les voici tous, en miniature (une barre par spin : bleue pour ↑, orange pour ↓), rangés par nombre de spins ↓.", lire=2.4)
        f1 = mx(r"0\leq P_\ell\leq 1,\qquad \sum_{(\ell)} P_\ell = 1", WHITE, 38)
        f2 = mx(r"\overline{A} = \sum_{(\ell)} P_\ell\,A_\ell", WHITE, 46)
        col = VGroup(f1, f2).arrange(DOWN, buff=0.7).move_to([4.2, 0.6, 0])
        ajuster(col, 4.6)
        self.p(Write(f1), rt=1.0)
        self.dire("Faute de mieux, on décrit le système par une probabilité $P_\\ell$ pour chaque état microscopique : c'est un mélange statistique.",
                  lire=2.6)
        rng = random.Random(3)
        poids = [rng.random() ** 3 for _ in TOUTES]
        mx_ = max(poids)
        self.p(*[b.animate.set_opacity(0.15 + 0.85 * p / mx_) for b, p in zip(G, poids)], rt=1.5)
        self.dire("Exemple de mélange : plus une case est vive, plus l'état est probable. Ce jeu de probabilités, c'est l'état macroscopique.",
                  lire=2.6)
        self.p(Write(f2), rt=1.0)
        self.dire("Une grandeur A (énergie, aimantation…) vaut $A_\\ell$ dans l'état (ℓ) ; on mesure sa moyenne, pondérée par les probabilités.", lire=2.6)
        self.dire("Toute la question de la physique statistique : quelles probabilités $P_\\ell$ attribuer ? Commençons par leur sens.", lire=2.2)
        self.vider()

    # =================================================================
    #  2. Ensemble statistique et principe ergodique
    # =================================================================
    def ensemble_ergodique(self):
        self.partie("2 · Ensemble et ergodicité")
        rng = random.Random(11)
        # un système qui évolue : à chaque saut, un ↑ et un ↓ se retournent (l'énergie est conservée)
        etat = list(ACCESS[0])
        seq = [tuple(etat)]
        for _ in range(4000):
            haut = [i for i in range(NS) if etat[i]]
            bas = [i for i in range(NS) if not etat[i]]
            i, j = rng.choice(haut), rng.choice(bas)
            etat[i], etat[j] = False, True
            seq.append(tuple(etat))
        kk = lambda c: sum(1 for s in c[:4] if not s)          # spins ↓ parmi les 4 premiers
        cum_t = np.zeros((len(seq) + 1, 4))
        for q, c in enumerate(seq):
            cum_t[q + 1] = cum_t[q]
            cum_t[q + 1][kk(c)] += 1
        copies = [rng.choice(ACCESS) for _ in range(20000)]
        cum_e = np.zeros((len(copies) + 1, 4))
        for q, c in enumerate(copies):
            cum_e[q + 1] = cum_e[q]
            cum_e[q + 1][kk(c)] += 1
        # le système unique
        yR = 2.05
        R = rangee(seq[0], [-3.5, yR, 0], pas=0.55, h=0.45, sw=6)
        t1 = tx("Un seul système, au cours du temps", 22, SOFT).next_to(R, UP, buff=0.2)
        acc4 = BraceBetweenPoints(R[0].get_corner(DL) + DOWN * 0.05, R[3].get_corner(DR) + DOWN * 0.05, direction=DOWN, color=ABSO)
        l4 = tx("k : nombre de ↓ parmi les spins 1 à 4", 16, ABSO).next_to(acc4, DOWN, buff=0.05)
        if l4.get_left()[0] < -6.6:
            l4.shift(RIGHT * (-6.6 - l4.get_left()[0]))
        self.p(FadeIn(R), FadeIn(t1), rt=0.8)
        self.dire("Un système isolé n'est jamais figé : de petites perturbations font sans cesse changer son état microscopique.", lire=2.2)
        self.dire("Ici, à chaque instant, un spin ↑ et un spin ↓ se retournent ensemble : l'énergie reste la même.", lire=0.4)
        cfg = list(seq[0])
        for q in range(1, 5):
            nv = seq[q]
            ids = [i for i in range(NS) if nv[i] != cfg[i]]
            self.p(*[Transform(R[i], spin(nv[i], R[i].get_center(), 0.45, 6), path_arc=PI) for i in ids], rt=0.6)
            cfg = list(nv)
            self.pause(0.4)
        self.p(FadeIn(acc4), FadeIn(l4), rt=0.6)
        # histogramme temporel
        def histo(centre, cum, idx_tracker, titre):
            rp = repere((0, 4, 1), (0, 0.5, 0.1), 3.6, 1.6, centre, r"k", r"\text{fréquence}", xnums=[], ynums=[0.5], yticks=[0.25, 0.5], fs=18)
            ax = rp[0]
            nums = VGroup(*[mx(str(k), SOFT, 20).next_to(ax.c2p(k + 0.5, 0), DOWN, buff=0.1) for k in range(4)])
            ref = VGroup(*[DashedLine(ax.c2p(k + 0.15, p), ax.c2p(k + 0.85, p), color=WHITE, stroke_width=2, dash_length=0.05)
                           for k, p in enumerate((4 / 56, 24 / 56, 24 / 56, 4 / 56))])

            def barres():
                n = int(idx_tracker.get_value())
                c = cum[max(n, 1)]
                tot = max(c.sum(), 1)
                g = VGroup()
                for k in range(4):
                    hgt = max(ax.c2p(0, c[k] / tot)[1] - ax.c2p(0, 0)[1], 0.005)
                    g.add(Rectangle(width=ax.c2p(0.7, 0)[0] - ax.c2p(0, 0)[0], height=hgt, stroke_width=0, fill_color=NB, fill_opacity=0.8)
                          .move_to(ax.c2p(k + 0.5, 0), aligned_edge=DOWN))
                return g
            tt = tx(titre, 18, SOFT).next_to(rp, UP, buff=0.1)
            return rp, nums, ref, always_redraw(barres), tt
        it = ValueTracker(5)
        rpT, nT, refT, BT, ttT = histo([-3.5, -1.05, 0], cum_t, it, "temps passé dans chaque k")
        self.p(FadeIn(rpT), FadeIn(nT), FadeIn(BT), FadeIn(ttT), rt=0.8)
        self.dire("Notons le temps passé avec k = 0, 1, 2 ou 3 spins ↓ parmi les 4 premiers : c'est une moyenne temporelle.", lire=0.4)
        etiq = tx("accéléré", 22, ABSO).next_to(R, RIGHT, buff=0.3)
        self.p(R.animate.set_opacity(0.3), FadeIn(etiq), rt=0.5)
        self.p(it.animate.set_value(4000), rt=6.0, rate_func=rate_functions.ease_in_quad)
        # l'ensemble de copies
        nC = 40
        cop = VGroup()
        for q in range(nC):
            i, j = q % 8, q // 8
            cop.add(code_barre(copies[q], 0.5, 0.17).move_to([0.95 + 0.68 * i, 2.45 - 0.32 * j, 0]))
        t2 = tx("Beaucoup de copies, au même instant", 22, SOFT).next_to(cop, UP, buff=0.15)
        self.p(FadeIn(t2), LaggedStart(*[FadeIn(c) for c in cop], lag_ratio=0.03), rt=1.6)
        self.dire("Autre point de vue : un très grand nombre de copies du système, préparées de la même façon. C'est un ensemble statistique.", lire=2.4)
        ie = ValueTracker(40)
        rpE, nE_, refE, BE, ttE = histo([3.4, -1.05, 0], cum_e, ie, "proportion des copies dans chaque k")
        self.p(FadeIn(rpE), FadeIn(nE_), FadeIn(BE), FadeIn(ttE), rt=0.8)
        nbc = Nombre(40, num_decimal_places=0, font_size=28, color=WHITE)
        lnb = row(tx("copies :", 20, WHITE), nbc, buff=0.15).next_to(cop, DOWN, buff=0.12)
        nbc.add_updater(lambda m: m.set_value(int(ie.get_value())))
        self.p(FadeIn(lnb), rt=0.4)
        self.dire("Avec 40 copies, la proportion dans chaque k est encore bruitée. Prenons de plus en plus de copies (calcul en arrière-plan).", lire=0.4)
        self.p(ie.animate.set_value(20000), rt=5.0, rate_func=rate_functions.ease_in_quad)
        self.p(FadeIn(refT), FadeIn(refE), rt=0.6)
        fP = mx(r"P_\ell = \lim_{\mathcal{N}\to\infty}\frac{\mathcal{N}_\ell}{\mathcal{N}}", WHITE, 38).move_to([0.4, 0.35, 0])
        self.p(Write(fP), rt=1.0)
        self.dire("La probabilité $P_\\ell$ est la proportion des copies qui sont dans l'état (ℓ), quand leur nombre tend vers l'infini.", lire=2.4)
        self.dire("Les deux histogrammes tendent vers les mêmes valeurs (pointillés). Ce n'est pas évident : c'est ce que postule le principe ergodique.",
                  lire=2.8)
        self.dire("Principe ergodique : la moyenne dans le temps d'un système unique est égale à la moyenne sur l'ensemble, à un instant.", lire=2.6)
        self.dire("On ne dispose que d'un seul système, mais on calcule avec l'ensemble : c'est bien plus simple.", lire=2.0)
        self.dire("Équilibre macroscopique : les $P_\\ell$ ne dépendent plus du temps. Chaque copie, elle, continue de changer d'état.", lire=2.4)
        nbc.clear_updaters()
        self.vider()

    # =================================================================
    #  3. Entropie statistique
    # =================================================================
    def entropie_statistique(self):
        self.partie("3 · Entropie statistique")
        fS = mx(r"S = -k\sum_{m=1}^{M} P_m\ln P_m", NB, 52).move_to([-3.0, 2.3, 0])
        fk = mx(r"k = 1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", WHITE, 34).move_to([3.4, 2.3, 0])
        self.p(Write(fS), rt=1.0)
        self.dire("Comment chiffrer ce qu'on ignore ? Pour M éventualités de probabilités $P_m$, l'entropie statistique mesure le manque d'information.",
                  lire=2.6)
        self.p(FadeIn(fk), rt=0.5)
        self.dire("k est la constante de Boltzmann : avec ce choix, S coïncidera avec l'entropie de la thermodynamique. (On pose 0 ln 0 = 0.)", lire=2.4)
        P = [ValueTracker(v) for v in (1, 0, 0, 0)]
        rp = repere((0, 4, 1), (0, 1, 0.25), 4.4, 2.6, [-3.2, -0.6, 0], r"m", r"P_m", ynums=[0.5, 1], yticks=[0.25, 0.5, 0.75, 1], fs=20)
        ax = rp[0]
        nums = VGroup(*[mx(str(k + 1), SOFT, 22).next_to(ax.c2p(k + 0.5, 0), DOWN, buff=0.1) for k in range(4)])

        def barres():
            g = VGroup()
            for k in range(4):
                hgt = max(ax.c2p(0, P[k].get_value())[1] - ax.c2p(0, 0)[1], 0.005)
                g.add(Rectangle(width=0.62, height=hgt, stroke_width=0, fill_color=WHITE, fill_opacity=0.75).move_to(ax.c2p(k + 0.5, 0), aligned_edge=DOWN))
            return g

        def s_sur_k():
            return -sum(p.get_value() * math.log(p.get_value()) for p in P if p.get_value() > 1e-9)
        B = always_redraw(barres)
        self.p(FadeIn(rp), FadeIn(nums), FadeIn(B), rt=0.8)
        # jauge de S/k
        X0, X1, Yj = 1.3, 6.0, -0.6
        smax = math.log(4)
        xs = lambda v: X0 + (X1 - X0) * v / smax
        jauge = fleche([X0, Yj, 0], [X1 + 0.35, Yj, 0], GRILLE, 2.5, 0.16)
        gr = VGroup(*[Line([xs(v), Yj - 0.08, 0], [xs(v), Yj + 0.08, 0], color=GRILLE, stroke_width=2) for v in (0, math.log(2), smax)])
        lg = VGroup(mx("0", SOFT, 24).next_to([xs(0), Yj, 0], DOWN, buff=0.15), mx(r"\ln 2", SOFT, 24).next_to([xs(math.log(2)), Yj, 0], DOWN, buff=0.15),
                    mx(r"\ln 4", SOFT, 24).next_to([xs(smax), Yj, 0], DOWN, buff=0.15))
        pl = always_redraw(lambda: point_lumineux(NB).move_to([xs(s_sur_k()), Yj, 0]))
        nS = Nombre(0, num_decimal_places=2, font_size=38, color=NB)
        lS = row(mx(r"S/k =", NB, 38), nS, buff=0.15).move_to([3.6, 0.6, 0])
        nS.add_updater(lambda m: m.set_value(s_sur_k()))
        self.p(GrowArrow(jauge), FadeIn(gr), FadeIn(lg), FadeIn(pl), FadeIn(lS), rt=0.8)

        def aller(vals, texte, lire):
            self.p(*[p.animate.set_value(v) for p, v in zip(P, vals)], rt=2.0)
            self.dire(texte, lire=lire)
        self.dire("M = 4 éventualités. Ici l'éventualité 1 est certaine : on sait tout, rien ne manque. S = 0.", lire=2.0)
        aller((0.5, 0.5, 0, 0), "Deux éventualités équiprobables : il manque 1 bit d'information. S = k ln 2.", 2.0)
        aller((0.25, 0.25, 0.25, 0.25), "Quatre éventualités équiprobables : S = k ln 4. On ne peut pas en savoir moins.", 2.0)
        aller((0.4, 0.3, 0.2, 0.1), "Mêmes 4 éventualités, mais inégales : on sait un peu mieux à quoi s'attendre, S diminue.", 2.2)
        aller((0.25, 0.25, 0.25, 0.25), "À nombre M d'éventualités fixé, S est maximale quand elles sont équiprobables, et vaut alors k ln M.", 2.4)
        fM = mx(r"S_{\max} = k\ln M", NB, 46).move_to([3.6, 1.55, 0])
        self.p(Write(fM), rt=0.8)
        self.encadre(fM)
        self.dire("(On le démontre en cherchant le maximum de S avec la contrainte Σ P = 1, par un multiplicateur de Lagrange.) Ce résultat va servir.",
                  lire=2.6)
        nS.clear_updaters()
        self.vider()

    # =================================================================
    #  4. Le postulat fondamental
    # =================================================================
    def parametres(self):
        self.partie("4 · Le postulat fondamental")
        boite = RoundedRectangle(corner_radius=0.1, width=7.4, height=1.6, stroke_color=WHITE, stroke_width=8).move_to([0, 1.4, 0])
        cfg = ACCESS[17]
        R = rangee(cfg, [0, 1.4, 0], pas=0.85, h=0.6)
        fB = fleche([-4.4, 0.8, 0], [-4.4, 2.1, 0], WHITE, 6, 0.22)
        lB = mx(r"\vec B", WHITE, 38).next_to(fB, LEFT, buff=0.15)
        lp = tx("parois isolantes et fixes", 20, SOFT).next_to(boite, UP, buff=0.12)
        self.p(Create(boite), FadeIn(R), GrowArrow(fB), FadeIn(lB), FadeIn(lp), rt=1.2)
        self.dire("Isolons le système : aucun échange d'énergie ni de particules avec l'extérieur. Il est à l'équilibre macroscopique.", lire=2.4)
        ext = VGroup(tx("Paramètres extérieurs (valeurs fixées) :", 24, WHITE),
                     mx(r"N = 8,\quad B,\quad E = -2\,\mu B", WHITE, 40)).arrange(DOWN, buff=0.2).move_to([0, -0.4, 0])
        self.p(FadeIn(ext), rt=0.8)
        self.dire("Paramètres extérieurs : fixés par les conditions imposées, avec des valeurs certaines. Ici N, B… et l'énergie E.", lire=2.4)
        self.designer(ext[1])
        self.dire("Pourquoi E ? Le système est isolé, son énergie se conserve : elle garde la valeur fixée à sa préparation, comme un paramètre extérieur.",
                  lire=2.8)
        acc = BraceBetweenPoints(R[0].get_corner(DL) + DOWN * 0.15, R[3].get_corner(DR) + DOWN * 0.15, direction=DOWN, color=ABSO)
        la = tx("variable interne : k = nombre de ↓ à gauche", 20, ABSO).next_to(acc, DOWN, buff=0.08)
        self.p(FadeIn(acc), FadeIn(la), ext.animate.shift(DOWN * 0.55), rt=0.8)
        self.dire("Variables internes : libres de fluctuer, avec une distribution de probabilité. Par exemple k, le nombre de spins ↓ dans la moitié gauche.",
                  lire=2.8)
        self.dire("Toujours commencer par là : définir le système, et séparer ce qui est fixé de ce qui fluctue. Beaucoup d'erreurs viennent de là.",
                  lire=2.6)
        self.vider()

    def accessibles(self):
        G = grille_etats(TOUTES, [-3.0, 0.25, 0])
        self.G = G
        X0, Y0, pasE = 1.6, -1.95, 0.5
        axeE = fleche([X0, Y0 - 0.25, 0], [X0, Y0 + 8 * pasE + 0.45, 0], GRILLE, 2.5, 0.16)
        lE = mx(r"E/\mu B", SOFT, 26).next_to(axeE.get_end(), RIGHT, buff=0.12)
        niv, bars, labs, gs = VGroup(), VGroup(), VGroup(), VGroup()
        for n in range(NS + 1):
            y = Y0 + n * pasE
            g = comb(NS, n)
            niv.add(Line([X0 + 0.1, y, 0], [X0 + 0.7, y, 0], color=WHITE, stroke_width=3))
            bars.add(Rectangle(width=0.045 * g, height=0.22, stroke_width=0, fill_color=NB, fill_opacity=0.7).move_to([X0 + 0.85, y, 0], aligned_edge=LEFT))
            labs.add(mx(str(2 * n - NS), SOFT, 20).next_to([X0, y, 0], LEFT, buff=0.12))
            gs.add(mx(str(g), NB, 22).next_to(bars[-1], RIGHT, buff=0.1))
        self.p(FadeIn(G), rt=1.0)
        self.p(GrowArrow(axeE), FadeIn(lE), FadeIn(niv), FadeIn(labs), rt=0.8)
        self.p(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.08), FadeIn(gs), rt=1.4)
        self.dire("Les 256 états, et leurs énergies : 9 niveaux, de −8μB (tous ↑) à +8μB (tous ↓). En rose, le nombre d'états de chaque niveau.", lire=2.6)
        win = Rectangle(width=4.9, height=0.42, stroke_color=ABSO, stroke_width=2.5).move_to([X0 + 2.1, Y0 + 3 * pasE + 0.1, 0])
        ldE = mx(r"[E,\,E+\delta E]", ABSO, 28).next_to(win, UP, buff=0.05).align_to(win, RIGHT)
        self.p(Create(win), FadeIn(ldE), rt=0.8)
        self.dire("L'énergie n'est connue qu'à une incertitude δE près : préparation imparfaite, isolation jamais parfaite.", lire=2.4)
        self.dire("Sans cette marge, le nombre d'états d'énergie E serait nul sauf pour quelques valeurs exactes : des sauts brutaux et artificiels.", lire=2.6)
        ids = [q for q, c in enumerate(TOUTES) if nb_bas(c) == ND]
        autres = [q for q in range(len(TOUTES)) if q not in ids]
        self.p(*[G[q].animate.set_opacity(0.12) for q in autres], rt=1.2)
        self.dire("États accessibles : ceux qui respectent toutes les contraintes, dont $E \\leq E_\\ell \\leq E + \\delta E$. Ici, les 56 états à 3 spins ↓.",
                  lire=2.8)
        fO = mx(r"\Omega = \binom{8}{3} = 56", NB, 40).move_to([X0 + 3.0, Y0 + 7 * pasE, 0])
        self.p(Write(fO), rt=0.8)
        self.dire("On note Ω leur nombre : choisir quels 3 spins sur 8 sont ↓, soit $\\binom{8}{3} = 56$ façons.", lire=2.2)
        self.sortir(axeE, lE, niv, bars, labs, gs, win, ldE, rt=0.6)
        self.fO = fO

    def postulat(self):
        G = self.G
        fO = self.fO
        enonce = tx("Pour un système isolé à l'équilibre,\ntous les états microscopiques accessibles\nont la même probabilité.", 26, WHITE)
        enonce.move_to([3.7, 1.2, 0])
        ajuster(enonce, 5.4)
        self.p(FadeOut(fO), FadeIn(enonce, shift=UP * 0.1), rt=1.0)
        ce = self.encadre(enonce, buff=0.25)
        self.dire("Le postulat fondamental de la mécanique statistique. Il ne se démontre pas : on le pose, et on juge sur les conséquences.", lire=2.6)
        fP = mx(r"P_\ell = \begin{cases} \dfrac{1}{\Omega} & \text{si } E\leq E_\ell\leq E+\delta E \\[4pt] 0 & \text{sinon} \end{cases}", WHITE, 36)
        fP.next_to(ce, DOWN, buff=0.45)
        ajuster(fP, 5.6)
        self.p(Write(fP), rt=1.2)
        self.dire("Les états inaccessibles ont une probabilité nulle ; les Ω autres se partagent la probabilité 1 à parts égales : $P_\\ell = 1/\\Omega$.",
                  lire=2.6)
        self.dire("C'est la distribution microcanonique. Ici, chacun des 56 états accessibles a la probabilité 1/56.", lire=2.2)
        self.sortir(enonce, ce, fP, rt=0.5)
        # probabilité d'une propriété
        ids = [q for q, c in enumerate(TOUTES) if nb_bas(c) == ND]
        avec = [q for q in ids if not TOUTES[q][0]]
        cadres = VGroup(*[SurroundingRectangle(G[q], color=ABSO, buff=0.02, stroke_width=1.8) for q in avec])
        self.p(LaggedStart(*[Create(c) for c in cadres], lag_ratio=0.03), rt=1.4)
        f1 = mx(r"P(\text{spin 1}\downarrow) = \frac{21}{56} = \frac{3}{8}", WHITE, 40).move_to([3.7, 1.8, 0])
        self.p(Write(f1), rt=1.0)
        self.dire("Conséquence : la probabilité d'une propriété = (nombre d'états accessibles qui la réalisent) / Ω. Le spin 1 est ↓ dans 21 états sur 56.",
                  lire=2.8)
        self.dire("On retrouve 3/8 : 3 spins ↓ sur 8, et aucune raison que le spin 1 soit plus souvent ↓ qu'un autre.", lire=2.2)
        self.sortir(cadres, rt=0.4)
        rp = repere((0, 4, 1), (0, 0.5, 0.1), 3.6, 1.6, [3.7, -0.9, 0], r"k", r"P(k)", ynums=[0.5], yticks=[0.25, 0.5], fs=18)
        ax = rp[0]
        vals = [4, 24, 24, 4]
        bar = VGroup(*[Rectangle(width=0.55, height=ax.c2p(0, v / 56)[1] - ax.c2p(0, 0)[1], stroke_width=0, fill_color=NB, fill_opacity=0.8)
                       .move_to(ax.c2p(k + 0.5, 0), aligned_edge=DOWN) for k, v in enumerate(vals)])
        nb_ = VGroup(*[mx(r"\tfrac{%d}{56}" % v, WHITE, 26).next_to(bar[k], UP, buff=0.06) for k, v in enumerate(vals)])
        ks = VGroup(*[mx(str(k), SOFT, 20).next_to(ax.c2p(k + 0.5, 0), DOWN, buff=0.1) for k in range(4)])
        self.p(FadeIn(rp), FadeIn(ks), rt=0.6)
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bar], lag_ratio=0.2), FadeIn(nb_), rt=1.2)
        self.dire("De même pour la variable interne k : on compte les états accessibles pour chaque k. Exactement l'histogramme de la partie 2.",
                  lire=2.6)
        self.vider()
        # l'ensemble microcanonique
        cop = VGroup()
        for q, c in enumerate(ACCESS):
            i, j = q % 8, q // 8
            cop.add(code_barre(c, 0.62, 0.2).move_to([-4.6 + 0.85 * i, 2.2 - 0.38 * j, 0]))
        self.p(LaggedStart(*[FadeIn(c) for c in cop], lag_ratio=0.02), rt=1.6)
        lt = tx("Ensemble microcanonique :\nchaque état accessible est\nreprésenté avec la même fréquence", 22, WHITE)
        ajuster(lt, 4.6)
        lt.move_to([4.35, 1.2, 0])
        self.p(FadeIn(lt), rt=0.6)
        self.dire("L'ensemble microcanonique : des copies isolées identiques, où chaque état accessible apparaît avec la même fréquence.", lire=2.4)
        self.dire("Il faudrait au moins Ω copies : jamais réalisable pour un système macroscopique. C'est un outil de pensée.", lire=2.2)
        self.vider()

    def discussion(self):
        titre = tx("Pourquoi ce postulat ?", 32, ABSO).move_to([0, 2.55, 0])
        self.p(FadeIn(titre), rt=0.5)
        raisons = [
            "1. La conservation de l'énergie interdit les états non accessibles.",
            "2. Rien ne permet de favoriser un état accessible plutôt qu'un autre :\n    c'est le seul choix qui n'ajoute aucune information.",
            "3. Ses conséquences sont confirmées par l'expérience, dans tout le livre.",
            "4. Il suppose l'ergodicité : de minuscules perturbations aléatoires font\n    parcourir au système tous ses états accessibles.",
        ]
        items = VGroup(*[tx(r, 24, WHITE) for r in raisons]).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        ajuster(items, 12.2)
        items.move_to([0, 0.05, 0])
        for it in items:
            self.p(FadeIn(it, shift=UP * 0.1), rt=0.7)
            self.pause(2.6)
        self.vider()
        # le désordre maximum
        f = mx(r"\text{microcanonique} = \text{maximum de } S = -k\sum P_\ell\ln P_\ell \ \text{sous les contraintes}", WHITE, 36).move_to([0, 1.6, 0])
        ajuster(f, 12.6)
        self.p(Write(f), rt=1.2)
        self.dire("Lien avec l'entropie statistique : parmi les Ω états accessibles, les probabilités égales sont celles qui maximisent S.", lire=2.4)
        self.dire("D'où une autre formulation, plus générale : la distribution est celle qui maximise l'entropie statistique, compte tenu des contraintes.",
                  lire=2.8)
        att = tx("« Désordre maximum » : désordre veut dire ici manque d'information, et rien d'autre.", 24, ABSO).move_to([0, 0.2, 0])
        self.p(FadeIn(att), rt=0.6)
        self.dire("On parle de « principe du désordre maximum ». Le mot est trompeur : il ne désigne que le manque d'information.", lire=2.4)
        self.vider()

    # =================================================================
    #  5. L'entropie microcanonique
    # =================================================================
    def entropie_micro(self):
        self.partie("5 · Entropie microcanonique")
        L1 = mx(r"S^* = -k\sum_{\text{accessibles}}\frac{1}{\Omega}\ln\frac{1}{\Omega}", WHITE, 46)
        L2 = mx(r"S^* = k\ln\Omega", NB, 64)
        VGroup(L1, L2).arrange(DOWN, buff=0.8).move_to([0, 0.9, 0])
        self.p(Write(L1), rt=1.2)
        self.dire("L'entropie statistique de la distribution microcanonique : Ω termes égaux à $-\\frac{1}{\\Omega}\\ln\\frac{1}{\\Omega}$.", lire=2.2)
        self.p(Write(L2), rt=1.0)
        c2 = self.encadre(L2)
        self.briller(L2)
        self.dire("D'où la formule de Boltzmann : $S^* = k\\ln\\Omega$, l'entropie microcanonique. C'est le maximum k ln M vu plus haut, avec M = Ω.",
                  lire=2.6)
        ex = mx(r"\text{8 spins, 3}\downarrow :\quad S^* = k\ln 56 \approx 4{,}03\,k", WHITE, 38).move_to([0, -1.2, 0])
        self.p(Write(ex), rt=1.0)
        self.dire("Pour nos 8 spins, $S^* = k\\ln 56$, environ 4 fois k.", lire=1.8)
        self.vider()

    def ordre_N(self):
        lignes = [r"N", r"n_\downarrow", r"\Omega", r"\ln\Omega", r"\ln\Omega/N"]
        data = [("8", "3", "56", "4{,}03", "0{,}50"), ("80", "30", r"8{,}9\times10^{21}", "50{,}5", "0{,}63"),
                ("800", "300", r"\approx 10^{228}", "526", "0{,}66"), ("8\\,000", "3\\,000", r"\approx 10^{2\,296}", "5\\,288", "0{,}66")]
        tab = tableau([lignes] + [list(d) for d in data], fs=30)
        tab.move_to([-2.2, 0.8, 0])
        ajuster(tab, 8.0)
        tab[0][0:5].set_color(SOFT)
        self.p(FadeIn(tab[1]), FadeIn(tab[0][0:5]), rt=0.6)
        self.dire("Gardons 3 spins ↓ sur 8, et faisons grandir le système : N = 80, 800, 8 000…", lire=0.4)
        for r in range(1, 5):
            self.p(FadeIn(tab[0][5 * r:5 * r + 5], shift=UP * 0.1), rt=0.6)
            self.pause(1.0)
        self.dire("Ω explose, mais ln Ω reste raisonnable : il est proportionnel à N. Le rapport ln Ω / N tend vers 0,66.", lire=2.4)
        f = mx(r"\ln\Omega \approx N\left[-x\ln x-(1-x)\ln(1-x)\right],\quad x = \frac{n_\downarrow}{N}", WHITE, 36).move_to([0, -1.55, 0])
        ajuster(f, 12.4)
        self.p(Write(f), rt=1.2)
        self.dire("Avec la formule de Stirling, $\\ln\\binom{N}{n} \\approx N[-x\\ln x - (1-x)\\ln(1-x)]$ : 0,66 pour x = 3/8.", lire=2.6)
        self.dire("Raison générale : N éléments presque indépendants. Les nombres d'états se multiplient, donc leurs logarithmes s'additionnent : ln Ω ∝ N.",
                  lire=2.8)
        self.dire("C'est le résultat du chapitre I ($\\Phi_N \\propto (E/N)^{N\\alpha}$, α proche de 1) : le logarithme de la densité d'états est de l'ordre de N.",
                  lire=2.8)
        self.vider()

    def role_dE(self):
        L1 = mx(r"\Omega(E,x;\delta E) = \rho(E,x)\,\delta E", WHITE, 46)
        L2 = mx(r"\ln\Omega = \ln\rho(E,x) + \ln\delta E", WHITE, 46)
        VGroup(L1, L2).arrange(DOWN, buff=0.6).move_to([0, 1.9, 0])
        self.p(Write(L1), rt=1.0)
        self.dire("Et l'incertitude δE ? Pour un grand système, Ω = ρ(E) δE : la densité d'états fois la largeur de la fenêtre.", lire=2.4)
        self.p(Write(L2), rt=1.0)
        cmp = VGroup(
            row(mx(r"\ln\rho", WHITE, 40), tx("de l'ordre de N ≈", 24, WHITE), mx(r"10^{23}", NB, 44), buff=0.25),
            row(mx(r"\ln\delta E", WHITE, 40), tx("pour δE = 1 mJ :", 24, WHITE), mx(r"-6{,}9", WHITE, 40), tx("; en eV :", 24, WHITE), mx(r"+37", WHITE, 40), buff=0.25),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([0, -0.2, 0])
        ajuster(cmp, 12.4)
        self.p(FadeIn(cmp[0]), rt=0.6)
        self.p(FadeIn(cmp[1]), rt=0.6)
        self.dire("Le premier terme est de l'ordre de $10^{23}$. Le second vaut quelques dizaines, quelle que soit l'unité choisie : il est inappréciable.",
                  lire=2.8)
        L3 = mx(r"S^*(E,x) = k\ln\rho(E,x)", NB, 54).move_to([0, -1.7, 0])
        self.p(Write(L3), rt=1.0)
        self.encadre(L3)
        self.dire("En pratique, $S^* = k\\ln\\rho(E,x)$ : l'entropie ne dépend que des paramètres extérieurs E, V, N… et pas de δE.", lire=2.6)
        self.vider()

    def courbe_S(self):
        rp = repere((-1, 1.1, 0.5), (0, 0.8, 0.2), 7.0, 3.4, [-1.0, 0.3, 0], r"E/N\mu B", r"S^*/Nk",
                    xnums=[-1, 0, 1], ynums=[0.2, 0.4, 0.6], xticks=[-1, -0.5, 0, 0.5, 1], yticks=[0.2, 0.4, 0.6], fs=20)
        ax = rp[0]

        def s(e):
            x = (1 + e) / 2
            if x <= 0 or x >= 1:
                return 0.0
            return -x * math.log(x) - (1 - x) * math.log(1 - x)
        c = ax.plot(s, x_range=[-0.9999, 0.9999], color=NB, stroke_width=4)
        self.p(FadeIn(rp), rt=0.6)
        self.p(Create(c), rt=2.0)
        self.dire("Pour N grand, voici l'entropie des spins en fonction de leur énergie : $S^*$ dépend bien du paramètre extérieur E.", lire=2.4)
        pl = point_lumineux(NB).move_to(ax.c2p(-0.25, s(-0.25)))
        lp = contour(mx(r"x = 3/8", WHITE, 28)).next_to(pl, UL, buff=0.05)
        self.p(FadeIn(pl), FadeIn(lp), rt=0.6)
        self.dire("Nos 3 spins ↓ sur 8 correspondent à E/NμB = −1/4 : $S^*/Nk$ ≈ 0,66.", lire=2.0)
        pm = Dot(ax.c2p(0, math.log(2)), color=ABSO, radius=0.07)
        lm = contour(mx(r"\ln 2", ABSO, 30)).next_to(pm, UP, buff=0.1)
        self.p(FadeIn(pm), FadeIn(lm), rt=0.6)
        self.dire("Maximum en E = 0 : autant de spins dans chaque sens, $S^* = Nk\\ln 2$. Aux extrémités, un seul état : $S^* = 0$.", lire=2.4)
        self.dire("La pente de cette courbe va servir à définir la température : ce sera la vidéo suivante.", lire=2.0)
        self.vider()

    def additivite(self):
        c1 = [c for c in [tuple(bool((m >> (2 - i)) & 1) for i in range(3)) for m in range(8)] if sum(1 for s in c if not s) == 1]
        c2 = [c for c in [tuple(bool((m >> (3 - i)) & 1) for i in range(4)) for m in range(16)] if sum(1 for s in c if not s) == 2]
        x0, y0, dx, dy = -2.2, 1.25, 1.05, 0.62
        col = VGroup(*[code_barre(c, 0.3, 0.17).move_to([x0 - 1.1, y0 - dy * i, 0]) for i, c in enumerate(c1)])
        lig = VGroup(*[code_barre(c, 0.4, 0.17).move_to([x0 + dx * j, y0 + 0.75, 0]) for j, c in enumerate(c2)])
        t1 = mx(r"\mathcal{S}_1 : \Omega_1 = 3", WHITE, 30).next_to(col, LEFT, buff=0.3)
        t2 = mx(r"\mathcal{S}_2 : \Omega_2 = 6", WHITE, 30).next_to(lig, UP, buff=0.2)
        self.p(FadeIn(col), FadeIn(t1), rt=0.6)
        self.p(FadeIn(lig), FadeIn(t2), rt=0.6)
        self.dire("Deux systèmes séparément isolés : $\\mathcal{S}_1$ (3 spins, un ↓) a 3 états accessibles ; $\\mathcal{S}_2$ (4 spins, deux ↓) en a 6.", lire=2.6)
        cases = VGroup()
        for i, a in enumerate(c1):
            for j, b in enumerate(c2):
                cases.add(VGroup(code_barre(a, 0.3, 0.17), code_barre(b, 0.4, 0.17)).arrange(RIGHT, buff=0.06)
                          .move_to([x0 + dx * j, y0 - dy * i, 0]))
        self.p(LaggedStart(*[FadeIn(c) for c in cases], lag_ratio=0.05), rt=1.8)
        self.dire("Un état du système réuni = un état de $\\mathcal{S}_1$ ET un état de $\\mathcal{S}_2$ : une case du tableau. Il y en a 3 × 6 = 18.", lire=2.6)
        f1 = mx(r"\Omega = \Omega_1\,\Omega_2", WHITE, 46)
        f2 = mx(r"S^* = k\ln\Omega_1 + k\ln\Omega_2 = S_1^* + S_2^*", NB, 44)
        VGroup(f1, f2).arrange(DOWN, buff=0.45).move_to([0.6, -1.25, 0])
        self.p(Write(f1), rt=0.8)
        self.p(Write(f2), rt=1.2)
        self.encadre(f2)
        self.dire("Les nombres d'états se multiplient, le logarithme les additionne : les entropies microcanoniques s'ajoutent.", lire=2.4)
        self.vider()
        g = VGroup(mx(r"S^* = k\times(\text{nombre de l'ordre de } N)", WHITE, 42),
                   mx(r"k\approx 10^{-23}\ \mathrm{J\cdot K^{-1}},\quad N\approx 10^{23}\ \Rightarrow\ S^*\approx 1\ \mathrm{J\cdot K^{-1}}", WHITE, 38),
                   mx(r"R = N_A\,k = 8{,}31\ \mathrm{J\cdot K^{-1}\cdot mol^{-1}}", WHITE, 40)).arrange(DOWN, buff=0.55).move_to([0, 0.7, 0])
        ajuster(g, 12.4)
        for m in g:
            self.p(Write(m), rt=1.0)
            self.pause(1.2)
        self.dire("Ordre de grandeur : k minuscule fois un nombre de l'ordre de N : l'entropie d'un système macroscopique se compte en J/K.", lire=2.6)
        self.vider()
