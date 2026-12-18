from manim import *
import math
import numpy as np

# =====================================================================
#  ESSAI – Direction artistique « Braise » (v2) : fond noir 3B1B + projecteur ambre DYNAMIQUE
#  Séquence : Première spé 3.1, loi de Coulomb dans l'atome d'hydrogène.
#  Le projecteur :
#    - est ÉTEINT par défaut (écran 3B1B pur) ;
#    - s'allume en grandissant depuis un point quand on désigne quelque chose, puis s'éteint seul ;
#    - prend la taille de ce qu'on montre : serré sur un détail (k, d²), large sur un ensemble (atome, ligne de calcul) ;
#    - sur un résultat : éclat large qui se resserre, puis lueur qui pulse.
#  Outils : self.eclairer(m, R=None, I=1, duree=2.5), self.eteindre() ; designer et vol allument le projecteur seuls.
#  Vidéo muette, sans SRT : le rythme est donné par les durées d'animation.
#  Partie de boite_a_outils_manim.py. Une seule classe Scene (main.yml rend toutes les scènes du fichier).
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
LUM = "#FFA14F"      # projecteur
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
        for g in (self.temps, self.spot, self.hdr, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)
        for m in mobs:
            self.remove(m)

    # ---------------- Projecteur dynamique ----------------
    def installer_projecteur(self, n=20, op=0.016):
        """Disques concentriques très transparents ; position, taille et intensité suivent leurs cibles en douceur."""
        spot = VGroup(*[Circle(radius=((k + 1) / n) ** 0.8, stroke_width=0, fill_color=LUM, fill_opacity=0)
                        for k in range(n)])
        spot.set_z_index(-10)
        s = self.sp = dict(pos=np.zeros(3), R=1.0, I=0.0, cR=1.0, cI=0.0, hold=-1.0)
        T = self.temps

        def suivre(m, dt):
            if s["hold"] > 0:
                s["hold"] -= dt
                if s["hold"] <= 0:
                    s["I"] = 0.0                                   # s'éteint seul
            a = 1 - math.exp(-4.0 * dt)
            m.move_to(m.get_center() + (s["pos"] - m.get_center()) * a)
            nR = s["cR"] + (s["R"] - s["cR"]) * (1 - math.exp(-3.5 * dt))
            m.scale(nR / s["cR"])
            s["cR"] = nR
            vit = 3.0 if s["I"] > s["cI"] else 1.8                 # s'allume vite, s'éteint doucement
            s["cI"] += (s["I"] - s["cI"]) * (1 - math.exp(-vit * dt))
            souffle = 0.9 + 0.1 * math.sin(2 * PI * T.get_value() / 4)
            concentre = min(1.35, max(0.75, (2.4 / nR) ** 0.5))     # petit projecteur = plus intense
            for c in m:
                c.set_fill(opacity=op * s["cI"] * souffle * concentre)
        spot.add_updater(suivre)
        self.spot = spot
        self.add(spot)

    def eclairer(self, m, R=None, I=1.0, duree=2.5):
        """Allume le projecteur sur m (objet ou point). R : rayon (par défaut, d'après la taille de m) ;
        duree : temps avant extinction automatique (None : reste allumé jusqu'à eteindre ou au prochain eclairer)."""
        s = self.sp
        if isinstance(m, Mobject):
            pos = np.array(m.get_center())
            if R is None:
                R = min(4.5, max(0.9, 0.75 * max(m.width, m.height) + 0.7))
        else:
            pos = np.array(m, dtype=float)
            R = 2.0 if R is None else R
        if s["cI"] < 0.08:                                         # éteint : il naît petit, sur place
            self.spot.move_to(pos)
            self.spot.scale(R * 0.35 / s["cR"])
            s["cR"] = R * 0.35
        s.update(pos=pos, R=R, I=I, hold=duree if duree is not None else -1.0)

    def eteindre(self):
        self.sp.update(I=0.0, hold=-1.0)

    def briller(self, m, force=1.0, rt=0.8):
        """Lueur qui pulse doucement derrière m."""
        g = lueur(m, LUEUR, 0.7 * force)
        base = [c.get_stroke_opacity() for c in g]
        T = self.temps

        def pulser(x, dt):
            f = 0.78 + 0.22 * math.sin(2 * PI * T.get_value() / 2.4)
            for c, b in zip(x, base):
                c.set_stroke(opacity=b * f)
        g.add_updater(pulser)
        self.p(FadeIn(g), rt=rt)
        return g

    # ---------------- Gestes 3B1B ----------------
    def designer(self, m, rt=1.0):
        """« On parle de lui » : projecteur serré sur m + m grossit un instant."""
        self.eclairer(m, duree=1.3)
        self.p(Indicate(m, scale_factor=1.1, color=HL), rt=rt)

    def eclair(self, m, rt=1.0):
        self.p(Circumscribe(m, color=HL, buff=0.12), rt=rt)

    def vol(self, source, cible, rt=0.9):
        """La donnée vole vers le calcul ; le projecteur l'accompagne."""
        self.eclairer(cible, duree=1.2)
        self.p(TransformFromCopy(source, cible, path_arc=-60 * DEGREES), rt=rt)

    def encadre(self, eq, rt=1.0):
        rect = SurroundingRectangle(eq, color=BOX, buff=0.2, corner_radius=0.08, stroke_width=3)
        lab = etiquette("Expression littérale", BOX).next_to(rect, UP, buff=0.06).align_to(rect, LEFT)
        self.p(Create(rect), FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return VGroup(rect, lab)

    def tag_an(self, m, rt=0.4):
        lab = etiquette("Application numérique", SOFT).next_to(m, UP, buff=0.08).align_to(m, LEFT)
        self.p(FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return lab

    def conclusion(self, s, fs=24, rt=1.0):
        t = txm(s, fs, TXT, w=12.4) if "$" in s else tx(s, fs, TXT, w=12.4)
        contour(t.to_edge(DOWN, buff=0.55))
        self.p(FadeIn(t, shift=UP * 0.15), rt=rt)
        return t

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.temps = ValueTracker(0)
        self.temps.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(self.temps)
        self.hdr = None
        self.installer_projecteur()

        # ---------- Titre ----------
        titre = VGroup(tx("A · Braise", 54, TXT, bold=True),
                       tx("Le projecteur s'allume sur ce dont on parle", 28, SOFT)).arrange(DOWN, buff=0.35)
        self.pause(0.4)
        self.eclairer(titre[0], R=3.0, duree=None)
        self.p(FadeIn(titre, shift=UP * 0.2), rt=1.2)
        self.pause(2.0)
        self.eteindre()
        self.hdr = tx("3.1 · Loi de Coulomb", 22, SOFT).to_corner(UL, buff=0.56)
        self.p(FadeOut(titre), FadeIn(self.hdr), rt=0.8)
        self.pause(0.8)

        # ---------- 1. L'atome d'hydrogène : deux charges qui s'attirent ----------
        def charge(signe, x):
            b = Circle(radius=0.5, stroke_color=TXT, stroke_width=2, fill_color=QC, fill_opacity=1).move_to([x, 0.5, 0])
            s = MathTex(signe, color="#111318", font_size=60).move_to(b)
            return VGroup(b, s)
        pro, ele = charge("+", -2.6), charge("-", 2.6)
        l_pro = tx("proton", 26).next_to(pro, DOWN, buff=0.2)
        l_ele = tx("électron", 26).next_to(ele, DOWN, buff=0.2)
        q_pro = mx("+e", QC, 40).next_to(pro, UP, buff=0.2)
        q_ele = mx("-e", QC, 40).next_to(ele, UP, buff=0.2)
        self.eclairer(VGroup(pro, l_pro, q_pro), duree=None)
        self.p(GrowFromCenter(pro), FadeIn(l_pro), FadeIn(q_pro, shift=DOWN * 0.1), rt=1.0)
        self.pause(0.8)
        self.eclairer(VGroup(ele, l_ele, q_ele), duree=None)            # le projecteur glisse vers l'électron
        self.p(GrowFromCenter(ele), FadeIn(l_ele), FadeIn(q_ele, shift=DOWN * 0.1), rt=1.0)
        self.pause(0.8)
        yd = -1.35
        reps = VGroup(*[DashedLine([x, 0.0, 0], [x, yd - 0.15, 0], color=SOFT, stroke_width=1.5, dash_length=0.08)
                        for x in (-2.6, 2.6)])
        fd = DoubleArrow([-2.6, yd, 0], [2.6, yd, 0], buff=0, color=DC, stroke_width=3, tip_length=0.18,
                         max_tip_length_to_length_ratio=0.1)
        ld = mx("d", DC, 40).next_to(fd, DOWN, buff=0.15)
        self.eclairer([0, -0.2, 0], R=4.2, duree=None)                 # s'élargit : la distance concerne les deux
        self.p(Create(reps), GrowFromCenter(fd), FadeIn(ld), rt=1.0)
        self.pause(0.8)
        f1 = Arrow([-2.1, 0.5, 0], [-0.85, 0.5, 0], buff=0, color=TXT, stroke_width=4, tip_length=0.22,
                   max_tip_length_to_length_ratio=0.3)
        f2 = Arrow([2.1, 0.5, 0], [0.85, 0.5, 0], buff=0, color=TXT, stroke_width=4, tip_length=0.22,
                   max_tip_length_to_length_ratio=0.3)
        lf1 = mx(r"\vec{F}", TXT, 38).next_to(f1, UP, buff=0.12)
        lf2 = mx(r"\vec{F}", TXT, 38).next_to(f2, UP, buff=0.12)
        self.eclairer([0, 0.6, 0], R=1.8, duree=1.8)                   # se resserre sur les deux forces
        self.p(GrowArrow(f1), GrowArrow(f2), FadeIn(lf1), FadeIn(lf2), rt=1.0)
        self.pause(0.6)
        phr = tx("Charges de signes opposés : elles s'attirent.", 30).move_to([0, -2.55, 0])
        self.p(FadeIn(phr, shift=UP * 0.1), rt=0.8)
        self.pause(2.2)
        self.vider()

        # ---------- 2. La loi de Coulomb, en grand ----------
        fs = 72
        k_ = mx("k", KC, fs)
        qq = mx(r"|q_1 \times q_2|", QC, fs)
        dd = mx("d^{2}", DC, fs)
        loi = row(mx("F", TXT, fs), mx("=", TXT, fs), frac(row(k_, mx(r"\times", TXT, fs), qq, buff=0.15), dd),
                  buff=0.25).move_to([0, 0.7, 0])
        self.p(Write(loi), rt=1.6)                                     # projecteur éteint : écran 3B1B pur
        self.pause(0.4)
        self.designer(k_)                                              # serré sur k
        self.designer(qq)
        self.designer(dd)
        self.pause(0.8)
        kval = row(mx("k", KC, 44), mx("=", TXT, 44),
                   val(r"9{,}0\times10^{9}", r"\mathrm{N\cdot m^{2}\cdot C^{-2}}", TXT, 44)).move_to([0, -1.6, 0])
        self.p(FadeIn(kval, shift=UP * 0.15), rt=0.8)
        self.designer(kval[2][0])
        self.pause(1.6)
        self.vider()

        # ---------- 3. Calcul rédigé pour l'atome d'hydrogène ----------
        fd_ = 30
        d_k = row(mx("k", KC, fd_), mx("=", TXT, fd_), val(r"9{,}0\times10^{9}", r"\mathrm{N\cdot m^{2}\cdot C^{-2}}", TXT, fd_))
        d_e = row(mx("e", QC, fd_), mx("=", TXT, fd_), val(r"1{,}6\times10^{-19}", r"\mathrm{C}", TXT, fd_))
        d_d = row(mx("d", DC, fd_), mx("=", TXT, fd_), val(r"5{,}3\times10^{-11}", r"\mathrm{m}", TXT, fd_))
        lignes = VGroup(d_k, d_e, d_d).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        cadre = SurroundingRectangle(lignes, color=SOFT, buff=0.3, corner_radius=0.15, stroke_width=2)
        tit = tx("Données", 22, SOFT).next_to(cadre, UP, buff=0.12).align_to(cadre, LEFT).shift(RIGHT * 0.15)
        donnees = VGroup(tit, cadre, lignes)
        donnees.to_edge(LEFT, buff=0.5).shift(UP * (1.9 - donnees.get_top()[1]))
        self.eclairer(donnees, duree=2.0)
        self.p(FadeIn(tit), Create(cadre), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.15) for l in lignes], lag_ratio=0.25),
               rt=1.4)
        self.pause(1.0)

        f = 42
        E = row(mx("F_e", TXT, f), mx("=", TXT, f),
                frac(row(mx("k", KC, f), mx(r"\times", TXT, f), mx("e^{2}", QC, f), buff=0.12), mx("d^{2}", DC, f)))
        an_k = val(r"9{,}0\times10^{9}", r"\mathrm{N\cdot m^{2}\cdot C^{-2}}", KC, f)
        an_e = carre(r"1{,}6\times10^{-19}", r"\mathrm{C}", QC, f)
        an_d = carre(r"5{,}3\times10^{-11}", r"\mathrm{m}", DC, f)
        fois = mx(r"\times", TXT, f)
        AN = row(mx("F_e", TXT, f), mx("=", TXT, f), frac(row(an_k, fois, an_e, buff=0.2), an_d))
        RR = row(mx("F_e", TXT, f), mx("=", TXT, f), val(r"8{,}2\times10^{-8}", r"\mathrm{N}", RES, f))
        page = VGroup(E, AN, RR).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        x0 = donnees.get_right()[0] + 0.5
        ajuster(page, config.frame_width / 2 - 0.75 - x0, 1.75 - ZONE_BAS)
        page.shift(UP * (1.75 - page.get_top()[1]))
        page.shift(RIGHT * (x0 - page.get_left()[0]))

        self.eclairer(E, duree=None)
        self.p(Write(E), rt=1.2)
        boite = self.encadre(E)
        self.pause(0.8)
        self.eteindre()
        tag = self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), Write(AN[2][1]), Write(fois), rt=0.7)
        self.vol(d_k[2], an_k)                                         # le projecteur suit chaque donnée
        self.vol(d_e[2], an_e)
        self.vol(d_d[2], an_d)
        self.pause(1.2)
        self.p(Write(RR), rt=1.0)
        self.eclairer(RR[2], R=4.5, I=1.4, duree=None)                 # éclat large…
        self.pause(0.5)
        self.eclairer(RR[2], R=1.5, I=1.1, duree=3.5)                  # …qui se resserre sur le résultat
        g_rr = self.briller(RR[2], 1.0)
        self.eclair(RR[2])
        self.eteindre()
        concl = self.conclusion(r"L'électron est attiré par le proton avec une force de $8{,}2\times10^{-8}\ \mathrm{N}.$")
        self.pause(3.5)
        self.vider(rt=0.8)
        self.pause(1.5)
