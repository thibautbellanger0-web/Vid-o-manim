from manim import *
import math
import numpy as np

# =====================================================================
#  ESSAI – 4 directions artistiques chaleureuses (fond noir 3B1B + lumière dynamique)
#  Même séquence jouée 4 fois à la suite : Première spé 3.1, loi de Coulomb dans l'atome d'hydrogène.
#    A · Braise           : projecteur ambre qui suit ce dont on parle
#    B · Lampe de bureau  : halo fixe qui respire, en haut à gauche
#    C · Néon chaud       : traits lumineux + reflet qui balaie l'écran
#    D · Crépuscule       : horizon chaud en bas + poussières lumineuses
#  Vidéo muette, sans SRT : le rythme est donné par les durées d'animation.
#  Partie de boite_a_outils_manim.py (outils de mise en forme et gestes 3B1B), couleurs prises dans la DA courante.
#  Une seule classe Scene (main.yml rend toutes les scènes du fichier).
# =====================================================================

config.background_color = "#111318"

ZONE_BAS = -2.55
LARGEUR = 13.2

DAS = [
    dict(nom="A · Braise", desc="Un projecteur ambre suit ce dont on parle",
         fond="#111318", txt="#F5EFE6", soft="#A39A8E", unit="#CFC6BA",
         q="#FF7A5C", d="#4CC9B0", k="#F28CB1", box="#FFC36B", res="#8EE6A0", hl="#FFE9A8",
         lum="#FFA14F", lueur="#FFB86B", force=0.7, neon=False),
    dict(nom="B · Lampe de bureau", desc="Un halo fixe qui respire, en haut à gauche",
         fond="#111318", txt="#EFE6D6", soft="#A8A091", unit="#CCC3B4",
         q="#D9734E", d="#7FA7C9", k="#C79BD8", box="#E9B949", res="#9ED89A", hl="#FFE08A",
         lum="#FF9A5C", lueur="#FFD9A0", force=0.4, neon=False),
    dict(nom="C · Néon chaud", desc="Des traits lumineux et un reflet qui balaie l'écran",
         fond="#0E0D12", txt="#FFF4EA", soft="#A79FB0", unit="#D2C9D6",
         q="#FF5C8A", d="#B69CFF", k="#5EE6D0", box="#FF9E3D", res="#7CFFB2", hl="#FFF06A",
         lum="#FFAA78", lueur="#FF9E3D", force=1.0, neon=True),
    dict(nom="D · Crépuscule", desc="Un horizon chaud et des poussières lumineuses",
         fond="#111318", txt="#F7EFE3", soft="#A59C92", unit="#D0C7BC",
         q="#FF9B71", d="#5ED3C3", k="#C3A6FF", box="#F6C453", res="#8EE6A0", hl="#FFE9A8",
         lum="#FF8240", lueur="#FFB27A", force=0.7, neon=False),
]


# =====================================================================
#  Outils de mise en forme (boîte à outils, couleurs en paramètre)
# =====================================================================
def tx(s, fs=28, c=WHITE, w=LARGEUR, bold=False):
    t = Text(s, font_size=fs, color=c, weight=BOLD if bold else NORMAL)
    if t.width > w:
        t.scale_to_fit_width(w)
    return t


def mx(s, c=WHITE, fs=40):
    return MathTex(s, color=c, font_size=fs)


def val(num, unit, c, cu, fs=40):
    """Valeur + unité dans une seule MathTex : [0] nombre, [1] unité."""
    m = MathTex(num + r"\,", unit, font_size=fs)
    m[0].set_color(c)
    m[1].set_color(cu)
    return VGroup(m[0], VGroup(m[1]))


def carre(num, unit, c, cu, fs=40):
    """(nombre unité)² dans une seule MathTex : [0] parenthèse, [1] nombre, [2] unité, [3] )²."""
    m = MathTex("(", num + r"\,", unit, ")^{2}", font_size=fs)
    m[0].set_color(c)
    m[1].set_color(c)
    m[2].set_color(cu)
    m[3].set_color(c)
    return m


def frac(n, d, c=WHITE):
    w = max(n.width, d.width) + 0.2
    bar = Line(LEFT * w / 2, RIGHT * w / 2, color=c, stroke_width=3)
    return VGroup(n, bar, d).arrange(DOWN, buff=0.12)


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
    g = VGroup(*parts).arrange(RIGHT, buff=0.12)
    return ajuster(g, w)


def etiquette(s, c):
    t = Text(s, font_size=16, color=c)
    r = RoundedRectangle(corner_radius=0.08, width=t.width + 0.25, height=t.height + 0.16,
                         stroke_color=c, stroke_width=1.5, fill_color=c, fill_opacity=0.12)
    return VGroup(r, t.move_to(r))


def contour(m, w=5):
    m.set_stroke(BLACK, width=w, background=True)
    return m


# =====================================================================
#  Lumière (nouveau) : halos faits de cercles très transparents, lueurs faites de copies du trait
# =====================================================================
def halo_rond(c, R, n=18, op=0.013, expo=0.8):
    """Flaque de lumière : n disques concentriques très transparents (plus dense au centre)."""
    return VGroup(*[Circle(radius=R * ((k + 1) / n) ** expo, stroke_width=0, fill_color=c, fill_opacity=op)
                    for k in range(n)])


def lueur(m, c, force=1.0, n=4, w=5):
    """Lueur néon : copies de m sans remplissage, traits de plus en plus larges et transparents (derrière m)."""
    g = VGroup()
    for i in range(n, 0, -1):
        cp = m.copy()
        cp.clear_updaters()
        cp.set_fill(opacity=0)
        cp.set_stroke(c, width=w * i, opacity=min(1.0, 0.14 * force / i ** 0.6))
        g.add(cp)
    g.set_z_index(-1)
    return g


# =====================================================================
class DemoDAChaleureuses(Scene):
    # ---------------- Horloge ----------------
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def at(self, t):
        if t > self.t + 0.02:
            self.wait(t - self.t)
            self.t = t

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    # ---------------- Effacer ----------------
    def vider(self, rt=0.6, garder=()):
        proteges = set()
        for g in (self.temps, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)
        for m in mobs:
            self.remove(m)

    def fixes(self):
        return (self.decor, self.hdr, self.chip)

    # ---------------- Lumière de la DA ----------------
    def installer_lumiere(self):
        D = self.da
        fond = Rectangle(width=config.frame_width + 1, height=config.frame_height + 1, stroke_width=0,
                         fill_color=D["fond"], fill_opacity=1).set_z_index(-20)
        lum = VGroup()
        T = self.temps
        if D["nom"].startswith("A"):
            spot = halo_rond(D["lum"], 3.4, n=18, op=0.014)
            base = [c.get_fill_opacity() for c in spot]
            spot.move_to(self.cible)

            def suivre(m, dt):
                m.shift((self.cible - m.get_center()) * min(1.0, 2.2 * dt))
                f = 0.85 + 0.15 * math.sin(2 * PI * T.get_value() / 5)
                for c, b in zip(m, base):
                    c.set_fill(opacity=b * f)
            spot.add_updater(suivre)
            lum.add(spot)
        elif D["nom"].startswith("B"):
            lampe = halo_rond(D["lum"], 8.0, n=22, op=0.012, expo=0.7).move_to([-6.4, 3.9, 0])
            base = [c.get_fill_opacity() for c in lampe]

            def respirer(m, dt):
                f = 0.78 + 0.22 * math.sin(2 * PI * T.get_value() / 6)
                for c, b in zip(m, base):
                    c.set_fill(opacity=b * f)
            lampe.add_updater(respirer)
            lum.add(lampe)
        elif D["nom"].startswith("C"):
            ns = 11
            bande = VGroup()
            for i in range(ns):
                x = (i - ns / 2) * 0.16
                op = 0.075 * math.exp(-((i - (ns - 1) / 2) / 2.6) ** 2)
                bande.add(Polygon([x - 1.2, -4.6, 0], [x - 1.04, -4.6, 0], [x + 1.36, 4.6, 0], [x + 1.2, 4.6, 0],
                                  stroke_width=0, fill_color=D["lum"], fill_opacity=op))
            bande.move_to([-9.5, 0, 0])

            def balayer(m, dt):
                m.shift(RIGHT * 2.4 * dt)
                if m.get_center()[0] > 10.5:
                    m.move_to([-10.5, 0, 0])
            bande.add_updater(balayer)
            lum.add(bande)
        else:
            n = 16
            horizon = VGroup()
            for k in range(n):
                s = (k + 1) / n
                c = interpolate_color(ManimColor("#FF5A3C"), ManimColor("#FFA64D"), 1 - s)
                horizon.add(Ellipse(width=17 * s ** 0.8, height=5.2 * s ** 0.8, stroke_width=0,
                                    fill_color=c, fill_opacity=0.017).move_to([0, -4.7, 0]))
            base = [c.get_fill_opacity() for c in horizon]

            def onduler(m, dt):
                f = 0.82 + 0.18 * math.sin(2 * PI * T.get_value() / 8)
                for c, b in zip(m, base):
                    c.set_fill(opacity=b * f)
            horizon.add_updater(onduler)
            lum.add(horizon)
            rng = np.random.default_rng(7)
            for _ in range(14):
                dot = Dot([rng.uniform(-6.6, 6.6), rng.uniform(-4.1, -0.6), 0], radius=0.028, color="#FFC985")
                v = rng.uniform(0.18, 0.34)

                def monter(m, dt, v=v):
                    m.shift(UP * v * dt)
                    y = m.get_center()[1]
                    if y > -0.4:
                        m.move_to([m.get_center()[0], -4.1, 0])
                        y = -4.1
                    u = (y + 4.1) / 3.7
                    m.set_fill(opacity=0.75 * math.sin(PI * max(0.0, min(1.0, u))))
                dot.add_updater(monter)
                lum.add(dot)
        lum.set_z_index(-10)
        return VGroup(fond, lum)

    def viser(self, m):
        """Le projecteur (DA A) part vers m."""
        self.cible = np.array(m.get_center())

    def briller(self, m, force=1.0, rt=0.8):
        """Lueur qui pulse doucement derrière m."""
        D = self.da
        g = lueur(m, D["lueur"], force * D["force"])
        base = [c.get_stroke_opacity() for c in g]
        T = self.temps

        def pulser(x, dt):
            f = 0.78 + 0.22 * math.sin(2 * PI * T.get_value() / 2.4)
            for c, b in zip(x, base):
                c.set_stroke(opacity=b * f)
        g.add_updater(pulser)
        self.p(FadeIn(g), rt=rt)
        return g

    def neon(self, m, force=0.5):
        """DA C seulement : les objets clés brillent aussi."""
        if self.da["neon"]:
            return self.briller(m, force, rt=0.5)
        return None

    # ---------------- Gestes 3B1B (couleurs de la DA) ----------------
    def designer(self, m, rt=1.0):
        self.viser(m)
        self.p(Indicate(m, scale_factor=1.1, color=self.da["hl"]), rt=rt)

    def eclair(self, m, rt=1.0):
        self.p(Circumscribe(m, color=self.da["hl"], buff=0.12), rt=rt)

    def vol(self, source, cible, rt=0.9):
        self.viser(cible)
        self.p(TransformFromCopy(source, cible, path_arc=-60 * DEGREES), rt=rt)

    def encadre(self, eq, rt=1.0):
        c = self.da["box"]
        rect = SurroundingRectangle(eq, color=c, buff=0.2, corner_radius=0.08, stroke_width=3)
        lab = etiquette("Expression littérale", c).next_to(rect, UP, buff=0.06).align_to(rect, LEFT)
        self.p(Create(rect), FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return VGroup(rect, lab)

    def tag_an(self, m, rt=0.4):
        lab = etiquette("Application numérique", self.da["soft"]).next_to(m, UP, buff=0.08).align_to(m, LEFT)
        self.p(FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return lab

    def conclusion(self, s, fs=24, rt=1.0):
        t = txm(s, fs, self.da["txt"], w=12.4) if "$" in s else tx(s, fs, self.da["txt"], w=12.4)
        contour(t.to_edge(DOWN, buff=0.55))
        self.p(FadeIn(t, shift=UP * 0.15), rt=rt)
        return t

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.temps = ValueTracker(0)
        self.temps.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(self.temps)
        for da in DAS:
            self.sequence(da)
        self.pause(2.0)

    def sequence(self, D):
        self.da = D
        TXT, SOFT, UNIT = D["txt"], D["soft"], D["unit"]
        QC, DC, KC = D["q"], D["d"], D["k"]

        # ---------- Carte de titre de la DA ----------
        titre = VGroup(tx(D["nom"], 54, TXT, bold=True), tx(D["desc"], 28, SOFT)).arrange(DOWN, buff=0.35)
        self.cible = np.array(titre[0].get_center())
        self.decor = self.installer_lumiere()
        self.add(self.decor[0])
        self.p(FadeIn(self.decor[1]), FadeIn(titre, shift=UP * 0.2), rt=1.2)
        self.pause(2.6)
        self.hdr = tx("3.1 · Loi de Coulomb", 22, SOFT).to_corner(UL, buff=0.56)
        ct = Text(D["nom"], font_size=18, color=TXT)
        cr = RoundedRectangle(corner_radius=0.12, width=ct.width + 0.35, height=ct.height + 0.22, stroke_width=0,
                              fill_color=TXT, fill_opacity=0.08)
        self.chip = VGroup(cr, ct.move_to(cr)).to_corner(UR, buff=0.56)
        self.p(FadeOut(titre), FadeIn(self.hdr), FadeIn(self.chip), rt=0.8)

        # ---------- 1. L'atome d'hydrogène : deux charges qui s'attirent ----------
        def charge(signe, x):
            b = Circle(radius=0.5, stroke_color=TXT, stroke_width=2, fill_color=QC, fill_opacity=1).move_to([x, 0.5, 0])
            s = MathTex(signe, color=D["fond"], font_size=60).move_to(b)
            return VGroup(b, s)
        pro, ele = charge("+", -2.6), charge("-", 2.6)
        l_pro = tx("proton", 26, TXT).next_to(pro, DOWN, buff=0.2)
        l_ele = tx("électron", 26, TXT).next_to(ele, DOWN, buff=0.2)
        q_pro = mx("+e", QC, 40).next_to(pro, UP, buff=0.2)
        q_ele = mx("-e", QC, 40).next_to(ele, UP, buff=0.2)
        self.viser(pro)
        self.p(GrowFromCenter(pro), FadeIn(l_pro), FadeIn(q_pro, shift=DOWN * 0.1), rt=1.0)
        self.pause(0.6)
        self.viser(ele)
        self.p(GrowFromCenter(ele), FadeIn(l_ele), FadeIn(q_ele, shift=DOWN * 0.1), rt=1.0)
        self.neon(VGroup(pro[0], ele[0]), 0.6)
        self.pause(0.6)
        yd = -1.35
        reps = VGroup(*[DashedLine([x, 0.0, 0], [x, yd - 0.15, 0], color=SOFT, stroke_width=1.5, dash_length=0.08)
                        for x in (-2.6, 2.6)])
        fd = DoubleArrow([-2.6, yd, 0], [2.6, yd, 0], buff=0, color=DC, stroke_width=3, tip_length=0.18,
                         max_tip_length_to_length_ratio=0.1)
        ld = mx("d", DC, 40).next_to(fd, DOWN, buff=0.15)
        self.viser(fd)
        self.p(Create(reps), GrowFromCenter(fd), FadeIn(ld), rt=1.0)
        self.pause(0.6)
        f1 = Arrow([-2.1, 0.5, 0], [-0.85, 0.5, 0], buff=0, color=TXT, stroke_width=4, tip_length=0.22,
                   max_tip_length_to_length_ratio=0.3)
        f2 = Arrow([2.1, 0.5, 0], [0.85, 0.5, 0], buff=0, color=TXT, stroke_width=4, tip_length=0.22,
                   max_tip_length_to_length_ratio=0.3)
        lf1 = mx(r"\vec{F}", TXT, 38).next_to(f1, UP, buff=0.12)
        lf2 = mx(r"\vec{F}", TXT, 38).next_to(f2, UP, buff=0.12)
        self.cible = np.array([0.0, 0.5, 0.0])
        self.p(GrowArrow(f1), GrowArrow(f2), FadeIn(lf1), FadeIn(lf2), rt=1.0)
        self.neon(VGroup(f1, f2), 0.6)
        phr = tx("Charges de signes opposés : elles s'attirent.", 30, TXT).move_to([0, -2.55, 0])
        self.p(FadeIn(phr, shift=UP * 0.1), rt=0.8)
        self.pause(2.0)
        self.vider(garder=self.fixes())

        # ---------- 2. La loi de Coulomb, en grand ----------
        fs = 72
        k_ = mx("k", KC, fs)
        qq = mx(r"|q_1 \times q_2|", QC, fs)
        dd = mx("d^{2}", DC, fs)
        loi = row(mx("F", TXT, fs), mx("=", TXT, fs), frac(row(k_, mx(r"\times", TXT, fs), qq, buff=0.15), dd, TXT),
                  buff=0.25).move_to([0, 0.7, 0])
        self.viser(loi)
        self.p(Write(loi), rt=1.6)
        g_loi = self.neon(loi, 0.5)
        self.designer(k_)
        self.designer(qq)
        self.designer(dd)
        kval = row(mx("k", KC, 44), mx("=", TXT, 44),
                   val(r"9{,}0\times10^{9}", r"\mathrm{N\cdot m^{2}\cdot C^{-2}}", TXT, UNIT, 44)).move_to([0, -1.6, 0])
        self.viser(kval)
        self.p(FadeIn(kval, shift=UP * 0.15), rt=0.8)
        self.pause(2.0)
        self.vider(garder=self.fixes())

        # ---------- 3. Calcul rédigé pour l'atome d'hydrogène ----------
        fd_ = 30
        d_k = row(mx("k", KC, fd_), mx("=", TXT, fd_), val(r"9{,}0\times10^{9}", r"\mathrm{N\cdot m^{2}\cdot C^{-2}}", TXT, UNIT, fd_))
        d_e = row(mx("e", QC, fd_), mx("=", TXT, fd_), val(r"1{,}6\times10^{-19}", r"\mathrm{C}", TXT, UNIT, fd_))
        d_d = row(mx("d", DC, fd_), mx("=", TXT, fd_), val(r"5{,}3\times10^{-11}", r"\mathrm{m}", TXT, UNIT, fd_))
        lignes = VGroup(d_k, d_e, d_d).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        cadre = SurroundingRectangle(lignes, color=SOFT, buff=0.3, corner_radius=0.15, stroke_width=2)
        tit = tx("Données", 22, SOFT).next_to(cadre, UP, buff=0.12).align_to(cadre, LEFT).shift(RIGHT * 0.15)
        donnees = VGroup(tit, cadre, lignes)
        donnees.to_edge(LEFT, buff=0.5).shift(UP * (1.9 - donnees.get_top()[1]))
        self.viser(donnees)
        self.p(FadeIn(tit), Create(cadre), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.15) for l in lignes], lag_ratio=0.25),
               rt=1.4)
        self.pause(0.8)

        f = 42
        E = row(mx("F_e", TXT, f), mx("=", TXT, f),
                frac(row(mx("k", KC, f), mx(r"\times", TXT, f), mx("e^{2}", QC, f), buff=0.12), mx("d^{2}", DC, f), TXT))
        an_k = val(r"9{,}0\times10^{9}", r"\mathrm{N\cdot m^{2}\cdot C^{-2}}", KC, UNIT, f)
        an_e = carre(r"1{,}6\times10^{-19}", r"\mathrm{C}", QC, UNIT, f)
        an_d = carre(r"5{,}3\times10^{-11}", r"\mathrm{m}", DC, UNIT, f)
        fois = mx(r"\times", TXT, f)
        AN = row(mx("F_e", TXT, f), mx("=", TXT, f), frac(row(an_k, fois, an_e, buff=0.2), an_d, TXT))
        RR = row(mx("F_e", TXT, f), mx("=", TXT, f), val(r"8{,}2\times10^{-8}", r"\mathrm{N}", D["res"], UNIT, f))
        page = VGroup(E, AN, RR).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        x0 = donnees.get_right()[0] + 0.5
        ajuster(page, config.frame_width / 2 - 0.75 - x0, 1.75 - ZONE_BAS)
        page.shift(UP * (1.75 - page.get_top()[1]))
        page.shift(RIGHT * (x0 - page.get_left()[0]))

        self.viser(E)
        self.p(Write(E), rt=1.2)
        boite = self.encadre(E)
        g_e = self.neon(E, 0.4)
        self.pause(0.8)
        tag = self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), Write(AN[2][1]), Write(fois), rt=0.7)
        self.vol(d_k[2], an_k)
        self.vol(d_e[2], an_e)
        self.vol(d_d[2], an_d)
        self.pause(0.8)
        self.viser(RR)
        self.p(Write(RR), rt=1.0)
        g_rr = self.briller(RR[2], 1.0)
        self.eclair(RR[2])
        concl = self.conclusion(r"L'électron est attiré par le proton avec une force de $8{,}2\times10^{-8}\ \mathrm{N}.$")
        self.pause(3.0)

        # ---------- Fin de la DA : tout part, lumière comprise ----------
        self.vider(rt=0.8, garder=())
