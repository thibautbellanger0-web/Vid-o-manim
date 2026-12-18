from manim import *
import math
import numpy as np

# =====================================================================
#  ESSAI – Charte 3B1B version 2 (analyse du code 2026) : vidéo autonome sous-titrée, sans son, ≈ 3 min.
#  Première spé, « Description d'un fluide au repos » : pression d'un gaz, du macroscopique au microscopique,
#  puis loi de Mariotte.
#  Fond (style-3b1b.md, partie A) : partir du phénomène (la seringue qu'on comprime) ; une molécule, puis quelques-unes,
#  puis beaucoup ; exagérer puis réduire (flèches de chocs) ; zoom aller-retour macro ↔ micro en gardant l'objet ;
#  exemple chiffré avant la formule ; but avant les étapes ; boucler sur la seringue.
#  Forme (partie B) : fond noir, cadre jaune fin, accolade, estomper à 20 %, point lumineux sur le graphe,
#  données qui volent, surbrillance du résultat.
#  Couleurs d'accent : pression (bleu), volume (vert), température (orange). Molécules en gris-bleu (objet dessiné).
#  Partie de boite_a_outils_manim.py. Une seule classe Scene.
# =====================================================================

config.background_color = "#111318"

# ---------- Couleurs ----------
PC = "#58C4DD"       # pression
VC = "#83C167"       # volume
TC = "#FF862F"       # température
MOL = "#C9D3E3"      # molécules (objet dessiné)
AIR = "#8FB3FF"      # air dans la seringue (objet dessiné)
ABSO = "#F4D03F"     # jaune : mises en évidence
RES = "#3BE07A"      # résultat
BOX = "#FFD166"      # cadre « Expression littérale »
UNIT = "#C8C8C8"     # unités
SOFT = "#9AA0A6"     # secondaire
LUEUR = "#FFB86B"    # surbrillance du résultat

ZONE_BAS = -2.55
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


def val(num, unit, c=WHITE, fs=40):
    parts = unit if isinstance(unit, tuple) else (unit,)
    m = MathTex(num + r"\,", *parts, font_size=fs)
    m[0].set_color(c)
    for k in range(1, len(parts) + 1):
        m[k].set_color(UNIT)
    return VGroup(m[0], VGroup(*[m[k] for k in range(1, len(parts) + 1)]))


def frac(n, d, c=WHITE):
    w = max(n.width, d.width) + 0.2
    bar = Line(LEFT * w / 2, RIGHT * w / 2, color=c, stroke_width=3)
    return VGroup(n, bar, d).arrange(DOWN, buff=0.12)


def row(*m, buff=0.18):
    return VGroup(*m).arrange(RIGHT, buff=buff)


def barre(m, c="#FF5555"):
    return Line(m.get_corner(DL) + DL * 0.03, m.get_corner(UR) + UR * 0.03, color=c, stroke_width=5)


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


def carte(titre, contenu):
    cadre = SurroundingRectangle(contenu, color=SOFT, buff=0.3, corner_radius=0.15, stroke_width=2)
    t = tx(titre, 22, SOFT).next_to(cadre, UP, buff=0.12).align_to(cadre, LEFT).shift(RIGHT * 0.15)
    return VGroup(t, cadre, contenu)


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


def point_lumineux(c=ABSO, r=0.07, halo=0.6, n=12):
    disques = VGroup(*[Circle(radius=halo * (k + 1) / n, stroke_width=0, fill_color=c,
                              fill_opacity=min(0.9, 0.8 / (k + 2) ** 2 * 3)) for k in range(n)])
    return VGroup(disques, Dot(radius=r, color=c))


def accolade(m, s, direction=DOWN, c=WHITE, fs=36):
    b = Brace(m, direction, buff=0.1, color=SOFT)
    t = MathTex(s, color=c, font_size=fs)
    b.put_at_tip(t)
    return VGroup(b, t)


def _nb(v):
    return ("%g" % v).replace("-", "{-}").replace(".", "{,}")


def repere(xr, yr, xl, yl, centre, xlab, ylab, xnums=None, ynums=None, xticks=None, yticks=None, fs=24, c="#6B7280"):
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


# ---------- La seringue (dessin macroscopique) ----------
PV = 1013 * 60          # P × V de l'air enfermé (hPa·mL), température constante
XG, Y0 = -4.2, -0.2      # fond intérieur de la seringue (V = 0), axe de la seringue
KX = 0.11                # unités d'écran par mL


def x_de_V(v):
    return XG + KX * v


# =====================================================================
class PressionMicroMacro(Scene):
    # ---------------- Horloge ----------------
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    # ---------------- Effacer ----------------
    def vider(self, rt=0.6, garder=()):
        proteges = set()
        for g in (self.hdr, self.sous_titre, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            m.clear_updaters()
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
            cibles = [t for t in self.mobjects if id(t) in ids] or ([m] if id(m) in fam else [])
            for c_ in cibles:
                if id(c_) not in vus:
                    vus.add(id(c_))
                    c_.clear_updaters()
                    anims.append(FadeOut(c_))
        if anims:
            self.p(*anims, rt=rt)

    # ---------------- Sous-titres (vidéo autonome) ----------------
    def dire(self, s, rt=0.6, lire=None, fs=26):
        t = txm(s, fs, WHITE, w=12.6) if "$" in s else tx(s, fs, WHITE, w=12.6)
        brut = s.replace("$", "")
        fond = SurroundingRectangle(t, color=SOFT, buff=0.18, corner_radius=0.12, stroke_width=1.5)
        fond.set_fill("#1B1F27", opacity=0.92)
        g = VGroup(fond, t).to_edge(DOWN, buff=0.4)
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

    # ---------------- Gestes 3B1B ----------------
    def entourer(self, m, c=ABSO, rt=0.8, buff=0.12):
        r = SurroundingRectangle(m, color=c, buff=buff, stroke_width=2)
        self.p(Create(r), rt=rt)
        return r

    def designer(self, m, rt=1.0):
        self.p(Indicate(m, scale_factor=1.1, color=ABSO), rt=rt)

    def eclair(self, m, rt=1.0):
        self.p(Circumscribe(m, color=ABSO, buff=0.1), rt=rt)

    def estomper(self, *mobs, op=0.2, rt=0.6):
        self.p(*[m.animate.set_opacity(op) for m in mobs], rt=rt)

    def vol(self, source, cible, rt=0.9):
        self.p(TransformFromCopy(source, cible, path_arc=-60 * DEGREES), rt=rt)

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

    def encadre(self, eq, rt=1.0):
        rect = SurroundingRectangle(eq, color=BOX, buff=0.2, corner_radius=0.08, stroke_width=3)
        lab = etiquette("Expression littérale", BOX).next_to(rect, UP, buff=0.06).align_to(rect, LEFT)
        self.p(Create(rect), FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return VGroup(rect, lab)

    def tag_an(self, m, rt=0.4):
        lab = etiquette("Application numérique", SOFT).next_to(m, UP, buff=0.08).align_to(m, LEFT)
        self.p(FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return lab

    # =================================================================
    #  La seringue
    # =================================================================
    def seringue(self, V):
        """Seringue bouchée, horizontale. V : ValueTracker du volume (mL). Retourne (dessin, lecture P, lecture V)."""
        h = 1.3
        corps = Rectangle(width=7.4, height=h, stroke_color=WHITE, stroke_width=2.5).move_to([XG + 3.7, Y0, 0])
        embout = Rectangle(width=0.55, height=0.3, stroke_color=WHITE, stroke_width=2.5).next_to(corps, LEFT, buff=0)
        bouchon = Rectangle(width=0.25, height=0.42, stroke_width=0, fill_color="#6B7280", fill_opacity=1)
        bouchon.next_to(embout, LEFT, buff=0)
        grad = VGroup()
        for v in range(0, 61, 10):
            x = x_de_V(v)
            grad.add(Line([x, Y0 + h / 2, 0], [x, Y0 + h / 2 - 0.22, 0], color=SOFT, stroke_width=2))
            grad.add(MathTex(str(v), color=SOFT, font_size=22).move_to([x, Y0 + h / 2 + 0.25, 0]))
        unite = MathTex(r"\mathrm{mL}", color=SOFT, font_size=22).move_to([x_de_V(60) + 0.6, Y0 + h / 2 + 0.25, 0])
        air = always_redraw(lambda: Rectangle(width=max(0.01, x_de_V(V.get_value()) - XG), height=h - 0.08,
                                              stroke_width=0, fill_color=AIR, fill_opacity=0.16)
                            .move_to([(XG + x_de_V(V.get_value())) / 2, Y0, 0]))

        def piston():
            x = x_de_V(V.get_value())
            joint = Rectangle(width=0.22, height=h - 0.06, stroke_width=0, fill_color="#8A929E", fill_opacity=1)
            joint.move_to([x + 0.11, Y0, 0])
            tige = Rectangle(width=3.1, height=0.18, stroke_width=0, fill_color="#5F6773", fill_opacity=1)
            tige.move_to([x + 0.22 + 1.55, Y0, 0])
            appui = Rectangle(width=0.18, height=1.15, stroke_width=0, fill_color="#8A929E", fill_opacity=1)
            appui.move_to([x + 0.22 + 3.1 + 0.09, Y0, 0])
            return VGroup(joint, tige, appui)
        pist = always_redraw(piston)
        dessin = VGroup(air, corps, embout, bouchon, grad, unite, pist)

        def lecture(sym, col, unit, f, pos):
            n = DecimalNumber(f(), num_decimal_places=0, font_size=40, color=col, group_with_commas=False)
            g = row(mx(sym, col, 40), mx("=", WHITE, 40), n, mx(r"\mathrm{" + unit + "}", UNIT, 40), buff=0.15)
            g.move_to(pos)
            n.add_updater(lambda m: m.set_value(f()))
            return g
        lp = lecture("P", PC, "hPa", lambda: PV / V.get_value(), [-3.4, 2.2, 0])
        lv = lecture("V", VC, "mL", lambda: V.get_value(), [2.6, 2.2, 0])
        capteur = VGroup(Line(bouchon.get_left(), [bouchon.get_left()[0] - 0.4, Y0, 0], color=SOFT, stroke_width=2),
                         Line([bouchon.get_left()[0] - 0.4, Y0, 0], [bouchon.get_left()[0] - 0.4, 1.75, 0],
                              color=SOFT, stroke_width=2),
                         Line([bouchon.get_left()[0] - 0.4, 1.75, 0], [lp.get_left()[0] - 0.15, 1.75, 0],
                              color=SOFT, stroke_width=2))
        return dessin, lp, lv, capteur

    # =================================================================
    #  Le gaz vu de près : molécules simulées dans une boîte dont la paroi droite est le piston
    # =================================================================
    def gaz(self, N, xl, yb, yt, xp, vitesse=4.0, graine=3, r=0.07):
        """N molécules dans [xl, xp] × [yb, yt]. xp : ValueTracker (paroi du piston).
        Pas de temps fixe (1/240 s) : le nombre de chocs ne dépend pas de la cadence de la vidéo."""
        rng = np.random.default_rng(graine)
        pos = np.column_stack([rng.uniform(xl + r, xp.get_value() - r, N), rng.uniform(yb + r, yt - r, N)])
        pos[0] = [-1.0, 0.75]
        pos[1] = [0.05, 0.75]
        vel_0 = np.array([5.5, 1.6])
        ang = rng.uniform(0, 2 * PI, N)
        v = vitesse * rng.uniform(0.75, 1.25, N)
        vel = np.column_stack([v * np.cos(ang), v * np.sin(ang)])
        vel[0] = vel_0
        st = self.gz = dict(pos=pos, vel=vel, actif=np.ones(N, bool), alpha=np.ones(N), run=False, t=0.0, reste=0.0,
                            chocs=[], fleches=False, L=0.9, compte_depuis=None, r=r)
        dots = VGroup(*[Dot(pos[i].tolist() + [0], radius=r, color=MOL) for i in range(N)])
        pool = VGroup(*[Arrow(ORIGIN, RIGHT, buff=0, color=WHITE, stroke_width=4, tip_length=0.16,
                              max_tip_length_to_length_ratio=0.4).set_opacity(0) for _ in range(14)])
        h = 1 / 240

        def avancer(m, dt):
            st["reste"] += dt
            x_p = xp.get_value()
            while st["reste"] >= h:
                st["reste"] -= h
                if not st["run"]:
                    continue
                st["t"] += h
                p_, v_ = st["pos"], st["vel"]
                p_ += v_ * h
                g = p_[:, 0] < xl + r
                p_[g, 0] = xl + r
                v_[g, 0] = np.abs(v_[g, 0])
                g = p_[:, 1] < yb + r
                p_[g, 1] = yb + r
                v_[g, 1] = np.abs(v_[g, 1])
                g = p_[:, 1] > yt - r
                p_[g, 1] = yt - r
                v_[g, 1] = -np.abs(v_[g, 1])
                g = p_[:, 0] > x_p - r
                for i in np.nonzero(g & (v_[:, 0] > 0) & st["actif"])[0]:
                    st["chocs"].append((st["t"], p_[i, 1]))
                p_[g, 0] = x_p - r
                v_[g, 0] = -np.abs(v_[g, 0])
            for i, d in enumerate(m):
                a = st["alpha"][i]
                cible = 1.0 if st["actif"][i] else 0.0
                a += (cible - a) * min(1.0, 3 * dt)
                st["alpha"][i] = a
                d.move_to([st["pos"][i, 0], st["pos"][i, 1], 0])
                d.set_fill(opacity=a)

        def fleches(m, dt):
            x_p = xp.get_value()
            recents = [c for c in st["chocs"] if st["t"] - c[0] < 0.45][-len(m):] if st["fleches"] else []
            for k, f in enumerate(m):
                if k < len(recents):
                    t0, y = recents[k]
                    f.put_start_and_end_on([x_p + 0.32, y, 0], [x_p + 0.32 + st["L"], y, 0])
                    f.set_opacity(1 - (st["t"] - t0) / 0.45)
                else:
                    f.set_opacity(0)
        dots.add_updater(avancer)
        pool.add_updater(fleches)
        return dots, pool

    def nb_chocs(self):
        st = self.gz
        if st["compte_depuis"] is None:
            return 0
        return sum(1 for c in st["chocs"] if c[0] >= st["compte_depuis"])

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.sous_titre = None
        self.gaz_horloge = None
        self.hdr = tx("Fluide au repos · pression d'un gaz", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)

        # ---------- 1. Le phénomène : on comprime l'air d'une seringue bouchée ----------
        V = ValueTracker(60)
        ser, lp, lv, capteur = self.seringue(V)
        self.p(FadeIn(ser, shift=UP * 0.2), rt=1.2)
        self.p(Create(capteur), FadeIn(lp, shift=UP * 0.1), FadeIn(lv, shift=UP * 0.1), rt=1.0)
        self.dire("Une seringue bouchée contient 60 mL d'air. Un capteur mesure sa pression.", lire=2.6)
        self.dire("On pousse le piston : le volume diminue et la pression augmente.", lire=0.6)
        self.p(V.animate.set_value(30), rt=3.0)
        cadre_p = self.entourer(lp)
        self.pause(1.0)
        self.dire("Volume divisé par 2, pression multipliée par 2. Pourquoi ?", lire=1.8)
        pq = tx("Pourquoi ?", 30, ABSO).next_to(cadre_p, DOWN, buff=0.25)
        self.p(FadeIn(pq, lag_ratio=0.1), rt=0.8)
        self.pause(1.0)
        self.p(FadeOut(pq), FadeOut(cadre_p), V.animate.set_value(60), rt=2.0)

        # ---------- 2. Zoom : de la seringue aux molécules ----------
        self.dire("Pour comprendre, regardons l'air enfermé de beaucoup plus près.", lire=0.8)
        loupe = Square(side_length=0.6, color=ABSO, stroke_width=2).move_to([x_de_V(60) - 0.7, Y0, 0])
        self.p(Create(loupe), rt=0.8)
        self.pause(0.4)
        xl, yb, yt = -5.0, -1.75, 2.15
        xp = ValueTracker(5.0)
        boite = Rectangle(width=10, height=yt - yb, color=ABSO, stroke_width=2).move_to([0, (yb + yt) / 2, 0])
        self.p(ReplacementTransform(loupe, boite), *[FadeOut(m) for m in (ser, lp, lv, capteur)], rt=2.0)
        for m in (ser, lp, lv, capteur):
            m.clear_updaters()
        parois = VGroup(Line([xl, yt, 0], [5.0, yt, 0]), Line([xl, yb, 0], [5.0, yb, 0]),
                        Line([xl, yb, 0], [xl, yt, 0])).set_stroke(SOFT, 3)
        piston = always_redraw(lambda: Rectangle(width=0.3, height=yt - yb + 0.3, stroke_width=0,
                                                 fill_color="#8A929E", fill_opacity=1)
                               .move_to([xp.get_value() + 0.15, (yb + yt) / 2, 0]))
        dots, pool = self.gaz(48, xl, yb, yt, xp)
        self.gaz_horloge = VGroup(dots, pool)
        nom_piston = tx("piston", 22, SOFT).next_to(piston, UP, buff=0.12)
        self.p(FadeOut(boite), Create(parois), FadeIn(piston), FadeIn(nom_piston),
               FadeIn(dots, scale=0.5, lag_ratio=0.02), rt=1.6)
        self.add(pool)
        self.dire("Des molécules (on n'en dessine que quelques-unes) : dans 1 mL d'air, il y en a $2{,}5\\times10^{19}.$",
                  lire=2.4)
        acc = accolade(VGroup(dots[0], dots[1]), r"\approx 3\ \mathrm{nm}", UP, WHITE, 32)
        self.p(FadeIn(acc), rt=0.8)
        self.dire("Elles sont très éloignées les unes des autres : environ 3 nm entre deux voisines.", lire=1.6)
        self.p(FadeOut(acc), rt=0.5)

        # une molécule…
        self.dire("Elles bougent sans arrêt. Suivons-en une seule (au ralenti).", lire=0.6)
        self.gz["actif"][1:] = False
        self.gz["run"] = True
        self.gz["fleches"] = True
        self.pause(2.0)
        self.dire("À chaque choc contre le piston, elle le pousse un instant.", lire=0.6)
        self.pause(4.0)
        # …quelques-unes…
        self.gz["actif"][1:6] = True
        self.dire("Avec quelques molécules, les chocs se succèdent.", lire=0.6)
        self.pause(3.5)
        # …beaucoup
        self.gz["actif"][:] = True
        self.gz["L"] = 0.5
        self.dire("Avec beaucoup de molécules, le piston est frappé en permanence.", lire=0.6)
        self.pause(3.5)

        # ---------- 3. Des chocs à la pression : exagérer puis réduire ----------
        self.dire("En réalité, un nombre gigantesque de chocs chaque seconde : leur effet moyen est une force constante.",
                  lire=0.8)
        self.gz["L"] = 0.3
        self.pause(1.0)
        self.gz["fleches"] = False
        F = Arrow([5.6, (yb + yt) / 2, 0], [6.6, (yb + yt) / 2, 0], buff=0, color=PC, stroke_width=6, tip_length=0.25,
                  max_tip_length_to_length_ratio=0.35)
        lF = mx(r"\vec{F}", PC, 40).next_to(F, UP, buff=0.12)
        self.p(GrowArrow(F), FadeIn(lF), rt=1.0)
        rel = mx(r"P = \frac{F}{S}", PC, 44).move_to([5.95, -0.95, 0])
        self.p(Write(rel), rt=1.0)
        self.dire("La pression mesure cette force par unité de surface : c'est l'effet des chocs des molécules.",
                  lire=2.0)

        # ---------- 4. On comprime : deux fois plus de chocs ----------
        self.p(FadeOut(rel), rt=0.5)
        compteur = DecimalNumber(0, num_decimal_places=0, font_size=36, color=PC)
        lab_c = row(tx("chocs sur le piston :", 24, WHITE), compteur, buff=0.2).move_to([-2.2, 2.65, 0])
        compteur.add_updater(lambda m: m.set_value(self.nb_chocs()))
        self.p(FadeOut(nom_piston), rt=0.3)
        self.dire("Comptons les chocs sur le piston pendant 5 s.", lire=0.4)
        self.p(FadeIn(lab_c), rt=0.4)
        self.gz["compte_depuis"] = self.gz["t"]
        self.pause(5.0)
        n1 = self.nb_chocs()
        compteur.clear_updaters()
        res1 = row(mx(r"V", VC, 34), tx(":", 24), mx(str(n1), PC, 34), tx("chocs en 5 s", 24), buff=0.15)
        res1.move_to([3.6, 3.05, 0])
        self.p(TransformFromCopy(compteur, res1[2]), FadeIn(res1[0]), FadeIn(res1[1]), FadeIn(res1[3]), rt=0.8)
        self.dire("On divise le volume par 2 : les mêmes molécules dans deux fois moins de place.", lire=0.6)
        self.p(xp.animate.set_value(0.0), rt=3.0)
        self.pause(0.6)
        compteur.add_updater(lambda m: m.set_value(self.nb_chocs()))
        self.gz["compte_depuis"] = self.gz["t"]
        self.pause(5.0)
        n2 = self.nb_chocs()
        compteur.clear_updaters()
        res2 = row(mx(r"V/2", VC, 34), tx(":", 24), mx(str(n2), PC, 34), tx("chocs en 5 s", 24), buff=0.15)
        res2.next_to(res1, DOWN, buff=0.18).align_to(res1, LEFT)
        self.p(TransformFromCopy(compteur, res2[2]), FadeIn(res2[0]), FadeIn(res2[1]), FadeIn(res2[3]), rt=0.8)
        self.p(FadeOut(lab_c), rt=0.3)
        self.entourer(VGroup(res1[2], res2[2]), buff=0.15)
        self.dire("Environ deux fois plus de chocs chaque seconde : la pression double.", lire=1.6)
        self.p(F.animate.put_start_and_end_on([0.6, (yb + yt) / 2, 0], [2.6, (yb + yt) / 2, 0]),
               lF.animate.move_to([1.6, (yb + yt) / 2 + 0.45, 0]), rt=1.0)
        self.pause(1.0)

        # ---------- 5. Retour à la seringue (micro → macro) ----------
        self.dire("Revenons à notre échelle : la seringue.", lire=0.6)
        self.gz["run"] = False
        V.set_value(30)
        ser, lp, lv, capteur = self.seringue(V)
        petit = Square(side_length=0.6, color=ABSO, stroke_width=2).move_to([x_de_V(30) - 0.7, Y0, 0])
        grand = Rectangle(width=5.0, height=yt - yb, color=ABSO, stroke_width=2).move_to([-2.5, (yb + yt) / 2, 0])
        self.add(grand)
        self.vider(rt=0.8, garder=(grand,))
        self.gaz_horloge = None
        self.p(ReplacementTransform(grand, petit), FadeIn(ser), FadeIn(capteur), FadeIn(lp), FadeIn(lv), rt=2.0)
        self.p(FadeOut(petit), rt=0.5)
        self.entourer(lp)
        self.dire("Deux fois plus de chocs sur le piston : c'est ce que le capteur mesure, 2026 hPa au lieu de 1013.",
                  lire=1.8)
        self.vider(rt=0.6)

        # ---------- 6. Plusieurs volumes : P × V reste le même (exemple chiffré avant la loi) ----------
        Vg = ValueTracker(60)
        rp = repere((0, 70, 10), (0, 3500, 500), 5.0, 3.6, [3.0, 0.2, 0], r"V\ (\mathrm{mL})", r"P\ (\mathrm{hPa})",
                    xnums=[0, 20, 40, 60], ynums=[0, 1000, 2000, 3000], xticks=range(0, 71, 10),
                    yticks=range(0, 3501, 500), fs=22)
        ax = rp[0]
        pl = point_lumineux(PC)
        pl.add_updater(lambda m: m.move_to(ax.c2p(Vg.get_value(), PV / Vg.get_value())))
        trace = always_redraw(lambda: ax.plot(lambda v: PV / v, x_range=[min(Vg.get_value(), 59.99), 60],
                                              color=PC, stroke_width=3)
                              if Vg.get_value() < 59.9 else VMobject())
        pointilles = always_redraw(lambda: VGroup(
            DashedLine(ax.c2p(Vg.get_value(), 0), ax.c2p(Vg.get_value(), PV / Vg.get_value()), color=VC,
                       stroke_width=2, dash_length=0.08),
            DashedLine(ax.c2p(0, PV / Vg.get_value()), ax.c2p(Vg.get_value(), PV / Vg.get_value()), color=PC,
                       stroke_width=2, dash_length=0.08)))
        self.dire("Recommençons pour plusieurs volumes et calculons chaque fois $P \\times V.$", lire=0.6)
        self.p(FadeIn(rp), rt=1.0)
        self.add(trace, pointilles)
        self.p(FadeIn(pl, scale=0.5), rt=0.6)
        lignes = VGroup()
        for i, (v, p_) in enumerate([(60, 1013), (30, 2026), (20, 3039)]):
            if i:
                self.p(Vg.animate.set_value(v), rt=2.0)
            ln = row(mx(str(p_), PC, 34), mx(r"\times", WHITE, 34), mx(str(v), VC, 34), mx("=", WHITE, 34),
                     mx(r"60\,780", WHITE, 34), buff=0.12)
            ln.move_to([-3.9, 1.6 - 0.75 * i, 0])
            if lignes:
                ln.align_to(lignes[0], RIGHT)
            self.p(FadeIn(ln, shift=RIGHT * 0.15), rt=0.7)
            lignes.add(ln)
            self.pause(0.8)
        unites = mx(r"(\mathrm{hPa\cdot mL})", UNIT, 28).next_to(lignes, DOWN, buff=0.25).align_to(lignes, RIGHT)
        self.p(FadeIn(unites), rt=0.4)
        cad = self.entourer(VGroup(*[l[4] for l in lignes]))
        self.dire("Le produit $P \\times V$ ne change pas : c'est la loi de Mariotte.", lire=1.2)
        loi = mx(r"P \times V = \text{constante}", WHITE, 44).move_to([-3.9, -1.25, 0])
        cond = tx("(température et quantité de gaz fixées)", 20, SOFT).next_to(loi, DOWN, buff=0.15)
        self.p(Write(loi), FadeIn(cond), rt=1.2)
        self.pause(2.0)
        self.vider(rt=0.6)

        # ---------- 7. Calcul rédigé : prévoir la pression pour V = 20,0 mL ----------
        self.dire("Utilisons la loi pour prévoir la pression quand le volume vaut 20,0 mL.", lire=1.0)
        fd = 30
        d1 = row(mx("P_1", PC, fd), mx("=", WHITE, fd), val("1013", r"\mathrm{hPa}", WHITE, fd))
        d2 = row(mx("V_1", VC, fd), mx("=", WHITE, fd), val(r"60{,}0", r"\mathrm{mL}", WHITE, fd))
        d3 = row(mx("V_2", VC, fd), mx("=", WHITE, fd), val(r"20{,}0", r"\mathrm{mL}", WHITE, fd))
        lignes_d = VGroup(d1, d2, d3).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        donnees = carte("Données", lignes_d)
        donnees.to_edge(LEFT, buff=0.6).shift(UP * (2.3 - donnees.get_top()[1]))
        self.p(FadeIn(donnees[0]), Create(donnees[1]), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.15) for l in lignes_d],
                                                                    lag_ratio=0.25), rt=1.2)
        f = 44
        rel = row(mx("P_1", PC, f), mx(r"\times", WHITE, f), mx("V_1", VC, f), mx("=", WHITE, f),
                  mx("P_2", PC, f), mx(r"\times", WHITE, f), mx("V_2", VC, f), buff=0.15)
        x0 = donnees.get_right()[0] + 0.7
        rel.move_to([x0 + rel.width / 2, 1.6, 0])
        self.p(Write(rel), rt=1.2)
        self.pause(0.8)
        E = row(mx("P_2", PC, f), mx("=", WHITE, f),
                frac(row(mx("P_1", PC, f), mx(r"\times", WHITE, f), mx("V_1", VC, f), buff=0.12), mx("V_2", VC, f)))
        an_p = val("1013", r"\mathrm{hPa}", PC, f)
        an_v1 = val(r"60{,}0", r"\mathrm{mL}", VC, f)
        an_v2 = val(r"20{,}0", r"\mathrm{mL}", VC, f)
        AN = row(mx("P_2", PC, f), mx("=", WHITE, f),
                 frac(row(an_p, mx(r"\times", WHITE, f), an_v1, buff=0.12), an_v2))
        RR = row(mx("P_2", PC, f), mx("=", WHITE, f), val(r"3{,}04\times10^{3}", r"\mathrm{hPa}", RES, f))
        page = VGroup(E, AN, RR).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        page.move_to([x0 + page.width / 2, 0, 0]).shift(UP * (2.15 - page.get_top()[1]))
        self.dire("On isole $P_2$ :", lire=0.6)
        self.p(ReplacementTransform(rel[4], E[0]), ReplacementTransform(rel[3], E[1]),
               ReplacementTransform(rel[0], E[2][0][0]), ReplacementTransform(rel[1], E[2][0][1]),
               ReplacementTransform(rel[2], E[2][0][2]), ReplacementTransform(rel[6], E[2][2]),
               FadeOut(rel[5]), GrowFromCenter(E[2][1]), rt=1.6)
        boxe = self.encadre(E)
        tag = self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), Write(AN[2][0][1]), Write(AN[2][1]), rt=0.7)
        self.vol(d1[2], an_p)
        self.vol(d2[2], an_v1)
        self.vol(d3[2], an_v2)
        traits = VGroup(barre(an_v1[1]), barre(an_v2[1]))
        self.p(Create(traits), rt=0.6)
        self.p(Write(RR), rt=1.0)
        self.briller(RR[2])
        self.dire("Pour 20,0 mL, la pression vaut $3{,}04\\times10^{3}$ hPa : trois fois plus, pour un volume trois fois plus petit.",
                  lire=2.6)
        self.vider(rt=0.6)

        # ---------- 8. À retenir : deux échelles, une même réalité ----------
        self.dire("À retenir : chaque grandeur macroscopique s'explique à l'échelle des molécules.", lire=0.8)
        tm = tx("Échelle macroscopique", 30, WHITE).move_to([-3.4, 2.45, 0])
        tu = tx("Échelle microscopique", 30, WHITE).move_to([3.4, 2.45, 0])
        hl = Line([-6.3, 2.0, 0], [6.3, 2.0, 0], color=SOFT, stroke_width=2)
        vl = Line([0, 2.85, 0], [0, -2.3, 0], color=SOFT, stroke_width=2)
        self.p(Create(hl), Create(vl), FadeIn(tm, lag_ratio=0.1), FadeIn(tu, lag_ratio=0.1), rt=1.0)

        def mini_chocs(c):
            mur = Line([0.35, -0.35, 0], [0.35, 0.35, 0], color=SOFT, stroke_width=4)
            fl = VGroup(*[Arrow([0.4, y, 0], [0.75, y, 0], buff=0, color=c, stroke_width=3, tip_length=0.1,
                                max_tip_length_to_length_ratio=0.5) for y in (-0.22, 0, 0.22)])
            ms = VGroup(*[Dot([x, y, 0], radius=0.05, color=MOL) for x, y in [(-0.3, 0.2), (0.0, -0.15), (-0.45, -0.25), (0.15, 0.25)]])
            return VGroup(ms, mur, fl)

        def mini_densite():
            def carre(pts):
                return VGroup(Square(0.6, color=SOFT, stroke_width=2),
                              *[Dot([x, y, 0], radius=0.04, color=MOL) for x, y in pts])
            a = carre([(-0.15, 0.1), (0.15, -0.15)])
            b = carre([(-0.18, 0.18), (0.0, 0.05), (0.18, 0.18), (-0.15, -0.12), (0.05, -0.2), (0.2, -0.05)])
            return VGroup(a, b).arrange(RIGHT, buff=0.2)

        def mini_agitation(c):
            a = VGroup(Dot(radius=0.05, color=MOL), Arrow(ORIGIN, RIGHT * 0.3, buff=0, color=c, stroke_width=3,
                                                          tip_length=0.1, max_tip_length_to_length_ratio=0.5))
            b = VGroup(Dot(radius=0.05, color=MOL), Arrow(ORIGIN, RIGHT * 0.75, buff=0, color=c, stroke_width=3,
                                                          tip_length=0.12, max_tip_length_to_length_ratio=0.5))
            return VGroup(a, b).arrange(DOWN, buff=0.15, aligned_edge=LEFT)

        lignes = [
            (tx("Pression", 30, PC), tx("chocs des molécules sur les parois", 24, WHITE), mini_chocs(PC)),
            (tx("Masse volumique", 30, WHITE), tx("nombre de molécules par unité de volume", 24, WHITE), mini_densite()),
            (tx("Température", 30, TC), tx("agitation des molécules (vitesse)", 24, WHITE), mini_agitation(TC)),
        ]
        groupes = []
        for i, (mac, mic, img) in enumerate(lignes):
            y = 1.25 - 1.35 * i
            mac.move_to([-3.4, y, 0])
            img.move_to([1.1, y, 0])
            mic.next_to(img, RIGHT, buff=0.35)
            ajuster(mic, 6.3 - mic.get_left()[0])
            mic.next_to(img, RIGHT, buff=0.35)
            fl = Arrow([-1.55, y, 0], [-0.35, y, 0], buff=0, color=SOFT, stroke_width=2, tip_length=0.14,
                       max_tip_length_to_length_ratio=0.3)
            self.p(FadeIn(mac, shift=RIGHT * 0.15), GrowArrow(fl), rt=0.7)
            self.p(FadeIn(img, scale=0.8), FadeIn(mic, lag_ratio=0.05), rt=0.9)
            groupes.append(VGroup(mac, fl, img, mic))
            self.pause(1.6)
        self.dire("Comprimer un gaz, c'est rapprocher ses molécules : plus de chocs, donc plus de pression.", lire=2.2)
        self.p(*[g.animate.set_opacity(0.2) for g in groupes[1:]], rt=0.6)
        self.entourer(groupes[0])
        self.pause(3.0)
        self.effacer_sous_titre()
        self.pause(1.5)
