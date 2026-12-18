from manim import *
import math
import numpy as np

# =====================================================================
#  PRÉPA – Thermodynamique : la vaporisation de l'eau, du macroscopique au microscopique.
#  Vidéo autonome sous-titrée, sans son, ≈ 4 min 30 (charte 3B1B v2, style-3b1b.md).
#  1. Le phénomène : la température monte puis reste à 100 °C (palier).
#  2. Zoom sur la surface : un modèle animé où chaque molécule porte son énergie (couleur), les chocs la partagent.
#  3. Évaporation : seules les plus rapides de la surface partent ; certaines reviennent ; le liquide se refroidit.
#  4. Chauffage par le fond : l'énergie monte de proche en proche (la surface ne « sait » rien) ; le palier émerge.
#  5. Bulles : P_vap ≥ P_ext + 2γ/r ; P_sat(T) = P_ext donne 100 °C (90 °C à 3 000 m).
#  6. Calculs : Q = m L_v ; ℓ = L_v M / N_A ; ℓ / k_B T ≈ 13 et facteur de Boltzmann.
#  Le modèle est jouet (unités arbitraires, seuil rapproché) : le dire à l'écran.
#  Couleurs d'accent : température (orange), pression (bleu), énergie (rose). Molécules : couleur = énergie.
#  Partie de boite_a_outils_manim.py. Une seule classe Scene.
# =====================================================================

config.background_color = "#111318"

TC = "#FF862F"       # température
PC = "#58C4DD"       # pression
EC = "#FF6F91"       # énergie (L, ℓ, Q)
FROID = "#5B8FD9"    # molécule peu agitée
CHAUD = "#FFB347"    # molécule au seuil
VAP = "#FF7A45"      # molécule partie (vapeur)
ABSO = "#F4D03F"     # jaune : mises en évidence
RES = "#3BE07A"      # résultat
BOX = "#FFD166"      # cadre « Expression littérale »
UNIT = "#C8C8C8"     # unités
SOFT = "#9AA0A6"     # secondaire
LUEUR = "#FFB86B"    # surbrillance du résultat
EAU = "#4FA3E0"      # eau dessinée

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


class ModeleVaporisation:
    """Modèle jouet de l'interface liquide / vapeur (unités arbitraires).
    - Liquide : molécules sur un réseau hexagonal ; chacune porte une énergie d'agitation E.
    - Chocs : à chaque pas, des paires de voisines se partagent au hasard leur énergie totale
      (l'énergie se propage de proche en proche, sa répartition devient exponentielle : facteur de Boltzmann).
    - Départ : une molécule exposée (rien au-dessus d'elle) dont E dépasse le seuil ES quitte le liquide ;
      elle garde E − ES en énergie cinétique (le « ticket de sortie » ES reste dû).
    - Retour : une molécule de vapeur qui redescend sur un trou de surface s'y fixe et rend ES au liquide.
    - Chauffage : la rangée du fond reçoit Q unités d'énergie par seconde et par molécule.
    Pas de temps fixe (1/120 s) : le résultat ne dépend pas de la cadence de la vidéo."""

    def __init__(self, cols=16, rows=7, a=0.5, x0=-6.05, yb=-1.95, ytop=2.3, E0=0.17, ES=1.0, graine=5,
                 paires_par_pas=24, v0=2.2):
        self.rng = np.random.default_rng(graine)
        self.cols, self.rows, self.a, self.h = cols, rows, a, a * math.sqrt(3) / 2
        self.x0, self.yb, self.ytop, self.ES, self.v0 = x0, yb, ytop, ES, v0
        self.xmin = x0 - 0.3
        self.xmax = x0 + (cols - 1) * a + a / 2 + 0.3
        self.K = paires_par_pas
        n = cols * rows
        self.slot_pos = np.array([[self.x0 + c * a + (a / 2 if r % 2 else 0), yb + r * self.h]
                                  for r in range(rows) for c in range(cols)])
        self.occ = np.arange(n)                     # occ[slot] = molécule ou -1
        self.slot = np.arange(n)                    # slot[molécule] = slot ou -1 (vapeur)
        self.E = self.rng.exponential(E0, n)
        self.pos = self.slot_pos.copy()
        self.vel = np.zeros((n, 2))
        self.Q = 0.0
        self.ouvert = True
        self.partis = 0
        self.t, self.reste = 0.0, 0.0
        self.departs, self.retours = 0, 0
        self.evts = []                              # (t, 'depart' | 'retour', molécule)
        # voisins (réseau hexagonal) et cases au-dessus
        self.paires, self.dessus = [], {}
        for r in range(rows):
            for c in range(cols):
                s = r * cols + c
                if c + 1 < cols:
                    self.paires.append((s, s + 1))
                up = []
                if r + 1 < rows:
                    cs = (c, c + 1) if r % 2 else (c - 1, c)
                    for cc in cs:
                        if 0 <= cc < cols:
                            up.append((r + 1) * cols + cc)
                            self.paires.append((s, (r + 1) * cols + cc))
                self.dessus[s] = up
        self.paires = np.array(self.paires)
        self.dessous = {s: [] for s in range(n)}
        for s, ups in self.dessus.items():
            for u in ups:
                self.dessous[u].append(s)

    # ---------------- état ----------------
    def liquide(self):
        return self.slot >= 0

    def vapeur(self):
        return self.slot == -1

    def energie_moyenne(self):
        m = self.liquide()
        return float(self.E[m].mean()) if m.any() else 0.0

    def expose(self, s):
        return all(self.occ[u] < 0 for u in self.dessus[s])

    def accrochable(self, s):
        """Case vide où une molécule peut se fixer : posée sur le liquide (ou au fond)."""
        r = s // self.cols
        return self.occ[s] < 0 and (r == 0 or any(self.occ[d] >= 0 for d in self.dessous[s]))

    def haut_liquide(self, x):
        """Altitude du haut du liquide autour de x."""
        best = self.yb - 0.5
        for s in np.nonzero(np.abs(self.slot_pos[:, 0] - x) < 0.3)[0]:
            if self.occ[s] >= 0:
                best = max(best, self.slot_pos[s, 1])
        return best

    # ---------------- évolution ----------------
    def avancer(self, dt):
        self.reste += dt
        h = 1 / 120
        while self.reste >= h:
            self.reste -= h
            self._pas(h)

    def _pas(self, h):
        self.t += h
        rng = self.rng
        # chocs : partage aléatoire de l'énergie entre voisines
        for k in rng.integers(0, len(self.paires), self.K):
            i, j = self.occ[self.paires[k, 0]], self.occ[self.paires[k, 1]]
            if i >= 0 and j >= 0:
                tot = self.E[i] + self.E[j]
                u = rng.random()
                self.E[i], self.E[j] = u * tot, (1 - u) * tot
        # chauffage par le fond
        if self.Q > 0:
            for s in range(self.cols):
                i = self.occ[s]
                if i >= 0:
                    self.E[i] += self.Q * h
        # départs
        for s in range(len(self.occ)):
            i = self.occ[s]
            if i >= 0 and self.E[i] > self.ES and self.expose(s):
                self.occ[s], self.slot[i] = -1, -1
                ec = self.E[i] - self.ES
                ang = rng.uniform(-0.6, 0.6)
                v = self.v0 * (0.7 + math.sqrt(ec + 0.05))
                self.vel[i] = [v * math.sin(ang), v * math.cos(ang)]
                self.E[i] = ec
                self.departs += 1
                self.evts.append((self.t, "depart", i))
        # vapeur : vol libre, rebonds, retours
        for i in np.nonzero(self.slot == -1)[0]:
            self.pos[i] += self.vel[i] * h
            x, y = self.pos[i]
            if x < self.xmin:
                self.pos[i, 0], self.vel[i, 0] = self.xmin, abs(self.vel[i, 0])
            if x > self.xmax:
                self.pos[i, 0], self.vel[i, 0] = self.xmax, -abs(self.vel[i, 0])
            if y > self.ytop:
                if self.ouvert:                     # récipient ouvert : la vapeur s'en va
                    self.slot[i] = -2
                    self.partis += 1
                    continue
                self.pos[i, 1], self.vel[i, 1] = self.ytop, -abs(self.vel[i, 1])
            if self.vel[i, 1] < 0:
                x, y = self.pos[i]
                cands = [s for s in np.nonzero(np.abs(self.slot_pos[:, 0] - x) < 0.35)[0] if self.accrochable(s)]
                cands = [s for s in cands if y <= self.slot_pos[s, 1] + 0.05]
                if cands:
                    s = max(cands, key=lambda s: self.slot_pos[s, 1])
                    self.occ[s], self.slot[i] = i, s
                    self.E[i] = self.E[i] + self.ES
                    self.vel[i] = 0
                    self.retours += 1
                    self.evts.append((self.t, "retour", i))
                elif y < self.haut_liquide(x) + 0.3:
                    self.vel[i, 1] = abs(self.vel[i, 1])
        # les molécules du liquide restent sur leur case
        m = self.slot >= 0
        self.pos[m] = self.slot_pos[self.slot[m]]


def couleur_E(E, ES):
    """Couleur d'une molécule du liquide selon son énergie (bleu : peu agitée, orange : au seuil)."""
    t = min(1.0, max(0.0, E / ES)) ** 0.8
    return interpolate_color(ManimColor(FROID), ManimColor(CHAUD), t)


def antoine(theta):
    """Pression de vapeur saturante de l'eau (kPa), formule d'Antoine, θ en °C."""
    return 10 ** (8.07131 - 1730.63 / (233.426 + theta)) * 0.133322


# =====================================================================
class Vaporisation(Scene):
    # ---------------- Horloge ----------------
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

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

    # ---------------- Sous-titres ----------------
    def dire(self, s, rt=0.6, lire=None, fs=25):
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

    def eclair(self, m, rt=1.0):
        self.p(Circumscribe(m, color=ABSO, buff=0.1), rt=rt)

    def vol(self, source, cible, rt=0.8):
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

    # ---------------- Calcul rédigé sur une page ----------------
    def page_calcul(self, donnees, E, AN, RR, vols, barres=(), fin="", lire_fin=2.4):
        """Carte de données à gauche ; expression littérale encadrée, application numérique, résultat à droite."""
        lignes = VGroup(*donnees).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        carte_d = carte("Données", lignes)
        carte_d.to_edge(LEFT, buff=0.6).shift(UP * (2.4 - carte_d.get_top()[1]))
        page = VGroup(E, AN, RR).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        x0 = carte_d.get_right()[0] + 0.6
        ajuster(page, config.frame_width / 2 - 0.5 - x0, 2.3 - ZONE_BAS)
        page.shift(UP * (2.1 - page.get_top()[1]))
        page.shift(RIGHT * (x0 - page.get_left()[0]))
        self.p(FadeIn(carte_d[0]), Create(carte_d[1]),
               LaggedStart(*[FadeIn(l, shift=RIGHT * 0.15) for l in lignes], lag_ratio=0.25), rt=1.2)
        self.p(Write(E), rt=1.0)
        self.encadre(E)
        self.tag_an(AN)
        deja = set()
        for src, cib in vols:
            deja.update(id(x) for x in cib.get_family())
        reste = [m for m in AN.get_family() if id(m) not in deja and not m.submobjects]
        self.p(*[FadeIn(m) for m in reste], rt=0.6)
        for src, cib in vols:
            self.vol(src, cib)
        if barres:
            self.p(Create(VGroup(*[barre(b) for b in barres])), rt=0.6)
        self.p(Write(RR), rt=1.0)
        self.briller(RR[2])
        if fin:
            self.dire(fin, lire=lire_fin)

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.sous_titre = None
        self.hdr = tx("Prépa · Thermodynamique · la vaporisation de l'eau", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)
        self.phenomene()
        self.modele()
        self.bulles()
        self.calculs()
        self.retenir()

    # ---------------- 1. Le phénomène : le palier ----------------
    def phenomene(self):
        casserole = VGroup(
            VMobject(stroke_color=WHITE, stroke_width=3).set_points_as_corners(
                [[-5.6, 0.9, 0], [-5.6, -1.6, 0], [-1.6, -1.6, 0], [-1.6, 0.9, 0]]),
            Line([-1.6, 0.7, 0], [-0.55, 0.85, 0], color=WHITE, stroke_width=6))
        eau = Rectangle(width=3.9, height=1.95, stroke_width=0, fill_color=EAU, fill_opacity=0.3).move_to([-3.6, -0.6, 0])
        flammes = VGroup(*[Triangle(color=TC, fill_opacity=0.9, stroke_width=0).scale(0.22).move_to([x, -1.95, 0])
                           for x in (-4.6, -3.6, -2.6)])
        temps = ValueTracker(0)

        def T_de(t):
            return 20 + 80 * (t / 5) ** 0.92 if t < 5 else 100.0
        rp = repere((0, 10, 2), (0, 110, 20), 4.6, 3.2, [3.3, 0.0, 0], r"t\ (\mathrm{min})", r"\theta\ (^\circ\mathrm{C})",
                    xnums=[0, 2, 4, 6, 8], ynums=[0, 20, 40, 60, 80, 100], xticks=range(0, 11, 1),
                    yticks=range(0, 111, 10), fs=22)
        ax = rp[0]
        courbe = always_redraw(lambda: ax.plot(T_de, x_range=[0, max(0.01, temps.get_value())], color=TC, stroke_width=3)
                               if temps.get_value() > 0.02 else VMobject())
        pl = point_lumineux(TC)
        pl.add_updater(lambda m: m.move_to(ax.c2p(temps.get_value(), T_de(temps.get_value()))))
        n = DecimalNumber(20, num_decimal_places=0, font_size=40, color=TC)
        n.add_updater(lambda m: m.set_value(T_de(temps.get_value())))
        lecture = row(mx(r"\theta", TC, 40), mx("=", WHITE, 40), n, mx(r"^\circ\mathrm{C}", UNIT, 40), buff=0.15)
        lecture.move_to([-3.6, 1.7, 0])
        self.p(FadeIn(casserole), FadeIn(eau), FadeIn(flammes, lag_ratio=0.2), rt=1.0)
        self.p(FadeIn(rp), FadeIn(lecture), rt=0.8)
        self.add(courbe)
        self.p(FadeIn(pl), rt=0.3)
        self.dire("On chauffe de l'eau sur le feu et on relève sa température.", lire=0.6)
        self.p(temps.animate.set_value(5), rt=4.0, rate_func=linear)
        # bulles dans la casserole pendant l'ébullition
        bulles = VGroup(*[Circle(radius=0.07, color=WHITE, stroke_width=1.5) for _ in range(9)])
        etat = [[-5.3 + 3.4 * ((k * 0.37) % 1), -1.5 + 1.8 * ((k * 0.61) % 1)] for k in range(9)]

        def monter(g, dt):
            for k, b in enumerate(g):
                etat[k][1] += (0.9 + 0.3 * (k % 3)) * dt
                if etat[k][1] > 0.3:
                    etat[k][1] = -1.5
                b.move_to([etat[k][0], etat[k][1], 0])
        bulles.add_updater(monter)
        self.add(bulles)
        self.p(temps.animate.set_value(10), rt=4.0, rate_func=linear)
        acc = accolade(Line(ax.c2p(5, 100), ax.c2p(10, 100)), r"\text{palier}", UP, WHITE, 32)
        self.p(FadeIn(acc), rt=0.8)
        self.dire("La température monte, puis reste bloquée à 100 °C tant qu'il reste du liquide, alors qu'on chauffe toujours.",
                  lire=2.2)
        self.dire("Où passe l'énergie ? Et comment la surface « sait-elle » que le fond chauffe ? Zoomons sur la surface.",
                  lire=1.6)
        loupe = Square(side_length=0.5, color=ABSO, stroke_width=2).move_to([-3.6, 0.32, 0])
        self.p(Create(loupe), rt=0.7)
        cadre = Rectangle(width=8.35, height=4.65, color=ABSO, stroke_width=2).move_to([-2.175, 0.125, 0])
        autres = [m for m in self.mobjects if m not in (self.hdr, self.sous_titre, loupe)]
        for m in autres:
            m.clear_updaters()
        self.p(ReplacementTransform(loupe, cadre), *[FadeOut(m) for m in autres], rt=1.8)
        self.cadre_zoom = cadre

    # ---------------- 2 à 4. Le modèle microscopique ----------------
    def modele(self):
        mod = ModeleVaporisation(paires_par_pas=6)
        mod.ouvert = False
        mod.marche = False
        self.mod = mod
        N = len(mod.E)
        rng = np.random.default_rng(11)
        ph = rng.uniform(0, 2 * PI, (N, 2))
        dots = VGroup(*[Dot(mod.pos[i].tolist() + [0], radius=0.17) for i in range(N)])
        dots.set_z_index(1)
        serie = []                      # (t, énergie moyenne) pour le graphe
        lissage = []

        def maj(g, dt):
            if mod.marche:
                mod.avancer(dt)
                lissage.append(mod.energie_moyenne())
                del lissage[:-40]
                if not serie or mod.t - serie[-1][0] > 0.25:
                    serie.append((mod.t, sum(lissage) / len(lissage)))
            T = mod.t
            for i, d in enumerate(g):
                s = mod.slot[i]
                if s >= 0:
                    amp = min(0.1, 0.04 * math.sqrt(max(mod.E[i], 0) / 0.15))
                    d.move_to([mod.slot_pos[s, 0] + amp * math.sin(9 * T + ph[i, 0]),
                               mod.slot_pos[s, 1] + amp * math.cos(11 * T + ph[i, 1]), 0])
                    d.set_fill(couleur_E(mod.E[i], mod.ES), opacity=1)
                elif s == -1:
                    d.move_to([mod.pos[i, 0], mod.pos[i, 1], 0])
                    d.set_fill(VAP, opacity=1)
                else:
                    d.set_fill(opacity=max(0.0, d.get_fill_opacity() - 2.5 * dt))
        dots.add_updater(maj)

        x_g, x_d, y_b, y_h = -6.35, 2.0, -2.2, 2.45
        parois = VGroup(Line([x_g, y_h, 0], [x_g, y_b, 0]), Line([x_g, y_b, 0], [x_d, y_b, 0]),
                        Line([x_d, y_b, 0], [x_d, y_h, 0])).set_stroke(SOFT, 3)
        couvercle = Line([x_g - 0.1, y_h, 0], [x_d + 0.1, y_h, 0], color=SOFT, stroke_width=5)
        self.p(FadeOut(self.cadre_zoom), Create(parois), Create(couvercle), FadeIn(dots, lag_ratio=0.01), rt=1.6)
        self.dire("Modèle : chaque bille est une molécule d'eau. Sa couleur indique son énergie d'agitation.", lire=1.6)
        # légende des couleurs
        carres = VGroup(*[Square(0.26, stroke_width=0, fill_opacity=1, fill_color=couleur_E(k / 7, 1)) for k in range(8)])
        carres.arrange(RIGHT, buff=0.04).move_to([4.25, -1.55, 0])
        leg = VGroup(carres, tx("peu agitée", 18, SOFT).next_to(carres, DOWN, buff=0.12).align_to(carres, LEFT),
                     tx("seuil", 18, CHAUD).next_to(carres, DOWN, buff=0.12).align_to(carres, RIGHT),
                     tx("énergie d'une molécule", 20, WHITE).next_to(carres, UP, buff=0.15))
        self.p(FadeIn(leg), rt=0.6)
        mod.marche = True
        self.dire("Elles se bousculent sans cesse : à chaque choc, deux voisines se partagent leur énergie.", lire=2.2)
        self.dire("Pour quitter le liquide, une molécule de surface doit dépasser un seuil d'énergie : c'est son « ticket de sortie ».",
                  lire=2.4)
        # compteurs
        nd = DecimalNumber(0, num_decimal_places=0, font_size=30, color=VAP)
        nr = DecimalNumber(0, num_decimal_places=0, font_size=30, color=FROID)
        nd.add_updater(lambda m: m.set_value(mod.departs))
        nr.add_updater(lambda m: m.set_value(mod.retours))
        cpt = VGroup(row(tx("départs :", 22, WHITE), nd, buff=0.15), row(tx("retours :", 22, WHITE), nr, buff=0.15))
        cpt.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([3.6, -0.45, 0]).align_to(carres, LEFT)
        self.p(FadeIn(cpt), rt=0.5)
        self.dire("Seules les plus rapides de la surface partent. D'autres molécules de vapeur reviennent : les échanges vont dans les deux sens.",
                  lire=3.0)
        # graphe de l'énergie moyenne
        rp = repere((0, 60, 10), (0, 0.5, 0.1), 3.0, 1.9, [4.3, 1.2, 0], r"t\ (\mathrm{s})", r"\bar{E}\ (\mathrm{u.a.})",
                    xnums=[0, 20, 40, 60], ynums=[0, 0.2, 0.4], xticks=range(0, 61, 10),
                    yticks=[0.1, 0.2, 0.3, 0.4, 0.5], fs=20)
        ax = rp[0]

        def tracer():
            pts = [ax.c2p(min(t, 60), min(e, 0.5)) for t, e in serie]
            if len(pts) < 2:
                return VMobject()
            v = VMobject(stroke_color=EC, stroke_width=3)
            v.set_points_as_corners(pts)
            return v
        trace = always_redraw(tracer)
        pl = point_lumineux(EC, r=0.05, halo=0.35)
        pl.add_updater(lambda m: m.move_to(ax.c2p(min(serie[-1][0], 60), min(serie[-1][1], 0.5))) if serie else None)
        self.p(FadeIn(rp), rt=0.6)
        self.add(trace, pl)
        self.dire("Les partantes emportent les plus grosses énergies : l'énergie moyenne du liquide baisse un peu. L'évaporation refroidit.",
                  lire=3.0)
        self.pause(max(0.0, 20.0 - mod.t))
        # on ouvre, on chauffe
        mod.ouvert = True
        self.p(FadeOut(couvercle), rt=0.6)
        self.dire("On ouvre le récipient : la vapeur s'en va. Puis on chauffe par le fond.", lire=1.2)
        chauffe = Rectangle(width=x_d - x_g, height=0.12, stroke_width=0, fill_color=TC, fill_opacity=0.9)
        chauffe.move_to([(x_g + x_d) / 2, y_b - 0.12, 0])
        self.p(FadeIn(chauffe), rt=0.5)
        mod.Q = 0.08
        t_h = mod.t
        e_h = serie[-1][1] if serie else mod.energie_moyenne()
        pente = mod.Q * mod.cols / max(1, mod.liquide().sum())
        self.dire("Regardez les couleurs : l'énergie monte du fond vers la surface, de proche en proche, par les chocs entre voisines.",
                  lire=3.2)
        self.dire("La surface ne « sait » rien du fond : elle reçoit seulement des chocs plus énergiques. (Dans une casserole, la convection accélère ce transport.)",
                  lire=3.0)
        t_fin = 60.0
        e_fin = e_h + pente * (t_fin - t_h)
        if e_fin > 0.5:
            t_fin = t_h + (0.5 - e_h) / pente
            e_fin = 0.5
        sans = DashedLine(ax.c2p(t_h, e_h), ax.c2p(t_fin, e_fin), color=SOFT, stroke_width=2, dash_length=0.08)
        self.p(Create(sans), rt=0.8)
        self.dire("Si aucune molécule ne partait, l'énergie moyenne monterait ainsi, sans s'arrêter (pointillés).", lire=1.6)
        self.dire("Mais plus le liquide est agité, plus les départs sont nombreux : l'énergie apportée repart avec elles.", lire=2.6)
        self.pause(max(0.0, 52.0 - mod.t))
        acc = accolade(Line(ax.c2p(max(t_h + 15, 35), 0.45), ax.c2p(min(mod.t, 60), 0.45)), r"\text{palier}", UP, WHITE, 26)
        self.p(FadeIn(acc), rt=0.6)
        self.dire("L'énergie moyenne se stabilise : c'est le palier, vu à l'échelle des molécules.", lire=1.8)
        self.dire("(Modèle simplifié : ici le seuil vaut quelques fois l'énergie moyenne ; pour l'eau réelle, environ 13 fois, on le calcule plus loin.)",
                  lire=2.6)
        mod.marche = False
        self.vider(rt=0.8)

    # ---------------- 5. Les bulles et la pression de vapeur ----------------
    def bulles(self):
        self.dire("Et l'ébullition ? Des bulles de vapeur naissent au fond, là où le liquide est le plus agité.", lire=1.6)
        cb, rb = np.array([-3.2, -0.2, 0]), 1.3
        fond = VGroup()
        rng = np.random.default_rng(2)
        for r in range(10):
            for c in range(17):
                x = -6.2 + c * 0.42 + (0.21 if r % 2 else 0)
                y = -2.1 + r * 0.38
                if np.linalg.norm(np.array([x, y, 0]) - cb) > rb + 0.12 and x < 0.9:
                    fond.add(Dot([x, y, 0], radius=0.14,
                                 color=couleur_E(rng.exponential(0.3), 1.0)))
        bord = Circle(radius=rb, color=EAU, stroke_width=2.5).move_to(cb)
        vap = VGroup(*[Dot(cb + [0.5 * math.cos(k), 0.5 * math.sin(2 * k), 0], radius=0.14, color=VAP) for k in range(6)])
        vits = [np.array([2.2 * math.cos(1.3 * k + 0.4), 2.2 * math.sin(1.3 * k + 0.4), 0]) for k in range(6)]
        rayon = ValueTracker(rb)

        def rebondir(g, dt):
            R = rayon.get_value() - 0.14
            for k, d in enumerate(g):
                p_ = d.get_center() + vits[k] * dt
                u = p_ - cb
                if np.linalg.norm(u) > R:
                    n_ = u / max(np.linalg.norm(u), 1e-6)
                    vits[k] = vits[k] - 2 * np.dot(vits[k], n_) * n_
                    p_ = cb + n_ * R * 0.98
                d.move_to(p_)
        vap.add_updater(rebondir)
        bord.add_updater(lambda m: m.set_width(2 * max(rayon.get_value(), 0.01)).move_to(cb))
        self.p(FadeIn(fond, lag_ratio=0.005), Create(bord), FadeIn(vap), rt=1.4)
        dirs = [UP, DOWN, LEFT, RIGHT]
        f_in = VGroup(*[Arrow(cb + d * (rb - 0.75), cb + d * (rb - 0.1), buff=0, color=PC, stroke_width=4, tip_length=0.18,
                              max_tip_length_to_length_ratio=0.35) for d in dirs])
        f_out = VGroup(*[Arrow(cb + d * (rb + 0.7), cb + d * (rb + 0.08), buff=0, color=WHITE, stroke_width=4,
                               tip_length=0.18, max_tip_length_to_length_ratio=0.35) for d in dirs])
        self.p(LaggedStart(*[GrowArrow(a) for a in f_in], lag_ratio=0.15), rt=0.8)
        self.dire("À l'intérieur, les molécules de vapeur frappent la paroi de la bulle : c'est la pression de vapeur.", lire=1.6)
        self.p(LaggedStart(*[GrowArrow(a) for a in f_out], lag_ratio=0.15), rt=0.8)
        self.dire("Dehors, le liquide appuie, et la tension superficielle serre la bulle, d'autant plus qu'elle est petite.", lire=1.6)
        cond = mx(r"P_{vap} \geq P_{ext} + \frac{2\gamma}{r}", WHITE, 46).move_to([3.7, 1.3, 0])
        cond[0][0:4].set_color(PC)
        titre_c = tx("La bulle tient si :", 26, WHITE).next_to(cond, UP, buff=0.35)
        self.p(FadeIn(titre_c), Write(cond), rt=1.2)
        acc = accolade(cond[0][-4:], r"\text{tension superficielle}", DOWN, SOFT, 28)
        self.p(FadeIn(acc), rt=0.6)
        ordre = txm(r"Pour $r = 1\ \mu\mathrm{m}$ : $\frac{2\gamma}{r} \approx 1{,}2\times10^{5}\ \mathrm{Pa}$", 22, WHITE, w=5.6)
        ordre.next_to(acc, DOWN, buff=0.35)
        self.p(FadeIn(ordre, shift=UP * 0.1), rt=0.6)
        self.dire("Une bulle minuscule est écrasée : les bulles naissent sur des rayures ou des microbulles d'air (sites de nucléation).",
                  lire=2.6)
        self.dire("Si l'eau au-dessus est plus froide, la vapeur se recondense et la bulle s'écrase : c'est le « chant » de la bouilloire.",
                  lire=1.0)
        self.p(FadeOut(f_in), FadeOut(f_out), rt=0.4)
        self.p(rayon.animate.set_value(0.25), vap.animate.set_opacity(0), rt=2.0)
        self.p(FadeOut(bord), rt=0.3)
        self.pause(1.0)
        self.vider(rt=0.6)

        # pression de vapeur saturante
        rp = repere((0, 110, 10), (0, 120, 20), 6.2, 3.7, [-0.4, 0.1, 0], r"\theta\ (^\circ\mathrm{C})", r"P\ (\mathrm{kPa})",
                    xnums=[0, 20, 40, 60, 80, 100], ynums=[0, 20, 40, 60, 80, 100, 120], xticks=range(0, 111, 10),
                    yticks=range(0, 121, 20), fs=20)
        ax = rp[0]
        th = ValueTracker(20)
        courbe = always_redraw(lambda: ax.plot(antoine, x_range=[10, th.get_value()], color=PC, stroke_width=3))
        pl = point_lumineux(PC)
        pl.add_updater(lambda m: m.move_to(ax.c2p(th.get_value(), antoine(th.get_value()))))
        self.dire("Plus le liquide est chaud, plus la vapeur peut être dense : la pression de vapeur saturante croît très vite.",
                  lire=0.8)
        self.p(FadeIn(rp), rt=0.8)
        self.add(courbe)
        self.p(FadeIn(pl), rt=0.3)
        self.p(th.animate.set_value(80), rt=3.0, rate_func=linear)
        ligne1 = DashedLine(ax.c2p(0, 101.3), ax.c2p(110, 101.3), color=WHITE, stroke_width=2, dash_length=0.1)
        lab1 = mx(r"P_{ext} = 101{,}3\ \mathrm{kPa}", WHITE, 28).next_to(ax.c2p(110, 101.3), RIGHT, buff=0.15)
        lab1.shift(LEFT * (lab1.get_right()[0] - 6.6) * (lab1.get_right()[0] > 6.6))
        self.p(Create(ligne1), FadeIn(lab1), rt=0.8)
        self.dire("Les bulles tiennent quand la pression de vapeur atteint la pression extérieure : c'est l'ébullition.", lire=0.6)
        self.p(th.animate.set_value(100), rt=2.0)
        v100 = DashedLine(ax.c2p(100, 101.3), ax.c2p(100, 0), color=TC, stroke_width=2, dash_length=0.08)
        t100 = mx(r"100\ ^\circ\mathrm{C}", TC, 30).next_to(ax.c2p(100, 10), RIGHT, buff=0.12)
        self.p(Create(v100), FadeIn(t100), rt=0.8)
        self.entourer(t100)
        ligne2 = DashedLine(ax.c2p(0, 70.0), ax.c2p(110, 70.0), color=SOFT, stroke_width=2, dash_length=0.1)
        lab2 = mx(r"3\,000\ \mathrm{m} : 70\ \mathrm{kPa}", SOFT, 28).next_to(ax.c2p(110, 70.0), RIGHT, buff=0.15)
        lab2.shift(LEFT * (lab2.get_right()[0] - 6.6) * (lab2.get_right()[0] > 6.6))
        v90 = DashedLine(ax.c2p(90, 70.0), ax.c2p(90, 0), color=TC, stroke_width=2, dash_length=0.08)
        t90 = mx(r"90\ ^\circ\mathrm{C}", TC, 30).next_to(ax.c2p(90, 10), LEFT, buff=0.12)
        self.p(Create(ligne2), FadeIn(lab2), rt=0.8)
        self.p(th.animate.set_value(90), rt=1.5)
        self.p(Create(v90), FadeIn(t90), rt=0.8)
        self.dire("En altitude, la pression extérieure est plus faible : à 3 000 m, l'eau bout vers 90 °C.", lire=2.4)
        self.vider(rt=0.6)

    # ---------------- 6. Les ordres de grandeur ----------------
    def calculs(self):
        f, fd = 40, 28
        # Q = m L_v
        self.dire("Combien d'énergie faut-il pour vaporiser 250 g d'eau à 100 °C ?", lire=1.2)
        dm = row(mx("m", WHITE, fd), mx("=", WHITE, fd), val(r"0{,}250", r"\mathrm{kg}", WHITE, fd))
        dL = row(mx("L_v", EC, fd), mx("=", WHITE, fd),
                 val(r"2{,}26\times10^{6}", (r"\mathrm{J}", r"\cdot\mathrm{kg^{-1}}"), WHITE, fd))
        E = row(mx("Q", EC, f), mx("=", WHITE, f), mx("m", WHITE, f), mx(r"\times", WHITE, f), mx("L_v", EC, f), buff=0.15)
        am = val(r"0{,}250", r"\mathrm{kg}", WHITE, f)
        aL = val(r"2{,}26\times10^{6}", (r"\mathrm{J}", r"\cdot\mathrm{kg^{-1}}"), EC, f)
        AN = row(mx("Q", EC, f), mx("=", WHITE, f), am, mx(r"\times", WHITE, f), aL, buff=0.15)
        RR = row(mx("Q", EC, f), mx("=", WHITE, f), val(r"5{,}65\times10^{5}", r"\mathrm{J}", RES, f), buff=0.15)
        self.page_calcul([dm, dL], E, AN, RR, [(dm[2], am), (dL[2], aL)], barres=[am[1], aL[1][1]],
                         fin="Chauffer ces 250 g de 20 à 100 °C ne demande que $8{,}4\\times10^{4}$ J : vaporiser coûte près de 7 fois plus.")
        self.vider(rt=0.6)
        # ℓ par molécule
        self.dire("Et pour une seule molécule ? On divise par le nombre de molécules dans un kilogramme.", lire=1.2)
        d1 = row(mx("L_v", EC, fd), mx("=", WHITE, fd),
                 val(r"2{,}26\times10^{6}", (r"\mathrm{J}", r"\cdot\mathrm{kg^{-1}}"), WHITE, fd))
        d2 = row(mx("M", WHITE, fd), mx("=", WHITE, fd),
                 val(r"18{,}0\times10^{-3}", (r"\mathrm{kg}", r"\cdot\mathrm{mol^{-1}}"), WHITE, fd))
        d3 = row(mx("N_A", WHITE, fd), mx("=", WHITE, fd), val(r"6{,}02\times10^{23}", r"\mathrm{mol^{-1}}", WHITE, fd))
        E = row(mx(r"\ell", EC, f), mx("=", WHITE, f),
                frac(row(mx("L_v", EC, f), mx(r"\times", WHITE, f), mx("M", WHITE, f), buff=0.12), mx("N_A", WHITE, f)), buff=0.15)
        a1 = val(r"2{,}26\times10^{6}", (r"\mathrm{J}", r"\cdot\mathrm{kg^{-1}}"), EC, f)
        a2 = val(r"18{,}0\times10^{-3}", (r"\mathrm{kg}", r"\cdot\mathrm{mol^{-1}}"), WHITE, f)
        a3 = val(r"6{,}02\times10^{23}", r"\mathrm{mol^{-1}}", WHITE, f)
        AN = row(mx(r"\ell", EC, f), mx("=", WHITE, f), frac(row(a1, mx(r"\times", WHITE, f), a2, buff=0.12), a3), buff=0.15)
        RR = row(mx(r"\ell", EC, f), mx("=", WHITE, f), val(r"6{,}76\times10^{-20}", r"\mathrm{J}", RES, f), buff=0.15)
        self.page_calcul([d1, d2, d3], E, AN, RR, [(d1[2], a1), (d2[2], a2), (d3[2], a3)],
                         barres=[a1[1][1], a2[1][0], a2[1][1], a3[1]],
                         fin="C'est le « ticket de sortie » d'une molécule d'eau.", lire_fin=1.6)
        self.vider(rt=0.6)
        # comparaison à l'agitation thermique
        self.dire("Comparons-le à l'énergie d'agitation typique, $k_B T$, à 100 °C.", lire=1.0)
        e1 = row(mx(r"\ell", EC, fd), mx("=", WHITE, fd), val(r"6{,}76\times10^{-20}", r"\mathrm{J}", WHITE, fd))
        e2 = row(mx("k_B", WHITE, fd), mx("=", WHITE, fd),
                 val(r"1{,}38\times10^{-23}", (r"\mathrm{J}", r"\cdot\mathrm{K^{-1}}"), WHITE, fd))
        e3 = row(mx("T", TC, fd), mx("=", WHITE, fd), val("373", r"\mathrm{K}", WHITE, fd))
        E = row(mx("x", WHITE, f), mx("=", WHITE, f),
                frac(mx(r"\ell", EC, f), row(mx("k_B", WHITE, f), mx(r"\times", WHITE, f), mx("T", TC, f), buff=0.12)), buff=0.15)
        b1 = val(r"6{,}76\times10^{-20}", r"\mathrm{J}", EC, f)
        b2 = val(r"1{,}38\times10^{-23}", (r"\mathrm{J}", r"\cdot\mathrm{K^{-1}}"), WHITE, f)
        b3 = val("373", r"\mathrm{K}", TC, f)
        AN = row(mx("x", WHITE, f), mx("=", WHITE, f), frac(b1, row(b2, mx(r"\times", WHITE, f), b3, buff=0.12)), buff=0.15)
        RR = row(mx("x", WHITE, f), mx("=", WHITE, f), mx(r"13{,}1", RES, f), buff=0.15)
        self.page_calcul([e1, e2, e3], E, AN, RR, [(e1[2], b1), (e2[2], b2), (e3[2], b3)],
                         barres=[b1[1], b2[1][0], b2[1][1], b3[1]],
                         fin="Le seuil vaut 13 fois l'agitation typique. Facteur de Boltzmann : $e^{-13{,}1} \\approx 2\\times10^{-6}$ : seules quelques molécules sur un million peuvent partir à un instant donné.",
                         lire_fin=3.6)
        self.vider(rt=0.6)

    # ---------------- 7. À retenir ----------------
    def retenir(self):
        self.dire("À retenir : chaque fait macroscopique a sa raison microscopique.", lire=0.8)
        tm = tx("Échelle macroscopique", 28, WHITE).move_to([-3.4, 2.5, 0])
        tu = tx("Échelle microscopique", 28, WHITE).move_to([3.4, 2.5, 0])
        hl = Line([-6.3, 2.1, 0], [6.3, 2.1, 0], color=SOFT, stroke_width=2)
        vl = Line([0, 2.85, 0], [0, -2.35, 0], color=SOFT, stroke_width=2)
        self.p(Create(hl), Create(vl), FadeIn(tm, lag_ratio=0.1), FadeIn(tu, lag_ratio=0.1), rt=1.0)
        lignes = [
            (r"Évaporation, même à 20 °C", r"les plus rapides de la surface dépassent le seuil"),
            (r"Palier à 100 °C", r"l'énergie apportée repart avec les molécules qui s'échappent"),
            (r"Ébullition", r"des bulles tiennent quand $P_{sat}(T) = P_{ext}$"),
            (r"$L_v = 2{,}26\times10^{6}\ \mathrm{J\cdot kg^{-1}}$", r"$\ell \approx 13\,k_B T$ par molécule"),
        ]
        groupes = []
        for i, (a, b) in enumerate(lignes):
            y = 1.55 - 1.05 * i
            ga = (txm(a, 24, TC if i == 1 else WHITE, w=5.4) if "$" in a else tx(a, 24, TC if i == 1 else WHITE, w=5.4))
            ga.move_to([-3.4, y, 0])
            gb = txm(b, 21, WHITE, w=5.8) if "$" in b else tx(b, 21, WHITE, w=5.8)
            gb.move_to([3.35, y, 0])
            self.p(FadeIn(ga, shift=RIGHT * 0.15), rt=0.6)
            self.p(FadeIn(gb, lag_ratio=0.05), rt=0.8)
            groupes.append(VGroup(ga, gb))
            self.pause(1.4)
        self.dire("La surface ne sait rien du fond : elle reçoit des chocs. Le palier et l'ébullition émergent de milliards de chocs.",
                  lire=2.6)
        self.p(*[g.animate.set_opacity(0.2) for k, g in enumerate(groupes) if k != 1], rt=0.6)
        self.entourer(groupes[1], buff=0.15)
        self.pause(3.0)
        self.effacer_sous_titre()
        self.pause(1.5)
