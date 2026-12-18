from manim import *
import math
import numpy as np

# =====================================================================
#  Prépa (MPSI / PCSI) · Optique géométrique · La lunette astronomique
#  Vidéo autonome sous-titrée (≤ 5 min), construite à partir de boite_a_outils_manim.py.
#  1. Voir « gros », c'est voir sous un grand angle (œil, rétine, diamètre apparent)
#  2. Un objet à l'infini : d'où viennent les rayons (A sur l'axe, B hors de l'axe)
#  3. L'objectif : image intermédiaire A1B1 dans le plan focal image
#  4. L'oculaire : système afocal (F'1 = F2), faisceaux émergents parallèles, angle α'
#  5. Grossissement G = α'/α = −f'1/f'2
#  6. Cercle oculaire
#  7. Retour au premier schéma : l'œil à l'œil nu (α) et derrière la lunette (α')
#  8. Vue en 3D des faisceaux
#  9. Lunette de Galilée
#  10. À retenir
#  Couleurs d'accent : faisceau de A (sur l'axe) bleu, faisceau de B (hors axe) orange, angles rose.
# =====================================================================

config.background_color = "#111318"

FA = "#58C4DD"       # faisceau issu de A∞ (sur l'axe)
FB = "#FF862F"       # faisceau issu de B∞ (hors axe)
ANG = "#FF6F91"      # angles α, α'
ABSO = "#F4D03F"     # jaune : mises en évidence
RES = "#3BE07A"
SOFT = "#9AA0A6"
GRIS2 = "#6B7280"
GRIS3 = "#2A2F38"
LENT = "#E6E8EB"     # lentilles
LARGEUR = 13.2


# =====================================================================
#  Outils de mise en forme (boîte à outils)
# =====================================================================
def tx(s, fs=28, c=WHITE, w=LARGEUR, bold=False):
    t = Text(s, font_size=fs, color=c, weight=BOLD if bold else NORMAL)
    if t.width > w:
        t.scale_to_fit_width(w)
    return t


def mx(s, c=WHITE, fs=40):
    return MathTex(s, color=c, font_size=fs)


def txm(s, fs=26, c=WHITE, w=LARGEUR):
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


def contour(m, w=5):
    m.set_stroke(BLACK, width=w, background=True)
    return m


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
    return Arc(radius=r, start_angle=a0, angle=a1 - a0, arc_center=np.array(centre, dtype=float), color=c,
               stroke_width=sw)


def point_foyer(x, y0, nom, dessous=True, c=SOFT):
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


# =====================================================================
class Lunette(Scene):
    # ---------------- horloge ----------------
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    def vider(self, rt=0.5, garder=()):
        proteges = set()
        for g in (self.hdr_ex, self.hdr_q, self.sous_titre, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)

    def set_q(self, label):
        t = Text(label, font_size=20, color="#E6E8EB", weight=BOLD)
        r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=t.height + 0.2, stroke_width=0,
                             fill_color=GRIS3, fill_opacity=1)
        chip = VGroup(r, t.move_to(r)).next_to(self.hdr_ex, RIGHT, buff=0.3)
        if self.hdr_q is None:
            self.p(FadeIn(chip, shift=LEFT * 0.2), rt=0.4)
        else:
            self.p(ReplacementTransform(self.hdr_q, chip), rt=0.4)
        self.hdr_q = chip

    def designer(self, m, c=ABSO, echelle=1.15, rt=0.8):
        self.p(Indicate(m, scale_factor=echelle, color=c), rt=rt)

    def eclair(self, m, c=ABSO, rt=0.9):
        self.p(Circumscribe(m, color=c, buff=0.1), rt=rt)

    def tracer(self, rayons, rt=2.4, lag=0.08):
        """La lumière se propage : chaque rayon est tracé de sa source vers l'aval."""
        self.p(LaggedStart(*[AnimationGroup(Create(r[0], rate_func=linear), FadeIn(r[1]))
                             for r in rayons], lag_ratio=lag), rt=rt)

    # ---------------- sous-titres ----------------
    def dire(self, s, fs=26, rt=0.5, lire=None, c=WHITE):
        t = txm(s, fs, c, w=12.6) if "$" in s else tx(s, fs, c, w=12.6)
        brut = s.replace("$", "")
        fond = SurroundingRectangle(t, color=SOFT, buff=0.18, corner_radius=0.12, stroke_width=1.5)
        fond.set_fill("#1B1F27", opacity=0.92)
        g = VGroup(fond, t).to_edge(DOWN, buff=0.35)
        anims = [FadeIn(g, shift=UP * 0.12)]
        if self.sous_titre is not None:
            anims.append(FadeOut(self.sous_titre, shift=UP * 0.12))
        self.p(*anims, rt=rt)
        self.sous_titre = g
        if lire is None:
            lire = max(1.6, 0.06 * len(brut))
        lire = max(lire, 0.035 * len(brut))
        self.pause(lire)
        return g

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.hdr_q = None
        self.sous_titre = None
        self.hdr_ex = tx("La lunette astronomique", 22, SOFT).to_corner(UL, buff=0.5)
        Y = 0.45                                   # ordonnée de l'axe optique (2D)

        # -------------------------------------------------------------
        #  TITRE
        # -------------------------------------------------------------
        T1 = tx("La lunette astronomique", 56, WHITE, bold=True)
        T2 = tx("Optique géométrique · première année de prépa", 28, SOFT)
        TT = VGroup(T1, T2).arrange(DOWN, buff=0.35)
        self.p(FadeIn(TT, shift=UP * 0.2), rt=1.0)
        self.pause(2.5)
        self.p(FadeOut(TT), FadeIn(self.hdr_ex), rt=0.6)

        # -------------------------------------------------------------
        #  1. VOIR « GROS », C'EST VOIR SOUS UN GRAND ANGLE
        # -------------------------------------------------------------
        self.set_q("1 · Voir « gros », c'est voir sous un grand angle")
        xo, R = 4.3, 1.15
        OEIL, xP, xr = oeil(xo, Y, R)
        L_oeil = tx("œil", 22, SOFT).next_to(OEIL, UP, buff=0.15)
        L_cr = tx("cristallin", 18, SOFT).move_to([xP - 0.75, Y - 0.45, 0])
        L_ret = tx("rétine", 20, "#E57373").next_to(OEIL[2], RIGHT, buff=0.12)
        self.p(FadeIn(OEIL), FadeIn(L_oeil), FadeIn(L_cr), FadeIn(L_ret), rt=0.8)
        dist = ValueTracker(5.0)
        haut = ValueTracker(1.0)
        fe = xr - xP

        def schema():
            d, H = dist.get_value(), haut.get_value()
            xA = xP - d
            hi = fe * H / d
            al = math.atan(H / d)
            g = VGroup()
            g.add(Line([xA, Y, 0], [xr, Y, 0], color=FA, stroke_width=3))
            th_ = math.asin(max(-0.99, min(0.99, hi / R)))
            g.add(Line([xA, Y + H, 0], [xo + R * math.cos(th_), Y - hi, 0], color=FB, stroke_width=3))
            g.add(Arrow([xA, Y, 0], [xA, Y + H, 0], buff=0, color=WHITE, stroke_width=5, tip_length=0.2,
                        max_tip_length_to_length_ratio=0.35))
            g.add(mx("A", WHITE, 28).next_to([xA, Y, 0], DOWN, buff=0.12))
            g.add(mx("B", WHITE, 28).next_to([xA, Y + H, 0], UP, buff=0.08))
            g.add(Arc(radius=R - 0.05, start_angle=0, angle=-th_, arc_center=[xo, Y, 0], color=ABSO, stroke_width=8))
            g.add(angle_arc([xP, Y, 0], PI - al, PI, 1.3, sw=4))
            g.add(contour(mx(r"\alpha", ANG, 34).move_to([xP - 1.65 * math.cos(al / 2), Y + 0.12 + 1.65 * math.sin(al / 2), 0])))
            return g
        SA = always_redraw(schema)
        self.p(FadeIn(SA), rt=0.8)
        self.dire("Un objet AB devant l'œil. Le rayon issu de B passe par le centre du cristallin sans être dévié.")
        self.dire("Il frappe la rétine : la taille de l'image (en jaune) est fixée par l'angle $\\alpha$.")
        F1 = txm("image sur la rétine $\\approx f_{\\text{œil}}\\times\\alpha$   ($f_{\\text{œil}}\\approx 17$ mm, fixe)", 22, ABSO)
        F1.move_to([0, -1.75, 0])
        self.p(FadeIn(F1), rt=0.6)
        self.pause(1.5)
        self.dire("Rapprochons l'objet : $\\alpha$ augmente, l'image sur la rétine grandit : l'objet paraît plus gros.", lire=0.3)
        self.p(dist.animate.set_value(2.4), rt=3.0)
        self.pause(1.5)
        self.p(dist.animate.set_value(4.0), haut.animate.set_value(0.8), rt=1.5)
        self.dire("Un objet 2 fois plus grand et 2 fois plus loin : même angle, même image. On le voit de la même taille !",
                  lire=0.3)
        self.p(dist.animate.set_value(8.0), haut.animate.set_value(1.6), rt=3.5)
        self.pause(1.5)
        self.dire("C'est pour ça qu'un petit pois tenu à bout de bras cache la Lune : tous deux sont vus sous ≈ 0,5°.")
        self.dire("Notre impression de taille, c'est l'angle $\\alpha$ : le diamètre apparent de l'objet.", c=ABSO)
        self.dire("On ne peut pas s'approcher de la Lune : il faut un instrument qui augmente l'angle. C'est la lunette.")
        SA.clear_updaters()
        self.vider()

        # -------------------------------------------------------------
        #  2. UN OBJET À L'INFINI
        # -------------------------------------------------------------
        self.set_q("2 · Un objet à l'infini : d'où viennent les rayons ?")
        xL, hL = 3.6, 1.2
        a0 = math.radians(5)
        AX0 = Line([-6.9, Y, 0], [6.9, Y, 0], color=GRIS2, stroke_width=2)
        LO = lentille(xL, Y, hL + 0.2)
        LLO = tx("objectif", 20, SOFT).next_to(LO, UP, buff=0.1)
        O0 = mx("O", SOFT, 26).next_to([xL, Y, 0], DR, buff=0.08)
        self.p(Create(AX0), FadeIn(LO), FadeIn(LLO), FadeIn(O0), rt=0.7)
        D = ValueTracker(4.0)
        hs5 = (1.2, 0.6, 0.0, -0.6, -1.2)
        XMIN = -6.9

        def infini():
            d = D.get_value()
            H = d * math.tan(a0)
            xA = xL - d
            g = VGroup()
            for ys, c in ((0.0, FA), (H, FB)):
                for h in hs5:
                    if xA >= XMIN:
                        p0 = [xA, Y + ys, 0]
                    else:
                        t = (XMIN - xA) / d
                        p0 = [XMIN, Y + ys + (h - ys) * t, 0]
                    g.add(Line(p0, [xL, Y + h, 0], color=c, stroke_width=2.5))
            if xA >= -6.5:
                g.add(Arrow([xA, Y, 0], [xA, Y + H, 0], buff=0, color=WHITE, stroke_width=5, tip_length=0.2,
                            max_tip_length_to_length_ratio=0.35))
                g.add(mx("A", WHITE, 28).next_to([xA, Y, 0], DOWN, buff=0.12))
                g.add(mx("B", WHITE, 28).next_to([xA, Y + H, 0], UP, buff=0.08))
            return g
        SI = always_redraw(infini)
        self.dire("Objet AB à distance finie : de A partent des rayons dans toutes les directions, un cône (bleu).",
                  lire=0.3)
        self.p(FadeIn(SI), rt=1.0)
        self.pause(2.5)
        self.dire("De B aussi : un autre cône (orange). Chaque cône s'appuie sur le bord de l'objectif.")
        self.dire("Éloignons l'objet (en le grossissant pour garder le même angle $\\alpha$)…", lire=0.3)
        self.p(D.animate.set_value(10.0), rt=3.0)
        self.dire("… les cônes s'affinent de plus en plus…", lire=0.3)
        self.p(D.animate.set_value(800.0), rt=5.0, rate_func=lambda t: t ** 3)
        SI.clear_updaters()
        self.pause(0.5)
        self.dire("À l'infini : les rayons de A sont parallèles entre eux ET parallèles à l'axe optique.", lire=0.5)
        VA = VGroup(Arrow([-5.2, Y - 1.55, 0], [-6.6, Y - 1.55, 0], buff=0, color=FA, stroke_width=4, tip_length=0.2),
                    contour(txm("vers $A_\\infty$ (sur l'axe)", 20, FA)))
        VA[1].next_to(VA[0], RIGHT, buff=0.15)
        self.p(FadeIn(VA), rt=0.6)
        self.pause(2.0)
        u = np.array([-math.cos(a0), math.sin(a0), 0])
        pB = np.array([-4.6, Y + 1.2 + math.tan(a0) * (xL + 4.6) + 0.45, 0])
        VB = VGroup(Arrow(pB, pB + u * 1.8, buff=0, color=FB, stroke_width=4, tip_length=0.2),
                    contour(txm("vers $B_\\infty$", 20, FB)))
        VB[1].next_to(VB[0].get_start(), RIGHT, buff=0.15)
        self.dire("Ceux de B sont parallèles entre eux, mais PAS à l'axe : ils viennent de B, en haut à gauche, à l'infini.",
                  lire=0.5)
        self.p(FadeIn(VB), rt=0.6)
        self.pause(2.5)
        ARi = angle_arc([xL, Y, 0], PI - a0, PI, 2.8, sw=4)
        LAi = contour(mx(r"\alpha", ANG, 36).move_to([xL - 3.15, Y + 0.2, 0]))
        self.dire("Leur inclinaison sur l'axe, c'est $\\alpha$ : exactement l'angle du premier schéma, le diamètre apparent.",
                  lire=0.5)
        self.p(Create(ARi), FadeIn(LAi), rt=0.8)
        self.pause(3.0)
        self.vider()

        # -------------------------------------------------------------
        #  3. L'OBJECTIF
        # -------------------------------------------------------------
        self.set_q("3 · L'objectif : une image dans le plan focal")
        x1, f1, f2 = -4.5, 6.0, 1.5
        xF = x1 + f1
        x2 = xF + f2
        h1, h2 = 1.5, 1.3
        a = math.radians(6)
        yB1 = -f1 * math.tan(a)
        AX = Line([-6.8, Y, 0], [6.8, Y, 0], color=GRIS2, stroke_width=2)
        L1 = lentille(x1, Y, h1)
        LL1 = VGroup(mx(r"L_1", LENT, 30), tx("objectif", 18, SOFT)).arrange(DOWN, buff=0.05).next_to(L1, UP, buff=0.1)
        Fp1 = VGroup(Dot([xF, Y, 0], radius=0.05, color=SOFT), mx(r"F'_1", SOFT, 28).move_to([xF - 0.05, Y + 0.38, 0]))
        self.p(Create(AX), FadeIn(L1), FadeIn(LL1), rt=0.7)
        hs = (h1, 0.75, 0.0, -0.75, -h1)
        RA = [rayon([[-6.8, Y + h, 0], [x1, Y + h, 0], [xF, Y, 0]], FA) for h in hs]
        RB = [rayon([[-6.8, Y + h + (x1 + 6.8) * math.tan(a), 0], [x1, Y + h, 0], [xF, Y + yB1, 0]], FB) for h in hs]
        self.dire("On retrouve ces deux faisceaux à l'entrée de l'objectif $L_1$ : d'abord celui de $A$.", lire=0.4)
        self.tracer(RA, rt=2.8)
        self.p(FadeIn(Fp1), rt=0.3)
        self.dire("Les rayons venant de $B$ sont parallèles entre eux et font l'angle $\\alpha$ avec l'axe.", lire=0.3)
        self.tracer(RB, rt=2.8)
        ARa = angle_arc([x1, Y, 0], PI - a, PI, 1.25, sw=4)
        LRa = mx(r"\alpha", ANG, 34).next_to([x1 - 1.3, Y + 0.07, 0], LEFT, buff=0.1)
        contour(LRa)
        RefB = Line([x1, Y, 0], [x1 - 2.0, Y + 2.0 * math.tan(a), 0], color=FB, stroke_width=2).set_opacity(0.6)
        self.p(Create(RefB), Create(ARa), FadeIn(LRa), rt=0.6)
        IMG1 = Arrow([xF, Y, 0], [xF, Y + yB1, 0], buff=0, color=WHITE, stroke_width=5, tip_length=0.18,
                     max_tip_length_to_length_ratio=0.5)
        LA1 = mx(r"A_1 =", WHITE, 30).next_to(Fp1[1], LEFT, buff=0.08)
        LB1 = mx(r"B_1", WHITE, 30).next_to([xF, Y + yB1, 0], DR, buff=0.08)
        self.dire("Image intermédiaire $A_1B_1$ dans le plan focal image, renversée.", lire=0.4)
        self.p(GrowArrow(IMG1), FadeIn(LA1), FadeIn(LB1), rt=0.7)
        self.pause(1.5)
        REL1 = txm("$A_1B_1 = f'_1\\,\\tan\\alpha \\approx f'_1\\,\\alpha$", 24, WHITE).move_to([-1.4, -1.55, 0])
        self.p(FadeIn(REL1), rt=0.5)
        self.dire("Triangle passant par $O_1$ : $A_1B_1 \\approx f'_1\\,\\alpha$. Grand $f'_1$, grande image.", lire=2.5)
        self.eclair(REL1)

        # -------------------------------------------------------------
        #  4. L'OCULAIRE : SYSTÈME AFOCAL
        # -------------------------------------------------------------
        self.set_q("4 · L'oculaire : on regarde l'image comme avec une loupe")
        L2 = lentille(x2, Y, h2)
        LL2 = VGroup(mx(r"L_2", LENT, 30), tx("oculaire", 18, SOFT)).arrange(DOWN, buff=0.05).next_to(L2, UP, buff=0.1)
        F2 = mx(r"=F_2", SOFT, 28).next_to(Fp1[1], RIGHT, buff=0.08)
        self.dire("On place l'oculaire $L_2$ pour que son foyer objet $F_2$ soit en $F'_1$ : système afocal.", lire=0.5)
        self.p(FadeIn(L2), FadeIn(LL2), FadeIn(F2), rt=0.7)
        self.designer(VGroup(Fp1[1], F2))
        self.pause(1.0)
        # prolongements : faisceau de A
        xe = 6.8
        QA = [(Y + (-h) * f2 / f1) for h in hs]
        RA2 = [rayon([[xF, Y, 0], [x2, q, 0], [xe, q, 0]], FA) for q in QA]
        dB = np.array([x2 - xF, -yB1])            # direction émergente ∥ (B1 O2)
        sB = dB[1] / dB[0]
        QB = [Y + yB1 + (yB1 - h) * f2 / f1 for h in hs]
        RB2 = [rayon([[xF, Y + yB1, 0], [x2, q, 0], [xe, q + sB * (xe - x2), 0]], FB) for q in QB]
        self.dire("$A_1$ est au foyer objet : les rayons de $A$ ressortent parallèles à l'axe.", lire=0.4)
        self.tracer(RA2, rt=2.5)
        self.dire("$B_1$ est dans le plan focal objet : les rayons de $B$ ressortent parallèles entre eux…", lire=0.4)
        self.tracer(RB2, rt=2.5)
        aux = DashedLine([xF, Y + yB1, 0], [x2 + 0.9, Y + sB * 0.9, 0], color=ABSO, stroke_width=2.5)
        self.dire("… et parallèles à la droite $(B_1O_2)$, car le rayon qui passe par $O_2$ n'est pas dévié.", lire=0.5)
        self.p(Create(aux), rt=0.8)
        self.pause(2.0)
        ap = math.atan(sB)
        xcc = x2 + f2 * (f1 + f2) / f1
        ARp = angle_arc([xcc, Y, 0], 0, ap, 1.05, sw=4)
        RefA = DashedLine([xcc, Y, 0], [xcc + 1.3, Y, 0], color=SOFT, stroke_width=2)
        LRp = mx(r"\alpha'", ANG, 34).move_to([xcc + 1.25, Y + 0.75, 0])
        contour(LRp)
        self.p(FadeOut(aux), Create(RefA), Create(ARp), FadeIn(LRp), rt=0.6)
        REL2 = txm("$\\alpha' \\approx \\dfrac{A_1B_1}{f'_2}$", 24, WHITE).next_to(REL1, RIGHT, buff=1.0)
        self.dire("L'œil voit maintenant $B$ sous l'angle $\\alpha' \\approx A_1B_1/f'_2$ : petit $f'_2$, grand angle.", lire=2.5)
        self.p(FadeIn(REL2), rt=0.5)
        self.eclair(REL2)

        # -------------------------------------------------------------
        #  5. GROSSISSEMENT
        # -------------------------------------------------------------
        self.set_q("5 · Le grossissement")
        G = mx(r"G=\frac{\alpha'}{\alpha}=-\,\frac{f'_1}{f'_2}", WHITE, 48)
        cadreG = SurroundingRectangle(G, color="#FFD166", buff=0.2, corner_radius=0.08, stroke_width=4)
        GG = VGroup(G, cadreG).move_to([-3.4, -1.85, 0])
        self.p(FadeOut(REL1), FadeOut(REL2), rt=0.4)
        self.dire("On combine : $\\alpha' \\approx f'_1\\,\\alpha / f'_2$, d'où le grossissement.", lire=0.5)
        self.p(Write(G), rt=1.2)
        self.p(Create(cadreG), rt=0.5)
        self.pause(1.5)
        self.dire("Le signe − : $\\alpha'$ est de l'autre côté de l'axe, l'image est renversée.", lire=0.5)
        self.designer(LRp)
        self.designer(LRa)
        self.pause(1.0)
        EX = txm("Ex. : $f'_1=900$ mm, $f'_2=10$ mm $\\Rightarrow |G|=90$", 22, SOFT).next_to(GG, RIGHT, buff=0.5)
        self.p(FadeIn(EX), rt=0.5)
        self.dire("Jupiter (≈ 45″ d'arc) apparaît alors sous plus d'1° : deux fois la Lune à l'œil nu.", lire=3.0)

        self.p(*[FadeOut(m) for m in (GG, EX, ARp, LRp, RefA, ARa, LRa, RefB)], rt=0.4)

        # -------------------------------------------------------------
        #  7. CERCLE OCULAIRE
        # -------------------------------------------------------------
        self.set_q("6 · Le cercle oculaire : où placer l'œil")
        xc = x2 + f2 * (f1 + f2) / f1
        hc = h1 * f2 / f1
        self.dire("Regardons où passent les deux faisceaux après l'oculaire…", lire=1.2)
        CO = Ellipse(width=0.22, height=2 * hc + 0.08, stroke_color=RES, stroke_width=4, fill_color=RES,
                     fill_opacity=0.25).move_to([xc, Y, 0])
        LCO = tx("cercle oculaire", 20, RES).next_to(CO, UP, buff=0.6)
        contour(LCO)
        self.p(FadeIn(CO, scale=0.5), FadeIn(LCO), rt=0.7)
        self.eclair(CO, c=RES)
        self.dire("Tous les faisceaux traversent ce petit disque : l'image de l'objectif à travers l'oculaire.", lire=0.5)
        bord = VGroup(Dot([x1, Y + h1, 0], radius=0.07, color=RES), Dot([x1, Y - h1, 0], radius=0.07, color=RES))
        self.p(FadeIn(bord, scale=2), rt=0.5)
        self.pause(2.0)
        RCO = txm("$D' = \\dfrac{D}{|G|}$", 24, WHITE).move_to([-3.0, -1.6, 0])
        RCO2 = txm("$\\overline{O_2C} \\approx f'_2$ (juste après l'oculaire)", 22, WHITE).next_to(RCO, RIGHT, buff=0.7)
        self.p(FadeIn(RCO), FadeIn(RCO2), rt=0.6)
        self.dire("On y place la pupille : elle reçoit toute la lumière collectée par l'objectif.", lire=2.5)
        self.vider()

        # -------------------------------------------------------------
        #  7. RETOUR AU PREMIER SCHÉMA : L'ŒIL
        # -------------------------------------------------------------
        self.set_q("7 · Retour au premier schéma : ce que voit l'œil")
        apv = math.atan((f1 / f2) * math.tan(a))

        def oeil_faisceaux(yc, theta, x0):
            E, xP_, xr_ = oeil(4.3, yc, 0.85)
            fe_ = xr_ - xP_
            g = VGroup()
            for h in (-0.22, 0.0, 0.22):
                g.add(Line([x0, yc + h, 0], [xP_, yc + h, 0], color=FA, stroke_width=2.5),
                      Line([xP_, yc + h, 0], [xr_, yc, 0], color=FA, stroke_width=2.5))
            dy = -fe_ * math.tan(theta)
            th_ = math.asin(max(-0.99, min(0.99, dy / 0.85)))
            pB_ = [4.3 + 0.85 * math.cos(th_), yc + dy, 0]
            for h in (-0.22, 0.0, 0.22):
                g.add(Line([x0, yc + h + math.tan(theta) * (xP_ - x0), 0], [xP_, yc + h, 0], color=FB, stroke_width=2.5),
                      Line([xP_, yc + h, 0], pB_, color=FB, stroke_width=2.5))
            img = Arc(radius=0.8, start_angle=0, angle=th_, arc_center=[4.3, yc, 0], color=ABSO, stroke_width=8)
            arc = angle_arc([xP_, yc, 0], PI - theta if theta > 0 else PI, PI if theta > 0 else PI - theta, 1.6, sw=4)
            return E, g, img, arc
        yh, yb = 1.55, -1.1
        E1, G1, I1, A1 = oeil_faisceaux(yh, a, 0.2)
        E2, G2, I2, A2 = oeil_faisceaux(yb, -apv, 1.4)
        T1o = VGroup(tx("À l'œil nu", 24, WHITE, bold=True), txm("angle $\\alpha$", 22, ANG),
                     txm("image $\\approx f_{\\text{œil}}\\,\\alpha$", 20, ABSO)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        T1o.move_to([0, yh, 0]).align_to([-6.3, 0, 0], LEFT)
        T2o = VGroup(tx("Derrière la lunette", 24, WHITE, bold=True), txm("angle $\\alpha' = |G|\\,\\alpha$", 22, ANG),
                     txm("image $\\approx f_{\\text{œil}}\\,\\alpha'$ : $|G|$ fois plus grande", 20, ABSO)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12)
        T2o.move_to([0, yb, 0]).align_to([-6.3, 0, 0], LEFT)
        self.dire("Revenons au premier schéma. À l'œil nu, les rayons de B arrivent sous l'angle $\\alpha$ : petite image.",
                  lire=0.3)
        self.p(FadeIn(E1), FadeIn(T1o[0]), rt=0.6)
        self.p(LaggedStart(*[Create(l, rate_func=linear) for l in G1], lag_ratio=0.05), rt=2.0)
        self.p(Create(A1), FadeIn(T1o[1]), rt=0.6)
        self.p(Create(I1), FadeIn(T1o[2]), rt=0.6)
        self.pause(2.0)
        self.dire("Avec la lunette, l'œil placé au cercle oculaire reçoit les mêmes faisceaux, mais inclinés de $\\alpha'$.",
                  lire=0.3)
        self.p(FadeIn(E2), FadeIn(T2o[0]), rt=0.6)
        self.p(LaggedStart(*[Create(l, rate_func=linear) for l in G2], lag_ratio=0.05), rt=2.0)
        self.p(Create(A2), FadeIn(T2o[1]), rt=0.6)
        self.p(Create(I2), FadeIn(T2o[2]), rt=0.6)
        self.pause(1.5)
        self.dire("Même œil : l'image sur la rétine est $|G|$ fois plus grande (et renversée). Voilà pourquoi on voit plus gros.",
                  c=ABSO, lire=0.5)
        self.designer(I1, rt=0.8)
        self.designer(I2, rt=0.8)
        self.pause(3.0)
        self.vider()

        # -------------------------------------------------------------
        #  8. EN 3D
        # -------------------------------------------------------------
        self.set_q("8 · Dans l'espace")
        self.vue3d()

        # -------------------------------------------------------------
        #  9. LUNETTE DE GALILÉE
        # -------------------------------------------------------------
        self.set_q("9 · La lunette de Galilée")
        f2g = -1.5
        x2g = xF + f2g                             # F2 (foyer objet de L2 divergente) en F'1
        hg = 1.0
        AX = Line([-6.8, Y, 0], [6.8, Y, 0], color=GRIS2, stroke_width=2)
        L1 = lentille(x1, Y, h1)
        L2g = lentille(x2g, Y, hg, conv=False)
        LL1 = mx(r"L_1", LENT, 30).next_to(L1, UP, buff=0.1)
        LL2 = VGroup(mx(r"L_2", LENT, 30), tx("divergente", 18, SOFT)).arrange(DOWN, buff=0.05).next_to(L2g, UP, buff=0.1)
        FF = point_foyer(xF, Y, r"F'_1 = F_2", dessous=False)
        self.p(Create(AX), FadeIn(L1), FadeIn(L2g), FadeIn(LL1), FadeIn(LL2), FadeIn(FF), rt=0.8)
        self.dire("Galilée : un oculaire divergent, placé avant $F'_1$, avec encore $F_2 = F'_1$.", lire=0.5)
        xg_end = 3.4
        sG = (Y + yB1 - Y) / (xF - x2g)            # émergents ∥ (O2 B1)
        RBg, FUT = [], []
        for h in hs:
            yq = Y + h + (yB1 - h) * (x2g - x1) / f1
            RBg.append(rayon([[-6.8, Y + h + (x1 + 6.8) * math.tan(a), 0], [x1, Y + h, 0], [x2g, yq, 0],
                              [xg_end, yq + sG * (xg_end - x2g), 0]], FB))
            FUT.append(DashedLine([x2g, yq, 0], [xF, Y + yB1, 0], color=FB, stroke_width=1.5).set_opacity(0.5))
        self.tracer(RBg, rt=3.1)
        self.p(*[Create(d) for d in FUT], rt=0.6)
        self.dire("Les rayons sont déviés avant de converger : ils ressortent parallèles, du même côté que $B$.", lire=1.5)
        ap2 = math.atan(sG)
        ARg = angle_arc([x2g, Y, 0], 0, ap2, 1.6)
        LRg = mx(r"\alpha'", ANG, 34).move_to([x2g + 1.95, Y - 0.35, 0])
        RefG = DashedLine([x2g, Y, 0], [x2g + 2.0, Y, 0], color=SOFT, stroke_width=2)
        self.p(Create(RefG), Create(ARg), FadeIn(LRg), rt=0.6)
        GGa = mx(r"G=-\frac{f'_1}{f'_2}>0", WHITE, 44).move_to([3.8, 2.3, 0])
        GGb = tx("image droite, lunette plus courte", 22, SOFT).next_to(GGa, DOWN, buff=0.25)
        self.p(Write(GGa), FadeIn(GGb), rt=1.0)
        self.dire("Comme $f'_2 < 0$ : $G > 0$, image droite, et un tube plus court ($f'_1 + f'_2$).", lire=2.5)
        self.vider()

        # -------------------------------------------------------------
        #  10. À RETENIR
        # -------------------------------------------------------------
        self.set_q("À retenir")
        items = [
            "Voir gros = voir sous un grand angle : la lunette augmente l'angle.",
            "Système afocal : $F'_1 = F_2$. Objet à l'infini → image à l'infini.",
            "Objectif : $A_1B_1 \\approx f'_1\\,\\alpha$ ; oculaire : $\\alpha' \\approx A_1B_1 / f'_2$.",
            "Grossissement : $G = \\alpha'/\\alpha = -f'_1/f'_2$ (image renversée).",
            "Cercle oculaire : image de l'objectif, diamètre $D/|G|$ ; l'œil s'y place.",
        ]
        LIS = VGroup(*[txm(s, 24, WHITE, w=12.2) if "$" in s else tx(s, 24, WHITE, w=12.2) for s in items])
        LIS.arrange(DOWN, aligned_edge=LEFT, buff=0.38).move_to([0, 0.4, 0])
        puces = VGroup(*[Dot(radius=0.06, color=ABSO).next_to(l, LEFT, buff=0.25) for l in LIS])
        if self.sous_titre is not None:
            self.p(FadeOut(self.sous_titre), rt=0.4)
            self.sous_titre = None
        for l, d in zip(LIS, puces):
            self.p(FadeIn(d, scale=2), FadeIn(l, shift=RIGHT * 0.2), rt=0.6)
            self.pause(1.6)
        self.pause(4.0)

    # =================================================================
    #  VUE 3D : projection maison (caméra Manim fixe)
    # =================================================================
    def vue3d(self):
        x1, f1, f2 = -3.4, 4.5, 1.125
        xF, x2 = x1 + f1, x1 + f1 + f2
        R1 = 1.2
        xc = x2 + f2 * (f1 + f2) / f1
        a = math.radians(8)
        B1 = np.array([xF, -f1 * math.tan(a), 0.0])
        O2 = np.array([x2, 0.0, 0.0])
        th = ValueTracker(0.0)
        ph = ValueTracker(0.0)
        prog = ValueTracker(0.0)
        voirA = ValueTracker(1.0)
        voirB = ValueTracker(1.0)
        Yc = -0.1
        s = 0.95

        def P(p):
            x, y, z = p
            t, f = th.get_value(), ph.get_value()
            x1_ = x * math.cos(t) + z * math.sin(t)
            z1 = -x * math.sin(t) + z * math.cos(t)
            y2 = y * math.cos(f) - z1 * math.sin(f)
            return np.array([x1_ * s, y2 * s + Yc, 0.0])

        def disque(xp, r, n=48):
            return [P(np.array([xp, r * math.cos(2 * PI * k / n), r * math.sin(2 * PI * k / n)])) for k in range(n)]

        def bords():
            pts = []
            for k in range(12):
                u = 2 * PI * k / 12
                pts.append(np.array([0.0, R1 * math.cos(u), R1 * math.sin(u)]))
            pts.append(np.zeros(3))
            return pts

        def chemins(axial):
            out = []
            for b in bords():
                rim = np.array([x1, b[1], b[2]])
                if axial:
                    d = np.array([1.0, 0, 0])
                    C = np.array([xF, 0, 0])
                    dp = d
                else:
                    d = np.array([math.cos(a), -math.sin(a), 0])
                    C = B1
                    dp = (O2 - B1) / np.linalg.norm(O2 - B1)
                p0 = rim - d * (2.2 / d[0])
                q = C + (C - rim) * (f2 / f1)
                pe = q + dp * (2.4 / dp[0])
                out.append([p0, rim, C, q, pe])
            return out

        CA, CB = chemins(True), chemins(False)

        def partiel(pts, fr):
            L = [np.linalg.norm(b - a_) for a_, b in zip(pts[:-1], pts[1:])]
            tot = sum(L) * fr
            res = [pts[0]]
            for (a_, b), l in zip(zip(pts[:-1], pts[1:]), L):
                if tot >= l:
                    res.append(b)
                    tot -= l
                else:
                    res.append(a_ + (b - a_) * (tot / l))
                    break
            return res

        def dessin():
            g = VGroup()
            g.add(Line(P([-6.4, 0, 0]), P([6.0, 0, 0]), color=GRIS2, stroke_width=2))
            for xp, r in ((x1, R1), (x2, 0.6)):
                g.add(Polygon(*disque(xp, r), stroke_color=LENT, stroke_width=2.5, fill_color=LENT, fill_opacity=0.08))
            pf = [P(np.array([xF, y, z])) for y, z in ((-1.0, -1.0), (-1.0, 1.0), (1.0, 1.0), (1.0, -1.0))]
            g.add(Polygon(*pf, stroke_color=SOFT, stroke_width=1.5, fill_opacity=0).set_stroke(opacity=0.6))
            rc = R1 * f2 / f1
            g.add(Polygon(*disque(xc, rc, 32), stroke_color=RES, stroke_width=3, fill_color=RES, fill_opacity=0.3))
            fr = prog.get_value()
            for chemins_, c, v in ((CA, FA, voirA.get_value()), (CB, FB, voirB.get_value())):
                if v < 0.02 or fr < 0.01:
                    continue
                for ch in chemins_:
                    pts = [P(q) for q in partiel(ch, fr)]
                    m = VMobject(stroke_color=c, stroke_width=2.2, stroke_opacity=0.9 * v)
                    m.set_points_as_corners(pts)
                    g.add(m)
            return g

        D3 = always_redraw(dessin)
        self.p(FadeIn(D3), rt=0.6)
        self.dire("Même lunette, vue de côté. Chaque faisceau est un cylindre de rayons qui remplit l'objectif.",
                  lire=0.3)
        self.p(prog.animate.set_value(1.0), rt=4.0, rate_func=linear)
        self.dire("On tourne autour : le cylindre devient un cône, se resserre en un point, puis s'élargit…", lire=0.3)
        self.p(th.animate.set_value(-0.75), ph.animate.set_value(0.35), rt=5.0)
        self.dire("… et l'oculaire le redresse en un nouveau cylindre, plus étroit et plus incliné.", lire=0.3)
        self.p(voirA.animate.set_value(0.0), rt=0.8)
        self.p(th.animate.set_value(-0.95), rt=4.0)
        self.dire("Les deux cylindres de sortie se croisent dans le cercle oculaire (en vert).", lire=0.3)
        self.p(voirA.animate.set_value(1.0), th.animate.set_value(-0.45), ph.animate.set_value(0.25), rt=4.0)
        self.pause(1.5)
        self.dire("En sortie : un faisceau $|G|$ fois plus étroit, et $|G|$ fois plus incliné.", lire=1.5)
        self.p(th.animate.set_value(0.0), ph.animate.set_value(0.0), rt=3.0)
        D3.clear_updaters()
        self.vider()
