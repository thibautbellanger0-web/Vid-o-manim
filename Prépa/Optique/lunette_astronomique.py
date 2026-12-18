from manim import *
import math
import numpy as np

# =====================================================================
#  Prépa (MPSI / PCSI) · Optique géométrique · La lunette astronomique
#  Vidéo autonome sous-titrée (≤ 5 min), construite à partir de boite_a_outils_manim.py.
#  1. Pourquoi un objet « paraît gros » : l'angle et l'image sur la rétine
#  2. Rappel : lentille mince convergente (rayons particuliers, faisceau parallèle incliné)
#  3. L'objectif : image intermédiaire A1B1 dans le plan focal image
#  4. L'oculaire : système afocal (F'1 = F2), faisceaux émergents parallèles, angle α'
#  5. Grossissement G = α'/α = −f'1/f'2
#  6. Construction d'un rayon quelconque (foyer secondaire)
#  7. Cercle oculaire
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
        #  1. POURQUOI UN OBJET PARAÎT GROS : L'ANGLE
        # -------------------------------------------------------------
        self.set_q("1 · Voir « gros », c'est voir sous un grand angle")
        xo, R = 3.6, 1.15                          # centre de l'œil, rayon
        xP = xo - 0.85 * R                         # cristallin
        xr = xo + R                                # rétine (fond de l'œil)
        globe = Circle(radius=R, stroke_color=LENT, stroke_width=3).move_to([xo, Y, 0])
        crist = Ellipse(width=0.22, height=0.75, stroke_color=LENT, stroke_width=2.5,
                        fill_color=LENT, fill_opacity=0.15).move_to([xP, Y, 0])
        retine = Arc(radius=R, start_angle=-0.55, angle=1.1, arc_center=[xo, Y, 0], color="#C0392B", stroke_width=6)
        OEIL = VGroup(globe, crist, retine)
        L_oeil = tx("œil", 22, SOFT).next_to(globe, UP, buff=0.15)
        L_ret = tx("rétine", 20, "#E57373").next_to(retine, RIGHT, buff=0.12)
        self.p(FadeIn(OEIL), FadeIn(L_oeil), FadeIn(L_ret), rt=0.8)
        xs = -5.6
        alpha = ValueTracker(0.12)

        def scene_angle():
            a = alpha.get_value()
            h = (xP - xs) * math.tan(a / 2)
            lune = Circle(radius=h, stroke_width=0, fill_color="#D9D4C7", fill_opacity=1).move_to([xs, Y, 0])
            hi = (xr - xP) * math.tan(a / 2)
            r1 = Line([xs, Y + h, 0], [xr, Y - hi, 0], color=FB, stroke_width=3)
            r2 = Line([xs, Y - h, 0], [xr, Y + hi, 0], color=FB, stroke_width=3)
            img = Line([xr - 0.02, Y - hi, 0], [xr - 0.02, Y + hi, 0], color=ABSO, stroke_width=7)
            arc = angle_arc([xP, Y, 0], PI - a / 2, PI + a / 2, 1.3)
            lab = mx(r"\alpha", ANG, 36).move_to([xP - 1.6, Y, 0])
            return VGroup(lune, r1, r2, img, arc, lab)
        SA = always_redraw(scene_angle)
        self.p(FadeIn(SA), rt=0.8)
        self.dire("Un astre est très loin : on ne peut pas s'en approcher.")
        self.dire("Ce que l'œil perçoit, c'est l'angle $\\alpha$ sous lequel on voit l'objet.")
        Ltaille = txm("taille de l'image sur la rétine $\\approx f_{\\text{œil}}\\,\\alpha$", 22, ABSO)
        Ltaille.move_to([0.2, -1.75, 0])
        self.p(FadeIn(Ltaille), rt=0.5)
        self.dire("Les deux rayons passent par le cristallin : l'image sur la rétine est proportionnelle à $\\alpha$.")
        self.dire("Si l'angle grandit, l'image sur la rétine grandit : l'objet paraît plus gros.", lire=0.5)
        self.p(alpha.animate.set_value(0.42), rt=3.0)
        self.pause(1.0)
        self.dire("La lunette ne rapproche rien : elle augmente l'angle. C'est toute l'idée.", c=ABSO)
        self.p(alpha.animate.set_value(0.12), rt=1.5)
        SA.clear_updaters()
        self.vider()

        # -------------------------------------------------------------
        #  2. RAPPEL : LENTILLE CONVERGENTE
        # -------------------------------------------------------------
        self.set_q("2 · Rappel : la lentille convergente")
        f = 2.0
        AX = Line([-6.6, Y, 0], [6.6, Y, 0], color=GRIS2, stroke_width=2)
        L0 = lentille(0, Y, 1.7)
        F0 = point_foyer(-f, Y, "F")
        Fp0 = point_foyer(f, Y, "F'")
        O0 = point_foyer(0, Y, "O").shift(RIGHT * 0.22)
        self.p(Create(AX), FadeIn(L0), FadeIn(F0), FadeIn(Fp0), FadeIn(O0), rt=0.8)
        xa, hb = -4.0, 1.0
        xi = 1 / (1 / f + 1 / xa)                  # conjugaison : 1/OA' − 1/OA = 1/f'
        hi = hb * xi / xa
        OBJ = Arrow([xa, Y, 0], [xa, Y + hb, 0], buff=0, color=WHITE, stroke_width=4, tip_length=0.2)
        LB = mx("B", WHITE, 30).next_to(OBJ, UP, buff=0.08)
        self.p(GrowArrow(OBJ), FadeIn(LB), rt=0.5)
        r1 = rayon([[xa, Y + hb, 0], [0, Y + hb, 0], [xi, Y + hi, 0], [5.6, Y + hb + (hi - hb) / xi * 5.6, 0]], FA)
        r2 = rayon([[xa, Y + hb, 0], [0, Y, 0], [5.6, Y - hb / xa * 5.6, 0]], FA)
        r3 = rayon([[xa, Y + hb, 0], [0, Y + hi, 0], [5.6, Y + hi, 0]], FA)
        self.dire("Parallèle à l'axe → ressort en passant par $F'$.", lire=0.2)
        self.tracer([r1], rt=1.7)
        self.dire("Passant par $O$ → non dévié.", lire=0.2)
        self.tracer([r2], rt=1.7)
        self.dire("Passant par $F$ → ressort parallèle à l'axe.", lire=0.2)
        self.tracer([r3], rt=1.7)
        IMG = Arrow([xi, Y, 0], [xi, Y + hi, 0], buff=0, color=WHITE, stroke_width=4, tip_length=0.2)
        LB1 = mx("B'", WHITE, 30).next_to(IMG, DOWN, buff=0.08)
        self.p(GrowArrow(IMG), FadeIn(LB1), rt=0.5)
        self.pause(1.5)
        self.p(*[FadeOut(m) for m in (OBJ, LB, r1, r2, r3, IMG, LB1)], rt=0.5)
        # faisceau parallèle incliné
        a = 0.22
        yb = -f * math.tan(a)
        Pfoc = DashedLine([f, Y - 1.9, 0], [f, Y + 1.9, 0], color=SOFT, stroke_width=2)
        LPf = tx("plan focal image", 18, SOFT).next_to(Pfoc, UP, buff=0.05)
        RA = [rayon([[-6.0, Y + h + 6.0 * math.tan(a), 0], [0, Y + h, 0], [f, Y + yb, 0],
                     [3.6, Y + yb + (yb - h) / f * 1.6, 0]], FB) for h in (1.4, 0.7, 0.0, -0.7, -1.4)]
        self.dire("Le point clé : un faisceau parallèle incliné converge en un point du plan focal image.", lire=0.5)
        self.p(Create(Pfoc), FadeIn(LPf), rt=0.5)
        self.tracer(RA, rt=3.1)
        DB = Dot([f, Y + yb, 0], radius=0.07, color=ABSO)
        self.p(FadeIn(DB, scale=2), rt=0.4)
        self.pause(1.2)
        self.dire("Et à l'envers : un point du plan focal objet donne un faisceau parallèle.")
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
        self.dire("L'objectif $L_1$ reçoit la lumière d'un objet à l'infini : $A$ sur l'axe, $B$ hors de l'axe.", lire=0.4)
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

        # -------------------------------------------------------------
        #  6. RAYON QUELCONQUE (FOYER SECONDAIRE)
        # -------------------------------------------------------------
        self.set_q("6 · Construire un rayon quelconque")
        self.p(*[FadeOut(m) for m in (GG, EX, ARp, LRp, RefA, ARa, LRa, RefB)], rt=0.4)
        self.p(*[x for r in RA + RA2 + RB + RB2 for x in (r[0].animate.set_stroke(opacity=0.15),
                                                         r[1].animate.set_fill(opacity=0.15))], rt=0.5)
        hq = 1.1
        P0 = [-6.8, Y + hq + (x1 + 6.8) * math.tan(a), 0]
        P1 = [x1, Y + hq, 0]
        par = DashedLine([x1 - 1.5, Y + 1.5 * math.tan(a), 0], [xF, Y + yB1, 0], color=ABSO, stroke_width=2.5)
        self.dire("Rayon quelconque sur $L_1$ : on trace la parallèle passant par $O_1$.", lire=0.4)
        rq = rayon([P0, P1], WHITE, sw=4)
        self.tracer([rq], rt=1.4)
        self.p(Create(par), rt=0.9)
        phi = Dot([xF, Y + yB1, 0], radius=0.08, color=ABSO)
        Lphi = mx(r"\varphi'_1", ABSO, 30).next_to(phi, LEFT, buff=0.15).shift(DOWN * 0.2)
        contour(Lphi)
        self.dire("Elle coupe le plan focal image au foyer secondaire $\\varphi'_1$ : le rayon émergent y passe.", lire=0.4)
        self.p(FadeIn(phi, scale=2), FadeIn(Lphi), rt=0.5)
        qq = Y + yB1 + (yB1 - hq) * f2 / f1
        rq2 = rayon([P1, [xF, Y + yB1, 0], [x2, qq, 0]], WHITE, sw=4)
        self.tracer([rq2], rt=1.7)
        self.pause(0.6)
        aux2 = DashedLine([xF, Y + yB1, 0], [x2 + 0.9, Y + sB * 0.9, 0], color=ABSO, stroke_width=2.5)
        rq3 = rayon([[x2, qq, 0], [xe, qq + sB * (xe - x2), 0]], WHITE, sw=4)
        self.dire("Dans $L_2$ : il sort parallèle à $(\\varphi'_1 O_2)$. C'est exactement le chemin du faisceau de $B$.", lire=0.4)
        self.p(Create(aux2), rt=0.7)
        self.tracer([rq3], rt=1.4)
        self.pause(2.0)
        self.p(*[FadeOut(m) for m in (rq, rq2, rq3, par, aux2, phi, Lphi)],
               *[x for r in RA + RA2 + RB + RB2 for x in (r[0].animate.set_stroke(opacity=1),
                                                        r[1].animate.set_fill(opacity=1))], rt=0.6)

        # -------------------------------------------------------------
        #  7. CERCLE OCULAIRE
        # -------------------------------------------------------------
        self.set_q("7 · Le cercle oculaire : où placer l'œil")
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
