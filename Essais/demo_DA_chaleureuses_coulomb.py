from manim import *
import math
import numpy as np

# =====================================================================
#  ESSAI – Direction artistique « Braise » (v3) : fond noir 3B1B + AMBIANCE LUMINEUSE de couleur chaude
#  Plus de projecteur qui suit l'action : un grand halo doux, centré, qui dérive et respire très lentement
#  (les coins restent noirs) ; il ne s'intensifie qu'à l'arrivée du résultat. Le résultat garde sa lueur qui pulse.
#  Même séquence (Première spé 3.1, loi de Coulomb dans l'atome d'hydrogène) sous 6 ambiances :
#    Référence (sans lumière), 1 Ambre, 2 Miel doré, 3 Cuivre, 4 Corail rosé, 5 Prune chaude.
#  Vidéo muette, sans SRT. Partie de boite_a_outils_manim.py. Une seule classe Scene.
# =====================================================================

config.background_color = "#111318"

ZONE_BAS = -2.55
LARGEUR = 13.2

# ---------- Palette « Braise » ----------
TXT = "#F5EFE6"      # texte neutre (blanc chaud)
SOFT = "#A39A8E"     # secondaire
UNIT = "#CFC6BA"     # unités
QC = "#FF7A5C"       # charges (corail)
DC = "#4CC9B0"       # distance (sarcelle)
KC = "#F28CB1"       # constante k (rose)
BOX = "#FFC36B"      # cadre « Expression littérale » (ambre)
RES = "#8EE6A0"      # résultat (vert doux)
HL = "#FFE9A8"       # mise en évidence (or pâle)
LUEUR = "#FFB86B"    # lueur du résultat


# =====================================================================
#  Outils de mise en forme (boîte à outils)
# =====================================================================
def tx(s, fs=28, c=TXT, w=LARGEUR, bold=False):
    t = Text(s, font_size=fs, color=c, weight=BOLD if bold else NORMAL)
    if t.width > w:
        t.scale_to_fit_width(w)
    return t


def mx(s, c=TXT, fs=40):
    return MathTex(s, color=c, font_size=fs)


def val(num, unit, c=TXT, fs=40):
    """Valeur + unité dans une seule MathTex : [0] nombre, [1] unité."""
    m = MathTex(num + r"\,", unit, font_size=fs)
    m[0].set_color(c)
    m[1].set_color(UNIT)
    return VGroup(m[0], VGroup(m[1]))


def carre(num, unit, c, fs=40):
    """(nombre unité)² dans une seule MathTex."""
    m = MathTex("(", num + r"\,", unit, ")^{2}", font_size=fs)
    m[0].set_color(c)
    m[1].set_color(c)
    m[2].set_color(UNIT)
    m[3].set_color(c)
    return m


def frac(n, d, c=TXT):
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


def txm(s, fs=26, c=TXT, w=LARGEUR):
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


def lueur(m, c=LUEUR, force=0.7, n=4, w=5):
    """Lueur : copies de m sans remplissage, traits de plus en plus larges et transparents (derrière m)."""
    g = VGroup()
    for i in range(n, 0, -1):
        cp = m.copy()
        cp.clear_updaters()
        cp.set_fill(opacity=0)
        cp.set_stroke(c, width=w * i, opacity=min(1.0, 0.14 * force / i ** 0.6))
        g.add(cp)
    g.set_z_index(-1)
    return g


# ---------- Ambiances testées ----------
AMBIANCES = [
    dict(nom="Référence · sans lumière", c=None, f=0.0, lueur=LUEUR),
    dict(nom="1 · Ambre", c="#FFA14F", f=1.0),
    dict(nom="2 · Miel doré", c="#FFC870", f=0.85),
    dict(nom="3 · Cuivre", c="#FF6E3A", f=1.0),
    dict(nom="4 · Corail rosé", c="#FF7F7F", f=1.0),
    dict(nom="5 · Prune chaude", c="#C9578F", f=1.2),
]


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

    def vider(self, rt=0.6, garder=()):
        proteges = set()
        for g in (self.temps, self.hdr, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)
        for m in mobs:
            self.remove(m)

    # ---------------- Ambiance lumineuse ----------------
    def installer_ambiance(self, A, n=28, op=0.0085):
        """Grand halo elliptique très doux (n ellipses transparentes), centré un peu au-dessus du milieu.
        Il apparaît en fondu, dérive et respire lentement ; self.amb["I"] règle son intensité (1 normale)."""
        st = self.amb = dict(I=1.0, cI=0.0)
        if A["c"] is None:
            return None
        amb = VGroup(*[Ellipse(width=15.5 * s ** 0.85, height=9.8 * s ** 0.85, stroke_width=0, fill_color=A["c"],
                               fill_opacity=0) for s in [(k + 1) / n for k in range(n)]])
        centre = np.array([0.0, 0.5, 0.0])
        amb.move_to(centre).set_z_index(-10)
        T = self.temps
        o = op * A["f"]

        def vivre(m, dt):
            t = T.get_value()
            st["cI"] += (st["I"] - st["cI"]) * (1 - math.exp(-2.2 * dt))
            m.move_to(centre + np.array([0.5 * math.sin(2 * PI * t / 17), 0.25 * math.sin(2 * PI * t / 11), 0]))
            f = st["cI"] * (0.92 + 0.08 * math.sin(2 * PI * t / 6))
            for c in m:
                c.set_fill(opacity=o * f)
        amb.add_updater(vivre)
        self.add(amb)
        return amb

    def briller(self, m, c, force=1.0, rt=0.8):
        """Surbrillance du résultat : lueur qui pulse doucement derrière m."""
        g = lueur(m, c, 0.7 * force)
        base = [x.get_stroke_opacity() for x in g]
        T = self.temps

        def pulser(x, dt):
            f = 0.78 + 0.22 * math.sin(2 * PI * T.get_value() / 2.4)
            for y, b in zip(x, base):
                y.set_stroke(opacity=b * f)
        g.add_updater(pulser)
        self.p(FadeIn(g), rt=rt)
        return g

    def eclair(self, m, rt=1.0):
        self.p(Circumscribe(m, color=HL, buff=0.12), rt=rt)

    def encadre(self, eq):
        rect = SurroundingRectangle(eq, color=BOX, buff=0.2, corner_radius=0.08, stroke_width=3)
        lab = etiquette("Expression littérale", BOX).next_to(rect, UP, buff=0.06).align_to(rect, LEFT)
        return VGroup(rect, lab)

    def conclusion_txt(self, s, fs=24):
        t = txm(s, fs, TXT, w=12.4)
        return contour(t.to_edge(DOWN, buff=0.55))

    # ---------------- Les deux écrans de la séquence ----------------
    def ecran_atome(self):
        def charge(signe, x):
            b = Circle(radius=0.5, stroke_color=TXT, stroke_width=2, fill_color=QC, fill_opacity=1).move_to([x, 0.5, 0])
            return VGroup(b, MathTex(signe, color="#111318", font_size=60).move_to(b))
        pro, ele = charge("+", -2.6), charge("-", 2.6)
        noms = VGroup(tx("proton", 26).next_to(pro, DOWN, buff=0.2), tx("électron", 26).next_to(ele, DOWN, buff=0.2))
        qs = VGroup(mx("+e", QC, 40).next_to(pro, UP, buff=0.2), mx("-e", QC, 40).next_to(ele, UP, buff=0.2))
        yd = -1.35
        reps = VGroup(*[DashedLine([x, 0.0, 0], [x, yd - 0.15, 0], color=SOFT, stroke_width=1.5, dash_length=0.08)
                        for x in (-2.6, 2.6)])
        fd = DoubleArrow([-2.6, yd, 0], [2.6, yd, 0], buff=0, color=DC, stroke_width=3, tip_length=0.18,
                         max_tip_length_to_length_ratio=0.1)
        ld = mx("d", DC, 40).next_to(fd, DOWN, buff=0.15)
        kw = dict(buff=0, color=TXT, stroke_width=4, tip_length=0.22, max_tip_length_to_length_ratio=0.3)
        f1, f2 = Arrow([-2.1, 0.5, 0], [-0.85, 0.5, 0], **kw), Arrow([2.1, 0.5, 0], [0.85, 0.5, 0], **kw)
        lf = VGroup(mx(r"\vec{F}", TXT, 38).next_to(f1, UP, buff=0.12), mx(r"\vec{F}", TXT, 38).next_to(f2, UP, buff=0.12))
        phr = tx("Charges de signes opposés : elles s'attirent.", 30).move_to([0, -2.55, 0])
        return [VGroup(pro, ele, noms, qs), VGroup(reps, fd, ld), VGroup(f1, f2, lf), phr]

    def ecran_calcul(self):
        fd_ = 30
        d_k = row(mx("k", KC, fd_), mx("=", TXT, fd_), val(r"9{,}0\times10^{9}", r"\mathrm{N\cdot m^{2}\cdot C^{-2}}", TXT, fd_))
        d_e = row(mx("e", QC, fd_), mx("=", TXT, fd_), val(r"1{,}6\times10^{-19}", r"\mathrm{C}", TXT, fd_))
        d_d = row(mx("d", DC, fd_), mx("=", TXT, fd_), val(r"5{,}3\times10^{-11}", r"\mathrm{m}", TXT, fd_))
        lignes = VGroup(d_k, d_e, d_d).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        cadre = SurroundingRectangle(lignes, color=SOFT, buff=0.3, corner_radius=0.15, stroke_width=2)
        tit = tx("Données", 22, SOFT).next_to(cadre, UP, buff=0.12).align_to(cadre, LEFT).shift(RIGHT * 0.15)
        donnees = VGroup(tit, cadre, lignes)
        donnees.to_edge(LEFT, buff=0.5).shift(UP * (1.9 - donnees.get_top()[1]))
        f = 42
        E = row(mx("F_e", TXT, f), mx("=", TXT, f),
                frac(row(mx("k", KC, f), mx(r"\times", TXT, f), mx("e^{2}", QC, f), buff=0.12), mx("d^{2}", DC, f)))
        AN = row(mx("F_e", TXT, f), mx("=", TXT, f),
                 frac(row(val(r"9{,}0\times10^{9}", r"\mathrm{N\cdot m^{2}\cdot C^{-2}}", KC, f), mx(r"\times", TXT, f),
                          carre(r"1{,}6\times10^{-19}", r"\mathrm{C}", QC, f), buff=0.2),
                      carre(r"5{,}3\times10^{-11}", r"\mathrm{m}", DC, f)))
        RR = row(mx("F_e", TXT, f), mx("=", TXT, f), val(r"8{,}2\times10^{-8}", r"\mathrm{N}", RES, f))
        page = VGroup(E, AN, RR).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        x0 = donnees.get_right()[0] + 0.5
        ajuster(page, config.frame_width / 2 - 0.75 - x0, 1.75 - ZONE_BAS)
        page.shift(UP * (1.75 - page.get_top()[1]))
        page.shift(RIGHT * (x0 - page.get_left()[0]))
        boite = self.encadre(E)
        lab_an = etiquette("Application numérique", SOFT).next_to(AN, UP, buff=0.08).align_to(AN, LEFT)
        concl = self.conclusion_txt(r"L'électron est attiré par le proton avec une force de $8{,}2\times10^{-8}\ \mathrm{N}.$")
        return donnees, VGroup(E, boite), VGroup(lab_an, AN), RR, concl

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.temps = ValueTracker(0)
        self.temps.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(self.temps)
        self.hdr = tx("3.1 · Loi de Coulomb", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)
        for A in AMBIANCES:
            self.sequence(A)
        self.pause(1.5)

    def sequence(self, A):
        c_lueur = A.get("lueur") or interpolate_color(ManimColor(A["c"]), ManimColor(WHITE), 0.3)
        amb = self.installer_ambiance(A)                     # fondu d'entrée géré par l'intensité
        nom = tx(A["nom"], 46, TXT, bold=True)
        ct = Text(A["nom"], font_size=18, color=TXT)
        cr = RoundedRectangle(corner_radius=0.12, width=ct.width + 0.35, height=ct.height + 0.22, stroke_width=0,
                              fill_color=TXT, fill_opacity=0.08)
        chip = VGroup(cr, ct.move_to(cr)).to_corner(UR, buff=0.56)
        self.p(FadeIn(nom, shift=UP * 0.2), rt=0.8)
        self.pause(1.2)
        self.p(FadeOut(nom), FadeIn(chip), rt=0.6)

        # Écran 1 : le schéma
        charges, dist, forces, phr = self.ecran_atome()
        self.p(LaggedStart(GrowFromCenter(charges[0]), GrowFromCenter(charges[1]), FadeIn(charges[2]), FadeIn(charges[3]),
                           lag_ratio=0.2), rt=1.2)
        self.p(Create(dist[0]), GrowFromCenter(dist[1]), FadeIn(dist[2]), GrowArrow(forces[0]), GrowArrow(forces[1]),
               FadeIn(forces[2]), rt=1.0)
        self.p(FadeIn(phr, shift=UP * 0.1), rt=0.6)
        self.pause(2.0)
        self.vider(rt=0.5, garder=(amb, chip))

        # Écran 2 : le calcul rédigé ; le résultat s'allume
        donnees, E, AN, RR, concl = self.ecran_calcul()
        self.p(FadeIn(donnees[0]), Create(donnees[1]), FadeIn(donnees[2]), rt=0.9)
        self.p(Write(E[0]), Create(E[1][0]), FadeIn(E[1][1]), rt=1.0)
        self.p(FadeIn(AN, shift=UP * 0.1), rt=0.8)
        self.pause(1.0)
        self.p(Write(RR), rt=1.0)
        self.amb["I"] = 1.35                                 # seul moment où l'ambiance s'intensifie
        self.briller(RR[2], c_lueur, 1.0)
        self.eclair(RR[2])
        self.amb["I"] = 1.0
        self.p(FadeIn(concl, shift=UP * 0.15), rt=0.8)
        self.pause(2.6)

        # Sortie : le contenu part, puis la lumière s'éteint
        self.vider(rt=0.6, garder=(amb,))
        self.amb["I"] = 0.0
        self.pause(1.0)
        if amb is not None:
            amb.clear_updaters()
            self.remove(amb)
