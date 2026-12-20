# =====================================================================
#  PRÉPA – Physique statistique, particule libre dans une boîte, vidéo 1 / 3 : un état, une onde.
#  (Diu et al., Éléments de physique statistique, chap. I, § III.B.2.a.)
#  Vidéo autonome sous-titrée, sans son, ≈ 5 min 30 (charte 3B1B v2, style-3b1b.md).
#  Fil : la bille dans la boîte et le but (ρ(E)) → la bille devient une onde plane, |φ|² = 1/V →
#  ce que veut dire k·r (projection, aiguille de phase, fronts ⊥ k, λ = 2π/k, E = ħ²k²/2m, « stationnaire ») →
#  conditions périodiques en 1D (copie de la boîte, saut qui se referme quand kL = 2πℓ, anneau) →
#  en 2D : un état = un point (ℓx, ℓy) du réseau des k = une onde dans la boîte → 3D → à retenir.
#  Couleurs d'accent : k et réseau (bleu), énergie (orange), nombre d'états (rose).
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


def accolade(m, s, direction=DOWN, c=WHITE, fs=30):
    b = Brace(m, direction, buff=0.08, color=SOFT)
    t = MathTex(s, color=c, font_size=fs)
    b.put_at_tip(t)
    return VGroup(b, t)


# =====================================================================
class Base(Scene):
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
        self.hdr = tx(self.TITRE, 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)

    def vider(self, rt=0.8, garder=()):
        proteges = set()
        for g in (self.hdr, self.sous_titre, *garder):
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
#  Vidéo 1 / 3 : un état, une onde
# =====================================================================
def plie(x, a, b):
    """Position d'une bille qui rebondit entre a et b (repliement d'un mouvement uniforme)."""
    L = b - a
    u = (x - a) % (2 * L)
    return a + (u if u <= L else 2 * L - u)


class OndePlane(Base):
    TITRE = "Prépa · Physique statistique · Particule libre dans une boîte 1/3 : un état, une onde"

    def construct(self):
        self.demarrer()
        self.systeme()
        self.bille_onde()
        self.k_scalaire_r()
        self.periodique()
        self.deux_d()
        self.retenir(
            [
                (r"\varphi_{\vec k}(\vec r)=\tfrac{1}{\sqrt V}\,e^{i\vec k\cdot\vec r}", "onde plane : $|\\varphi|^2 = 1/V$ partout", KC),
                (r"\vec k\cdot\vec r", "phase : seule compte la projection de $\\vec r$ sur $\\vec k$", KC),
                (r"\lambda = 2\pi/k", "fronts perpendiculaires à $\\vec k$, espacés de λ", KC),
                (r"E=\dfrac{\hbar^2k^2}{2m}", "impulsion $\\hbar\\vec k$ ; fronts serrés = énergie grande", EN),
                (r"k_x=\ell_x\,\dfrac{2\pi}{L_x}", "conditions périodiques : l'onde se raccorde", KC),
                (r"(\ell_x,\ell_y,\ell_z)\in\mathbb{Z}^3", "un état = un triplet d'entiers = un point", KC),
            ],
            "Prochaine vidéo : l'espace des $\\vec k$ quand la boîte grandit, et les niveaux d'énergie.",
            garder_k=(4, 5),
        )

    # ---------------- 0. Le système et le but ----------------
    def systeme(self):
        x0, x1, y0, y1 = -5.8, -0.6, -1.2, 2.0
        boite = Rectangle(width=x1 - x0, height=y1 - y0, stroke_color=WHITE, stroke_width=3).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
        tps = ValueTracker(0)
        tps.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(tps)
        bille = Dot(radius=0.13, color=WHITE)
        bille.add_updater(lambda m: m.move_to([plie(-3.0 + 2.3 * tps.get_value(), x0 + 0.13, x1 - 0.13),
                                               plie(0.2 + 1.7 * tps.get_value(), y0 + 0.13, y1 - 0.13), 0]))
        aLx = accolade(boite, r"L_x", DOWN, SOFT, 32)
        aLy = accolade(boite, r"L_y", LEFT, SOFT, 32)
        self.p(Create(boite), FadeIn(bille), rt=1.0)
        self.p(FadeIn(aLx), FadeIn(aLy), rt=0.6)
        self.dire("Une seule particule, libre et sans spin, enfermée dans une boîte. Libre : aucune force à l'intérieur, seules les parois la retiennent.",
                  lire=2.4)
        fV = mx(r"V = L_x\,L_y\,L_z", WHITE, 44).move_to([3.6, 2.1, 0])
        self.p(Write(fV), rt=0.8)
        self.dire("La boîte est macroscopique : son volume V se mesure en cm³. Un seul constituant, mais c'est la taille de la boîte qui compte ici.",
                  lire=2.4)
        but = VGroup(mx(r"\rho(E)\,\mathrm{d}E", NB, 44), tx("= nombre d'états d'énergie", 24, WHITE),
                     tx("comprise entre E et E + dE", 24, WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.6, 0.75, 0])
        self.p(FadeIn(but, shift=UP * 0.1), rt=0.8)
        self.dire("Le but de ces 3 vidéos : compter les états quantiques de cette particule dont l'énergie est comprise entre E et E + dE.",
                  lire=2.2)
        rp = repere((0, 4, 1), (0, 2.2, 1), 3.2, 1.6, [3.5, -1.05, 0], r"E", r"\rho", xticks=[1, 2, 3], yticks=[1, 2])
        courbe = rp[0].plot(lambda e: math.sqrt(e), x_range=[0, 4], color=NB, stroke_width=4)
        self.p(FadeIn(rp), Create(courbe), rt=1.2)
        self.dire("C'est la densité d'états $\\rho(E)$. Point d'arrivée, en 3D : $\\rho(E)$ croît comme $\\sqrt{E}$. Il faudra comprendre pourquoi.",
                  lire=2.4)
        self.dire("On dessinera en 2D pour y voir clair ; tout se transpose en 3D. Première question : à quoi ressemble un état ?", lire=2.0)
        self.sortir(fV, but, rp, courbe, aLx, aLy)
        self.boite, self.bille, self.tps = boite, bille, tps
        self.rect = (x0, x1, y0, y1)

    # ---------------- 1. La bille devient une onde ----------------
    def bille_onde(self):
        boite, bille = self.boite, self.bille
        x0, x1, y0, y1 = self.rect
        self.dire("Image classique : une bille qui rebondit. Mais en mécanique quantique, un état stationnaire n'a pas de trajectoire.", lire=2.2)
        Lx, Ly = x1 - x0, y1 - y0
        kx, ky = 3 * 2 * PI / Lx, 2 * 2 * PI / Ly
        ech = ValueTracker(1.0)          # agrandissement de la boîte

        def rect_courant():
            s = ech.get_value()
            return (x0, x0 + Lx * s, y0, y0 + Ly * s)

        def teinte():
            a, b, c, d = rect_courant()
            return Rectangle(width=b - a, height=d - c, stroke_width=0, fill_color=KC,
                             fill_opacity=0.28 / ech.get_value() ** 2).move_to([(a + b) / 2, (c + d) / 2, 0])

        def ondes():
            s = ech.get_value()
            return fronts(kx / s, ky / s, rect_courant(), sw=2.6)

        def cadre():
            a, b, c, d = rect_courant()
            return Rectangle(width=b - a, height=d - c, stroke_color=WHITE, stroke_width=3).move_to([(a + b) / 2, (c + d) / 2, 0])
        F = always_redraw(ondes)
        bille.clear_updaters()
        self.p(FadeOut(bille, scale=4), FadeIn(F, lag_ratio=0.1), rt=1.6)
        self.remove(self.tps)
        u = np.array([kx, ky, 0]) / math.hypot(kx, ky)
        fk = fleche([0.0, -1.0, 0], [0.0, -1.0, 0] + u * 1.1, KC, 5)
        lk = mx(r"\vec k", KC, 38).next_to(fk.get_end(), RIGHT, buff=0.08)
        f_phi = mx(r"\varphi_{\vec k}(\vec r) = \frac{1}{\sqrt{V}}\,e^{\,i\vec k\cdot\vec r}", WHITE, 46).move_to([3.7, 1.9, 0])
        f_phi[0][1].set_color(KC)
        self.p(Write(f_phi), GrowArrow(fk), FadeIn(lk), rt=1.2)
        self.dire("L'état stationnaire d'une particule libre est une onde plane. Les traits bleus sont ses fronts d'onde : les crêtes de sa partie réelle.",
                  lire=2.6)
        T = always_redraw(teinte)
        f_mod = mx(r"|\varphi_{\vec k}(\vec r)|^2 = \frac{1}{V}", WHITE, 46).next_to(f_phi, DOWN, buff=0.55)
        self.p(FadeIn(T), Write(f_mod), rt=1.0)
        self.dire("Son module au carré vaut 1/V en tout point : la particule a la même probabilité d'être n'importe où dans la boîte.", lire=2.4)
        nV = Nombre(1.0, num_decimal_places=2, font_size=36, color=WHITE)
        nP = Nombre(1.0, num_decimal_places=2, font_size=36, color=WHITE)
        lV = row(mx(r"V\ \times", WHITE, 36), nV, buff=0.12)
        lP = row(mx(r"|\varphi|^2\ \times", WHITE, 36), nP, buff=0.12)
        lI = mx(r"\int_V |\varphi|^2\,\mathrm{d}V = 1", RES, 36)
        info = VGroup(lV, lP, lI).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.7, -1.0, 0])
        nV.add_updater(lambda m: m.set_value(ech.get_value() ** 2))
        nP.add_updater(lambda m: m.set_value(1 / ech.get_value() ** 2))
        C = always_redraw(cadre)
        self.remove(boite)
        self.add(C)
        self.p(FadeIn(lV), FadeIn(lP), FadeIn(lI), FadeOut(fk), FadeOut(lk), rt=0.8)
        self.dire("Agrandissons la boîte : la densité de probabilité diminue, mais la probabilité totale reste égale à 1. D'où le facteur $1/\\sqrt{V}$.",
                  lire=0.8)
        self.p(ech.animate.set_value(1.25), rt=4.0)
        self.pause(1.0)
        self.p(ech.animate.set_value(1.0), rt=2.0)
        self.dire("Tout l'inverse de la bille : l'impulsion $\\hbar\\vec k$ est parfaitement connue, la position ne l'est pas du tout.", lire=2.4)
        for m in (nV, nP):
            m.clear_updaters()
        self.vider()

    # ---------------- 2. Ce que veut dire k · r ----------------
    def k_scalaire_r(self):
        O = np.array([-4.6, -1.4, 0.0])
        zone = (-6.6, 0.6, -2.3, 2.85)
        th = ValueTracker(25 * DEGREES)
        kk = ValueTracker(2.6)
        sp = ValueTracker(0.0)      # déplacement perpendiculaire à k
        sl = ValueTracker(0.0)      # déplacement le long de k
        ph0 = ValueTracker(0.0)     # phase temporelle
        r0 = O + np.array([1.4, 1.9, 0.0])

        def u():
            a = th.get_value()
            return np.array([math.cos(a), math.sin(a), 0.0])

        def nperp():
            a = th.get_value()
            return np.array([-math.sin(a), math.cos(a), 0.0])

        def rpos():
            return r0 + sp.get_value() * nperp() + sl.get_value() * u()

        def phase():
            return kk.get_value() * float(np.dot(rpos() - O, u())) - ph0.get_value()
        ligne_k = always_redraw(lambda: DashedLine(O - u() * 1.6, O + u() * 7.5, color=SOFT, stroke_width=1.5,
                                                   dash_length=0.08).set_opacity(0.6))
        fk = always_redraw(lambda: fleche(O, O + u() * 0.55 * kk.get_value(), KC, 6))
        lk = always_redraw(lambda: contour(mx(r"\vec k", KC, 40)).next_to(O + u() * 0.55 * kk.get_value(), DR, buff=0.05))
        pO = Dot(O, radius=0.06, color=WHITE)
        lO = mx("O", WHITE, 32).next_to(O, DL, buff=0.08)
        self.p(FadeIn(pO), FadeIn(lO), Create(ligne_k), GrowArrow(fk), FadeIn(lk), rt=1.0)
        self.dire("Que veut dire $\\vec k\\cdot\\vec r$ dans l'exponentielle ? Prenons un vecteur $\\vec k$ (en bleu) et un point du plan, repéré par $\\vec r$.",
                  lire=1.0)
        pr = always_redraw(lambda: Dot(rpos(), radius=0.09, color=WHITE))
        fr = always_redraw(lambda: fleche(O, rpos(), WHITE, 3, 0.16))
        lr = always_redraw(lambda: contour(mx(r"\vec r", WHITE, 36)).next_to(rpos(), UP, buff=0.1))

        def pied():
            return O + float(np.dot(rpos() - O, u())) * u()
        proj = always_redraw(lambda: Line(O, pied(), color=ABSO, stroke_width=7))
        perp = always_redraw(lambda: DashedLine(rpos(), pied(), color=SOFT, stroke_width=2, dash_length=0.07))
        self.p(FadeIn(pr), GrowArrow(fr), FadeIn(lr), rt=0.8)
        self.p(Create(perp), Create(proj), rt=0.8)
        self.dire("Le produit scalaire, c'est k multiplié par la projection de $\\vec r$ sur la direction de $\\vec k$ (en jaune).", lire=2.2)
        # aiguille de phase
        Cph = np.array([3.9, 1.0, 0.0])
        cercle = Circle(radius=1.0, color=SOFT, stroke_width=2).move_to(Cph)
        aig = always_redraw(lambda: fleche(Cph, Cph + 0.95 * np.array([math.cos(phase()), math.sin(phase()), 0]), WHITE, 4, 0.18))
        titre_ph = txm("phase au point $\\vec r$", 22, WHITE).next_to(cercle, UP, buff=0.25)
        nph = Nombre(0.0, num_decimal_places=1, font_size=34, color=WHITE)
        lph = row(mx(r"\vec k\cdot\vec r =", WHITE, 34), nph, mx(r"\mathrm{rad}", UNIT, 30), buff=0.12).next_to(cercle, DOWN, buff=0.3)
        nph.add_updater(lambda m: m.set_value(phase()))
        self.p(Create(cercle), FadeIn(aig), FadeIn(titre_ph), FadeIn(lph), rt=0.8)
        self.dire("La phase de l'onde au point $\\vec r$ vaut $\\vec k\\cdot\\vec r$ : on la représente par une aiguille, comme un angle.", lire=2.2)
        self.dire("Déplaçons le point perpendiculairement à $\\vec k$ : la projection ne change pas, l'aiguille non plus.", lire=0.4)
        self.p(sp.animate.set_value(1.6), rt=2.5)
        self.p(sp.animate.set_value(-1.2), rt=3.5)
        self.p(sp.animate.set_value(0.0), rt=2.0)
        self.dire("Le long de $\\vec k$, la projection grandit : l'aiguille tourne, d'un tour complet tous les $\\lambda = 2\\pi/k$.", lire=0.4)
        lam = 2 * PI / 2.6
        self.p(sl.animate.set_value(lam), rt=5.0, rate_func=linear)
        self.pause(0.8)
        # repères de phase nulle sur la droite de k
        p_rep = r0 + lam * u()
        self.p(sl.animate.set_value(0.0), rt=2.0)
        a_lam = BraceBetweenPoints(O + u() * float(np.dot(r0 - O, u())), O + u() * float(np.dot(p_rep - O, u())), direction=-nperp(), color=SOFT)
        l_lam = mx(r"\lambda", SOFT, 34).move_to(a_lam.get_center() - nperp() * 0.45)
        self.p(FadeIn(a_lam), FadeIn(l_lam), rt=0.6)
        # front passant par r
        iso = always_redraw(lambda: Line(*segment_dans_rect((u()[0], u()[1]), float(np.dot(rpos() - O, u())), O, *zone),
                                         color=ABSO, stroke_width=3))
        self.p(Create(iso), rt=0.8)
        self.dire("Tous les points de même phase forment une droite perpendiculaire à $\\vec k$ (un plan en 3D) : c'est un front d'onde.", lire=0.4)
        self.p(sp.animate.set_value(1.5), rt=2.0)
        self.p(sp.animate.set_value(0.0), rt=1.5)
        F = always_redraw(lambda: fronts(kk.get_value() * math.cos(th.get_value()), kk.get_value() * math.sin(th.get_value()),
                                         zone, O=(O[0], O[1]), phi=ph0.get_value(), sw=2.6))
        self.p(FadeIn(F, lag_ratio=0.1), rt=1.4)
        self.dire("Les fronts sont parallèles et espacés de λ : voilà l'onde plane $e^{i\\vec k\\cdot\\vec r}$, dessinée.", lire=2.0)
        nph.clear_updaters()
        self.sortir(pr, fr, lr, proj, perp, iso, a_lam, l_lam, cercle, aig, titre_ph, lph, rt=0.8)
        # direction et norme de k
        nk = Nombre(2.6, num_decimal_places=1, font_size=36, color=KC)
        nl = Nombre(lam, num_decimal_places=1, font_size=36, color=WHITE)
        lkv = row(mx(r"k =", KC, 36), nk, buff=0.12)
        llv = row(mx(r"\lambda = 2\pi/k =", WHITE, 36), nl, buff=0.12)
        vals = VGroup(lkv, llv).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.9, 2.0, 0])
        nk.add_updater(lambda m: m.set_value(kk.get_value()))
        nl.add_updater(lambda m: m.set_value(2 * PI / kk.get_value()))
        self.p(FadeIn(vals), rt=0.6)
        self.dire("La direction de $\\vec k$ oriente les fronts ; sa norme fixe leur écartement : plus k est grand, plus ils sont serrés.", lire=0.4)
        self.p(th.animate.set_value(70 * DEGREES), rt=3.0)
        self.p(kk.animate.set_value(4.4), rt=3.0)
        self.p(kk.animate.set_value(1.8), th.animate.set_value(40 * DEGREES), rt=3.5)
        self.p(kk.animate.set_value(2.6), rt=2.0)
        fE = VGroup(mx(r"\vec p = \hbar\vec k", WHITE, 44), mx(r"E = \frac{\hbar^2 k^2}{2m}", EN, 48)).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        fE.move_to([3.9, -0.3, 0])
        self.p(Write(fE[0]), rt=0.8)
        self.p(Write(fE[1]), rt=0.8)
        self.dire("$\\hbar\\vec k$ est l'impulsion de la particule, et son énergie vaut $E = \\hbar^2k^2/2m$ : fronts serrés, énergie grande.", lire=2.6)
        self.dire("Et le temps ? Toute l'onde est multipliée par $e^{-iEt/\\hbar}$ : la phase tourne partout au même rythme.", lire=0.4)
        self.p(ph0.animate.set_value(4 * PI), rt=6.0, rate_func=linear)
        self.dire("Les fronts avancent, mais $|\\varphi|^2$ reste uniforme et constant : rien d'observable ne change. C'est le sens de « stationnaire ».",
                  lire=0.4)
        self.p(ph0.animate.set_value(8 * PI), rt=4.0, rate_func=linear)
        for m in (nk, nl):
            m.clear_updaters()
        self.vider()

    # ---------------- 3. Conditions aux limites périodiques (1D) ----------------
    def periodique(self):
        L, cx, y0, A = 5.0, -3.1, 1.0, 0.45
        xa = cx - L / 2
        kap = ValueTracker(1.35)        # k en unités de 2π/L
        pli = ValueTracker(0.0)         # 0 : segment droit ; 1 : anneau

        def P(s):
            """Point d'abscisse curviligne s (0 à L) et normale intérieure, la boîte s'enroulant avec pli."""
            kc = pli.get_value() * 2 * PI / L
            uu = s - L / 2
            if kc < 1e-4:
                return np.array([cx + uu, y0, 0.0]), np.array([0.0, 1.0, 0.0])
            return (np.array([cx + math.sin(kc * uu) / kc, y0 + (1 - math.cos(kc * uu)) / kc, 0.0]),
                    np.array([-math.sin(kc * uu), math.cos(kc * uu), 0.0]))

        def segment_boite():
            pts = [P(L * i / 80)[0] for i in range(81)]
            m = VMobject(stroke_color=WHITE, stroke_width=3)
            m.set_points_smoothly(pts)
            return m

        def onde_boite():
            pts = []
            for i in range(161):
                s = L * i / 160
                p, n = P(s)
                pts.append(p + n * A * math.cos(2 * PI * kap.get_value() * s / L))
            m = VMobject(stroke_color=KC, stroke_width=4)
            m.set_points_smoothly(pts)
            return m

        def onde_copie():
            pts = [[xa + L + L * i / 160, y0 + A * math.cos(2 * PI * kap.get_value() * i / 160), 0] for i in range(161)]
            m = VMobject(stroke_color=KC, stroke_width=3, stroke_opacity=0.35)
            m.set_points_smoothly(pts)
            return m

        def saut():
            p, n = P(L)
            a = p + n * A * math.cos(2 * PI * kap.get_value())
            b = p + n * A
            ecart = float(np.linalg.norm(a - b))
            if ecart < 0.01:
                return VMobject()
            return Line(a, b, color=ROUGE, stroke_width=6)

        def raccord():
            p, n = P(L)
            ecart = abs(1 - math.cos(2 * PI * kap.get_value())) * A
            op = max(0.0, 1 - ecart / 0.05)
            return Dot(p + n * A, radius=0.12, color=RES).set_opacity(op)
        boite = always_redraw(segment_boite)
        l0 = mx("0", SOFT, 28).next_to([xa, y0, 0], DOWN, buff=0.15)
        lL = mx("L", SOFT, 28).next_to([xa + L, y0, 0], DOWN, buff=0.15)
        tps = ValueTracker(0)
        tps.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(tps)
        bille = Dot(radius=0.12, color=WHITE)
        bille.add_updater(lambda m: m.move_to([xa + (1.6 * tps.get_value()) % L, y0 + 0.25, 0]))
        self.p(Create(boite), FadeIn(l0), FadeIn(lL), FadeIn(bille), rt=1.0)
        self.dire("Que se passe-t-il aux parois ? On choisit des conditions aux limites périodiques : ce qui sort d'un côté rentre par l'autre.",
                  lire=2.4)
        self.pause(2.5)
        bille.clear_updaters()
        self.remove(tps)
        self.p(FadeOut(bille), rt=0.4)
        Wb = always_redraw(onde_boite)
        self.p(Create(Wb), rt=1.0)
        self.dire("Pour une onde, cela impose $\\varphi(x+L) = \\varphi(x)$. Recopions la boîte juste après elle-même : l'onde doit continuer sans saut.",
                  lire=1.0)
        cadre_copie = DashedLine([xa + L, y0, 0], [xa + 2 * L, y0, 0], color=SOFT, stroke_width=2, dash_length=0.1)
        l2L = mx("2L", SOFT, 28).next_to([xa + 2 * L, y0, 0], DOWN, buff=0.15)
        Wc = always_redraw(onde_copie)
        S = always_redraw(saut)
        R = always_redraw(raccord)
        self.p(Create(cadre_copie), FadeIn(l2L), Create(Wc), rt=1.0)
        self.p(FadeIn(S), FadeIn(R), rt=0.5)
        # axe des k
        ya, xk0, pas = -1.3, 0.0, 1.25
        axe = fleche([-4.9, ya, 0], [4.9, ya, 0], GRILLE, 2.5, 0.16)
        lkx = mx(r"k_x", SOFT, 30).next_to(axe.get_end(), DOWN, buff=0.12)
        ticks = VGroup(*[Line([xk0 + i * pas, ya - 0.07, 0], [xk0 + i * pas, ya + 0.07, 0], color=GRILLE, stroke_width=2) for i in range(-3, 4)])
        l0k = mx("0", SOFT, 26).next_to([xk0, ya, 0], DOWN, buff=0.16)
        nkap = Nombre(1.35, num_decimal_places=2, font_size=36, color=KC)
        lkap = row(mx(r"k_x =", KC, 36), nkap, mx(r"\times\frac{2\pi}{L}", KC, 36), buff=0.12).move_to([4.2, 2.3, 0])
        nkap.add_updater(lambda m: m.set_value(kap.get_value()))
        curseur = always_redraw(lambda: Triangle(color=KC, fill_opacity=1, stroke_width=0).scale(0.1).rotate(PI)
                                .move_to([xk0 + kap.get_value() * pas, ya + 0.2, 0]))
        self.p(GrowArrow(axe), FadeIn(ticks), FadeIn(lkx), FadeIn(l0k), FadeIn(lkap), FadeIn(curseur), rt=0.8)
        self.dire("Ici k vaut 1,35 fois 2π/L : au bout de la boîte, l'onde ne retombe pas sur son départ. Le saut (en rouge) est interdit.", lire=2.4)
        permis = VGroup()

        def poser(l):
            d = Dot([xk0 + l * pas, ya, 0], radius=0.1, color=KC)
            lab = mx(r"\ell=%d" % l, KC, 26).next_to(d, UP, buff=0.32)
            permis.add(d)
            self.p(FadeIn(d, scale=0.4), FadeIn(lab), rt=0.5)
            return lab
        self.dire("Faisons varier k. Le saut se referme exactement quand $kL$ est un multiple de $2\\pi$ (point vert) : l'onde se raccorde.", lire=0.4)
        labs = []
        self.p(kap.animate.set_value(1.0), rt=2.5)
        labs.append(poser(1))
        self.p(kap.animate.set_value(2.0), rt=4.0, rate_func=linear)
        labs.append(poser(2))
        self.p(kap.animate.set_value(3.0), rt=4.0, rate_func=linear)
        labs.append(poser(3))
        self.p(kap.animate.set_value(0.0), rt=3.0)
        labs.append(poser(0))
        self.dire("Avec $k = 0$, l'onde est constante : elle se raccorde aussi. Et les ℓ négatifs ? Même raccord, onde qui avance dans l'autre sens.",
                  lire=0.6)
        for l in (-1, -2, -3):
            labs.append(poser(l))
        self.p(kap.animate.set_value(2.0), rt=2.0)
        # la boîte s'enroule
        self.dire("Autre image : enroulons la boîte sur elle-même. Ses deux bouts deviennent le même point, il n'y a plus de paroi.", lire=0.4)
        self.p(FadeOut(Wc), FadeOut(cadre_copie), FadeOut(l2L), FadeOut(l0), FadeOut(lL), rt=0.6)
        self.p(pli.animate.set_value(1.0), rt=3.0)
        self.p(kap.animate.set_value(2.5), rt=2.5)
        self.dire("Entre deux valeurs permises, l'onde se casse en faisant le tour : elle n'est pas définie sur l'anneau.", lire=1.0)
        self.p(kap.animate.set_value(3.0), rt=2.0)
        self.p(pli.animate.set_value(0.0), rt=2.0)
        acc = BraceBetweenPoints([xk0, ya - 0.1, 0], [xk0 + pas, ya - 0.1, 0], direction=DOWN, color=SOFT)
        lacc = mx(r"\frac{2\pi}{L}", SOFT, 30).next_to(acc, DOWN, buff=0.08)
        self.p(FadeOut(l0k), FadeIn(acc), FadeIn(lacc), rt=0.6)
        res = mx(r"k_x = \ell_x\,\frac{2\pi}{L_x}\,,\qquad \ell_x\in\mathbb{Z}", WHITE, 46).move_to([3.0, 0.55, 0])
        self.p(Write(res), rt=1.0)
        cadre = self.encadre(res)
        self.dire("Les seuls k permis sont les multiples entiers (positifs, nul ou négatifs) de 2π/L : k est quantifié par le raccord de l'onde.",
                  lire=2.6)
        pq = tx("Pourquoi des conditions périodiques plutôt que des parois ?", 22, ABSO).move_to([0.0, 2.6, 0])
        self.p(FadeIn(pq), FadeOut(lkap), rt=0.6)
        self.dire("Elles gardent des ondes planes, faciles à manier. Et de vraies parois donnent le même compte d'états : on le verra en vidéo 3.",
                  lire=2.6)
        nkap.clear_updaters()
        self.vider()

    # ---------------- 4. En 2D : un état = un point ----------------
    def deux_d(self):
        Lx, Ly = 4.4, 3.0
        x0, y0 = -5.7, -1.3
        x1, y1 = x0 + Lx, y0 + Ly
        rect = (x0, x1, y0, y1)
        boite = Rectangle(width=Lx, height=Ly, stroke_color=WHITE, stroke_width=3).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])

        def marques(p, d, n):
            g = VGroup()
            for i in range(n):
                q = np.array(p) + d * 0.12 * (i - (n - 1) / 2)
                g.add(VMobject(stroke_color=ABSO, stroke_width=3).set_points_as_corners(
                    [q - d * 0.08 + np.cross(d, OUT) * 0.1, q + d * 0.04, q - d * 0.08 - np.cross(d, OUT) * 0.1]))
            return g
        cy, cxm = (y0 + y1) / 2, (x0 + x1) / 2
        id_ = VGroup(marques([x0, cy, 0], RIGHT, 1), marques([x1, cy, 0], RIGHT, 1),
                     marques([cxm, y0, 0], UP, 2), marques([cxm, y1, 0], UP, 2))
        aLx = accolade(boite, r"L_x", DOWN, SOFT, 30)
        aLy = accolade(boite, r"L_y", LEFT, SOFT, 30)
        self.p(Create(boite), FadeIn(aLx), FadeIn(aLy), rt=0.8)
        self.p(FadeIn(id_), rt=0.6)
        self.dire("En 2D, la boîte est un rectangle dont les bords opposés sont identifiés (mêmes marques) : chaque direction donne sa condition.",
                  lire=2.4)
        f2 = VGroup(mx(r"k_x = \ell_x\,\frac{2\pi}{L_x}", KC, 38), mx(r"k_y = \ell_y\,\frac{2\pi}{L_y}", KC, 38)).arrange(RIGHT, buff=0.6)
        f2.move_to([cxm, 2.45, 0])
        self.p(Write(f2), rt=1.0)
        C = np.array([3.4, 0.35, 0.0])
        axp, ayp = 2.6 / Lx, 2.6 / Ly
        rx, ry = 2.95, 2.5
        ak = axes_k(C, rx - 0.05, ry - 0.05)
        pts, idx = reseau(C, axp, ayp, 5, 3, rx, ry, r=0.055)
        self.p(FadeIn(ak), rt=0.6)
        self.p(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.02), rt=1.6)
        self.dire("Les $\\vec k$ permis forment un réseau : un point pour chaque couple d'entiers $(\\ell_x, \\ell_y)$. C'est l'espace des $\\vec k$.",
                  lire=2.4)
        etat = [None, None, None, None]     # ondes, flèche, cercle, étiquette

        def montrer(lx, ly, texte=None, lire=1.6):
            kx, ky = lx * 2 * PI / Lx, ly * 2 * PI / Ly
            P_ = C + np.array([lx * axp, ly * ayp, 0])
            ondes = fronts(kx, ky, rect, sw=2.6) if (lx, ly) != (0, 0) else \
                Rectangle(width=Lx, height=Ly, stroke_width=0, fill_color=KC, fill_opacity=0.25).move_to(boite)
            fl = fleche(C, P_, KC, 4, 0.16) if (lx, ly) != (0, 0) else fleche_vide(C)
            ce = Circle(radius=0.14, color=ABSO, stroke_width=3).move_to(P_)
            lab = contour(mx(r"(%d,\,%d)" % (lx, ly), ABSO, 30)).next_to(P_, UR if ly >= 0 else DR, buff=0.06)
            neufs = [ondes, fl, ce, lab]
            if etat[0] is None:
                self.p(FadeIn(ondes), GrowArrow(fl) if (lx, ly) != (0, 0) else FadeIn(fl), Create(ce), FadeIn(lab), rt=1.0)
            else:
                self.p(*[FadeOut(m) for m in etat], FadeIn(ondes), FadeIn(fl), FadeIn(ce), FadeIn(lab), rt=1.0)
            for i in range(4):
                etat[i] = neufs[i]
            if texte:
                self.dire(texte, lire=lire)
            else:
                self.pause(lire)
        montrer(1, 0, "Le point (1, 0) : une longueur d'onde exactement sur $L_x$. Les fronts sont verticaux et se raccordent d'un bord à l'autre.", 2.2)
        montrer(0, 1, "Le point (0, 1) : une longueur d'onde sur $L_y$, fronts horizontaux.", 1.6)
        montrer(2, 1, "Le point (2, 1) : 2 périodes le long de $L_x$, 1 le long de $L_y$. La direction du point donne celle de $\\vec k$.", 2.4)
        montrer(-1, 2, None, 1.6)
        montrer(4, -2, "Plus le point est loin de l'origine, plus k est grand : fronts serrés, énergie grande.", 2.0)
        montrer(0, 0, "Le point (0, 0) : onde constante, énergie nulle. C'est l'état fondamental.", 2.0)
        montrer(2, 1, None, 1.0)
        self.dire("Au début, une bille qui rebondit. Maintenant, un état = une onde qui remplit la boîte = un point de l'espace des $\\vec k$.",
                  lire=2.6)
        self.vider()
        f3 = mx(r"\vec k = \ell_x\,\frac{2\pi}{L_x}\,\vec e_x + \ell_y\,\frac{2\pi}{L_y}\,\vec e_y + \ell_z\,\frac{2\pi}{L_z}\,\vec e_z", WHITE, 50)
        f3.move_to([0, 1.0, 0])
        f4 = mx(r"(\ell)\equiv(\ell_x,\ell_y,\ell_z)\in\mathbb{Z}^3", KC, 50).next_to(f3, DOWN, buff=0.7)
        self.p(Write(f3), rt=1.4)
        self.dire("En 3D, même chose dans chaque direction : un état stationnaire est repéré par 3 entiers relatifs.", lire=1.6)
        self.p(Write(f4), rt=1.0)
        self.encadre(f4)
        self.dire("L'indice (ℓ) qui numérote les états du système, c'est ici un triplet d'entiers. Reste à les compter selon leur énergie.", lire=2.4)
        self.vider()
