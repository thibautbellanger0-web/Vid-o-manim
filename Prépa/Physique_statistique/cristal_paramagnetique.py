# =====================================================================
#  PRÉPA – Physique statistique : le cristal paramagnétique parfait, inversion de population et températures négatives.
#  (Diu et al., Éléments de physique statistique, complément II.B ; température microcanonique : chap. II, § III.A.)
#  Vidéo autonome sous-titrée, sans son, en 9 parties :
#  1. Le phénomène : spins nucléaires d'un cristal de LiF, Purcell et Pound (1951), « T < 0 K ? ».
#  2. Le modèle : E = −μ·B (aiguille et courbe −μB cos θ), deux états ∓μB, hypothèses, E = (n↓ − n↑)μB,
#     n↑ et n↓ fixés par E ; retournements par paires à énergie constante (simulation).
#  3. Compter les états : Ω = N!/(n↑! n↓!) (exemple N = 4, permutations), barres pour N = 8, S* = k ln Ω,
#     Stirling (aire sous ln x), S*/Nk = −x↑ ln x↑ − x↓ ln x↓, convergence N = 8, 40, 400, maximum Nk ln 2 et 2^N.
#  4. La température : pourquoi 1/T* = ∂S*/∂E (sens de l'échange), facteur Ω(n↓+1)/Ω(n↓) = n↑/(n↓+1),
#     1/T* = (k/2μB) ln(n↑/n↓), pente en image (corde → tangente, report sur 1/T), courbe T(E), inversion :
#     n↑, n↓ en exponentielles, E = −NμB th(μB/kT) ; calcul pour ¹⁹F à 0,60 T et 300 K.
#  5. Inversion de population : grille de 100 spins, curseur d'énergie, S(E) et T(E) en direct ; populations e^{−ε/kT}.
#  6. Conditions d'existence : spectre borné ; contre-exemple des oscillateurs (S toujours croissante).
#  7. Négatif = plus chaud : contact A (T < 0) / B (T > 0) simulé ; les deux entropies augmentent ; ordre des températures
#     sur l'axe de −1/T.
#  8. Température de spin : spins et réseau ; radiofréquence (saturation à T = +∞, simulation) ; désaimantation adiabatique
#     (T ∝ B, calcul) ; retournement rapide du champ (Larmor, calcul) : −300 K ; relaxation vers le réseau (−1/T continue).
#  9. Retour au cristal ; à retenir.
#  Couleurs d'accent : spin ↑ (bleu), spin ↓ (orange), nombre d'états / entropie (rose). Températures en blanc.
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
#  Cristal paramagnétique parfait. Températures négatives (Diu, complément II.B)
# =====================================================================
import random
from math import comb, log, exp, tanh, lgamma

UPC = "#4FC3F7"     # spin ↑ (état |+⟩, aligné avec B, énergie −μB)
DNC = "#FF8A65"     # spin ↓ (état |−⟩, opposé à B, énergie +μB)


def spin(haut, centre, h=0.62, sw=7):
    centre = np.array(centre, dtype=float)
    a, b = (centre + DOWN * h / 2, centre + UP * h / 2) if haut else (centre + UP * h / 2, centre + DOWN * h / 2)
    return Arrow(a, b, buff=0, color=UPC if haut else DNC, stroke_width=sw, tip_length=0.2 * h / 0.62,
                 max_tip_length_to_length_ratio=0.45, max_stroke_width_to_length_ratio=50)


def rangee(cfg, centre, pas=0.85, h=0.62, sw=7):
    centre = np.array(centre, dtype=float)
    n = len(cfg)
    return VGroup(*[spin(cfg[i], centre + RIGHT * pas * (i - (n - 1) / 2), h, sw) for i in range(n)])


def ln_comb(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)


def s_spin(e):
    """S*/Nk en fonction de e = E/NμB (Stirling)."""
    x = (1 + e) / 2
    if x <= 0 or x >= 1:
        return 0.0
    return -x * log(x) - (1 - x) * log(1 - x)


def pente(e):
    """d(S*/Nk)/d(E/NμB) = μB/kT* = ½ ln(n↑/n↓)."""
    return 0.5 * log((1 - e) / (1 + e))


def etats_aleatoires(N, nbas, rng):
    e = [True] * N
    for i in rng.sample(range(N), nbas):
        e[i] = False
    return e


def film_paires(etat, n, rng):
    """Retournements par paires (un ↑ devient ↓, un ↓ devient ↑) : l'énergie ne change pas."""
    e = list(etat)
    film = [tuple(e)]
    for _ in range(n):
        up = [i for i, s in enumerate(e) if s]
        dn = [i for i, s in enumerate(e) if not s]
        if up and dn:
            i, j = rng.choice(up), rng.choice(dn)
            e[i], e[j] = False, True
        film.append(tuple(e))
    return film


class GrilleSpins(VGroup):
    """Grille de flèches ; poser(etat) retourne seulement les flèches qui changent."""

    def __init__(self, etat, nx, centre, pas=0.42, h=0.3, sw=4):
        super().__init__()
        self.etat = list(etat)
        n = len(etat)
        ny = math.ceil(n / nx)
        centre = np.array(centre, dtype=float)
        for q, s in enumerate(etat):
            i, j = q % nx, q // nx
            c = centre + np.array([pas * (i - (nx - 1) / 2), -pas * (j - (ny - 1) / 2), 0])
            self.add(spin(s, c, h, sw))

    def poser(self, etat):
        for q, (a, b) in enumerate(zip(self.etat, etat)):
            if a != b:
                m = self[q]
                m.rotate(PI, about_point=m.get_center())
                m.set_color(UPC if b else DNC)
        self.etat = list(etat)
        return self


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


def carte_donnees(lignes, titre="Données", fs=30):
    dons = VGroup(*lignes).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    cad = SurroundingRectangle(dons, color=SOFT, buff=0.22, corner_radius=0.12, stroke_width=1.5)
    tit = tx(titre, 18, SOFT).next_to(cad, UP, buff=0.08).align_to(cad, LEFT)
    return VGroup(tit, cad, dons)


def zero_h(ax, x0, x1, c=GRILLE):
    return DashedLine(ax.c2p(x0, 0), ax.c2p(x1, 0), color=c, stroke_width=1.5, dash_length=0.06)


class Paramagnetique(Base, Scene):
    TITRE = "Prépa · Physique statistique · Cristal paramagnétique"

    def construct(self):
        self.demarrer()
        self.phenomene()
        self.modele()
        self.energie_totale()
        self.compter()
        self.stirling()
        self.pourquoi_T()
        self.facteur()
        self.pente_image()
        self.courbe_T()
        self.inverser()
        self.ordre_grandeur()
        self.inversion()
        self.populations()
        self.existence()
        self.contact()
        self.ordre_T()
        self.spins_reseau()
        self.radiofrequence()
        self.desaimantation()
        self.retournement()
        self.relaxation()
        self.retour()
        self.partie("À retenir")
        self.vider()
        self.retenir_pages(
            [
                [
                    (r"E=(n_\downarrow-n_\uparrow)\,\mu B", "énergie fixée : $n_\\uparrow$ et $n_\\downarrow$ fixés", WHITE),
                    (r"\Omega=\frac{N!}{n_\uparrow!\,n_\downarrow!}", "on choisit les places des spins ↓", NB),
                    (r"\frac{S^*}{Nk}=-x_\uparrow\ln x_\uparrow-x_\downarrow\ln x_\downarrow", "nulle aux deux bornes, maximum $Nk\\ln 2$ en E = 0", NB),
                    (r"\frac{1}{T^*}=\frac{\partial S^*}{\partial E}=\frac{k}{2\mu B}\ln\frac{n_\uparrow}{n_\downarrow}", "l'énergie va vers la plus grande pente", WHITE),
                    (r"E=-N\mu B\,\mathrm{th}\frac{\mu B}{kT^*}", "à 300 K et 0,6 T : populations presque égales", WHITE),
                ],
                [
                    (r"n_\downarrow>n_\uparrow\ \Rightarrow\ T^*<0", "populations inversées : S décroît quand E croît", DNC),
                    (r"E\leq E_{\max}", "condition : spectre borné (pas d'énergie cinétique)", WHITE),
                    (r"0_+<T<+\infty\,|\,-\infty<T<0_-", "T < 0 est plus chaud que tout T > 0 ; −1/T est continue", WHITE),
                    (r"T^*\propto B", "désaimantation adiabatique : $n_\\uparrow$, $n_\\downarrow$ et S inchangés", WHITE),
                    (r"\vec B\to-\vec B\ \text{rapide}", "échange les niveaux : T < 0 (Purcell et Pound, 1951)", WHITE),
                ],
            ],
            "Une température négative n'est pas « sous le zéro absolu » : c'est un système plus chaud que l'infini positif.",
        )

    # =================================================================
    #  1. Le phénomène
    # =================================================================
    def phenomene(self):
        self.partie("1 · Le phénomène")
        rng = random.Random(3)
        nx, ny = 12, 6
        N = nx * ny
        etat0 = etats_aleatoires(N, 30, rng)
        film = film_paires(etat0, 300, rng)
        C = np.array([-2.0, 0.3, 0])
        G = GrilleSpins(etat0, nx, C, pas=0.46, h=0.32, sw=4)
        cristal = RoundedRectangle(corner_radius=0.15, width=nx * 0.46 + 0.3, height=ny * 0.46 + 0.3, stroke_color=SOFT,
                                   stroke_width=2).move_to(C)
        lc = tx("Cristal de fluorure de lithium (LiF) : les spins des noyaux", 20, SOFT).next_to(cristal, UP, buff=0.15)
        fB = fleche([-5.9, -0.7, 0], [-5.9, 1.3, 0], WHITE, 6, 0.22)
        lB = mx(r"\vec B", WHITE, 38).next_to(fB, LEFT, buff=0.12)
        trk = ValueTracker(0)
        G.add_updater(lambda m: m.poser(film[min(int(trk.get_value()), len(film) - 1)]))
        self.p(FadeIn(cristal), FadeIn(lc), GrowArrow(fB), FadeIn(lB), FadeIn(G), rt=1.2)
        self.dire("Un cristal dont les noyaux portent un spin : chaque flèche est un minuscule aimant, placé dans un champ magnétique $\\vec B$.",
                  lire=0.6)
        self.p(trk.animate.set_value(60), rt=6.0, rate_func=linear)
        an = mx(r"1951", SOFT, 40).move_to([4.6, 1.5, 0])
        q = mx(r"T_{\text{spins}} < 0\ \mathrm{K}\ ?", WHITE, 50).move_to([4.6, 0.4, 0])
        self.p(FadeIn(an), Write(q), rt=1.0)
        self.dire("En 1951, Purcell et Pound mesurent la température de ces spins… et la trouvent négative. En dessous du zéro absolu ?", lire=0.4)
        self.p(trk.animate.set_value(140), rt=7.0, rate_func=linear)
        self.designer(q)
        self.dire("Ce n'est pas une erreur. On va voir qu'une température négative est même plus chaude que n'importe quelle température positive.",
                  lire=0.4)
        self.p(trk.animate.set_value(220), rt=7.0, rate_func=linear)
        self.dire("Pour le comprendre, il suffit de compter des états, comme dans la vidéo sur le postulat microcanonique.", lire=0.4)
        self.p(trk.animate.set_value(300), rt=5.0, rate_func=linear)
        self.vider()

    # =================================================================
    #  2. Le modèle
    # =================================================================
    def modele(self):
        self.partie("2 · Le modèle")
        C = np.array([-4.3, 0.4, 0])
        th = ValueTracker(0.0)

        def u():
            a = th.get_value()
            return np.array([math.sin(a), math.cos(a), 0.0])
        axe = DashedLine(C + DOWN * 1.5, C + UP * 1.5, color=GRILLE, stroke_width=1.5, dash_length=0.08)
        fB = fleche([-6.4, -0.8, 0], [-6.4, 1.4, 0], WHITE, 6, 0.22)
        lB = mx(r"\vec B", WHITE, 38).next_to(fB, RIGHT, buff=0.12).shift(UP * 0.8)
        aig = always_redraw(lambda: fleche(C - 0.9 * u(), C + 0.9 * u(), WHITE, 7, 0.24))
        lmu = always_redraw(lambda: contour(mx(r"\vec\mu", WHITE, 34)).move_to(C + 1.25 * u() + RIGHT * 0.25))

        def arc():
            a = th.get_value()
            if a < 0.12:
                return VMobject()
            return VGroup(Arc(radius=0.5, start_angle=PI / 2, angle=-a, arc_center=C, color=SOFT, stroke_width=2),
                          contour(mx(r"\theta", SOFT, 28)).move_to(C + 0.75 * np.array([math.sin(a / 2), math.cos(a / 2), 0])))
        ARC = always_redraw(arc)
        self.p(GrowArrow(fB), FadeIn(lB), Create(axe), FadeIn(aig), FadeIn(lmu), rt=1.0)
        self.add(ARC)
        self.dire("Un noyau (ou un électron) qui a un spin porte un moment magnétique $\\vec\\mu$ : c'est une petite aiguille aimantée.", lire=2.2)
        f1 = mx(r"E = -\vec\mu\cdot\vec B = -\mu B\cos\theta", WHITE, 40).move_to([2.9, 2.45, 0])
        self.p(Write(f1), rt=1.0)
        rp = repere((0, PI * 1.05, PI / 2), (-1.2, 1.2, 1), 4.6, 2.6, [2.6, 0.2, 0], r"\theta", r"E/\mu B",
                    xticks=[PI / 2, PI], yticks=[-1, 1], ynums=[-1, 1], fs=22)
        ax = rp[0]
        lx = VGroup(mx(r"\tfrac{\pi}{2}", SOFT, 24).next_to(ax.c2p(PI / 2, -1.2), DOWN, buff=0.12),
                    mx(r"\pi", SOFT, 24).next_to(ax.c2p(PI, -1.2), DOWN, buff=0.12))
        z = zero_h(ax, 0, PI)
        cE = ax.plot(lambda a: -math.cos(a), x_range=[0, PI], color=WHITE, stroke_width=3)
        pl = always_redraw(lambda: point_lumineux().move_to(ax.c2p(th.get_value(), -math.cos(th.get_value()))))
        self.p(FadeIn(rp), FadeIn(lx), Create(z), Create(cE), FadeIn(pl), rt=1.2)
        self.dire("Dans un champ, son énergie vaut $-\\vec\\mu\\cdot\\vec B$ : minimale quand il est aligné sur $\\vec B$ (θ = 0), comme une boussole.",
                  lire=0.4)
        self.p(th.animate.set_value(PI), rt=4.0)
        self.dire("Maximale quand il est retourné (θ = π) : il faut fournir 2μB pour le faire passer d'un sens à l'autre.", lire=0.4)
        self.p(th.animate.set_value(0.0), rt=3.0)
        f2 = mx(r"\vec\mu = \gamma\,\vec S", WHITE, 40).move_to([5.3, -1.75, 0])
        self.p(Write(f2), rt=0.8)
        self.dire("Le moment est proportionnel au spin : $\\vec\\mu = \\gamma\\vec S$, où le rapport gyromagnétique γ dépend du noyau.", lire=2.2)
        d0 = Dot(ax.c2p(0, -1), radius=0.1, color=UPC)
        d1 = Dot(ax.c2p(PI, 1), radius=0.1, color=DNC)
        self.p(cE.animate.set_stroke(opacity=0.25), FadeOut(pl), FadeIn(d0), FadeIn(d1), rt=0.8)
        self.dire("Mais un spin 1/2 est quantique : mesurée selon $\\vec B$, sa composante ne prend que deux valeurs, $\\mu_z = +\\mu$ ou $\\mu_z = -\\mu$.",
                  lire=2.6)
        self.dire("Pas d'angle intermédiaire : il ne reste que les deux points extrêmes de la courbe. Deux états, deux énergies.", lire=2.2)
        self.vider()
        # le diagramme des deux niveaux
        X0 = -5.2
        axeE = fleche([X0, -1.9, 0], [X0, 2.2, 0], GRILLE, 2.5, 0.16)
        lE = mx("E", SOFT, 30).next_to(axeE.get_end(), RIGHT, buff=0.12)
        yb, yh = -1.0, 1.0
        nb_ = Line([X0 + 0.4, yb, 0], [X0 + 2.6, yb, 0], color=UPC, stroke_width=5)
        nh_ = Line([X0 + 0.4, yh, 0], [X0 + 2.6, yh, 0], color=DNC, stroke_width=5)
        sb = spin(True, [X0 + 3.0, yb, 0], 0.5, 6)
        sh = spin(False, [X0 + 3.0, yh, 0], 0.5, 6)
        eb = mx(r"\varepsilon_\uparrow = -\mu B", UPC, 34).next_to(sb, RIGHT, buff=0.25)
        eh = mx(r"\varepsilon_\downarrow = +\mu B", DNC, 34).next_to(sh, RIGHT, buff=0.25)
        gap = BraceBetweenPoints([X0 + 0.25, yb, 0], [X0 + 0.25, yh, 0], direction=LEFT, color=SOFT)
        lg = mx(r"2\mu B", SOFT, 30).next_to(gap, LEFT, buff=0.08)
        self.p(GrowArrow(axeE), FadeIn(lE), Create(nb_), Create(nh_), FadeIn(sb), FadeIn(sh), rt=1.0)
        self.p(FadeIn(eb), FadeIn(eh), FadeIn(gap), FadeIn(lg), rt=0.8)
        self.dire("État ↑ (le livre le note |+⟩) : aligné, énergie −μB. État ↓ (|−⟩) : retourné, énergie +μB. L'écart vaut 2μB.", lire=2.4)
        hyp = VGroup(
            tx("Hypothèses du modèle :", 24, ABSO),
            tx("1. N spins fixés aux nœuds du cristal :\n    on peut les numéroter.", 21, WHITE),
            tx("2. Leurs interactions mutuelles ont une énergie\n    négligeable devant μB…", 21, WHITE),
            tx("3. … mais elles suffisent à retourner les spins :\n    c'est ainsi que l'équilibre s'établit.", 21, WHITE),
            tx("4. On ne regarde que les spins : le reste du cristal\n    (le « réseau ») attendra la partie 8.", 21, WHITE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        ajuster(hyp, 6.4)
        hyp.move_to([3.15, 0.3, 0])
        self.p(FadeIn(hyp[0]), rt=0.4)
        for k in range(1, 5):
            self.p(FadeIn(hyp[k], shift=UP * 0.1), rt=0.6)
            self.pause(2.4)
        self.dire("C'est le « cristal paramagnétique parfait » : sans doute le système le plus simple de toute la physique statistique.", lire=2.2)
        self.vider()

    def energie_totale(self):
        cfg0 = [True, False, True, True, False, True, False, True]
        R = rangee(cfg0, [0.4, 2.0, 0], pas=0.8, h=0.6)
        nums = VGroup(*[mx(str(i + 1), SOFT, 22).next_to(R[i], DOWN, buff=0.12) for i in range(8)])
        fB = fleche([-4.6, 1.4, 0], [-4.6, 2.6, 0], WHITE, 6, 0.2)
        lB = mx(r"\vec B", WHITE, 34).next_to(fB, LEFT, buff=0.12)
        self.p(GrowArrow(fB), FadeIn(lB), LaggedStart(*[GrowArrow(a) for a in R], lag_ratio=0.1), FadeIn(nums), rt=1.2)
        f1 = mx(r"E = n_\uparrow(-\mu B) + n_\downarrow(+\mu B) = (n_\downarrow - n_\uparrow)\,\mu B", WHITE, 38).move_to([0, 0.75, 0])
        f2 = mx(r"n_\uparrow + n_\downarrow = N", WHITE, 38).move_to([-3.0, -0.4, 0])
        f3 = mx(r"n_\downarrow = \frac{1}{2}\left(N + \frac{E}{\mu B}\right),\qquad n_\uparrow = \frac{1}{2}\left(N - \frac{E}{\mu B}\right)", WHITE, 36)
        f3.move_to([0.6, -1.55, 0])
        ajuster(f3, 12.4)
        self.p(Write(f1), rt=1.2)
        self.dire("Les spins sont indépendants : l'énergie totale est la somme des énergies individuelles. Avec $n_\\uparrow$ spins ↑ et $n_\\downarrow$ spins ↓ :",
                  lire=2.6)
        self.p(Write(f2), rt=0.8)
        self.p(Write(f3), rt=1.2)
        c3 = self.encadre(f3)
        self.dire("Deux équations, deux inconnues : fixer l'énergie E, c'est fixer combien de spins sont ↓ (et combien sont ↑).", lire=2.4)
        self.dire("E va de $-N\\mu B$ (tous ↑) à $+N\\mu B$ (tous ↓). Ici N = 8, 3 spins ↓ : E = (3 − 5)μB = −2μB.", lire=2.4)
        self.sortir(f2, f3, c3, rt=0.5)
        nE = Nombre(-2, num_decimal_places=0, font_size=40, color=WHITE)
        lE = row(mx(r"E =", WHITE, 40), nE, mx(r"\mu B", WHITE, 40), buff=0.12).move_to([0, -0.7, 0])
        self.p(FadeIn(lE), rt=0.5)
        self.dire("Système isolé : son énergie ne change pas. Les interactions retournent donc les spins par paires de sens opposés.", lire=0.4)
        cfg = list(cfg0)
        rng = random.Random(5)
        for _ in range(4):
            i = rng.choice([q for q in range(8) if cfg[q]])
            j = rng.choice([q for q in range(8) if not cfg[q]])
            cfg[i], cfg[j] = False, True
            self.p(Transform(R[i], spin(False, R[i].get_center(), 0.6, 7), path_arc=PI),
                   Transform(R[j], spin(True, R[j].get_center(), 0.6, 7), path_arc=PI), rt=0.8)
            self.designer(nE, rt=0.5)
        self.dire("Les spins changent de place, mais $n_\\uparrow = 5$ et $n_\\downarrow = 3$ restent fixés : E aussi.", lire=2.0)
        self.dire("(Un spin ↓ pourrait aussi se retourner en émettant un photon, mais à ces fréquences radio c'est extrêmement rare : on le néglige.)",
                  lire=2.6)
        self.vider()

    # =================================================================
    #  3. Compter les états
    # =================================================================
    def compter(self):
        self.partie("3 · Compter les états")
        self.dire("Combien d'états microscopiques ont l'énergie E ? Commençons petit : N = 4 spins, dont 2 ↓.", lire=1.8)
        cfgs = [c for c in [tuple(bool((m >> (3 - i)) & 1) for i in range(4)) for m in range(16)] if sum(1 for s in c if not s) == 2]
        lignes = VGroup()
        for q, c in enumerate(cfgs):
            lignes.add(rangee(c, [-4.6 + 3.0 * (q % 3), 1.85 - 1.0 * (q // 3), 0], pas=0.5, h=0.5, sw=6))
        self.p(LaggedStart(*[FadeIn(l, shift=DOWN * 0.1) for l in lignes], lag_ratio=0.2), rt=2.0)
        self.dire("Les voici tous : un état = le choix des 2 places occupées par les spins ↓ parmi les 4. Il y en a 6.", lire=2.2)
        # les permutations
        base = (False, True, False, True)
        perms = VGroup()
        etiqs = [("1", "1", "2", "2"), ("2", "1", "1", "2"), ("1", "2", "2", "1"), ("2", "2", "1", "1")]
        for k, et in enumerate(etiqs):
            r = rangee(base, [-4.6 + 3.0 * (k % 2), -0.65 - 1.0 * (k // 2), 0], pas=0.5, h=0.5, sw=6)
            lab = VGroup(*[mx(et[i], UPC if base[i] else DNC, 22).next_to(r[i], RIGHT, buff=0.03).shift(DOWN * 0.15) for i in range(4)])
            perms.add(VGroup(r, lab))
        self.p(LaggedStart(*[FadeIn(p_) for p_ in perms], lag_ratio=0.2), rt=1.6)
        f = mx(r"\Omega = \frac{4!}{2!\times 2!} = \frac{24}{4} = 6", NB, 44).move_to([3.6, -1.15, 0])
        self.dire("Pourquoi cette formule ? Numérotons les spins ↓ (1, 2) et les spins ↑ (1, 2) : il y a 4! = 24 façons d'aligner 4 objets numérotés.",
                  lire=2.8)
        cad = SurroundingRectangle(perms, color=ABSO, buff=0.12, stroke_width=2)
        self.p(Create(cad), rt=0.6)
        self.dire("Mais échanger les deux ↓ entre eux (2! façons) ou les deux ↑ entre eux (2! façons) redonne le même état. D'où 24/(2! × 2!) = 6.",
                  lire=2.8)
        self.p(Write(f), rt=1.0)
        self.vider()
        g1 = mx(r"\Omega(E) = C_N^{\,n_\downarrow} = \frac{N!}{n_\downarrow!\;n_\uparrow!}", NB, 50).move_to([0, 1.9, 0])
        g2 = mx(r"S^* = k\ln\Omega", NB, 50).move_to([0, 0.55, 0])
        self.p(Write(g1), rt=1.2)
        self.encadre(g1)
        self.dire("En général : on choisit les places des $n_\\downarrow$ spins ↓ parmi N. Tous les états de même énergie ne diffèrent que par ces places.",
                  lire=2.6)
        self.p(Write(g2), rt=0.8)
        self.dire("Le postulat microcanonique : ces Ω états sont équiprobables, et l'entropie vaut $S^* = k\\ln\\Omega$ (k : constante de Boltzmann).",
                  lire=2.6)
        self.vider()
        # N = 8 : barres de Ω et points de S
        vals = [comb(8, n) for n in range(9)]
        rp1 = repere((0, 9, 1), (0, 80, 20), 5.2, 2.0, [-3.3, 1.15, 0], r"n_\downarrow", r"\Omega", ynums=[40, 80], yticks=[20, 40, 60, 80], fs=20)
        ax1 = rp1[0]
        bars = VGroup(*[Rectangle(width=0.4, height=max(ax1.c2p(0, v)[1] - ax1.c2p(0, 0)[1], 0.01), stroke_width=0, fill_color=NB,
                                  fill_opacity=0.85).move_to(ax1.c2p(n + 0.5, 0), aligned_edge=DOWN) for n, v in enumerate(vals)])
        nlab = VGroup(*[mx(str(n), SOFT, 20).next_to(ax1.c2p(n + 0.5, 0), DOWN, buff=0.1) for n in range(9)])
        vlab = VGroup(*[mx(str(v), WHITE, 20).next_to(bars[n], UP, buff=0.06) for n, v in enumerate(vals)])
        self.p(FadeIn(rp1), FadeIn(nlab), rt=0.6)
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1), FadeIn(vlab, lag_ratio=0.1), rt=1.8)
        self.dire("N = 8 spins (comme dans la vidéo sur le postulat) : 1, 8, 28, 56, 70, 56, 28, 8, 1 états selon le nombre de spins ↓.", lire=2.4)
        rp2 = repere((-8, 8.6, 2), (0, 5, 1), 4.4, 1.6, [3.0, 1.0, 0], r"E/\mu B", r"S^*/k", xnums=[-8, 0, 8], ynums=[2, 4],
                     xticks=[-8, -4, 0, 4, 8], yticks=[1, 2, 3, 4], fs=20)
        ax2 = rp2[0]
        pts = VGroup(*[Dot(ax2.c2p(2 * n - 8, log(v)), radius=0.07, color=NB) for n, v in enumerate(vals)])
        self.p(FadeIn(rp2), rt=0.6)
        self.p(*[TransformFromCopy(bars[n], pts[n]) for n in range(9)], rt=1.6)
        self.dire("À droite, l'entropie $S^*/k = \\ln\\Omega$ en fonction de l'énergie $E = (2n_\\downarrow - N)\\mu B$.", lire=2.2)
        cad = VGroup(SurroundingRectangle(pts[0], color=ABSO, buff=0.1), SurroundingRectangle(pts[8], color=ABSO, buff=0.1))
        self.p(Create(cad), rt=0.6)
        self.dire("Aux deux bouts, un seul état : tous ↑ (E minimale) ou tous ↓ (E maximale). L'entropie y est nulle.", lire=2.2)
        self.dire("Entre les deux, elle monte puis redescend : elle est maximale à E = 0, autant de ↑ que de ↓. Retenez cette forme en cloche.",
                  lire=2.6)
        self.vider()

    def stirling(self):
        rp = repere((0, 12.5, 2), (0, 2.8, 1), 5.6, 2.4, [-3.2, 0.55, 0], r"x", r"\ln x",
                    xnums=[2, 4, 6, 8, 10, 12], ynums=[1, 2], xticks=list(range(1, 13)), yticks=[1, 2], fs=20)
        ax = rp[0]
        bars = VGroup(*[Rectangle(width=ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0], height=max(0.001, ax.c2p(0, log(k))[1] - ax.c2p(0, 0)[1]),
                                  stroke_color=NB, stroke_width=1.5, fill_color=NB, fill_opacity=0.35)
                        .move_to(ax.c2p(k - 0.5, 0), aligned_edge=DOWN) for k in range(2, 13)])
        courbe = ax.plot(lambda x: log(x), x_range=[1, 12.5], color=WHITE, stroke_width=3)
        self.dire("Pour un cristal réel, N est de l'ordre de $10^{23}$ : il faut une formule approchée pour ln N!.", lire=2.0)
        self.p(FadeIn(rp), Create(courbe), rt=1.0)
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), rt=1.4)
        f = VGroup(mx(r"\ln n! = \ln 1+\ln 2+\dots+\ln n", WHITE, 34),
                   mx(r"\approx \int_1^n \ln x\,\mathrm{d}x = \big[x\ln x - x\big]_1^n", WHITE, 34),
                   mx(r"\ln n! \approx n\ln n - n", NB, 40)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        ajuster(f, 6.2)
        f.move_to([3.4, 0.9, 0])
        self.p(FadeIn(f[0]), rt=0.6)
        self.dire("ln n! est une somme de logarithmes : l'aire des barres roses (largeur 1, hauteur ln k).", lire=2.0)
        self.p(FadeIn(f[1]), rt=0.6)
        self.dire("Pour n grand, c'est presque l'aire sous la courbe ln x, qu'on calcule avec la primitive x ln x − x.", lire=2.2)
        self.p(FadeIn(f[2]), rt=0.6)
        self.encadre(f[2])
        self.dire("C'est la formule de Stirling (le « +1 » de la borne inférieure est négligeable devant n ln n).", lire=2.0)
        self.vider()
        L1 = mx(r"\frac{S^*}{k} = \ln N! - \ln n_\downarrow! - \ln n_\uparrow!", WHITE, 40)
        L2 = mx(r"\approx (N\ln N - N) - (n_\downarrow\ln n_\downarrow - n_\downarrow) - (n_\uparrow\ln n_\uparrow - n_\uparrow)", WHITE, 36)
        L3 = mx(r"= N\ln N - n_\downarrow\ln n_\downarrow - n_\uparrow\ln n_\uparrow", WHITE, 40)
        col = VGroup(L1, L2, L3).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        ajuster(col, 12.4)
        col.move_to([0, 0.75, 0])
        self.p(Write(L1), rt=1.0)
        self.dire("On prend le logarithme de $\\Omega = N!/(n_\\downarrow!\\,n_\\uparrow!)$ : le quotient devient une différence.", lire=2.0)
        self.p(Write(L2), rt=1.2)
        self.dire("Stirling sur chaque factorielle…", lire=1.0)
        self.p(Write(L3), rt=1.0)
        self.dire("… et les termes sans logarithme s'en vont, car $-N + n_\\downarrow + n_\\uparrow = 0$.", lire=1.8)
        self.vider()
        M1 = mx(r"N\ln N = n_\downarrow\ln N + n_\uparrow\ln N", WHITE, 40)
        M2 = mx(r"\frac{S^*}{k} = -n_\downarrow\ln\frac{n_\downarrow}{N} - n_\uparrow\ln\frac{n_\uparrow}{N}", WHITE, 40)
        M3 = mx(r"\frac{S^*}{Nk} = -x_\downarrow\ln x_\downarrow - x_\uparrow\ln x_\uparrow", NB, 50)
        col = VGroup(M1, M2, M3).arrange(DOWN, buff=0.45).move_to([0, 1.1, 0])
        self.p(Write(M1), rt=1.0)
        self.dire("Astuce : on écrit $N\\ln N = (n_\\downarrow + n_\\uparrow)\\ln N$ et on regroupe chaque terme avec son logarithme.", lire=2.2)
        self.p(Write(M2), rt=1.0)
        self.p(Write(M3), rt=1.0)
        self.encadre(M3)
        xs = mx(r"x_\downarrow = \frac{n_\downarrow}{N} = \frac{1}{2}\left(1 + \frac{E}{N\mu B}\right),\quad x_\uparrow = \frac{1}{2}\left(1 - \frac{E}{N\mu B}\right)",
                WHITE, 34).move_to([0, -1.75, 0])
        ajuster(xs, 12.4)
        self.p(Write(xs), rt=1.0)
        self.dire("$x_\\downarrow$ et $x_\\uparrow$ sont les fractions de spins ↓ et ↑, données par l'énergie. L'entropie est proportionnelle à N : elle est extensive.",
                  lire=2.8)
        self.vider()
        # courbe et convergence des points exacts
        rp = repere((-1, 1.1, 0.5), (0, 0.8, 0.2), 7.0, 3.2, [-1.6, 0.4, 0], r"E/N\mu B", r"S^*/Nk",
                    xnums=[-1, 0, 1], ynums=[0.2, 0.4, 0.6], xticks=[-1, -0.5, 0, 0.5, 1], yticks=[0.2, 0.4, 0.6], fs=20)
        ax = rp[0]
        cS = ax.plot(s_spin, x_range=[-0.9999, 0.9999], color=NB, stroke_width=4)
        self.p(FadeIn(rp), Create(cS), rt=1.4)
        leg = VGroup()
        series = VGroup()
        for k, (N, c, r) in enumerate(((8, ABSO, 0.07), (40, UPC, 0.045), (400, WHITE, 0.03))):
            pas = 1 if N < 100 else 8
            pts = VGroup(*[Dot(ax.c2p((2 * n - N) / N, ln_comb(N, n) / N), radius=r, color=c) for n in range(0, N + 1, pas)])
            series.add(pts)
            l = row(Dot(radius=0.07, color=c), mx(r"N = %d" % N, WHITE, 28), buff=0.15)
            leg.add(l)
        leg.arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([4.6, 1.6, 0])
        self.dire("En rose, la formule de Stirling. Plaçons les valeurs exactes $\\ln\\Omega/N$ pour des cristaux de plus en plus grands.", lire=0.4)
        for k in range(3):
            self.p(FadeIn(series[k], lag_ratio=0.05), FadeIn(leg[k]), rt=1.2)
            if k < 2:
                self.pause(1.0)
                self.p(series[k].animate.set_opacity(0.3), rt=0.4)
        self.dire("Les points rejoignent la courbe quand N grandit : pour un cristal macroscopique, la formule est exacte à une précision inouïe.",
                  lire=2.6)
        pm = point_lumineux().move_to(ax.c2p(0, log(2)))
        lm = contour(mx(r"\ln 2", ABSO, 30)).next_to(ax.c2p(0, log(2)), UP, buff=0.25)
        self.p(FadeIn(pm), FadeIn(lm), rt=0.6)
        self.dire("Maximum en E = 0 ($x_\\downarrow = x_\\uparrow = 1/2$) : $S^* = Nk\\ln 2$. Aux bords, $S^* = 0$.", lire=2.2)
        self.vider()
        tab = tableau([[r"N", r"\ln 2^N = N\ln 2", r"\ln 2^N - \ln\Omega(E=0)"],
                       [r"8", r"5{,}5", r"1{,}3"], [r"4\,000", r"2\,773", r"4{,}4"], [r"6\times10^{23}", r"4\times10^{23}", r"28"]], fs=30)
        tab.move_to([0, 0.6, 0])
        self.p(FadeIn(tab), rt=1.0)
        self.dire("Curiosité : N ln 2, c'est le logarithme de $2^N$, le nombre total d'états, toutes énergies confondues.", lire=2.2)
        self.dire("Les états d'énergie nulle n'en sont qu'une petite fraction ($\\Omega(0) \\approx 2^N/\\sqrt{\\pi N/2}$)… mais leurs logarithmes ne diffèrent que de 28 sur $4\\times10^{23}$.",
                  lire=2.8)
        self.dire("En entropie, cette différence est invisible : c'est la magie des grands nombres.", lire=1.8)
        self.vider()

    # =================================================================
    #  4. La température
    # =================================================================
    def pourquoi_T(self):
        self.partie("4 · La température")
        bA = RoundedRectangle(corner_radius=0.12, width=2.4, height=1.5, stroke_color=WHITE, stroke_width=2).move_to([-4.4, 1.5, 0])
        bB = RoundedRectangle(corner_radius=0.12, width=2.4, height=1.5, stroke_color=WHITE, stroke_width=2).move_to([-1.2, 1.5, 0])
        lA = mx(r"\mathcal{A}", WHITE, 40).move_to(bA)
        lB = mx(r"\mathcal{B}", WHITE, 40).move_to(bB)
        fl = fleche([-2.25, 1.5, 0], [-3.35, 1.5, 0], ABSO, 5, 0.2)
        ld = mx(r"\mathrm{d}E", ABSO, 30).next_to(fl, UP, buff=0.08)
        self.p(Create(bA), Create(bB), FadeIn(lA), FadeIn(lB), rt=0.8)
        self.dire("Avant de calculer une température, rappelons sa définition microcanonique, et surtout pourquoi c'est la bonne.", lire=2.0)
        self.p(GrowArrow(fl), FadeIn(ld), rt=0.6)
        self.dire("Deux systèmes isolés ensemble échangent de l'énergie. Supposons que $\\mathcal{A}$ reçoive dE de $\\mathcal{B}$.", lire=2.2)
        f1 = mx(r"\mathrm{d}S^*_{\text{tot}} = \frac{\partial S^*_A}{\partial E_A}\,\mathrm{d}E - \frac{\partial S^*_B}{\partial E_B}\,\mathrm{d}E", WHITE, 38)
        f2 = mx(r"\mathrm{d}S^*_{\text{tot}} > 0\ \Rightarrow\ \mathrm{d}E > 0\ \text{si}\ \frac{\partial S^*_A}{\partial E_A} > \frac{\partial S^*_B}{\partial E_B}", WHITE, 38)
        f3 = mx(r"\frac{1}{T^*} = \frac{\partial S^*}{\partial E}", WHITE, 54)
        col = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45)
        ajuster(col, 12.4)
        col.move_to([0.6, -0.55, 0])
        f1.align_to(f2, LEFT)
        self.p(Write(f1), rt=1.2)
        self.dire("L'entropie totale varie de la pente de $S_A$ fois dE, moins la pente de $S_B$ fois dE (les entropies s'ajoutent).", lire=2.4)
        self.p(Write(f2), rt=1.2)
        self.dire("L'évolution spontanée fait croître l'entropie : l'énergie va vers le système dont la pente ∂S/∂E est la plus grande.", lire=2.6)
        self.dire("Grande pente = gros gain d'entropie par joule reçu = système « affamé » d'énergie, donc froid. D'où l'inverse :", lire=2.4)
        self.p(Write(f3), rt=1.0)
        self.encadre(f3)
        self.dire("À l'équilibre, les pentes sont égales : même température. Et l'énergie va de la petite pente (chaud) vers la grande (froid).",
                  lire=2.6)
        self.vider()

    def facteur(self):
        vals = [comb(8, n) for n in range(9)]
        rp1 = repere((0, 9, 1), (0, 80, 20), 7.2, 2.2, [-1.6, 1.25, 0], r"n_\downarrow", r"\Omega", ynums=[40, 80], yticks=[20, 40, 60, 80], fs=20)
        ax1 = rp1[0]
        bars = VGroup(*[Rectangle(width=0.45, height=max(ax1.c2p(0, v)[1] - ax1.c2p(0, 0)[1], 0.01), stroke_width=0, fill_color=NB,
                                  fill_opacity=0.85).move_to(ax1.c2p(n + 0.5, 0), aligned_edge=DOWN) for n, v in enumerate(vals)])
        nlab = VGroup(*[mx(str(n), SOFT, 20).next_to(ax1.c2p(n + 0.5, 0), DOWN, buff=0.1) for n in range(9)])
        self.p(FadeIn(rp1), FadeIn(nlab), FadeIn(bars), rt=0.8)
        self.dire("Retournons un spin ↑ en ↓ : l'énergie augmente de 2μB. Par quel facteur le nombre d'états est-il multiplié ?", lire=2.2)
        facs = VGroup()
        for n in range(8):
            r = vals[n + 1] / vals[n]
            s = ("%.3g" % r).replace(".", "{,}")
            c = NB if r > 1 else DNC
            arc = CurvedArrow(bars[n].get_top() + UP * 0.12, bars[n + 1].get_top() + UP * 0.12, angle=-PI / 2, color=c, stroke_width=2.5,
                              tip_length=0.12)
            t = contour(mx(r"\times" + s, c, 20)).next_to(arc, UP, buff=0.02)
            facs.add(VGroup(arc, t))
        self.p(LaggedStart(*[FadeIn(f_) for f_ in facs], lag_ratio=0.2), rt=2.4)
        self.dire("Tant qu'il y a plus de ↑ que de ↓, le facteur dépasse 1 : ajouter de l'énergie crée des états (56 → 70).", lire=2.4)
        self.p(Indicate(facs[3], color=ABSO), rt=0.8)
        self.p(Indicate(facs[5], color=ABSO), rt=0.8)
        self.dire("Au-delà de la moitié, il passe sous 1 : ajouter de l'énergie fait PERDRE des états (56 → 28). L'entropie décroît.", lire=2.4)
        g1 = mx(r"\frac{\Omega(n_\downarrow+1)}{\Omega(n_\downarrow)} = \frac{N!}{(n_\downarrow+1)!\,(n_\uparrow-1)!}\times\frac{n_\downarrow!\,n_\uparrow!}{N!} = \frac{n_\uparrow}{n_\downarrow+1}",
                WHITE, 32).move_to([0, -1.0, 0])
        ajuster(g1, 12.6)
        self.p(Write(g1), rt=1.4)
        self.dire("En général, les factorielles se simplifient presque toutes : le facteur vaut $n_\\uparrow/(n_\\downarrow+1)$.", lire=2.0)
        self.dire("Il y a $n_\\uparrow$ spins ↑ à retourner, et le nouvel état est obtenu de $n_\\downarrow + 1$ façons : c'est le rapport des deux.", lire=2.6)
        self.vider()
        h1 = mx(r"\Delta S^* = k\ln\frac{n_\uparrow}{n_\downarrow+1}\quad\text{pour}\quad \Delta E = 2\mu B", WHITE, 40)
        h2 = mx(r"\frac{1}{T^*} = \frac{\Delta S^*}{\Delta E} \approx \frac{k}{2\mu B}\,\ln\frac{n_\uparrow}{n_\downarrow}", WHITE, 50)
        h3 = mx(r"\frac{\partial}{\partial n_\downarrow}\left(-n_\downarrow\ln n_\downarrow - n_\uparrow\ln n_\uparrow\right) = \ln\frac{n_\uparrow}{n_\downarrow}\quad(\mathrm{d}n_\uparrow = -\mathrm{d}n_\downarrow)",
                 SOFT, 30)
        col = VGroup(h1, h2, h3).arrange(DOWN, buff=0.55).move_to([0, 0.75, 0])
        ajuster(col, 12.4)
        self.p(Write(h1), rt=1.0)
        self.dire("L'entropie gagnée est le logarithme du facteur, pour un gain d'énergie 2μB.", lire=1.8)
        self.p(Write(h2), rt=1.2)
        self.encadre(h2)
        self.dire("Pour N grand, $n_\\downarrow + 1 \\approx n_\\downarrow$ : voici la température du cristal (formule B.13 du livre).", lire=2.2)
        self.p(Write(h3), rt=1.0)
        self.dire("Même résultat en dérivant la formule de Stirling : avec $\\mathrm{d}E = 2\\mu B\\,\\mathrm{d}n_\\downarrow$, les deux « +1 » des dérivées se compensent.",
                  lire=2.8)
        self.vider()

    def pente_image(self):
        rp1 = repere((-1, 1.1, 0.5), (0, 0.8, 0.4), 6.0, 1.5, [-2.6, 1.55, 0], r"E/N\mu B", r"S^*/Nk", xnums=[], ynums=[0.4],
                     xticks=[-1, -0.5, 0, 0.5, 1], yticks=[0.4], fs=20)
        rp2 = repere((-1, 1.1, 0.5), (-2.5, 2.5, 1), 6.0, 1.7, [-2.6, -1.0, 0], r"E/N\mu B", r"\mu B/kT^*", xnums=[-1, 0, 1], ynums=[-2, 0, 2],
                     xticks=[-1, -0.5, 0, 0.5, 1], yticks=[-2, -1, 1, 2], fs=20)
        a1, a2 = rp1[0], rp2[0]
        cS = a1.plot(s_spin, x_range=[-0.9999, 0.9999], color=NB, stroke_width=3.5)
        z2 = zero_h(a2, -1, 1.05)
        self.p(FadeIn(rp1), Create(cS), rt=1.0)
        self.dire("La température se lit sur la courbe d'entropie : 1/T est sa pente. Voyons ce que veut dire cette dérivée.", lire=1.8)
        e0 = ValueTracker(-0.6)
        de = ValueTracker(0.7)

        def corde():
            e, d = e0.get_value(), de.get_value()
            A_, B_, C_ = a1.c2p(e, s_spin(e)), a1.c2p(e + d, s_spin(e)), a1.c2p(e + d, s_spin(e + d))
            g = VGroup(Line(A_, B_, color=DNC, stroke_width=4), Line(B_, C_, color=NB, stroke_width=4),
                       DashedLine(A_, C_, color=WHITE, stroke_width=2, dash_length=0.06))
            g.add(contour(mx(r"\Delta E", DNC, 24)).next_to(Line(A_, B_), DOWN, buff=0.06))
            g.add(contour(mx(r"\Delta S", NB, 24)).next_to(Line(B_, C_), RIGHT, buff=0.06))
            return g
        TR = always_redraw(corde)
        PH = always_redraw(lambda: point_lumineux().move_to(a1.c2p(e0.get_value(), s_spin(e0.get_value()))))
        npe = Nombre(0.0, num_decimal_places=2, font_size=34, color=WHITE)
        lpe = row(tx("Pente :", 22, WHITE), npe, buff=0.2).move_to([4.2, 1.9, 0])
        npe.add_updater(lambda m: m.set_value((s_spin(e0.get_value() + de.get_value()) - s_spin(e0.get_value())) / de.get_value()))
        self.p(FadeIn(PH), FadeIn(TR), FadeIn(lpe), rt=0.8)
        self.dire("Ajoutons au cristal une énergie ΔE (très exagérée ici) : son entropie gagne ΔS. Le rapport ΔS/ΔE est la pente du pointillé.", lire=0.4)
        self.p(de.animate.set_value(0.05), rt=4.0)
        tg = always_redraw(lambda: Line(a1.c2p(e0.get_value() - 0.3, s_spin(e0.get_value()) - 0.3 * pente(e0.get_value())),
                                        a1.c2p(e0.get_value() + 0.3, s_spin(e0.get_value()) + 0.3 * pente(e0.get_value())),
                                        color=ABSO, stroke_width=3))
        self.p(Create(tg), FadeOut(TR), rt=0.8)
        npe.clear_updaters()
        npe.add_updater(lambda m: m.set_value(pente(e0.get_value())))
        self.dire("Quand ΔE devient petit, le pointillé devient la tangente : sa pente est la dérivée, c'est-à-dire μB/kT (en unités réduites).", lire=2.6)
        es = np.linspace(-0.98, 0.98, 197)

        def trace():
            e = e0.get_value()
            pts = [a2.c2p(x, pente(x)) for x in es if x <= e]
            pts.append(a2.c2p(e, pente(e)))
            if len(pts) < 2:
                pts.append(pts[0])
            m = VMobject(stroke_color=WHITE, stroke_width=3.5)
            m.set_points_as_corners(pts)
            return m
        self.p(e0.animate.set_value(-0.98), rt=1.5)
        PB = always_redraw(lambda: point_lumineux(WHITE).move_to(a2.c2p(e0.get_value(), pente(e0.get_value()))))
        liaison = always_redraw(lambda: DashedLine(a1.c2p(e0.get_value(), 0), a2.c2p(e0.get_value(), pente(e0.get_value())),
                                                   color=SOFT, stroke_width=1.5, dash_length=0.07))
        TRC = always_redraw(trace)
        self.p(FadeIn(rp2), Create(z2), FadeIn(PB), FadeIn(liaison), rt=0.8)
        self.add(TRC)
        self.dire("Faisons glisser l'énergie et reportons la pente en dessous : c'est la courbe de 1/T. Au départ, presque tous les spins sont ↑.", lire=0.4)
        self.p(e0.animate.set_value(-0.02), rt=7.0, rate_func=linear)
        self.dire("La pente diminue, et s'annule au sommet (autant de ↑ que de ↓) : 1/T = 0, la température est infinie.", lire=2.2)
        self.p(e0.animate.set_value(0.98), rt=7.0, rate_func=linear)
        self.dire("Après le sommet, la pente est négative : 1/T < 0, donc T < 0. La température négative vient de là : l'entropie décroît.", lire=2.6)
        lb = VGroup(mx(r"\tfrac12\ln\tfrac{n_\uparrow}{n_\downarrow}", WHITE, 32)).move_to([3.9, -0.6, 0])
        self.p(FadeIn(lb), rt=0.6)
        self.dire("Cette courbe est exactement $\\frac{1}{2}\\ln(n_\\uparrow/n_\\downarrow)$ : positive si $n_\\uparrow > n_\\downarrow$, négative si $n_\\downarrow > n_\\uparrow$.",
                  lire=2.4)
        npe.clear_updaters()
        self.vider()

    def courbe_T(self):
        rp1 = repere((-1, 1.1, 0.5), (-2.5, 2.5, 1), 5.2, 3.0, [-3.6, 0.35, 0], r"E/N\mu B", r"\mu B/kT^*", xnums=[-1, 0, 1], ynums=[-2, 0, 2],
                     xticks=[-1, -0.5, 0, 0.5, 1], yticks=[-2, -1, 1, 2], fs=20)
        rp2 = repere((-1, 1.1, 0.5), (-4, 4, 2), 5.2, 3.0, [3.0, 0.35, 0], r"E/N\mu B", r"kT^*/\mu B", xnums=[-1, 0, 1], ynums=[-4, 0, 4],
                     xticks=[-1, -0.5, 0, 0.5, 1], yticks=[-4, -2, 2, 4], fs=20)
        a1, a2 = rp1[0], rp2[0]
        c1 = a1.plot(pente, x_range=[-0.98, 0.98], color=WHITE, stroke_width=3.5)
        eb = 0.2449
        c2 = VGroup(a2.plot(lambda e: 1 / pente(e), x_range=[-0.999, -eb], color=WHITE, stroke_width=3.5),
                    a2.plot(lambda e: 1 / pente(e), x_range=[eb, 0.999], color=WHITE, stroke_width=3.5))
        asy = DashedLine(a2.c2p(0, -4), a2.c2p(0, 4), color=ABSO, stroke_width=2, dash_length=0.08)
        self.p(FadeIn(rp1), Create(c1), Create(zero_h(a1, -1, 1.05)), rt=1.0)
        self.dire("À gauche, 1/T, la pente : elle varie continûment. À droite, son inverse, T elle-même (figure 2 du livre).", lire=0.4)
        self.p(FadeIn(rp2), Create(zero_h(a2, -1, 1.05)), Create(c2), rt=1.6)
        self.p(Create(asy), rt=0.6)
        e = ValueTracker(-0.97)

        def T_aff(x):
            t = 1 / pente(x) if abs(pente(x)) > 1e-9 else 99
            return max(-4.2, min(4.2, t))
        P1 = always_redraw(lambda: point_lumineux().move_to(a1.c2p(e.get_value(), pente(e.get_value()))))
        P2 = always_redraw(lambda: point_lumineux().move_to(a2.c2p(e.get_value(), T_aff(e.get_value()))))
        self.p(FadeIn(P1), FadeIn(P2), rt=0.5)
        self.dire("Tous les spins ↑ : T part de 0. On ajoute de l'énergie : T croît, et file vers +∞ quand on approche de E = 0.", lire=0.4)
        self.p(e.animate.set_value(-0.12), rt=5.0, rate_func=linear)
        self.p(e.animate.set_value(0.12), rt=1.2, rate_func=linear)
        self.dire("Passé E = 0, T réapparaît à −∞, puis remonte vers 0 par valeurs négatives, quand tous les spins deviennent ↓.", lire=0.4)
        self.p(e.animate.set_value(0.97), rt=5.0, rate_func=linear)
        self.dire("T saute de +∞ à −∞, alors que 1/T passe tranquillement par 0 : rien de brutal ne se passe dans le cristal.", lire=2.4)
        self.dire("C'est 1/T, et non T, qui décrit bien l'état des spins. On y reviendra.", lire=1.8)
        self.vider()

    def inverser(self):
        L1 = mx(r"\frac{n_\uparrow}{n_\downarrow} = e^{2\mu B/kT^*}", WHITE, 46)
        L2 = mx(r"n_\uparrow = N\,\frac{e^{\mu B/kT^*}}{e^{\mu B/kT^*} + e^{-\mu B/kT^*}},\qquad n_\downarrow = N\,\frac{e^{-\mu B/kT^*}}{e^{\mu B/kT^*} + e^{-\mu B/kT^*}}",
                WHITE, 36)
        L3 = mx(r"E = (n_\downarrow - n_\uparrow)\,\mu B = -N\mu B\ \mathrm{th}\frac{\mu B}{kT^*}", WHITE, 44)
        col = VGroup(L1, L2, L3).arrange(DOWN, buff=0.55).move_to([0, 0.75, 0])
        ajuster(col, 12.4)
        self.p(Write(L1), rt=1.0)
        self.dire("On inverse la formule : le rapport des populations est l'exponentielle de 2μB/kT.", lire=1.8)
        self.p(Write(L2), rt=1.4)
        self.dire("Avec $n_\\uparrow + n_\\downarrow = N$, chaque population est proportionnelle à $e^{-\\varepsilon/kT}$ : c'est le facteur de Boltzmann du chapitre III.",
                  lire=2.8)
        self.p(Write(L3), rt=1.2)
        self.encadre(L3)
        self.dire("Et l'énergie : th, la tangente hyperbolique, est $(e^x - e^{-x})/(e^x + e^{-x})$, qui va de −1 à +1.", lire=2.4)
        self.vider()

    def ordre_grandeur(self):
        self.dire("Ordre de grandeur : les noyaux de fluor d'un cristal de LiF, dans un champ de 0,60 T, à 300 K.", lire=1.8)
        d1 = MathTex(r"\mu = ", r"1{,}33\times10^{-26}\ \mathrm{J\cdot T^{-1}}", r"\ (^{19}\mathrm{F})", font_size=30)
        d2 = MathTex(r"B = ", r"0{,}60\ \mathrm{T}", font_size=30)
        d3 = MathTex(r"k = ", r"1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", font_size=30)
        d4 = MathTex(r"T = ", r"300\ \mathrm{K}", font_size=30)
        carte = carte_donnees([d1, d2, d3, d4])
        carte.to_edge(LEFT, buff=0.6).set_y(0.9)
        self.p(FadeIn(carte), rt=0.8)
        E = mx(r"x = \frac{\mu B}{kT}", WHITE, 46)
        AN = MathTex(r"x = \frac{", r"1{,}33\times10^{-26}\ \mathrm{J\cdot T^{-1}}", r"\times", r"0{,}60\ \mathrm{T}", r"}{",
                     r"1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", r"\times", r"300\ \mathrm{K}", r"}", font_size=32)
        R = MathTex(r"x = ", r"1{,}9\times10^{-6}", font_size=44)
        R[1].set_color(RES)
        page = VGroup(E, AN, R).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        xg = carte.get_right()[0] + 0.5
        ajuster(page, 6.7 - xg, 4.6)
        page.move_to([0, 0, 0]).align_to([xg, 0, 0], LEFT).align_to([0, 2.5, 0], UP)
        lab_e = tx("Expression littérale", 16, OR).next_to(E, UP, buff=0.2).align_to(E, LEFT)
        self.p(FadeIn(lab_e), Write(E), rt=1.0)
        self.encadre(E)
        lab_a = tx("Application numérique", 16, SOFT).next_to(AN, UP, buff=0.2).align_to(AN, LEFT)
        self.p(FadeIn(lab_a), *[Write(AN[i]) for i in (0, 2, 4, 6, 8)], rt=1.0)
        for src, dst in ((d1[1], AN[1]), (d2[1], AN[3]), (d3[1], AN[5]), (d4[1], AN[7])):
            self.p(TransformFromCopy(src, dst, path_arc=-60 * DEGREES), rt=0.8)
        self.p(Write(R), rt=1.0)
        self.briller(R[1])
        self.dire("Les unités se simplifient (J·T⁻¹ × T = J, et k × T = J) : x est sans dimension, $1{,}9\\times10^{-6}$.", lire=2.4)
        self.vider(garder=(carte,))
        E2 = mx(r"\frac{n_\uparrow - n_\downarrow}{N} = \mathrm{th}\,x \approx x", WHITE, 44)
        R2 = MathTex(r"\frac{n_\uparrow - n_\downarrow}{N} \approx ", r"1{,}9\times10^{-6}", font_size=44)
        R2[1].set_color(RES)
        page = VGroup(E2, R2).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        xg = carte.get_right()[0] + 0.5
        page.move_to([0, 0, 0]).align_to([xg, 0, 0], LEFT).align_to([0, 2.3, 0], UP)
        self.p(Write(E2), rt=1.0)
        self.encadre(E2)
        self.dire("x est minuscule, et pour x petit, th x ≈ x (la courbe de th part de 0 avec une pente 1).", lire=2.0)
        self.p(Write(R2), rt=1.0)
        self.briller(R2[1])
        self.dire("Sur un million de noyaux, à peine 2 de plus dans l'état ↑ que dans l'état ↓ : à 300 K, les populations sont presque égales.", lire=2.6)
        self.dire("Les températures ordinaires sont donc déjà « presque infinies » pour ces spins. Retenez-le pour la partie 8.", lire=2.2)
        self.vider()

    # =================================================================
    #  5. L'inversion de population
    # =================================================================
    def inversion(self):
        self.partie("5 · Inversion de population")
        N = 100
        rng = random.Random(11)
        ordre = list(range(N))
        rng.shuffle(ordre)
        films = []
        for n in range(N + 1):
            e = [True] * N
            for i in ordre[:n]:
                e[i] = False
            films.append(e)
        nd = ValueTracker(0)
        C = np.array([-4.2, 0.2, 0])
        G = GrilleSpins(films[0], 10, C, pas=0.36, h=0.27, sw=3.5)
        G.add_updater(lambda m: m.poser(films[int(round(nd.get_value()))]))
        nU = Nombre(100, num_decimal_places=0, font_size=32, color=UPC)
        nD = Nombre(0, num_decimal_places=0, font_size=32, color=DNC)
        lU = row(mx(r"n_\uparrow =", UPC, 32), nU, buff=0.12)
        lD = row(mx(r"n_\downarrow =", DNC, 32), nD, buff=0.12)
        cpt = VGroup(lU, lD).arrange(RIGHT, buff=0.7).move_to([-4.2, 2.45, 0])
        nU.add_updater(lambda m: m.set_value(N - int(round(nd.get_value()))))
        nD.add_updater(lambda m: m.set_value(int(round(nd.get_value()))))
        rp1 = repere((-1, 1.1, 0.5), (0, 0.8, 0.4), 4.6, 1.45, [3.3, 1.55, 0], r"E/N\mu B", r"S^*/Nk", xnums=[], ynums=[0.4],
                     xticks=[-1, -0.5, 0, 0.5, 1], yticks=[0.4], fs=18)
        rp2 = repere((-1, 1.1, 0.5), (-4, 4, 2), 4.6, 1.6, [3.3, -1.0, 0], r"E/N\mu B", r"kT^*/\mu B", xnums=[-1, 0, 1], ynums=[-4, 4],
                     xticks=[-1, -0.5, 0, 0.5, 1], yticks=[-4, -2, 2, 4], fs=18)
        a1, a2 = rp1[0], rp2[0]
        cS = a1.plot(s_spin, x_range=[-0.9999, 0.9999], color=NB, stroke_width=3)
        eb = 0.2449
        cT = VGroup(a2.plot(lambda e: 1 / pente(e), x_range=[-0.999, -eb], color=WHITE, stroke_width=3),
                    a2.plot(lambda e: 1 / pente(e), x_range=[eb, 0.999], color=WHITE, stroke_width=3))

        def e_cour():
            return (2 * nd.get_value() - N) / N

        def T_aff():
            e = max(-0.999, min(0.999, e_cour()))
            p = pente(e)
            return 4.2 if abs(p) < 1e-6 else max(-4.2, min(4.2, 1 / p))
        P1 = always_redraw(lambda: point_lumineux(NB).move_to(a1.c2p(e_cour(), s_spin(max(-0.9999, min(0.9999, e_cour()))))))
        P2 = always_redraw(lambda: point_lumineux(WHITE).move_to(a2.c2p(e_cour(), T_aff())))
        self.p(FadeIn(G), FadeIn(cpt), FadeIn(rp1), FadeIn(cS), FadeIn(rp2), Create(zero_h(a2, -1, 1.05)), FadeIn(cT), rt=1.2)
        self.p(FadeIn(P1), FadeIn(P2), rt=0.5)
        self.dire("100 spins. Au départ, tous ↑ : énergie minimale, un seul état, entropie nulle, température 0 (on note $0_+$).", lire=2.4)
        self.dire("Fournissons de l'énergie, un spin retourné à la fois.", lire=0.4)
        self.p(nd.animate.set_value(25), rt=5.0, rate_func=linear)
        self.dire("Les ↓ restent minoritaires : l'entropie monte, la pente est positive, T > 0. C'est le cas habituel.", lire=2.2)
        self.p(nd.animate.set_value(50), rt=5.0, rate_func=linear)
        self.dire("50 ↑ et 50 ↓ : entropie maximale, T infinie. Que se passe-t-il si l'on continue ?", lire=2.0)
        self.p(nd.animate.set_value(75), rt=5.0, rate_func=linear)
        self.dire("Les ↓ deviennent majoritaires : c'est l'inversion de population. L'entropie redescend : T < 0.", lire=2.2)
        self.p(nd.animate.set_value(100), rt=5.0, rate_func=linear)
        self.dire("Tous ↓ : énergie maximale, un seul état à nouveau. T vaut « 0 par valeurs négatives », noté $0_-$.", lire=2.2)
        self.dire("$0_+$ et $0_-$ sont deux états opposés (tous ↑, tous ↓). Au contraire, +∞ et −∞ décrivent presque le même état (moitié-moitié).",
                  lire=2.8)
        for m in (nU, nD):
            m.clear_updaters()
        self.vider()

    def populations(self):
        cas = [("T > 0", 0.75), ("T = \\pm\\infty", 0.5), ("T < 0", 0.25)]
        xs = [-4.4, 0.0, 4.4]
        grp = VGroup()
        for (titre, pu), x in zip(cas, xs):
            t = mx(titre, WHITE, 38).move_to([x, 2.3, 0])
            yb, yh = -0.6, 1.0
            lb = Line([x - 1.5, yb, 0], [x - 0.2, yb, 0], color=UPC, stroke_width=4)
            lh = Line([x - 1.5, yh, 0], [x - 0.2, yh, 0], color=DNC, stroke_width=4)
            bb = Rectangle(width=1.6 * pu, height=0.35, stroke_width=0, fill_color=UPC, fill_opacity=0.85).move_to([x, yb, 0], aligned_edge=LEFT)
            bh = Rectangle(width=1.6 * (1 - pu), height=0.35, stroke_width=0, fill_color=DNC, fill_opacity=0.85).move_to([x, yh, 0], aligned_edge=LEFT)
            eb_ = mx(r"-\mu B", UPC, 24).next_to(lb, DOWN, buff=0.1)
            eh_ = mx(r"+\mu B", DNC, 24).next_to(lh, DOWN, buff=0.1)
            grp.add(VGroup(t, lb, lh, eb_, eh_, bb, bh))
        for g in grp:
            self.p(FadeIn(g[0:5]), GrowFromEdge(g[5], LEFT), GrowFromEdge(g[6], LEFT), rt=1.0)
            self.pause(0.8)
        f = mx(r"n(\varepsilon) \propto e^{-\varepsilon/kT}", WHITE, 46).move_to([0, -1.6, 0])
        self.p(Write(f), rt=1.0)
        self.dire("Barres : la population de chaque niveau. Avec T > 0, $e^{-\\varepsilon/kT}$ décroît avec ε : le niveau bas est le plus peuplé.", lire=2.6)
        self.dire("Avec T < 0, −ε/kT croît avec ε : le niveau HAUT est le plus peuplé. C'est pourquoi on parle de populations « inversées ».", lire=2.6)
        self.vider()

    # =================================================================
    #  6. Conditions d'existence
    # =================================================================
    def existence(self):
        self.partie("6 · Pourquoi c'est rare")
        rp1 = repere((-8, 8.6, 4), (0, 13, 4), 5.0, 2.6, [-3.4, 0.4, 0], r"E/\mu B", r"S^*/k", xnums=[-8, 0, 8], ynums=[4, 8, 12],
                     xticks=[-8, -4, 0, 4, 8], yticks=[4, 8, 12], fs=20)
        rp2 = repere((0, 17, 4), (0, 13, 4), 5.0, 2.6, [3.2, 0.4, 0], r"E/\hbar\omega", r"S^*/k", xnums=[0, 8, 16], ynums=[4, 8, 12],
                     xticks=[4, 8, 12, 16], yticks=[4, 8, 12], fs=20)
        a1, a2 = rp1[0], rp2[0]
        t1 = tx("8 spins : 2 niveaux chacun", 22, WHITE).next_to(rp1, UP, buff=0.15)
        t2 = tx("8 oscillateurs : niveaux 0, ħω, 2ħω…", 22, WHITE).next_to(rp2, UP, buff=0.15)
        p1 = VGroup(*[Dot(a1.c2p(2 * n - 8, log(comb(8, n))), radius=0.07, color=NB) for n in range(9)])
        p2 = VGroup(*[Dot(a2.c2p(q, log(comb(q + 7, q))), radius=0.07, color=NB) for q in range(17)])
        self.p(FadeIn(rp1), FadeIn(t1), FadeIn(p1), rt=1.0)
        self.dire("Pourquoi n'observe-t-on presque jamais de température négative ? Il faut que l'entropie redescende.", lire=2.0)
        self.dire("Pour les spins, l'énergie est bornée : chaque spin n'a que 2 niveaux, et tout en haut il ne reste qu'un état.", lire=2.2)
        self.p(FadeIn(rp2), FadeIn(t2), LaggedStart(*[FadeIn(d) for d in p2], lag_ratio=0.08), rt=1.6)
        self.dire("Contre-exemple : des oscillateurs, dont les niveaux montent sans fin. Leur entropie croît toujours avec l'énergie.", lire=2.4)
        self.dire("Toute énergie ajoutée peut se loger sur n'importe quel oscillateur : le nombre d'états ne fait qu'augmenter. Donc T > 0, toujours.",
                  lire=2.8)
        self.dire("Condition : chaque constituant doit avoir un nombre FINI d'états. Interactions ou niveaux dégénérés n'y changent rien (le livre le montre).",
                  lire=2.8)
        self.dire("Or tout objet réel a aussi une énergie cinétique, sans borne supérieure. Comment Purcell et Pound ont-ils fait ? Réponse en partie 8.",
                  lire=2.8)
        self.vider()

    # =================================================================
    #  7. Négatif = plus chaud
    # =================================================================
    def contact(self):
        self.partie("7 · Négatif = plus chaud")
        rng = np.random.default_rng(19)
        A = np.array([False] * 80 + [True] * 20)
        rng.shuffle(A)
        B = np.array([False] * 10 + [True] * 90)
        rng.shuffle(B)
        nfr = 300
        FA, FB = [], []
        for f in range(nfr):
            FA.append(tuple(bool(v) for v in A))
            FB.append(tuple(bool(v) for v in B))
            for _ in range(2):
                i, j = rng.integers(100), rng.integers(100)
                if A[i] != B[j]:
                    A[i], B[j] = B[j], A[i]
            for X in (A, B):
                i, j = rng.integers(100), rng.integers(100)
                X[i], X[j] = X[j], X[i]
        xa = [1 - sum(fa) / 100 for fa in FA]
        xb = [1 - sum(fb) / 100 for fb in FB]
        t = ValueTracker(0)
        CA, CB = np.array([-5.0, 0.55, 0]), np.array([-1.75, 0.55, 0])
        GA = GrilleSpins(FA[0], 10, CA, pas=0.29, h=0.22, sw=3)
        GB = GrilleSpins(FB[0], 10, CB, pas=0.29, h=0.22, sw=3)
        GA.add_updater(lambda m: m.poser(FA[min(int(t.get_value()), nfr - 1)]))
        GB.add_updater(lambda m: m.poser(FB[min(int(t.get_value()), nfr - 1)]))
        mur = DashedLine([-3.375, -1.0, 0], [-3.375, 2.1, 0], color=ABSO, stroke_width=2.5, dash_length=0.1)
        tA = mx(r"\mathcal{A}", WHITE, 34).next_to(GA, UP, buff=0.15)
        tB = mx(r"\mathcal{B}", WHITE, 34).next_to(GB, UP, buff=0.15)

        def inv_T(x):
            x = min(max(x, 0.005), 0.995)
            return 0.5 * log((1 - x) / x)
        nA = Nombre(inv_T(xa[0]), num_decimal_places=2, font_size=28, color=WHITE)
        nB = Nombre(inv_T(xb[0]), num_decimal_places=2, font_size=28, color=WHITE)
        lA = row(mx(r"\mu B/kT_A =", WHITE, 28), nA, buff=0.1).next_to(GA, DOWN, buff=0.25)
        lB = row(mx(r"\mu B/kT_B =", WHITE, 28), nB, buff=0.1).next_to(GB, DOWN, buff=0.25)
        nA.add_updater(lambda m: m.set_value(inv_T(xa[min(int(t.get_value()), nfr - 1)])))
        nB.add_updater(lambda m: m.set_value(inv_T(xb[min(int(t.get_value()), nfr - 1)])))
        rp = repere((0, nfr, 100), (0, 1, 0.5), 4.4, 2.6, [3.8, 0.5, 0], r"t", r"x_\downarrow", xnums=[], ynums=[0.5, 1], xticks=[100, 200, 300],
                    yticks=[0.25, 0.5, 0.75, 1], fs=20)
        ax = rp[0]
        demi = DashedLine(ax.c2p(0, 0.5), ax.c2p(nfr, 0.5), color=GRILLE, stroke_width=1.5, dash_length=0.06)

        def courbe(xx, c):
            def f():
                n = int(t.get_value())
                pts = [ax.c2p(i, xx[i]) for i in range(0, min(n, nfr - 1) + 1, 3)]
                pts.append(ax.c2p(min(t.get_value(), nfr - 1), xx[min(n, nfr - 1)]))
                if len(pts) < 2:
                    pts.append(pts[0])
                return VMobject(stroke_color=c, stroke_width=3).set_points_as_corners(pts)
            return f
        CA_ = always_redraw(courbe(xa, DNC))
        CB_ = always_redraw(courbe(xb, UPC))
        la = mx(r"\mathcal{A}", DNC, 28).next_to(ax.c2p(0, xa[0]), LEFT, buff=0.15)
        lb = mx(r"\mathcal{B}", UPC, 28).next_to(ax.c2p(0, xb[0]), LEFT, buff=0.15)
        self.p(FadeIn(GA), FadeIn(GB), FadeIn(tA), FadeIn(tB), rt=1.0)
        self.dire("Deux cristaux de 100 spins. $\\mathcal{A}$ a 80 spins ↓ : population inversée, T < 0. $\\mathcal{B}$ a 10 spins ↓ : T > 0.", lire=2.6)
        self.p(FadeIn(lA), FadeIn(lB), rt=0.6)
        self.dire("On affiche μB/kT, qui reste fini : −0,69 pour $\\mathcal{A}$ (T négative), +1,10 pour $\\mathcal{B}$.", lire=2.2)
        self.p(Create(mur), FadeIn(rp), Create(demi), FadeIn(la), FadeIn(lb), rt=0.8)
        self.add(CA_, CB_)
        self.dire("Mettons-les en contact : un spin ↓ de l'un et un spin ↑ de l'autre peuvent s'échanger. À droite, la fraction de spins ↓ de chacun.",
                  lire=0.4)
        self.p(t.animate.set_value(120), rt=8.0, rate_func=linear)
        self.dire("L'énergie passe de $\\mathcal{A}$ vers $\\mathcal{B}$ : c'est $\\mathcal{A}$, à température négative, qui cède de l'énergie. Il est le plus chaud.",
                  lire=0.4)
        self.p(t.animate.set_value(nfr - 1), rt=8.0, rate_func=linear)
        self.dire("Équilibre : des fractions de spins ↓ voisines (environ 0,45, aux fluctuations près), donc des températures voisines et positives.", lire=2.6)
        self.dire("En moyenne μB/kT ≈ 0,1, soit T ≈ +10 μB/k : plus élevée que celle de départ de $\\mathcal{B}$, comme on s'y attend.", lire=2.4)
        for m in (nA, nB):
            m.clear_updaters()
        self.vider()
        # lecture sur la courbe d'entropie
        rp = repere((-1, 1.1, 0.5), (0, 0.8, 0.4), 7.0, 3.0, [-1.4, 0.3, 0], r"E/N\mu B", r"S^*/Nk", xnums=[-1, 0, 1], ynums=[0.4],
                    xticks=[-1, -0.5, 0, 0.5, 1], yticks=[0.4], fs=20)
        ax = rp[0]
        cS = ax.plot(s_spin, x_range=[-0.9999, 0.9999], color=NB, stroke_width=3.5)
        eA = ValueTracker(0.6)
        eB = ValueTracker(-0.8)
        PA = always_redraw(lambda: point_lumineux(DNC).move_to(ax.c2p(eA.get_value(), s_spin(eA.get_value()))))
        PB = always_redraw(lambda: point_lumineux(UPC).move_to(ax.c2p(eB.get_value(), s_spin(eB.get_value()))))
        LA = always_redraw(lambda: contour(mx(r"\mathcal{A}", DNC, 32)).next_to(ax.c2p(eA.get_value(), s_spin(eA.get_value())), UR, buff=0.12))
        LB = always_redraw(lambda: contour(mx(r"\mathcal{B}", UPC, 32)).next_to(ax.c2p(eB.get_value(), s_spin(eB.get_value())), UL, buff=0.12))
        self.p(FadeIn(rp), Create(cS), FadeIn(PA), FadeIn(PB), FadeIn(LA), FadeIn(LB), rt=1.0)
        self.dire("Relisons-le sur la courbe d'entropie (la même pour les deux cristaux, de même taille).", lire=1.6)
        self.dire("$\\mathcal{A}$ est sur la pente descendante : en PERDANT de l'énergie, il gagne de l'entropie. $\\mathcal{B}$, en en recevant, aussi.",
                  lire=0.4)
        self.p(eA.animate.set_value(-0.1), eB.animate.set_value(-0.1), rt=6.0)
        self.dire("Les deux entropies montent : l'échange de $\\mathcal{A}$ vers $\\mathcal{B}$ est le seul sens possible. Une pente négative est la plus petite de toutes.",
                  lire=2.8)
        self.dire("Pour la même raison, un corps à T < 0 cède toujours de l'énergie à un corps à T > 0 : il est plus chaud que tout corps à T > 0.", lire=2.6)
        self.vider()

    def ordre_T(self):
        X0, X1, Y = -5.6, 5.6, 0.4
        sc = (X1 - X0) / 10.0           # axe de −1/T, en 10⁻³ K⁻¹, de −5 à +5
        xb = lambda b: (X0 + X1) / 2 + sc * b
        axe = fleche([X0 - 0.2, Y, 0], [X1 + 0.35, Y, 0], GRILLE, 2.5, 0.16)
        lax = mx(r"-\frac{1}{T}", SOFT, 32).next_to(axe.get_end(), DOWN, buff=0.15)
        o = Line([xb(0), Y - 0.1, 0], [xb(0), Y + 0.1, 0], color=GRILLE, stroke_width=2)
        lo = mx("0", SOFT, 24).next_to(o, DOWN, buff=0.1)
        self.p(GrowArrow(axe), FadeIn(lax), FadeIn(o), FadeIn(lo), rt=0.8)
        self.dire("Rangeons les températures du plus froid au plus chaud. Plutôt que T, plaçons −1/T sur un axe : il croît vers le chaud, sans saut.",
                  lire=2.6)
        marques = [(-3.333, r"300\ \mathrm{K}"), (-1.0, r"1\,000\ \mathrm{K}"), (1.0, r"-1\,000\ \mathrm{K}"), (3.333, r"-300\ \mathrm{K}")]
        mk = VGroup()
        for b, s in marques:
            d = Dot([xb(b), Y, 0], radius=0.07, color=WHITE)
            l = mx(s, WHITE, 26).next_to(d, UP, buff=0.18)
            mk.add(VGroup(d, l))
        self.p(LaggedStart(*[FadeIn(m) for m in mk], lag_ratio=0.3), rt=1.6)
        extr = VGroup(mx(r"0_+", UPC, 34).move_to([X0 + 0.1, Y + 0.65, 0]), mx(r"0_-", DNC, 34).move_to([X1 - 0.1, Y + 0.65, 0]),
                      mx(r"+\infty\,|\,-\infty", ABSO, 30).next_to([xb(0), Y, 0], UP, buff=0.5))
        self.p(FadeIn(extr), rt=0.8)
        self.dire("À gauche, $0_+$ (tous ↑) ; au centre, $+\\infty$ et $-\\infty$ se touchent (moitié-moitié) ; à droite, $0_-$ (tous ↓).", lire=2.6)
        ordre = mx(r"0_+ \;<\; T>0 \;<\; +\infty \;\equiv\; -\infty \;<\; T<0 \;<\; 0_-", WHITE, 40).move_to([0, -1.0, 0])
        lord = tx("du plus froid au plus chaud", 20, SOFT).next_to(ordre, UP, buff=0.15)
        self.p(FadeIn(lord), Write(ordre), rt=1.2)
        self.dire("C'est l'ordre (B.14) du livre. « Négatif » ne veut pas dire « froid » : c'est au-delà de l'infini positif.", lire=2.4)
        zone = Rectangle(width=xb(3.333) - xb(-3.333), height=0.5, stroke_color=ABSO, stroke_width=2, fill_color=ABSO, fill_opacity=0.12)
        zone.move_to([xb(0), Y, 0])
        self.p(FadeIn(zone), rt=0.6)
        self.dire("Contact entre +300 K et −300 K : la température finale est entre les deux DANS CET ORDRE. +1 000 K ou −1 000 K, mais jamais 0 K.",
                  lire=2.8)
        self.dire("Le paradoxe vient de l'histoire : la thermodynamique a choisi T. La grandeur naturelle est 1/T, ou mieux −1/T, qui croît avec le chaud.",
                  lire=2.8)
        self.vider()

    # =================================================================
    #  8. Température de spin et expérience
    # =================================================================
    def spins_reseau(self):
        self.partie("8 · Température de spin")
        bS = RoundedRectangle(corner_radius=0.15, width=4.0, height=2.6, stroke_color=WHITE, stroke_width=2).move_to([-3.6, 0.9, 0])
        bR = RoundedRectangle(corner_radius=0.15, width=4.0, height=2.6, stroke_color=WHITE, stroke_width=2).move_to([2.2, 0.9, 0])
        rng = random.Random(2)
        GS = GrilleSpins(etats_aleatoires(24, 10, rng), 6, [-3.6, 0.8, 0], pas=0.5, h=0.32, sw=4)
        tps = ValueTracker(0.0)
        noeuds = [(i, j) for i in range(6) for j in range(4)]
        RN = always_redraw(lambda: VGroup(*[Dot([2.2 + 0.55 * (i - 2.5) + 0.07 * math.sin(7 * tps.get_value() + 1.3 * i + 2.1 * j),
                                                0.8 + 0.5 * (j - 1.5) + 0.07 * math.cos(6 * tps.get_value() + 1.7 * i + 0.9 * j), 0],
                                               radius=0.08, color=SOFT) for (i, j) in noeuds]))
        tS = tx("Spins des noyaux", 22, WHITE).next_to(bS, UP, buff=0.12)
        tR = tx("Réseau (vibrations du cristal)", 22, WHITE).next_to(bR, UP, buff=0.12)
        paroi = DashedLine([-0.7, -0.4, 0], [-0.7, 2.2, 0], color=ABSO, stroke_width=3, dash_length=0.12)
        self.p(Create(bS), Create(bR), FadeIn(GS), FadeIn(RN), FadeIn(tS), FadeIn(tR), rt=1.0)
        self.p(tps.animate.set_value(3.0), rt=3.0, rate_func=linear)
        self.dire("Dans un vrai cristal, les spins côtoient le reste du cristal : ses vibrations, appelées « le réseau », qui ont de l'énergie cinétique.",
                  lire=0.4)
        self.p(tps.animate.set_value(6.0), Create(paroi), rt=3.0, rate_func=linear)
        tt = VGroup(mx(r"\tau_{\text{spins}} \approx 10^{-5}\ \mathrm{s}", WHITE, 32).move_to([-3.6, -0.9, 0]),
                    mx(r"\tau_{\text{spins-réseau}} \approx 2\ \text{à}\ 5\ \mathrm{min}", ABSO, 32).move_to([-0.7, -1.7, 0]))
        self.p(FadeIn(tt), rt=0.8)
        self.dire("Dans LiF, les spins s'équilibrent entre eux en $10^{-5}$ s, mais n'échangent de l'énergie avec le réseau qu'en quelques minutes.",
                  lire=0.4)
        self.p(tps.animate.set_value(9.0), rt=3.0, rate_func=linear)
        self.dire("Pendant ces minutes, tout se passe comme si une paroi presque adiabatique les séparait : chaque partie a sa propre température.",
                  lire=2.6)
        self.dire("Celle du réseau est toujours positive. Celle des spins, la « température de spin », peut être négative. Comment la changer ?", lire=2.4)
        self.vider()

    def radiofrequence(self):
        N = 100
        rng = np.random.default_rng(4)
        S = np.array([False] * 20 + [True] * 80)
        rng.shuffle(S)
        nfr = 200
        F = []
        for f in range(nfr):
            F.append(tuple(bool(v) for v in S))
            fl = rng.random(N) < 0.02
            S[fl] = ~S[fl]
        xd = [1 - sum(fr) / N for fr in F]
        t = ValueTracker(0)
        G = GrilleSpins(F[0], 10, [-4.3, 0.55, 0], pas=0.34, h=0.25, sw=3)
        G.add_updater(lambda m: m.poser(F[min(int(t.get_value()), nfr - 1)]))
        onde = VMobject(stroke_color=ABSO, stroke_width=3)
        onde.set_points_smoothly([[-6.6 + 0.04 * i, 2.45 + 0.15 * math.sin(0.9 * i), 0] for i in range(140)])
        lo = mx(r"\hbar\omega_0 = 2\mu B", ABSO, 30).next_to(onde, RIGHT, buff=0.2)
        rp = repere((0, nfr, 50), (0, 1, 0.5), 4.6, 2.6, [3.5, 0.3, 0], r"t", r"x_\downarrow", xnums=[], ynums=[0.5, 1],
                    xticks=[50, 100, 150, 200], yticks=[0.25, 0.5, 0.75, 1], fs=20)
        ax = rp[0]
        demi = DashedLine(ax.c2p(0, 0.5), ax.c2p(nfr, 0.5), color=ABSO, stroke_width=2, dash_length=0.07)
        ld = contour(mx(r"T = +\infty", ABSO, 26)).next_to(ax.c2p(nfr, 0.5), UP, buff=0.12).shift(LEFT * 0.6)

        def courbe():
            n = min(int(t.get_value()), nfr - 1)
            pts = [ax.c2p(i, xd[i]) for i in range(0, n + 1, 2)] + [ax.c2p(n, xd[n])]
            if len(pts) < 2:
                pts.append(pts[0])
            return VMobject(stroke_color=DNC, stroke_width=3).set_points_as_corners(pts)
        CR = always_redraw(courbe)
        self.p(FadeIn(G), Create(onde), FadeIn(lo), FadeIn(rp), Create(demi), FadeIn(ld), rt=1.0)
        self.add(CR)
        self.dire("Première idée : une onde radio de pulsation $\\omega_0 = 2\\mu B/\\hbar$. Chaque photon a juste l'énergie pour retourner un spin.", lire=2.6)
        self.dire("Elle fait passer des spins de ↑ à ↓ (absorption) et de ↓ à ↑ (émission induite), avec la même probabilité par spin.", lire=0.4)
        self.p(t.animate.set_value(100), rt=7.0, rate_func=linear)
        self.dire("Tant que les ↑ sont plus nombreux, il y a plus d'absorptions : la fraction de ↓ monte… jusqu'à 1/2, où les deux flux s'équilibrent.",
                  lire=0.4)
        self.p(t.animate.set_value(nfr - 1), rt=7.0, rate_func=linear)
        self.dire("La radiofréquence mène à T = +∞, mais jamais au-delà : impossible d'inverser les populations ainsi.", lire=2.2)
        self.vider()

    def niveaux_B(self, Bt, sg, X0=-5.4, nb=(7, 3)):
        """Niveaux d'énergie des spins ↑ et ↓ selon le champ (Bt ≥ 0, sg = ±1 : sens du champ), avec leurs populations."""
        def y_up():
            return -sg.get_value() * (0.15 + 1.25 * Bt.get_value() / 0.6)

        def dessin():
            yu = y_up()
            g = VGroup()
            g.add(Line([X0, yu, 0], [X0 + 2.6, yu, 0], color=UPC, stroke_width=4))
            g.add(Line([X0, -yu, 0], [X0 + 2.6, -yu, 0], color=DNC, stroke_width=4))
            for k in range(nb[0]):
                g.add(Dot([X0 + 0.25 + 0.33 * k, yu + 0.13, 0], radius=0.09, color=UPC))
            for k in range(nb[1]):
                g.add(Dot([X0 + 0.25 + 0.33 * k, -yu + 0.13, 0], radius=0.09, color=DNC))
            g.add(spin(True, [X0 + 3.0, yu, 0], 0.4, 5), spin(False, [X0 + 3.0, -yu, 0], 0.4, 5))
            return g
        return always_redraw(dessin)

    def desaimantation(self):
        Bt = ValueTracker(0.6)
        sg = ValueTracker(1.0)
        X0 = -5.4
        axeE = fleche([X0 - 0.4, -2.0, 0], [X0 - 0.4, 2.2, 0], GRILLE, 2.5, 0.16)
        lE = mx("E", SOFT, 28).next_to(axeE.get_end(), RIGHT, buff=0.1)
        NV = self.niveaux_B(Bt, sg, X0)
        fB = always_redraw(lambda: fleche([X0 + 4.2, 0.2 - 0.9 * sg.get_value() * (0.25 + 0.75 * Bt.get_value() / 0.6), 0],
                                          [X0 + 4.2, 0.2 + 0.9 * sg.get_value() * (0.25 + 0.75 * Bt.get_value() / 0.6), 0], WHITE, 5, 0.2))
        lB = mx(r"\vec B", WHITE, 32).move_to([X0 + 4.75, 1.4, 0])
        nB = Nombre(0.6, num_decimal_places=3, font_size=32, color=WHITE)
        nT = Nombre(300, num_decimal_places=1, font_size=32, color=WHITE)
        lBv = row(mx(r"B =", WHITE, 32), nB, mx(r"\mathrm{T}", UNIT, 30), buff=0.1)
        lTv = row(mx(r"T_{\text{spin}} =", WHITE, 32), nT, mx(r"\mathrm{K}", UNIT, 30), buff=0.1)
        lect = VGroup(lBv, lTv).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([-3.6, -2.05, 0])
        nB.add_updater(lambda m: m.set_value(sg.get_value() * Bt.get_value()))
        nT.add_updater(lambda m: m.set_value(300 * Bt.get_value() / 0.6 * (1 if sg.get_value() > 0 else -1)))
        lect.arrange(RIGHT, buff=0.6).move_to([-3.2, 2.6, 0])
        self.p(GrowArrow(axeE), FadeIn(lE), FadeIn(NV), FadeIn(fB), FadeIn(lB), FadeIn(lect), rt=1.0)
        self.dire("Deuxième idée : changer le champ B. Ici, les populations des deux niveaux (points), très exagérées : 7 spins ↑ pour 3 ↓.", lire=2.4)
        self.dire("Diminuons B lentement (mais en bien moins de quelques minutes) : chaque spin garde son état, seul l'écart 2μB se resserre.", lire=0.4)
        self.p(Bt.animate.set_value(0.01), rt=5.0)
        att = tx("(écart non à l'échelle près de B = 0)", 16, SOFT).move_to([X0 + 1.3, -1.75, 0])
        self.p(FadeIn(att), rt=0.4)
        g1 = mx(r"\frac{\mu B}{kT_{\text{spin}}} = \frac{1}{2}\ln\frac{n_\uparrow}{n_\downarrow}\ \ \text{fixé}\ \Rightarrow\ T_{\text{spin}} \propto B", WHITE, 34)
        g1.move_to([2.6, 1.6, 0])
        ajuster(g1, 7.4)
        self.p(Write(g1), rt=1.2)
        self.dire("$n_\\uparrow$ et $n_\\downarrow$ ne changent pas, donc μB/kT non plus : la température de spin suit B. Le réseau, lui, reste à 300 K.",
                  lire=2.8)
        self.dire("L'entropie (fixée par $n_\\uparrow$, $n_\\downarrow$) ne change pas non plus : c'est une transformation adiabatique réversible.", lire=2.4)
        self.sortir(g1, att, rt=0.5)
        d1 = MathTex(r"T_1 = ", r"300\ \mathrm{K}", font_size=30)
        d2 = MathTex(r"B_1 = ", r"0{,}60\ \mathrm{T}", font_size=30)
        d3 = MathTex(r"B_2 = ", r"0{,}010\ \mathrm{T}", font_size=30)
        carte = carte_donnees([d1, d2, d3])
        carte.move_to([0.9, 0.9, 0])
        E = mx(r"T_2 = T_1\,\frac{B_2}{B_1}", WHITE, 42)
        AN = MathTex(r"T_2 = ", r"300\ \mathrm{K}", r"\times\frac{", r"0{,}010\ \mathrm{T}", r"}{", r"0{,}60\ \mathrm{T}", r"}", font_size=34)
        R = MathTex(r"T_2 = ", r"5{,}0\ \mathrm{K}", font_size=42)
        R[1].set_color(RES)
        page = VGroup(E, AN, R).arrange(DOWN, aligned_edge=LEFT, buff=0.9)
        page.move_to([4.5, 0.55, 0])
        lab_e = tx("Expression littérale", 16, OR).next_to(E, UP, buff=0.2).align_to(E, LEFT)
        lab_a = tx("Application numérique", 16, SOFT).next_to(AN, UP, buff=0.2).align_to(AN, LEFT)
        self.p(FadeIn(carte), rt=0.6)
        self.p(FadeIn(lab_e), Write(E), rt=1.0)
        self.encadre(E)
        self.p(FadeIn(lab_a), *[Write(AN[i]) for i in (0, 2, 4, 6)], rt=0.8)
        for src, dst in ((d1[1], AN[1]), (d3[1], AN[3]), (d2[1], AN[5])):
            self.p(TransformFromCopy(src, dst, path_arc=-60 * DEGREES), rt=0.8)
        self.p(Write(R), rt=0.8)
        self.briller(R[1])
        self.dire("Les teslas se simplifient : les spins passent de 300 K à 5,0 K, sans qu'on touche au réseau. C'est la désaimantation adiabatique.", lire=2.6)
        self.dire("Mais en baissant B, on ne fait que rapprocher T de 0 : jamais T ne change de signe. Il faut une troisième idée.", lire=2.2)
        self.sortir(carte, E, AN, R, lab_e, lab_a, rt=0.6)
        self.etat_B = (Bt, sg, NV, fB, lB, lect, nB, nT, axeE, lE)

    def retournement(self):
        Bt, sg, NV, fB, lB, lect, nB, nT, axeE, lE = self.etat_B
        self.dire("Retournons brutalement le champ : $\\vec B \\to -\\vec B$, si vite que les spins n'ont pas le temps de bouger.", lire=0.4)
        self.p(sg.animate.set_value(-1.0), rt=1.2, rate_func=rush_into)
        self.dire("Les spins ↑ sont maintenant opposés au champ : leur niveau est devenu le plus haut. Et ils sont majoritaires !", lire=2.4)
        self.designer(lect[1], rt=0.8)
        self.dire("Les populations sont inversées : la température de spin vaut −5,0 K.", lire=1.8)
        self.dire("On remonte alors lentement le champ, dans son nouveau sens, jusqu'à 0,60 T : T reste proportionnelle à B.", lire=0.4)
        self.p(Bt.animate.set_value(0.6), rt=5.0)
        self.dire("Résultat : −300 K. C'est l'expérience de Purcell et Pound (1950-1951), dans LiF.", lire=2.0)
        for m in (nB, nT):
            m.clear_updaters()
        self.vider()
        self.dire("Pourquoi d'abord baisser le champ ? Pour que le retournement soit plus rapide que la rotation propre (précession) des moments.", lire=2.6)
        d1 = MathTex(r"\mu_N = ", r"5{,}05\times10^{-27}\ \mathrm{J\cdot T^{-1}}", font_size=30)
        d2 = MathTex(r"B = ", r"0{,}010\ \mathrm{T}", font_size=30)
        d3 = MathTex(r"\hbar = ", r"1{,}055\times10^{-34}\ \mathrm{J\cdot s}", font_size=30)
        carte = carte_donnees([d1, d2, d3])
        carte.to_edge(LEFT, buff=0.6).set_y(1.0)
        self.p(FadeIn(carte), rt=0.6)
        E = mx(r"\omega_L = \frac{\mu_N B}{\hbar}", WHITE, 44)
        AN = MathTex(r"\omega_L = \frac{", r"5{,}05\times10^{-27}\ \mathrm{J\cdot T^{-1}}", r"\times", r"0{,}010\ \mathrm{T}", r"}{",
                     r"1{,}055\times10^{-34}\ \mathrm{J\cdot s}", r"}", font_size=32)
        R = MathTex(r"\omega_L = ", r"4{,}8\times10^{5}\ \mathrm{rad\cdot s^{-1}}", font_size=42)
        R[1].set_color(RES)
        page = VGroup(E, AN, R).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        xg = carte.get_right()[0] + 0.5
        ajuster(page, 6.7 - xg, 4.6)
        page.move_to([0, 0, 0]).align_to([xg, 0, 0], LEFT).align_to([0, 2.5, 0], UP)
        lab_e = tx("Expression littérale", 16, OR).next_to(E, UP, buff=0.2).align_to(E, LEFT)
        lab_a = tx("Application numérique", 16, SOFT).next_to(AN, UP, buff=0.2).align_to(AN, LEFT)
        self.p(FadeIn(lab_e), Write(E), rt=1.0)
        self.encadre(E)
        self.dire("La pulsation de Larmor d'un moment nucléaire typique ($\\mu_N$ : magnéton nucléaire, ħ : constante de Planck réduite).", lire=2.2)
        self.p(FadeIn(lab_a), *[Write(AN[i]) for i in (0, 2, 4, 6)], rt=0.8)
        for src, dst in ((d1[1], AN[1]), (d2[1], AN[3]), (d3[1], AN[5])):
            self.p(TransformFromCopy(src, dst, path_arc=-60 * DEGREES), rt=0.8)
        self.p(Write(R), rt=0.8)
        self.briller(R[1])
        self.dire("J·T⁻¹ × T / (J·s) = s⁻¹. Un tour prend 2π/ω ≈ $1{,}3\\times10^{-5}$ s : il faut retourner le champ en moins de $10^{-5}$ s.", lire=2.8)
        self.dire("À 0,60 T, ce serait 60 fois plus court, alors qu'un champ intense est justement long à inverser. D'où le détour par 0,010 T.", lire=2.6)
        self.vider()

    def relaxation(self):
        tau = 5.0
        rp = repere((0, 25, 5), (-4, 4, 2), 7.0, 3.2, [-1.2, 0.4, 0], r"t\ (\mathrm{min})", r"-1/T_{\text{spin}}\ (10^{-3}\,\mathrm{K^{-1}})",
                    xnums=[5, 10, 15, 20, 25], ynums=[-4, 0, 4], xticks=[5, 10, 15, 20, 25], yticks=[-4, -2, 2, 4], fs=20)
        ax = rp[0]
        f = lambda t: -3.333 + 6.667 * math.exp(-t / tau)
        tr = ValueTracker(0.0)
        ts = np.linspace(0, 25, 251)

        def courbe():
            v = tr.get_value()
            pts = [ax.c2p(x, f(x)) for x in ts if x <= v] + [ax.c2p(v, f(v))]
            if len(pts) < 2:
                pts.append(pts[0])
            return VMobject(stroke_color=WHITE, stroke_width=3.5).set_points_as_corners(pts)
        C = always_redraw(courbe)
        P = always_redraw(lambda: point_lumineux().move_to(ax.c2p(tr.get_value(), f(tr.get_value()))))
        z = zero_h(ax, 0, 25)
        reseau_l = DashedLine(ax.c2p(0, -3.333), ax.c2p(25, -3.333), color=GRILLE, stroke_width=1.5, dash_length=0.06)
        lres = mx(r"\text{réseau : } 300\ \mathrm{K}", SOFT, 24).next_to(ax.c2p(25, -3.333), RIGHT, buff=0.15)
        self.p(FadeIn(rp), Create(z), Create(reseau_l), FadeIn(lres), FadeIn(P), rt=1.0)
        self.add(C)
        l0 = mx(r"-300\ \mathrm{K}", WHITE, 26).next_to(ax.c2p(0, 3.333), RIGHT, buff=0.2)
        self.p(FadeIn(l0), rt=0.5)
        self.dire("Les spins à −300 K ne le restent pas : en quelques minutes, ils cèdent leur énergie au réseau (qui s'échauffe un peu).", lire=0.4)
        tz = tau * math.log(2)
        self.p(tr.animate.set_value(tz), rt=5.0, rate_func=linear)
        linf = contour(mx(r"\pm\infty", ABSO, 28)).next_to(ax.c2p(tz, 0), UR, buff=0.1)
        self.p(FadeIn(linf), rt=0.4)
        self.dire("−1/T passe continûment par 0 : la température de spin saute de −∞ à +∞ sans que rien de brutal ne se produise.", lire=0.4)
        self.p(tr.animate.set_value(25), rt=8.0, rate_func=linear)
        self.dire("Puis elle rejoint celle du réseau, +300 K. Le corps à T < 0 a bien joué le rôle du plus chaud.", lire=2.2)
        self.dire("Abragam et Proctor (1958) ont vérifié que cette température de spin est une vraie température, mesurable par résonance magnétique.",
                  lire=2.6)
        self.vider()

    # =================================================================
    #  9. Retour
    # =================================================================
    def retour(self):
        self.partie("9 · Retour au cristal")
        rng = random.Random(9)
        nx, ny = 12, 6
        etat0 = etats_aleatoires(nx * ny, 18, rng)
        film = film_paires(etat0, 200, rng)
        C = np.array([-2.0, 0.3, 0])
        G = GrilleSpins(etat0, nx, C, pas=0.46, h=0.32, sw=4)
        cristal = RoundedRectangle(corner_radius=0.15, width=nx * 0.46 + 0.3, height=ny * 0.46 + 0.3, stroke_color=SOFT,
                                   stroke_width=2).move_to(C)
        fB = fleche([-5.9, 1.3, 0], [-5.9, -0.7, 0], WHITE, 6, 0.22)
        lB = mx(r"\vec B", WHITE, 38).next_to(fB, LEFT, buff=0.12)
        trk = ValueTracker(0)
        G.add_updater(lambda m: m.poser(film[min(int(trk.get_value()), len(film) - 1)]))
        t = VGroup(mx(r"T_{\text{spins}} = -300\ \mathrm{K}", WHITE, 42), tx("plus chaud que tout corps à T > 0", 22, ABSO)).arrange(DOWN, buff=0.25)
        ajuster(t, 4.8)
        t.move_to([3.95, 0.4, 0])
        self.p(FadeIn(cristal), FadeIn(G), GrowArrow(fB), FadeIn(lB), rt=1.0)
        self.dire("Retour au cristal de LiF, après le retournement du champ : les spins sont majoritairement opposés au champ.", lire=0.4)
        self.p(trk.animate.set_value(100), FadeIn(t), rt=6.0, rate_func=linear)
        self.dire("Aucune magie : une énergie bornée, une entropie qui redescend, et une pente ∂S/∂E négative.", lire=0.4)
        self.p(trk.animate.set_value(200), rt=6.0, rate_func=linear)
        self.vider()
