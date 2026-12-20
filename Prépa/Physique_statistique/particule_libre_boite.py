# =====================================================================
#  PRÉPA – Physique statistique : une particule libre dans une boîte, sa densité d'états.
#  (Diu et al., Éléments de physique statistique, chap. I, § III.B.2.a, notes 18 à 20.)
#  Vidéo autonome sous-titrée, sans son, ≈ 23 min (charte 3B1B v2, style-3b1b.md), en 5 parties (version 2, 20/12/2026) :
#  1. Un état, une onde : Schrödinger stationnaire (U = 0), onde plane et E = ħ²k²/2m, fonction d'onde complexe (partie réelle),
#     Born et normalisation (A = 1/√V), impulsion −iħ∇ et de Broglie, Heisenberg ; k·r = k r cos θ (projection, angle droit,
#     aiguille dans le plan complexe), fronts ⊥ k, λ = 2π/k.
#  2. L'énergie d'un état : énergie cinétique p²/2m, k et 2k (4E), évolution e^{−iEt/ħ}, ω = E/ħ, phase globale (« stationnaire »),
#     vitesse des fronts ≠ vitesse de la particule, E indépendante de la direction de k.
#  3. Conditions aux limites : vraies parois (φ = 0, sin(ℓπx/L), ℓ ≥ 1, −ℓ même état), onde stationnaire = deux ondes progressives,
#     conditions périodiques (copies, saut, anneau, e^{ikL} = 1), même nombre d'états en 1D, pourquoi le choix périodique ;
#     en 2D : factorisation, droites kx et ky permises, réseau = intersections, un état = un point, notation (ℓ).
#  4. L'espace des k : réseau qui se resserre, maille (côtés 2π/Lx, 2π/Ly), carte de l'énergie, 8 états de même énergie et leurs ondes,
#     niveaux et dégénérescence, ε0 pour un électron dans 1 cm, pourquoi k_BT, zoom ×10¹¹, fenêtre dE, δ0E.
#  5. Compter les états : une case par point, disque « pixelisé », ρ = pente de Φ(E), anneau déroulé (2πk dk), réseau 3D en perspective
#     (boule, coquille), dk/dE pente de k(E), anneaux d'égale aire, 1D/2D/3D et dimension d, formule (III.26), forme en ε0 et 10¹³ états,
#     comptage exact en 3D, parois ou périodique, somme sur les états → ∫ f ρ dE (f expliquée, facteur de Boltzmann), retour, à retenir.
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
#  Vidéo 1 / 3 : un état, une onde
# =====================================================================
def plie(x, a, b):
    """Position d'une bille qui rebondit entre a et b (repliement d'un mouvement uniforme)."""
    L = b - a
    u = (x - a) % (2 * L)
    return a + (u if u <= L else 2 * L - u)


class Partie1:

    # ---------------- 0. Le système et le but ----------------
    def systeme(self):
        self.partie("1 · Un état, une onde")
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
        self.dire("Sans spin : sinon chaque état compterait 2s + 1 fois (2 fois pour un électron). On l'oublie ici pour ne garder que le mouvement.",
                  lire=2.4)
        fV = mx(r"V = L_x\,L_y\,L_z", WHITE, 44).move_to([3.6, 2.1, 0])
        self.p(Write(fV), rt=0.8)
        self.dire("La boîte est macroscopique : son volume V se mesure en cm³. Un seul constituant, mais c'est la taille de la boîte qui compte ici.",
                  lire=2.4)
        but = VGroup(mx(r"\rho(E)\,\mathrm{d}E", NB, 44), tx("= nombre d'états d'énergie", 24, WHITE),
                     tx("comprise entre E et E + dE", 24, WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.6, 0.75, 0])
        self.p(FadeIn(but, shift=UP * 0.1), rt=0.8)
        self.dire("Le but de cette vidéo : compter les états quantiques de cette particule dont l'énergie est comprise entre E et E + dE.",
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
        self.dire("Image classique : une bille qui rebondit. En mécanique quantique, la particule est décrite par une fonction d'onde complexe $\\varphi(\\vec r)$.",
                  lire=2.6)
        # équation de Schrödinger stationnaire
        xc = 3.75
        s1 = mx(r"-\frac{\hbar^2}{2m}\,\Delta\varphi + U\varphi = E\,\varphi", WHITE, 40)
        s2 = mx(r"-\frac{\hbar^2}{2m}\,\Delta\varphi = E\,\varphi", WHITE, 40)
        s3 = mx(r"\Delta\, e^{i\vec k\cdot\vec r} = -k^2\, e^{i\vec k\cdot\vec r}", KC, 40)
        s4 = mx(r"E = \frac{\hbar^2 k^2}{2m}", EN, 50)
        VGroup(s1, s3, s4).arrange(DOWN, buff=0.6).move_to([xc, 0.6, 0])
        s2.move_to(s1)
        self.p(Write(s1), rt=1.2)
        self.dire("Un état stationnaire est un état d'énergie E bien définie : sa fonction d'onde vérifie l'équation de Schrödinger indépendante du temps.",
                  lire=2.6)
        self.designer(s1)
        self.dire("Δ est le laplacien (somme des dérivées secondes), U l'énergie potentielle. Dans la boîte, la particule est libre : U = 0.", lire=2.4)
        self.p(FadeTransform(s1, s2), rt=1.0)
        self.p(Write(s3), rt=1.0)
        self.dire("Essayons une onde plane $e^{i\\vec k\\cdot\\vec r}$ : chaque dérivée seconde fait sortir un facteur $(ik_x)^2$, $(ik_y)^2$ ou $(ik_z)^2$.",
                  lire=2.6)
        self.p(Write(s4), rt=1.0)
        c4 = self.encadre(s4)
        self.dire("Elle est solution, avec $E = \\hbar^2k^2/2m$ : voici les états stationnaires de la particule libre, et leur énergie.", lire=2.4)
        self.sortir(s2, s3, s4, c4, rt=0.6)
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
        f_phi = mx(r"\varphi_{\vec k}(\vec r) = A\,e^{\,i\vec k\cdot\vec r}", WHITE, 46).move_to([xc, 2.1, 0])
        f_re = mx(r"e^{i\theta} = \cos\theta + i\,\sin\theta", WHITE, 38).next_to(f_phi, DOWN, buff=0.5)
        self.p(Write(f_phi), GrowArrow(fk), FadeIn(lk), rt=1.2)
        self.dire("Voici l'onde plane dans la boîte. Mais $\\varphi$ est complexe, et on ne peut pas dessiner un nombre complexe en chaque point.",
                  lire=2.4)
        self.p(Write(f_re), rt=1.0)
        self.dire("On dessine sa partie réelle, $\\cos(\\vec k\\cdot\\vec r)$ : les traits bleus sont ses crêtes (cos = 1), les traits pâles ses creux (cos = −1).",
                  lire=2.8)
        self.sortir(f_re, rt=0.5)
        T = always_redraw(teinte)
        f_mod = mx(r"|\varphi(\vec r)|^2\,\mathrm{d}V = \text{proba. d'être dans } \mathrm{d}V", WHITE, 34).next_to(f_phi, DOWN, buff=0.5)
        ajuster(f_mod, 6.0)
        f_norm = mx(r"\int_V |\varphi|^2\,\mathrm{d}V = |A|^2\,V = 1 \ \Rightarrow\ A = \frac{1}{\sqrt V}", WHITE, 36).next_to(f_mod, DOWN, buff=0.45)
        ajuster(f_norm, 6.0)
        self.p(Write(f_mod), rt=1.0)
        self.dire("Interprétation de Born : $|\\varphi|^2\\,\\mathrm{d}V$ est la probabilité de trouver la particule dans le petit volume dV.", lire=2.4)
        self.p(FadeIn(T), rt=0.8)
        self.dire("Ici $|\\varphi|^2 = |A|^2$ est le même partout (teinte uniforme) : la particule a la même probabilité d'être n'importe où dans la boîte.",
                  lire=2.6)
        self.p(Write(f_norm), rt=1.2)
        self.dire("La particule est forcément quelque part : la probabilité totale vaut 1. D'où $A = 1/\\sqrt{V}$.", lire=2.2)
        nV = Nombre(1.0, num_decimal_places=2, font_size=34, color=WHITE)
        nP = Nombre(1.0, num_decimal_places=2, font_size=34, color=WHITE)
        lV = row(mx(r"V\ \times", WHITE, 34), nV, buff=0.12)
        lP = row(mx(r"|\varphi|^2\ \times", WHITE, 34), nP, buff=0.12)
        info = VGroup(lV, lP).arrange(RIGHT, buff=0.8).next_to(f_norm, DOWN, buff=0.5)
        nV.add_updater(lambda m: m.set_value(ech.get_value() ** 2))
        nP.add_updater(lambda m: m.set_value(1 / ech.get_value() ** 2))
        C = always_redraw(cadre)
        self.remove(boite)
        self.add(C)
        self.p(FadeIn(lV), FadeIn(lP), FadeOut(fk), FadeOut(lk), rt=0.8)
        self.dire("Agrandissons la boîte : la densité de probabilité diminue comme 1/V, mais la probabilité totale reste égale à 1.", lire=0.6)
        self.p(ech.animate.set_value(1.25), rt=4.0)
        self.pause(1.0)
        self.p(ech.animate.set_value(1.0), rt=2.0)
        for m in (nV, nP):
            m.clear_updaters()
        self.sortir(f_mod, f_norm, lV, lP, rt=0.6)
        # impulsion et Heisenberg
        d1 = mx(r"\hat{\vec p} = -i\hbar\,\vec\nabla", WHITE, 38)
        d2 = mx(r"-i\hbar\,\vec\nabla\, e^{i\vec k\cdot\vec r} = \hbar\vec k\; e^{i\vec k\cdot\vec r}", WHITE, 38)
        d3 = mx(r"\vec p = \hbar\vec k \qquad \Delta p = 0", WHITE, 40)
        dd = VGroup(d1, d2, d3).arrange(DOWN, buff=0.45).next_to(f_phi, DOWN, buff=0.55)
        ajuster(dd, 6.0)
        self.p(Write(d1), rt=0.8)
        self.dire("L'impulsion est représentée par l'opérateur $-i\\hbar\\vec\\nabla$. L'onde plane en est un état propre, de valeur propre $\\hbar\\vec k$.",
                  lire=2.6)
        self.p(Write(d2), rt=1.0)
        self.p(Write(d3), rt=0.8)
        self.dire("Dans cet état, l'impulsion vaut exactement $\\hbar\\vec k$ (relation de de Broglie, $p = h/\\lambda$) : aucune incertitude.",
                  lire=2.4)
        self.dire("Heisenberg ($\\Delta x\\,\\Delta p \\geq \\hbar/2$) impose alors une position totalement indéterminée : c'est la teinte uniforme.",
                  lire=2.6)
        self.dire("Tout l'inverse de la bille, dont on connaît à chaque instant la position et la vitesse.", lire=2.0)
        self.vider()

    # ---------------- 2. Ce que veut dire k · r ----------------
    def k_scalaire_r(self):
        O = np.array([-4.6, -1.4, 0.0])
        zone = (-6.6, 0.6, -2.3, 2.85)
        th = ValueTracker(25 * DEGREES)
        kk = ValueTracker(2.6)
        sp = ValueTracker(0.0)      # déplacement perpendiculaire à k
        sl = ValueTracker(0.0)      # déplacement le long de k
        ph0 = ValueTracker(0.0)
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
        self.dire("Que veut dire $\\vec k\\cdot\\vec r$ dans l'exponentielle ? Prenons un vecteur $\\vec k$ (en bleu), et un point du plan repéré par $\\vec r$ depuis O.",
                  lire=1.0)
        pr = always_redraw(lambda: Dot(rpos(), radius=0.09, color=WHITE))
        fr = always_redraw(lambda: fleche(O, rpos(), WHITE, 3, 0.16))
        lr = always_redraw(lambda: contour(mx(r"\vec r", WHITE, 36)).next_to(rpos(), UP, buff=0.1))

        def pied():
            return O + float(np.dot(rpos() - O, u())) * u()

        def angle_theta():
            v = rpos() - O
            a_r = math.atan2(v[1], v[0])
            return VGroup(Arc(radius=0.55, start_angle=th.get_value(), angle=a_r - th.get_value(), arc_center=O, color=WHITE, stroke_width=2),
                          contour(mx(r"\theta", WHITE, 30)).move_to(O + 0.85 * np.array([math.cos((a_r + th.get_value()) / 2),
                                                                                           math.sin((a_r + th.get_value()) / 2), 0])))

        def angle_droit():
            P_ = pied()
            h = float(np.dot(rpos() - O, nperp()))
            if abs(h) < 0.3 or float(np.dot(rpos() - O, u())) < 0.3:
                return VMobject()
            s_ = 0.17
            a_ = P_ - u() * s_
            b_ = a_ + nperp() * s_ * np.sign(h)
            c_ = P_ + nperp() * s_ * np.sign(h)
            return VMobject(stroke_color=SOFT, stroke_width=2).set_points_as_corners([a_, b_, c_])
        proj = always_redraw(lambda: Line(O, pied(), color=ABSO, stroke_width=7))
        perp = always_redraw(lambda: DashedLine(rpos(), pied(), color=SOFT, stroke_width=2, dash_length=0.07))
        ang = always_redraw(angle_theta)
        adr = always_redraw(angle_droit)
        self.p(FadeIn(pr), GrowArrow(fr), FadeIn(lr), rt=0.8)
        self.p(Create(ang), rt=0.6)
        fps = mx(r"\vec k\cdot\vec r = k_x\,x + k_y\,y = k\,r\cos\theta", WHITE, 36).move_to([3.9, -1.45, 0])
        self.p(Write(fps), rt=1.0)
        self.dire("Rappel : $\\vec k\\cdot\\vec r = k_x x + k_y y = k\\,r\\cos\\theta$, où θ est l'angle entre les deux vecteurs.", lire=2.2)
        self.p(Create(perp), FadeIn(adr), Create(proj), rt=1.0)
        self.dire("Or $r\\cos\\theta$ est la projection de $\\vec r$ sur la direction de $\\vec k$ (en jaune), obtenue en abaissant la perpendiculaire.",
                  lire=2.6)
        self.dire("Donc $\\vec k\\cdot\\vec r$ = k × (projection de $\\vec r$ sur $\\vec k$). Seule compte cette projection.", lire=2.2)
        # aiguille de phase dans le plan complexe
        Cph = np.array([3.9, 1.05, 0.0])
        cercle = Circle(radius=1.0, color=SOFT, stroke_width=2).move_to(Cph)
        axes_c = VGroup(Line(Cph + LEFT * 1.25, Cph + RIGHT * 1.25, color=GRILLE, stroke_width=1.5),
                        Line(Cph + DOWN * 1.25, Cph + UP * 1.25, color=GRILLE, stroke_width=1.5))
        lab_c = VGroup(mx(r"\mathrm{Re}", SOFT, 24).next_to(Cph + RIGHT * 1.25, RIGHT, buff=0.08),
                       mx(r"\mathrm{Im}", SOFT, 24).next_to(Cph + UP * 1.25, UP, buff=0.05))
        aig = always_redraw(lambda: fleche(Cph, Cph + 0.95 * np.array([math.cos(phase()), math.sin(phase()), 0]), WHITE, 4, 0.18))
        titre_ph = mx(r"e^{\,i\vec k\cdot\vec r}", WHITE, 38).move_to([2.15, 2.05, 0])
        nph = Nombre(0.0, num_decimal_places=1, font_size=32, color=WHITE)
        lph = row(mx(r"\vec k\cdot\vec r =", WHITE, 32), nph, mx(r"\mathrm{rad}", UNIT, 28), buff=0.12).next_to(cercle, DOWN, buff=0.45)
        nph.add_updater(lambda m: m.set_value(phase()))
        self.p(Create(axes_c), FadeIn(lab_c), Create(cercle), FadeIn(aig), FadeIn(titre_ph), FadeIn(lph), rt=1.0)
        self.dire("$e^{i\\vec k\\cdot\\vec r}$ est un nombre complexe de module 1 : un point du cercle unité, d'angle $\\vec k\\cdot\\vec r$. C'est la phase de l'onde en ce point.",
                  lire=2.8)
        self.dire("Déplaçons le point perpendiculairement à $\\vec k$ : la projection ne change pas, l'aiguille non plus.", lire=0.4)
        self.p(sp.animate.set_value(1.6), rt=2.5)
        self.p(sp.animate.set_value(-0.6), rt=3.0)
        self.p(sp.animate.set_value(0.0), rt=1.5)
        self.dire("Le long de $\\vec k$, la projection grandit : l'aiguille tourne, d'un tour complet (2π) quand la projection augmente de $\\lambda = 2\\pi/k$.",
                  lire=0.4)
        lam = 2 * PI / 2.6
        self.p(sl.animate.set_value(lam), rt=5.0, rate_func=linear)
        self.pause(0.8)
        p_rep = r0 + lam * u()
        self.p(sl.animate.set_value(0.0), rt=2.0)
        a_lam = BraceBetweenPoints(O + u() * float(np.dot(r0 - O, u())), O + u() * float(np.dot(p_rep - O, u())), direction=-nperp(), color=SOFT)
        l_lam = mx(r"\lambda", SOFT, 34).move_to(a_lam.get_center() - nperp() * 0.45)
        self.p(FadeIn(a_lam), FadeIn(l_lam), rt=0.6)
        iso = always_redraw(lambda: Line(*segment_dans_rect((u()[0], u()[1]), float(np.dot(rpos() - O, u())), O, *zone),
                                         color=ABSO, stroke_width=3))
        self.p(Create(iso), rt=0.8)
        self.dire("Tous les points qui ont la même projection, donc la même phase, forment une droite perpendiculaire à $\\vec k$ (un plan en 3D) : un front d'onde.",
                  lire=0.4)
        self.p(sp.animate.set_value(1.5), rt=2.0)
        self.p(sp.animate.set_value(0.0), rt=1.5)
        F = always_redraw(lambda: fronts(kk.get_value() * math.cos(th.get_value()), kk.get_value() * math.sin(th.get_value()),
                                         zone, O=(O[0], O[1]), phi=ph0.get_value(), sw=2.6))
        self.p(FadeIn(F, lag_ratio=0.1), rt=1.4)
        self.dire("Les crêtes (phase multiple de 2π) sont parallèles et espacées de λ : voilà l'onde plane $e^{i\\vec k\\cdot\\vec r}$, dessinée.", lire=2.2)
        nph.clear_updaters()
        self.sortir(pr, fr, lr, proj, perp, iso, a_lam, l_lam, ang, adr, cercle, axes_c, lab_c, aig, titre_ph, lph, fps, rt=0.8)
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
        for m in (nk, nl):
            m.clear_updaters()
        self.vider()

    # ---------------- 2bis. Ce que veut dire l'énergie ----------------
    def energie_onde(self):
        self.partie("2 · L'énergie d'un état")
        f1 = mx(r"\vec p = \hbar\vec k", WHITE, 46)
        f2 = mx(r"E = \frac{p^2}{2m} = \frac{\hbar^2k^2}{2m}", EN, 54)
        f3 = mx(r"\text{comme une bille de vitesse } v = \frac{\hbar k}{m}", WHITE, 38)
        VGroup(f1, f2, f3).arrange(DOWN, buff=0.5).move_to([0, 0.6, 0])
        self.p(Write(f1), rt=0.8)
        self.dire("On a trouvé $E = \\hbar^2k^2/2m$. Que représente cette énergie ? Dans la boîte U = 0 : c'est uniquement de l'énergie cinétique.",
                  lire=2.4)
        self.p(Write(f2), rt=1.0)
        self.p(FadeIn(f3, shift=UP * 0.1), rt=0.6)
        self.dire("Avec $p = \\hbar k$, c'est $p^2/2m$ : l'énergie cinétique d'une bille de masse m et de vitesse $v = p/m = \\hbar k/m$.", lire=2.4)
        self.vider()
        W, H = 4.0, 2.4
        cg, cd = np.array([-3.4, 1.0, 0.0]), np.array([3.4, 1.0, 0.0])
        rg = (cg[0] - W / 2, cg[0] + W / 2, cg[1] - H / 2, cg[1] + H / 2)
        rd = (cd[0] - W / 2, cd[0] + W / 2, cd[1] - H / 2, cd[1] + H / 2)
        k1, om = 3.0, 2 * PI / 8
        t = ValueTracker(0.0)
        th = ValueTracker(0.0)
        bg = Rectangle(width=W, height=H, stroke_color=WHITE, stroke_width=3, fill_color=KC, fill_opacity=0.12).move_to(cg)
        bd = Rectangle(width=W, height=H, stroke_color=WHITE, stroke_width=3, fill_color=KC, fill_opacity=0.12).move_to(cd)
        Fg = always_redraw(lambda: fronts(k1, 0, rg, O=(cg[0], cg[1]), phi=om * t.get_value(), sw=2.6))
        Fd = always_redraw(lambda: fronts(2 * k1 * math.cos(th.get_value()), 2 * k1 * math.sin(th.get_value()), rd, O=(cd[0], cd[1]),
                                          phi=4 * om * t.get_value(), sw=2.6))
        lg = MathTex(r"k", r",\quad", r"E", font_size=40).next_to(bg, UP, buff=0.2)
        ld = MathTex(r"2k", r",\quad", r"4E", font_size=40).next_to(bd, UP, buff=0.2)
        for l in (lg, ld):
            l[0].set_color(KC)
            l[2].set_color(EN)
        self.p(FadeIn(bg), FadeIn(bd), FadeIn(Fg), FadeIn(Fd), FadeIn(lg[0]), FadeIn(ld[0]), rt=1.0)
        self.dire("À gauche, une onde plane de vecteur d'onde k. À droite, des fronts 2 fois plus serrés : 2k.", lire=2.0)
        self.p(FadeIn(lg[1:]), FadeIn(ld[1:]), rt=0.6)
        self.dire("Impulsion 2 fois plus grande, donc énergie 4 fois plus grande : E varie comme k².", lire=2.0)
        yph = -1.15
        Cg, Cd = np.array([cg[0], yph, 0]), np.array([cd[0], yph, 0])
        cerc = VGroup(Circle(radius=0.6, color=SOFT, stroke_width=2).move_to(Cg), Circle(radius=0.6, color=SOFT, stroke_width=2).move_to(Cd))
        ag = always_redraw(lambda: fleche(Cg, Cg + 0.56 * np.array([math.cos(-om * t.get_value()), math.sin(-om * t.get_value()), 0]), WHITE, 4, 0.16))
        ad = always_redraw(lambda: fleche(Cd, Cd + 0.56 * np.array([math.cos(-4 * om * t.get_value()), math.sin(-4 * om * t.get_value()), 0]),
                                          WHITE, 4, 0.16))
        lw = VGroup(mx(r"\omega", EN, 34).next_to(cerc[0], RIGHT, buff=0.3), mx(r"4\,\omega", EN, 34).next_to(cerc[1], RIGHT, buff=0.3))
        fw = VGroup(mx(r"\varphi(\vec r,t) = \varphi(\vec r)\,e^{-iEt/\hbar}", WHITE, 32), mx(r"\omega = \frac{E}{\hbar}", EN, 40))
        fw.arrange(DOWN, buff=0.3).move_to([0, yph - 0.05, 0])
        self.p(Create(cerc), FadeIn(ag), FadeIn(ad), FadeIn(lw), Write(fw), rt=1.0)
        self.dire("Et dans le temps ? Un état stationnaire évolue en $\\varphi(\\vec r)\\,e^{-iEt/\\hbar}$ (équation de Schrödinger dépendant du temps).",
                  lire=2.6)
        self.dire("La phase en chaque point tourne donc à la pulsation ω = E/ħ (relation de Planck-Einstein E = ħω). À droite, 4 fois plus vite.", lire=0.4)
        self.p(t.animate.set_value(8.0), rt=8.0, rate_func=linear)
        self.dire("Ce facteur est le même en tout point (phase globale) : $|\\varphi|^2$ et toute grandeur mesurable n'en dépendent pas. D'où « stationnaire ».",
                  lire=0.4)
        self.p(t.animate.set_value(14.0), rt=6.0, rate_func=linear)
        self.dire("Attention : les fronts avancent à ω/k = ħk/2m, la moitié de $v = \\hbar k/m$. Ce n'est pas la vitesse de la particule.", lire=0.4)
        self.p(t.animate.set_value(18.0), rt=4.0, rate_func=linear)
        self.dire("Une onde plane, uniforme dans toute la boîte, ne « transporte » pas la particule : sa vitesse v apparaît pour un paquet d'ondes (vitesse de groupe).",
                  lire=2.8)
        self.dire("Et E ne dépend que de la norme de $\\vec k$ : tournons l'onde de droite. Ses fronts gardent leur écart, sa phase son rythme.", lire=0.4)
        self.p(t.animate.set_value(24.0), th.animate.set_value(60 * DEGREES), rt=6.0, rate_func=linear)
        self.dire("Retenons : énergie grande = fronts serrés = phase qui tourne vite. La direction du mouvement, elle, ne change rien à l'énergie.",
                  lire=0.4)
        self.p(t.animate.set_value(28.0), rt=4.0, rate_func=linear)
        self.vider()

    # ---------------- 3a. La vraie boîte : fonction d'onde nulle aux parois ----------------
    def parois_reelles(self):
        self.partie("3 · Conditions aux limites")
        L, xa, y0, A = 5.0, -5.8, 0.6, 0.9
        murs = VGroup(Line([xa, y0 - 1.3, 0], [xa, y0 + 1.3, 0], color=WHITE, stroke_width=6),
                      Line([xa + L, y0 - 1.3, 0], [xa + L, y0 + 1.3, 0], color=WHITE, stroke_width=6),
                      Line([xa, y0, 0], [xa + L, y0, 0], color=GRILLE, stroke_width=2))
        hach = VGroup(*[Line([xa - 0.18, y0 - 1.2 + 0.25 * q, 0], [xa, y0 - 1.05 + 0.25 * q, 0], color=SOFT, stroke_width=2) for q in range(10)],
                      *[Line([xa + L, y0 - 1.2 + 0.25 * q, 0], [xa + L + 0.18, y0 - 1.05 + 0.25 * q, 0], color=SOFT, stroke_width=2) for q in range(10)])
        l0 = mx("0", SOFT, 28).next_to([xa, y0 - 1.3, 0], DOWN, buff=0.12)
        lL = mx("L", SOFT, 28).next_to([xa + L, y0 - 1.3, 0], DOWN, buff=0.12)
        self.p(Create(murs), FadeIn(hach), FadeIn(l0), FadeIn(lL), rt=1.0)
        self.dire("Il reste à dire ce qui se passe aux parois. Commençons par la vraie boîte, en 1D : deux parois infranchissables, en 0 et en L.",
                  lire=2.4)
        f1 = mx(r"\varphi(0) = \varphi(L) = 0", WHITE, 44)
        f2 = mx(r"\varphi(x) = A\,\sin(kx)", WHITE, 44)
        f3 = mx(r"\sin(kL) = 0\ \Leftrightarrow\ k = \ell\,\frac{\pi}{L},\quad \ell = 1, 2, 3\dots", KC, 40)
        col = VGroup(f1, f2, f3).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        ajuster(col, 6.3)
        col.move_to([0, 0, 0]).align_to([0.2, 0, 0], LEFT).set_y(0.8)
        self.p(Write(f1), rt=1.0)
        self.dire("La particule ne peut pas être hors de la boîte : φ = 0 dehors. Comme la fonction d'onde est continue, elle s'annule sur les parois.",
                  lire=2.6)
        lt = ValueTracker(1.0)
        tt = ValueTracker(0.0)

        def corde():
            l = lt.get_value()
            pts = [[xa + L * i / 160, y0 + A * math.sin(l * PI * i / 160) * math.cos(tt.get_value()), 0] for i in range(161)]
            m = VMobject(stroke_color=KC, stroke_width=4)
            m.set_points_smoothly(pts)
            return m
        Co = always_redraw(corde)
        self.p(Create(Co), Write(f2), rt=1.0)
        self.dire("Les solutions de $-\\hbar^2\\varphi''/2m = E\\varphi$ qui s'annulent en 0 sont des sinus : des ondes stationnaires, comme une corde de guitare.",
                  lire=0.6)
        self.p(tt.animate.set_value(4 * PI), rt=4.0, rate_func=linear)
        self.p(Write(f3), rt=1.0)
        self.dire("Pour s'annuler aussi en L, il faut un nombre entier de demi-longueurs d'onde dans la boîte : $kL = \\ell\\pi$.", lire=0.4)
        lab = always_redraw(lambda: contour(mx(r"\ell = %d" % round(lt.get_value()), KC, 32)).move_to([xa + L / 2, y0 + 1.6, 0]))
        self.add(lab)
        for l in (2, 3):
            self.p(tt.animate.set_value(tt.get_value() + PI / 2), rt=0.5, rate_func=linear)     # corde à plat : on change de mode
            lt.set_value(l)
            self.p(tt.animate.set_value(tt.get_value() + 4 * PI - PI / 2), rt=3.0, rate_func=linear)
        self.dire("Pourquoi pas ℓ = 0 ? φ serait nulle partout : pas de particule. Et −ℓ donne −sin : la même fonction au signe près.",
                  lire=2.6)
        self.dire("Or deux fonctions d'onde proportionnelles décrivent le même état (seul $|\\varphi|^2$ compte). Donc seulement ℓ = 1, 2, 3…", lire=2.6)
        self.vider()
        # une onde stationnaire = deux ondes progressives
        f4 = mx(r"\sin(kx) = \frac{e^{ikx} - e^{-ikx}}{2i}", WHITE, 46).move_to([3.2, 2.35, 0])
        k3 = 3 * PI / L
        rangs = [1.75, 0.35, -1.25]
        tt.set_value(0.0)

        def onde_row(y, sgn, c, op=1.0):
            def f():
                if sgn == 0:
                    vals = [math.sin(k3 * L * i / 160) * math.cos(tt.get_value()) for i in range(161)]
                else:
                    vals = [0.5 * math.sin(k3 * L * i / 160 - sgn * tt.get_value()) for i in range(161)]
                pts = [[xa + L * i / 160, y + 0.55 * v, 0] for i, v in enumerate(vals)]
                m = VMobject(stroke_color=c, stroke_width=3.5, stroke_opacity=op)
                m.set_points_smoothly(pts)
                return m
            return f
        cadres = VGroup(*[VGroup(Line([xa, y - 0.6, 0], [xa, y + 0.6, 0], color=WHITE, stroke_width=4),
                                 Line([xa + L, y - 0.6, 0], [xa + L, y + 0.6, 0], color=WHITE, stroke_width=4),
                                 Line([xa, y, 0], [xa + L, y, 0], color=GRILLE, stroke_width=1.5)) for y in rangs])
        W1 = always_redraw(onde_row(rangs[0], 1, KC))
        W2 = always_redraw(onde_row(rangs[1], -1, KC))
        W3 = always_redraw(onde_row(rangs[2], 0, KC))
        fl1 = fleche([xa + L + 0.3, rangs[0], 0], [xa + L + 1.1, rangs[0], 0], KC, 4, 0.18)
        fl2 = fleche([xa + L + 1.1, rangs[1], 0], [xa + L + 0.3, rangs[1], 0], KC, 4, 0.18)
        e1 = mx(r"e^{ikx}:\ +\hbar k", WHITE, 34).next_to(fl1, RIGHT, buff=0.2)
        e2 = mx(r"e^{-ikx}:\ -\hbar k", WHITE, 34).next_to(fl2, RIGHT, buff=0.2)
        e3 = tx("somme : onde stationnaire", 24, WHITE).next_to([xa + L + 0.3, rangs[2], 0], RIGHT, buff=0.0)
        self.p(Write(f4), rt=1.0)
        self.dire("Or $\\sin(kx) = (e^{ikx} - e^{-ikx})/2i$ : une onde stationnaire est la somme de deux ondes planes de sens opposés.", lire=1.0)
        self.p(FadeIn(cadres), Create(W1), Create(W2), Create(W3), GrowArrow(fl1), GrowArrow(fl2), FadeIn(e1), FadeIn(e2), FadeIn(e3), rt=1.2)
        self.p(tt.animate.set_value(6 * PI), rt=7.0, rate_func=linear)
        self.dire("Dans cet état, l'impulsion vaut +ħk ou −ħk : elle n'est pas définie. La particule va dans les deux sens, comme la bille qui rebondit.",
                  lire=0.4)
        self.p(tt.animate.set_value(10 * PI), rt=5.0, rate_func=linear)
        self.vider()

    # ---------------- 3b. Le choix des conditions périodiques ----------------
    def periodique(self):
        L, cx, y0, A = 5.0, -3.1, 1.0, 0.45
        xa = cx - L / 2
        kap = ValueTracker(1.35)        # k en unités de 2π/L
        pli = ValueTracker(0.0)         # 0 : segment droit ; 1 : anneau

        def P(s):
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
            if float(np.linalg.norm(a - b)) < 0.01:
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
        self.dire("Les physiciens préfèrent souvent un autre choix : les conditions aux limites périodiques. Ce qui sort d'un côté rentre par l'autre.",
                  lire=2.4)
        self.pause(2.0)
        bille.clear_updaters()
        self.remove(tps)
        self.p(FadeOut(bille), rt=0.4)
        Wb = always_redraw(onde_boite)
        self.p(Create(Wb), rt=1.0)
        cadre_copie = DashedLine([xa + L, y0, 0], [xa + 2 * L, y0, 0], color=SOFT, stroke_width=2, dash_length=0.1)
        l2L = mx("2L", SOFT, 28).next_to([xa + 2 * L, y0, 0], DOWN, buff=0.15)
        Wc = always_redraw(onde_copie)
        S = always_redraw(saut)
        R = always_redraw(raccord)
        self.p(Create(cadre_copie), FadeIn(l2L), Create(Wc), rt=1.0)
        self.dire("On impose $\\varphi(x+L) = \\varphi(x)$ : la boîte est un morceau d'un milieu infini fait de copies identiques. Plus de paroi du tout.",
                  lire=2.6)
        self.p(FadeIn(S), FadeIn(R), rt=0.5)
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
        self.dire("La copie de droite commence comme la boîte. Ici k vaut 1,35 fois 2π/L : l'onde ne retombe pas sur son départ. Le saut (en rouge) est interdit.",
                  lire=2.6)
        permis = VGroup()

        def poser(l):
            d = Dot([xk0 + l * pas, ya, 0], radius=0.1, color=KC)
            lab = mx(r"\ell=%d" % l, KC, 26).next_to(d, UP, buff=0.32)
            permis.add(d)
            self.p(FadeIn(d, scale=0.4), FadeIn(lab), rt=0.5)
            return lab
        self.dire("Faisons varier k. Le saut se referme exactement quand $kL$ est un multiple de $2\\pi$ (point vert) : l'onde se raccorde.", lire=0.4)
        self.p(kap.animate.set_value(1.0), rt=2.5)
        poser(1)
        self.p(kap.animate.set_value(2.0), rt=4.0, rate_func=linear)
        poser(2)
        self.p(kap.animate.set_value(3.0), rt=4.0, rate_func=linear)
        poser(3)
        self.p(kap.animate.set_value(0.0), rt=3.0)
        poser(0)
        self.dire("Avec $k = 0$, l'onde est constante : elle se raccorde aussi. Et les ℓ négatifs ? Même raccord, onde qui avance dans l'autre sens.",
                  lire=0.6)
        for l in (-1, -2, -3):
            poser(l)
        self.p(kap.animate.set_value(2.0), rt=2.0)
        self.dire("Autre image : enroulons la boîte sur elle-même. Ses deux bouts deviennent le même point : un anneau, sans paroi.", lire=0.4)
        self.p(FadeOut(Wc), FadeOut(cadre_copie), FadeOut(l2L), FadeOut(l0), FadeOut(lL), rt=0.6)
        self.p(pli.animate.set_value(1.0), rt=3.0)
        self.p(kap.animate.set_value(2.5), rt=2.5)
        self.dire("Entre deux valeurs permises, l'onde se casse en faisant le tour : elle n'est pas définie sur l'anneau.", lire=1.0)
        self.p(kap.animate.set_value(3.0), rt=2.0)
        self.p(pli.animate.set_value(0.0), rt=2.0)
        acc = BraceBetweenPoints([xk0, ya - 0.1, 0], [xk0 + pas, ya - 0.1, 0], direction=DOWN, color=SOFT)
        lacc = mx(r"\frac{2\pi}{L}", SOFT, 30).next_to(acc, DOWN, buff=0.08)
        self.p(FadeOut(l0k), FadeOut(lkap), FadeIn(acc), FadeIn(lacc), rt=0.6)
        res0 = mx(r"e^{ik(x+L)} = e^{ikx}\ \Leftrightarrow\ e^{ikL} = 1", WHITE, 40)
        res = mx(r"k_x = \ell_x\,\frac{2\pi}{L_x}\,,\qquad \ell_x\in\mathbb{Z}", WHITE, 44)
        VGroup(res0, res).arrange(DOWN, buff=0.45).move_to([3.0, 1.1, 0])
        self.p(Write(res0), rt=1.0)
        self.dire("En équation : $e^{ik(x+L)} = e^{ikx}$ impose $e^{ikL} = 1$, c'est-à-dire kL multiple de 2π.", lire=2.2)
        self.p(Write(res), rt=1.0)
        self.encadre(res)
        self.dire("Les k permis sont les multiples entiers (positifs, nul ou négatifs) de 2π/L, et chaque état est une onde progressive.", lire=2.4)
        nkap.clear_updaters()
        self.vider()

    # ---------------- 3c. Les deux choix comptent le même nombre d'états ----------------
    def comparaison_1d(self):
        x0_, unite = -0.6, 0.42          # abscisse de k = 0 et longueur d'un pas π/L
        yp, yq = 1.5, -0.4
        K = ValueTracker(0.0)            # en unités de π/L

        def axe(y, gauche):
            return fleche([x0_ - (5.4 if gauche else 0.3), y, 0], [x0_ + 12.0 * unite + 0.6, y, 0], GRILLE, 2.5, 0.16)
        ax_p, ax_q = axe(yp, False), axe(yq, True)
        tp = tx("Parois : k = ℓπ/L, ℓ ≥ 1", 24, WHITE).next_to([x0_ - 5.5, yp, 0], UP, buff=0.35).align_to([x0_ - 5.5, 0, 0], LEFT)
        tq = tx("Périodique : k = 2ℓπ/L, ℓ entier relatif", 24, WHITE).next_to([x0_ - 5.5, yq, 0], UP, buff=0.35).align_to([x0_ - 5.5, 0, 0], LEFT)
        pp = VGroup(*[Dot([x0_ + n * unite, yp, 0], radius=0.07, color=KC) for n in range(1, 13)])
        pq = VGroup(*[Dot([x0_ + 2 * l * unite, yq, 0], radius=0.07, color=KC) for l in range(-6, 7)])
        o_p = Line([x0_, yp - 0.1, 0], [x0_, yp + 0.1, 0], color=GRILLE, stroke_width=2)
        o_q = Line([x0_, yq - 0.1, 0], [x0_, yq + 0.1, 0], color=GRILLE, stroke_width=2)
        lo = VGroup(mx("0", SOFT, 24).next_to(o_p, DOWN, buff=0.08), mx("0", SOFT, 24).next_to(o_q, DOWN, buff=0.08))
        self.p(GrowArrow(ax_p), GrowArrow(ax_q), FadeIn(o_p), FadeIn(o_q), FadeIn(lo), FadeIn(tp), FadeIn(tq), rt=1.0)
        self.p(LaggedStart(*[FadeIn(d, scale=0.5) for d in pp], lag_ratio=0.05), LaggedStart(*[FadeIn(d, scale=0.5) for d in pq], lag_ratio=0.05), rt=1.4)
        self.dire("Comparons les deux choix sur un même axe des k. Avec les parois : un pas π/L, mais seulement du côté positif.", lire=2.2)
        self.dire("En périodique : un pas 2 fois plus grand, 2π/L, mais des deux côtés (ondes vers la droite et vers la gauche).", lire=2.2)

        def bandes():
            k = K.get_value() * unite
            return VGroup(Rectangle(width=max(k, 0.001), height=0.5, stroke_width=0, fill_color=NB, fill_opacity=0.25)
                          .move_to([x0_ + k / 2, yp, 0]),
                          Rectangle(width=max(2 * k, 0.001), height=0.5, stroke_width=0, fill_color=NB, fill_opacity=0.25)
                          .move_to([x0_, yq, 0]))
        B = always_redraw(bandes)
        nP = Nombre(0, num_decimal_places=0, font_size=36, color=NB)
        nQ = Nombre(1, num_decimal_places=0, font_size=36, color=NB)
        cP = row(tx("états :", 24, WHITE), nP, buff=0.15).move_to([5.3, yp + 0.6, 0])
        cQ = row(tx("états :", 24, WHITE), nQ, buff=0.15).move_to([5.3, yq + 0.6, 0])
        nP.add_updater(lambda m: m.set_value(int(K.get_value() + 1e-9)))
        nQ.add_updater(lambda m: m.set_value(2 * int(K.get_value() / 2 + 1e-9) + 1))
        self.add(B)
        self.p(FadeIn(cP), FadeIn(cQ), rt=0.5)
        self.dire("Comptons les états de |k| inférieur à une valeur qui grandit (en rose) : dans les deux cas, on trouve presque le même nombre.", lire=0.4)
        self.p(K.animate.set_value(11.5), rt=8.0, rate_func=linear)
        fc = mx(r"N_{\text{parois}} \approx \frac{KL}{\pi} \approx N_{\text{périodique}}", WHITE, 40).move_to([0, -1.6, 0])
        self.p(Write(fc), rt=1.0)
        self.dire("Les niveaux ne sont pas les mêmes, mais le nombre d'états jusqu'à une énergie donnée est le même, à 1 près.", lire=2.4)
        self.dire("Cet écart vient des bords. Il ne grandit pas avec L, alors que le nombre d'états, lui, est proportionnel à L.", lire=2.4)
        for m in (nP, nQ):
            m.clear_updaters()
        self.vider()

    # ---------------- 3d. Pourquoi choisir les conditions périodiques ----------------
    def pourquoi_periodique(self):
        titre = tx("Pourquoi les conditions périodiques ?", 32, ABSO).move_to([0, 2.55, 0])
        self.p(FadeIn(titre), rt=0.6)
        raisons = [
            "1. Elles donnent le même nombre d'états par tranche d'énergie que les parois :\n    seuls les bords diffèrent, une fraction de l'ordre de surface / volume.",
            "2. Leurs états sont des ondes progressives : une impulsion ħk bien définie,\n    une direction de mouvement par état (ce qu'il faut pour un gaz).",
            "3. Aucun point n'est privilégié : la boîte est un morceau d'un milieu infini,\n    comme l'intérieur d'un grand échantillon, loin de ses parois.",
        ]
        items = VGroup(*[tx(r, 24, WHITE) for r in raisons]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        ajuster(items, 12.4)
        items.move_to([0, 0.0, 0])
        for k, it in enumerate(items):
            self.p(FadeIn(it, shift=UP * 0.1), rt=0.8)
            self.pause(3.2)
        self.dire("Ce qu'on cherche, ρ(E), est une propriété de volume : on a le droit de choisir la condition la plus commode.", lire=2.4)
        self.dire("Les parois réelles reviendront à la fin, pour vérifier en 2D et en 3D qu'elles donnent bien la même densité d'états.", lire=2.2)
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
        sep = mx(r"e^{i\vec k\cdot\vec r} = e^{ik_x x}\;e^{ik_y y}", WHITE, 40).move_to([cxm, 2.45, 0])
        self.p(Write(sep), rt=1.0)
        self.dire("L'onde plane se factorise : un facteur qui ne dépend que de x, un autre que de y. Chacun doit se raccorder dans sa direction.",
                  lire=2.6)
        f2 = VGroup(mx(r"k_x = \ell_x\,\frac{2\pi}{L_x}", KC, 38), mx(r"k_y = \ell_y\,\frac{2\pi}{L_y}", KC, 38)).arrange(RIGHT, buff=0.6)
        f2.move_to([cxm, 2.45, 0])
        self.p(FadeTransform(sep, f2), rt=1.0)
        C = np.array([3.4, 0.35, 0.0])
        axp, ayp = 2.6 / Lx, 2.6 / Ly
        rx, ry = 2.95, 2.5
        ak = axes_k(C, rx - 0.05, ry - 0.05)
        pts, idx = reseau(C, axp, ayp, 5, 3, rx, ry, r=0.055)
        self.p(FadeIn(ak), rt=0.6)
        self.dire("Plaçons les vecteurs d'onde possibles dans un plan abstrait, d'axes $k_x$ et $k_y$ : c'est l'espace des $\\vec k$, ce n'est pas la boîte.",
                  lire=2.6)
        verts = VGroup(*[DashedLine(C + np.array([i * axp, -ry + 0.15, 0]), C + np.array([i * axp, ry - 0.15, 0]), color=KC, stroke_width=1.5,
                                    dash_length=0.06).set_opacity(0.55 * opacite_bord(C + np.array([i * axp, 0, 0]), C, rx, 10, 0.9))
                         for i in range(-5, 6)])
        hors = VGroup(*[DashedLine(C + np.array([-rx + 0.15, j * ayp, 0]), C + np.array([rx - 0.15, j * ayp, 0]), color=KC, stroke_width=1.5,
                                   dash_length=0.06).set_opacity(0.55 * opacite_bord(C + np.array([0, j * ayp, 0]), C, 10, ry, 0.9))
                        for j in range(-3, 4)])
        self.p(LaggedStart(*[Create(l) for l in verts], lag_ratio=0.08), rt=1.6)
        self.dire("Les $k_x$ permis forment des droites verticales, espacées de $2\\pi/L_x$.", lire=1.6)
        self.p(LaggedStart(*[Create(l) for l in hors], lag_ratio=0.08), rt=1.4)
        self.dire("Les $k_y$ permis, des droites horizontales espacées de $2\\pi/L_y$.", lire=1.4)
        self.p(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.02), rt=1.6)
        self.dire("Un état doit vérifier les deux conditions : il est à une intersection. Les $\\vec k$ permis forment un réseau, un point par couple $(\\ell_x, \\ell_y)$.",
                  lire=2.8)
        self.p(verts.animate.set_opacity(0.12), hors.animate.set_opacity(0.12), rt=0.6)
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
        self.dire("Le livre note (ℓ) l'ensemble des nombres qui repèrent un état du système : ici, les 3 entiers $(\\ell_x, \\ell_y, \\ell_z)$.", lire=2.4)
        self.dire("Reste à les compter selon leur énergie.", lire=1.4)
        self.vider()


# =====================================================================
#  Vidéo 2 / 3 : l'espace des k et les niveaux d'énergie
# =====================================================================
def somme_3_carres(n):
    """Vrai si n est une somme de 3 carrés (Legendre : n n'est pas de la forme 4^a(8b+7))."""
    while n > 0 and n % 4 == 0:
        n //= 4
    return n % 8 != 7


HB, ME, LB, KB, TEMP = 1.055e-34, 9.11e-31, 1.00e-2, 1.38e-23, 300.0
EPS0 = 2 * math.pi ** 2 * HB ** 2 / (ME * LB ** 2)
KT = KB * TEMP
N0 = int(KT / EPS0)


class Partie2:

    # ---------------- 1. La boîte grandit, le réseau se resserre ----------------
    def agrandir(self):
        self.partie("4 · L'espace des k")
        Lxt, Lyt = ValueTracker(2.0), ValueTracker(2.0)
        Cb = np.array([-3.7, 0.2, 0.0])
        C = np.array([3.3, 0.2, 0.0])
        rx, ry, c0 = 3.05, 2.45, 2.4

        def boite():
            return Rectangle(width=Lxt.get_value(), height=Lyt.get_value(), stroke_color=WHITE, stroke_width=3).move_to(Cb)

        def points():
            ax_, ay_ = c0 / Lxt.get_value(), c0 / Lyt.get_value()
            g = VGroup()
            nx, ny = int(rx / ax_) + 1, int(ry / ay_) + 1
            for i in range(-nx, nx + 1):
                for j in range(-ny, ny + 1):
                    p = C + np.array([i * ax_, j * ay_, 0])
                    op = opacite_bord(p, C, rx, ry, 0.8)
                    if op > 0.02:
                        g.add(Dot(p, radius=0.05, color=KC).set_opacity(op))
            return g

        def maille():
            ax_, ay_ = c0 / Lxt.get_value(), c0 / Lyt.get_value()
            return Rectangle(width=ax_, height=ay_, stroke_color=ABSO, stroke_width=2.5).move_to(C + np.array([ax_ / 2, ay_ / 2, 0]))
        B = always_redraw(boite)
        P = always_redraw(points)
        ak = axes_k(C, rx - 0.05, ry - 0.05)
        aL = always_redraw(lambda: accolade(B, r"L_x", DOWN, SOFT, 30))
        aLy = always_redraw(lambda: accolade(B, r"L_y", LEFT, SOFT, 30))
        self.p(FadeIn(B), FadeIn(aL), FadeIn(aLy), FadeIn(ak), FadeIn(P), rt=1.0)
        nL = Nombre(1.0, num_decimal_places=2, font_size=34, color=WHITE)
        nA = Nombre(1.0, num_decimal_places=2, font_size=34, color=KC)
        lL = row(mx(r"L\ \times", WHITE, 34), nL, buff=0.12)
        lA = row(mx(r"\tfrac{2\pi}{L}\ \times", KC, 34), nA, buff=0.12)
        lect = VGroup(lL, lA).arrange(RIGHT, buff=0.8).move_to([-3.9, 2.75, 0])
        nL.add_updater(lambda m: m.set_value(Lxt.get_value() / 2.0))
        nA.add_updater(lambda m: m.set_value(2.0 / Lxt.get_value()))
        self.p(FadeIn(lect), rt=0.6)
        self.dire("Que devient le réseau quand la boîte grandit ? Le pas entre deux points vaut $2\\pi/L$ : il est inversement proportionnel à L.",
                  lire=0.6)
        self.p(Lxt.animate.set_value(4.0), Lyt.animate.set_value(4.0), rt=6.0)
        self.dire("Boîte 2 fois plus grande : points 2 fois plus serrés, donc 4 fois plus nombreux dans une même région (8 fois en 3D).", lire=2.4)
        self.dire("Pour une boîte macroscopique, le pas est minuscule : le réseau ressemble à un continuum. Mais chaque point reste un état distinct.",
                  lire=2.6)
        M = always_redraw(maille)
        self.p(Create(M), rt=0.6)
        fm = mx(r"\text{aire de la maille} = \frac{2\pi}{L_x}\cdot\frac{2\pi}{L_y} = \frac{(2\pi)^2}{L_xL_y}", WHITE, 34)
        fm.move_to([-3.5, 2.55, 0])
        nL.clear_updaters()
        nA.clear_updaters()
        self.p(FadeOut(lect), rt=0.4)
        self.dire("Si $L_y$ diffère de $L_x$, le réseau devient rectangulaire. La maille (en jaune) a pour aire $(2\\pi)^2/(L_xL_y)$.", lire=0.4)
        self.p(Lyt.animate.set_value(2.6), rt=3.0)
        ax_, ay_ = c0 / Lxt.get_value(), c0 / Lyt.get_value()
        ab = BraceBetweenPoints(C + DOWN * 0.03, C + RIGHT * ax_ + DOWN * 0.03, direction=DOWN, color=ABSO)
        lab_ab = contour(mx(r"\frac{2\pi}{L_x}", ABSO, 28)).next_to(ab, DOWN, buff=0.05)
        ad = BraceBetweenPoints(C + RIGHT * (ax_ + 0.03), C + RIGHT * (ax_ + 0.03) + UP * ay_, direction=RIGHT, color=ABSO)
        lab_ad = contour(mx(r"\frac{2\pi}{L_y}", ABSO, 28)).next_to(ad, RIGHT, buff=0.05)
        self.p(FadeIn(ab), FadeIn(lab_ab), FadeIn(ad), FadeIn(lab_ad), rt=0.8)
        self.dire("La maille est un rectangle de côtés $2\\pi/L_x$ et $2\\pi/L_y$ : un point du réseau à chaque coin.", lire=2.0)
        self.p(Write(fm), rt=1.0)
        f3 = mx(r"\text{en 3D : } \frac{2\pi}{L_x}\cdot\frac{2\pi}{L_y}\cdot\frac{2\pi}{L_z} = \frac{(2\pi)^3}{V}", WHITE, 34).move_to([-3.5, 2.55, 0])
        self.p(FadeOut(fm, shift=UP * 0.2), FadeIn(f3, shift=UP * 0.2), rt=1.0)
        self.dire("En 3D, la maille a pour volume $(2\\pi)^3/V$. Seul le volume de la boîte compte, pas sa forme : c'est ce qui servira au comptage.",
                  lire=2.6)
        self.vider()

    # ---------------- 2. L'énergie : la distance à l'origine ----------------
    def energie(self):
        C = np.array([-3.4, 0.2, 0.0])
        a = 0.5
        rx, ry = 3.0, 2.45
        ak = axes_k(C, rx - 0.05, ry - 0.05)
        pts, idx = reseau(C, a, a, 6, 5, rx, ry, r=0.055)
        self.p(FadeIn(ak), FadeIn(pts), rt=0.8)
        acc = BraceBetweenPoints(C + DOWN * 0.08, C + RIGHT * a + DOWN * 0.08, direction=DOWN, color=SOFT)
        lacc = contour(mx(r"\frac{2\pi}{L}", SOFT, 26)).next_to(acc, DOWN, buff=0.05)
        self.p(FadeIn(acc), FadeIn(lacc), rt=0.5)
        self.dire("Boîte carrée de côté L. Où lire l'énergie d'un état sur ce réseau ?", lire=1.6)
        e1 = mx(r"E = \frac{\hbar^2 k^2}{2m}", EN, 40)
        e2 = mx(r"k^2 = \left(\frac{2\pi}{L}\right)^2(\ell_x^2+\ell_y^2)", KC, 40)
        e3 = mx(r"E = \varepsilon_0\,(\ell_x^2+\ell_y^2)", EN, 46)
        e4 = mx(r"\varepsilon_0 = \frac{2\pi^2\hbar^2}{mL^2}", EN, 40)
        page = VGroup(e1, e2, VGroup(e3, e4).arrange(DOWN, buff=0.35)).arrange(DOWN, buff=0.45).move_to([3.4, 0.6, 0])
        self.p(Write(e1), rt=0.8)
        self.p(Write(e2), rt=0.8)
        self.dire("L'énergie ne dépend que de k, la distance du point à l'origine : $E = \\hbar^2k^2/2m$, avec $k^2 = (2\\pi/L)^2(\\ell_x^2+\\ell_y^2)$.",
                  lire=2.6)
        self.p(Write(e3), Write(e4), rt=1.0)
        cad = self.encadre(e3)
        self.dire("D'où $E = \\varepsilon_0\\,(\\ell_x^2+\\ell_y^2)$. En 3D, on ajoute $\\ell_z^2$, avec le même $\\varepsilon_0$.", lire=2.2)
        # cercles d'iso-énergie
        def sur_cercle(n):
            return [k for k, (i, j) in enumerate(idx) if i * i + j * j == n]
        self.sortir(e1, e2, rt=0.5)
        self.p(VGroup(e3, cad, e4).animate.move_to([3.4, 1.4, 0]), rt=0.6)
        # carte de l'énergie : le plan s'éclaircit en s'éloignant de O
        pas_c = 0.2
        carte = VGroup()
        for q in range(12):
            r0_, r1_ = q * pas_c, (q + 1) * pas_c
            f_ = ((r0_ + r1_) / 2 / 2.4) ** 2
            an = (Circle(radius=r1_, stroke_width=0) if q == 0 else Annulus(inner_radius=r0_, outer_radius=r1_, stroke_width=0))
            carte.add(an.set_fill(EN, opacity=0.04 + 0.32 * f_).move_to(C))
        carte.set_z_index(-1)
        self.p(FadeIn(carte, lag_ratio=0.1), rt=1.4)
        self.dire("Colorons le plan selon l'énergie : plus on s'éloigne de O, plus E est grande. Les cercles centrés en O sont des lignes d'égale énergie.",
                  lire=2.6)
        self.sortir(e3, cad, e4, rt=0.5)
        cercle5 = Circle(radius=math.sqrt(5) * a, color=EN, stroke_width=3).move_to(C)
        self.p(Create(cercle5), rt=1.0)
        self.p(*[pts[k].animate.set_color(EN).scale(1.6) for k in sur_cercle(5)], rt=0.8)
        g5 = contour(mx(r"8\ \text{états}", EN, 32)).next_to(cercle5, UR, buff=-0.05)
        self.p(FadeIn(g5), rt=0.5)
        self.dire("Même distance, même énergie : les points sur un cercle centré en O sont des états d'énergie égale. Sur ce cercle-ci, 8 états.",
                  lire=2.6)
        self.degenerescence(C, a, idx, pts, sur_cercle(5))
        self.p(FadeOut(cercle5), FadeOut(g5), FadeOut(carte), *[pts[k].animate.set_color(KC).scale(1 / 1.6) for k in sur_cercle(5)], rt=0.6)
        # diagramme des niveaux
        X0, Y0, h = 1.35, -2.05, 0.29
        nmax = 13
        axeE = fleche([X0, Y0 - 0.1, 0], [X0, Y0 + h * nmax + 0.45, 0], GRILLE, 2.5, 0.16)
        lE = mx(r"E/\varepsilon_0", SOFT, 28).next_to(axeE.get_end(), RIGHT, buff=0.12)
        tks = VGroup(*[Line([X0 - 0.06, Y0 + h * n, 0], [X0 + 0.06, Y0 + h * n, 0], color=GRILLE, stroke_width=2) for n in range(nmax + 1)])
        self.p(GrowArrow(axeE), FadeIn(lE), FadeIn(tks), rt=0.8)
        niveaux = sorted(set(i * i + j * j for (i, j) in idx if i * i + j * j <= nmax))
        traits, nums = VGroup(), VGroup()
        for n in niveaux:
            traits.add(Line([X0 + 0.15, Y0 + h * n, 0], [X0 + 2.6, Y0 + h * n, 0], color=EN, stroke_width=2.5))
            nums.add(mx(str(n), SOFT, 20).next_to([X0, Y0 + h * n, 0], LEFT, buff=0.14))
        self.dire("Faisons tomber chaque point sur un axe des énergies, à la hauteur $\\ell_x^2+\\ell_y^2$ (en unités de $\\varepsilon_0$).", lire=0.6)
        copies = VGroup()
        for kn, n in enumerate(niveaux):
            ks = sur_cercle(n)
            cibles = [np.array([X0 + 0.32 + 0.24 * q, Y0 + h * n + 0.1, 0]) for q in range(len(ks))]
            cs = [pts[k].copy().set_opacity(1) for k in ks]
            self.p(Create(traits[kn]), FadeIn(nums[kn]),
                   *[cs[q].animate.move_to(cibles[q]).set_color(EN) for q in range(len(ks))], rt=0.8 if n < 6 else 0.6)
            copies.add(*cs)
        self.dire("Certains niveaux n'existent pas : aucun point n'a $\\ell_x^2+\\ell_y^2 = 3$, 6 ou 7. À petite échelle, le spectre est irrégulier.",
                  lire=2.6)
        i5 = niveaux.index(5)
        rect5 = SurroundingRectangle(VGroup(traits[i5], *[c for c in copies if abs(c.get_center()[1] - (Y0 + h * 5 + 0.1)) < 0.01]),
                                     color=ABSO, buff=0.08, stroke_width=2)
        self.p(Create(rect5), rt=0.6)
        self.dire("Un niveau (un trait) peut contenir plusieurs états (des points) : c'est sa dégénérescence, ici g = 8.", lire=2.2)
        self.dire("Attention : la densité d'états $\\rho(E)$ compte les états, pas les niveaux.", lire=2.0)
        self.vider()

    # ---------------- À quoi ressemblent des états de même énergie ----------------
    def degenerescence(self, C, a, idx, pts, ks):
        etats = sorted([idx[k] for k in ks], key=lambda ij: math.atan2(ij[1], ij[0]) % (2 * PI))
        cote, ecart = 1.3, 0.25
        xs = [0.55 + cote / 2 + q * (cote + ecart) for q in range(4)]
        ys = [1.75, -0.1]
        ph = ValueTracker(0.0)
        boites, ondes, fl, labs = VGroup(), VGroup(), VGroup(), VGroup()
        for q, (lx, ly) in enumerate(etats):
            c_ = np.array([xs[q % 4], ys[q // 4], 0.0])
            rect = (c_[0] - cote / 2, c_[0] + cote / 2, c_[1] - cote / 2, c_[1] + cote / 2)
            kx, ky = lx * 2 * PI / cote, ly * 2 * PI / cote
            boites.add(Square(side_length=cote, stroke_color=WHITE, stroke_width=2.5).move_to(c_))
            ondes.add(always_redraw(lambda kx=kx, ky=ky, rect=rect, c_=c_: fronts(kx, ky, rect, O=(c_[0], c_[1]), phi=ph.get_value(), sw=2.2)))
            u = np.array([lx, ly, 0.0]) / math.hypot(lx, ly)
            fl.add(contour(fleche(c_ - u * 0.35, c_ + u * 0.35, WHITE, 4, 0.15), 3))
            labs.add(mx(r"(%d,\,%d)" % (lx, ly), EN, 26).next_to(boites[-1], UP, buff=0.12))
        self.dire("À quoi ressemblent ces 8 états de même énergie ? Voici l'onde de chacun, dans la boîte.", lire=0.4)
        cible = {idx[k]: k for k in ks}
        for q in range(8):
            k = cible[etats[q]]
            self.p(Indicate(pts[k], color=ABSO, scale_factor=1.8), FadeIn(boites[q]), FadeIn(ondes[q]), FadeIn(labs[q]), rt=0.6)
        self.p(LaggedStart(*[GrowArrow(f) for f in fl], lag_ratio=0.1), rt=1.0)
        self.dire("Même écart entre les fronts dans les 8 boîtes : même norme de $\\vec k$, donc même énergie. Seule la direction de $\\vec k$ change.",
                  lire=2.6)
        self.dire("Faisons tourner le temps : les 8 ondes avancent au même rythme, chacune dans sa direction.", lire=0.4)
        self.p(ph.animate.set_value(6 * PI), rt=6.0, rate_func=linear)
        self.dire("(1, 2) et (−1, −2) ont les mêmes fronts, mais avancent en sens opposés : ce sont deux états différents.", lire=0.4)
        self.p(ph.animate.set_value(10 * PI), rt=4.0, rate_func=linear)
        self.dire("Un niveau dégénéré, c'est cela : plusieurs façons de se déplacer avec la même énergie. En 3D, (1, 0, 0) en a déjà 6 : ±x, ±y, ±z.",
                  lire=2.8)
        for o in ondes:
            o.clear_updaters()
        self.sortir(boites, ondes, fl, labs, rt=0.6)

    # ---------------- 3. Ordre de grandeur de ε0 ----------------
    def ordre_grandeur(self):
        self.dire("Combien vaut $\\varepsilon_0$ ? Prenons un électron dans une boîte cubique de 1 cm de côté.", lire=1.6)
        d1 = MathTex(r"m = ", r"9{,}11\times10^{-31}\ \mathrm{kg}", font_size=32)
        d2 = MathTex(r"L = 1{,}00\ \mathrm{cm} = ", r"1{,}00\times10^{-2}\ \mathrm{m}", font_size=32)
        d3 = MathTex(r"\hbar = ", r"1{,}055\times10^{-34}\ \mathrm{J\cdot s}", font_size=32)
        dons = VGroup(d1, d2, d3).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        cad_d = SurroundingRectangle(dons, color=SOFT, buff=0.25, corner_radius=0.12, stroke_width=1.5)
        tit = tx("Données (électron, boîte cubique)", 18, SOFT).next_to(cad_d, UP, buff=0.1).align_to(cad_d, LEFT)
        carte = VGroup(tit, cad_d, dons)
        carte.move_to([0, 0, 0]).to_edge(LEFT, buff=0.6).set_y(1.6)
        self.p(FadeIn(carte), rt=0.8)
        E = mx(r"\varepsilon_0 = \frac{2\pi^2\hbar^2}{mL^2}", EN, 46)
        AN = MathTex(r"\varepsilon_0 = \frac{2\pi^2\times(", r"1{,}055\times10^{-34}\ \mathrm{J\cdot s}", r")^2}{",
                     r"9{,}11\times10^{-31}\ \mathrm{kg}", r"\times(", r"1{,}00\times10^{-2}\ \mathrm{m}", r")^2}", font_size=36)
        AN[0][0:2].set_color(EN)
        R = MathTex(r"\varepsilon_0 = ", r"2{,}41\times10^{-33}\ \mathrm{J}", font_size=46)
        R[0][0:2].set_color(EN)
        R[1].set_color(RES)
        page = VGroup(E, AN, R).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        x_g = carte.get_right()[0] + 0.6
        ajuster(page, 6.7 - x_g, 5.0)
        page.move_to([0, 0, 0]).align_to([x_g, 0, 0], LEFT).align_to([0, 2.35, 0], UP)
        lab_e = tx("Expression littérale", 16, OR).next_to(E, UP, buff=0.25).align_to(E, LEFT)
        self.p(FadeIn(lab_e), Write(E), rt=1.0)
        cE = self.encadre(E)
        lab_a = tx("Application numérique", 16, SOFT).next_to(AN, UP, buff=0.25).align_to(AN, LEFT)
        self.p(FadeIn(lab_a), Write(AN[0]), Write(AN[2]), Write(AN[4]), Write(AN[6]), rt=1.0)
        self.p(TransformFromCopy(d3[1], AN[1], path_arc=-60 * DEGREES), rt=0.9)
        self.p(TransformFromCopy(d1[1], AN[3], path_arc=-60 * DEGREES), rt=0.9)
        self.p(TransformFromCopy(d2[1], AN[5], path_arc=-60 * DEGREES), rt=0.9)
        self.p(Write(R), rt=1.0)
        gl = self.briller(R[1])
        self.dire("Résultat : $\\varepsilon_0 = 2{,}41\\times10^{-33}$ J, soit $1{,}5\\times10^{-14}$ eV. Comparons à l'énergie d'agitation thermique.", lire=2.4)
        self.vider(garder=())
        K1 = MathTex(r"k_BT = ", r"1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", r"\times", r"300\ \mathrm{K}", font_size=42)
        K2 = MathTex(r"k_BT = ", r"4{,}14\times10^{-21}\ \mathrm{J}", font_size=42)
        K3 = MathTex(r"\frac{k_BT}{\varepsilon_0} = \frac{4{,}14\times10^{-21}\ \mathrm{J}}{2{,}41\times10^{-33}\ \mathrm{J}} = ",
                     r"1{,}7\times10^{12}", font_size=42)
        K2[1].set_color(RES)
        K3[1].set_color(RES)
        pg = VGroup(K1, K2, K3).arrange(DOWN, aligned_edge=LEFT, buff=0.6).move_to([0, 0.5, 0])
        self.p(Write(K1), rt=1.0)
        self.dire("Pourquoi $k_BT$ ? À la température T, l'énergie d'agitation d'une particule est de l'ordre de $k_BT$ ($\\frac{3}{2}k_BT$ en moyenne pour un gaz parfait).",
                  lire=2.8)
        self.dire("Les états réellement occupés ont donc des énergies de cet ordre : c'est l'échelle à laquelle comparer $\\varepsilon_0$.", lire=2.2)
        self.p(Write(K2), rt=0.8)
        self.p(Write(K3), rt=1.2)
        self.briller(K3[1])
        self.dire("À 300 K, l'agitation thermique vaut 1 700 milliards de fois l'écart entre deux niveaux. Essayons de le voir.", lire=2.4)
        self.vider()

    # ---------------- 4. Zoom sur l'axe des énergies ----------------
    def zoom(self):
        z = ValueTracker(0.0)
        XA, XB, Y = -5.6, 5.6, 0.4
        largeur = XB - XA

        def fenetre():
            W = 2 * KT * 10 ** (-z.get_value())
            return KT - W / 2, W

        def niveaux():
            lo, W = fenetre()
            nb = W / EPS0
            g = VGroup()
            op_bande = max(0.0, min(1.0, (nb - 40) / 40))
            if op_bande > 0:
                g.add(Rectangle(width=largeur, height=0.8, stroke_width=0, fill_color=EN, fill_opacity=0.55 * op_bande).move_to([0, Y, 0]))
            if nb < 80:
                op_l = 1 - op_bande
                n1, n2 = math.ceil(lo / EPS0), math.floor((lo + W) / EPS0)
                for n in range(n1, n2 + 1):
                    if not somme_3_carres(n):
                        continue
                    x = XA + (n * EPS0 - lo) / W * largeur
                    g.add(Line([x, Y - 0.4, 0], [x, Y + 0.4, 0], color=EN, stroke_width=3, stroke_opacity=op_l))
            return g
        axe = fleche([XA - 0.2, Y - 0.6, 0], [XB + 0.3, Y - 0.6, 0], GRILLE, 2.5, 0.16)
        lE = mx("E", SOFT, 30).next_to(axe.get_end(), DOWN, buff=0.12)
        tc = Line([0, Y - 0.68, 0], [0, Y - 0.52, 0], color=GRILLE, stroke_width=2)
        lkt = mx(r"k_BT", SOFT, 28).next_to(tc, DOWN, buff=0.12)
        N = always_redraw(niveaux)
        nz = Nombre(0.0, num_decimal_places=1, font_size=30, color=WHITE)
        lz = row(tx("grossissement :", 24, WHITE), mx(r"\times\,10", WHITE, 38), nz, buff=0.1)
        nz.next_to(lz[1], RIGHT, buff=0.04).align_to(lz[1], UP).shift(UP * 0.18)
        lz.move_to([0, 2.3, 0])
        nz.add_updater(lambda m: m.set_value(z.get_value()))
        self.p(GrowArrow(axe), FadeIn(lE), FadeIn(tc), FadeIn(lkt), FadeIn(N), FadeIn(lz), rt=1.0)
        self.dire("L'axe des énergies, autour de $k_BT$ : à notre échelle, les niveaux forment une bande continue.", lire=0.6)
        self.dire("Zoomons, de plus en plus : chaque seconde, l'échelle est multipliée par 10.", lire=0.4)
        self.p(z.animate.set_value(11.2), rt=12.0, rate_func=linear)
        self.dire("Il faut grossir 10¹¹ fois pour séparer les niveaux, espacés de $\\varepsilon_0$ (en 3D, presque tous les entiers sont atteints).",
                  lire=2.6)
        self.dire("Revenons en arrière, à un grossissement d'un million : une fenêtre imperceptible à notre échelle.", lire=0.4)
        self.p(z.animate.set_value(6.0), rt=5.0, rate_func=linear)
        nz.clear_updaters()
        dE = Rectangle(width=largeur / 2, height=1.1, stroke_color=ABSO, stroke_width=2.5).move_to([0, Y, 0])
        ldE = mx(r"\mathrm{d}E = 10^{-6}\,k_BT", ABSO, 36).next_to(dE, UP, buff=0.15)
        self.p(Create(dE), FadeIn(ldE), rt=0.8)
        info = VGroup(
            row(tx("Niveaux dans dE :", 24, WHITE), mx(r"\frac{\mathrm{d}E}{\varepsilon_0}\approx 1{,}7\times10^{6}", EN, 36), buff=0.2),
            row(tx("États dans dE :", 24, WHITE), mx(r"\approx 1{,}4\times10^{13}", NB, 36), buff=0.2),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, -1.55, 0])
        self.p(FadeIn(info[0]), rt=0.6)
        self.dire("Cette fenêtre contient encore 1,7 million de niveaux…", lire=1.6)
        self.p(FadeIn(info[1]), rt=0.6)
        self.dire("… et environ $1{,}4\\times10^{13}$ états, car chaque niveau est très dégénéré. Ce nombre sera calculé dans la partie 5.", lire=2.6)
        self.vider()
        c1 = row(mx(r"\mathrm{d}E \ll \delta_0 E", WHITE, 44), tx("imperceptible à l'échelle macroscopique", 24, SOFT), buff=0.5)
        c2 = row(mx(r"\mathrm{d}E \gg \varepsilon_0", WHITE, 44), tx("contient un très grand nombre de niveaux", 24, SOFT), buff=0.5)
        cs = VGroup(c1, c2).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([0, 1.6, 0])
        self.p(FadeIn(c1), rt=0.6)
        self.p(FadeIn(c2), rt=0.6)
        self.dire("$\\delta_0E$ est la précision avec laquelle on connaît l'énergie d'un système macroscopique : on ne la mesure jamais exactement.",
                  lire=2.6)
        self.dire("On veut un dE plus fin que cette précision (ρ(E) décrit alors une énergie bien précise)…", lire=2.0)
        self.dire("… mais assez large pour contenir beaucoup d'états (ρ(E) devient alors une fonction lisse de E, et non un peigne de niveaux).", lire=2.4)
        self.dire("Pour une boîte macroscopique, les deux exigences sont compatibles : la densité d'états a un sens.", lire=2.0)
        self.vider()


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


class Partie3:

    # ---------------- 0. Le but : Φ(E) et ρ(E) ----------------
    def but(self):
        self.partie("5 · Compter les états")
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
        Rf = kap.get_value()
        cases = VGroup(*[Square(side_length=a, stroke_color=NB, stroke_width=1, fill_color=NB, fill_opacity=0.28)
                         .move_to(C + np.array([(i + 0.5) * a, (j + 0.5) * a, 0])) for (i, j) in idx if math.hypot(i, j) <= Rf + 1e-9])
        cases.set_z_index(-1)
        self.p(LaggedStart(*[FadeIn(c_) for c_ in cases], lag_ratio=0.01), rt=1.6)
        self.dire("Pourquoi ? Donnons à chaque point compté sa case : les cases roses forment un disque « pixelisé », d'aire (nombre de points) × (aire d'une case).",
                  lire=2.8)
        self.dire("Il ne diffère du vrai disque qu'au bord : quelques cases dépassent, d'autres manquent. Nombre de points ≈ aire du disque / aire d'une case.",
                  lire=2.8)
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
        self.dire("En 2D, les états d'énergie entre E et E + dE sont dans l'anneau entre les cercles de rayons k et k + dk. Ici, dk est très exagéré.",
                  lire=2.4)
        self.dire("Rendons dk petit : pour une boîte macroscopique, l'anneau contient encore un très grand nombre de points.", lire=0.4)
        self.p(dk.animate.set_value(0.12), rt=4.0)
        e1 = mx(r"\text{2D : aire de l'anneau} \approx 2\pi k\,\mathrm{d}k", WHITE, 38).move_to([3.4, 2.3, 0])
        self.p(Write(e1), rt=0.8)
        self.dire("Le nombre d'états dans l'anneau vaut son aire divisée par l'aire d'une case.", lire=1.8)
        pts.clear_updaters()
        self.sortir(pts, anneau, r1, lk, acc, ldk, rt=0.6)
        self.derouler()
        self.sortir(e1, rt=0.4)
        e2 = mx(r"\text{3D : volume} \approx 4\pi k^2\,\mathrm{d}k", WHITE, 38)
        e3 = mx(r"\rho(E)\,\mathrm{d}E = \frac{4\pi k^2\,\mathrm{d}k}{(2\pi)^3/V}", NB, 42)
        e4 = mx(r"\rho(E)\,\mathrm{d}E = \frac{V}{2\pi^2}\,k^2\,\mathrm{d}k", NB, 46)
        VGroup(e2, e3).arrange(DOWN, aligned_edge=LEFT, buff=0.6).move_to([3.6, 1.0, 0])
        self.reseau_3d()
        self.p(Write(e2), rt=0.8)
        Nu, S1, S2, psi = self.base_3d
        self.p(Write(e3), psi.animate.set_value(240 * DEGREES), rt=1.6, rate_func=linear)
        self.dire("On divise par le volume d'un cube, $(2\\pi)^3/V$ : c'est le nombre d'états entre E et E + dE.", lire=0.4)
        self.p(psi.animate.set_value(270 * DEGREES), rt=2.4, rate_func=linear)
        e4.move_to(e3, aligned_edge=LEFT)
        self.p(FadeOut(e2), ReplacementTransform(e3, e4), psi.animate.set_value(290 * DEGREES), rt=1.4, rate_func=linear)
        self.encadre(e4)
        self.dire("Après simplification : $\\rho(E)\\,\\mathrm{d}E = V k^2\\,\\mathrm{d}k/2\\pi^2$. Il reste à passer de k à E.", lire=2.2)
        self.vider()

    # ---------------- L'anneau déroulé : aire = périmètre × épaisseur ----------------
    def derouler(self):
        Cc = np.array([-3.4, 0.75, 0.0])
        rm, ep = 0.95, 0.32
        Lm = 2 * PI * rm
        B = Cc + DOWN * rm
        u = ValueTracker(0.0)

        def point(s, d):
            """s : abscisse le long du cercle moyen (−Lm/2 à Lm/2) ; d : écart radial (vers l'extérieur)."""
            kc = (1 - u.get_value()) / rm
            if kc < 1e-4:
                return B + np.array([s, -d, 0.0])
            Cc_ = B + UP / kc
            return Cc_ + (1 / kc + d) * np.array([math.sin(kc * s), -math.cos(kc * s), 0.0])

        def forme():
            n = 90
            ext = [point(-Lm / 2 + Lm * i / n, ep / 2) for i in range(n + 1)]
            inn = [point(-Lm / 2 + Lm * i / n, -ep / 2) for i in reversed(range(n + 1))]
            return Polygon(*ext, *inn, stroke_color=NB, stroke_width=2, fill_color=NB, fill_opacity=0.35)
        Fo = always_redraw(forme)
        coupe = Line(point(-Lm / 2, -ep / 2 - 0.1), point(-Lm / 2, ep / 2 + 0.1), color=ABSO, stroke_width=3)
        self.p(FadeIn(Fo), rt=0.8)
        rk = Line(Cc, Cc + RIGHT * (rm - ep / 2), color=KC, stroke_width=3)
        lrk = contour(mx("k", KC, 30)).next_to(rk, UP, buff=0.05)
        self.p(Create(rk), FadeIn(lrk), rt=0.6)
        self.dire("D'où vient l'aire $2\\pi k\\,\\mathrm{d}k$ ? Prenons un anneau de rayon k et d'épaisseur dk (exagérée), coupons-le en haut…", lire=0.4)
        self.p(Create(coupe), rt=0.6)
        self.p(FadeOut(coupe), FadeOut(rk), FadeOut(lrk), rt=0.4)
        self.p(u.animate.set_value(1.0), rt=4.0)
        bandeau = forme()
        a1 = BraceBetweenPoints(bandeau.get_corner(DL), bandeau.get_corner(DR), direction=DOWN, color=SOFT)
        la1 = mx(r"2\pi k", WHITE, 34).next_to(a1, DOWN, buff=0.08)
        a2 = BraceBetweenPoints(bandeau.get_corner(DR), bandeau.get_corner(UR), direction=RIGHT, color=SOFT)
        la2 = mx(r"\mathrm{d}k", WHITE, 34).next_to(a2, RIGHT, buff=0.08)
        self.p(FadeIn(a1), FadeIn(la1), FadeIn(a2), FadeIn(la2), rt=0.8)
        self.dire("… et déroulons-le : on obtient presque un rectangle, de longueur le périmètre $2\\pi k$ et de largeur dk.", lire=2.2)
        self.dire("Aire ≈ $2\\pi k\\,\\mathrm{d}k$. L'écart (le bord extérieur est un peu plus long) est en $\\mathrm{d}k^2$ : négligeable quand dk est petit.",
                  lire=2.6)
        self.sortir(a1, la1, a2, la2, rt=0.4)
        self.p(u.animate.set_value(0.0), rt=2.0)
        Fo.clear_updaters()
        self.sortir(Fo, rt=0.5)

    # ---------------- Le réseau en 3D, la boule et la coquille ----------------
    def reseau_3d(self):
        Cv = np.array([-3.3, 0.25, 0.0])
        pas = 0.55
        n = 3
        R, dR = 2.6, 0.75
        psi = ValueTracker(20 * DEGREES)
        phi = 18 * DEGREES
        sel = ValueTracker(0.0)     # 0 : tous les points ; 1 : boule ; 2 : coquille

        def proj(p):
            x, y, z = p
            c, s = math.cos(psi.get_value()), math.sin(psi.get_value())
            xr, yr = c * x - s * y, s * x + c * y
            sx = xr
            sy = z * math.cos(phi) - yr * math.sin(phi)
            prof = yr * math.cos(phi) + z * math.sin(phi)
            return Cv + pas * np.array([sx, sy, 0.0]), prof
        pts3 = [(i, j, k) for i in range(-n, n + 1) for j in range(-n, n + 1) for k in range(-n, n + 1)]

        def nuage():
            g = VGroup()
            mode = sel.get_value()
            for p in pts3:
                q, prof = proj(p)
                r = math.sqrt(p[0] ** 2 + p[1] ** 2 + p[2] ** 2)
                base = 0.55 + 0.45 * (-prof / (n * 1.8))
                dedans = (r <= R) if mode < 1.5 else (R - dR <= r <= R)
                if mode >= 0.5 and dedans:
                    g.add(Dot(q, radius=0.04, color=NB).set_opacity(min(1.0, base + 0.25)))
                else:
                    g.add(Dot(q, radius=0.025, color=KC).set_opacity(max(0.08, base * (0.25 if mode >= 0.5 else 0.6))))
            return g

        def sphere(rad, c, op):
            def f():
                g = VGroup()
                for kind in range(3):
                    pts = []
                    for t in range(61):
                        a_ = 2 * PI * t / 60
                        if kind == 0:
                            p = (rad * math.cos(a_), rad * math.sin(a_), 0)
                        elif kind == 1:
                            p = (rad * math.cos(a_), 0, rad * math.sin(a_))
                        else:
                            p = (0, rad * math.cos(a_), rad * math.sin(a_))
                        pts.append(proj(p)[0])
                    m = VMobject(stroke_color=c, stroke_width=1.8, stroke_opacity=op)
                    m.set_points_smoothly(pts)
                    g.add(m)
                return g
            return f
        Nu = always_redraw(nuage)
        self.p(FadeIn(Nu), rt=1.0)
        self.dire("En 3D, le réseau des $\\vec k$ remplit l'espace : un point par triplet $(\\ell_x, \\ell_y, \\ell_z)$. Faisons-le tourner pour le voir en relief.",
                  lire=0.4)
        self.p(psi.animate.set_value(80 * DEGREES), rt=6.0, rate_func=linear)
        self.dire("Chaque point a son petit cube, de volume $(2\\pi)^3/V$ : compter des points revient encore à mesurer un volume.", lire=0.4)
        self.p(psi.animate.set_value(110 * DEGREES), rt=3.0, rate_func=linear)
        S1 = always_redraw(sphere(R, NB, 0.8))
        self.p(FadeIn(S1), sel.animate.set_value(1.0), rt=1.0)
        self.dire("Les états d'énergie inférieure à E sont dans la boule de rayon k : $\\Phi$ = volume de la boule / volume d'un cube.", lire=0.4)
        self.p(psi.animate.set_value(150 * DEGREES), rt=4.0, rate_func=linear)
        S2 = always_redraw(sphere(R - dR, NB, 0.5))
        self.p(FadeIn(S2), sel.animate.set_value(2.0), rt=1.0)
        self.dire("Les états entre E et E + dE sont dans la coquille entre les sphères de rayons k et k + dk (épaisseur exagérée).", lire=0.4)
        self.p(psi.animate.set_value(190 * DEGREES), rt=4.0, rate_func=linear)
        self.dire("Comme l'anneau en 2D, la coquille « déroulée » est une plaque : surface de la sphère $4\\pi k^2$ × épaisseur dk.", lire=0.4)
        self.p(psi.animate.set_value(220 * DEGREES), rt=3.0, rate_func=linear)
        self.base_3d = (Nu, S1, S2, psi)

    # ---------------- À quoi sert ρ : la somme sur les états devient une intégrale ----------------
    def somme_integrale(self):
        f0 = mx(r"\sum_{(\ell)} f(E_\ell)", WHITE, 50).move_to([-3.2, 2.35, 0])
        self.p(Write(f0), rt=1.0)
        self.dire("À quoi sert ρ(E) ? En physique statistique, beaucoup de grandeurs sont des sommes, sur tous les états, d'une fonction f de leur énergie.",
                  lire=2.8)
        fb = mx(r"f(E) = e^{-E/k_BT}", EN, 44).move_to([3.0, 2.35, 0])
        self.p(Write(fb), rt=1.0)
        self.dire("Exemple que vous rencontrerez : le facteur de Boltzmann $e^{-E/k_BT}$, qui fixe le poids d'un état d'énergie E à la température T.",
                  lire=2.8)
        self.dire("Avec f(E) = E fois ce facteur, la somme donne l'énergie moyenne. f n'est donc pas une fonction particulière : c'est ce qu'on veut calculer.",
                  lire=2.8)
        X0, X1, Yb = -5.6, 4.6, -1.3
        Em = 5.0
        xE = lambda e: X0 + (X1 - X0) * e / Em
        N = 160
        Es = [Em * ((q + 0.5) / N) ** (2 / 3) for q in range(N)]
        f = lambda e: math.exp(-e)
        axe = fleche([X0 - 0.1, Yb, 0], [X1 + 0.4, Yb, 0], GRILLE, 2.5, 0.16)
        lax = mx(r"E/k_BT", SOFT, 26).next_to(axe.get_end(), DOWN, buff=0.12)
        gr = VGroup(*[Line([xE(e), Yb - 0.06, 0], [xE(e), Yb + 0.06, 0], color=GRILLE, stroke_width=2) for e in range(1, 6)])
        nums = VGroup(*[mx(str(e), SOFT, 22).next_to([xE(e), Yb - 0.06, 0], DOWN, buff=0.08) for e in range(1, 6)])
        peigne = VGroup(*[Line([xE(e), Yb - 0.12, 0], [xE(e), Yb + 0.12, 0], color=NB, stroke_width=1.5) for e in Es])
        self.p(GrowArrow(axe), FadeIn(lax), FadeIn(gr), FadeIn(nums), rt=0.8)
        self.p(LaggedStart(*[Create(l) for l in peigne], lag_ratio=0.01), rt=2.0)
        self.dire("Chaque trait rose est un état (ils se resserrent quand E augmente, car ρ croît comme $\\sqrt{E}$).", lire=2.2)
        h = 1.8
        barres = VGroup(*[Line([xE(e), Yb, 0], [xE(e), Yb + h * f(e), 0], color=EN, stroke_width=1.6) for e in Es])
        self.p(LaggedStart(*[Create(b) for b in barres], lag_ratio=0.01), rt=2.0)
        self.dire("Chaque état apporte à la somme sa contribution f(E) (en orange) : la somme est le total de tous ces bâtons.", lire=2.2)
        dE = 0.5
        seps = VGroup(*[DashedLine([xE(b * dE), Yb, 0], [xE(b * dE), Yb + 2.1, 0], color=SOFT, stroke_width=1.2, dash_length=0.06)
                        for b in range(1, int(Em / dE))])
        self.p(LaggedStart(*[Create(s_) for s_ in seps], lag_ratio=0.05), rt=1.0)
        self.dire("Découpons l'axe en tranches de largeur dE. Dans une tranche, f varie peu : chaque état y apporte à peu près f(E).", lire=2.4)
        ech = 0.4
        rects = VGroup()
        anims = []
        for b in range(int(Em / dE)):
            e0, e1 = b * dE, (b + 1) * dE
            idx = [q for q, e in enumerate(Es) if e0 <= e < e1]
            em = (e0 + e1) / 2
            hb = ech * f(em) * len(idx)
            r = Rectangle(width=xE(e1) - xE(e0) - 0.04, height=max(hb, 0.01), stroke_width=0, fill_color=EN, fill_opacity=0.55)
            r.move_to([(xE(e0) + xE(e1)) / 2, Yb, 0], aligned_edge=DOWN)
            rects.add(r)
            anims.append(ReplacementTransform(VGroup(*[barres[q] for q in idx]), r))
        tr = mx(r"\approx f(E)\times\rho(E)\,\mathrm{d}E", EN, 36).move_to([1.6, 1.25, 0])
        self.p(*anims, rt=2.0)
        self.p(Write(tr), rt=0.8)
        self.dire("Une tranche apporte donc f(E) × (nombre d'états dans la tranche) = $f(E)\\,\\rho(E)\\,\\mathrm{d}E$ : c'est l'aire d'un rectangle.", lire=2.6)
        dens = lambda e: N * 1.5 * math.sqrt(e) / Em ** 1.5
        courbe = VMobject(stroke_color=EN, stroke_width=4)
        courbe.set_points_smoothly([[xE(e), Yb + ech * dE * f(e) * dens(e), 0] for e in np.linspace(0.001, Em, 120)])
        self.p(Create(courbe), rects.animate.set_opacity(0.3), rt=1.4)
        fS = mx(r"\sum_{(\ell)} f(E_\ell)\ \approx\ \int_{E_0}^{+\infty} f(E)\,\rho(E)\,\mathrm{d}E", WHITE, 46).move_to([0, 2.35, 0])
        self.p(FadeOut(f0), FadeOut(fb), FadeOut(tr), rt=0.5)
        self.p(Write(fS), rt=1.2)
        self.encadre(fS)
        self.dire("On additionne les tranches : la somme sur les états devient l'aire sous la courbe $f\\rho$, une intégrale. $E_0$ est l'énergie la plus basse.",
                  lire=2.8)
        self.dire("Avec le facteur de Boltzmann, $f\\rho \\propto \\sqrt{E}\\,e^{-E/k_BT}$ : c'est la forme de la répartition des énergies dans un gaz parfait.",
                  lire=2.8)
        self.vider()

    # ---------------- ρ = dΦ/dE : la pente de Φ(E) ----------------
    def derivee(self):
        f = mx(r"\text{3D : } \Phi = \frac{\tfrac{4}{3}\pi k^3}{(2\pi)^3/V} = \frac{V}{6\pi^2}\,k^3", WHITE, 38)
        f2 = mx(r"k\propto\sqrt{E}\ \Rightarrow\ \Phi\propto E^{3/2}", NB, 40)
        col = VGroup(f, f2).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        ajuster(col, 5.0)
        col.move_to([0, 0, 0]).align_to([1.55, 0, 0], LEFT).set_y(2.15)
        self.p(Write(f), rt=1.2)
        self.dire("En 3D, même raisonnement avec une boule de rayon k : Φ est son volume divisé par celui d'une case.", lire=2.0)
        self.p(Write(f2), rt=0.8)
        self.dire("Comme k varie en $\\sqrt{E}$, $\\Phi$ varie en $E^{3/2}$. Et ρ = dΦ/dE : que veut dire cette dérivée, concrètement ?", lire=2.4)
        Phi = lambda e: e ** 1.5
        rho = lambda e: 1.5 * math.sqrt(e)
        rp1 = repere((0, 4.2, 1), (0, 8.6, 2), 5.6, 2.0, [-3.05, 1.2, 0], r"E", r"\Phi", xticks=[1, 2, 3, 4], yticks=[2, 4, 6, 8], fs=20)
        rp2 = repere((0, 4.2, 1), (0, 3.2, 1), 5.6, 1.25, [-3.05, -1.35, 0], r"E", r"\rho", xticks=[1, 2, 3, 4], yticks=[1, 2, 3], fs=20)
        a1, a2 = rp1[0], rp2[0]
        cP = a1.plot(Phi, x_range=[0, 4.1], color=NB, stroke_width=3.5)
        self.p(FadeIn(rp1), Create(cP), rt=1.2)
        E0 = ValueTracker(1.6)
        dE = ValueTracker(1.2)

        def triangle():
            e, d = E0.get_value(), dE.get_value()
            A_, B_, C_ = a1.c2p(e, Phi(e)), a1.c2p(e + d, Phi(e)), a1.c2p(e + d, Phi(e + d))
            g = VGroup(Line(A_, B_, color=EN, stroke_width=4), Line(B_, C_, color=NB, stroke_width=4),
                       DashedLine(A_, C_, color=WHITE, stroke_width=2, dash_length=0.06))
            g.add(contour(mx(r"\mathrm{d}E", EN, 26)).next_to(Line(A_, B_), DOWN, buff=0.08))
            g.add(contour(mx(r"\mathrm{d}\Phi", NB, 26)).next_to(Line(B_, C_), RIGHT, buff=0.08))
            return g

        def pt_haut():
            e = E0.get_value()
            return point_lumineux(NB).move_to(a1.c2p(e, Phi(e)))
        TR = always_redraw(triangle)
        PH = always_redraw(pt_haut)
        self.p(FadeIn(PH), FadeIn(TR), rt=0.8)
        self.dire("Prenons une énergie E et un intervalle dE (très exagéré ici). Les états gagnés se lisent à la verticale : dΦ, c'est ρ(E) dE.",
                  lire=2.6)
        e_p = mx(r"\rho(E) = \frac{\mathrm{d}\Phi}{\mathrm{d}E} = \text{pente}", NB, 40)
        ajuster(e_p, 5.0)
        e_p.move_to([0, 0, 0]).align_to([1.55, 0, 0], LEFT).set_y(0.35)
        self.p(Write(e_p), rt=1.0)
        self.dire("Le rapport dΦ/dE est la pente du trait pointillé. Réduisons dE : le trait devient la tangente à la courbe.", lire=0.4)
        self.p(dE.animate.set_value(0.12), rt=4.0)
        tg = always_redraw(lambda: Line(a1.c2p(E0.get_value() - 0.7, Phi(E0.get_value()) - 0.7 * rho(E0.get_value())),
                                        a1.c2p(E0.get_value() + 0.7, Phi(E0.get_value()) + 0.7 * rho(E0.get_value())),
                                        color=ABSO, stroke_width=3))
        self.p(Create(tg), FadeOut(TR), rt=0.8)
        self.dire("La densité d'états est la pente de Φ(E) : une pente forte, c'est beaucoup d'états gagnés pour un même petit dE.", lire=2.4)
        self.p(E0.animate.set_value(0.25), rt=2.0)
        npe = Nombre(rho(0.25), num_decimal_places=2, font_size=36, color=NB)
        lpe = row(tx("Pente :", 24, WHITE), npe, buff=0.2)
        lpe.move_to([0, 0, 0]).align_to([1.55, 0, 0], LEFT).set_y(-0.75)
        npe.add_updater(lambda m: m.set_value(rho(E0.get_value())))
        cR = always_redraw(lambda: a2.plot(rho, x_range=[0.25, max(E0.get_value(), 0.26)], color=NB, stroke_width=3.5))
        PB = always_redraw(lambda: point_lumineux(NB).move_to(a2.c2p(E0.get_value(), rho(E0.get_value()))))
        liaison = always_redraw(lambda: DashedLine(a1.c2p(E0.get_value(), 0), a2.c2p(E0.get_value(), rho(E0.get_value())),
                                                   color=SOFT, stroke_width=1.5, dash_length=0.07))
        self.p(FadeIn(rp2), FadeIn(lpe), FadeIn(PB), FadeIn(liaison), rt=0.8)
        self.add(cR)
        self.dire("Faisons glisser E : la tangente se redresse, et on reporte sa pente en dessous. C'est la courbe ρ(E).", lire=0.4)
        self.p(E0.animate.set_value(4.0), rt=8.0, rate_func=linear)
        self.dire("En 3D, Φ croît comme $E^{3/2}$ : sa pente, ρ, croît comme $E^{1/2}$. Il reste à comprendre d'où vient ce $\\sqrt{E}$.",
                  lire=2.6)
        npe.clear_updaters()
        self.vider()

    # ---------------- dk/dE : la pente de k(E) ----------------
    def pente_k(self):
        kE = lambda e: math.sqrt(e)
        rp = repere((0, 6.4, 1), (0, 2.7, 0.5), 5.6, 3.6, [-3.0, 0.25, 0], r"E", r"k", xticks=[1, 2, 3, 4, 5, 6], yticks=[0.5, 1, 1.5, 2, 2.5], fs=20)
        ax = rp[0]
        c = ax.plot(kE, x_range=[0, 6.2], color=KC, stroke_width=3.5)
        f = mx(r"k = \frac{\sqrt{2mE}}{\hbar}\ \propto\ \sqrt{E}", KC, 40)
        self.p(FadeIn(rp), Create(c), rt=1.2)
        self.p(Write(f.move_to([3.6, 2.2, 0])), rt=0.8)
        self.dire("Pourquoi $\\sqrt{E}$ ? Tout part du lien entre k et E : $k \\propto \\sqrt{E}$, une courbe qui s'aplatit.", lire=2.2)

        def triangle(e, d, nom):
            A_, B_, C_ = ax.c2p(e, kE(e)), ax.c2p(e + d, kE(e)), ax.c2p(e + d, kE(e + d))
            return VGroup(Line(A_, B_, color=EN, stroke_width=4), Line(B_, C_, color=KC, stroke_width=5),
                          contour(mx(r"\mathrm{d}E", EN, 26)).next_to(Line(A_, B_), DOWN, buff=0.08),
                          contour(mx(nom, KC, 26)).next_to(Line(B_, C_), RIGHT, buff=0.08))
        t1 = triangle(0.4, 1.0, r"\mathrm{d}k_1")
        t2 = triangle(4.6, 1.0, r"\mathrm{d}k_2")
        self.p(Create(t1[0]), Create(t1[1]), FadeIn(t1[2:]), rt=1.0)
        self.dire("Un intervalle dE à basse énergie donne un grand dk…", lire=1.6)
        self.p(Create(t2[0]), Create(t2[1]), FadeIn(t2[2:]), rt=1.0)
        self.dire("… le même dE à haute énergie donne un dk bien plus petit : la pente dk/dE diminue.", lire=2.0)
        f2 = mx(r"\mathrm{d}k = \frac{\mathrm{d}k}{\mathrm{d}E}\,\mathrm{d}E \propto \frac{\mathrm{d}E}{\sqrt{E}}", WHITE, 40).next_to(f, DOWN, buff=0.6)
        self.p(Write(f2), rt=1.0)
        self.dire("La pente de $\\sqrt{E}$ varie comme $1/\\sqrt{E}$. Or dk est l'épaisseur de l'anneau des états entre E et E + dE.", lire=2.6)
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
        self.dire("Revenons au plan des $\\vec k$, et traçons les cercles d'énergies E, 2E, 3E… régulièrement espacées.", lire=0.4)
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
        self.dire("En dimension d, la « surface » de la sphère croît comme $k^{d-1}$ (2 points, un cercle, une sphère) ; fois $\\mathrm{d}k \\propto E^{-1/2}\\mathrm{d}E$.",
                  lire=2.6)
        self.dire("Avec $k \\propto E^{1/2}$ : $\\rho(E) \\propto E^{\\,d/2-1}$. Le $\\sqrt{E}$ de la 3D vient de la géométrie de l'espace des $\\vec k$.", lire=2.4)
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
        self.dire("On exprime k et dk en fonction de E et dE : dk/dE est la pente de la courbe k(E) vue plus haut.", lire=2.0)
        self.p(Write(L3), rt=1.4)
        self.encadre(L3)
        self.briller(L3)
        self.dire("On remplace : $\\rho(E)$ croît comme $\\sqrt{E}$, et proportionnellement au volume V de la boîte. Sa forme n'intervient pas.",
                  lire=2.6)
        self.vider()
        G1 = mx(r"\text{boîte cubique : }\ \rho(E) = \frac{2\pi}{\varepsilon_0}\sqrt{\frac{E}{\varepsilon_0}}", NB, 46)
        G2 = mx(r"\rho(k_BT)\,\mathrm{d}E = 2\pi\,\sqrt{\frac{k_BT}{\varepsilon_0}}\times\frac{\mathrm{d}E}{\varepsilon_0} = 2\pi\times\sqrt{1{,}7\times10^{12}}\times1{,}7\times10^{6}", WHITE, 38)
        G3 = MathTex(r"\rho(k_BT)\,\mathrm{d}E \approx ", r"1{,}4\times10^{13}\ \text{états}", font_size=46)
        G3[1].set_color(RES)
        pg = VGroup(G1, G2, G3).arrange(DOWN, buff=0.7)
        ajuster(pg, 12.6)
        pg.move_to([0, 0.5, 0])
        self.p(Write(G1), rt=1.2)
        self.dire("Pour la boîte cubique de la partie 4, on remplace V = L³ et on fait apparaître $\\varepsilon_0 = 2\\pi^2\\hbar^2/mL^2$ : la formule devient très simple.",
                  lire=2.8)
        self.p(Write(G2), rt=1.4)
        self.p(Write(G3), rt=1.0)
        self.briller(G3[1])
        self.dire("Électron dans 1 cm, à 300 K, fenêtre $\\mathrm{d}E = 10^{-6}\\,k_BT$ : on retrouve les $10^{13}$ états annoncés (sans compter le spin).", lire=2.6)
        self.vider()

    # ---------------- 6. Vérification par un comptage exact ----------------
    def histogramme(self):
        emax, larg = 30, 2
        rp = repere((0, 31, 5), (0, 80, 20), 9.0, 3.9, [-0.6, 0.55, 0], r"E/\varepsilon_0", r"\rho\,\varepsilon_0",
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
        self.dire("En hauteur : le nombre d'états par intervalle d'énergie $\\varepsilon_0$. La formule prévoit $2\\pi\\sqrt{E/\\varepsilon_0}$ (en blanc).", lire=2.4)
        self.dire("Petite boîte : l'histogramme est très irrégulier, loin de la courbe prévue.", lire=1.8)
        for s in (2, 4, 8):
            ne = VGroup(tx("boîte de côté", 24, WHITE), mx(r"%d\,L" % s, WHITE, 36)).arrange(RIGHT, buff=0.15).move_to(etiq)
            self.p(Transform(B, barres(H[s])), FadeOut(etiq), FadeIn(ne), rt=2.0)
            etiq = ne
            if s == 2:
                self.dire("Doublons le côté de la boîte : 8 fois plus d'états. On divise par le volume relatif (ici 8) pour comparer à la même courbe.", lire=2.2)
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
        self.dire("Comme promis, revenons aux vraies parois : ondes stationnaires $\\sin(\\ell\\pi x/L)$, avec ℓ ≥ 1 dans chaque direction.", lire=0.4)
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


# =====================================================================
class ParticuleLibre(Partie1, Partie2, Partie3, Base, Scene):
    TITRE = "Prépa · Physique statistique · Particule libre"

    def construct(self):
        self.demarrer()
        # 1. Un état, une onde
        self.systeme()
        self.bille_onde()
        self.k_scalaire_r()
        # 2. L'énergie d'un état
        self.energie_onde()
        # 3. Conditions aux limites
        self.parois_reelles()
        self.periodique()
        self.comparaison_1d()
        self.pourquoi_periodique()
        self.deux_d()
        # 4. L'espace des k
        self.agrandir()
        self.energie()
        self.ordre_grandeur()
        self.zoom()
        # 5. Compter les états
        self.but()
        self.une_case()
        self.disque()
        self.derivee()
        self.coquille()
        self.pente_k()
        self.pourquoi_racine()
        self.formule()
        self.histogramme()
        self.parois()
        self.somme_integrale()
        self.retour()
        self.partie("À retenir")
        self.retenir_pages(
            [
                [
                    (r"\varphi_{\vec k}(\vec r)=\tfrac{1}{\sqrt V}\,e^{i\vec k\cdot\vec r}", "onde plane : $|\\varphi|^2 = 1/V$ partout", KC),
                    (r"\vec k\cdot\vec r", "fronts perpendiculaires à $\\vec k$, espacés de $\\lambda = 2\\pi/k$", KC),
                    (r"E=\dfrac{\hbar^2k^2}{2m}", "énergie cinétique : fronts serrés, phase qui tourne vite ($\\omega = E/\\hbar$)", EN),
                    (r"k_x=\ell_x\,\dfrac{2\pi}{L_x}", "conditions périodiques : ondes progressives, même ρ(E) qu'avec des parois", KC),
                    (r"(\ell_x,\ell_y,\ell_z)\in\mathbb{Z}^3", "un état = un point du réseau ; maille $(2\\pi)^3/V$", KC),
                ],
                [
                    (r"g(E)", "même norme de $\\vec k$, directions différentes : on compte les états", EN),
                    (r"\varepsilon_0\approx 10^{-12}\,k_BT", "niveaux indiscernables : $10^{13}$ états dans $10^{-6}\\,k_BT$", EN),
                    (r"\rho=\frac{\mathrm{d}\Phi}{\mathrm{d}E}", "pente de $\\Phi(E)$ ; $\\rho\\,\\mathrm{d}E = V k^2\\,\\mathrm{d}k/2\\pi^2$", NB),
                    (r"\rho(E)=\frac{V\sqrt{2}\,m^{3/2}}{2\pi^2\hbar^3}\,E^{1/2}", "en 3D ; en 2D constante, en 1D en $1/\\sqrt{E}$", NB),
                    (r"\sum_{(\ell)} f(E_\ell)\approx\int f\,\rho\,\mathrm{d}E", "toute somme sur les états d'une fonction de E", WHITE),
                ],
            ],
            "Suite du chapitre : N particules indépendantes, comptées de la même façon dans un espace à 3N dimensions.",
        )
