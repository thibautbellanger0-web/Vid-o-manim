# =====================================================================
#  PRÉPA – Physique statistique, particule libre dans une boîte, vidéo 3 / 3 : la densité d'états.
#  (Diu et al., Éléments de physique statistique, chap. I, § III.B.2.a, notes 19 et 20.)
#  Vidéo autonome sous-titrée, sans son, ≈ 5 min (charte 3B1B v2, style-3b1b.md).
#  Fil : Φ(E) = points dans un disque, ρ = dΦ/dE → un point, une case (et l'argument des 8 sommets) →
#  le disque grandit : escalier et parabole, rapport → 1 → la coquille entre k et k + dk (dk exagéré puis réduit),
#  ρ dE = V k² dk / 2π² → pourquoi √E : anneaux d'énergies régulièrement espacées (même aire en 2D), 1D / 2D / 3D →
#  formule (III.26) → comptage exact en 3D (histogramme qui épouse 2π√E quand la boîte grandit) →
#  parois ou conditions périodiques : même compte → retour à la boîte → à retenir.
#  Couleurs d'accent : k et réseau (bleu), énergie (orange), nombre d'états (rose). Une seule classe Scene.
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
#  Vidéo 3 / 3 : compter les points, la densité d'états
# =====================================================================
import bisect


def distances_reseau(rmax):
    """Distances à l'origine (en pas du réseau) de tous les points (ℓx, ℓy), triées."""
    n = int(rmax) + 2
    d = [math.hypot(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1) if math.hypot(i, j) <= rmax]
    return sorted(d)


def histo_3d(s, emax=30, largeur=2):
    """Comptage exact en 3D : nombre d'états par tranche d'énergie (unités de ε0 de la petite boîte),
    pour une boîte s fois plus grande, divisé par le volume relatif s³ et par la largeur de tranche."""
    nmax = emax * s * s
    m = int(math.isqrt(nmax)) + 1
    l = np.arange(-m, m + 1)
    X, Y, Z = np.meshgrid(l, l, l, indexing="ij")
    n = (X * X + Y * Y + Z * Z).ravel()
    E = n[n < nmax] / (s * s)
    h, _ = np.histogram(E, bins=np.arange(0, emax + largeur, largeur))
    return h / (s ** 3 * largeur)


class DensiteEtats(Base):
    TITRE = "Prépa · Physique statistique · Particule libre dans une boîte 3/3 : la densité d'états"

    def construct(self):
        self.demarrer()
        self.but()
        self.une_case()
        self.disque()
        self.coquille()
        self.pourquoi_racine()
        self.formule()
        self.histogramme()
        self.parois()
        self.retour()
        self.retenir(
            [
                (r"\Phi(E)", "nombre d'états d'énergie inférieure à E", NB),
                (r"\rho(E)=\frac{\mathrm{d}\Phi}{\mathrm{d}E}", "$\\rho(E)\\,\\mathrm{d}E$ : états entre E et E + dE", NB),
                (r"N\approx\frac{\text{volume}}{(2\pi)^3/V}", "une case par point : compter = mesurer un volume", KC),
                (r"\rho(E)\,\mathrm{d}E=\frac{V}{2\pi^2}\,k^2\,\mathrm{d}k", "coquille sphérique entre k et k + dk", KC),
                (r"\rho(E)=\frac{V\sqrt{2}\,m^{3/2}}{2\pi^2\hbar^3}\,E^{1/2}", "en 3D ; en 2D ρ constante, en 1D en $1/\\sqrt{E}$", NB),
                (r"\text{parois ou périodique}", "même ρ(E) pour une boîte macroscopique", WHITE),
            ],
            "Suite du chapitre : N particules indépendantes, comptées de la même façon dans un espace à 3N dimensions.",
            garder_k=(4,),
        )

    # ---------------- 0. Le but : Φ(E) et ρ(E) ----------------
    def but(self):
        C = np.array([-3.4, 0.25, 0.0])
        a = 0.42
        rx, ry = 3.0, 2.55
        ak = axes_k(C, rx - 0.05, ry - 0.05)
        pts, idx = reseau(C, a, a, 7, 6, rx, ry, r=0.045, marge=0.6)
        R = 4.3 * a
        disque = Circle(radius=R, color=NB, stroke_width=3).move_to(C).set_fill(NB, opacity=0.08)
        self.p(FadeIn(ak), FadeIn(pts), rt=0.8)
        self.dire("Dernière étape : compter les états. On note $\\Phi(E)$ le nombre d'états d'énergie inférieure à E.", lire=2.0)
        rayon = Line(C, C + R * np.array([math.cos(0.6), math.sin(0.6), 0]), color=KC, stroke_width=3)
        lr = contour(mx(r"k", KC, 34)).next_to(rayon.get_center(), UL, buff=0.05)
        dedans = [k for k, (i, j) in enumerate(idx) if math.hypot(i, j) * a <= R]
        self.p(Create(disque), Create(rayon), FadeIn(lr), *[pts[k].animate.set_color(NB) for k in dedans], rt=1.2)
        f1 = mx(r"\Phi(E) = \text{nombre de points dans le disque}", WHITE, 34)
        f1b = mx(r"\text{de rayon } k = \frac{\sqrt{2mE}}{\hbar}", WHITE, 34)
        f2 = mx(r"\mathrm{d}n = \Phi(E+\mathrm{d}E)-\Phi(E) = \rho(E)\,\mathrm{d}E", WHITE, 34)
        f3 = mx(r"\rho(E) = \frac{\mathrm{d}\Phi}{\mathrm{d}E}", NB, 48)
        page = VGroup(VGroup(f1, f1b).arrange(DOWN, aligned_edge=LEFT, buff=0.15), f2, f3).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        ajuster(page, 6.3)
        page.move_to([3.55, 0.6, 0])
        self.p(Write(f1), Write(f1b), rt=1.2)
        self.dire("L'énergie ne dépend que de k : compter les états d'énergie inférieure à E, c'est compter les points dans un disque (une boule en 3D).",
                  lire=2.6)
        self.p(Write(f2), rt=1.0)
        self.dire("Les états entre E et E + dE sont la différence de deux tels comptages. Par définition, c'est $\\rho(E)\\,\\mathrm{d}E$.", lire=2.2)
        self.p(Write(f3), rt=0.8)
        self.encadre(f3)
        self.dire("La densité d'états est donc la dérivée de $\\Phi$. Tout revient à savoir compter les points d'un réseau dans un disque.", lire=2.4)
        self.vider()

    # ---------------- 1. Un point, une case ----------------
    def une_case(self):
        C = np.array([-3.4, 0.25, 0.0])
        a = 0.62
        rx, ry = 3.0, 2.5
        pts, idx = reseau(C, a, a, 5, 4, rx, ry, r=0.06, marge=0.7)
        self.p(FadeIn(pts), rt=0.6)
        cases = VGroup()
        for d, (i, j) in zip(pts, idx):
            sq = Square(side_length=a, stroke_color=NB, stroke_width=1.5, fill_color=NB, fill_opacity=0.18)
            sq.move_to(d.get_center() + np.array([a / 2, a / 2, 0]))
            op = opacite_bord(sq.get_center(), C, rx, ry, 0.7)
            sq.set_stroke(opacity=op)
            sq.set_fill(opacity=0.18 * op)
            cases.add(sq)
        self.dire("Une idée simple : à chaque point, on associe sa case, le carré dont il est le coin inférieur gauche.", lire=0.6)
        k0 = idx.index((0, 0))
        self.p(Create(cases[k0]), Indicate(pts[k0], color=ABSO), rt=1.0)
        self.p(LaggedStart(*[FadeIn(c) for k, c in enumerate(cases) if k != k0], lag_ratio=0.02), rt=2.0)
        self.dire("Les cases pavent tout le plan, sans trou ni recouvrement : autant de cases que de points.", lire=2.0)
        f = mx(r"N \approx \frac{\text{aire de la région}}{\text{aire d'une case}} = \frac{\text{aire}}{(2\pi/L)^2}", WHITE, 38).move_to([3.5, 1.4, 0])
        ajuster(f, 6.2)
        f3 = mx(r"\text{en 3D : } N \approx \frac{\text{volume}}{(2\pi)^3/V}", WHITE, 38).move_to([3.5, 0.0, 0])
        ajuster(f3, 6.2)
        self.p(Write(f), rt=1.2)
        self.dire("Donc, dans une grande région, le nombre de points vaut à peu près l'aire de la région divisée par l'aire d'une case.", lire=2.4)
        self.p(Write(f3), rt=1.0)
        cf3 = self.encadre(f3)
        self.dire("En 3D, chaque point a son cube, de volume $(2\\pi)^3/V$. Compter des états revient à mesurer un volume.", lire=2.2)
        # l'argument des sommets
        coins = VGroup(*[Circle(radius=0.12, color=ABSO, stroke_width=3).move_to(cases[k0].get_corner(c)) for c in (DL, DR, UL, UR)])
        self.p(Create(coins), rt=0.8)
        self.dire("Autre façon de voir : chaque case a 4 coins, et chaque coin est partagé par 4 cases. En moyenne, 1 point par case.", lire=2.2)
        self.dire("(En 3D : 8 sommets par cube, chacun partagé par 8 cubes. C'est l'argument de la note du livre.)", lire=1.8)
        self.vider()

    # ---------------- 2. Φ : le disque qui grandit ----------------
    def disque(self):
        C = np.array([-3.4, 0.25, 0.0])
        a = 0.4
        rx, ry = 3.05, 2.6
        ak = axes_k(C, rx - 0.05, ry - 0.05)
        pts, idx = reseau(C, a, a, 8, 7, rx, ry, r=0.045, marge=0.5)
        kap = ValueTracker(0.0)            # rayon en pas du réseau
        D = distances_reseau(6.0)
        self.p(FadeIn(ak), FadeIn(pts), rt=0.6)

        def colorer(g):
            R = kap.get_value() + 1e-9
            for d, (i, j) in zip(g, idx):
                d.set_color(NB if math.hypot(i, j) <= R else KC)
                d.set_opacity(d.op0)
        pts.add_updater(colorer)
        disque = always_redraw(lambda: Circle(radius=max(kap.get_value() * a, 1e-3), color=NB, stroke_width=3).move_to(C)
                               .set_fill(NB, opacity=0.08))
        # graphe Φ(k)
        rp = repere((0, 5.5, 1), (0, 100, 20), 3.8, 2.3, [3.2, 1.25, 0], r"kL/2\pi", r"\Phi",
                    xnums=[1, 2, 3, 4, 5], ynums=[50, 100], xticks=[1, 2, 3, 4, 5], yticks=[20, 40, 60, 80, 100], fs=20)
        ax = rp[0]

        def escalier():
            R = kap.get_value()
            nb = bisect.bisect_right(D, R)
            pts_ = [ax.c2p(0, 0)]
            for i in range(nb):
                pts_.append(ax.c2p(D[i], i))
                pts_.append(ax.c2p(D[i], i + 1))
            pts_.append(ax.c2p(R, nb))
            m = VMobject(stroke_color=NB, stroke_width=3)
            m.set_points_as_corners(pts_)
            return m

        def parabole():
            R = max(kap.get_value(), 0.01)
            return ax.plot(lambda x: PI * x * x, x_range=[0, R], color=WHITE, stroke_width=2, stroke_opacity=0.7)
        ESC = always_redraw(escalier)
        PAR = always_redraw(parabole)
        nN = Nombre(0, num_decimal_places=0, font_size=34, color=NB)
        nA = Nombre(0, num_decimal_places=0, font_size=34, color=WHITE)
        nr = Nombre(0, num_decimal_places=2, font_size=34, color=RES)
        lN = row(tx("Points comptés :", 22, WHITE), nN, buff=0.2)
        lA = row(tx("Aire / aire d'une case :", 22, WHITE), nA, buff=0.2)
        lr = row(tx("Rapport :", 22, WHITE), nr, buff=0.2)
        cpt = VGroup(lN, lA, lr).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([3.4, -1.25, 0])
        nN.add_updater(lambda m: m.set_value(bisect.bisect_right(D, kap.get_value() + 1e-9)))
        nA.add_updater(lambda m: m.set_value(PI * kap.get_value() ** 2))
        nr.add_updater(lambda m: m.set_value(bisect.bisect_right(D, kap.get_value() + 1e-9) / max(PI * kap.get_value() ** 2, 1e-9)
                                             if kap.get_value() > 0.3 else 0))
        self.add(disque)
        self.p(FadeIn(rp), FadeIn(cpt), rt=0.8)
        self.add(ESC, PAR)
        self.dire("Faisons grandir le disque. Les points englobés s'allument (en rose), et la courbe en escalier compte : c'est $\\Phi$.", lire=0.4)
        self.p(kap.animate.set_value(2.2), rt=5.0, rate_func=linear)
        self.dire("La courbe blanche, c'est l'aire du disque divisée par l'aire d'une case, $\\pi k^2/(2\\pi/L)^2$.", lire=0.4)
        self.p(kap.animate.set_value(5.2), rt=8.0, rate_func=linear)
        self.dire("L'escalier épouse la parabole, et le rapport tend vers 1 : le comptage devient une simple mesure d'aire.", lire=2.2)
        self.dire("L'écart vient des points près du bord. Il croît comme le périmètre, le nombre de points comme l'aire : l'écart relatif s'efface.",
                  lire=2.6)
        for m in (nN, nA, nr):
            m.clear_updaters()
        pts.clear_updaters()
        self.vider()

    # ---------------- 3. La coquille entre k et k + dk ----------------
    def coquille(self):
        C = np.array([-3.4, 0.25, 0.0])
        a = 0.2
        rx, ry = 3.0, 2.55
        pts, idx = reseau(C, a, a, 15, 13, rx, ry, r=0.03, marge=0.5)
        k0 = 1.5
        dk = ValueTracker(0.6)
        self.p(FadeIn(pts), rt=0.6)

        def colorer(g):
            for d, (i, j) in zip(g, idx):
                r = math.hypot(i, j) * a
                d.set_color(NB if k0 <= r <= k0 + dk.get_value() else KC)
                d.set_opacity(d.op0 if k0 <= r <= k0 + dk.get_value() else 0.35 * d.op0)
        anneau = always_redraw(lambda: Annulus(inner_radius=k0, outer_radius=k0 + dk.get_value(), fill_color=NB, fill_opacity=0.15,
                                               stroke_color=NB, stroke_width=2).move_to(C))
        self.p(FadeIn(anneau), rt=0.6)
        pts.add_updater(colorer)
        r1 = Line(C, C + k0 * RIGHT, color=KC, stroke_width=3)
        lk = contour(mx("k", KC, 32)).next_to(r1, UP, buff=0.05)
        acc = always_redraw(lambda: BraceBetweenPoints(C + k0 * RIGHT + DOWN * 0.05, C + (k0 + dk.get_value()) * RIGHT + DOWN * 0.05,
                                                       direction=DOWN, color=ABSO))
        ldk = always_redraw(lambda: contour(mx(r"\mathrm{d}k", ABSO, 30)).next_to(acc, DOWN, buff=0.05))
        self.p(Create(r1), FadeIn(lk), FadeIn(acc), FadeIn(ldk), rt=0.8)
        self.dire("Les états d'énergie entre E et E + dE sont dans l'anneau entre k et k + dk. Ici, dk est très exagéré.", lire=2.2)
        self.dire("Rendons dk petit : pour une boîte macroscopique, l'anneau contient encore un très grand nombre de points.", lire=0.4)
        self.p(dk.animate.set_value(0.12), rt=4.0)
        e1 = mx(r"\text{2D : aire} \approx 2\pi k\,\mathrm{d}k", WHITE, 38)
        e2 = mx(r"\text{3D : volume} \approx 4\pi k^2\,\mathrm{d}k", WHITE, 38)
        e3 = mx(r"\rho(E)\,\mathrm{d}E = \frac{4\pi k^2\,\mathrm{d}k}{(2\pi)^3/V}", NB, 42)
        e4 = mx(r"\rho(E)\,\mathrm{d}E = \frac{V}{2\pi^2}\,k^2\,\mathrm{d}k", NB, 46)
        page = VGroup(e1, e2, e3).arrange(DOWN, aligned_edge=LEFT, buff=0.55).move_to([3.5, 0.9, 0])
        self.p(Write(e1), rt=0.8)
        self.dire("En 2D, l'anneau a pour aire $2\\pi k\\,\\mathrm{d}k$ : son périmètre fois son épaisseur.", lire=1.8)
        # coquille 3D dessinée à plat
        boule = VGroup(Circle(radius=0.7, color=NB, stroke_width=2.5).set_fill(NB, opacity=0.12),
                       Circle(radius=0.55, color=NB, stroke_width=1.5),
                       Ellipse(width=1.4, height=0.36, color=NB, stroke_width=1.5),
                       DashedVMobject(Ellipse(width=1.1, height=0.28, color=NB, stroke_width=1.2), num_dashes=16))
        boule.move_to([5.6, -1.55, 0])
        self.p(Write(e2), FadeIn(boule), rt=1.0)
        self.dire("En 3D, l'anneau devient une coquille sphérique : sa surface $4\\pi k^2$ fois son épaisseur dk.", lire=2.0)
        self.p(Write(e3), rt=1.0)
        self.dire("On divise par le volume d'une case, $(2\\pi)^3/V$ : c'est le nombre d'états entre E et E + dE.", lire=2.0)
        e4.move_to(e3, aligned_edge=LEFT)
        self.p(FadeOut(e1), FadeOut(e2), rt=0.4)
        self.p(ReplacementTransform(e3, e4), rt=1.2)
        self.encadre(e4)
        self.dire("Après simplification : $\\rho(E)\\,\\mathrm{d}E = V k^2\\,\\mathrm{d}k/2\\pi^2$. Il reste à passer de k à E.", lire=2.2)
        pts.clear_updaters()
        self.vider()

    # ---------------- 4. Pourquoi √E : anneaux d'énergie régulièrement espacés ----------------
    def pourquoi_racine(self):
        C = np.array([-3.5, 0.25, 0.0])
        s = 0.78
        nmax = 8
        anneaux = VGroup()
        for n in range(1, nmax + 1):
            ri, re = s * math.sqrt(n - 1), s * math.sqrt(n)
            if n == 1:
                an = Circle(radius=re, stroke_width=0).set_fill(NB, opacity=0.4)
            else:
                an = Annulus(inner_radius=ri, outer_radius=re, stroke_width=0, fill_color=NB, fill_opacity=0.4 if n % 2 else 0.15)
            anneaux.add(an.move_to(C))
        cercles = VGroup(*[Circle(radius=s * math.sqrt(n), color=NB, stroke_width=2).move_to(C) for n in range(1, nmax + 1)])
        self.dire("Pourquoi $\\sqrt{E}$ ? Traçons les cercles d'énergies E, 2E, 3E… régulièrement espacées.", lire=0.4)
        self.p(LaggedStart(*[Create(c) for c in cercles], lag_ratio=0.25), rt=3.0)
        self.dire("Leurs rayons valent $k \\propto \\sqrt{E}$ : les anneaux s'amincissent quand l'énergie augmente.", lire=2.2)
        self.p(FadeIn(anneaux), rt=1.0)
        # points comptés dans chaque anneau
        a = 0.13
        m = int(s * math.sqrt(nmax) / a) + 1
        comptes = [0] * nmax
        dots = VGroup()
        for i in range(-m, m + 1):
            for j in range(-m, m + 1):
                r = math.hypot(i, j) * a
                n = math.ceil((r / s) ** 2 - 1e-12)
                if 1 <= n <= nmax or (i == 0 and j == 0):
                    comptes[max(n, 1) - 1] += 1
                    dots.add(Dot(C + np.array([i * a, j * a, 0]), radius=0.022, color=WHITE).set_opacity(0.75))
        self.p(FadeIn(dots), rt=0.8)
        rp = repere((0, 8.6, 1), (0, 140, 20), 4.2, 2.6, [3.2, 0.5, 0], r"E/\Delta E", r"\text{points}",
                    xnums=[1, 2, 3, 4, 5, 6, 7, 8], ynums=[50, 100], xticks=list(range(1, 9)), yticks=[50, 100], fs=20)
        ax = rp[0]
        barres = VGroup(*[Rectangle(width=0.36, height=max(ax.c2p(0, comptes[n])[1] - ax.c2p(0, 0)[1], 0.01), stroke_width=0,
                                    fill_color=NB, fill_opacity=0.85).move_to(ax.c2p(n + 0.5, 0), aligned_edge=DOWN) for n in range(nmax)])
        self.p(FadeIn(rp), rt=0.6)
        self.dire("Mais leur rayon grandit. Comptons les points dans chaque anneau…", lire=0.4)
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in barres], lag_ratio=0.2), rt=2.4)
        self.dire("… presque le même nombre dans chacun : tous les anneaux ont la même aire, $\\pi(k_{n+1}^2 - k_n^2) \\propto \\Delta E$.", lire=2.4)
        self.dire("En 2D, l'amincissement et l'allongement se compensent exactement : $\\rho(E)$ est constante.", lire=2.2)
        self.vider()
        # comparaison 1D, 2D, 3D
        xs = [-4.4, 0.0, 4.4]
        titres = VGroup(*[tx(t, 30, WHITE, bold=True).move_to([x, 1.95, 0]) for t, x in zip(("1D", "2D", "3D"), xs)])
        seps = VGroup(*[Line([x, 2.2, 0], [x, -2.1, 0], color=GRILLE, stroke_width=1.5) for x in (-2.2, 2.2)])
        tete = mx(r"k\propto\sqrt{E}\quad\Rightarrow\quad \mathrm{d}k\propto\frac{\mathrm{d}E}{\sqrt{E}}", KC, 34).move_to([1.5, 2.75, 0])
        self.p(FadeIn(titres), Create(seps), rt=0.8)
        # dessins
        y_d = 0.85
        d1 = VGroup(Line([xs[0] - 1.6, y_d, 0], [xs[0] + 1.6, y_d, 0], color=GRILLE, stroke_width=2),
                    Line([xs[0] + 0.8, y_d, 0], [xs[0] + 1.1, y_d, 0], color=NB, stroke_width=10),
                    Line([xs[0] - 1.1, y_d, 0], [xs[0] - 0.8, y_d, 0], color=NB, stroke_width=10),
                    Dot([xs[0], y_d, 0], radius=0.05, color=WHITE))
        d2 = Annulus(inner_radius=0.7, outer_radius=0.95, fill_color=NB, fill_opacity=0.5, stroke_color=NB, stroke_width=1.5).move_to([xs[1], y_d, 0])
        d3 = VGroup(Circle(radius=0.95, color=NB, stroke_width=2).set_fill(NB, opacity=0.25),
                    Circle(radius=0.7, color=NB, stroke_width=1.5),
                    Ellipse(width=1.9, height=0.45, color=NB, stroke_width=1.5)).move_to([xs[2], y_d, 0])
        f1 = mx(r"2\,\mathrm{d}k \propto E^{-1/2}\,\mathrm{d}E", WHITE, 32).move_to([xs[0], -0.5, 0])
        f2 = mx(r"2\pi k\,\mathrm{d}k \propto E^{0}\,\mathrm{d}E", WHITE, 32).move_to([xs[1], -0.5, 0])
        f3 = mx(r"4\pi k^2\mathrm{d}k \propto E^{1/2}\,\mathrm{d}E", WHITE, 32).move_to([xs[2], -0.5, 0])
        mini = []
        for x, fct, e0 in zip(xs, (lambda e: 0.55 / math.sqrt(e), lambda e: 0.55, lambda e: 0.42 * math.sqrt(e)), (0.3, 0.02, 0.02)):
            r = repere((0, 4, 1), (0, 1.0, 0.5), 2.4, 0.8, [x - 0.2, -1.55, 0], r"E", r"\rho", fs=18)
            c = r[0].plot(fct, x_range=[e0, 4], color=NB, stroke_width=3.5)
            mini.append(VGroup(r, c))
        self.p(Write(tete), rt=1.0)
        self.dire("L'épaisseur dk d'une tranche d'énergie dE diminue comme $1/\\sqrt{E}$, dans toutes les dimensions.", lire=2.0)
        for d, f, mg, texte in zip((d1, d2, d3), (f1, f2, f3), mini,
                                   ("En 1D, la « coquille » : deux segments de longueur dk. L'amincissement l'emporte : ρ décroît en $1/\\sqrt{E}$.",
                                    "En 2D, la longueur du cercle croît comme $\\sqrt{E}$ et compense exactement : ρ constante.",
                                    "En 3D, la surface de la sphère croît comme E : elle l'emporte, ρ croît comme $\\sqrt{E}$.")):
            self.p(FadeIn(d), rt=0.6)
            self.p(Write(f), rt=0.8)
            self.p(FadeIn(mg[0]), Create(mg[1]), rt=1.0)
            self.dire(texte, lire=2.2)
        self.dire("En dimension d : $\\rho(E) \\propto E^{\\,d/2-1}$. Le $\\sqrt{E}$ vient de la géométrie de l'espace des $\\vec k$.", lire=2.4)
        self.vider()

    # ---------------- 5. La formule, en 3D ----------------
    def formule(self):
        L1 = mx(r"\rho(E)\,\mathrm{d}E = \frac{V}{2\pi^2}\,k^2\,\mathrm{d}k", NB, 46)
        L2 = mx(r"k = \frac{\sqrt{2mE}}{\hbar}\qquad \mathrm{d}k = \frac{1}{2}\sqrt{\frac{2m}{\hbar^2}}\;E^{-1/2}\,\mathrm{d}E", KC, 44)
        L3 = mx(r"\rho(E) = \frac{V\sqrt{2}}{2\pi^2\hbar^3}\,m^{3/2}\,E^{1/2}", NB, 56)
        page = VGroup(L1, L2, L3).arrange(DOWN, buff=0.75).move_to([0, 0.45, 0])
        self.p(Write(L1), rt=1.0)
        self.dire("Revenons en 3D, avec le nombre d'états de la coquille.", lire=1.4)
        self.p(Write(L2), rt=1.2)
        self.dire("On exprime k et dk en fonction de E et dE, à partir de $E = \\hbar^2k^2/2m$.", lire=2.0)
        self.p(Write(L3), rt=1.4)
        self.encadre(L3)
        self.briller(L3)
        self.dire("On remplace : $\\rho(E)$ croît comme $\\sqrt{E}$, et proportionnellement au volume V de la boîte. Sa forme n'intervient pas.",
                  lire=2.6)
        self.vider()

    # ---------------- 6. Vérification par un comptage exact ----------------
    def histogramme(self):
        emax, larg = 30, 2
        rp = repere((0, 31, 5), (0, 80, 20), 9.0, 3.9, [-0.6, 0.55, 0], r"E/\varepsilon_0", r"\rho/V",
                    xnums=[0, 10, 20, 30], ynums=[20, 40, 60, 80], xticks=[5 * k for k in range(1, 7)], yticks=[20, 40, 60, 80], fs=20)
        ax = rp[0]

        def barres(h):
            g = VGroup()
            for b, v in enumerate(h):
                x0_ = ax.c2p(b * larg, 0)
                x1_ = ax.c2p((b + 1) * larg, 0)
                hgt = max(ax.c2p(0, min(v, 80))[1] - ax.c2p(0, 0)[1], 0.005)
                g.add(Rectangle(width=x1_[0] - x0_[0] - 0.04, height=hgt, stroke_width=0, fill_color=NB, fill_opacity=0.75)
                      .move_to([(x0_[0] + x1_[0]) / 2, x0_[1], 0], aligned_edge=DOWN))
            return g
        H = {s: histo_3d(s, emax, larg) for s in (1, 2, 4, 8)}
        courbe = ax.plot(lambda e: 2 * PI * math.sqrt(e), x_range=[0, 30], color=WHITE, stroke_width=3)
        lc = contour(mx(r"2\pi\sqrt{E/\varepsilon_0}", WHITE, 30)).next_to(ax.c2p(30, 2 * PI * math.sqrt(30)), RIGHT, buff=0.3)
        self.p(FadeIn(rp), rt=0.6)
        self.dire("Vérifions sans aucune approximation : un ordinateur compte les triplets $(\\ell_x,\\ell_y,\\ell_z)$ par tranche d'énergie.", lire=1.0)
        B = barres(H[1])
        etiq = VGroup(tx("boîte de côté", 24, WHITE), mx(r"L", WHITE, 36)).arrange(RIGHT, buff=0.15).move_to([4.6, 2.7, 0])
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in B], lag_ratio=0.05), FadeIn(etiq), rt=1.6)
        self.p(Create(courbe), FadeIn(lc), rt=1.0)
        self.dire("Petite boîte : l'histogramme est très irrégulier, loin de la courbe prévue (en blanc).", lire=2.0)
        for s in (2, 4, 8):
            ne = VGroup(tx("boîte de côté", 24, WHITE), mx(r"%d\,L" % s, WHITE, 36)).arrange(RIGHT, buff=0.15).move_to(etiq)
            self.p(Transform(B, barres(H[s])), FadeOut(etiq), FadeIn(ne), rt=2.0)
            etiq = ne
            if s == 2:
                self.dire("Doublons le côté de la boîte : 8 fois plus d'états. On divise par le volume pour comparer.", lire=1.8)
            elif s == 4:
                self.pause(1.5)
        self.dire("Plus la boîte est grande, plus l'histogramme épouse la courbe en $\\sqrt{E}$. Pour une boîte macroscopique, l'accord est parfait.",
                  lire=2.6)
        self.vider()

    # ---------------- 7. Conditions périodiques ou vraies parois ----------------
    def parois(self):
        L, A = 4.6, 0.45
        xg, xd, y_ = -6.0, 1.2, 1.4
        t1 = tx("Conditions périodiques", 26, WHITE).move_to([xg + L / 2, 2.75, 0])
        t2 = tx("Vraies parois", 26, WHITE).move_to([xd + L / 2, 2.75, 0])
        bg = Line([xg, y_ - 1.0, 0], [xg + L, y_ - 1.0, 0], color=WHITE, stroke_width=3)
        murs = VGroup(Line([xd, y_ - 1.1, 0], [xd, y_ + 0.9, 0], color=WHITE, stroke_width=5),
                      Line([xd + L, y_ - 1.1, 0], [xd + L, y_ + 0.9, 0], color=WHITE, stroke_width=5),
                      Line([xd, y_ - 1.0, 0], [xd + L, y_ - 1.0, 0], color=WHITE, stroke_width=3))
        ph = ValueTracker(0.0)

        def progressive():
            pts = [[xg + L * i / 120, y_ + A * math.cos(2 * PI * 2 * i / 120 - ph.get_value()), 0] for i in range(121)]
            m = VMobject(stroke_color=KC, stroke_width=4)
            m.set_points_smoothly(pts)
            return m

        def stationnaire(l, c):
            pts = [[xd + L * i / 120, y_ + A * math.sin(l * PI * i / 120) * math.cos(ph.get_value()), 0] for i in range(121)]
            m = VMobject(stroke_color=c, stroke_width=4)
            m.set_points_smoothly(pts)
            return m
        P_ = always_redraw(progressive)
        S_ = always_redraw(lambda: stationnaire(3, KC))
        self.p(FadeIn(t1), FadeIn(t2), Create(bg), Create(murs), rt=0.8)
        self.p(Create(P_), Create(S_), rt=1.0)
        self.dire("Et avec de vraies parois ? L'onde doit s'annuler sur les bords : ondes stationnaires $\\sin(\\ell\\pi x/L)$.", lire=0.4)
        self.p(ph.animate.set_value(4 * PI), rt=6.0, rate_func=linear)
        fper = mx(r"k_x = \ell_x\,\frac{2\pi}{L},\ \ \ell_x\in\mathbb{Z}", KC, 36).move_to([xg + L / 2, -0.35, 0])
        fmur = mx(r"k_x = \ell_x\,\frac{\pi}{L},\ \ \ell_x \geq 1", KC, 36).move_to([xd + L / 2, -0.35, 0])
        self.p(Write(fper), Write(fmur), rt=1.0)
        self.dire("Le pas devient $\\pi/L$ : 2 fois plus serré. Mais seuls les ℓ positifs comptent : ℓ et −ℓ donnent le même état.", lire=2.6)
        self.vider()
        # les deux réseaux
        a = 0.28
        R = 8 * a
        C1 = np.array([-3.6, 0.2, 0.0])
        C2 = np.array([1.1, -2.0, 0.0])
        p1, i1 = reseau(C1, a, a, 9, 9, 2.6, 2.4, r=0.035, marge=0.3)
        g2 = VGroup()
        n2 = 0
        for i in range(0, 19):
            for j in range(0, 19):
                p = C2 + np.array([i * a / 2, j * a / 2, 0])
                if i == 0 or j == 0:
                    g2.add(Dot(p, radius=0.022, color=GRILLE).set_opacity(0.6))
                    continue
                dedans = math.hypot(i, j) <= 16
                n2 += dedans
                g2.add(Dot(p, radius=0.03, color=NB if dedans else KC).set_opacity(1 if dedans else 0.45))
        n1 = 0
        for d, (i, j) in zip(p1, i1):
            if math.hypot(i, j) <= 8:
                d.set_color(NB)
                n1 += 1
        n1 = sum(1 for i in range(-9, 10) for j in range(-9, 10) if math.hypot(i, j) <= 8)
        c1 = Circle(radius=R, color=NB, stroke_width=2.5).move_to(C1)
        c2 = Arc(radius=R, start_angle=0, angle=PI / 2, color=NB, stroke_width=2.5).move_arc_center_to(C2)
        ax2 = VGroup(fleche(C2, C2 + RIGHT * 2.9, GRILLE, 2.5, 0.16), fleche(C2, C2 + UP * 2.9, GRILLE, 2.5, 0.16))
        self.p(FadeIn(p1), Create(c1), rt=1.0)
        self.p(FadeIn(ax2), FadeIn(g2), Create(c2), rt=1.0)
        r1 = row(tx("Périodique :", 24, WHITE), mx(r"%d\ \text{états}" % n1, NB, 36), buff=0.2)
        r2 = row(tx("Parois :", 24, WHITE), mx(r"%d\ \text{états}" % n2, NB, 36), buff=0.2)
        att = row(tx("Attendu :", 24, WHITE), mx(r"\frac{\pi R^2}{(2\pi/L)^2}\approx %d" % round(PI * 64), WHITE, 32), buff=0.2)
        col = VGroup(r1, r2, att).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        ajuster(col, 2.9)
        col.move_to([0, 0, 0]).align_to([3.75, 0, 0], LEFT).set_y(1.6)
        self.p(FadeIn(r1), FadeIn(r2), rt=0.6)
        self.dire("À gauche, le disque entier avec le pas 2π/L. À droite, avec les parois : un quart de disque, mais 4 fois plus de points par unité d'aire.",
                  lire=2.8)
        self.p(FadeIn(att), rt=0.6)
        self.dire("Même compte, aux points des bords près (ceux des axes sont exclus avec les parois). Ces écarts s'effacent pour une boîte macroscopique.",
                  lire=2.8)
        self.dire("En 3D : 8 fois plus dense, mais un huitième de l'espace. La densité d'états ne dépend pas des conditions aux limites.", lire=2.4)
        self.vider()

    # ---------------- 8. Retour au début ----------------
    def retour(self):
        x0, x1, y0, y1 = -5.8, -0.6, -1.2, 2.0
        boite = Rectangle(width=x1 - x0, height=y1 - y0, stroke_color=WHITE, stroke_width=3).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
        F = fronts(3 * 2 * PI / (x1 - x0), 2 * 2 * PI / (y1 - y0), (x0, x1, y0, y1), sw=2.6)
        self.p(Create(boite), FadeIn(F), rt=1.0)
        rp = repere((0, 4, 1), (0, 2.2, 1), 3.4, 1.8, [3.5, 1.0, 0], r"E", r"\rho", xticks=[1, 2, 3], yticks=[1, 2])
        courbe = rp[0].plot(lambda e: math.sqrt(e), x_range=[0, 4], color=NB, stroke_width=4)
        f = mx(r"\rho(E) = \frac{V\sqrt{2}\,m^{3/2}}{2\pi^2\hbar^3}\,E^{1/2}", NB, 40).move_to([3.4, -1.0, 0])
        self.p(FadeIn(rp), Create(courbe), Write(f), rt=1.2)
        self.dire("Retour à notre particule seule. Ses états sont des ondes planes, ses $\\vec k$ un réseau de pas $2\\pi/L$, compté par volume.",
                  lire=2.6)
        self.dire("Dans 1 cm³, à 300 K : $10^{13}$ états dans une fenêtre d'énergie imperceptible. C'est ce que résume $\\rho(E)$.", lire=2.4)
        self.vider()
