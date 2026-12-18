from manim import *
import math
import numpy as np

# =====================================================================
#  PRÉPA – Thermodynamique : la vaporisation de l'eau, du macroscopique au microscopique.
#  Vidéo autonome sous-titrée, sans son, ≈ 8 min (charte 3B1B v2, style-3b1b.md). Version 3 : l'intuition, sans calculs.
#  1. Le phénomène : la température monte puis reste à 100 °C ; zoom continu dans l'eau jusqu'aux molécules.
#  2. Deux sortes d'énergie : l'agitation (deux molécules qui se la partagent à chaque choc) et la liaison
#     (liaisons hydrogène entre molécules, pas les liaisons O–H) ; le puits d'énergie : on en sort si l'agitation
#     dépasse sa profondeur ; en retombant, on rend cette énergie (la condensation réchauffe).
#  3. 60 molécules : comment le programme calcule T (moyenne des agitations) et P (somme des poussées 2 m v_y
#     sur le couvercle, divisée par L Δt) ; départs, liaisons qui cassent, froid de l'évaporation, chauffage ; tout fluctue.
#  4. Zoom arrière : 560 molécules, mêmes règles : équilibre (départs = retours), pression de vapeur saturante,
#     retour au même niveau si on retire ou ajoute de la vapeur ; plus chaud → vapeur plus dense.
#  5. Le programme mesure P_sat(T) avec 60, 240 et 1 900 molécules : la loi apparaît, même allure que l'eau réelle.
#  6. Ébullition : bulles quand P_sat(T) = P_ext ; palier, même en chauffant deux fois plus ; agitation / liaison ; U.
#  Modèle jouet (unités arbitraires : énergie de liaison = 100) : le dire à l'écran.
#  Couleurs d'accent : agitation et température (orange), pression (bleu), liaison (rose). Molécules : couleur = agitation.
#  Affichage fluide : couleurs et positions lissées, 30 images/s au moins, zooms continus (objet Vue).
#  Partie de boite_a_outils_manim.py. Une seule classe Scene.
# =====================================================================

config.background_color = "#111318"
if config.frame_rate < 30:
    config.frame_rate = 30

TC = "#FF862F"       # agitation, température
PC = "#58C4DD"       # pression
EC = "#FF6F91"       # liaison
FROID = "#5B8FD9"    # molécule peu agitée
CHAUD = "#FFB347"    # molécule très agitée
VAP = "#FF7A45"      # molécule partie (vapeur)
ABSO = "#F4D03F"     # jaune : mises en évidence
RES = "#3BE07A"      # résultat
UNIT = "#C8C8C8"     # unités
SOFT = "#9AA0A6"     # secondaire
LUEUR = "#FFB86B"    # surbrillance
EAU = "#4FA3E0"      # eau dessinée
OXY = "#E0605A"      # atome d'oxygène

MURS = (-6.3, 1.95, -2.2, 2.45)
CENTRE = np.array([(MURS[0] + MURS[1]) / 2, (MURS[2] + MURS[3]) / 2])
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


class Nombre(DecimalNumber):
    """Nombre décimal affiché avec une virgule."""
    def _get_num_string(self, number):
        return super()._get_num_string(number).replace(".", ",")


def rgb(c):
    return np.array(ManimColor(c).to_rgb())


class Vue:
    """Passage des coordonnées du modèle à l'écran : écran = A + k (modèle − C). Sert aux zooms continus."""
    def __init__(self, C, A=None, k=1.0):
        self.C = np.array(C[:2], float)
        self.A = self.C.copy() if A is None else np.array(A[:2], float)
        self.k = k

    def ecran(self, x, y):
        return self.A[0] + self.k * (x - self.C[0]), self.A[1] + self.k * (y - self.C[1])


class ModeleEau:
    """Modèle jouet de l'eau à l'échelle des molécules (unités arbitraires, seuil de sortie ES = 1).
    Liquide : molécules sur un réseau hexagonal, chacune avec son énergie d'agitation E.
    Chocs : des paires de voisines (couplages disjoints : l'énergie totale est conservée) se partagent
            au hasard leur énergie ; la répartition devient exponentielle (facteur de Boltzmann).
    Départ par la surface : molécule exposée avec E > ES ; elle garde E − ES en énergie cinétique.
    Retour : une molécule de vapeur qui redescend sur une case libre de la surface s'y fixe et rend ES.
    Ébullition (si T_eb est défini) : une molécule intérieure avec E > ES, entourée de voisines dont l'agitation
            moyenne atteint T_eb, forme une bulle et quitte le liquide (P_sat(T_eb) = P_ext).
    Récipient fermé : les chocs de la vapeur sur le couvercle donnent la pression ; ouvert : la vapeur s'en va.
    Chauffage : puissance Q sur la rangée du fond, ou thermostat (fond tiré à la température bain).
    Pas de temps fixe (1/120 s) : le résultat ne dépend pas de la cadence de la vidéo."""

    def __init__(self, cols=10, rows=5, a=0.8, x0=-6.0, yb=-1.9, ytop=2.3, E0=0.2, ES=1.0, graine=1,
                 frac=0.5, v0=2.2, marge=0.32, vides=2, tours=1, reserve=0):
        liq_rows = rows
        rows = rows + vides
        self.rng = np.random.default_rng(graine)
        self.cols, self.rows, self.a = cols, rows, a
        self.hy = a * math.sqrt(3) / 2
        self.x0, self.yb, self.ytop, self.ES, self.v0, self.frac = x0, yb, ytop, ES, v0, frac
        self.tours = tours
        S = cols * rows
        r_, c_ = np.divmod(np.arange(S), cols)
        self.row = r_
        self.slot_pos = np.column_stack([x0 + c_ * a + (r_ % 2) * a / 2, yb + r_ * self.hy])
        self.xmin = x0 - 0.2 * a
        self.xmax = x0 + (cols - 1) * a + 0.7 * a

        def idx(r, c):
            return r * cols + c if 0 <= r < rows and 0 <= c < cols else -1
        up = -np.ones((S, 2), int)
        down = -np.ones((S, 2), int)
        nb = -np.ones((S, 6), int)
        couplages = [[] for _ in range(6)]
        for s in range(S):
            r, c = divmod(s, cols)
            ua, ub = ((r + 1, c), (r + 1, c + 1)) if r % 2 else ((r + 1, c - 1), (r + 1, c))
            da, db = ((r - 1, c), (r - 1, c + 1)) if r % 2 else ((r - 1, c - 1), (r - 1, c))
            up[s] = [idx(*ua), idx(*ub)]
            down[s] = [idx(*da), idx(*db)]
            nb[s] = [idx(r, c - 1), idx(r, c + 1), up[s][0], up[s][1], down[s][0], down[s][1]]
            if c + 1 < cols:
                couplages[c % 2].append((s, s + 1))
            for k, u in enumerate(up[s]):
                if u >= 0:
                    couplages[2 + 2 * k + r % 2].append((s, u))
        self.up, self.down, self.nb = up, down, nb
        self.couplages = [np.array(c) for c in couplages if c]
        self.occ = np.where(r_ < liq_rows, np.arange(S), -1)
        Nm = S + reserve
        self.slot = np.concatenate([np.where(r_ < liq_rows, np.arange(S), -2), -2 * np.ones(reserve, int)])
        self.E = self.rng.exponential(E0, Nm)
        self.Ek = np.zeros(Nm)                      # énergie cinétique de la vapeur
        self.pos = np.vstack([self.slot_pos, np.zeros((reserve, 2))])
        self.vel = np.zeros((Nm, 2))
        self.bulle = np.zeros(Nm, bool)
        self.t_dep, self.t_ret = [], []
        self.couvercle = True
        self.p_sortie = 1.0                         # récipient ouvert : probabilité qu'une molécule de vapeur s'en aille
        self.Q = 0.0
        self.bain = None
        self.bain_global = False
        self.force_bain = 0.02
        self.T_eb = None
        self.convection = 0.0
        self.Tlisse = E0
        self.t, self.reste = 0.0, 0.0
        self.departs = self.retours = self.bulles = 0
        self.chocs = []                             # (t, impulsion) sur le couvercle
        self.W = 0.0                                # énergie apportée par le fond
        self.paye = 0.0                             # énergie de liaison payée (départs − retours)
        self.marche = True
        self.dernier_depart = None

    # ---------------- grandeurs ----------------
    def liquide(self):
        return self.slot >= 0

    def vapeur(self):
        return self.slot == -1

    def T(self):
        m = self.liquide()
        return float(self.E[m].mean()) if m.any() else 0.0

    def pression(self, fenetre=4.0):
        if not self.chocs:
            return 0.0
        t0 = self.t - fenetre
        while self.chocs and self.chocs[0][0] < t0 - 3:
            self.chocs.pop(0)
        return sum(c[1] for c in self.chocs if c[0] >= t0) / (fenetre * (self.xmax - self.xmin))

    def debit(self, liste, fenetre=3.0):
        """Nombre d'événements par seconde sur les dernières secondes."""
        return sum(1 for t in liste if t >= self.t - fenetre) / fenetre

    def aspirer(self):
        """On retire toute la vapeur."""
        self.slot[self.slot == -1] = -2

    def injecter(self, n, T):
        """On ajoute n molécules de vapeur (prises dans la réserve), agitées à la température T."""
        libres = np.nonzero(self.slot == -2)[0][:n]
        occupe = self.occ >= 0
        y0 = self.slot_pos[occupe, 1].max() + self.a
        for i in libres:
            self.slot[i] = -1
            self.bulle[i] = False
            self.Ek[i] = self.rng.exponential(T)
            v = self.v0 * math.sqrt(self.Ek[i] + 0.02) / math.sqrt(0.2)
            ang = self.rng.uniform(0, 2 * math.pi)
            self.vel[i] = [v * math.cos(ang), v * math.sin(ang)]
            self.pos[i] = [self.rng.uniform(self.xmin, self.xmax), self.rng.uniform(y0, self.ytop)]

    def billets(self):
        """Énergie de liaison : dépensée pour arracher des molécules, moins celle rendue par les retours."""
        return self.paye

    # ---------------- évolution ----------------
    def avancer(self, dt):
        if not self.marche:
            return
        self.reste += dt
        h = 1 / 120
        while self.reste >= h:
            self.reste -= h
            self._pas(h)

    def _partir(self, i, s, bulle, seuil=None):
        seuil = self.ES if seuil is None else seuil
        self.occ[s], self.slot[i] = -1, -1
        self.paye += seuil
        ek = self.E[i] - seuil
        self.Ek[i] = ek
        v = self.v0 * math.sqrt(ek + 0.02) / math.sqrt(0.2)
        ang = self.rng.uniform(-0.7, 0.7)
        self.vel[i] = [v * math.sin(ang), v * math.cos(ang)]
        self.pos[i] = self.slot_pos[s]
        self.bulle[i] = bulle
        if bulle:
            self.vel[i] = [0.3 * math.sin(ang), 3.5]
            self.bulles += 1
        else:
            self.departs += 1
            self.t_dep.append(self.t)
            self.dernier_depart = i

    def _pas(self, h):
        self.t += h
        rng, E, occ = self.rng, self.E, self.occ
        # chocs dans le liquide : partage aléatoire entre voisines (couplage tiré au hasard)
        for _ in range(self.tours):
            m = self.couplages[rng.integers(len(self.couplages))]
            i, j = occ[m[:, 0]], occ[m[:, 1]]
            ok = (i >= 0) & (j >= 0) & (rng.random(len(m)) < self.frac)
            i, j = i[ok], j[ok]
            tot = E[i] + E[j]
            u = rng.random(len(i))
            E[i], E[j] = u * tot, (1 - u) * tot
        # convection : des paquets de liquide se déplacent, des molécules lointaines échangent leur place
        if self.convection > 0:
            liq = occ[occ >= 0]
            n = int(self.convection * len(liq) * h * 120)
            if n:
                a_ = rng.choice(liq, n)
                b_ = rng.choice(liq, n)
                E[a_], E[b_] = E[b_].copy(), E[a_].copy()
        # fond : chauffage ou thermostat
        fond = occ[: self.cols]
        fond = fond[fond >= 0]
        if self.Q > 0:
            E[fond] += self.Q * h
            self.W += self.Q * h * len(fond)
        if self.bain is not None:
            pool = occ[occ >= 0] if self.bain_global else fond
            tir = pool[rng.random(len(pool)) < (self.force_bain if self.bain_global else 0.25)]
            neuf = rng.exponential(self.bain, len(tir))
            self.W += float((neuf - E[tir]).sum())
            E[tir] = neuf
        # départs par la surface
        occupe = occ >= 0
        up_occ = np.where(self.up >= 0, occupe[np.maximum(self.up, 0)], False)
        expose = occupe & ~up_occ.any(axis=1)
        for s in np.nonzero(expose)[0]:
            if E[occ[s]] > self.ES:
                self._partir(occ[s], s, False)
        # le liquide se tasse : une molécule descend dans un trou soutenu situé juste sous elle
        occupe = occ >= 0
        dn_occ = np.where(self.down >= 0, occupe[np.maximum(self.down, 0)], False)
        trous = np.nonzero(~occupe & ((self.row == 0) | dn_occ.any(axis=1)))[0]
        for s in trous:
            ups = [u for u in self.up[s] if u >= 0 and occ[u] >= 0]
            if ups:
                u = ups[rng.integers(len(ups))]
                i_ = occ[u]
                occ[s], occ[u], self.slot[i_] = i_, -1, s
        # ébullition : quand le liquide (brassé par la convection) atteint T_eb, des bulles naissent sur le fond
        self.Tlisse += (self.T() - self.Tlisse) * min(1.0, h / 0.5)
        if self.T_eb is not None and self.Tlisse >= self.T_eb:
            occupe = occ >= 0
            up_occ = np.where(self.up >= 0, occupe[np.maximum(self.up, 0)], False)
            cand = occupe & (self.row <= 4) & up_occ.any(axis=1)
            for s in np.nonzero(cand)[0]:
                i_ = occ[s]
                if E[i_] > self.ES:
                    self._partir(i_, s, True)
        # vapeur
        vap = np.nonzero(self.slot == -1)[0]
        if len(vap):
            self.pos[vap] += self.vel[vap] * h
            x = self.pos[vap, 0]
            g = x < self.xmin
            self.pos[vap[g], 0] = self.xmin
            self.vel[vap[g], 0] = np.abs(self.vel[vap[g], 0])
            g = x > self.xmax
            self.pos[vap[g], 0] = self.xmax
            self.vel[vap[g], 0] = -np.abs(self.vel[vap[g], 0])
            haut = self.pos[vap, 1] > self.ytop
            for k in np.nonzero(haut)[0]:
                i_ = vap[k]
                if self.couvercle or rng.random() > self.p_sortie:
                    self.pos[i_, 1] = self.ytop
                    if self.couvercle:
                        self.chocs.append((self.t, 2 * abs(self.vel[i_, 1]), self.pos[i_, 0]))
                    self.vel[i_, 1] = -abs(self.vel[i_, 1])
                    self.bulle[i_] = False
                else:
                    self.slot[i_] = -2
            occupe = occ >= 0
            dn_occ = np.where(self.down >= 0, occupe[np.maximum(self.down, 0)], False)
            accro = ~occupe & ((self.row == 0) | dn_occ.any(axis=1))
            ymax_liq = self.slot_pos[occupe, 1].max() if occupe.any() else self.yb
            for i_ in vap:
                if self.slot[i_] != -1:
                    continue
                if self.bulle[i_]:
                    if self.pos[i_, 1] > ymax_liq + 0.3:
                        self.bulle[i_] = False
                        v = self.v0 * math.sqrt(self.Ek[i_] + 0.02) / math.sqrt(0.2)
                        ang = rng.uniform(-0.7, 0.7)
                        self.vel[i_] = [v * math.sin(ang), v * math.cos(ang)]
                    continue
                if self.vel[i_, 1] >= 0 or self.pos[i_, 1] > ymax_liq + self.a:
                    continue
                x, y = self.pos[i_]
                proches = np.nonzero(accro & (np.abs(self.slot_pos[:, 0] - x) < 0.55 * self.a)
                                     & (self.slot_pos[:, 1] + 0.05 >= y))[0]
                if len(proches):
                    s = proches[np.argmax(self.slot_pos[proches, 1])]
                    rendu = self.ES
                    occ[s], self.slot[i_] = i_, s
                    # la molécule garde son agitation ; l'énergie de liaison rendue se répartit dans le liquide
                    E[i_] = self.Ek[i_]
                    liq = occ[occ >= 0]
                    E[liq] += rendu / len(liq)
                    self.paye -= rendu
                    self.vel[i_] = 0
                    self.retours += 1
                    self.t_ret.append(self.t)
                else:
                    col = occupe & (np.abs(self.slot_pos[:, 0] - x) < 0.55 * self.a)
                    hl = self.slot_pos[col, 1].max() if col.any() else ymax_liq
                    if y < hl + 0.5 * self.a:
                        self.vel[i_, 1] = abs(self.vel[i_, 1])
        liq = self.slot >= 0
        self.pos[liq] = self.slot_pos[self.slot[liq]]


def mesure_psat(cols, T, duree=40.0, graine=3, rows=6, vides=3, hauteur=8.0):
    """Expérience du récipient fermé, dans les unités du réseau (distance entre voisines = 1) :
    le liquide est maintenu à T, on attend l'équilibre, puis on mesure les chocs de la vapeur sur le couvercle.
    Rend la pression par case de surface (unités arbitraires) et le nombre moyen de molécules de vapeur par colonne."""
    hy = math.sqrt(3) / 2
    m = ModeleEau(cols=cols, rows=rows, a=1.0, x0=0.0, yb=0.0, ytop=(rows + vides) * hy + hauteur, E0=T,
                  frac=1.0, tours=3, graine=graine, v0=11.0, vides=vides)
    m.bain, m.bain_global, m.convection = T, True, 0.05
    Ps, ns = [], []
    pas = 1.0
    t = 0.0
    while t < duree:
        m.avancer(pas)
        t += pas
        if t > duree / 2:
            Ps.append(m.pression(fenetre=pas))
            ns.append(m.vapeur().sum())
    return float(np.mean(Ps)) * (m.xmax - m.xmin) / cols, float(np.mean(ns)) / cols


def couleur_E(E, ES=1.0):
    """Couleur d'une molécule du liquide selon son énergie (bleu : peu agitée, orange : au seuil)."""
    t = min(1.0, max(0.0, E / ES)) ** 0.7
    return interpolate_color(ManimColor(FROID), ManimColor(CHAUD), t)


def antoine(theta):
    """Pression de vapeur saturante de l'eau réelle (kPa), formule d'Antoine, θ en °C."""
    return 10 ** (8.07131 - 1730.63 / (233.426 + theta)) * 0.133322


T_MES = [0.12, 0.13, 0.14, 0.15, 0.16, 0.17, 0.18, 0.19, 0.20]




def morse(x, D=1.0, a=1.6, x0=1.2):
    """Puits d'énergie d'une molécule retenue par ses voisines (profondeur D = énergie de liaison)."""
    return D * ((1 - math.exp(-a * (x - x0))) ** 2 - 1)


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

    def vider(self, rt=0.8, garder=()):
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
        g = VGroup(fond, t).to_edge(DOWN, buff=0.4).set_z_index(10)
        anims = [FadeIn(g, shift=UP * 0.12)]
        if self.sous_titre is not None:
            anims.append(FadeOut(self.sous_titre, shift=UP * 0.12))
        self.p(*anims, rt=rt)
        self.sous_titre = g
        lire = max(1.6, 0.06 * len(brut)) if lire is None else max(lire, 0.035 * len(brut))
        self.pause(lire)
        return g

    def attendre(self, cond, tmax, pas=0.25):
        d = 0.0
        while d < tmax and not cond():
            self.pause(pas)
            d += pas

    def effacer_sous_titre(self, rt=0.4):
        if self.sous_titre is not None:
            self.p(FadeOut(self.sous_titre), rt=rt)
            self.sous_titre = None

    # ---------------- Gestes 3B1B ----------------
    def entourer(self, m, c=ABSO, rt=0.8, buff=0.12):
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

    def carte_def(self, titre, texte, c, pos, w=3.7):
        t1 = tx(titre, 24, c, bold=True)
        t2 = txm(texte, 20, WHITE, w=w) if "$" in texte else tx(texte, 20, WHITE, w=w)
        g = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        cadre = SurroundingRectangle(g, color=c, buff=0.2, corner_radius=0.12, stroke_width=2)
        cadre.set_fill("#111318", opacity=0.95)
        carte_ = VGroup(cadre, g).move_to(pos).set_z_index(5)
        self.p(FadeIn(carte_, shift=UP * 0.1), rt=0.6)
        return carte_

    def anim_vue(self, vue, A, k):
        """Zoom continu : déplace et agrandit tout ce qui est dessiné dans les coordonnées du modèle."""
        A0, k0 = vue.A.copy(), vue.k
        A = np.array(A[:2], float)

        def f(m, a):
            vue.A = A0 + (A - A0) * a
            vue.k = k0 + (k - k0) * a
        return UpdateFromAlphaFunc(Mobject(), f)

    # =================================================================
    #  Affichage d'un modèle : un seul updater qui fait avancer le modèle et redessine tout (lissé)
    # =================================================================
    def afficher(self, mod, rayon, vue, liaisons=False, eau=True):
        x_g, x_d, y_b, y_h = MURS
        N = len(mod.E)
        rng = np.random.default_rng(11)
        ph = rng.uniform(0, 2 * PI, (N, 2))
        om = rng.uniform(7.0, 12.0, (N, 2))
        U = Dot(radius=1).points.copy()
        dots = VGroup(*[Dot(radius=rayon, stroke_width=0) for _ in range(N)])
        dots.set_z_index(2)
        st = dict(T=mod.T(), P=0.0, vis=1.0, vis_c=1.0, acc=1.0, lop=0.35, lop_c=0.35)
        Ed = mod.E.copy()
        base = mod.pos.copy()
        v = (mod.slot == -1).astype(float)
        op = (mod.slot != -2).astype(float)
        gros = np.ones(N)
        masque = np.ones(N)
        cur = np.zeros((N, 2))
        c_f, c_c, c_v, c_l = rgb(FROID), rgb(CHAUD), rgb(VAP), rgb(EC)
        # objets fixes (parois, couvercle…) : dessinés en coordonnées du modèle, suivent la vue
        parois = VMobject(stroke_color=SOFT, stroke_width=3).set_points_as_corners(
            [[x_g, y_h, 0], [x_g, y_b, 0], [x_d, y_b, 0], [x_d, y_h, 0]])
        couv = Line([x_g - 0.1, y_h, 0], [x_d + 0.1, y_h, 0], color=SOFT, stroke_width=5)
        fixes = []

        def attacher(m):
            fam = [s for s in m.get_family() if len(s.points)]
            fixes.append((fam, [s.points.copy() for s in fam], [s.get_stroke_width() for s in fam]))
            placer_fixes(force=True)

        etat_vue = dict(cle=None)

        def placer_fixes(force=False):
            cle = (vue.A[0], vue.A[1], vue.k)
            if not force and cle == etat_vue["cle"]:
                return
            etat_vue["cle"] = cle
            ks = min(1.0, vue.k ** 0.5)
            for fam, origs, ws in fixes:
                for s, o, w in zip(fam, origs, ws):
                    xs, ys = vue.ecran(o[:, 0], o[:, 1])
                    s.points = np.column_stack([xs, ys, o[:, 2]])
                    s.stroke_width = w * ks
        # éclats des chocs sur le couvercle
        eclats = VGroup(*[Line(ORIGIN, DOWN * 0.22, color=ABSO, stroke_width=3).set_opacity(0) for _ in range(12)])
        eclats.set_z_index(3)
        # liaisons entre voisines
        traits, paires, ends, bop = None, None, None, None
        if liaisons:
            pp = []
            for s in range(mod.cols * mod.rows):
                if s % mod.cols + 1 < mod.cols:
                    pp.append((s, s + 1))
                for u in mod.up[s]:
                    if u >= 0:
                        pp.append((s, u))
            paires = np.array(pp)
            traits = VGroup(*[Line(ORIGIN, RIGHT * 0.1, color=EC, stroke_width=2.4) for _ in pp]).set_z_index(1)
            ends = np.zeros((len(pp), 2, 2))
            bop = np.zeros(len(pp))
        # nappe d'eau sous la surface
        nappe, surf, hcol = None, None, None
        colidx = np.arange(mod.cols * mod.rows) % mod.cols
        xc = mod.x0 + np.arange(mod.cols) * mod.a + mod.a / 4

        def hauteurs():
            oc = mod.occ >= 0
            ys = np.full(mod.cols, mod.yb - 0.5 * mod.hy)
            np.maximum.at(ys, colidx[oc], mod.slot_pos[oc, 1])
            return ys
        if eau:
            nappe = VMobject(stroke_width=0, fill_color=EAU, fill_opacity=0.11).set_z_index(0)
            surf = VMobject(stroke_color=EAU, stroke_width=2, stroke_opacity=0.45).set_z_index(0)
            hcol = hauteurs()

        def maj(g, dt):
            mod.avancer(dt * st["acc"])
            st["T"] += (mod.T() - st["T"]) * min(1.0, dt / 1.0)
            st["P"] = mod.pression(fenetre=3.0)
            st["vis"] += (st["vis_c"] - st["vis"]) * min(1.0, dt / 0.35)
            st["lop"] += (st["lop_c"] - st["lop"]) * min(1.0, dt / 0.35)
            liq = mod.slot >= 0
            vap = mod.slot == -1
            Ed[liq] += (mod.E[liq] - Ed[liq]) * min(1.0, dt / 0.25)
            v[:] += (vap - v) * min(1.0, dt / 0.2)
            op[:] += ((mod.slot != -2) - op) * min(1.0, dt / 0.25)
            base[liq] += (mod.pos[liq] - base[liq]) * min(1.0, dt / 0.08)
            base[~liq] = mod.pos[~liq]
            amp = np.minimum(0.7 * rayon, 0.28 * rayon * np.sqrt(np.maximum(Ed, 0) / 0.15)) * (1 - v)
            T_ = mod.t
            px = base[:, 0] + amp * np.sin(om[:, 0] * T_ + ph[:, 0])
            py = base[:, 1] + amp * np.cos(om[:, 1] * T_ + ph[:, 1])
            sx, sy = vue.ecran(px, py)
            cur[:, 0], cur[:, 1] = sx, sy
            r = rayon * vue.k
            t = np.clip(Ed / mod.ES, 0, 1) ** 0.7
            col = c_f + (c_c - c_f) * t[:, None]
            col = col * (1 - v[:, None]) + c_v * v[:, None]
            al = op * masque * st["vis"]
            for i, d in enumerate(g):
                d.points = U * (r * gros[i]) + np.array([sx[i], sy[i], 0.0])
                d.fill_rgbas = np.array([[col[i, 0], col[i, 1], col[i, 2], al[i]]])
            placer_fixes()
            # éclats
            rec = []
            if mod.couvercle:
                for c in reversed(mod.chocs):
                    if mod.t - c[0] >= 0.35 or len(rec) == len(eclats):
                        break
                    rec.append(c)
            for k, l in enumerate(eclats):
                if k < len(rec):
                    t0, _, x = rec[k]
                    xs, ys = vue.ecran(x, y_h)
                    l.put_start_and_end_on([xs, ys - 0.04 * vue.k, 0], [xs, ys - 0.3 * vue.k, 0])
                    l.set_stroke(opacity=(1 - (mod.t - t0) / 0.35) * st["vis"])
                else:
                    l.set_stroke(opacity=0)
            # liaisons
            if traits is not None:
                i_ = mod.occ[paires[:, 0]]
                j_ = mod.occ[paires[:, 1]]
                ok = (i_ >= 0) & (j_ >= 0)
                bop[:] += (ok - bop) * min(1.0, dt / 0.12)
                ends[ok, 0] = cur[i_[ok]]
                ends[ok, 1] = cur[j_[ok]]
                lw = 2.4 * min(1.0, vue.k ** 0.5)
                for k, l in enumerate(traits):
                    p0, p1 = ends[k, 0], ends[k, 1]
                    dlt = p1 - p0
                    l.points = np.array([[p0[0], p0[1], 0], [p0[0] + dlt[0] / 3, p0[1] + dlt[1] / 3, 0],
                                         [p0[0] + 2 * dlt[0] / 3, p0[1] + 2 * dlt[1] / 3, 0], [p1[0], p1[1], 0]])
                    o = bop[k] * st["lop"] * st["vis"] * (masque[i_[k]] * masque[j_[k]] if ok[k] else 1)
                    l.stroke_rgbas = np.array([[c_l[0], c_l[1], c_l[2], o]])
                    l.stroke_width = lw
            # nappe d'eau
            if nappe is not None:
                hcol[:] += (hauteurs() - hcol) * min(1.0, dt / 0.3)
                top = hcol + 0.62 * mod.hy
                xs_, ys_ = vue.ecran(np.concatenate([[x_g], xc, [x_d]]), np.concatenate([[top[0]], top, [top[-1]]]))
                pts = [np.array([a_, b_, 0.0]) for a_, b_ in zip(xs_, ys_)]
                surf.set_points_smoothly(pts)
                surf.set_stroke(opacity=0.45 * st["vis"])
                bx0, by0 = vue.ecran(x_g, y_b)
                bx1, _ = vue.ecran(x_d, y_b)
                nappe.set_points_smoothly(pts)
                nappe.add_line_to(np.array([bx1, by0, 0.0]))
                nappe.add_line_to(np.array([bx0, by0, 0.0]))
                nappe.add_line_to(pts[0])
                nappe.set_fill(opacity=0.11 * st["vis"])
        dots.add_updater(maj)
        attacher(parois)
        attacher(couv)
        maj(dots, 0)
        aff = dict(dots=dots, parois=parois, couv=couv, eclats=eclats, traits=traits, nappe=nappe, surf=surf,
                   st=st, cur=cur, Ed=Ed, gros=gros, masque=masque, attacher=attacher, mod=mod, vue=vue)
        return aff

    def objets(self, aff, couvercle=True):
        g = [aff["nappe"], aff["surf"], aff["traits"], aff["dots"], aff["parois"]]
        if couvercle:
            g += [aff["couv"], aff["eclats"]]
        return [m for m in g if m is not None]

    def montrer(self, aff, couvercle=True):
        for m in self.objets(aff, couvercle):
            self.add(m)

    def histogramme(self, mod, x0, y0, w, h, n=12, Emax=1.2):
        """Histogramme en direct des énergies d'agitation du liquide, avec l'énergie de liaison."""
        bw = w / n
        cadre = VGroup(Arrow([x0, y0, 0], [x0 + w + 0.3, y0, 0], buff=0, color="#6B7280", stroke_width=2.5,
                             tip_length=0.14, max_tip_length_to_length_ratio=0.5),
                       Arrow([x0, y0, 0], [x0, y0 + h + 0.25, 0], buff=0, color="#6B7280", stroke_width=2.5,
                             tip_length=0.14, max_tip_length_to_length_ratio=0.5))
        lx = tx("agitation", 18, SOFT).next_to(cadre[0].get_end(), DOWN, buff=0.1).shift(LEFT * 0.35)
        ly = tx("nombre de molécules", 18, SOFT).next_to(cadre[1].get_end(), UP, buff=0.06).align_to(cadre[1], LEFT)
        xs = x0 + w * mod.ES / Emax
        seuil = DashedLine([xs, y0, 0], [xs, y0 + h, 0], color=EC, stroke_width=2, dash_length=0.07)
        ls = tx("liaison", 18, EC).next_to(seuil, UP, buff=0.06)
        barres = VGroup(*[Rectangle(width=bw * 0.86, height=0.01, stroke_width=0, fill_opacity=0.9,
                                    fill_color=interpolate_color(ManimColor(FROID), ManimColor(CHAUD),
                                                                 min(1.0, (k + 0.5) / n * Emax) ** 0.7))
                          for k in range(n)])
        etat = dict(c=np.zeros(n))

        def maj(g, dt):
            m = mod.liquide()
            c, _ = np.histogram(np.minimum(mod.E[m], Emax * 0.999), bins=n, range=(0, Emax))
            etat["c"] += (c - etat["c"]) * min(1.0, dt / 0.5)
            top = max(etat["c"].max(), 1)
            for k, b in enumerate(g):
                hh = max(0.01, h * etat["c"][k] / top)
                b.stretch_to_fit_height(hh)
                b.move_to([x0 + (k + 0.5) * bw, y0 + hh / 2, 0])
        barres.add_updater(maj)
        maj(barres, 1.0)
        Tl = Line([x0, y0, 0], [x0, y0 + h * 0.75, 0], color=TC, stroke_width=3)
        lT = mx("T", TC, 30)
        lis = dict(T=mod.T())

        def maj_T(l, dt):
            lis["T"] += (mod.T() - lis["T"]) * min(1.0, dt / 0.6)
            x = x0 + w * min(lis["T"], Emax) / Emax
            l.put_start_and_end_on([x, y0, 0], [x, y0 + h * 0.75, 0])
        Tl.add_updater(maj_T)
        maj_T(Tl, 0)
        lT.add_updater(lambda m: m.next_to(Tl, UP, buff=0.05))
        lT.next_to(Tl, UP, buff=0.05)
        return VGroup(cadre, lx, ly), barres, VGroup(seuil, ls), VGroup(Tl, lT)

    def courbe_temps(self, valeur, ax, couleur, tmax, ymax, pas=0.25):
        serie = []

        def tracer():
            v = valeur()
            if v is not None and (not serie or v[0] - serie[-1][0] > pas):
                serie.append(v)
            pts = [ax.c2p(min(t, tmax), min(y, ymax)) for t, y in serie]
            if len(pts) < 2:
                return VMobject()
            c = VMobject(stroke_color=couleur, stroke_width=3)
            c.set_points_smoothly(pts) if len(pts) > 3 else c.set_points_as_corners(pts)
            return c
        trace = always_redraw(tracer)
        pl = point_lumineux(couleur, r=0.05, halo=0.32)
        pl.add_updater(lambda m: m.move_to(ax.c2p(min(serie[-1][0], tmax), min(serie[-1][1], ymax))) if serie else None)
        return trace, pl, serie

    def lecture(self, nom, c, fn, decimales=0, fs=30):
        n = Nombre(fn(), num_decimal_places=decimales, font_size=fs, color=c)
        lis = dict(v=fn())

        def maj(m, dt):
            lis["v"] += (fn() - lis["v"]) * min(1.0, dt / 0.4)
            m.set_value(lis["v"])
        g = row(mx(nom, c, fs), mx(r"\approx", WHITE, fs), n, buff=0.14)
        g.demarrer = lambda: n.add_updater(maj)
        return g

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.sous_titre = None
        self.hdr = tx("Prépa · Thermodynamique · la vaporisation de l'eau", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)
        # mesures P_sat(T) du programme (mesure_psat, durée 40, graine 3), faites une fois et notées ici
        self.psat = {10: [0.1845, 0.4311, 0.5241, 1.0175, 1.5191, 1.5842, 2.8927, 4.2463, 7.2393], 40: [0.1623, 0.323, 0.6147, 1.607, 0.8955, 2.6553, 3.1086, 4.7939, 5.431], 320: [0.2716, 0.3301, 0.6099, 1.0901, 1.7418, 2.1899, 3.3009, 4.3019, 5.4112]}
        self.phenomene()
        self.deux_energies()
        self.quelques_molecules()
        self.beaucoup_de_molecules()
        self.loi_psat()
        self.ebullition()
        self.retenir()

    # ---------------- 1. Le phénomène, puis zoom continu dans l'eau ----------------
    def phenomene(self):
        casserole = VGroup(
            VMobject(stroke_color=WHITE, stroke_width=3).set_points_as_corners(
                [[-5.6, 0.9, 0], [-5.6, -1.6, 0], [-1.6, -1.6, 0], [-1.6, 0.9, 0]]),
            Line([-1.6, 0.7, 0], [-0.55, 0.85, 0], color=WHITE, stroke_width=6))
        eau = Rectangle(width=3.9, height=1.95, stroke_width=0, fill_color=EAU, fill_opacity=0.3).move_to([-3.6, -0.6, 0])
        flammes = VGroup(*[Triangle(color=TC, fill_opacity=0.9, stroke_width=0).scale(0.22).move_to([x, -1.95, 0])
                           for x in (-4.6, -3.6, -2.6)])
        horloge = [0.0]

        def vaciller(g, dt):
            horloge[0] += dt
            for k, f in enumerate(g):
                f.set_fill(opacity=0.7 + 0.25 * math.sin(7 * horloge[0] + 2.1 * k))
        flammes.add_updater(vaciller)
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
        bulles = VGroup(*[Circle(radius=0.07, color=WHITE, stroke_width=1.5) for _ in range(9)])
        pos_b = [[-5.3 + 3.4 * ((k * 0.37) % 1), -1.5 + 1.8 * ((k * 0.61) % 1)] for k in range(9)]

        def monter(g, dt):
            for k, b in enumerate(g):
                pos_b[k][1] += (0.9 + 0.3 * (k % 3)) * dt
                if pos_b[k][1] > 0.3:
                    pos_b[k][1] = -1.5
                b.move_to([pos_b[k][0] + 0.05 * math.sin(6 * pos_b[k][1] + k), pos_b[k][1], 0])
        bulles.add_updater(monter)
        self.add(bulles)
        self.p(temps.animate.set_value(10), rt=4.0, rate_func=linear)
        acc = accolade(Line(ax.c2p(5, 100), ax.c2p(10, 100)), r"\text{palier}", UP, WHITE, 32)
        self.p(FadeIn(acc), rt=0.8)
        self.dire("La température monte, puis reste bloquée à 100 °C tant qu'il reste du liquide, alors qu'on chauffe toujours.",
                  lire=2.2)
        self.dire("Où passe l'énergie apportée ? Et que veulent dire « température » et « pression » pour des molécules ?",
                  lire=1.6)
        # la loupe : à l'intérieur, déjà, les molécules (modèle à 60 molécules vu de très loin)
        S = np.array([-3.6, -0.45])
        k0 = 0.62 / (MURS[1] - MURS[0])
        self.vue60 = vue = Vue(CENTRE, A=S, k=k0)
        self.mod60 = mod = ModeleEau(cols=12, rows=5, a=0.65, x0=-6.0, yb=-1.95, ytop=2.3, E0=0.23, frac=0.35, tours=1,
                                     v0=2.4, vides=2, reserve=0, graine=8)
        self.aff60 = aff = self.afficher(mod, 0.25, vue, liaisons=True)
        aff["st"]["vis"] = 0.0
        loupe = Rectangle(width=MURS[1] - MURS[0], height=MURS[3] - MURS[2], color=ABSO, stroke_width=2)
        loupe.scale(k0).move_to([S[0], S[1], 0])
        self.montrer(aff)
        self.p(Create(loupe), rt=0.8)
        self.pause(0.8)
        autres = [m for m in self.mobjects if m not in (self.hdr, self.sous_titre, loupe) and m not in self.objets(aff)]
        for m in autres:
            m.clear_updaters()
        groupe = VGroup(*[m for m in autres if isinstance(m, VMobject)])
        f = 1 / k0
        dep = np.array([CENTRE[0] - S[0], CENTRE[1] - S[1], 0])
        C3 = np.array([CENTRE[0], CENTRE[1], 0])
        self.effacer_sous_titre(rt=0.3)
        self.p(self.anim_vue(vue, CENTRE, 1.0),
               groupe.animate.shift(dep).scale(f, about_point=C3).set_opacity(0),
               loupe.animate.shift(dep).scale(f, about_point=C3).set_stroke(opacity=0), rt=3.0)
        for m in autres:
            self.remove(m)
        self.remove(loupe)

    # ---------------- 2. Deux sortes d'énergie : agitation et liaison ----------------
    def deux_energies(self):
        aff, mod, vue, st = self.aff60, self.mod60, self.vue60, self.aff60["st"]
        self.dire("Nous voici parmi les molécules d'eau, vues de très près. Chaque bille est une molécule.", lire=1.2)
        # légende des couleurs
        pal = VGroup(*[Dot(radius=0.1, color=interpolate_color(ManimColor(FROID), ManimColor(CHAUD), (k / 6) ** 0.7),
                           sheen_factor=0.3, sheen_direction=UL) for k in range(7)]).arrange(RIGHT, buff=0.12)
        l1 = tx("peu agitée", 18, SOFT).next_to(pal, LEFT, buff=0.15)
        l2 = tx("très agitée", 18, SOFT).next_to(pal, RIGHT, buff=0.15)
        self.legende = VGroup(l1, pal, l2).move_to([4.35, 2.2, 0])
        self.p(FadeIn(self.legende, lag_ratio=0.1), rt=0.8)
        self.dire("Toutes bougent sans cesse. La couleur dit à quel point chacune s'agite : bleu, à peine ; orange, beaucoup.",
                  lire=2.0)
        # ---- deux molécules sorties du liquide
        self.dire("Arrêt sur image : isolons deux molécules voisines.", lire=0.6)
        mod.marche = False
        best = None
        for s in range(mod.cols * mod.rows - 1):
            r_, c_ = divmod(s, mod.cols)
            if 1 <= r_ <= 3 and 2 <= c_ <= mod.cols - 3 and mod.occ[s] >= 0 and mod.occ[s + 1] >= 0:
                i, j = mod.occ[s], mod.occ[s + 1]
                d = abs(mod.E[i] - mod.E[j])
                if best is None or d > best[0]:
                    best = (d, i, j)
        _, i, j = best
        if mod.E[i] < mod.E[j]:
            i, j = j, i
        tot = mod.E[i] + mod.E[j]
        eA, eB = ValueTracker(mod.E[i]), ValueTracker(mod.E[j])
        cur = aff["cur"]
        mA = Dot([cur[i, 0], cur[i, 1], 0], radius=0.25, color=couleur_E(eA.get_value()), sheen_factor=0.3, sheen_direction=UL)
        mB = Dot([cur[j, 0], cur[j, 1], 0], radius=0.25, color=couleur_E(eB.get_value()), sheen_factor=0.3, sheen_direction=UL)
        mA.set_z_index(4)
        mB.set_z_index(4)
        A = np.array([3.3, 1.45, 0])
        B = np.array([5.6, 1.45, 0])
        anneaux = VGroup(Circle(radius=0.36, color=ABSO, stroke_width=2.5).move_to(mA),
                         Circle(radius=0.36, color=ABSO, stroke_width=2.5).move_to(mB))
        self.p(Create(anneaux), rt=0.6)
        aff["masque"][[i, j]] = 0.0
        self.add(mA, mB)
        st["vis_c"] = 0.3
        self.p(mA.animate.move_to(A).scale(0.42 / 0.25), mB.animate.move_to(B).scale(0.42 / 0.25),
               FadeOut(anneaux), FadeOut(self.legende), rt=1.4)
        horloge = ValueTracker(0)
        horloge.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(horloge)
        centres = {"A": A.copy(), "B": B.copy()}

        def agiter(cle, e, w1, w2):
            def f(m):
                tt = horloge.get_value()
                amp = 0.16 * math.sqrt(max(e.get_value(), 0) / 0.6)
                m.move_to(centres[cle] + amp * np.array([math.sin(w1 * tt), math.cos(w2 * tt), 0]))
                m.set_fill(couleur_E(e.get_value()))
            return f
        mA.add_updater(agiter("A", eA, 9.0, 11.0))
        mB.add_updater(agiter("B", eB, 10.0, 8.0))
        base_y, hmax = -2.15, 2.4
        xa, xt, xb = 3.3, 4.45, 5.6

        def barre_e(fn_bas, fn_h, fn_c, x):
            return always_redraw(lambda: Rectangle(width=0.55, height=max(0.02, hmax * fn_h()), stroke_width=0,
                                                   fill_color=fn_c(), fill_opacity=0.95)
                                 .move_to([x, base_y + hmax * fn_bas() + max(0.02, hmax * fn_h()) / 2, 0]))
        bA = barre_e(lambda: 0, eA.get_value, lambda: couleur_E(eA.get_value()), xa)
        bB = barre_e(lambda: 0, eB.get_value, lambda: couleur_E(eB.get_value()), xb)
        tB = barre_e(lambda: 0, eB.get_value, lambda: couleur_E(eB.get_value()), xt)
        tA = barre_e(eB.get_value, eA.get_value, lambda: couleur_E(eA.get_value()), xt)
        sol = Line([2.8, base_y, 0], [6.1, base_y, 0], color=SOFT, stroke_width=2)
        noms = VGroup(tx("A", 20, WHITE).next_to([xa, base_y, 0], DOWN, buff=0.1),
                      tx("total", 20, WHITE).next_to([xt, base_y, 0], DOWN, buff=0.1),
                      tx("B", 20, WHITE).next_to([xb, base_y, 0], DOWN, buff=0.1))
        nA = tx("A", 22, WHITE).next_to(A, UP, buff=0.55)
        nB = tx("B", 22, WHITE).next_to(B, UP, buff=0.55)
        titre_b = tx("énergie d'agitation", 22, TC).move_to([4.45, 0.62, 0])
        self.p(FadeIn(sol), FadeIn(bA), FadeIn(bB), FadeIn(tA), FadeIn(tB), FadeIn(noms), FadeIn(nA), FadeIn(nB),
               FadeIn(titre_b), rt=0.8)
        self.dire("Chacune s'agite avec une certaine énergie : l'énergie de son mouvement. On l'appelle énergie d'agitation.",
                  lire=1.8)
        self.dire("À chaque choc, elles se la partagent au hasard. Regardez la barre du milieu : le total ne change pas.",
                  lire=0.4)
        for u in (0.25, 0.8, 0.45):
            d = (centres["B"] - centres["A"])[0]

            def heurter(m, a):
                off = 0.5 * (d - 0.84) * math.sin(PI * a) ** 2
                centres["A"][:] = A + RIGHT * off
                centres["B"][:] = B - RIGHT * off
            self.p(UpdateFromAlphaFunc(Mobject(), heurter), eA.animate(rate_func=lambda a: smooth(max(0, 2 * a - 1))).set_value(u * tot),
                   eB.animate(rate_func=lambda a: smooth(max(0, 2 * a - 1))).set_value((1 - u) * tot), rt=1.1)
            self.p(Flash((A + B) / 2, color=ABSO, line_length=0.2, num_lines=10, flash_radius=0.3), rt=0.5)
            self.pause(0.5)
        self.dire("Personne ne décide : l'agitation passe d'une molécule à l'autre, de choc en choc, dans tout le liquide.",
                  lire=1.6)
        # retour dans le liquide
        for m in (mA, mB):
            m.clear_updaters()
        mod.E[i], mod.E[j] = eA.get_value(), eB.get_value()
        aff["Ed"][i], aff["Ed"][j] = eA.get_value(), eB.get_value()
        st["vis_c"] = 1.0
        for m in (bA, bB, tA, tB):
            m.clear_updaters()
        self.p(mA.animate.move_to([cur[i, 0], cur[i, 1], 0]).scale(0.25 / 0.42),
               mB.animate.move_to([cur[j, 0], cur[j, 1], 0]).scale(0.25 / 0.42),
               *[FadeOut(x) for x in (sol, bA, bB, tA, tB, noms, nA, nB, titre_b)], rt=1.2)
        aff["masque"][[i, j]] = 1.0
        self.remove(mA, mB, horloge)
        # ---- les liaisons
        st["lop_c"] = 1.0
        self.dire("Et ces traits roses ? Ce sont des liaisons : elles retiennent chaque molécule à ses voisines. Lesquelles ?",
                  lire=2.0)
        st["lop_c"] = 0.6
        self.p(self.anim_vue(vue, [-4.75, 0.45], 0.4), rt=1.4)
        self.liaisons_h2o()
        self.puits()
        self.p(self.anim_vue(vue, CENTRE, 1.0), rt=1.4)
        st["lop_c"] = 0.35

    def liaisons_h2o(self):
        dx = np.array([0.15, 0.2, 0])

        def h2o(o, angles):
            O = np.array(o + (0,)) + dx
            Hs = [O + 0.5 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]) for a in angles]
            g = VGroup(*[Line(O, H, color=WHITE, stroke_width=6) for H in Hs],
                       Dot(O, radius=0.26, color=OXY, sheen_factor=0.3, sheen_direction=UL),
                       *[Dot(H, radius=0.15, color=WHITE, sheen_factor=0.2, sheen_direction=UL) for H in Hs])
            return g, O, Hs
        a = 1.45
        c52, s52 = math.cos(math.radians(52)), math.sin(math.radians(52))
        M0, O0, H0 = h2o((0.4, 0.3), (52, -52))
        M1, O1, H1 = h2o((0.4 + a * c52, 0.3 + a * s52), (120, 15.5))
        M2, O2, H2 = h2o((0.4 + a * c52, 0.3 - a * s52), (-120, -15.5))
        M3, O3, H3 = h2o((0.4 - a, 0.3), (0, 104.5))
        mol = VGroup(M0, M1, M2, M3)

        def hb(H, O):
            u = (O - H) / np.linalg.norm(O - H)
            return DashedLine(H + 0.18 * u, O - 0.3 * u, color=EC, stroke_width=4, dash_length=0.07)
        hbs = VGroup(hb(H0[0], O1), hb(H0[1], O2), hb(H3[0], O0))
        self.dire("Regardons de vraies molécules d'eau, H₂O : un atome d'oxygène (rouge) et deux d'hydrogène (blancs).", lire=1.4)
        self.p(LaggedStart(*[FadeIn(m, scale=0.8) for m in mol], lag_ratio=0.25), rt=1.6)
        mil = (O1 + H1[1]) / 2
        lab1 = tx("liaison O–H\n(dans la molécule) :\ntrès solide, ne casse pas", 20, WHITE, w=3.2)
        lab1.move_to([4.95, 1.55, 0])
        fl1 = Arrow(lab1.get_left() + LEFT * 0.05, mil + RIGHT * 0.05 + UP * 0.03, buff=0.05, color=WHITE,
                    stroke_width=2.5, tip_length=0.14, max_tip_length_to_length_ratio=0.3)
        self.p(FadeIn(lab1), GrowArrow(fl1), rt=0.8)
        self.p(M1[1].animate(rate_func=there_and_back).set_stroke(width=11), rt=0.8)
        self.dire("Entre les atomes d'une molécule : les liaisons O–H. Très solides, elles ne cassent pas quand l'eau bout.",
                  lire=1.8)
        self.p(Create(hbs, lag_ratio=0.3), rt=1.2)
        mil2 = hbs[1].get_center()
        lab2 = tx("liaison hydrogène\n(entre deux molécules) :\nenviron 20 fois plus faible,\nc'est elle qui casse", 20, EC, w=3.2)
        lab2.move_to([4.95, -0.75, 0])
        fl2 = Arrow(lab2.get_left() + LEFT * 0.05, mil2 + RIGHT * 0.12, buff=0.05, color=EC, stroke_width=2.5,
                    tip_length=0.14, max_tip_length_to_length_ratio=0.3)
        self.p(FadeIn(lab2), GrowArrow(fl2), rt=0.8)
        self.dire("Entre deux molécules voisines : des liaisons hydrogène (en pointillés). Un H d'une molécule attire l'O de sa voisine.",
                  lire=2.2)
        self.dire("Ce sont elles qui se rompent quand l'eau se vaporise : la molécule H₂O reste entière, elle quitte seulement ses voisines.",
                  lire=2.4)
        # passage au modèle : une molécule = une bille, une liaison hydrogène = un trait
        billes = VGroup(*[Dot(Oc, radius=0.3, color=FROID, sheen_factor=0.3, sheen_direction=UL) for Oc in (O0, O1, O2, O3)])
        traits = VGroup(Line(O0, O1, color=EC, stroke_width=4), Line(O0, O2, color=EC, stroke_width=4),
                        Line(O3, O0, color=EC, stroke_width=4))
        traits.set_z_index(-1)
        self.p(*[ReplacementTransform(m, b) for m, b in zip(mol, billes)], ReplacementTransform(hbs, traits),
               FadeOut(VGroup(lab1, fl1, lab2, fl2)), rt=1.6)
        self.dire("Dans notre modèle : une bille = une molécule H₂O entière ; un trait = son attraction avec une voisine.",
                  lire=2.0)
        self.p(FadeOut(billes), FadeOut(traits), rt=0.6)

    def puits(self):
        ax = Axes(x_range=[0.3, 5.6], y_range=[-1.4, 1.0], x_length=7.2, y_length=3.9, tips=False,
                  axis_config={"stroke_opacity": 0, "include_ticks": False}).move_to([2.6, 0.2, 0])
        fy = Arrow(ax.c2p(0.3, -1.4), ax.c2p(0.3, 1.0) + UP * 0.25, buff=0, color="#6B7280", stroke_width=2.5,
                   tip_length=0.15, max_tip_length_to_length_ratio=0.3)
        fx = Arrow(ax.c2p(0.3, -1.4), ax.c2p(5.6, -1.4) + RIGHT * 0.25, buff=0, color="#6B7280", stroke_width=2.5,
                   tip_length=0.15, max_tip_length_to_length_ratio=0.3)
        ly = tx("énergie", 18, SOFT).next_to(fy.get_end(), RIGHT, buff=0.1)
        lx = tx("éloignement des voisines", 18, SOFT).next_to(fx.get_end(), DOWN, buff=0.12).align_to(fx.get_end(), RIGHT)
        zero = DashedLine(ax.c2p(0.3, 0), ax.c2p(5.6, 0), color=SOFT, stroke_width=1.5, dash_length=0.06)
        courbe = ax.plot(morse, x_range=[0.66, 5.6], color=WHITE, stroke_width=3.5)
        l_liq = tx("dans le liquide", 18, SOFT).next_to(ax.c2p(1.2, -1.0), DOWN, buff=0.12)
        l_vap = tx("libre : vapeur", 18, SOFT).move_to(ax.c2p(4.6, 0.25))
        self.dire("Pour comprendre la différence, on dessine l'énergie d'une molécule selon qu'elle s'éloigne de ses voisines.",
                  lire=1.6)
        self.p(GrowArrow(fy), GrowArrow(fx), FadeIn(ly), FadeIn(lx), rt=0.8)
        self.p(Create(courbe), FadeIn(zero), rt=1.4)
        self.p(FadeIn(l_liq), FadeIn(l_vap), rt=0.6)
        self.dire("Ses voisines l'attirent : dans le liquide, elle est au fond d'un puits. Loin d'elles, plus rien ne la retient.",
                  lire=2.0)
        # profondeur du puits = énergie de liaison
        bl = Brace(Line(ax.c2p(0.45, -1.0), ax.c2p(0.45, 0)), LEFT, buff=0.05, color=EC)
        tl = tx("énergie de\nliaison", 20, EC).next_to(bl, LEFT, buff=0.1)
        fond = DashedLine(ax.c2p(0.45, -1.0), ax.c2p(1.6, -1.0), color=EC, stroke_width=1.5, dash_length=0.05)
        self.p(GrowFromCenter(bl), FadeIn(tl), Create(fond), rt=0.8)
        self.dire("La profondeur du puits, c'est l'énergie de liaison : ce qu'il faut fournir pour l'arracher à ses voisines.",
                  lire=2.0)
        # la bille
        e = ValueTracker(0.3)
        etat = dict(ph=0.0, mode="puits", x=1.2, vx=0.0)
        aa, x0 = 1.6, 1.2

        def bornes(ev):
            ev = min(ev, 0.995)
            r = math.sqrt(ev)
            return x0 - math.log(1 + r) / aa, x0 - math.log(1 - r) / aa
        bille = Dot(radius=0.15, sheen_factor=0.3, sheen_direction=UL).set_z_index(3)

        def bouger(m, dt):
            etat["ph"] += dt * 3.2
            if etat["mode"] == "puits":
                xl, xr = bornes(e.get_value())
                etat["x"] = (xl + xr) / 2 + (xr - xl) / 2 * math.sin(etat["ph"])
            else:
                etat["x"] += etat["vx"] * dt
            x = min(max(etat["x"], 0.7), 5.8)
            m.move_to(ax.c2p(x, morse(x)))
            m.set_fill(VAP if etat["mode"] == "libre" else couleur_E(min(e.get_value(), 1.0)))
        bille.add_updater(bouger)
        bouger(bille, 0)

        def niveau():
            ev = e.get_value()
            y = -1 + ev
            if etat["mode"] == "puits":
                xl, xr = bornes(ev)
                return DashedLine(ax.c2p(xl - 0.05, y), ax.c2p(xr + 0.05, y), color=TC, stroke_width=2, dash_length=0.06)
            return DashedLine(ax.c2p(0.8, y), ax.c2p(max(etat["x"], 1.0), y), color=TC, stroke_width=2, dash_length=0.06)
        lvl = always_redraw(niveau)

        def accol():
            ev = e.get_value()
            xb = 1.75 if etat["mode"] == "puits" else 2.0
            b = Brace(Line(ax.c2p(xb, -1.0), ax.c2p(xb, -1 + ev)), RIGHT, buff=0.08, color=TC)
            return VGroup(b, tx("agitation", 20, TC).next_to(b, RIGHT, buff=0.1))
        b_ag = always_redraw(accol)
        self.p(FadeIn(bille), Create(lvl), rt=0.6)
        self.p(FadeIn(b_ag), rt=0.5)
        self.dire("Son agitation (en orange) la fait osciller dans le puits, sans pouvoir en sortir.", lire=2.2)
        self.p(Flash(bille.get_center(), color=ABSO, line_length=0.18, flash_radius=0.25), e.animate.set_value(0.75), rt=1.0)
        self.dire("Un choc avec une voisine lui donne plus d'agitation : elle monte plus haut, mais reste prisonnière.", lire=2.2)
        self.p(Flash(bille.get_center(), color=ABSO, line_length=0.18, flash_radius=0.25), e.animate.set_value(0.99), rt=0.6)
        e.set_value(1.25)
        etat["mode"], etat["vx"] = "libre", 1.4
        br_ = Brace(Line(ax.c2p(4.0, 0), ax.c2p(4.0, 0.25)), RIGHT, buff=0.06, color=TC)
        brs = VGroup(br_, tx("ce qui reste", 18, TC).next_to(br_, RIGHT, buff=0.08))
        self.p(FadeIn(brs), rt=0.6)
        self.pause(1.6)
        self.dire("Si son agitation dépasse la profondeur du puits, elle s'échappe. Elle a payé l'énergie de liaison : il ne lui reste que l'excédent.",
                  lire=2.0)
        for m in (bille, lvl, b_ag):
            m.clear_updaters()
        self.p(FadeOut(bille), FadeOut(brs), FadeOut(lvl), FadeOut(b_ag), rt=0.6)
        self.remove(bille, lvl, b_ag, brs)
        # retour : la condensation rend l'énergie de liaison
        e2 = ValueTracker(1.15)
        etat2 = dict(x=5.5)
        b2 = Dot(radius=0.15, color=VAP, sheen_factor=0.3, sheen_direction=UL).set_z_index(3)
        b2.add_updater(lambda m: m.move_to(ax.c2p(etat2["x"], morse(etat2["x"]))))
        b2.move_to(ax.c2p(5.5, morse(5.5)))
        lvl2 = always_redraw(lambda: DashedLine(ax.c2p(max(min(etat2["x"], 1.6) - 0.5, 0.8), -1 + e2.get_value()),
                                                ax.c2p(max(etat2["x"], 1.4), -1 + e2.get_value()), color=TC,
                                                stroke_width=2, dash_length=0.06))
        self.dire("À l'inverse, une molécule de vapeur qui retombe dans le puits…", lire=0.4)
        self.p(FadeIn(b2), Create(lvl2), rt=0.5)
        self.p(UpdateFromAlphaFunc(Mobject(), lambda m, a: etat2.__setitem__("x", 5.5 - 4.3 * a)), rt=1.8,
               rate_func=rate_functions.ease_in_quad)
        b2.clear_updaters()
        ph2 = [0.0]

        def osc(m, dt):
            ph2[0] += dt * 4.0
            ev = min(e2.get_value(), 0.995)
            xl, xr = bornes(ev)
            x = (xl + xr) / 2 + (xr - xl) / 2 * math.sin(ph2[0] + PI / 2)
            m.move_to(ax.c2p(x, morse(x)))
            m.set_fill(couleur_E(min(e2.get_value(), 1.0)))
        e2.set_value(0.97)
        b2.add_updater(osc)
        lvl2.clear_updaters()
        self.remove(lvl2)
        lvl3 = always_redraw(lambda: DashedLine(ax.c2p(bornes(e2.get_value())[0] - 0.05, -1 + e2.get_value()),
                                                ax.c2p(bornes(e2.get_value())[1] + 0.05, -1 + e2.get_value()),
                                                color=TC, stroke_width=2, dash_length=0.06))
        self.add(lvl3)
        self.dire("… récupère l'énergie de liaison sous forme d'agitation : la voilà très agitée.", lire=1.6)
        for v_ in (0.7, 0.45, 0.3):
            self.p(Flash(b2.get_center(), color=ABSO, line_length=0.18, flash_radius=0.25), e2.animate.set_value(v_), rt=0.8)
            self.pause(0.3)
        self.dire("Elle partage cette agitation avec ses voisines : le liquide se réchauffe. C'est pour ça que la condensation chauffe.",
                  lire=2.0)
        b2.clear_updaters()
        lvl3.clear_updaters()
        self.p(*[FadeOut(m) for m in (fy, fx, ly, lx, zero, courbe, l_liq, l_vap, bl, tl, fond, b2, lvl3)], rt=0.8)
        # bilan des deux énergies
        r1 = VGroup(tx("Énergie d'agitation", 24, TC, bold=True),
                    tx("l'énergie du mouvement des molécules.\nC'est elle que mesure la température.", 20, WHITE))
        r2 = VGroup(tx("Énergie de liaison", 24, EC, bold=True),
                    tx("la profondeur du puits : liaisons hydrogène à rompre.\nLa même pour toutes, elle ne dépend pas de la température.",
                       20, WHITE))
        for r in (r1, r2):
            r.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        bilan = VGroup(r1, r2).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        ajuster(bilan, 7.6)
        bilan.move_to([2.4, 0.4, 0])
        self.p(FadeIn(r1, shift=RIGHT * 0.15), rt=0.7)
        self.pause(1.6)
        self.p(FadeIn(r2, shift=RIGHT * 0.15), rt=0.7)
        self.pause(1.6)
        self.dire("Chauffer peut donc servir à deux choses : agiter davantage les molécules (la température monte), ou rompre des liaisons (elle ne bouge pas).",
                  lire=2.6)
        self.p(FadeOut(bilan), rt=0.6)

    # ---------------- 3. 60 molécules : comment le programme calcule T et P ----------------
    def quelques_molecules(self):
        aff, mod, st = self.aff60, self.mod60, self.aff60["st"]
        mod.marche = True
        self.p(FadeIn(self.legende), rt=0.5)
        self.dire("Relançons le film : 60 molécules dans un récipient fermé. Les chocs redistribuent sans cesse l'agitation.",
                  lire=1.8)
        self.p(FadeOut(self.legende), rt=0.4)
        axes_h, barres, seuil, ligneT = self.histogramme(mod, 2.75, 0.55, 3.4, 1.6)
        self.p(FadeIn(axes_h), FadeIn(barres), rt=0.6)
        self.dire("À droite, en direct : combien de molécules ont chaque agitation. Beaucoup de lentes, peu de rapides.",
                  lire=2.2)
        # ---- la température
        self.dire("Comment le programme calcule-t-il la température ? Arrêt sur image.", lire=0.6)
        mod.marche = False
        choix = []
        for c_ in (1, 4, 7, 10):
            for r_ in (3, 2, 4, 1):
                s = r_ * mod.cols + c_
                if mod.occ[s] >= 0:
                    choix.append(mod.occ[s])
                    break
        liq_ = [i for i in np.nonzero(mod.slot >= 0)[0] if i not in choix]
        choix = (choix + liq_)[:4]
        cur = aff["cur"]
        valeurs = [int(round(100 * mod.E[i])) for i in choix]
        etiq = VGroup(*[contour(mx(str(vv), WHITE, 30)).next_to([cur[i, 0], cur[i, 1], 0], UP, buff=0.3)
                        for vv, i in zip(valeurs, choix)]).set_z_index(5)
        gros = aff["gros"]
        g0 = gros.copy()

        def grossir(m, a):
            for i in choix:
                gros[i] = 1 + 0.4 * a
        self.p(UpdateFromAlphaFunc(Mobject(), grossir), FadeIn(etiq, lag_ratio=0.2), rt=0.9)
        self.dire("Chaque molécule a son énergie d'agitation (en unités du modèle, où l'énergie de liaison vaut 100).", lire=1.6)
        termes = [mx("E_%d" % (k + 1), WHITE, 34) for k in range(4)]
        num = row(termes[0], mx("+", WHITE, 34), termes[1], mx("+", WHITE, 34), termes[2], mx("+", WHITE, 34), termes[3],
                  mx(r"+\,\dots", WHITE, 34), buff=0.1)
        form = row(mx("T", TC, 40), mx("=", WHITE, 40), frac(num, mx("N", WHITE, 34)), buff=0.15)
        form.move_to([4.45, -0.55, 0])
        noteN = tx("N : nombre de molécules du liquide", 18, SOFT).next_to(form, DOWN, buff=0.18)
        self.p(FadeIn(form), FadeIn(noteN), rt=0.8)
        self.dire("Le programme additionne toutes ces énergies et divise par le nombre de molécules : la température est l'agitation moyenne.",
                  lire=0.6)
        copies = [etiq[k].copy() for k in range(4)]
        self.p(LaggedStart(*[AnimationGroup(ReplacementTransform(copies[k], termes[k].copy().set_opacity(0)),
                                            termes[k].animate.set_color(ABSO)) for k in range(4)], lag_ratio=0.25), rt=1.8)
        for c_ in copies:
            self.remove(c_)
        self.p(*[t.animate.set_color(WHITE) for t in termes], rt=0.4)
        lT = self.lecture("T", TC, lambda: 100 * mod.T(), 0, 34).next_to(noteN, DOWN, buff=0.3)
        self.p(FadeIn(lT), rt=0.5)
        lT.demarrer()
        self.pause(1.5)
        phys = txm("En physique : $\\langle e_c \\rangle = \\tfrac{3}{2}\\,k_B\\,T$", 20, WHITE, w=3.8)
        phys.next_to(lT, DOWN, buff=0.25)
        self.p(FadeIn(phys), rt=0.6)
        self.dire("Pour un vrai fluide, c'est la même idée : l'énergie cinétique moyenne d'une molécule est proportionnelle à T.",
                  lire=2.0)
        self.dire("Une molécule seule n'a donc pas de température : il faut une moyenne sur beaucoup de molécules.", lire=1.8)

        def reduire(m, a):
            for i in choix:
                gros[i] = 1.4 - 0.4 * a
        self.p(UpdateFromAlphaFunc(Mobject(), reduire), FadeOut(etiq), FadeOut(form), FadeOut(noteN), FadeOut(phys),
               rt=0.8)
        gros[:] = g0
        mod.marche = True
        # ---- départs et retours
        self.p(FadeIn(seuil), FadeIn(ligneT), rt=0.6)
        self.dire("Pour quitter le liquide, une molécule de la surface doit avoir une agitation plus grande que l'énergie de liaison (le trait rose).",
                  lire=2.2)
        mod.dernier_depart = None
        self.attendre(lambda: mod.dernier_depart is not None, 10.0)
        suivie = mod.dernier_depart
        anneau = None
        if suivie is not None:
            anneau = Circle(radius=0.42, color=ABSO, stroke_width=2.5).set_z_index(4)
            anneau.add_updater(lambda m: m.move_to([cur[suivie, 0], cur[suivie, 1], 0]))
            self.add(anneau)
        self.dire("En voilà une (cerclée) : ses liaisons se rompent, elle part dans la vapeur. D'autres retombent dans le liquide.",
                  lire=3.4)
        if anneau is not None:
            anneau.clear_updaters()
            self.p(FadeOut(anneau), rt=0.3)
        self.dire("Chaque molécule qui part emporte une grosse agitation : il reste les plus lentes, le liquide se refroidit. C'est le froid de l'évaporation.",
                  lire=2.4)
        # ---- la pression
        self.dire("Et la pression ? Elle vient des chocs de la vapeur sur le couvercle : les éclats jaunes.", lire=1.4)
        for m in (barres, ligneT[0], ligneT[1], lT[2]):
            m.clear_updaters()
        self.p(FadeOut(VGroup(axes_h, seuil, ligneT)), FadeOut(barres), FadeOut(lT), rt=0.5)
        yl = 2.15
        lid = Line([3.0, yl, 0], [6.2, yl, 0], color=SOFT, stroke_width=5)
        tl = tx("couvercle", 18, SOFT).next_to(lid, UP, buff=0.08)
        b = Dot(radius=0.14, color=VAP, sheen_factor=0.3, sheen_direction=UL).move_to([3.7, 0.75, 0])
        self.p(FadeIn(lid), FadeIn(tl), FadeIn(b), rt=0.5)
        imp = np.array([4.6, yl - 0.15, 0])
        self.p(b.animate.move_to(imp), rt=0.8, rate_func=linear)
        self.p(Flash(imp + UP * 0.12, color=ABSO, line_length=0.16, flash_radius=0.2),
               b.animate(rate_func=linear).move_to([5.5, 0.75, 0]), rt=0.8)
        f1 = Arrow([3.55, 0.85, 0], [3.55, 1.75, 0], buff=0, color=PC, stroke_width=4, tip_length=0.16)
        f2 = Arrow([5.65, 1.75, 0], [5.65, 0.85, 0], buff=0, color=PC, stroke_width=4, tip_length=0.16)
        v1 = mx("v_y", PC, 30).next_to(f1, LEFT, buff=0.08)
        v2 = mx("-v_y", PC, 30).next_to(f2, RIGHT, buff=0.08)
        self.p(GrowArrow(f1), FadeIn(v1), GrowArrow(f2), FadeIn(v2), rt=0.8)
        dp = mx(r"\text{poussée} = 2\,m\,v_y", WHITE, 32).move_to([4.6, 0.25, 0])
        self.p(FadeIn(dp, shift=UP * 0.1), rt=0.6)
        self.dire("À chaque rebond, la molécule repart en sens inverse : elle donne au couvercle une petite poussée, 2 m v_y.",
                  lire=2.2)
        formP = mx(r"P = \dfrac{\sum 2\,m\,v_y}{L\,\Delta t}", PC, 40).move_to([4.6, -0.75, 0])
        n1 = tx("somme sur les chocs des dernières Δt = 3 s", 18, SOFT, w=3.8)
        n2 = tx("L : longueur du couvercle", 18, SOFT, w=3.8)
        notes = VGroup(n1, n2).arrange(DOWN, aligned_edge=LEFT, buff=0.08).next_to(formP, DOWN, buff=0.2)
        self.p(FadeIn(formP), FadeIn(notes), rt=0.8)
        self.dire("Le programme additionne toutes les poussées pendant Δt, puis divise par la longueur du couvercle et par Δt : c'est la pression.",
                  lire=2.4)
        self.dire("(Dans l'espace, on divise par une surface : une force par unité de surface. Ici, le modèle est à plat.)",
                  lire=1.8)
        gP = VGroup(lid, tl, b, f1, f2, v1, v2, dp)
        self.p(FadeOut(gP), VGroup(formP, notes).animate.move_to([4.5, 1.6, 0]), rt=0.8)
        nchocs = Integer(0, font_size=28, color=WHITE)
        lc = row(tx("chocs pendant Δt :", 20, WHITE), nchocs, buff=0.15)
        lP = self.lecture("P", PC, lambda: st["P"], 1, 34)
        lT2 = self.lecture("T", TC, lambda: 100 * mod.T(), 0, 34)
        lect = VGroup(lc, lP, lT2).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([4.4, -0.55, 0])
        self.p(FadeIn(lect, lag_ratio=0.2), rt=0.8)
        nchocs.add_updater(lambda m: m.set_value(sum(1 for c in mod.chocs if c[0] >= mod.t - 3.0)))
        lP.demarrer()
        lT2.demarrer()
        self.pause(3.0)
        # ---- chauffage
        self.dire("Chauffons le fond. Regardez les couleurs : l'agitation monte de proche en proche, par les chocs entre voisines.",
                  lire=0.6)
        x_g, x_d, y_b, y_h = MURS
        chauffe = Rectangle(width=x_d - x_g, height=0.12, stroke_width=0, fill_color=TC, fill_opacity=0.9)
        chauffe.move_to([(x_g + x_d) / 2, y_b - 0.12, 0])
        self.p(FadeIn(chauffe), rt=0.4)
        mod.Q = 0.06
        self.pause(5.0)
        self.dire("La surface ne « sait » rien du fond : elle reçoit seulement des chocs plus énergiques. Plus de molécules s'échappent, la pression monte.",
                  lire=4.0)
        self.dire("Avec si peu de molécules, tout fluctue : la température, le nombre de chocs, la pression. Il en faut beaucoup plus.",
                  lire=2.6)
        mod.Q = 0.0
        self.chauffe60 = chauffe
        self.lect60 = VGroup(formP, notes, lect)

    # ---------------- 4. Zoom arrière : 560 molécules, l'équilibre et la pression de vapeur saturante ----------------
    def beaucoup_de_molecules(self):
        aff60, mod60, vue60 = self.aff60, self.mod60, self.vue60
        x_g, x_d, y_b, y_h = MURS
        for m in self.lect60.get_family():
            m.clear_updaters()
        self.p(FadeOut(self.lect60), FadeOut(self.chauffe60), rt=0.6)
        mod60.marche = False
        self.dire("Prenons dix fois plus de molécules, avec exactement les mêmes règles : notre petit récipient n'en est plus qu'un coin.",
                  lire=0.6)
        k = 0.2 / 0.65
        A = np.array([x_g + 0.05, y_b + 0.02]) + k * (CENTRE - np.array([x_g, y_b]))
        self.p(self.anim_vue(vue60, A, k), rt=2.0)
        vue = Vue(CENTRE)
        mod = ModeleEau(cols=40, rows=14, a=0.2, x0=-6.0, yb=-1.95, ytop=2.35, E0=0.15, frac=1.0, tours=3, v0=2.2,
                        vides=6, reserve=200, graine=4)
        mod.convection = 0.05
        mod.bain, mod.bain_global = 0.18, True
        aff = self.afficher(mod, 0.085, vue)
        aff["st"]["vis"] = 0.0
        for m in self.objets(aff):
            if m is not aff["parois"] and m is not aff["couv"]:
                self.add(m)
        aff60["st"]["vis_c"] = 0.0
        self.p(*[FadeOut(m) for m in (aff60["parois"], aff60["couv"])], FadeIn(aff["parois"]), FadeIn(aff["couv"]), rt=1.2)
        self.pause(0.6)
        for m in self.objets(aff60):
            m.clear_updaters()
            self.remove(m)
        self.dire("560 molécules. Le programme fait exactement les mêmes calculs, il y a juste plus de billes.", lire=1.4)
        axes_h, barres, seuil, ligneT = self.histogramme(mod, 2.75, 0.75, 3.4, 1.45)
        self.p(FadeIn(axes_h), FadeIn(barres), FadeIn(seuil), FadeIn(ligneT), rt=0.6)
        self.dire("La répartition des agitations devient nette et stable : la température est bien définie. On maintient le liquide à cette température.",
                  lire=2.0)
        rp = repere((0, 120, 20), (0, 8, 2), 3.2, 1.35, [4.45, -1.2, 0], r"t\ (\mathrm{s})", r"P_{vap}",
                    xnums=[0, 60, 120], ynums=[0, 4, 8], xticks=range(0, 121, 20), yticks=range(0, 9, 2), fs=18)
        ax = rp[0]
        t0 = mod.t
        st = aff["st"]
        trace, pl, serie = self.courbe_temps(lambda: (mod.t - t0, st["P"]), ax, PC, 120, 8)
        self.p(FadeIn(rp), rt=0.5)
        self.add(trace, pl)
        dd = Nombre(0, num_decimal_places=1, font_size=24, color=VAP)
        rr = Nombre(0, num_decimal_places=1, font_size=24, color=FROID)
        lis = dict(d=0.0, r=0.0)

        def maj_d(m, dt):
            lis["d"] += (mod.debit(mod.t_dep, 8.0) - lis["d"]) * min(1.0, dt / 0.8)
            m.set_value(lis["d"])

        def maj_r(m, dt):
            lis["r"] += (mod.debit(mod.t_ret, 8.0) - lis["r"]) * min(1.0, dt / 0.8)
            m.set_value(lis["r"])
        flux = row(tx("départs / s :", 18, WHITE), dd, tx("   retours / s :", 18, WHITE), rr, buff=0.12)
        flux.move_to([4.45, 0.2, 0])
        acc_lab = tx("accéléré × 2", 18, SOFT).move_to([-5.3, 2.15, 0])
        st["acc"] = 2.0
        self.p(FadeIn(acc_lab), FadeIn(flux), rt=0.4)
        dd.add_updater(maj_d)
        rr.add_updater(maj_r)
        self.dire("En bas, la pression de la vapeur, calculée comme avant à partir des chocs sur le couvercle.", lire=1.0)
        self.attendre(lambda: mod.t - t0 > 10, 10)
        self.dire("Au début, il part plus de molécules qu'il n'en revient. Mais plus la vapeur est dense, plus il en retombe.",
                  lire=2.4)
        self.attendre(lambda: mod.t - t0 > 32, 20)
        cS = self.carte_def("Équilibre", "autant de départs que de retours : la vapeur ne s'enrichit plus.", PC, [-2.2, 1.75, 0])
        self.dire("La pression de la vapeur ne bouge plus : c'est la pression de vapeur saturante. La vapeur est « saturée ».",
                  lire=2.0)
        self.p(FadeOut(cS), rt=0.4)
        recents = [y for t, y in serie if t > serie[-1][0] - 10] or [st["P"]]
        P_eq = float(np.mean(recents))
        niv = DashedLine(ax.c2p(0, P_eq), ax.c2p(120, P_eq), color=SOFT, stroke_width=1.5, dash_length=0.06)
        self.p(Create(niv), rt=0.4)
        self.dire("Retirons toute la vapeur…", lire=0.6)
        mod.aspirer()
        self.pause(3.0)
        self.dire("Le liquide en refait : la pression revient au même niveau.", lire=0.6)
        self.attendre(lambda: mod.t - t0 > 66, 20)
        self.dire("Ajoutons au contraire beaucoup de vapeur…", lire=0.6)
        mod.injecter(60, 0.18)
        self.pause(3.0)
        self.dire("L'excès retombe dans le liquide : on revient encore au même niveau.", lire=0.6)
        self.attendre(lambda: mod.t - t0 > 92, 20)
        cP = self.carte_def("Pression de vapeur saturante", "fixée par la température seule, quelle que soit la quantité de vapeur au départ.",
                            PC, [-2.2, 1.6, 0])
        gl = self.briller(cP[0], c=PC, force=0.8)
        self.pause(3.0)
        self.p(FadeOut(cP), FadeOut(gl), rt=0.4)
        self.dire("Et si le liquide est plus chaud ? Plus de molécules dépassent l'énergie de liaison : l'équilibre s'établit avec une vapeur plus dense.",
                  lire=0.6)
        mod.bain = 0.20
        self.attendre(lambda: mod.t - t0 > 118, 20)
        mod.marche = False
        self.vider(rt=0.8)

    # ---------------- 5. La loi P_sat(T) : du modèle à l'eau réelle ----------------
    def loi_psat(self):
        self.dire("Le programme refait l'expérience du récipient fermé à neuf températures, et note chaque fois la pression d'équilibre.",
                  lire=1.0)
        ymax = max(max(v) for v in self.psat.values()) * 1.15
        pas_y = 2 if ymax < 12 else 4
        rp = repere((11, 21, 1), (0, ymax, pas_y), 7.2, 4.2, [-1.6, 0.2, 0], r"T\ (\mathrm{u.a.})",
                    r"P_{sat}\ (\mathrm{u.a.})", xnums=[12, 14, 16, 18, 20],
                    ynums=list(range(0, int(ymax) + 1, pas_y)), xticks=list(range(11, 22)),
                    yticks=list(range(0, int(ymax) + 1, pas_y)), fs=20)
        ax = rp[0]
        self.p(FadeIn(rp), rt=0.8)
        legendes = VGroup()
        styles = {10: (FROID, "≈ 60 molécules"), 40: (CHAUD, "≈ 240 molécules"), 320: (PC, "≈ 1 900 molécules")}
        groupes = {}
        for k, n in enumerate((10, 40, 320)):
            c, lab = styles[n]
            pts = VGroup(*[Dot(ax.c2p(100 * T, P), radius=0.07, color=c, sheen_factor=0.3, sheen_direction=UL)
                           for T, P in zip(T_MES, self.psat[n])])
            leg = row(Dot(radius=0.07, color=c), tx(lab, 20, WHITE), buff=0.15)
            leg.move_to([4.7, 1.9 - 0.45 * k, 0]).align_to([3.1, 0, 0], LEFT)
            legendes.add(leg)
            self.p(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.12), FadeIn(leg), rt=1.4)
            groupes[n] = pts
            if n == 10:
                self.dire("Avec peu de molécules, les points sont dispersés : chaque mesure dépend du hasard.", lire=1.6)
            elif n == 40:
                self.dire("Avec plus de molécules, ils se rangent.", lire=0.8)
            else:
                self.dire("Avec beaucoup de molécules, ils dessinent une courbe nette : la loi apparaît.", lire=1.4)
        self.p(groupes[10].animate.set_opacity(0.2), groupes[40].animate.set_opacity(0.2),
               legendes[0].animate.set_opacity(0.3), legendes[1].animate.set_opacity(0.3), rt=0.6)
        courbe = VMobject(stroke_color=PC, stroke_width=3)
        courbe.set_points_smoothly([ax.c2p(100 * T, P) for T, P in zip(T_MES, self.psat[320])])
        self.p(Create(courbe), rt=1.2)
        self.dire("La pression de vapeur saturante croît très vite avec la température : un peu plus chaud, et beaucoup plus de molécules s'échappent.",
                  lire=2.4)
        Pm = self.psat[320]

        def reel(Tc):
            theta = 20 + 80 * (Tc - 12) / 8
            return antoine(theta) / antoine(100) * Pm[-1]
        vraie = DashedVMobject(ax.plot(reel, x_range=[12, 20], color=WHITE, stroke_width=2.5), num_dashes=40)
        lv = row(Line(LEFT * 0.2, RIGHT * 0.2, color=WHITE, stroke_width=2.5), tx("eau réelle (20 à 100 °C)", 20, WHITE), buff=0.15)
        lv.move_to([4.7, 0.55, 0]).align_to(legendes, LEFT)
        note = tx("(échelles ramenées)", 18, SOFT).next_to(lv, DOWN, buff=0.12).align_to(lv, LEFT)
        self.p(Create(vraie), FadeIn(lv), FadeIn(note), rt=1.4)
        self.dire("Superposée à l'eau réelle entre 20 et 100 °C : même allure. Le modèle, avec ses règles simples, retrouve la réalité.",
                  lire=2.6)
        self.dire("Avec $10^{23}$ molécules, les fluctuations deviennent invisibles : c'est pour ça que T et P sont des grandeurs si nettes à notre échelle.",
                  lire=2.6)
        self.vider(rt=0.6)

    # ---------------- 6. L'ébullition et le palier ----------------
    def ebullition(self):
        Pm = self.psat[320]
        T_eb = 0.17
        P_ext = float(np.interp(T_eb, T_MES, Pm))
        ymax = max(Pm) * 1.15
        rp = repere((11, 21, 1), (0, ymax, 2 if ymax < 12 else 4), 4.6, 2.6, [-3.0, 0.45, 0], r"T",
                    r"P_{sat}", xnums=[12, 16, 20], ynums=[0], xticks=list(range(11, 22)),
                    yticks=list(range(0, int(ymax) + 1, 2)), fs=18)
        ax = rp[0]
        courbe = VMobject(stroke_color=PC, stroke_width=3)
        courbe.set_points_smoothly([ax.c2p(100 * T, P) for T, P in zip(T_MES, Pm)])
        self.dire("Et l'ébullition ? Une bulle de vapeur dans le liquide n'est pas écrasée seulement si sa vapeur pousse aussi fort que l'air au-dessus.",
                  lire=0.8)
        self.p(FadeIn(rp), Create(courbe), rt=1.2)
        lext = DashedLine(ax.c2p(11, P_ext), ax.c2p(21, P_ext), color=WHITE, stroke_width=2, dash_length=0.08)
        lab = mx(r"P_{ext}", WHITE, 30).next_to(lext, RIGHT, buff=0.1)
        veb = DashedLine(ax.c2p(100 * T_eb, P_ext), ax.c2p(100 * T_eb, 0), color=TC, stroke_width=2, dash_length=0.07)
        leb = mx(r"T_{eb}", TC, 30).next_to(ax.c2p(100 * T_eb, 0), DOWN, buff=0.35)
        self.p(Create(lext), FadeIn(lab), rt=0.6)
        self.p(Create(veb), FadeIn(leb), rt=0.6)
        self.dire("Les bulles tiennent dès que $P_{sat}(T)$ atteint la pression extérieure : c'est la température d'ébullition.", lire=2.0)
        gP = VGroup(rp, courbe, lext, lab, veb, leb)
        cible = gP.copy().scale(0.6)
        cible.move_to([4.45, 0, 0]).shift(UP * (2.75 - cible.get_top()[1]))
        self.p(Transform(gP, cible), rt=1.0)
        x_g, x_d, y_b, y_h = MURS
        mod = ModeleEau(cols=40, rows=14, a=0.2, x0=-6.0, yb=-1.95, ytop=2.35, E0=0.125, frac=1.0, tours=3, v0=2.2,
                        vides=3, reserve=0, graine=6)
        mod.convection = 0.05
        mod.couvercle, mod.p_sortie, mod.T_eb = False, 0.25, T_eb
        aff = self.afficher(mod, 0.085, Vue(CENTRE))
        aff["st"]["vis"] = 0.0
        self.montrer(aff, couvercle=False)
        air = VGroup(*[Arrow([x, 2.9, 0], [x, 2.45, 0], buff=0, color=SOFT, stroke_width=3, tip_length=0.14,
                             max_tip_length_to_length_ratio=0.4) for x in (-5.0, -2.2, 0.6)])
        lair = mx(r"P_{ext}", WHITE, 26).next_to(air[2], RIGHT, buff=0.1)
        self.p(Create(aff["parois"]), FadeIn(air), FadeIn(lair), rt=1.4)
        chauffe = Rectangle(width=x_d - x_g, height=0.12, stroke_width=0, fill_color=TC, fill_opacity=0.9)
        chauffe.move_to([(x_g + x_d) / 2, y_b - 0.12, 0])
        rpT = repere((0, 50, 10), (10, 20, 2), 3.2, 1.05, [4.45, -0.75, 0], r"t\ (\mathrm{s})", r"T",
                     xnums=[0, 20, 40], ynums=[], xticks=range(0, 51, 10), yticks=[12, 14, 16, 18, 20], fs=18)
        axT = rpT[0]
        lTeb = DashedLine(axT.c2p(0, 100 * T_eb), axT.c2p(50, 100 * T_eb), color=TC, stroke_width=1.5, dash_length=0.06)
        lTebl = mx(r"T_{eb}", TC, 22).next_to(lTeb, LEFT, buff=0.08)
        W0, L0 = mod.W, mod.billets()
        bx, by, hb = 4.15, -2.25, 0.26
        ech = 2.4 / 230.0

        def barre(fn, c, y):
            def f():
                v = max(fn(), 0.0)
                return Rectangle(width=max(0.01, v * ech), height=hb, stroke_width=0, fill_color=c,
                                 fill_opacity=0.9).move_to([bx + max(0.01, v * ech) / 2, y, 0])
            return always_redraw(f)
        b1 = barre(lambda: (mod.W - W0) - (mod.billets() - L0), TC, by + 0.36)
        b2 = barre(lambda: mod.billets() - L0, EC, by)
        lb1 = tx("agitation", 18, TC).next_to([bx, by + 0.36, 0], LEFT, buff=0.1)
        lb2 = tx("liaisons rompues", 18, EC).next_to([bx, by, 0], LEFT, buff=0.1)
        self.dire("Chauffons le fond. L'énergie apportée part dans deux réservoirs : l'agitation (orange) et les liaisons rompues (rose).",
                  lire=0.6)
        self.p(FadeIn(chauffe), FadeIn(rpT), Create(lTeb), FadeIn(lTebl), FadeIn(lb1), FadeIn(lb2), rt=0.8)
        self.add(b1, b2)
        mod.Q = 0.08
        t0 = mod.t
        st = aff["st"]
        trace, pl, serie = self.courbe_temps(lambda: (mod.t - t0, 100 * st["T"]), axT, TC, 50, 20)
        self.add(trace, pl)
        self.attendre(lambda: mod.bulles >= 3, 25)
        self.dire("La température atteint $T_{eb}$ : des bulles naissent au fond et montent (en orange).", lire=2.0)
        t_pal = mod.t - t0
        self.attendre(lambda: mod.t - t0 > t_pal + 8, 10)
        acc = accolade(Line(axT.c2p(max(t_pal - 3, 0), 19.2), axT.c2p(min(mod.t - t0, 50), 19.2)), r"\text{palier}", UP, WHITE, 22)
        self.p(FadeIn(acc), rt=0.5)
        self.dire("Palier : toute l'énergie apportée sert maintenant à arracher des molécules à leurs voisines. La barre rose grandit, l'agitation ne bouge plus.",
                  lire=2.6)
        self.dire("Chauffons deux fois plus fort…", lire=0.6)
        mod.Q = 0.16
        self.p(chauffe.animate.set_fill(opacity=1).stretch(1.6, 1, about_edge=UP), rt=0.4)
        self.attendre(lambda: mod.t - t0 > t_pal + 22, 14)
        self.dire("Deux fois plus de bulles, mais la même température : chauffer plus fort fait bouillir plus vite, pas plus chaud.",
                  lire=2.6)
        cU = self.carte_def("Énergie interne U", "agitation + liaisons. Vaporiser l'augmente à température constante : c'est la chaleur latente. Fonction d'état : elle ne dépend que de l'état présent.",
                            EC, [-2.2, 1.6, 0], w=4.2)
        self.pause(3.6)
        self.p(FadeOut(cU), rt=0.4)
        self.dire("Sous une pression extérieure plus faible (en altitude), la droite $P_{ext}$ descend : l'eau bout à plus basse température.",
                  lire=2.6)
        mod.marche = False
        self.vider(rt=0.8)

    # ---------------- 7. À retenir ----------------
    def retenir(self):
        self.dire("À retenir : chaque grandeur macroscopique a sa raison microscopique.", lire=0.8)
        tm = tx("Échelle macroscopique", 28, WHITE).move_to([-3.4, 2.5, 0])
        tu = tx("Échelle microscopique", 28, WHITE).move_to([3.4, 2.5, 0])
        hl = Line([-6.3, 2.1, 0], [6.3, 2.1, 0], color=SOFT, stroke_width=2)
        vl = Line([0, 2.85, 0], [0, -2.6, 0], color=SOFT, stroke_width=2)
        self.p(Create(hl), Create(vl), FadeIn(tm, lag_ratio=0.1), FadeIn(tu, lag_ratio=0.1), rt=1.0)
        lignes = [
            ("Température", TC, "agitation moyenne des molécules du liquide"),
            ("Pression", PC, "somme des poussées des chocs, par unité de longueur et de temps"),
            ("Chaleur latente", EC, "énergie pour rompre les liaisons hydrogène entre molécules"),
            ("Pression de vapeur saturante", PC, "autant de départs que de retours ; fixée par T"),
            ("Ébullition", WHITE, "les bulles tiennent quand $P_{sat}(T) = P_{ext}$"),
            ("Palier", EC, "l'énergie apportée rompt des liaisons au lieu d'agiter"),
        ]
        groupes = []
        for i, (a, c, b) in enumerate(lignes):
            y = 1.65 - 0.78 * i
            ga = tx(a, 24, c, w=5.6).move_to([-3.4, y, 0])
            gb = (txm(b, 20, WHITE, w=5.9) if "$" in b else tx(b, 20, WHITE, w=5.9)).move_to([3.35, y, 0])
            self.p(FadeIn(ga, shift=RIGHT * 0.15), rt=0.5)
            self.p(FadeIn(gb, lag_ratio=0.05), rt=0.7)
            groupes.append(VGroup(ga, gb))
            self.pause(1.2)
        self.dire("Rien n'est commandé à distance : chaque molécule ne sent que ses voisines. T, P et le palier émergent d'un nombre gigantesque de chocs.",
                  lire=2.6)
        self.p(*[g.animate.set_opacity(0.2) for k, g in enumerate(groupes) if k not in (2, 5)], rt=0.6)
        self.entourer(VGroup(groupes[2], groupes[5]), buff=0.15)
        self.pause(3.0)
        self.effacer_sous_titre()
        self.pause(1.5)
