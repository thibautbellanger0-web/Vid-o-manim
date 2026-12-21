# =====================================================================
#  PRÉPA – Physique statistique : marche au hasard et mouvement brownien.
#  (Diu et al., Éléments de physique statistique, complément I.D.)
#  Vidéo autonome sous-titrée, sans son (charte 3B1B v2, style-3b1b.md), en 6 parties :
#  1. Le phénomène : grain au microscope et pointages ; loupe sur les chocs moléculaires (Brown 1827, Einstein 1905).
#  2. Marche à 1D : marcheur et pile ou face, chemins dans le plan (N, s), dénombrement → loi binomiale, moyenne et Δs,
#     300 marcheurs (éventail, histogramme, enveloppe ±√N), pièce truquée (dérive en N).
#  3. Pas variables : histogrammes de la somme de N pas → gaussienne (limite centrale).
#  4. Chemins : théorème de réflexion construit à l'écran ; premier passage f(N, s), Σ f = 1, moyenne infinie.
#  5. 3D (perspective dessinée à plat, traits et points) : trajectoire isotrope, dΩ/4π, projection sur Ox ;
#     directions uniformes sur la sphère et leurs projections (x² moyen = ℓ²/3) ; carré d'une somme en tableau N × N
#     (termes croisés nuls en moyenne) ; ⟨X²⟩ = 2Dt, D = ℓ²/6τ ; nuage qui s'étale, loi de Fick.
#  6. Perrin : pointages de 3 grains (16 divisions = 50 µm), 500 déplacements et anneaux, rapport 0,886 ;
#     D = k_BT/(6πηa) et ΔX en 30 s (expression littérale, AN, résultat) ; N_A ; retour au grain ; à retenir.
#  Couleurs d'accent : chemins et positions (bleu), probabilités et comptages (rose), chemin réfléchi et termes négatifs (orange).
#  Grain : couleur réelle (ocre). Jaune : mises en évidence ; vert : résultats ; or : expressions encadrées. Une seule classe Scene.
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
#  Marche au hasard et mouvement brownien (Diu, complément I.D)
# =====================================================================
from math import comb

GRAIN = "#C08A4A"   # grain de gomme-gutte (couleur réelle, objet dessiné)


def lisser(a, n=9):
    """Moyenne glissante (trajectoires sans à-coups à l'écran)."""
    k = np.ones(n) / n
    if a.ndim == 1:
        return np.convolve(np.pad(a, (n // 2, n // 2), mode="edge"), k, mode="valid")
    return np.stack([lisser(a[:, i], n) for i in range(a.shape[1])], axis=1)


def interp(P, u):
    """Position interpolée dans un tableau de positions P (indice réel u)."""
    u = max(0.0, min(u, len(P) - 1.0001))
    i = int(u)
    f = u - i
    return P[i] * (1 - f) + P[i + 1] * f


def polyligne(pts, c=KC, sw=3, op=1.0):
    m = VMobject(stroke_color=c, stroke_width=sw, stroke_opacity=op)
    m.set_points_as_corners([np.array(p, dtype=float) for p in pts])
    return m


class Brownien(Base, Scene):
    TITRE = "Prépa · Physique statistique · Mouvement brownien"

    def construct(self):
        self.demarrer()
        self.phenomene()
        self.marche_1d()
        self.denombrer()
        self.foule()
        self.limite_centrale()
        self.reflexion()
        self.premier_passage()
        self.marche_3d()
        self.isotropie()
        self.carre_somme()
        self.diffusion()
        self.perrin()
        self.calculs_perrin()
        self.retour()
        self.partie("À retenir")
        self.retenir_pages(
            [
                [
                    (r"\mathcal{P}(N,s)=C_N^{\frac{N+s}{2}}\,P_+^{\frac{N+s}{2}}P_-^{\frac{N-s}{2}}", "marche à 1D, pas constants : loi binomiale", NB),
                    (r"\overline{s}=N(P_+-P_-)", "dérive : proportionnelle à N", KC),
                    (r"\Delta s=\sqrt{4NP_+P_-}", "dispersion : proportionnelle à $\\sqrt{N}$", KC),
                    (r"W_N(X)\ \text{gaussienne}", "limite centrale : seuls la moyenne et l'écart d'un pas comptent", NB),
                    (r"\text{réflexion}", "chemins de A à B qui touchent Δ = chemins de A' à B", EN),
                ],
                [
                    (r"\overline{x^2}=\overline{\ell^2}/3", "isotropie : les 3 axes se partagent $\\overline{\\ell^2}$", KC),
                    (r"\overline{X_N^2}=N\,\overline{\ell^2}/3", "les termes croisés s'annulent (pas indépendants)", KC),
                    (r"\overline{X^2}=2Dt,\quad D=\frac{\overline{\ell^2}}{6\tau}", "mouvement brownien : diffusion en $\\sqrt{t}$", KC),
                    (r"D=\frac{k_BT}{6\pi\eta a}", "Stokes-Einstein : mesurer D donne k, donc $N_A$", WHITE),
                    (r"N_A\approx 6\times10^{23}", "Perrin, 1908 : le mouvement moléculaire rendu visible", RES),
                ],
            ],
            "Le mouvement brownien est la marche au hasard du grain, sous les chocs des molécules.",
        )

    # =================================================================
    #  1. Le phénomène
    # =================================================================
    def champ_microscope(self, C, R=2.25):
        champ = Circle(radius=R, stroke_color=SOFT, stroke_width=3).move_to(C).set_fill("#1A1D24", opacity=1)
        lignes = VGroup()
        for q in range(-4, 5):
            d = q * R / 4.5
            h = math.sqrt(max(R * R - d * d, 0))
            lignes.add(Line(C + np.array([d, -h, 0]), C + np.array([d, h, 0]), color=GRILLE, stroke_width=1, stroke_opacity=0.4))
            lignes.add(Line(C + np.array([-h, d, 0]), C + np.array([h, d, 0]), color=GRILLE, stroke_width=1, stroke_opacity=0.4))
        return VGroup(champ, lignes)

    def trajet_grain(self, graine, n=3000, ampl=1.45):
        rng = np.random.default_rng(graine)
        P = np.cumsum(rng.normal(0, 1, (n, 2)), axis=0)
        P = lisser(P, 25)
        P -= P[0]
        P *= ampl / np.max(np.abs(P))
        return np.hstack([P, np.zeros((n, 1))])

    def phenomene(self):
        self.partie("1 · Le phénomène")
        C = np.array([-3.4, 0.15, 0.0])
        M = self.champ_microscope(C)
        P = self.trajet_grain(2)
        u = ValueTracker(0.0)
        grain = always_redraw(lambda: Circle(radius=0.13, stroke_width=0).set_fill(GRAIN, 1).move_to(C + interp(P, u.get_value())))
        self.p(FadeIn(M), FadeIn(grain), rt=1.0)
        self.dire("1827 : au microscope, le botaniste Robert Brown observe des grains de pollen dans l'eau. Ils bougent sans arrêt, en tous sens.", lire=0.6)
        self.p(u.animate.set_value(600), rt=6.0, rate_func=linear)
        pas_p = 150

        def pointages():
            n = int(u.get_value() // pas_p)
            pts = [C + P[k * pas_p] for k in range(n + 1)]
            g = VGroup()
            if len(pts) >= 2:
                g.add(polyligne(pts, WHITE, 2, 0.8))
            g.add(*[Dot(p, radius=0.045, color=WHITE) for p in pts])
            return g
        PT = always_redraw(pointages)
        self.add(PT)
        self.dire("Notons la position du grain à intervalles réguliers et relions les points : une ligne brisée, sans direction privilégiée.", lire=0.4)
        self.p(u.animate.set_value(2400), rt=10.0, rate_func=linear)
        self.dire("Le mouvement ne s'arrête jamais et ne dépend pas de la nature du grain. Il resta inexpliqué pendant près de 80 ans.", lire=2.4)
        # la loupe : zoom sur le grain
        G0 = C + interp(P, u.get_value())
        loupe = Circle(radius=0.32, color=ABSO, stroke_width=2.5).move_to(G0)
        self.p(Create(loupe), rt=0.6)
        Bx = np.array([3.6, 0.25, 0.0])
        cadre = Rectangle(width=5.4, height=4.4, color=ABSO, stroke_width=2.5).move_to(Bx)
        self.p(ReplacementTransform(loupe.copy(), cadre), rt=1.4)
        # simulation des molécules (précalculée, rejouée par interpolation)
        rng = np.random.default_rng(5)
        nm, nf, dt = 70, 900, 1 / 60
        demi = np.array([2.55, 2.05])
        pos = rng.uniform(-1, 1, (nm, 2)) * demi
        vit = rng.normal(0, 1.6, (nm, 2))
        g, vg, Rg, rap = np.zeros(2), np.zeros(2), 0.6, 0.05
        ok = np.linalg.norm(pos - g, axis=1) > Rg + 0.1
        pos = pos[ok]
        vit = vit[ok]
        nm = len(pos)
        PM, PG = np.zeros((nf, nm, 2)), np.zeros((nf, 2))
        for f in range(nf):
            pos += vit * dt
            g += vg * dt
            vg *= 0.995
            for ax_ in (0, 1):
                hors = np.abs(pos[:, ax_]) > demi[ax_]
                vit[hors, ax_] *= -1
                pos[hors, ax_] = np.clip(pos[hors, ax_], -demi[ax_], demi[ax_])
                if abs(g[ax_]) > demi[ax_] - Rg - 0.4:
                    vg[ax_] = -abs(vg[ax_]) * np.sign(g[ax_])
            d = pos - g
            r = np.linalg.norm(d, axis=1)
            for i in np.where(r < Rg)[0]:
                n_ = d[i] / max(r[i], 1e-6)
                vr = np.dot(vit[i] - vg, n_)
                if vr < 0:
                    vit[i] -= 2 * vr * n_
                    vg += 2 * rap * vr * n_
                pos[i] = g + n_ * Rg
            PM[f], PG[f] = pos, g
        k = ValueTracker(0.0)

        def scene_micro():
            kk = k.get_value()
            i = min(int(kk), nf - 2)
            f = kk - i
            pm = PM[i] * (1 - f) + PM[i + 1] * f
            pg = PG[i] * (1 - f) + PG[i + 1] * f
            gr = VGroup(Circle(radius=Rg, stroke_width=0).set_fill(GRAIN, 1).move_to(Bx + np.array([pg[0], pg[1], 0])))
            gr.add(*[Dot(Bx + np.array([p[0], p[1], 0]), radius=0.045, color=KC) for p in pm])
            return gr
        SM = always_redraw(scene_micro)
        self.p(FadeIn(SM), rt=0.8)
        self.dire("1905 : Einstein propose une explication. Le grain est frappé sans cesse par les molécules du liquide, invisibles au microscope.", lire=0.4)
        self.p(k.animate.set_value(420), rt=7.0, rate_func=linear)
        self.dire("Les chocs arrivent au hasard, de tous côtés : chacun donne au grain un petit déplacement dans une direction aléatoire.", lire=0.4)
        self.p(k.animate.set_value(880), rt=7.6, rate_func=linear)
        self.dire("Le mouvement du grain est donc une suite de pas indépendants et aléatoires : une « marche au hasard ». Perrin le vérifiera en 1908.", lire=2.6)
        self.dire("Enjeu de l'époque : une preuve que les atomes et les molécules existent vraiment. Commençons par le modèle le plus simple.", lire=2.4)
        self.vider()

    # =================================================================
    #  2. Marche au hasard à une dimension
    # =================================================================
    def marche_1d(self):
        self.partie("2 · Marche au hasard à 1D")
        ya, ech = 2.1, 0.5
        axe = fleche([-6.3, ya, 0], [6.3, ya, 0], GRILLE, 2.5, 0.16)
        tk = VGroup(*[Line([s * ech, ya - 0.07, 0], [s * ech, ya + 0.07, 0], color=GRILLE, stroke_width=2) for s in range(-12, 13)])
        l0 = mx("D", WHITE, 26).next_to([0, ya, 0], DOWN, buff=0.15)
        ls = mx(r"x", SOFT, 26).next_to(axe.get_end(), DOWN, buff=0.12)
        acc = BraceBetweenPoints([0, ya + 0.12, 0], [ech, ya + 0.12, 0], direction=UP, color=SOFT)
        lacc = mx(r"\ell", SOFT, 26).next_to(acc, UP, buff=0.05)
        self.p(GrowArrow(axe), FadeIn(tk), FadeIn(l0), FadeIn(ls), rt=0.8)
        self.p(FadeIn(acc), FadeIn(lacc), rt=0.5)
        self.dire("Un marcheur sur une droite part de D. À chaque pas, il avance ou recule d'une longueur ℓ, selon une pièce lancée : pile ou face.", lire=2.6)
        self.p(FadeOut(acc), FadeOut(lacc), rt=0.3)
        rp = repere((0, 24, 4), (-8, 8, 2), 9.6, 3.0, [-0.6, -0.5, 0], r"N", r"s", xnums=[4, 8, 12, 16, 20, 24], ynums=[-8, 0, 8],
                    xticks=list(range(4, 25, 4)), yticks=[-8, -4, 0, 4, 8], fs=18)
        ax = rp[0]
        # repère « s » centré : on décale l'axe des abscisses à s = 0
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(24, 0), color=GRILLE, stroke_width=1.5, dash_length=0.06)
        rng = np.random.default_rng(4)
        pas = [1 if v > 0.5 else -1 for v in rng.random(24)]
        s_ = [0]
        for p_ in pas:
            s_.append(s_[-1] + p_)
        n_aff = ValueTracker(0.0)
        marcheur = always_redraw(lambda: Dot([interp(np.array([[v * ech, ya, 0] for v in s_]), n_aff.get_value())[0], ya, 0], radius=0.11, color=KC))

        def chemin():
            u = n_aff.get_value()
            n = int(u)
            pts = [ax.c2p(i, s_[i]) for i in range(n + 1)]
            if n < len(s_) - 1:
                f = u - n
                pts.append(ax.c2p(n + f, s_[n] * (1 - f) + s_[n + 1] * f))
            if len(pts) < 2:
                pts.append(pts[0])
            return polyligne(pts, KC, 3.5)
        CH = always_redraw(chemin)
        self.p(FadeIn(marcheur), rt=0.4)
        self.dire("Les pas sont indépendants : le marcheur n'a aucune mémoire de ses pas précédents (on dit que le processus est markovien).", lire=2.4)
        for q in range(4):
            signe = tx("+" if pas[q] > 0 else "−", 30, WHITE, bold=True).move_to([interp(np.array([[v * ech, ya, 0] for v in s_]), q)[0], ya + 0.55, 0])
            self.p(FadeIn(signe, scale=0.6), rt=0.3)
            self.p(n_aff.animate.set_value(q + 1), FadeOut(signe), rt=0.6)
        self.p(FadeIn(rp), FadeIn(zero), rt=0.8)
        self.add(CH)
        self.dire("Dessinons sa position s (en unités de ℓ) en fonction du nombre N de pas : chaque trajet devient une ligne brisée, un « chemin ».", lire=0.4)
        self.p(n_aff.animate.set_value(24), rt=10.0, rate_func=linear)
        self.dire("À chaque trajet correspond un chemin, et un seul. Compter des trajets, c'est compter des chemins dans ce plan.", lire=2.2)
        self.vider()

    def denombrer(self):
        rp = repere((0, 8, 1), (-4, 4, 1), 5.4, 3.0, [-3.5, 0.3, 0], r"N", r"s", xnums=[2, 4, 6, 8], ynums=[-4, 0, 4],
                    xticks=list(range(1, 9)), yticks=list(range(-4, 5)), fs=18)
        ax = rp[0]
        noeuds = VGroup(*[Dot(ax.c2p(n, s), radius=0.025, color=GRILLE) for n in range(9) for s in range(-n, n + 1, 2)])
        self.p(FadeIn(rp), FadeIn(noeuds), rt=0.8)
        chemins = [[1, 1, 1, 1, 1, -1, -1, -1], [1, -1, 1, 1, -1, 1, 1, -1], [-1, -1, 1, 1, 1, 1, 1, -1]]
        cols = [KC, NB, EN]
        traces = VGroup()
        for ch, c in zip(chemins, cols):
            s_ = [0]
            for p_ in ch:
                s_.append(s_[-1] + p_)
            traces.add(polyligne([ax.c2p(i, s_[i]) for i in range(9)], c, 3.5))
        cible = Circle(radius=0.12, color=ABSO, stroke_width=3).move_to(ax.c2p(8, 2))
        self.p(LaggedStart(*[Create(t) for t in traces], lag_ratio=0.5), rt=2.4)
        self.p(Create(cible), rt=0.5)
        self.dire("Trois trajets différents mènent en N = 8 pas au même point s = 2 : ils ont tous 5 pas « + » et 3 pas « − », dans un ordre différent.", lire=2.8)
        f1 = mx(r"s = n_+ - n_- = 2n_+ - N", WHITE, 38)
        f2 = mx(r"n_+ = \frac{N+s}{2}", WHITE, 38)
        f3 = mx(r"\text{nombre de chemins} = C_N^{\,n_+}", NB, 38)
        f4 = mx(r"\mathcal{P}(N,s) = C_N^{\frac{N+s}{2}}\;P_+^{\frac{N+s}{2}}\;P_-^{\frac{N-s}{2}}", NB, 40)
        col = VGroup(f1, f2, f3, f4).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        ajuster(col, 6.0)
        col.move_to([0, 0, 0]).align_to([0.6, 0, 0], LEFT).set_y(0.3)
        self.p(Write(f1), rt=0.8)
        self.p(Write(f2), rt=0.8)
        self.dire("Arriver en s après N pas impose le nombre de pas « + » : $n_+ = (N+s)/2$ (N et s doivent avoir la même parité).", lire=2.4)
        self.p(Write(f3), rt=0.8)
        self.dire("Les chemins ne diffèrent que par la place des $n_+$ pas « + » parmi les N : il y en a $C_N^{n_+}$ (ici $C_8^5 = 56$).", lire=2.4)
        self.p(Write(f4), rt=1.0)
        self.encadre(f4)
        self.dire("Chaque chemin a la probabilité $P_+^{n_+}P_-^{n_-}$ (pas indépendants : on multiplie). C'est la loi binomiale, celle du jeu de pile ou face.",
                  lire=2.8)
        self.vider()
        g1 = mx(r"\overline{s} = N\,(P_+ - P_-)", KC, 50)
        g2 = mx(r"\Delta s = \sqrt{\overline{s^2}-\overline{s}^{\,2}} = \sqrt{4N\,P_+P_-}", KC, 50)
        g3 = mx(r"P_+ = P_- = \tfrac{1}{2}\ :\quad \overline{s} = 0,\qquad \Delta s = \sqrt{N}", WHITE, 46)
        VGroup(g1, g2, g3).arrange(DOWN, buff=0.7).move_to([0, 0.6, 0])
        self.p(Write(g1), rt=1.0)
        self.dire("La moyenne de s : chaque pas apporte en moyenne $P_+ - P_-$, et les moyennes s'ajoutent.", lire=2.0)
        self.p(Write(g2), rt=1.2)
        self.dire("L'écart quadratique moyen Δs mesure la dispersion autour de cette moyenne (moments de la loi binomiale, appendice I du livre).", lire=2.4)
        self.p(Write(g3), rt=1.0)
        self.encadre(g3)
        self.dire("Pièce équilibrée : en moyenne, le marcheur reste au départ… mais il s'en écarte typiquement de $\\sqrt{N}$ pas. Voyons-le sur une foule.",
                  lire=2.6)
        self.vider()

    def foule(self):
        Nmax, nw = 40, 300
        rp = repere((0, Nmax, 10), (-20, 30, 10), 8.6, 4.4, [-1.8, 0.45, 0], r"N", r"s", xnums=[10, 20, 30, 40], ynums=[-20, -10, 0, 10, 20, 30],
                    xticks=[10, 20, 30, 40], yticks=[-20, -10, 0, 10, 20, 30], fs=18)
        ax = rp[0]
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(Nmax, 0), color=GRILLE, stroke_width=1.2, dash_length=0.06)
        self.p(FadeIn(rp), FadeIn(zero), rt=0.6)

        def faisceau(pplus, graine):
            rng = np.random.default_rng(graine)
            S = np.cumsum(np.where(rng.random((nw, Nmax)) < pplus, 1, -1), axis=1)
            S = np.hstack([np.zeros((nw, 1)), S])
            ch = VGroup(*[polyligne([ax.c2p(i, S[w, i]) for i in range(Nmax + 1)], KC, 1.2, 0.18) for w in range(nw)])
            return ch, S[:, -1]
        ch, fin = faisceau(0.5, 8)
        self.dire("300 marcheurs partent ensemble de l'origine, avec une pièce équilibrée. Leurs chemins forment un éventail.", lire=0.4)
        self.p(Create(ch, lag_ratio=0), rt=5.0, rate_func=linear)

        def histo(fin, pplus):
            X0 = ax.c2p(Nmax, 0)[0] + 0.35
            g = VGroup()
            unit = ax.c2p(0, 2)[1] - ax.c2p(0, 0)[1]
            for s in range(-20, 31, 2):
                n = int(np.sum(fin == s))
                if n == 0:
                    continue
                g.add(Rectangle(width=n * 0.035, height=unit * 0.85, stroke_width=0, fill_color=NB, fill_opacity=0.85)
                      .move_to([X0, ax.c2p(0, s)[1], 0], aligned_edge=LEFT))
            th = VMobject(stroke_color=WHITE, stroke_width=2.5)
            pts = []
            for s in range(-20, 31, 2):
                npl = (Nmax + s) // 2
                pr = comb(Nmax, npl) * pplus ** npl * (1 - pplus) ** (Nmax - npl)
                pts.append([X0 + pr * nw * 0.035, ax.c2p(0, s)[1], 0])
            th.set_points_smoothly(pts)
            return g, th
        H, TH = histo(fin, 0.5)
        self.p(LaggedStart(*[GrowFromEdge(b, LEFT) for b in H], lag_ratio=0.03), rt=1.4)
        self.p(Create(TH), rt=1.0)
        self.dire("Après 40 pas, l'histogramme des arrivées (en rose) suit la loi binomiale prévue (en blanc), symétrique autour de 0.", lire=2.4)
        env = VGroup(*[ax.plot(lambda n, sg=sg: sg * math.sqrt(n), x_range=[0.01, Nmax], color=ABSO, stroke_width=3) for sg in (1, -1)])
        lenv = contour(mx(r"\pm\sqrt{N}", ABSO, 32)).next_to(ax.c2p(Nmax * 0.75, math.sqrt(Nmax * 0.75)), UP, buff=0.25)
        self.p(Create(env), FadeIn(lenv), rt=1.2)
        self.dire("La largeur de l'éventail croît comme $\\sqrt{N}$, pas comme N : pour s'éloigner 10 fois plus, il faut 100 fois plus de pas.", lire=2.6)
        ch2, fin2 = faisceau(0.7, 9)
        H2, TH2 = histo(fin2, 0.7)
        drift = ax.plot(lambda n: 0.4 * n, x_range=[0, Nmax], color=WHITE, stroke_width=3)
        env2 = VGroup(*[ax.plot(lambda n, sg=sg: 0.4 * n + sg * math.sqrt(4 * n * 0.21), x_range=[0.01, Nmax], color=ABSO, stroke_width=3)
                        for sg in (1, -1)])
        self.p(FadeOut(ch), FadeOut(H), FadeOut(TH), FadeOut(env), FadeOut(lenv), rt=0.6)
        self.p(Create(ch2, lag_ratio=0), rt=4.0, rate_func=linear)
        self.p(Create(drift), Create(env2), FadeIn(H2), rt=1.2)
        self.dire("Pièce truquée ($P_+ = 0{,}7$) : la moyenne dérive comme N (en blanc), la dispersion croît toujours comme $\\sqrt{N}$ : la dérive finit par dominer.",
                  lire=2.8)
        self.vider()

    # =================================================================
    #  3. Pas de longueur variable : la limite centrale
    # =================================================================
    def limite_centrale(self):
        self.partie("3 · Pas de longueur variable")
        self.dire("Dans un liquide, les pas du grain n'ont pas tous la même longueur. Prenons des pas x tirés uniformément entre −1 et 1.", lire=2.4)
        rp = repere((-6, 6, 2), (0, 0.6, 0.2), 9.0, 3.6, [-1.3, 0.2, 0], r"X", r"W_N(X)", xnums=[-6, -4, -2, 0, 2, 4, 6], ynums=[0.2, 0.4, 0.6],
                    xticks=list(range(-6, 7, 2)), yticks=[0.2, 0.4, 0.6], fs=18)
        ax = rp[0]
        self.p(FadeIn(rp), rt=0.6)
        rng = np.random.default_rng(12)
        larg = 0.4
        bords = np.arange(-6, 6 + 1e-9, larg)

        def histo(N):
            X = rng.uniform(-1, 1, (60000, N)).sum(axis=1)
            h, _ = np.histogram(X, bins=bords)
            dens = h / (len(X) * larg)
            g = VGroup()
            for b, v in enumerate(dens):
                x0_ = ax.c2p(bords[b], 0)
                x1_ = ax.c2p(bords[b + 1], 0)
                hgt = max(ax.c2p(0, min(v, 0.6))[1] - ax.c2p(0, 0)[1], 0.003)
                g.add(Rectangle(width=x1_[0] - x0_[0] - 0.03, height=hgt, stroke_width=0, fill_color=NB, fill_opacity=0.8)
                      .move_to([(x0_[0] + x1_[0]) / 2, x0_[1], 0], aligned_edge=DOWN))
            return g

        def gauss(N):
            s2 = N / 3
            return ax.plot(lambda x: math.exp(-x * x / (2 * s2)) / math.sqrt(2 * PI * s2), x_range=[-6, 6], color=WHITE, stroke_width=3)
        lN = row(mx(r"N =", WHITE, 40), mx("1", WHITE, 40), buff=0.15).move_to([4.6, 2.3, 0])
        H = histo(1)
        self.p(FadeIn(H), FadeIn(lN), rt=0.8)
        self.dire("Pour un seul pas, la loi est plate. Regardons la loi de la somme X de N pas indépendants.", lire=2.0)
        G = None
        for N in (2, 3, 6, 12):
            nl = row(mx(r"N =", WHITE, 40), mx(str(N), WHITE, 40), buff=0.15).move_to(lN)
            self.p(Transform(H, histo(N)), Transform(lN, nl), rt=1.6)
            if N == 2:
                self.dire("Deux pas : un triangle. Trois pas : déjà une cloche.", lire=1.6)
            if N == 3:
                G = gauss(3)
                self.p(Create(G), rt=0.8)
                self.dire("En blanc, la gaussienne de même moyenne et de même écart quadratique. L'accord s'améliore avec N.", lire=2.0)
            else:
                if N > 3:
                    self.p(Transform(G, gauss(N)), rt=0.8)
                self.pause(0.8)
        f = mx(r"W_N(X) = \frac{1}{\sqrt{2\pi N\sigma^2}}\,\exp\!\left[-\frac{(X - N\overline{x})^2}{2N\sigma^2}\right]", WHITE, 38).move_to([0, -2.0, 0])
        ajuster(f, 12.0)
        self.p(Write(f), rt=1.2)
        self.dire("Théorème de la limite centrale : la somme de N variables indépendantes tend vers une gaussienne, quelle que soit la loi d'un pas.",
                  lire=2.6)
        self.dire("Elle est centrée en $N\\overline{x}$, de largeur $\\sigma\\sqrt{N}$ ($\\overline{x}$ et σ : moyenne et écart quadratique d'un pas ; ici 0 et $1/\\sqrt{3}$).",
                  lire=2.8)
        self.dire("Les détails d'un choc sont oubliés : seuls comptent la moyenne et l'écart quadratique d'un pas. Les variances s'additionnent.", lire=2.6)
        self.vider()

    # =================================================================
    #  4. Le théorème de réflexion
    # =================================================================
    def grille_chemins(self, centre, nN, smin, smax, xl, yl):
        rp = repere((0, nN, 2), (smin, smax, 1), xl, yl, centre, r"N", r"s", xnums=list(range(2, nN + 1, 2)), ynums=[smin, 0, smax],
                    xticks=list(range(1, nN + 1)), yticks=list(range(smin, smax + 1)), fs=18)
        ax = rp[0]
        noeuds = VGroup(*[Dot(ax.c2p(n, s), radius=0.022, color=GRILLE) for n in range(nN + 1) for s in range(smin, smax + 1)])
        return rp, ax, noeuds

    def reflexion(self):
        self.partie("4 · Chemins et réflexion")
        rp, ax, noeuds = self.grille_chemins([-1.6, 0.35, 0], 16, -4, 4, 8.6, 4.0)
        delta = DashedLine(ax.c2p(0, 0), ax.c2p(16, 0), color=WHITE, stroke_width=2.5, dash_length=0.1)
        ld = mx(r"\Delta", WHITE, 34).next_to(ax.c2p(16, 0), RIGHT, buff=0.15)
        self.p(FadeIn(rp), FadeIn(noeuds), Create(delta), FadeIn(ld), rt=1.0)
        pas = [-1, -1, 1, 1, 1, -1, 1, -1, -1, 1, 1, -1, 1, -1, 1, -1]
        s_ = [2]
        for p_ in pas:
            s_.append(s_[-1] + p_)
        assert s_[-1] == 2
        iC = next(i for i, v in enumerate(s_) if v == 0)
        A, B, Cc = ax.c2p(0, 2), ax.c2p(16, s_[-1]), ax.c2p(iC, 0)
        lA = mx("A", WHITE, 32).next_to(A, LEFT, buff=0.15)
        lB = mx("B", WHITE, 32).next_to(B, RIGHT, buff=0.15)
        self.p(FadeIn(Dot(A, radius=0.08)), FadeIn(lA), FadeIn(Dot(B, radius=0.08)), FadeIn(lB), rt=0.6)
        self.dire("Deux points A et B du même côté d'une droite horizontale Δ. Certains chemins de A à B touchent Δ, d'autres non.", lire=2.4)
        avant = polyligne([ax.c2p(i, s_[i]) for i in range(iC + 1)], KC, 4)
        apres = polyligne([ax.c2p(i, s_[i]) for i in range(iC, 17)], KC, 4)
        self.p(Create(avant), rt=0.8)
        self.p(Create(apres), rt=1.6)
        pc = Dot(Cc, radius=0.09, color=ABSO)
        lc = contour(mx("C", ABSO, 30)).next_to(Cc, DOWN, buff=0.12)
        self.p(FadeIn(pc), FadeIn(lc), rt=0.5)
        self.dire("Ce chemin touche Δ. Appelons C son premier point de contact avec Δ.", lire=1.8)
        Ap = ax.c2p(0, -2)
        miroir = polyligne([ax.c2p(i, -s_[i]) for i in range(iC + 1)], EN, 4)
        lAp = mx("A'", EN, 32).next_to(Ap, LEFT, buff=0.15)
        sym = DashedLine(A, Ap, color=SOFT, stroke_width=1.5, dash_length=0.06)
        self.p(Create(sym), FadeIn(Dot(Ap, radius=0.08, color=EN)), FadeIn(lAp), rt=0.6)
        self.p(TransformFromCopy(avant, miroir, path_arc=0), rt=1.6)
        self.dire("Retournons, comme dans un miroir posé sur Δ, la partie avant C. On obtient un chemin qui part de A', le symétrique de A.", lire=2.6)
        self.dire("Inversement, tout chemin de A' à B doit traverser Δ ; en retournant sa partie avant le premier contact, on retrouve un chemin de A à B.",
                  lire=2.8)
        th = tx("Chemins de A à B qui touchent Δ  =  tous les chemins de A' à B", 24, WHITE).move_to([0, -2.05, 0])
        ajuster(th, 12.4)
        self.p(FadeIn(th), rt=0.6)
        self.encadre(th)
        self.dire("Les deux familles se correspondent une à une : elles ont autant de chemins. C'est le théorème de réflexion.", lire=2.4)
        self.vider()

    def premier_passage(self):
        rp, ax, noeuds = self.grille_chemins([-3.0, 0.3, 0], 11, -3, 4, 6.0, 3.8)
        s0 = 3
        delta = DashedLine(ax.c2p(0, s0), ax.c2p(11, s0), color=WHITE, stroke_width=2.5, dash_length=0.1)
        ld = mx(r"\Delta", WHITE, 30).next_to(ax.c2p(11, s0), RIGHT, buff=0.12)
        self.p(FadeIn(rp), FadeIn(noeuds), Create(delta), FadeIn(ld), rt=0.8)
        self.dire("Application : quelle est la probabilité que le marcheur atteigne s = 3 pour la première fois au N-ième pas ?", lire=2.2)
        N = 9
        A, B = ax.c2p(N, s0), ax.c2p(N - 1, s0 - 1)
        pA = Dot(A, radius=0.08, color=ABSO)
        lA = contour(mx(r"(N,s)", ABSO, 26)).next_to(A, UR, buff=0.05)
        pB = Dot(B, radius=0.08, color=WHITE)
        lB = contour(mx(r"B", WHITE, 28)).next_to(B, DOWN, buff=0.12)
        ex = [1, -1, 1, 1, -1, 1, -1, 1, 1]
        s_ = [0]
        for p_ in ex:
            s_.append(s_[-1] + p_)
        tr = polyligne([ax.c2p(i, s_[i]) for i in range(N + 1)], KC, 3.5)
        self.p(Create(tr), FadeIn(pA), FadeIn(lA), FadeIn(pB), FadeIn(lB), rt=1.6)
        self.dire("Un tel chemin n'a jamais touché Δ avant : il passe forcément par B = (N − 1, s − 1), juste en dessous, puis monte d'un pas.", lire=2.6)
        f1 = mx(r"\text{chemins }O\to B\text{ sans toucher }\Delta = C_{N-1}^{\frac{N+s-2}{2}} - C_{N-1}^{\frac{N+s}{2}}", WHITE, 32)
        f2 = mx(r"f(N,s) = \left(\tfrac{1}{2}\right)^N\,\frac{s}{N}\;C_N^{\frac{N+s}{2}}", NB, 40)
        col = VGroup(f1, f2).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        ajuster(col, 6.3)
        col.move_to([0, 0, 0]).align_to([0.4, 0, 0], LEFT).set_y(1.9)
        self.p(Write(f1), rt=1.2)
        self.dire("On compte tous les chemins de O à B, et on retire ceux qui touchent Δ : par réflexion, ce sont les chemins partant du symétrique de O.",
                  lire=2.8)
        self.p(Write(f2), rt=1.0)
        self.encadre(f2)
        self.dire("Chaque chemin de N pas a la probabilité $(1/2)^N$. Après simplification, on obtient f(N, s).", lire=2.2)
        rh = repere((0, 81, 20), (0, 0.12, 0.04), 5.0, 2.0, [3.3, -1.2, 0], r"N", r"f(N,3)", xnums=[20, 40, 60, 80], ynums=[0.04, 0.08, 0.12],
                    xticks=[20, 40, 60, 80], yticks=[0.04, 0.08, 0.12], fs=16)
        ah = rh[0]
        fv = {n: (s0 / n) * comb(n, (n + s0) // 2) / 2 ** n for n in range(s0, 81, 2)}
        bars = VGroup(*[Line(ah.c2p(n, 0), ah.c2p(n, v), color=NB, stroke_width=3) for n, v in fv.items()])
        self.p(FadeIn(rh), LaggedStart(*[Create(b) for b in bars], lag_ratio=0.02), rt=2.0)
        som = sum(fv.values())
        self.dire("La distribution du premier passage en s = 3 : un pic aux petits N, puis une très longue traîne.", lire=2.0)
        fs_ = mx(r"\sum_N f(N,s) = 1\quad\text{mais}\quad \overline{N} = \infty", WHITE, 34).move_to([3.4, 0.35, 0])
        self.p(Write(fs_), rt=1.0)
        self.dire("La somme des probabilités vaut 1 : le marcheur finit toujours par passer en s (ici déjà %d %% avant 80 pas)." % round(100 * som), lire=2.6)
        self.dire("Mais la traîne est si longue que le nombre moyen de pas nécessaires est infini : la série ne converge pas.", lire=2.4)
        self.dire("À 1D comme à 2D, « tous les chemins mènent à Rome » : n'importe quel point finit par être atteint. Ce n'est plus vrai à 3D.", lire=2.6)
        self.vider()

    # =================================================================
    #  5. Marche au hasard à 3D et mouvement brownien
    # =================================================================
    def projecteur(self, Cv, ech, psi, phi=20 * DEGREES):
        def proj(p):
            x, y, z = p
            c, s = math.cos(psi.get_value()), math.sin(psi.get_value())
            xr, yr = c * x - s * y, s * x + c * y
            return Cv + ech * np.array([xr, z * math.cos(phi) - yr * math.sin(phi), 0.0])
        return proj

    def axes3d(self, proj, L=2.0, fs=28):
        g = VGroup()
        for v, nom in (((L, 0, 0), "x"), ((0, L, 0), "y"), ((0, 0, L), "z")):
            a, b = proj((0, 0, 0)), proj(v)
            g.add(fleche(a, b, GRILLE, 2.5, 0.14))
            g.add(mx(nom, SOFT, fs).move_to(proj(tuple(1.12 * np.array(v)))))
        return g

    def marche_3d(self):
        self.partie("5 · Marche en 3D, mouvement brownien")
        rng = np.random.default_rng(21)
        n = 60
        d = rng.normal(0, 1, (n, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        L = rng.exponential(1.0, n)
        P3 = np.vstack([np.zeros(3), np.cumsum(d * L[:, None], axis=0)])
        P3 -= P3.mean(axis=0) * 0.6
        self.P3 = P3
        psi = ValueTracker(25 * DEGREES)
        Cv = np.array([-3.4, -0.1, 0.0])
        Rmax = float(np.max(np.linalg.norm(P3, axis=1)))
        proj = self.projecteur(Cv, 2.2 / Rmax, psi)
        k = ValueTracker(0.0)

        def dessin():
            g = self.axes3d(proj, 0.95 * Rmax)
            u = k.get_value()
            i = int(u)
            pts = [proj(P3[q]) for q in range(i + 1)]
            if i < n:
                f = u - i
                pts.append(proj(P3[i] * (1 - f) + P3[i + 1] * f))
            if len(pts) < 2:
                pts.append(pts[0])
            g.add(polyligne(pts, KC, 2.5))
            g.add(Dot(pts[-1], radius=0.08, color=GRAIN))
            return g
        D3 = always_redraw(dessin)
        self.p(FadeIn(D3), rt=0.8)
        self.dire("Revenons au grain, qui se déplace en 3D. Chaque pas a une longueur aléatoire ℓ, et une direction quelconque.", lire=0.4)
        self.p(k.animate.set_value(30), psi.animate.set_value(55 * DEGREES), rt=7.0, rate_func=linear)
        f1 = mx(r"\mathrm{d}P = w(\ell)\,\mathrm{d}\ell\;\frac{\mathrm{d}\Omega}{4\pi}", WHITE, 44)
        f2 = mx(r"\mathrm{d}\Omega = \sin\theta\,\mathrm{d}\theta\,\mathrm{d}\varphi", WHITE, 36)
        col = VGroup(f1, f2).arrange(DOWN, buff=0.4).move_to([3.6, 1.6, 0])
        self.p(Write(f1), rt=1.0)
        self.dire("Toutes les directions sont également probables : la marche est isotrope. w(ℓ)dℓ : probabilité d'une longueur entre ℓ et ℓ + dℓ.", lire=2.6)
        self.p(Write(f2), rt=0.8)
        self.dire("dΩ, l'angle solide, est l'aire découpée par les directions voisines sur une sphère de rayon 1. La sphère entière vaut 4π.", lire=2.6)
        self.p(k.animate.set_value(60), psi.animate.set_value(110 * DEGREES), rt=7.0, rate_func=linear)
        self.dire("Difficulté : chaque pas part du bout du précédent. L'astuce : projeter sur les axes, où les déplacements s'additionnent simplement.", lire=2.6)
        self.sortir(f1, f2, rt=0.5)
        # projection sur Ox, tracée en fonction du nombre de pas
        rp = repere((0, 60, 10), (-8, 8, 4), 5.2, 2.8, [3.5, 0.2, 0], r"N", r"X_N", xnums=[20, 40, 60], ynums=[-8, 0, 8],
                    xticks=[10, 20, 30, 40, 50, 60], yticks=[-8, -4, 0, 4, 8], fs=18)
        ax = rp[0]
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(60, 0), color=GRILLE, stroke_width=1.2, dash_length=0.06)
        X = P3[:, 0] - P3[0, 0]
        q = ValueTracker(0.0)

        def courbe_x():
            u = q.get_value()
            i = int(u)
            pts = [ax.c2p(j, X[j]) for j in range(i + 1)]
            if i < n:
                f = u - i
                pts.append(ax.c2p(i + f, X[i] * (1 - f) + X[i + 1] * f))
            if len(pts) < 2:
                pts.append(pts[0])
            return polyligne(pts, KC, 3)

        def ombre():
            u = q.get_value()
            i = min(int(u), n)
            return VGroup(*[Dot(proj((P3[j][0], 0, 0)), radius=0.035, color=EN).set_opacity(0.6) for j in range(i + 1)])
        CX = always_redraw(courbe_x)
        OM = always_redraw(ombre)
        f3 = mx(r"X_N = \sum_{i=1}^{N} x_i", WHITE, 42).move_to([3.5, 2.45, 0])
        self.p(FadeIn(rp), FadeIn(zero), Write(f3), rt=0.8)
        self.add(CX, OM)
        self.p(q.animate.set_value(60), rt=7.0, rate_func=linear)
        self.dire("Sur l'axe Ox, l'abscisse $X_N$ est la somme des projections $x_i$ des pas : une marche à 1D, à pas de longueur variable.", lire=2.6)
        self.dire("On sait la traiter : il suffit de connaître la moyenne et l'écart quadratique d'une projection $x_i$.", lire=2.2)
        self.vider()

    def isotropie(self):
        rng = np.random.default_rng(3)
        U = rng.normal(0, 1, (320, 3))
        U /= np.linalg.norm(U, axis=1)[:, None]
        psi = ValueTracker(20 * DEGREES)
        Cv = np.array([-3.3, -0.1, 0.0])
        proj = self.projecteur(Cv, 1.75, psi)

        def sphere():
            g = self.axes3d(proj, 1.35, 26)
            for kind in range(2):
                pts = []
                for t in range(61):
                    a_ = 2 * PI * t / 60
                    p = (math.cos(a_), math.sin(a_), 0) if kind == 0 else (math.cos(a_), 0, math.sin(a_))
                    pts.append(proj(p))
                m = VMobject(stroke_color=SOFT, stroke_width=1.2, stroke_opacity=0.5)
                m.set_points_smoothly(pts)
                g.add(m)
            for u in U:
                g.add(Dot(proj(u), radius=0.028, color=KC).set_opacity(0.85))
            return g
        S = always_redraw(sphere)
        self.p(FadeIn(S), rt=1.0)
        self.dire("Représentons beaucoup de directions tirées au hasard, toutes également probables : des points répartis uniformément sur la sphère.",
                  lire=0.4)
        self.p(psi.animate.set_value(80 * DEGREES), rt=5.0, rate_func=linear)
        rp = repere((-1, 1, 0.5), (0, 0.8, 0.2), 4.6, 2.0, [3.6, 0.9, 0], r"x/\ell", r"\text{proportion}", xnums=[-1, 0, 1], ynums=[0.4, 0.8],
                    xticks=[-1, -0.5, 0, 0.5, 1], yticks=[0.4, 0.8], fs=18)
        ax = rp[0]
        h, b = np.histogram(U[:, 0], bins=np.linspace(-1, 1, 11))
        dens = h / (len(U) * 0.2)
        bars = VGroup(*[Rectangle(width=ax.c2p(0.18, 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, v)[1] - ax.c2p(0, 0)[1], stroke_width=0,
                                  fill_color=NB, fill_opacity=0.8).move_to(ax.c2p((b[i] + b[i + 1]) / 2, 0), aligned_edge=DOWN)
                        for i, v in enumerate(dens)])
        plat = DashedLine(ax.c2p(-1, 0.5), ax.c2p(1, 0.5), color=WHITE, stroke_width=2, dash_length=0.07)
        self.p(FadeIn(rp), LaggedStart(*[GrowFromEdge(r, DOWN) for r in bars], lag_ratio=0.08), rt=1.4)
        self.p(Create(plat), rt=0.6)
        self.dire("Les projections sur Ox de ces directions se répartissent uniformément entre −ℓ et +ℓ (résultat dû à Archimède). Leur moyenne est nulle.",
                  lire=2.8)
        g1 = mx(r"\overline{x} = \overline{y} = \overline{z} = 0", WHITE, 38)
        g2 = mx(r"\overline{x^2}+\overline{y^2}+\overline{z^2} = \overline{\ell^2}", WHITE, 38)
        g3 = mx(r"\overline{x^2} = \overline{y^2} = \overline{z^2} = \frac{\overline{\ell^2}}{3}", KC, 42)
        col = VGroup(g1, g2, g3).arrange(DOWN, buff=0.35).move_to([3.6, -1.15, 0])
        ajuster(col, 6.0)
        self.p(Write(g1), rt=0.8)
        self.p(Write(g2), rt=0.9)
        self.dire("Plus simple encore : $x^2 + y^2 + z^2 = \\ell^2$ pour chaque pas, et les trois axes jouent le même rôle (isotropie).", lire=2.6)
        self.p(Write(g3), rt=1.0)
        self.encadre(g3)
        self.dire("Chaque axe reçoit donc un tiers de $\\overline{\\ell^2}$, la moyenne du carré de la longueur d'un pas.", lire=2.2)
        self.p(psi.animate.set_value(150 * DEGREES), rt=3.0, rate_func=linear)
        self.vider()

    def carre_somme(self):
        n = 8
        rng = np.random.default_rng(31)
        d = rng.normal(0, 1, (6000, n, 3))
        d /= np.linalg.norm(d, axis=2)[:, :, None]
        L = rng.exponential(1.0, (6000, n))
        x = d[:, :, 0] * L
        un = np.outer(x[0], x[0])
        moy = np.einsum("ki,kj->ij", x, x) / len(x)
        a = ValueTracker(0.0)
        cote = 0.5
        C0 = np.array([-3.6, 0.15, 0.0])
        vmax = np.max(np.abs(un))

        def grille():
            g = VGroup()
            M = un * (1 - a.get_value()) + moy * a.get_value()
            for i in range(n):
                for j in range(n):
                    v = M[i, j]
                    c = KC if v >= 0 else EN
                    sq = Square(side_length=cote * 0.92, stroke_width=0, fill_color=c, fill_opacity=min(1.0, abs(v) / vmax * 1.6) * 0.9)
                    sq.move_to(C0 + np.array([(j - (n - 1) / 2) * cote, -(i - (n - 1) / 2) * cote, 0]))
                    g.add(sq)
            return g
        G = always_redraw(grille)
        bord = Square(side_length=cote * n + 0.06, color=SOFT, stroke_width=1.5).move_to(C0)
        lx = VGroup(*[mx(r"x_{%d}" % (j + 1), SOFT, 22).move_to(C0 + np.array([(j - (n - 1) / 2) * cote, cote * n / 2 + 0.25, 0])) for j in range(n)])
        ly = VGroup(*[mx(r"x_{%d}" % (i + 1), SOFT, 22).move_to(C0 + np.array([-cote * n / 2 - 0.3, -(i - (n - 1) / 2) * cote, 0])) for i in range(n)])
        f1 = mx(r"X_N^2 = \Big(\sum_i x_i\Big)\Big(\sum_j x_j\Big) = \sum_{i}\sum_{j} x_i\,x_j", WHITE, 36)
        f1.move_to([3.5, 2.2, 0])
        ajuster(f1, 6.2)
        self.p(Write(f1), rt=1.2)
        self.p(FadeIn(bord), FadeIn(lx), FadeIn(ly), FadeIn(G), rt=1.0)
        self.dire("Le carré d'une somme de N termes, ce sont les N × N produits $x_ix_j$ : un tableau. Ici, pour une marche de 8 pas (bleu : produit positif, orange : négatif).",
                  lire=2.8)
        diag = VGroup(*[Square(side_length=cote * 0.92, color=ABSO, stroke_width=2)
                        .move_to(C0 + np.array([(i - (n - 1) / 2) * cote, -(i - (n - 1) / 2) * cote, 0])) for i in range(n)])
        self.p(Create(diag), rt=0.8)
        self.dire("Sur la diagonale, les carrés $x_i^2$ : toujours positifs. Ailleurs, les signes varient d'une marche à l'autre.", lire=2.2)
        self.dire("Moyennons sur un grand nombre de marches (6 000, calcul en arrière-plan) :", lire=0.4)
        self.p(a.animate.set_value(1.0), rt=4.0)
        self.dire("Hors de la diagonale, tout s'efface : pour i ≠ j, les pas sont indépendants, donc $\\overline{x_ix_j} = \\overline{x_i}\\;\\overline{x_j} = 0$.", lire=2.6)
        f2 = mx(r"\overline{X_N^2} = \sum_i\overline{x_i^2} + \sum_{i\neq j}\overline{x_i}\;\overline{x_j}", WHITE, 36)
        f3 = mx(r"\overline{X_N^2} = (\Delta X_N)^2 = N\,\frac{\overline{\ell^2}}{3}", KC, 44)
        f4 = mx(r"\overline{R_N^2} = \overline{X_N^2}+\overline{Y_N^2}+\overline{Z_N^2} = N\,\overline{\ell^2}", WHITE, 36)
        col = VGroup(f2, f3, f4).arrange(DOWN, buff=0.5).move_to([3.5, -0.35, 0])
        ajuster(col, 6.2)
        self.p(Write(f2), rt=1.0)
        self.p(Write(f3), rt=1.0)
        self.encadre(f3)
        self.dire("Il reste N termes égaux à $\\overline{\\ell^2}/3$. Comme $\\overline{X_N} = 0$, c'est aussi le carré de l'écart quadratique : $\\Delta X_N \\propto \\sqrt{N}$.",
                  lire=2.8)
        self.p(Write(f4), rt=1.0)
        self.dire("En additionnant les trois axes : le carré moyen de la distance au départ vaut N fois $\\overline{\\ell^2}$. Toujours en $\\sqrt{N}$.", lire=2.4)
        self.vider()

    def diffusion(self):
        g1 = mx(r"N = \frac{t}{\tau}", WHITE, 46)
        g2 = mx(r"\overline{X^2} = \frac{t}{\tau}\,\frac{\overline{\ell^2}}{3} = 2Dt", KC, 46)
        g3 = mx(r"D = \frac{1}{6}\,\frac{\overline{\ell^2}}{\tau}", KC, 46)
        col = VGroup(g1, g2, g3).arrange(DOWN, buff=0.55).move_to([0, 0.6, 0])
        self.p(Write(g1), rt=0.8)
        self.dire("Modèle du mouvement brownien : le grain vole librement entre deux chocs, séparés en moyenne d'une durée τ. En un temps t, il subit N = t/τ chocs.",
                  lire=2.8)
        self.p(Write(g2), rt=1.0)
        self.p(Write(g3), rt=0.8)
        self.encadre(g3)
        self.dire("Le carré moyen du déplacement selon un axe croît proportionnellement au temps : $\\overline{X^2} = 2Dt$, où D est le coefficient de diffusion.",
                  lire=2.8)
        self.vider()
        # un nuage de grains qui s'étale
        rng = np.random.default_rng(17)
        npart, nst = 400, 50
        inc = rng.normal(0, 1, (npart, nst, 2))
        Pp = np.concatenate([np.zeros((npart, 1, 2)), np.cumsum(inc, axis=1)], axis=1)
        ech = 0.12
        C = np.array([-3.4, 0.1, 0.0])
        u = ValueTracker(0.0)

        def nuage():
            v = u.get_value()
            i = min(int(v), nst - 1)
            f = v - i
            Q = Pp[:, i] * (1 - f) + Pp[:, i + 1] * f
            r = math.sqrt(np.mean(np.sum(Q ** 2, axis=1)))
            g = VGroup(*[Dot(C + ech * np.array([q[0], q[1], 0]), radius=0.03, color=GRAIN).set_opacity(0.85) for q in Q])
            g.add(Circle(radius=max(r * ech, 0.01), color=ABSO, stroke_width=2.5).move_to(C))
            return g
        NU = always_redraw(nuage)
        rp = repere((0, 50, 10), (0, 60, 20), 4.8, 3.0, [3.6, 0.2, 0], r"t", r"\overline{X^2}", xnums=[], ynums=[],
                    xticks=[10, 20, 30, 40, 50], yticks=[20, 40, 60], fs=20)
        ax = rp[0]
        X2 = np.mean(Pp[:, :, 0] ** 2, axis=0)
        droite = ax.plot(lambda t: t, x_range=[0, 50], color=WHITE, stroke_width=2.5)

        def points():
            v = int(u.get_value())
            return VGroup(*[Dot(ax.c2p(j, X2[j]), radius=0.05, color=KC) for j in range(0, v + 1, 2)])
        PTS = always_redraw(points)
        self.p(FadeIn(NU), FadeIn(rp), rt=0.8)
        self.add(PTS)
        self.dire("400 grains partent du même point. Le nuage s'étale : le cercle jaune a pour rayon la distance quadratique moyenne au départ.", lire=0.4)
        self.p(u.animate.set_value(25), rt=7.0, rate_func=linear)
        self.p(Create(droite), rt=0.8)
        self.dire("À droite, $\\overline{X^2}$ mesuré sur le nuage : les points s'alignent sur une droite. Le rayon, lui, croît comme $\\sqrt{t}$.", lire=0.4)
        self.p(u.animate.set_value(49), rt=7.0, rate_func=linear)
        self.vider()
        # loi de Fick
        rq = repere((-5, 5, 1), (0, 1.1, 0.5), 9.0, 2.8, [-0.5, 0.2, 0], r"z", r"c", xnums=[], ynums=[], xticks=list(range(-4, 5)), yticks=[0.5, 1], fs=22)
        aq = rq[0]
        s2 = ValueTracker(0.4)
        cfun = lambda z, s: math.exp(-z * z / (2 * s)) / math.sqrt(s / 0.4)
        prof = always_redraw(lambda: aq.plot(lambda z: cfun(z, s2.get_value()), x_range=[-5, 5], color=GRAIN, stroke_width=4))

        def flux():
            s = s2.get_value()
            g = VGroup()
            for z in (-3, -2, -1.2, 1.2, 2, 3):
                dc = -z / s * cfun(z, s)
                L = -0.9 * dc
                if abs(L) < 0.06:
                    continue
                y = aq.c2p(0, 0)[1] - 0.35
                a_ = aq.c2p(z, 0)[0]
                g.add(fleche([a_, y, 0], [a_ + L, y, 0], KC, 4, 0.14))
            return g
        FL = always_redraw(flux)
        fF = mx(r"J_z = -D\,\frac{\partial c}{\partial z}", KC, 48).move_to([3.6, 2.2, 0])
        self.p(FadeIn(rq), FadeIn(prof), FadeIn(FL), rt=0.8)
        self.p(Write(fF), rt=1.0)
        self.dire("Autre sens de D : là où la concentration c varie, un flux de particules J apparaît, des zones peuplées vers les zones moins peuplées.", lire=0.4)
        self.p(s2.animate.set_value(3.0), rt=7.0)
        self.dire("Le flux est proportionnel à la pente de la concentration : c'est la loi de Fick. Le même D règle l'étalement en $\\sqrt{t}$.", lire=2.6)
        self.vider()

    # =================================================================
    #  6. L'expérience de Perrin
    # =================================================================
    def perrin(self):
        self.partie("6 · L'expérience de Perrin")
        pas_g = 0.32                                   # 1 division = 50/16 µm = 3,125 µm
        x0, x1, y0, y1 = -6.4, 0.9, -1.55, 2.65
        grille = VGroup(*[Line([x, y0, 0], [x, y1, 0], color=GRILLE, stroke_width=1, stroke_opacity=0.5) for x in np.arange(x0, x1 + 1e-6, pas_g)],
                        *[Line([x0, y, 0], [x1, y, 0], color=GRILLE, stroke_width=1, stroke_opacity=0.5) for y in np.arange(y0, y1 + 1e-6, pas_g)])
        acc = BraceBetweenPoints([x0, y0 - 0.05, 0], [x0 + 16 * pas_g, y0 - 0.05, 0], direction=DOWN, color=SOFT)
        lacc = tx("16 divisions = 50 µm", 18, SOFT).next_to(acc, DOWN, buff=0.04)
        self.p(FadeIn(grille), FadeIn(acc), FadeIn(lacc), rt=0.8)
        self.dire("1908, Jean Perrin : des grains de gomme-gutte calibrés (rayon 0,2 à 0,5 µm) dans l'eau. Il note la position d'un grain toutes les 30 s.",
                  lire=2.8)
        sig = 5.07 / 3.125 * pas_g
        rng = np.random.default_rng(40)
        debuts = [(-4.6, 1.3), (-2.0, -0.6), (-4.4, -1.2)]
        traces = []
        for (a_, b_) in debuts:
            P = np.cumsum(np.vstack([[a_, b_], rng.normal(0, sig, (22, 2))]), axis=0)
            P[:, 0] = np.clip(P[:, 0], x0 + 0.2, x1 - 0.2)
            P[:, 1] = np.clip(P[:, 1], y0 + 0.2, y1 - 0.2)
            traces.append(P)
        for P in traces:
            pts = [np.array([p[0], p[1], 0]) for p in P]
            seg = VGroup(*[Line(pts[i], pts[i + 1], color=WHITE, stroke_width=2) for i in range(len(pts) - 1)])
            dots = VGroup(*[Dot(p, radius=0.045, color=WHITE) for p in pts])
            self.p(FadeIn(dots[0]), rt=0.2)
            self.p(LaggedStart(*[AnimationGroup(Create(seg[i]), FadeIn(dots[i + 1])) for i in range(len(seg))], lag_ratio=1.0), rt=5.5)
        self.dire("Les positions successives de trois grains (pointages toutes les 30 s) : des lignes brisées, comme nos marches au hasard.", lire=2.4)
        self.dire("Il suit ainsi 500 grains. Ce qu'il voit est la projection du mouvement sur le plan du microscope : deux coordonnées X et Y.", lire=2.6)
        self.vider()
        # 500 déplacements ramenés à une origine commune
        rng = np.random.default_rng(41)
        s1 = 0.55
        D2 = rng.normal(0, s1, (500, 2))
        C = np.array([-3.3, 0.15, 0.0])
        anneaux = VGroup(*[Circle(radius=r * s1, color=SOFT, stroke_width=1.5).move_to(C) for r in (0.5, 1, 1.5, 2, 2.5, 3, 3.5)])
        pts = VGroup(*[Dot(C + np.array([d[0], d[1], 0]), radius=0.03, color=GRAIN) for d in D2])
        self.p(FadeIn(anneaux), rt=0.6)
        self.p(LaggedStart(*[FadeIn(p) for p in pts], lag_ratio=0.004), rt=2.4)
        self.dire("Les déplacements des 500 grains pendant un même temps t, tous ramenés à une origine commune, avec des anneaux concentriques.", lire=2.4)
        rho = np.linalg.norm(D2, axis=1) / s1
        bornes = [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]
        obs = [int(np.sum((rho >= bornes[i]) & (rho < bornes[i + 1]))) for i in range(7)]
        th = [500 * (math.exp(-bornes[i] ** 2 / 2) - math.exp(-bornes[i + 1] ** 2 / 2)) for i in range(7)]
        rp = repere((0, 7, 1), (0, 150, 50), 4.6, 2.4, [3.5, 0.6, 0], r"\text{n°}", r"\text{grains}", xnums=[], ynums=[50, 100, 150],
                    xticks=list(range(1, 8)), yticks=[50, 100, 150], fs=18)
        ax = rp[0]
        bo = VGroup(*[Rectangle(width=0.3, height=max(ax.c2p(0, v)[1] - ax.c2p(0, 0)[1], 0.01), stroke_width=0, fill_color=GRAIN, fill_opacity=0.85)
                      .move_to(ax.c2p(i + 0.35, 0), aligned_edge=DOWN) for i, v in enumerate(obs)])
        bt = VGroup(*[Rectangle(width=0.3, height=max(ax.c2p(0, v)[1] - ax.c2p(0, 0)[1], 0.01), stroke_color=WHITE, stroke_width=2, fill_opacity=0)
                      .move_to(ax.c2p(i + 0.68, 0), aligned_edge=DOWN) for i, v in enumerate(th)])
        leg = VGroup(row(Square(0.2, stroke_width=0).set_fill(GRAIN, 0.85), tx("observé", 18, WHITE), buff=0.12),
                     row(Square(0.2, color=WHITE, stroke_width=2), tx("prévu (gaussienne)", 18, WHITE), buff=0.12)).arrange(RIGHT, buff=0.4)
        leg.next_to(rp, DOWN, buff=0.45)
        self.p(FadeIn(rp), rt=0.5)
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bo], lag_ratio=0.1), LaggedStart(*[Create(b) for b in bt], lag_ratio=0.1), FadeIn(leg), rt=1.6)
        self.dire("Nombre de grains par anneau : il suit la loi prévue, celle d'une gaussienne en X et en Y (limite centrale). Perrin trouva un excellent accord.",
                  lire=2.8)
        fr = mx(r"\frac{\overline{\rho}}{\sqrt{\overline{\rho^2}}} = \frac{\sqrt{\pi}}{2} \approx 0{,}886", WHITE, 40).move_to([3.5, -1.6, 0])
        self.p(FadeOut(leg), Write(fr), rt=1.0)
        self.dire("Avec ρ, la distance au départ, la théorie prévoit un rapport de 0,886. Perrin mesura 0,894 ; il vérifia aussi que ΔX croît comme $\\sqrt{t}$.",
                  lire=2.8)
        self.vider()

    def calculs_perrin(self):
        self.dire("Reste à relier D aux molécules. Un grain de rayon a qui avance à la vitesse v dans un liquide de viscosité η est freiné par la force 6πηav (Stokes).",
                  lire=2.8)
        self.dire("Einstein montre que l'agitation thermique, d'énergie de l'ordre de $k_BT$, et ce freinage imposent $D = k_BT/(6\\pi\\eta a)$ (exercice IV.5 du livre).",
                  lire=2.8)
        d1 = MathTex(r"k_B = ", r"1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", font_size=30)
        d2 = MathTex(r"T = ", r"293\ \mathrm{K}", font_size=30)
        d3 = MathTex(r"\eta = ", r"1{,}0\times10^{-3}\ \mathrm{Pa\cdot s}", r"\ \text{(eau)}", font_size=30)
        d4 = MathTex(r"a = 0{,}50\ \mu\mathrm{m} = ", r"0{,}50\times10^{-6}\ \mathrm{m}", font_size=30)
        d5 = MathTex(r"t = ", r"30\ \mathrm{s}", font_size=30)
        dons = VGroup(d1, d2, d3, d4, d5).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        cad = SurroundingRectangle(dons, color=SOFT, buff=0.22, corner_radius=0.12, stroke_width=1.5)
        tit = tx("Données", 18, SOFT).next_to(cad, UP, buff=0.08).align_to(cad, LEFT)
        carte = VGroup(tit, cad, dons)
        carte.move_to([0, 0, 0]).to_edge(LEFT, buff=0.6).set_y(0.9)
        self.p(FadeIn(carte), rt=0.8)
        E = mx(r"D = \frac{k_BT}{6\pi\eta a}", KC, 46)
        AN = MathTex(r"D = \frac{", r"1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", r"\times", r"293\ \mathrm{K}", r"}{6\pi\times",
                     r"1{,}0\times10^{-3}\ \mathrm{Pa\cdot s}", r"\times", r"0{,}50\times10^{-6}\ \mathrm{m}", r"}", font_size=32)
        R = MathTex(r"D = ", r"4{,}3\times10^{-13}\ \mathrm{m^2\cdot s^{-1}}", font_size=42)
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
        self.dire("Pour un grain de 0,50 µm dans l'eau à 20 °C : $D = 4{,}3\\times10^{-13}\\ \\mathrm{m^2\\cdot s^{-1}}$.", lire=2.2)
        self.vider(garder=(carte,))
        E2 = mx(r"\Delta X = \sqrt{2Dt}", KC, 46)
        AN2 = MathTex(r"\Delta X = \sqrt{2\times", r"4{,}3\times10^{-13}\ \mathrm{m^2\cdot s^{-1}}", r"\times", r"30\ \mathrm{s}", r"}", font_size=36)
        R2 = MathTex(r"\Delta X = ", r"5{,}1\times10^{-6}\ \mathrm{m} \approx 5\ \mu\mathrm{m}", font_size=42)
        R2[1].set_color(RES)
        page2 = VGroup(E2, AN2, R2).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        xg = carte.get_right()[0] + 0.5
        ajuster(page2, 6.7 - xg, 4.6)
        page2.move_to([0, 0, 0]).align_to([xg, 0, 0], LEFT).align_to([0, 2.5, 0], UP)
        l2e = tx("Expression littérale", 16, OR).next_to(E2, UP, buff=0.2).align_to(E2, LEFT)
        self.p(FadeIn(l2e), Write(E2), rt=1.0)
        self.encadre(E2)
        l2a = tx("Application numérique", 16, SOFT).next_to(AN2, UP, buff=0.2).align_to(AN2, LEFT)
        self.p(FadeIn(l2a), Write(AN2[0]), Write(AN2[2]), Write(AN2[4]), Write(AN2[1]), rt=1.0)
        self.p(TransformFromCopy(d5[1], AN2[3], path_arc=-60 * DEGREES), rt=0.8)
        self.p(Write(R2), rt=1.0)
        self.briller(R2[1])
        self.dire("Déplacement typique en 30 s : environ 5 µm selon un axe, soit 1 à 2 divisions de la grille de Perrin. C'est bien ce qu'on observe.", lire=2.6)
        self.vider()
        h1 = mx(r"k_B = \frac{6\pi\eta a\,D}{T}", WHITE, 46)
        h2 = mx(r"N_A = \frac{R}{k_B},\qquad R = 8{,}31\ \mathrm{J\cdot K^{-1}\cdot mol^{-1}}", WHITE, 42)
        h3 = mx(r"5{,}5\times10^{23} < N_A < 8{,}0\times10^{23}", RES, 48)
        VGroup(h1, h2, h3).arrange(DOWN, buff=0.7).move_to([0, 0.7, 0])
        self.p(Write(h1), rt=1.0)
        self.dire("Perrin et Brillouin firent le chemin inverse : en mesurant D (par ΔX), η, a et T, on obtient la constante de Boltzmann…", lire=2.4)
        self.p(Write(h2), rt=1.0)
        self.dire("… et donc le nombre d'Avogadro, avec la constante des gaz parfaits R.", lire=1.8)
        self.p(Write(h3), rt=1.0)
        self.briller(h3)
        self.dire("Ils trouvèrent un $N_A$ entre $5{,}5\\times10^{23}$ et $8{,}0\\times10^{23}$, en accord avec les autres méthodes (aujourd'hui $6{,}02\\times10^{23}$).",
                  lire=2.8)
        self.vider()

    def retour(self):
        C = np.array([-3.4, 0.15, 0.0])
        M = self.champ_microscope(C)
        P = self.trajet_grain(2)
        u = ValueTracker(0.0)
        grain = always_redraw(lambda: Circle(radius=0.13, stroke_width=0).set_fill(GRAIN, 1).move_to(C + interp(P, u.get_value())))

        def pointages():
            n = int(u.get_value() // 150)
            pts = [C + P[k * 150] for k in range(n + 1)]
            g = VGroup()
            if len(pts) >= 2:
                g.add(polyligne(pts, WHITE, 2, 0.8))
            g.add(*[Dot(p, radius=0.045, color=WHITE) for p in pts])
            return g
        PT = always_redraw(pointages)
        self.p(FadeIn(M), FadeIn(grain), rt=0.8)
        self.add(PT)
        f = VGroup(mx(r"\overline{X^2} = 2Dt", KC, 50), mx(r"D = \frac{k_BT}{6\pi\eta a}", WHITE, 46)).arrange(DOWN, buff=0.6).move_to([3.6, 0.6, 0])
        self.p(FadeIn(f), rt=0.8)
        self.dire("Retour au grain du début. Ses zigzags sont la somme de milliards de chocs moléculaires : une marche au hasard, qui s'étale en $\\sqrt{t}$.", lire=0.4)
        self.p(u.animate.set_value(2900), rt=10.0, rate_func=linear)
        self.dire("Pour Perrin, le mouvement brownien est « l'image fidèle » du mouvement moléculaire : il rend les molécules visibles.", lire=2.6)
        self.vider()
