from manim import *
import math
import random
import numpy as np

# =====================================================================
#  PRÉPA – Physique statistique, vidéo 1 / 3 : l'ensemble microcanonique, avec le solide d'Einstein.
#  Vidéo autonome sous-titrée, sans son, ≈ 11 min (charte 3B1B v2, style-3b1b.md).
#  Fil : le phénomène (deux blocs qui s'égalisent) → le modèle (oscillateurs, quanta ħω) → micro-état et
#  macro-état, compter Ω (billes et barres) → postulat (la simulation visite tous les micro-états autant) →
#  deux solides en contact : Ω_A × Ω_B, le pic qui s'affine de 25 à 2 500 oscillateurs, 500 oscillateurs
#  en direct (la chaleur passe de B à A et ne revient jamais) → température : le facteur gagné par quantum,
#  S = k_B ln Ω, 1/T = ∂S/∂E → calculs : Stirling, ln Ω, T, E(T), C(T) ; 3R et le diamant → retour au début.
#  Chaque calcul a son geste à l'écran (dénombrer, aire sous ln x, facteur par quantum).
#  Couleurs d'accent : énergie et quanta (orange), Ω et entropie (rose), température (bleu).
#  Jaune : mises en évidence ; vert : résultats ; or : expressions encadrées.
#  Partie de boite_a_outils_manim.py. Une seule classe Scene.
# =====================================================================

config.background_color = "#111318"
if config.frame_rate < 30:
    config.frame_rate = 30

EN = "#FF862F"      # énergie, quanta
OM = "#FF6F91"      # Ω, entropie
TT = "#58C4DD"      # température
ABSO = "#F4D03F"    # mises en évidence
RES = "#3BE07A"     # résultats
OR = "#E3B23C"      # cadres des expressions
UNIT = "#C8C8C8"
SOFT = "#9AA0A6"
LUEUR = "#FFB86B"
VIDE = "#252C38"    # oscillateur sans quantum
CHAUD_B = "#C0533A"
FROID_B = "#3A6EA5"
LARGEUR = 13.2


# =====================================================================
#  Outils (boîte à outils)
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


def repere(xr, yr, xl, yl, centre, xlab, ylab, xnums=None, ynums=None, xticks=None, yticks=None, fs=22, c="#6B7280"):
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


def omega(N, q):
    return math.comb(q + N - 1, q)


def ln_omega(N, q):
    return math.lgamma(q + N) - math.lgamma(q + 1) - math.lgamma(N)


def couleur_n(n):
    """Couleur d'une case selon son nombre de quanta."""
    return [VIDE, "#9C4A1C", EN, "#FFC46B"][min(n, 3)]


def mini(etat, r=0.075, dx=0.3, pas=0.19, c=EN):
    """Petit dessin d'un micro-état : une colonne par oscillateur, une bille par quantum."""
    g = VGroup()
    for i, n in enumerate(etat):
        x = i * dx
        g.add(Line([x - 0.11, 0, 0], [x + 0.11, 0, 0], color=SOFT, stroke_width=2))
        for k in range(n):
            g.add(Dot([x, r + 0.04 + k * pas, 0], radius=r, color=c))
    return g


def code_barres(etat, r=0.11, c=EN):
    """Micro-état écrit en billes et barres : ●● | | ●."""
    g = VGroup()
    for i, n in enumerate(etat):
        for _ in range(n):
            g.add(Dot(radius=r, color=c))
        if i < len(etat) - 1:
            g.add(Line(DOWN * 0.2, UP * 0.2, color=WHITE, stroke_width=4))
    return g.arrange(RIGHT, buff=0.14)


ETATS33 = [(3, 0, 0), (0, 3, 0), (0, 0, 3), (2, 1, 0), (2, 0, 1), (1, 2, 0), (0, 2, 1), (1, 0, 2), (0, 1, 2), (1, 1, 1)]


# =====================================================================
class Microcanonique(Scene):
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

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

    def ligne(self, s, fs):
        return txm(s, fs, WHITE, w=12.6) if "$" in s else tx(s, fs, WHITE, w=12.6)

    def dire(self, s, rt=0.6, lire=None, fs=25):
        brut = s.replace("$", "")
        if len(brut) > 78:
            # coupe en deux lignes, à l'espace le plus proche du milieu, hors formule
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

    def encadre(self, m, c=OR, rt=0.6):
        r = SurroundingRectangle(m, color=c, buff=0.15, stroke_width=2.5)
        self.p(Create(r), rt=rt)
        return r

    def entourer(self, m, c=ABSO, rt=0.6, buff=0.12):
        r = SurroundingRectangle(m, color=c, buff=buff, stroke_width=2)
        self.p(Create(r), rt=rt)
        return r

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

    def carte(self, titre, texte, c, pos, w=4.6):
        t1 = tx(titre, 24, c, bold=True)
        t2 = txm(texte, 20, WHITE, w=w) if "$" in texte else tx(texte, 20, WHITE, w=w)
        g = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        cadre = SurroundingRectangle(g, color=c, buff=0.2, corner_radius=0.12, stroke_width=2)
        cadre.set_fill("#111318", opacity=0.95)
        c_ = VGroup(cadre, g).move_to(pos).set_z_index(5)
        self.p(FadeIn(c_, shift=UP * 0.1), rt=0.6)
        return c_

    def grossir(self, m, f=1.25, rt=0.8):
        self.p(m.animate(rate_func=there_and_back).scale(f), rt=rt)

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.sous_titre = None
        self.hdr = tx("Prépa · Physique statistique 1/3 · l'ensemble microcanonique", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)
        self.phenomene()
        self.modele()
        self.compter()
        self.postulat()
        self.typicite()
        self.deux_solides()
        self.grand_nombre()
        self.entropie_temperature()
        self.clausius()
        self.calculs()
        self.capacite()
        self.retour()
        self.retenir()

    # ---------------- 0. Le phénomène ----------------
    def phenomene(self):
        tps = ValueTracker(0)
        bA = Rectangle(width=2.6, height=1.8, stroke_color=WHITE, stroke_width=2, fill_color=CHAUD_B, fill_opacity=0.85)
        bB = Rectangle(width=2.6, height=1.8, stroke_color=WHITE, stroke_width=2, fill_color=FROID_B, fill_opacity=0.85)
        bA.move_to([-1.3, 0.2, 0])
        bB.move_to([1.3, 0.2, 0])
        lA = tx("A", 30, WHITE, bold=True).move_to(bA)
        lB = tx("B", 30, WHITE, bold=True).move_to(bB)

        def thA():
            return 50 + 30 * math.exp(-2.5 * tps.get_value())

        def thB():
            return 50 - 30 * math.exp(-2.5 * tps.get_value())
        nA = DecimalNumber(80, num_decimal_places=0, font_size=38, color=TT)
        nB = DecimalNumber(20, num_decimal_places=0, font_size=38, color=TT)
        rA = row(mx(r"\theta_A=", TT, 38), nA, mx(r"^\circ\mathrm{C}", UNIT, 38), buff=0.1).next_to(bA, UP, buff=0.35)
        rB = row(mx(r"\theta_B=", TT, 38), nB, mx(r"^\circ\mathrm{C}", UNIT, 38), buff=0.1).next_to(bB, UP, buff=0.35)
        self.p(FadeIn(bA), FadeIn(bB), FadeIn(lA), FadeIn(lB), FadeIn(rA), FadeIn(rB), rt=1.0)
        self.dire("Deux blocs de cuivre, l'un à 80 °C, l'autre à 20 °C, mis en contact et isolés du reste du monde.", lire=1.6)
        nA.add_updater(lambda m: m.set_value(thA()))
        nB.add_updater(lambda m: m.set_value(thB()))
        mil = interpolate_color(ManimColor(CHAUD_B), ManimColor(FROID_B), 0.5)
        fleche = Arrow([-0.7, -1.1, 0], [0.7, -1.1, 0], buff=0, color=EN, stroke_width=5)
        lq = tx("chaleur", 22, EN).next_to(fleche, DOWN, buff=0.1)
        self.p(GrowArrow(fleche), FadeIn(lq), rt=0.6)
        self.p(tps.animate.set_value(2.0), bA.animate.set_fill(mil), bB.animate.set_fill(mil), rt=4.0, rate_func=linear)
        self.dire("Les températures s'égalisent. Jamais l'inverse : le froid ne cède pas spontanément sa chaleur au chaud.", lire=2.2)
        self.dire("Pourquoi ? Et que veut dire « température » pour des atomes ? Un modèle très simple va répondre : le solide d'Einstein.",
                  lire=2.2)
        self.vider()

    # ---------------- 1. Le modèle : des atomes qui vibrent, un échange par le ressort, puis les quanta ----------------
    def ressort(self, a, b, n=9, amp=0.12, c=WHITE):
        pts = [a]
        for k in range(1, 2 * n):
            f = k / (2 * n)
            pts.append(a + (b - a) * f + UP * amp * (1 if k % 2 else -1))
        pts.append(b)
        return VMobject(stroke_color=c, stroke_width=2).set_points_as_corners(pts)

    def modele(self):
        tps = ValueTracker(0)
        tps.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(tps)
        # --- la chaîne d'atomes
        n_at, y, r_at = 7, 0.9, 0.22
        xs = [-4.5 + 1.5 * i for i in range(n_at)]
        rng = random.Random(2)
        amp = [rng.uniform(0.08, 0.24) for _ in range(n_at)]
        om = [rng.uniform(7, 10) for _ in range(n_at)]
        ph = [rng.uniform(0, 6.28) for _ in range(n_at)]
        atomes = VGroup(*[Dot([x, y, 0], radius=r_at, color=EN) for x in xs])
        for i, a in enumerate(atomes):
            a.add_updater(lambda m, i=i: m.move_to([xs[i] + amp[i] * math.sin(om[i] * tps.get_value() + ph[i]), y, 0]))
        mg = Line([-5.8, y - 0.5, 0], [-5.8, y + 0.5, 0], color=SOFT, stroke_width=4)
        md = Line([5.8, y - 0.5, 0], [5.8, y + 0.5, 0], color=SOFT, stroke_width=4)

        def bouts(k):
            if k == 0:
                return np.array([-5.8, y, 0]), atomes[0].get_center() + LEFT * r_at
            if k == n_at:
                return atomes[-1].get_center() + RIGHT * r_at, np.array([5.8, y, 0])
            return atomes[k - 1].get_center() + RIGHT * r_at, atomes[k].get_center() + LEFT * r_at
        ressorts = VGroup(*[always_redraw(lambda k=k: self.ressort(*bouts(k), n=7, amp=0.1)) for k in range(n_at + 1)])
        self.p(FadeIn(mg), FadeIn(md), FadeIn(atomes), FadeIn(ressorts), rt=1.0)
        self.dire("Un solide vu de très près : des atomes liés à leurs voisins par des liaisons qui se comportent comme des ressorts.", lire=2.0)
        self.dire("Chaque atome vibre autour de sa place : c'est son agitation thermique. Plus il a d'énergie, plus il vibre fort.", lire=2.2)
        self.vider(garder=(tps,))
        # --- deux atomes couplés : ce qu'est un échange d'énergie
        t0 = tps.get_value()
        xa, xb, yy = -1.3, 1.3, 1.0

        def uA():
            t = tps.get_value() - t0
            return 0.5 * math.cos(0.55 * t) * math.cos(8 * t)

        def uB():
            t = tps.get_value() - t0
            return 0.5 * math.sin(0.55 * t) * math.sin(8 * t)

        def eA():
            return math.cos(0.55 * (tps.get_value() - t0)) ** 2

        def eB():
            return math.sin(0.55 * (tps.get_value() - t0)) ** 2
        A = Dot([xa, yy, 0], radius=0.26, color=EN)
        B = Dot([xb, yy, 0], radius=0.26, color=EN)
        A.add_updater(lambda m: m.move_to([xa + uA(), yy, 0]))
        B.add_updater(lambda m: m.move_to([xb + uB(), yy, 0]))
        m1 = Line([-3.9, yy - 0.5, 0], [-3.9, yy + 0.5, 0], color=SOFT, stroke_width=4)
        m2 = Line([3.9, yy - 0.5, 0], [3.9, yy + 0.5, 0], color=SOFT, stroke_width=4)
        rs = VGroup(always_redraw(lambda: self.ressort(np.array([-3.9, yy, 0]), A.get_center() + LEFT * 0.26, n=8)),
                    always_redraw(lambda: self.ressort(A.get_center() + RIGHT * 0.26, B.get_center() + LEFT * 0.26, n=6, c=ABSO)),
                    always_redraw(lambda: self.ressort(B.get_center() + RIGHT * 0.26, np.array([3.9, yy, 0]), n=8)))
        base, hmax = -2.1, 1.6

        def barre(fn, x):
            return always_redraw(lambda: Rectangle(width=0.7, height=max(0.02, hmax * fn()), stroke_width=0, fill_color=EN,
                                                   fill_opacity=0.9).move_to([x, base + max(0.02, hmax * fn()) / 2, 0]))
        bA, bB = barre(eA, xa), barre(eB, xb)
        sol = Line([xa - 0.8, base, 0], [xb + 0.8, base, 0], color=SOFT, stroke_width=2)
        lA = tx("énergie de A", 18, SOFT).next_to([xa, base, 0], DOWN, buff=0.1)
        lB = tx("énergie de B", 18, SOFT).next_to([xb, base, 0], DOWN, buff=0.1)
        nA = tx("A", 22, WHITE).next_to([xa, yy, 0], UP, buff=0.45)
        nB = tx("B", 22, WHITE).next_to([xb, yy, 0], UP, buff=0.45)
        self.p(FadeIn(m1), FadeIn(m2), FadeIn(A), FadeIn(B), FadeIn(rs), FadeIn(nA), FadeIn(nB), rt=0.8)
        self.p(FadeIn(sol), FadeIn(bA), FadeIn(bB), FadeIn(lA), FadeIn(lB), rt=0.6)
        self.dire("Isolons deux atomes voisins. A vibre fort, B est presque immobile.", lire=2.0)
        self.dire("Le ressort qui les relie (en jaune) tire et pousse B à chaque oscillation de A : petit à petit, la vibration passe de A à B…",
                  lire=3.6)
        self.dire("… puis revient. Voilà ce qu'est un échange d'énergie entre deux oscillateurs. La somme des deux énergies ne change pas.",
                  lire=4.6)
        self.vider(garder=(tps,))
        # --- les quanta : l'énergie ne passe que par paquets
        nq = [4, 0]
        ampq = [ValueTracker(0.11 * math.sqrt(4)), ValueTracker(0.0)]
        A = Dot([xa, yy, 0], radius=0.26, color=EN)
        B = Dot([xb, yy, 0], radius=0.26, color=EN)
        A.add_updater(lambda m: m.move_to([xa + ampq[0].get_value() * math.sin(9 * tps.get_value()), yy, 0]))
        B.add_updater(lambda m: m.move_to([xb + ampq[1].get_value() * math.sin(9.6 * tps.get_value() + 1), yy, 0]))
        rs = VGroup(always_redraw(lambda: self.ressort(np.array([-3.9, yy, 0]), A.get_center() + LEFT * 0.26, n=8)),
                    always_redraw(lambda: self.ressort(A.get_center() + RIGHT * 0.26, B.get_center() + LEFT * 0.26, n=6)),
                    always_redraw(lambda: self.ressort(B.get_center() + RIGHT * 0.26, np.array([3.9, yy, 0]), n=8)))
        pas, yb0 = 0.34, -2.0

        def place(i, k):
            return np.array([(xa, xb)[i], yb0 + 0.17 + k * pas, 0])
        tubes = VGroup(*[RoundedRectangle(width=0.5, height=1.75, corner_radius=0.12, stroke_color=SOFT, stroke_width=2)
                         .move_to([x, yb0 + 0.87, 0]) for x in (xa, xb)])
        piles = [[Dot(place(0, k), radius=0.13, color=EN) for k in range(4)], []]
        m1 = Line([-3.9, yy - 0.5, 0], [-3.9, yy + 0.5, 0], color=SOFT, stroke_width=4)
        m2 = Line([3.9, yy - 0.5, 0], [3.9, yy + 0.5, 0], color=SOFT, stroke_width=4)
        self.p(FadeIn(m1), FadeIn(m2), FadeIn(A), FadeIn(B), FadeIn(rs), rt=0.6)
        self.dire("Mais à l'échelle des atomes, la mécanique quantique impose une règle : l'énergie d'un oscillateur ne varie que par paquets égaux, ħω.",
                  lire=2.6)
        self.p(FadeIn(tubes), LaggedStart(*[FadeIn(b, scale=0.5) for b in piles[0]], lag_ratio=0.2), rt=1.0)
        eq = row(mx(r"E = n\,\hbar\omega", EN, 40), tx("(n quanta, en partant du niveau le plus bas)", 20, SOFT), buff=0.3)
        eq.move_to([0, 2.4, 0])
        self.p(FadeIn(eq), rt=0.5)
        self.dire("On dessine chaque paquet, un quantum, comme une bille sous son atome. A a 4 quanta, B aucun.", lire=1.8)
        self.dire("Un échange, c'est alors un quantum qui passe de A à B par le ressort : A vibre un peu moins, B un peu plus.", lire=0.4)
        for k in range(3):
            b = piles[0].pop()
            piles[1].append(b)
            self.p(b.animate(path_arc=-1.1).move_to(place(1, len(piles[1]) - 1)),
                   ampq[0].animate.set_value(0.11 * math.sqrt(len(piles[0]))),
                   ampq[1].animate.set_value(0.11 * math.sqrt(len(piles[1]))), rt=1.1)
            self.pause(0.6)
        self.pause(1.0)
        self.vider(garder=(tps,))
        # --- un petit solide : 6 atomes, 8 quanta, échanges entre voisins
        etat = [3, 0, 1, 2, 0, 2]
        x0, dx = -3.75, 1.5
        ya = 1.15
        pas, yb0 = 0.3, -2.2
        xs6 = [x0 + i * dx for i in range(6)]
        amps = [ValueTracker(0.09 * math.sqrt(n)) for n in etat]
        oms = [8 + 0.5 * i for i in range(6)]
        at = VGroup(*[Dot([x, ya, 0], radius=0.22, color=EN) for x in xs6])
        for i, a in enumerate(at):
            a.add_updater(lambda m, i=i: m.move_to([xs6[i] + amps[i].get_value() * math.sin(oms[i] * tps.get_value() + i), ya, 0]))
        rs = VGroup(*[always_redraw(lambda i=i: self.ressort(at[i].get_center() + RIGHT * 0.22, at[i + 1].get_center() + LEFT * 0.22,
                                                            n=6, amp=0.09)) for i in range(5)])

        def place6(i, k):
            return np.array([xs6[i], yb0 + 0.16 + k * pas, 0])
        tubes = VGroup(*[RoundedRectangle(width=0.46, height=2.5, corner_radius=0.12, stroke_color=SOFT, stroke_width=2)
                         .move_to([x, yb0 + 1.25, 0]) for x in xs6])
        piles = [[Dot(place6(i, k), radius=0.12, color=EN) for k in range(n)] for i, n in enumerate(etat)]
        lt = row(tx("Un petit solide : 6 oscillateurs, 8 quanta.", 24, WHITE), mx(r"E = 8\,\hbar\omega", EN, 34), buff=0.4)
        lt.move_to([0, 2.45, 0])
        self.p(FadeIn(at), FadeIn(rs), FadeIn(tubes), FadeIn(VGroup(*[b for p_ in piles for b in p_])), FadeIn(lt), rt=1.0)
        self.dire("(En vrai, un atome vibre dans les trois directions : trois oscillateurs. On en dessine un par atome.)", lire=1.6)
        self.dire("Les quanta passent de voisin en voisin, au hasard des vibrations. L'énergie totale, elle, ne change jamais.", lire=0.4)
        rng = random.Random(3)
        for k in range(12):
            while True:
                i = rng.randrange(6)
                j = i + rng.choice([-1, 1])
                if 0 <= j < 6 and piles[i]:
                    break
            b = piles[i].pop()
            piles[j].append(b)
            self.p(b.animate(path_arc=-1.2).move_to(place6(j, len(piles[j]) - 1)),
                   amps[i].animate.set_value(0.09 * math.sqrt(len(piles[i]))),
                   amps[j].animate.set_value(0.09 * math.sqrt(len(piles[j]))), rt=0.9 if k < 5 else 0.6)
        self.dire("Pour décrire ce solide, deux niveaux de détail sont possibles.", lire=1.2)
        self.vider()

    # ---------------- 2. Micro-états et dénombrement ----------------
    def compter(self):
        c1 = self.carte("Micro-état", "le nombre de quanta de chaque oscillateur : tout le détail.", EN, [-3.2, 1.9, 0], w=4.6)
        c2 = self.carte("Macro-état", "seulement ce qu'on mesure : ici, l'énergie totale.", TT, [3.2, 1.9, 0], w=4.6)
        self.dire("Le micro-état donne le détail, le macro-état ce qu'on mesure. Un même macro-état correspond à beaucoup de micro-états.",
                  lire=2.2)
        self.p(FadeOut(c1), FadeOut(c2), rt=0.5)
        titre = row(tx("3 oscillateurs, 3 quanta : tous les micro-états", 26, WHITE), buff=0.2).move_to([0, 2.45, 0])
        self.p(FadeIn(titre), rt=0.5)
        minis = VGroup()
        for k, e in enumerate(ETATS33):
            m = mini(e, r=0.1, dx=0.42, pas=0.24)
            m.move_to([-4.8 + 2.4 * (k % 5), 1.25 - 1.45 * (k // 5), 0])
            minis.add(m)
        self.p(LaggedStart(*[FadeIn(m, shift=DOWN * 0.1) for m in minis], lag_ratio=0.15), rt=2.4)
        om = mx(r"\Omega = 10", OM, 48).move_to([0, -1.25, 0])
        self.p(Write(om), rt=0.6)
        self.dire("Il y en a 10. On note Ω le nombre de micro-états d'un macro-état. Comment les compter sans tous les dessiner ?",
                  lire=2.0)
        # billes et barres
        choix = [4, 9, 2]
        codes = VGroup()
        self.p(FadeOut(om), *[minis[k].animate.set_opacity(0.25) for k in range(10) if k not in choix], rt=0.6)
        for n, k in enumerate(choix):
            cb = code_barres(ETATS33[k]).move_to([-3.6 + 3.6 * n, -1.2, 0])
            fl = Arrow(minis[k].get_bottom() + DOWN * 0.05, cb.get_top() + UP * 0.1, buff=0.05, color=SOFT,
                       stroke_width=2, tip_length=0.12) if k < 5 else None
            self.p(TransformFromCopy(minis[k], cb), rt=1.0)
            codes.add(cb)
        self.dire("Écrivons chaque micro-état en une ligne : les quanta en billes, et des barres pour séparer les oscillateurs.", lire=2.2)
        self.dire("3 billes et 2 barres : 5 places. Un micro-état, c'est le choix des 2 places des barres parmi les 5.", lire=2.2)
        self.vider(garder=())
        f1 = mx(r"\Omega(N,q) = \binom{q+N-1}{q} = \dfrac{(q+N-1)!}{q!\,(N-1)!}", WHITE, 46).move_to([0, 1.4, 0])
        lab = tx("q billes, N − 1 barres : on choisit les places des billes parmi les q + N − 1", 22, SOFT).next_to(f1, UP, buff=0.4)
        self.p(FadeIn(lab), Write(f1), rt=1.4)
        cad = self.encadre(f1)
        an = row(mx(r"\Omega(3,3) = \dfrac{5!}{3!\times 2!} =", WHITE, 42), mx("10", RES, 46), buff=0.2).move_to([0, -0.35, 0])
        self.p(FadeIn(an, shift=UP * 0.1), rt=0.8)
        self.dire("Vérification : avec N = 3 oscillateurs et q = 3 quanta, on retrouve bien les 10 micro-états.", lire=1.6)
        t2 = VGroup(
            row(mx(r"N=10,\ q=10 :", WHITE, 36), mx(r"\Omega = 92\,378", OM, 36), buff=0.3),
            row(mx(r"N=100,\ q=100 :", WHITE, 36), mx(r"\Omega \approx 4{,}5\times 10^{58}", OM, 36), buff=0.3),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, -1.75, 0])
        self.p(FadeIn(t2[0]), rt=0.5)
        self.pause(1.0)
        self.p(FadeIn(t2[1]), rt=0.5)
        self.dire("Ω explose avec la taille du système. C'est cette explosion qui rendra le monde macroscopique si prévisible.", lire=2.0)
        self.vider()

    # ---------------- 3. Le postulat ----------------
    def postulat(self):
        x0, dx, y0, pas = -5.4, 0.8, -1.6, 0.42
        tubes = VGroup(*[RoundedRectangle(width=0.5, height=1.6, corner_radius=0.12, stroke_color=SOFT, stroke_width=2)
                         .move_to([x0 + i * dx, y0 + 0.8, 0]) for i in range(3)])

        def place(i, k):
            return np.array([x0 + i * dx, y0 + 0.22 + k * pas, 0])
        etat = [1, 1, 1]
        piles = [[Dot(place(i, 0), radius=0.15, color=EN)] for i in range(3)]
        minis = VGroup()
        for k, e in enumerate(ETATS33):
            m = mini(e, r=0.07, dx=0.27, pas=0.17)
            m.move_to([-0.6 + 1.5 * (k % 5), 1.75 - 1.05 * (k // 5), 0])
            minis.add(m)
        base_y, hmax = -2.35, 1.3
        barres = VGroup(*[Rectangle(width=0.5, height=0.01, stroke_width=0, fill_color=OM, fill_opacity=0.85)
                          .move_to([-0.6 + 0.66 * k, base_y, 0]) for k in range(10)])
        sol = Line([-1.0, base_y, 0], [5.6, base_y, 0], color=SOFT, stroke_width=2)
        lb = tx("nombre de visites de chaque micro-état", 18, SOFT).move_to([2.3, base_y + hmax + 0.3, 0])
        index = {e: k for k, e in enumerate(ETATS33)}
        cadre = SurroundingRectangle(minis[index[(1, 1, 1)]], color=ABSO, buff=0.1, stroke_width=2.5)
        self.p(FadeIn(tubes), FadeIn(VGroup(*[p_[0] for p_ in piles])), FadeIn(minis, lag_ratio=0.05), rt=1.0)
        self.p(Create(cadre), rt=0.5)
        self.dire("Laissons les quanta s'échanger au hasard, et suivons le micro-état visité (cadre jaune).", lire=0.6)
        rng = random.Random(7)
        for k in range(9):
            while True:
                i, j = rng.sample(range(3), 2)
                if etat[i] > 0:
                    break
            etat[i] -= 1
            etat[j] += 1
            b = piles[i].pop()
            piles[j].append(b)
            self.p(b.animate(path_arc=-1.2).move_to(place(j, len(piles[j]) - 1)),
                   cadre.animate.move_to(minis[index[tuple(etat)]]), rt=0.9)
            self.pause(0.3)
        # en accéléré : 20 000 échanges calculés, l'histogramme se remplit
        etat = list(etat)
        cumul = []
        vis = np.zeros(10)
        for s in range(20000):
            i, j = rng.sample(range(3), 2)
            if etat[i] > 0:
                etat[i] -= 1
                etat[j] += 1
            vis[index[tuple(etat)]] += 1
            if (s + 1) % 100 == 0:
                cumul.append(vis.copy())
        avance = ValueTracker(0)
        compteur = Integer(0, font_size=30, color=WHITE)
        compteur.add_updater(lambda m: m.set_value(100 * int(avance.get_value())))
        lacc = row(tx("en accéléré :", 20, SOFT), compteur, tx("échanges", 20, SOFT), buff=0.12).move_to([2.3, 2.5, 0])

        def maj(g):
            v = cumul[min(int(avance.get_value()), len(cumul) - 1)]
            ref = max(v.mean() * 1.6, 1)
            for k, r in enumerate(g):
                h = max(0.01, min(hmax, hmax * v[k] / ref))
                r.stretch_to_fit_height(h)
                r.move_to([-0.6 + 0.66 * k, base_y + h / 2, 0])
        self.p(FadeIn(sol), FadeIn(barres), FadeIn(lb), FadeIn(lacc), FadeOut(cadre), rt=0.6)
        barres.add_updater(maj)
        self.dire("Faisons maintenant le calcul en accéléré sur 20 000 échanges, en comptant les visites de chaque micro-état.", lire=0.6)
        self.p(avance.animate.set_value(len(cumul) - 1), rt=7.0, rate_func=rate_functions.ease_in_out_sine)
        self.dire("Les 10 micro-états sont visités aussi souvent les uns que les autres : aucun n'est privilégié.", lire=2.4)
        barres.clear_updaters()
        compteur.clear_updaters()
        c = self.carte("Postulat fondamental",
                       "pour un système isolé à l'équilibre, tous les micro-états accessibles sont équiprobables.",
                       OM, [-3.0, 1.2, 0], w=4.4)
        self.briller(c[0], c=OM, force=0.8)
        self.dire("C'est le point de départ de toute la physique statistique. Tout le reste va se déduire en comptant.", lire=2.0)
        self.vider()

    # ---------------- 3 bis. Pourquoi l'énergie est une variable d'état ----------------
    def typicite(self):
        N, q, cote = 400, 200, 0.1
        rng = random.Random(11)

        def tirage():
            barres_ = sorted(rng.sample(range(q + N - 1), N - 1))
            n, prec = [], -1
            for b in barres_:
                n.append(b - prec - 1)
                prec = b
            n.append(q + N - 1 - prec - 1)
            return n
        self.dire("Pourquoi décrire le solide par son énergie, et pas par autre chose ?", lire=1.2)
        self.dire("Les échanges mélangent tout : qui a combien de quanta change sans cesse. Une seule chose ne bouge jamais : l'énergie totale.",
                  lire=2.4)
        grilles, histos = VGroup(), VGroup()
        for g in range(3):
            n = tirage()
            cx = -4.3 + 4.3 * g
            gr = VGroup(*[Square(side_length=cote * 0.9, stroke_width=0, fill_color=couleur_n(n[k]), fill_opacity=1)
                          .move_to([cx - 0.95 + (k % 20) * cote, 1.95 - (k // 20) * cote, 0]) for k in range(N)])
            grilles.add(gr)
            cpt = [sum(1 for x in n if x == v) for v in range(3)] + [sum(1 for x in n if x >= 3)]
            h = VGroup()
            for v in range(4):
                hh = 1.1 * cpt[v] / 280
                h.add(Rectangle(width=0.42, height=max(0.02, hh), stroke_width=0, fill_color=couleur_n(v), fill_opacity=1)
                      .move_to([cx - 0.8 + 0.53 * v, -1.95 + hh / 2, 0]))
                h.add(mx(str(cpt[v]), WHITE, 22).move_to([cx - 0.8 + 0.53 * v, -1.95 + hh + 0.18, 0]))
            h.add(Line([cx - 1.1, -1.95, 0], [cx + 1.1, -1.95, 0], color=SOFT, stroke_width=2))
            for v, s in enumerate(["0", "1", "2", "3+"]):
                h.add(mx(s, SOFT, 20).move_to([cx - 0.8 + 0.53 * v, -2.15, 0]))
            histos.add(h)
        titres = VGroup(*[mx(r"E = 200\,\hbar\omega", EN, 30).next_to(gr, UP, buff=0.12) for gr in grilles])
        leg = VGroup(*[row(Square(side_length=0.15, stroke_width=0, fill_color=couleur_n(n), fill_opacity=1),
                           mx(str(n) if n < 3 else "3+", SOFT, 20), buff=0.06) for n in range(4)]).arrange(RIGHT, buff=0.22)
        lleg = tx("quanta par oscillateur :", 18, SOFT)
        legende = row(lleg, leg, buff=0.15).move_to([0, -0.4, 0])
        self.p(LaggedStart(*[FadeIn(gr) for gr in grilles], lag_ratio=0.3), FadeIn(titres), FadeIn(legende), rt=1.6)
        self.dire("Trois micro-états tirés au hasard parmi tous ceux de même énergie (400 oscillateurs, 200 quanta). Dans le détail, rien à voir.",
                  lire=2.6)
        self.p(LaggedStart(*[FadeIn(h, shift=UP * 0.1) for h in histos], lag_ratio=0.3), rt=1.4)
        self.dire("Mais comptons les oscillateurs qui ont 0, 1, 2, 3 quanta ou plus : presque les mêmes nombres dans les trois.",
                  lire=2.4)
        self.dire("À énergie fixée, l'immense majorité des micro-états se ressemblent à notre échelle. C'est pour ça qu'une seule grandeur suffit.",
                  lire=2.6)
        self.vider()
        c = self.carte("Variables d'état",
                       "les grandeurs conservées (ici E ; pour un fluide aussi V et N). Elles fixent Ω, et presque tous les micro-états compatibles se ressemblent.",
                       TT, [0, 0.6, 0], w=7.0)
        self.dire("Ce qui est conservé survit au mélange : c'est ce qui décrit l'état macroscopique. Le reste est oublié.", lire=2.2)
        self.vider()

    # ---------------- 4. Deux solides en contact ----------------
    def deux_solides(self):
        self.dire("Mettons en contact deux solides A et B, isolés ensemble. Les quanta peuvent passer de l'un à l'autre.", lire=1.6)
        tA = tx("A : 3 oscillateurs", 24, WHITE).move_to([-3.4, 2.4, 0])
        tB = tx("B : 3 oscillateurs", 24, WHITE).move_to([3.4, 2.4, 0])
        tq = mx(r"q_A+q_B=6", EN, 36).move_to([0, 2.4, 0])
        self.p(FadeIn(tA), FadeIn(tB), FadeIn(tq), rt=0.6)
        self.dire("Le macro-état est maintenant le partage : combien de quanta dans A ? Prenons $q_A = 2$, donc $q_B = 4$.", lire=2.0)
        mA = mini((2, 0, 0), r=0.1, dx=0.42, pas=0.24).move_to([-3.4, 1.45, 0])
        mB = mini((4, 0, 0), r=0.1, dx=0.42, pas=0.24).move_to([3.4, 1.45, 0])
        oA = mx(r"\Omega_A = 6", OM, 36).next_to(mA, DOWN, buff=0.25)
        oB = mx(r"\Omega_B = 15", OM, 36).next_to(mB, DOWN, buff=0.25)
        self.p(FadeIn(mA), FadeIn(mB), rt=0.5)
        self.p(Write(oA), Write(oB), rt=0.8)
        grille = VGroup(*[Dot([-2.1 + 0.3 * j, 0.0 - 0.3 * i, 0], radius=0.06, color=OM) for i in range(6) for j in range(15)])
        grille.move_to([0, -0.55, 0])
        lg1 = tx("6 façons pour A", 18, SOFT).next_to(grille, LEFT, buff=0.2)
        lg2 = tx("15 façons pour B", 18, SOFT).next_to(grille, UP, buff=0.12)
        self.p(FadeIn(lg1), FadeIn(lg2), LaggedStart(*[FadeIn(d, scale=0.3) for d in grille], lag_ratio=0.01), rt=2.0)
        res = mx(r"\Omega_{tot} = \Omega_A\times\Omega_B = 6\times 15 = 90", WHITE, 38).next_to(grille, DOWN, buff=0.3)
        self.p(Write(res), rt=0.8)
        self.dire("Chaque micro-état de A peut s'associer à chaque micro-état de B : les nombres se multiplient. 90 micro-états pour ce partage.",
                  lire=2.4)
        self.vider()
        # le diagramme des partages
        vals = [omega(3, a) * omega(3, 6 - a) for a in range(7)]
        rp = repere((0, 7, 1), (0, 110, 20), 6.4, 3.4, [-0.6, 0.35, 0], r"q_A", r"\Omega_A\,\Omega_B",
                    xnums=list(range(7)), ynums=[0, 50, 100], xticks=list(range(7)), yticks=list(range(0, 111, 10)))
        ax = rp[0]
        bars = VGroup(*[Rectangle(width=0.55, height=max(0.01, ax.c2p(0, v)[1] - ax.c2p(0, 0)[1]), stroke_width=0,
                                  fill_color=OM, fill_opacity=0.85).move_to(ax.c2p(a + 0.5, v / 2)) for a, v in enumerate(vals)])
        for b in bars:
            b.shift(LEFT * (ax.c2p(0.5, 0)[0] - ax.c2p(0, 0)[0]))
        etq = VGroup(*[mx(str(v), WHITE, 24).next_to(bars[a], UP, buff=0.08) for a, v in enumerate(vals)])
        self.p(FadeIn(rp), rt=0.6)
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.12), FadeIn(etq, lag_ratio=0.12), rt=1.8)
        tot = mx(r"\text{total : } 462 = \Omega(6,6)", WHITE, 32).move_to([4.6, 1.6, 0])
        self.p(FadeIn(tot), rt=0.5)
        self.dire("Tous les partages, avec leur nombre de micro-états. D'après le postulat, chaque micro-état a la même chance : 1 sur 462.",
                  lire=2.2)
        r3 = self.entourer(VGroup(bars[3], etq[3]))
        self.dire("Partage le plus probable : $q_A = 3$, 100 chances sur 462. Mais tout dans B ($q_A = 0$) arrive encore 28 fois sur 462 : 6 %.",
                  lire=2.4)
        self.dire("Avec si peu d'oscillateurs, rien n'est net. Que se passe-t-il quand le solide grossit ?", lire=1.4)
        self.vider()

    # ---------------- 5. Beaucoup d'oscillateurs ----------------
    def grand_nombre(self):
        rp = repere((0, 1, 0.2), (0, 1.1, 0.5), 6.6, 3.2, [-1.3, 0.45, 0], r"q_A/q", r"P/P_{max}",
                    xnums=[0, 0.2, 0.4, 0.6, 0.8, 1], ynums=[0, 1], xticks=[0.2 * k for k in range(6)], yticks=[0.5, 1])
        ax = rp[0]
        self.p(FadeIn(rp), rt=0.6)
        cas = [((15, 10, 5), SOFT, "25 oscillateurs"), ((150, 100, 50), EN, "250 oscillateurs"),
               ((1500, 1000, 500), OM, "2 500 oscillateurs")]
        leg = VGroup()
        for k, ((a, b, q), c, nom) in enumerate(cas):
            w = [ln_omega(a, x) + ln_omega(b, q - x) for x in range(q + 1)]
            m = max(w)
            pts = [ax.c2p(x / q, math.exp(v - m)) for x, v in enumerate(w)]
            cb = VMobject(stroke_color=c, stroke_width=3.5)
            cb.set_points_smoothly(pts) if q > 6 else cb.set_points_as_corners(pts)
            ll = row(Line(LEFT * 0.2, RIGHT * 0.2, color=c, stroke_width=4), tx(nom, 20, WHITE), buff=0.15)
            ll.move_to([4.6, 1.6 - 0.45 * k, 0]).align_to([3.2, 0, 0], LEFT)
            leg.add(ll)
            self.p(Create(cb), FadeIn(ll), rt=1.4)
            if k == 0:
                self.dire("Même rapport : 3/5 des oscillateurs dans A, et 1 quantum pour 5 oscillateurs. Avec 25 oscillateurs, la courbe est large.",
                          lire=2.0)
            elif k == 1:
                self.dire("Dix fois plus : la courbe se resserre autour de 0,6.", lire=1.4)
            else:
                self.dire("Encore dix fois plus : un pic étroit. La largeur relative diminue comme $1/\\sqrt{N}$.", lire=2.0)
        self.dire("Les quanta finissent répartis en proportion du nombre d'oscillateurs : 60 % dans A. Voyons-le en direct.", lire=1.8)
        self.vider()
        # simulation : 300 + 200 oscillateurs, 100 quanta, tous au départ dans B
        lig, colA, colB = 20, 15, 10
        cote = 0.17
        ox, oy = -6.0, -2.15
        N = lig * (colA + colB)
        rng = np.random.default_rng(5)
        etat = np.zeros(N, dtype=int)
        idB = [r * (colA + colB) + c for r in range(lig) for c in range(colA, colA + colB)]
        for _ in range(100):
            etat[rng.choice(idB)] += 1
        voisins = []
        for r in range(lig):
            for c in range(colA + colB):
                i = r * (colA + colB) + c
                if c + 1 < colA + colB:
                    voisins += [(i, i + 1), (i + 1, i)]
                if r + 1 < lig:
                    voisins += [(i, i + (colA + colB)), (i + (colA + colB), i)]
        voisins = np.array(voisins)
        enA = np.array([(k % (colA + colB)) < colA for k in range(N)])
        duree, fps = 42.0, 30
        nimg = int(duree * fps) + 2
        film = np.zeros((nimg, N), dtype=np.int8)
        qA = np.zeros(nimg)
        tirages = rng.integers(0, len(voisins), size=(nimg, 900))
        e = etat.copy()
        for f in range(nimg):
            film[f] = e
            qA[f] = e[enA].sum()
            for t_ in tirages[f]:
                i, j = voisins[t_]
                if e[i] > 0:
                    e[i] -= 1
                    e[j] += 1
        cases = VGroup(*[Square(side_length=cote * 0.9, stroke_width=0, fill_color=couleur_n(film[0][k]), fill_opacity=1)
                         .move_to([ox + (k % (colA + colB)) * cote + (0.08 if (k % (colA + colB)) >= colA else 0),
                                   oy + (k // (colA + colB)) * cote, 0]) for k in range(N)])
        cA = SurroundingRectangle(VGroup(*[cases[k] for k in range(N) if enA[k]]), color=SOFT, buff=0.04, stroke_width=2)
        cB = SurroundingRectangle(VGroup(*[cases[k] for k in range(N) if not enA[k]]), color=SOFT, buff=0.04, stroke_width=2)
        tA = tx("A : 300 oscillateurs", 20, WHITE).next_to(cA, UP, buff=0.12)
        tB = tx("B : 200", 20, WHITE).next_to(cB, UP, buff=0.12)
        leg = VGroup(*[row(Square(side_length=0.16, stroke_width=0, fill_color=couleur_n(n), fill_opacity=1),
                           mx(str(n) if n < 3 else r"3+", SOFT, 22), buff=0.08) for n in range(4)]).arrange(RIGHT, buff=0.25)
        leg.next_to(VGroup(cA, cB), DOWN, buff=0.12)
        ltit = tx("quanta par oscillateur :", 18, SOFT).next_to(leg, LEFT, buff=0.15)
        rp = repere((0, 40, 10), (0, 100, 20), 4.2, 2.6, [3.9, 0.55, 0], r"t", r"q_A",
                    xnums=[], ynums=[0, 60, 100], xticks=[10, 20, 30, 40], yticks=list(range(0, 101, 20)), fs=20)
        ax = rp[0]
        l60 = DashedLine(ax.c2p(0, 60), ax.c2p(40, 60), color=SOFT, stroke_width=1.5, dash_length=0.07)
        st = dict(t=0.0, f=0)

        def maj(g, dt):
            st["t"] += dt
            f = min(int(st["t"] * fps), nimg - 1)
            if f != st["f"]:
                diff = np.nonzero(film[f] != film[st["f"]])[0]
                for k in diff:
                    g[k].set_fill(couleur_n(film[f][k]))
                st["f"] = f

        def trace():
            f = st["f"]
            if f < 2:
                return VMobject()
            idx = list(range(0, f, 6)) + [f]
            return VMobject(stroke_color=EN, stroke_width=3).set_points_as_corners(
                [ax.c2p(min(i / fps, 40), qA[i]) for i in idx])
        lq = always_redraw(lambda: mx(r"q_A = %d" % int(qA[st["f"]]), EN, 34).move_to([3.9, 2.45, 0]))
        self.p(FadeIn(cases), Create(cA), Create(cB), FadeIn(tA), FadeIn(tB), FadeIn(leg), FadeIn(ltit), rt=1.0)
        self.p(FadeIn(rp), Create(l60), FadeIn(lq), rt=0.6)
        self.dire("500 oscillateurs, 100 quanta, tous au départ dans B : B est chaud, A est froid. Chaque case est un oscillateur.", lire=0.6)
        cases.add_updater(maj)
        tr = always_redraw(trace)
        self.add(tr)
        self.pause(4.0)
        self.dire("Les quanta passent de voisin en voisin au hasard : ils envahissent A. La chaleur va du chaud vers le froid.", lire=8.0)
        self.dire("Puis $q_A$ se stabilise près de 60 et ne fait plus que fluctuer d'environ 5 : c'est l'équilibre thermique.", lire=8.0)
        self.dire("Revenir spontanément à « tout dans B » ? Possible en principe, mais $4\\times10^{-34}$ fois moins probable que le partage 60/40.",
                  lire=6.0)
        self.dire("L'irréversibilité n'est pas une loi des chocs : c'est juste que l'état d'équilibre a écrasant plus de micro-états.",
                  lire=4.0)
        self.attendre_fin(st, duree)
        self.vider()

    def attendre_fin(self, st, duree):
        reste = duree - st["t"] - 0.1
        if reste > 0:
            self.pause(reste)

    # ---------------- 6. L'entropie, puis la température en trois temps ----------------
    def entropie_temperature(self):
        q = 100
        rp = repere((0, 100, 20), (0, 280, 50), 6.0, 3.6, [-2.75, 0.35, 0], r"q_A", r"\ln\Omega",
                    xnums=[0, 20, 40, 60, 80, 100], ynums=[0, 100, 200], xticks=list(range(0, 101, 10)),
                    yticks=list(range(0, 281, 50)))
        ax = rp[0]
        fA = lambda x: ln_omega(300, x)
        fB = lambda x: ln_omega(200, q - x)
        cA = ax.plot(fA, x_range=[0, 100], color=EN, stroke_width=3)
        cB = ax.plot(fB, x_range=[0, 100], color=TT, stroke_width=3)
        cS = ax.plot(lambda x: fA(x) + fB(x), x_range=[0, 100], color=OM, stroke_width=3.5)
        lA = mx(r"\ln\Omega_A", EN, 28).next_to(ax.c2p(100, fA(100)), DOWN, buff=0.15).shift(LEFT * 0.4)
        lB = mx(r"\ln\Omega_B", TT, 28).next_to(ax.c2p(0, fB(0)), RIGHT, buff=0.15).shift(DOWN * 0.3)
        lS = mx(r"\ln(\Omega_A\Omega_B)", OM, 28).next_to(ax.c2p(60, fA(60) + fB(60)), UP, buff=0.15)
        # --- l'entropie
        self.dire("Revenons à nos 300 + 200 oscillateurs. Ω atteint des valeurs gigantesques, et pour deux systèmes, les Ω se multiplient.",
                  lire=2.2)
        d1 = mx(r"S = k_B\,\ln\Omega", OM, 54).move_to([3.7, 2.1, 0])
        self.p(Write(d1), rt=0.8)
        b1 = self.encadre(d1)
        props = VGroup(
            txm("additive : $\\Omega_A\\Omega_B$ donne $S_A + S_B$", 20, WHITE, w=5.0),
            txm("raisonnable : $\\ln(4{,}5\\times10^{58}) \\approx 135$", 20, WHITE, w=5.0),
            txm("$k_B = 1{,}38\\times10^{-23}$ J·K⁻¹ (constante de Boltzmann)", 20, SOFT, w=5.0),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).next_to(b1, DOWN, buff=0.35)
        self.dire("On définit l'entropie avec le logarithme de Ω (Boltzmann). Pourquoi le logarithme ?", lire=1.6)
        self.p(FadeIn(props[0]), rt=0.5)
        self.dire("D'abord, un logarithme transforme un produit en somme : l'entropie de deux systèmes est la somme de leurs entropies, comme une masse ou une énergie.",
                  lire=2.6)
        self.p(FadeIn(props[1]), rt=0.5)
        self.dire("Ensuite, il ramène des nombres astronomiques à des valeurs maniables. Le facteur $k_B$ donne des J·K⁻¹, l'unité de l'entropie de la thermodynamique.",
                  lire=2.4)
        self.p(FadeIn(props[2]), rt=0.4)
        self.p(FadeIn(rp), rt=0.5)
        self.p(Create(cA), FadeIn(lA), rt=0.9)
        self.p(Create(cB), FadeIn(lB), rt=0.9)
        self.p(Create(cS), FadeIn(lS), rt=0.9)
        sommet = Dot(ax.c2p(60, fA(60) + fB(60)), radius=0.08, color=ABSO)
        self.p(FadeIn(sommet, scale=0.5), rt=0.4)
        self.dire("La courbe rose est la somme des deux autres : l'entropie totale divisée par $k_B$. Son sommet : l'équilibre.",
                  lire=2.4)
        self.dire("Le second principe se lit sur ce graphe : un système isolé va vers le sommet de son entropie, et y reste.", lire=2.2)
        self.p(FadeOut(VGroup(d1, b1, props)), rt=0.5)
        # --- température, temps 1 : ce qu'on attend d'une température
        c1 = self.carte("Ce qu'on attend d'une température",
                        "1. Deux corps en contact qui n'échangent plus d'énergie ont la même température.\n2. Sinon, l'énergie va du plus chaud au plus froid.",
                        TT, [3.6, 1.3, 0], w=5.0)
        self.dire("Et la température ? Avant toute formule, rappelons ce que veut dire « plus chaud » : c'est le corps qui cède spontanément de l'énergie.",
                  lire=2.6)
        self.dire("Une bonne définition microscopique doit donc retrouver ces deux propriétés. Cherchons ce qui décide du sens de l'échange.",
                  lire=2.2)
        self.p(FadeOut(c1), rt=0.5)
        # --- temps 2 : ce qui décide du sens : le facteur gagné par quantum
        x0 = 60
        sA = (fA(x0 + 1) - fA(x0 - 1)) / 2
        sB = (fB(x0 + 1) - fB(x0 - 1)) / 2
        tgA = Line(ax.c2p(x0 - 22, fA(x0) - 22 * sA), ax.c2p(x0 + 22, fA(x0) + 22 * sA), color=ABSO, stroke_width=2.5)
        tgB = Line(ax.c2p(x0 - 22, fB(x0) - 22 * sB), ax.c2p(x0 + 22, fB(x0) + 22 * sB), color=ABSO, stroke_width=2.5)
        car = VGroup(
            tx("Un quantum passe de B à A :", 22, WHITE),
            row(txm("au départ ($q_A = 0$) :", 20, SOFT), mx(r"\Omega_A\times 300", EN, 32), mx(r"\Omega_B \div 3", TT, 32), buff=0.2),
            row(mx(r"\Rightarrow\ \Omega_A\Omega_B \times 100", OM, 32), buff=0.2),
            row(txm("à l'équilibre ($q_A = 60$) :", 20, SOFT), mx(r"\Omega_A\times 5{,}9", EN, 32), mx(r"\Omega_B\div 6{,}0", TT, 32), buff=0.2),
            row(mx(r"\Rightarrow\ \Omega_A\Omega_B \times 1", OM, 32), buff=0.2),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        ajuster(car, 5.2)
        car.move_to([3.75, 1.0, 0])
        self.p(FadeIn(car[0]), FadeIn(car[1]), rt=0.6)
        self.dire("Au départ, A est froid. Lui donner un quantum multiplie ses micro-états par 300 ; B, chaud, n'en perd qu'un facteur 3.", lire=2.4)
        self.p(FadeIn(car[2]), rt=0.5)
        self.dire("Le passage de B vers A mène à 100 fois plus de micro-états : il est 100 fois plus probable que l'inverse. L'énergie va de B vers A.",
                  lire=2.6)
        self.p(FadeIn(car[3]), FadeIn(car[4]), Create(tgA), Create(tgB), rt=0.8)
        self.dire("À l'équilibre, A gagne autant que B perd : plus de sens privilégié. Sur le graphe, les deux pentes se compensent.", lire=2.4)
        self.dire("Ce facteur gagné par quantum a donc les deux propriétés : égal à l'équilibre, et l'énergie va vers celui qui a le plus grand.",
                  lire=2.4)
        self.vider()
        # --- temps 3 : la définition, puis la vérification avec le thermomètre
        f1 = VGroup(tx("facteur gagné par quantum", 24, WHITE), mx(r"=\ \dfrac{\Omega(E+\hbar\omega)}{\Omega(E)}", WHITE, 40)).arrange(RIGHT, buff=0.2)
        f2 = mx(r"\ln(\text{facteur}) = \hbar\omega\,\dfrac{\partial\ln\Omega}{\partial E} = \dfrac{\hbar\omega}{k_B}\,\dfrac{\partial S}{\partial E}", WHITE, 40)
        f3 = mx(r"\text{facteur} = e^{\hbar\omega/k_BT}\quad\Longleftrightarrow\quad \dfrac{1}{T} = \dfrac{\partial S}{\partial E}", TT, 46)
        g = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45).move_to([0, 1.0, 0])
        self.p(FadeIn(f1), rt=0.6)
        self.dire("Écrivons ce facteur : le nombre de micro-états avec un quantum de plus, divisé par le nombre actuel.", lire=1.8)
        self.p(FadeIn(f2), rt=0.8)
        self.dire("Son logarithme, c'est la pente de ln Ω, multipliée par ħω : la pente de l'entropie, à un facteur près.", lire=2.0)
        self.p(Write(f3), rt=1.0)
        b3 = self.encadre(f3)
        self.dire("On définit T par ce facteur. Grand facteur = corps qui « a faim » d'énergie = corps froid : T doit donc être petite. D'où le 1/T.",
                  lire=2.8)
        self.dire("Et $k_B$ fixe l'unité : le kelvin. Les deux propriétés attendues sont vraies par construction.", lire=1.8)
        verif = VGroup(
            tx("Est-ce bien la température du thermomètre ?", 22, WHITE, bold=True),
            txm("Appliquée à un gaz parfait, la même définition donne $PV = N k_B T$ :", 20, WHITE, w=11.5),
            tx("la loi du thermomètre à gaz, qui sert à définir l'échelle kelvin. C'est la même température.", 20, WHITE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([0, -1.65, 0])
        self.p(FadeIn(verif, lag_ratio=0.2), rt=1.0)
        self.dire("Dernière vérification : appliquée à un gaz parfait, cette définition redonne $PV = Nk_BT$, la loi du thermomètre à gaz. Ce n'est pas une nouvelle température.",
                  lire=3.0)
        self.vider()

    # ---------------- 6 bis. Le lien avec l'entropie de Clausius ----------------
    def clausius(self):
        solide = RoundedRectangle(width=3.2, height=1.9, corner_radius=0.15, stroke_color=SOFT, stroke_width=2,
                                  fill_color=VIDE, fill_opacity=0.6).move_to([-4.0, 0.9, 0])
        cases = VGroup(*[Square(side_length=0.16, stroke_width=0, fill_color=couleur_n((k * 7) % 5 // 2), fill_opacity=1)
                         .move_to([-5.35 + (k % 16) * 0.18, 1.6 - (k // 16) * 0.18, 0]) for k in range(16 * 8)])
        lt = mx(r"T", TT, 34).next_to(solide, UP, buff=0.12)
        self.p(FadeIn(solide), FadeIn(cases), FadeIn(lt), rt=0.8)
        self.dire("Il reste à relier $S = k_B\\ln\\Omega$ à l'entropie de la thermodynamique, celle de Clausius : dS = Q/T.", lire=2.0)
        qd = Dot([-6.3, -0.8, 0], radius=0.14, color=EN)
        lq = mx(r"Q = \hbar\omega", EN, 32).next_to(qd, DOWN, buff=0.12)
        self.p(FadeIn(qd), FadeIn(lq), rt=0.5)
        self.p(qd.animate(path_arc=-1.0).move_to(cases[60].get_center()), FadeOut(lq), rt=1.0)
        self.p(Flash(cases[60].get_center(), color=ABSO, line_length=0.15, flash_radius=0.2), rt=0.5)
        self.dire("Donnons un quantum au solide, à la température T (il est assez grand pour que T ne change pas).", lire=1.8)
        l1 = mx(r"\Omega\ \longrightarrow\ \Omega\times e^{\hbar\omega/k_BT}", WHITE, 40)
        l2 = mx(r"\Delta S = k_B\ln\!\left(e^{\hbar\omega/k_BT}\right) = \dfrac{\hbar\omega}{T}", WHITE, 40)
        l3 = mx(r"\Delta S = \dfrac{Q}{T}", OM, 56)
        g = VGroup(l1, l2, l3).arrange(DOWN, buff=0.45).move_to([2.6, 0.7, 0])
        self.p(FadeIn(l1), rt=0.6)
        self.dire("Par définition de T, son nombre de micro-états est multiplié par le facteur $e^{\\hbar\\omega/k_BT}$.", lire=1.8)
        self.p(TransformFromCopy(l1, l2), rt=0.8)
        self.dire("Son entropie augmente donc de $k_B$ fois le logarithme de ce facteur : ħω/T.", lire=1.6)
        self.p(TransformFromCopy(l2, l3), rt=0.8)
        b = self.encadre(l3)
        self.briller(b, c=OM, force=0.8)
        self.dire("Or ħω est la chaleur Q reçue : ΔS = Q/T. C'est exactement l'entropie de Clausius. $S = k_B\\ln\\Omega$ n'est pas une autre entropie : c'est la même, enfin expliquée.",
                  lire=3.2)
        self.vider()

    # ---------------- 7. Les calculs : du dénombrement à E(T) ----------------
    def calculs(self):
        self.dire("Passons aux calculs pour un solide de N oscillateurs et q quanta, avec N et q très grands.", lire=1.4)
        # Stirling : l'aire sous ln x
        rp = repere((0, 12.5, 2), (0, 2.8, 1), 6.0, 2.6, [-2.6, 0.6, 0], r"x", r"\ln x",
                    xnums=[2, 4, 6, 8, 10, 12], ynums=[1, 2], xticks=list(range(1, 13)), yticks=[1, 2])
        ax = rp[0]
        bars = VGroup(*[Rectangle(width=ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0], height=max(0.001, ax.c2p(0, math.log(k))[1] - ax.c2p(0, 0)[1]),
                                  stroke_color=OM, stroke_width=1.5, fill_color=OM, fill_opacity=0.35)
                        .move_to(ax.c2p(k - 0.5, math.log(k) / 2)) for k in range(2, 13)])
        courbe = ax.plot(lambda x: math.log(x), x_range=[1, 12.5], color=WHITE, stroke_width=3)
        self.p(FadeIn(rp), Create(courbe), rt=1.0)
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), rt=1.4)
        f = VGroup(mx(r"\ln n! = \ln 1+\ln 2+\dots+\ln n", WHITE, 36),
                   mx(r"\approx \int_1^n \ln x\,\mathrm{d}x \approx n\ln n - n", WHITE, 36)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        f.move_to([3.6, 1.2, 0])
        self.p(FadeIn(f[0]), rt=0.6)
        self.dire("ln n! est une somme de logarithmes : l'aire des barres roses. Pour n grand, c'est presque l'aire sous la courbe ln x.", lire=2.2)
        self.p(FadeIn(f[1]), rt=0.6)
        b = self.encadre(f[1], rt=0.5)
        self.dire("C'est la formule de Stirling : ln n! ≈ n ln n − n.", lire=1.4)
        self.vider()
        l1 = mx(r"\ln\Omega = \ln (q+N-1)! - \ln q! - \ln (N-1)!", WHITE, 42)
        l2 = mx(r"\ln\Omega \approx (q+N)\ln(q+N) - q\ln q - N\ln N", WHITE, 42)
        g = VGroup(l1, l2).arrange(DOWN, buff=0.45).move_to([0, 1.3, 0])
        self.p(Write(l1), rt=1.0)
        self.dire("On prend le logarithme de Ω…", lire=0.8)
        self.p(TransformFromCopy(l1, l2), rt=1.0)
        self.encadre(l2)
        self.dire("… et Stirling sur chaque factorielle (les « −n » se compensent, et N − 1 ≈ N).", lire=1.6)
        l3 = mx(r"\dfrac{1}{T} = \dfrac{\partial S}{\partial E} = \dfrac{k_B}{\hbar\omega}\,\dfrac{\partial \ln\Omega}{\partial q} = \dfrac{k_B}{\hbar\omega}\,\ln\dfrac{q+N}{q}",
                TT, 42).move_to([0, -0.85, 0])
        self.p(Write(l3), rt=1.4)
        self.dire("Un quantum vaut ħω, donc ∂/∂E = (1/ħω) ∂/∂q. La dérivée donne ln((q + N)/q).", lire=2.0)
        fac = l3[0][-7:]
        self.p(Indicate(fac, color=ABSO), rt=1.0)
        self.dire("(q + N)/q, c'est exactement le facteur gagné par quantum ajouté (le 5,9 de tout à l'heure) : la pente, c'est son logarithme.",
                  lire=2.4)
        self.vider()
        l4 = mx(r"\dfrac{q+N}{q} = e^{\hbar\omega/k_BT} \;\Longrightarrow\; \dfrac{q}{N} = \dfrac{1}{e^{\hbar\omega/k_BT}-1}", WHITE, 44)
        l5 = mx(r"E = q\,\hbar\omega = \dfrac{N\,\hbar\omega}{e^{\hbar\omega/k_BT}-1}", EN, 54)
        g = VGroup(l4, l5).arrange(DOWN, buff=0.7).move_to([0, 0.9, 0])
        self.p(Write(l4), rt=1.2)
        self.dire("On inverse : le nombre moyen de quanta par oscillateur, à la température T.", lire=1.4)
        self.p(TransformFromCopy(l4, l5), rt=1.0)
        cad = self.encadre(l5)
        gl = self.briller(cad, force=0.8)
        self.dire("L'énergie du solide en fonction de la température. On n'a rien fait d'autre que compter des micro-états.", lire=2.0)
        l6 = row(txm("Si $k_BT \\gg \\hbar\\omega$ :", 24, WHITE), mx(r"E \approx N\,k_B T", TT, 44), buff=0.35)
        l6.next_to(cad, DOWN, buff=0.55)
        self.p(FadeIn(l6, shift=UP * 0.1), rt=0.6)
        self.dire("À haute température, $k_BT$ est l'énergie moyenne d'un oscillateur : la température mesure bien l'agitation, comme le lit un thermomètre.",
                  lire=2.6)
        self.vider()

    # ---------------- 8. Capacité thermique : la confrontation au réel ----------------
    def capacite(self):
        l1 = mx(r"C = \dfrac{\mathrm{d}E}{\mathrm{d}T} = 3R\;\dfrac{x^2\,e^x}{(e^x-1)^2}\qquad x = \dfrac{\theta_E}{T},\ \ \theta_E = \dfrac{\hbar\omega}{k_B}",
                WHITE, 38)
        ajuster(l1, 12.4).move_to([0, 2.15, 0])
        self.p(Write(l1), rt=1.2)
        self.dire("Pour une mole d'atomes (3 oscillateurs par atome), on dérive E par rapport à T : la capacité thermique molaire.", lire=1.8)
        rp = repere((0, 2, 0.5), (0, 1.15, 0.5), 5.4, 2.9, [-2.6, -0.55, 0], r"T/\theta_E", r"C/3R",
                    xnums=[0, 0.5, 1, 1.5, 2], ynums=[0.5, 1], xticks=[0.25 * k for k in range(9)], yticks=[0.5, 1])
        ax = rp[0]

        def CE(u):
            if u < 0.02:
                return 0.0
            x = 1 / u
            return x * x * math.exp(x) / (math.exp(x) - 1) ** 2
        courbe = ax.plot(CE, x_range=[0.02, 2], color=EN, stroke_width=3.5)
        lim = DashedLine(ax.c2p(0, 1), ax.c2p(2, 1), color=SOFT, stroke_width=1.5, dash_length=0.07)
        l3R = mx("3R", SOFT, 28).next_to(ax.c2p(2, 1), RIGHT, buff=0.12)
        self.p(FadeIn(rp), Create(courbe), Create(lim), FadeIn(l3R), rt=1.4)
        an = VGroup(mx(r"3R = 3\times 8{,}314\ \mathrm{J\cdot K^{-1}\cdot mol^{-1}}", WHITE, 32),
                    row(mx(r"3R =", WHITE, 32), mx(r"24{,}9\ \mathrm{J\cdot K^{-1}\cdot mol^{-1}}", RES, 32), buff=0.15))
        an.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([3.4, 0.8, 0])
        self.p(FadeIn(an[0]), rt=0.5)
        self.p(FadeIn(an[1]), rt=0.5)
        self.dire("À haute température, C tend vers 3R = 24,9 J·K⁻¹·mol⁻¹ : la loi de Dulong et Petit. Le cuivre à 25 °C : 24,4. Bien vu.",
                  lire=2.6)
        u = 298 / 1320
        pt = Dot(ax.c2p(u, 6.115 / 24.94), radius=0.09, color=ABSO)
        lpt = tx("diamant à 25 °C (6,1)", 18, ABSO).next_to(pt, DR, buff=0.1)
        self.p(FadeIn(pt, scale=0.5), FadeIn(lpt), rt=0.6)
        self.dire("Mais le diamant, à 25 °C, n'a que 6,1 J·K⁻¹·mol⁻¹. Ses liaisons sont très raides : ħω est grand, $\\theta_E \\approx 1\\,320$ K.", lire=2.4)
        exp_ = VGroup(txm("À 25 °C, $k_BT$ est bien plus petit que $\\hbar\\omega$ :", 20, WHITE), tx("presque aucun oscillateur ne reçoit un quantum.", 20, WHITE), tx("Ils sont « gelés » : C s'effondre.", 20, WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        exp_.move_to([3.5, -1.1, 0])
        self.p(FadeIn(exp_), rt=0.6)
        self.dire("Le modèle tombe juste, là où la physique classique prévoyait 3R pour tous les solides. C'est le succès d'Einstein en 1907.",
                  lire=2.4)
        self.dire("(À très basse température, il descend un peu trop vite : le modèle de Debye l'améliorera.)", lire=1.6)
        self.vider()

    # ---------------- 9. Retour au phénomène ----------------
    def retour(self):
        bA = Rectangle(width=2.6, height=1.8, stroke_color=WHITE, stroke_width=2, fill_color=CHAUD_B, fill_opacity=0.85).move_to([-1.3, 0.9, 0])
        bB = Rectangle(width=2.6, height=1.8, stroke_color=WHITE, stroke_width=2, fill_color=FROID_B, fill_opacity=0.85).move_to([1.3, 0.9, 0])
        self.p(FadeIn(bA), FadeIn(bB), rt=0.6)
        mil = interpolate_color(ManimColor(CHAUD_B), ManimColor(FROID_B), 0.5)
        self.p(bA.animate.set_fill(mil), bB.animate.set_fill(mil), rt=2.0)
        l = VGroup(
            row(tx("Un bloc de cuivre :", 22, WHITE), mx(r"N\sim 10^{23}", WHITE, 34), tx("oscillateurs.", 22, WHITE), buff=0.15),
            row(tx("Fluctuations relatives :", 22, WHITE), mx(r"\sim 1/\sqrt{N}\sim 10^{-12}", OM, 34), buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, -1.0, 0])
        self.p(FadeIn(l[0]), rt=0.5)
        self.p(FadeIn(l[1]), rt=0.5)
        self.dire("Nos deux blocs, à nouveau. Avec 10²³ oscillateurs, le pic est si fin que les fluctuations sont invisibles : la température est nette.",
                  lire=2.6)
        self.dire("La chaleur va du chaud au froid, et ne revient jamais : non parce qu'un chaos l'interdit, mais parce que l'équilibre a infiniment plus de micro-états.",
                  lire=2.8)
        self.vider()

    # ---------------- 10. À retenir ----------------
    def retenir(self):
        self.dire("À retenir.", lire=0.6)
        lignes = [
            (r"\text{Postulat}", "système isolé : micro-états accessibles équiprobables", OM),
            (r"\Omega(N,q) = \binom{q+N-1}{q}", "on compte les micro-états (billes et barres)", OM),
            (r"\text{Variable d'état : } E", "conservée ; à E fixée, presque tous les micro-états se ressemblent", WHITE),
            (r"S = k_B\ln\Omega", "additive, maximale à l'équilibre ; $\\Delta S = Q/T$ (Clausius)", OM),
            (r"1/T = \partial S/\partial E", "facteur gagné par quantum ; égale à l'équilibre ; énergie du chaud au froid", TT),
            (r"E = \dfrac{N\hbar\omega}{e^{\hbar\omega/k_BT}-1}", "solide d'Einstein : C → 3R à haute T, → 0 à basse T", EN),
        ]
        groupes = []
        for i, (f, t, c) in enumerate(lignes):
            y = 2.2 - 0.82 * i
            gf = mx(f, c, 34)
            ajuster(gf, 4.6, 0.75)
            gf.move_to([-3.6, y, 0])
            gt = (txm(t, 20, WHITE, w=6.6) if "$" in t else tx(t, 20, WHITE, w=6.6)).move_to([3.0, y, 0]).align_to([-0.3, 0, 0], LEFT)
            self.p(FadeIn(gf, shift=RIGHT * 0.1), FadeIn(gt), rt=0.6)
            groupes.append(VGroup(gf, gt))
            self.pause(1.2)
        self.dire("Prochaine vidéo : un petit système au contact d'un grand. Le même dénombrement fera apparaître le facteur de Boltzmann.",
                  lire=2.6)
        self.p(*[g.animate.set_opacity(0.25) for k, g in enumerate(groupes) if k not in (3, 4)], rt=0.6)
        self.entourer(VGroup(groupes[3], groupes[4]), buff=0.15)
        self.pause(2.5)
        self.effacer_sous_titre()
        self.pause(1.5)
