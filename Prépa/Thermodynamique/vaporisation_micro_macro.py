from manim import *
import math
import numpy as np

# =====================================================================
#  PRÉPA – Thermodynamique : la vaporisation de l'eau, du macroscopique au microscopique.
#  Vidéo autonome sous-titrée, sans son, ≈ 4 min 30 (charte 3B1B v2, style-3b1b.md).
#  Version 2 (pas de calculs : l'intuition). Un modèle animé où chaque molécule porte son énergie (couleur) :
#  1. Le phénomène : la température monte puis reste à 100 °C (palier).
#  2. Deux molécules : à chaque choc, elles se partagent leur énergie au hasard (total constant).
#  3. 60 molécules : répartition des énergies, température = agitation moyenne, seuil de sortie, départs et retours,
#     pression = chocs sur le couvercle, chauffage par le fond (l'énergie monte de proche en proche) ; tout fluctue.
#  4. 560 molécules, mêmes règles : équilibre (autant de départs que de retours), pression de vapeur saturante,
#     retour au même niveau si on retire ou ajoute de la vapeur ; plus chaud → vapeur plus dense.
#  5. Le programme mesure P_sat(T) avec 60, 240 et 1 900 molécules : la loi apparaît, même allure que l'eau réelle.
#  6. Ébullition : bulles quand P_sat(T) = P_ext ; palier fixe même en chauffant plus fort ; énergie interne
#     (agitation + liaisons), fonction d'état.
#  Le modèle est jouet (unités arbitraires) : le dire à l'écran.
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

    def attendre(self, cond, tmax, pas=0.25):
        """Laisse tourner la simulation jusqu'à ce que cond() soit vraie (au plus tmax secondes)."""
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

    def carte_def(self, titre, texte, c, pos):
        """Petite carte « grandeur d'état » : titre coloré + définition microscopique."""
        t1 = tx(titre, 24, c, bold=True)
        t2 = txm(texte, 20, WHITE, w=3.7) if "$" in texte else tx(texte, 20, WHITE, w=3.7)
        g = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        cadre = SurroundingRectangle(g, color=c, buff=0.2, corner_radius=0.12, stroke_width=2)
        cadre.set_fill("#111318", opacity=0.95)
        carte_ = VGroup(cadre, g).move_to(pos)
        self.p(FadeIn(carte_, shift=UP * 0.1), rt=0.6)
        return carte_

    # =================================================================
    #  Affichage d'un modèle : billes colorées par leur énergie, vapeur, chocs sur le couvercle
    # =================================================================
    def afficher(self, mod, rayon, x_g, x_d, y_b, y_h):
        N = len(mod.E)
        rng = np.random.default_rng(11)
        ph = rng.uniform(0, 2 * PI, (N, 2))
        dots = VGroup(*[Dot(radius=rayon, fill_opacity=0) for _ in range(N)]).set_z_index(1)
        etat = dict(T=mod.T(), P=0.0)

        def maj(g, dt):
            mod.avancer(dt * getattr(mod, "acc", 1.0))
            etat["T"] += (mod.T() - etat["T"]) * min(1.0, dt / 1.0)
            etat["P"] = mod.pression(fenetre=3.0)
            T = mod.t
            amp0 = 0.28 * rayon
            for i, d in enumerate(g):
                s = mod.slot[i]
                if s >= 0:
                    amp = min(0.7 * rayon, amp0 * math.sqrt(max(mod.E[i], 0) / 0.15))
                    d.move_to([mod.slot_pos[s, 0] + amp * math.sin(9 * T + ph[i, 0]),
                               mod.slot_pos[s, 1] + amp * math.cos(11 * T + ph[i, 1]), 0])
                    d.set_fill(couleur_E(mod.E[i], mod.ES), opacity=1)
                elif s == -1:
                    d.move_to([mod.pos[i, 0], mod.pos[i, 1], 0])
                    d.set_fill(VAP, opacity=1)
                else:
                    d.set_fill(opacity=max(0.0, d.get_fill_opacity() - 3 * dt))
        dots.add_updater(maj)
        parois = VGroup(Line([x_g, y_h, 0], [x_g, y_b, 0]), Line([x_g, y_b, 0], [x_d, y_b, 0]),
                        Line([x_d, y_b, 0], [x_d, y_h, 0])).set_stroke(SOFT, 3)
        couvercle = Line([x_g - 0.1, y_h, 0], [x_d + 0.1, y_h, 0], color=SOFT, stroke_width=5)
        # éclats des chocs sur le couvercle
        eclats = VGroup(*[Line(ORIGIN, DOWN * 0.22, color=ABSO, stroke_width=3).set_opacity(0) for _ in range(12)])

        def maj_eclats(g, dt):
            recents = [c for c in mod.chocs if mod.t - c[0] < 0.35][-len(g):] if mod.couvercle else []
            for k, l in enumerate(g):
                if k < len(recents):
                    t0, _, x = recents[k]
                    l.put_start_and_end_on([x, y_h - 0.04, 0], [x, y_h - 0.3, 0])
                    l.set_stroke(opacity=1 - (mod.t - t0) / 0.35)
                else:
                    l.set_stroke(opacity=0)
        eclats.add_updater(maj_eclats)
        return dots, parois, couvercle, eclats, etat

    def histogramme(self, mod, x0, y0, w, h, n=12, Emax=1.2):
        """Histogramme en direct des énergies du liquide, avec le seuil de sortie."""
        bw = w / n
        cadre = VGroup(Arrow([x0, y0, 0], [x0 + w + 0.3, y0, 0], buff=0, color="#6B7280", stroke_width=2.5,
                             tip_length=0.14, max_tip_length_to_length_ratio=0.5),
                       Arrow([x0, y0, 0], [x0, y0 + h + 0.25, 0], buff=0, color="#6B7280", stroke_width=2.5,
                             tip_length=0.14, max_tip_length_to_length_ratio=0.5))
        lx = tx("énergie", 18, SOFT).next_to(cadre[0].get_end(), DOWN, buff=0.1).shift(LEFT * 0.35)
        ly = tx("nombre de molécules", 18, SOFT).next_to(cadre[1].get_end(), UP, buff=0.06).align_to(cadre[1], LEFT)
        xs = x0 + w * mod.ES / Emax
        seuil = DashedLine([xs, y0, 0], [xs, y0 + h, 0], color=CHAUD, stroke_width=2, dash_length=0.07)
        ls = tx("seuil", 18, CHAUD).next_to(seuil, UP, buff=0.06)
        barres = VGroup(*[Rectangle(width=bw * 0.86, height=0.01, stroke_width=0, fill_opacity=0.9,
                                    fill_color=couleur_E((k + 0.5) * Emax / n, mod.ES)) for k in range(n)])
        etat = dict(c=np.zeros(n))

        def maj(g, dt):
            m = mod.liquide()
            c, _ = np.histogram(np.minimum(mod.E[m], Emax * 0.999), bins=n, range=(0, Emax))
            etat["c"] += (c - etat["c"]) * min(1.0, dt / 0.3)
            top = max(etat["c"].max(), 1)
            for k, b in enumerate(g):
                hh = max(0.01, h * etat["c"][k] / top)
                b.stretch_to_fit_height(hh)
                b.move_to([x0 + (k + 0.5) * bw, y0 + hh / 2, 0])
        barres.add_updater(maj)
        Tl = Line([x0, y0, 0], [x0, y0 + h * 0.75, 0], color=TC, stroke_width=3)
        lT = mx("T", TC, 30)

        def maj_T(l, dt):
            x = x0 + w * min(mod.T(), Emax) / Emax
            l.put_start_and_end_on([x, y0, 0], [x, y0 + h * 0.75, 0])
        Tl.add_updater(maj_T)
        lT.add_updater(lambda m: m.next_to(Tl, UP, buff=0.05))
        return VGroup(cadre, lx, ly), barres, VGroup(seuil, ls), VGroup(Tl, lT)

    def courbe_temps(self, valeur, ax, couleur, tmax, ymax, pas=0.25):
        """Courbe d'une grandeur en fonction du temps du modèle, avec son point lumineux."""
        serie = []

        def tracer():
            v = valeur()
            if v is not None and (not serie or v[0] - serie[-1][0] > pas):
                serie.append(v)
            pts = [ax.c2p(min(t, tmax), min(y, ymax)) for t, y in serie]
            if len(pts) < 2:
                return VMobject()
            c = VMobject(stroke_color=couleur, stroke_width=3)
            c.set_points_as_corners(pts)
            return c
        trace = always_redraw(tracer)
        pl = point_lumineux(couleur, r=0.05, halo=0.32)
        pl.add_updater(lambda m: m.move_to(ax.c2p(min(serie[-1][0], tmax), min(serie[-1][1], ymax))) if serie else None)
        return trace, pl, serie

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.sous_titre = None
        self.hdr = tx("Prépa · Thermodynamique · la vaporisation de l'eau", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)
        # expériences du récipient fermé faites par le programme (mêmes règles, tailles différentes)
        self.psat = {n: [mesure_psat(n, T, duree=40.0)[0] for T in T_MES] for n in (10, 40, 320)}
        self.phenomene()
        self.deux_molecules()
        self.quelques_molecules()
        self.beaucoup_de_molecules()
        self.loi_psat()
        self.ebullition()
        self.retenir()

    # ---------------- 1. Le phénomène ----------------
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
        bulles = VGroup(*[Circle(radius=0.07, color=WHITE, stroke_width=1.5) for _ in range(9)])
        pos_b = [[-5.3 + 3.4 * ((k * 0.37) % 1), -1.5 + 1.8 * ((k * 0.61) % 1)] for k in range(9)]

        def monter(g, dt):
            for k, b in enumerate(g):
                pos_b[k][1] += (0.9 + 0.3 * (k % 3)) * dt
                if pos_b[k][1] > 0.3:
                    pos_b[k][1] = -1.5
                b.move_to([pos_b[k][0], pos_b[k][1], 0])
        bulles.add_updater(monter)
        self.add(bulles)
        self.p(temps.animate.set_value(10), rt=4.0, rate_func=linear)
        acc = accolade(Line(ax.c2p(5, 100), ax.c2p(10, 100)), r"\text{palier}", UP, WHITE, 32)
        self.p(FadeIn(acc), rt=0.8)
        self.dire("La température monte, puis reste bloquée à 100 °C tant qu'il reste du liquide, alors qu'on chauffe toujours.",
                  lire=2.2)
        self.dire("Que se passe-t-il pour les molécules ? Que veulent dire « température » et « pression » à leur échelle ?",
                  lire=1.6)
        loupe = Square(side_length=0.5, color=ABSO, stroke_width=2).move_to([-3.6, 0.32, 0])
        self.p(Create(loupe), rt=0.7)
        autres = [m for m in self.mobjects if m not in (self.hdr, self.sous_titre, loupe)]
        for m in autres:
            m.clear_updaters()
        grand = Rectangle(width=8.35, height=4.65, color=ABSO, stroke_width=2).move_to([-2.175, 0.125, 0])
        self.p(ReplacementTransform(loupe, grand), *[FadeOut(m) for m in autres], rt=1.8)
        self.p(FadeOut(grand), rt=0.4)

    # ---------------- 2. Deux molécules qui se cognent ----------------
    def deux_molecules(self):
        self.dire("Commençons par deux molécules voisines. Chacune s'agite avec une certaine énergie.", lire=1.0)
        A, B = np.array([-2.2, 0.6, 0]), np.array([0.2, 0.6, 0])
        eA, eB = ValueTracker(0.75), ValueTracker(0.15)
        mA = always_redraw(lambda: Dot(A, radius=0.45, color=couleur_E(eA.get_value())))
        mB = always_redraw(lambda: Dot(B, radius=0.45, color=couleur_E(eB.get_value())))
        base_y, hmax = -1.7, 2.2

        def barre_e(e, x):
            return always_redraw(lambda: Rectangle(width=0.55, height=max(0.02, hmax * e.get_value()), stroke_width=0,
                                                   fill_color=couleur_E(e.get_value()), fill_opacity=0.95)
                                 .move_to([x, base_y + max(0.02, hmax * e.get_value()) / 2, 0]))
        bA, bB = barre_e(eA, 3.2), barre_e(eB, 4.2)
        sol = Line([2.7, base_y, 0], [4.7, base_y, 0], color=SOFT, stroke_width=2)
        lA = mx("A", WHITE, 30).next_to([3.2, base_y, 0], DOWN, buff=0.12)
        lB = mx("B", WHITE, 30).next_to([4.2, base_y, 0], DOWN, buff=0.12)
        titre_b = tx("énergie de chacune", 20, SOFT).move_to([3.7, base_y + hmax + 0.35, 0])
        nA = mx("A", WHITE, 30).next_to(A, DOWN, buff=0.55)
        nB = mx("B", WHITE, 30).next_to(B, DOWN, buff=0.55)
        self.p(FadeIn(mA), FadeIn(mB), FadeIn(nA), FadeIn(nB), FadeIn(sol), FadeIn(bA), FadeIn(bB), FadeIn(lA),
               FadeIn(lB), FadeIn(titre_b), rt=1.0)
        self.dire("À chaque choc, elles se partagent leur énergie au hasard. Le total ne change pas.", lire=0.8)
        tot = eA.get_value() + eB.get_value()
        milieu = (A + B) / 2
        for u in (0.3, 0.85, 0.55, 0.1):
            self.p(Flash(milieu, color=ABSO, line_length=0.25, num_lines=10, flash_radius=0.35), rt=0.4)
            self.p(eA.animate.set_value(u * tot), eB.animate.set_value((1 - u) * tot), rt=0.9)
            self.pause(0.5)
        accT = Brace(Line([2.9, base_y, 0], [2.9, base_y + hmax * tot, 0]), LEFT, buff=0.1, color=SOFT)
        lT = tx("total constant", 18, SOFT).next_to(accT, LEFT, buff=0.1)
        self.p(FadeIn(accT), FadeIn(lT), rt=0.4)
        self.dire("Personne ne décide : l'énergie passe de l'une à l'autre au gré des chocs.", lire=1.6)
        self.vider(rt=0.6)

    # ---------------- 3. Quelques molécules : température, départs, retours ----------------
    def quelques_molecules(self):
        x_g, x_d, y_b, y_h = -6.3, 1.95, -2.2, 2.45
        mod = ModeleEau(cols=12, rows=5, a=0.65, x0=-6.0, yb=-1.95, ytop=2.3, E0=0.23, frac=0.35, tours=1, v0=2.4,
                        vides=2, reserve=0, graine=8)
        mod.dernier_depart = None
        dots, parois, couv, eclats, etat = self.afficher(mod, 0.25, x_g, x_d, y_b, y_h)
        self.p(Create(parois), Create(couv), FadeIn(dots, lag_ratio=0.01), rt=1.4)
        self.add(eclats)
        self.dire("Un peu plus de molécules : 60, dans un récipient fermé. La couleur indique l'énergie de chacune.", lire=1.4)
        axes_h, barres, seuil, ligneT = self.histogramme(mod, 2.75, 0.45, 3.4, 1.7)
        self.p(FadeIn(axes_h), FadeIn(barres), rt=0.6)
        self.dire("À droite, combien de molécules ont chaque énergie : beaucoup de lentes, peu de rapides, et ça bouge sans cesse.",
                  lire=2.6)
        self.p(FadeIn(ligneT), rt=0.5)
        cT = self.carte_def("Température", "l'agitation moyenne des molécules. Une molécule seule n'a pas de température.",
                            TC, [4.45, -1.2, 0])
        self.pause(3.0)
        self.p(FadeOut(cT), FadeIn(seuil), rt=0.5)
        self.dire("Pour quitter le liquide, une molécule de la surface doit dépasser un seuil d'énergie : il faut rompre ses liaisons avec ses voisines.",
                  lire=2.6)
        # départs et retours
        nd = DecimalNumber(0, num_decimal_places=0, font_size=28, color=VAP)
        nr = DecimalNumber(0, num_decimal_places=0, font_size=28, color=FROID)
        d0, r0 = mod.departs, mod.retours
        nd.add_updater(lambda m: m.set_value(mod.departs - d0))
        nr.add_updater(lambda m: m.set_value(mod.retours - r0))
        cpt = VGroup(row(tx("départs :", 22), nd, buff=0.15), row(tx("retours :", 22), nr, buff=0.15))
        cpt.arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([3.6, -0.75, 0])
        self.p(FadeIn(cpt), rt=0.5)
        mod.dernier_depart = None
        self.attendre(lambda: mod.dernier_depart is not None, 8.0)
        suivie = mod.dernier_depart
        if suivie is not None:
            anneau = Circle(radius=0.42, color=ABSO, stroke_width=2.5)
            anneau.add_updater(lambda m: m.move_to([mod.pos[suivie, 0], mod.pos[suivie, 1], 0]))
            self.add(anneau)
        self.dire("Seules les plus rapides de la surface partent (en orange). La vapeur rebondit, et certaines molécules retombent dans le liquide.",
                  lire=4.0)
        if suivie is not None:
            anneau.clear_updaters()
            self.p(FadeOut(anneau), rt=0.3)
        self.dire("Chaque molécule qui part emporte une grosse énergie : le liquide qui reste se refroidit un peu. C'est le froid de l'évaporation.",
                  lire=2.4)
        cP = self.carte_def("Pression", "l'effet moyen des chocs des molécules sur une paroi (les éclats jaunes sur le couvercle).",
                            PC, [4.45, -1.65, 0])
        self.pause(3.0)
        self.p(FadeOut(cP), rt=0.4)
        # chauffage par le fond
        self.dire("Chauffons le fond. Regardez les couleurs : l'énergie monte de proche en proche, par les chocs entre voisines.",
                  lire=0.6)
        chauffe = Rectangle(width=x_d - x_g, height=0.12, stroke_width=0, fill_color=TC, fill_opacity=0.9)
        chauffe.move_to([(x_g + x_d) / 2, y_b - 0.12, 0])
        self.p(FadeIn(chauffe), rt=0.4)
        mod.Q = 0.06
        self.pause(5.0)
        self.dire("La surface ne « sait » rien du fond : elle reçoit seulement des chocs plus énergiques. Plus de molécules franchissent le seuil.",
                  lire=4.0)
        self.dire("Avec si peu de molécules, tout fluctue : le nombre de départs, la température, la pression. Il en faut beaucoup plus.",
                  lire=2.4)
        mod.marche = False
        self.vider(rt=0.8)

    # ---------------- 4. Beaucoup de molécules : l'équilibre et la pression de vapeur saturante ----------------
    def beaucoup_de_molecules(self):
        x_g, x_d, y_b, y_h = -6.3, 1.95, -2.2, 2.45
        mod = ModeleEau(cols=40, rows=14, a=0.2, x0=-6.0, yb=-1.95, ytop=2.35, E0=0.15, frac=1.0, tours=3, v0=2.2,
                        vides=6, reserve=200, graine=4)
        mod.convection = 0.05
        mod.bain, mod.bain_global = 0.18, True
        self.dire("Mêmes règles, mais 560 molécules. Le programme fait exactement les mêmes calculs, il y a juste plus de billes.",
                  lire=0.8)
        dots, parois, couv, eclats, etat = self.afficher(mod, 0.085, x_g, x_d, y_b, y_h)
        self.p(Create(parois), Create(couv), FadeIn(dots, lag_ratio=0.001), rt=1.4)
        self.add(eclats)
        axes_h, barres, seuil, ligneT = self.histogramme(mod, 2.75, 0.75, 3.4, 1.45)
        self.p(FadeIn(axes_h), FadeIn(barres), FadeIn(seuil), FadeIn(ligneT), rt=0.6)
        self.dire("La répartition des énergies devient nette et stable : la température est bien définie. On maintient le liquide à cette température.",
                  lire=2.0)
        # pression en fonction du temps
        rp = repere((0, 120, 20), (0, 8, 2), 3.2, 1.35, [4.45, -1.2, 0], r"t\ (\mathrm{s})", r"P_{vap}",
                    xnums=[0, 60, 120], ynums=[0, 4, 8], xticks=range(0, 121, 20), yticks=range(0, 9, 2), fs=18)
        ax = rp[0]
        t0 = mod.t
        trace, pl, serie = self.courbe_temps(lambda: (mod.t - t0, etat["P"]), ax, PC, 120, 8)
        self.p(FadeIn(rp), rt=0.5)
        self.add(trace, pl)
        acc_lab = tx("accéléré × 2", 18, SOFT).move_to([-5.3, 2.15, 0])
        mod.acc = 2.0
        self.p(FadeIn(acc_lab), rt=0.3)
        self.dire("En bas, la pression de la vapeur, mesurée par ses chocs sur le couvercle.", lire=1.0)
        self.attendre(lambda: mod.t - t0 > 10, 10)
        self.dire("Au début, il part plus de molécules qu'il n'en revient. Mais plus la vapeur est dense, plus il en retombe.",
                  lire=2.4)
        self.attendre(lambda: mod.t - t0 > 32, 20)
        cS = self.carte_def("Équilibre", "autant de départs que de retours : la vapeur ne s'enrichit plus.", PC, [-2.2, 1.75, 0])
        self.dire("La pression de la vapeur ne bouge plus : c'est la pression de vapeur saturante. La vapeur est « saturée ».",
                  lire=2.0)
        self.p(FadeOut(cS), rt=0.4)
        recents = [y for t, y in serie if t > serie[-1][0] - 10] or [etat["P"]]
        P_eq = float(np.mean(recents))
        niv = DashedLine(ax.c2p(0, P_eq), ax.c2p(120, P_eq), color=SOFT, stroke_width=1.5, dash_length=0.06)
        self.p(Create(niv), rt=0.4)
        # perturbations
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
        self.pause(3.2)
        self.p(FadeOut(cP), rt=0.4)
        self.dire("Et si le liquide est plus chaud ? Plus de molécules franchissent le seuil : l'équilibre s'établit avec une vapeur plus dense.",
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
        rp = repere((0.11, 0.21, 0.01), (0, ymax, pas_y), 7.2, 4.2, [-1.6, 0.2, 0], r"T\ (\mathrm{u.a.})",
                    r"P_{sat}\ (\mathrm{u.a.})", xnums=[0.12, 0.14, 0.16, 0.18, 0.2],
                    ynums=list(range(0, int(ymax) + 1, pas_y)), xticks=[0.11 + 0.01 * k for k in range(11)],
                    yticks=list(range(0, int(ymax) + 1, pas_y)), fs=20)
        ax = rp[0]
        self.p(FadeIn(rp), rt=0.8)
        legendes = VGroup()
        styles = {10: (FROID, "≈ 60 molécules"), 40: (CHAUD, "≈ 240 molécules"),
                  320: (PC, "≈ 1 900 molécules")}
        groupes = {}
        for k, n in enumerate((10, 40, 320)):
            c, lab = styles[n]
            pts = VGroup(*[Dot(ax.c2p(T, P), radius=0.07 if n < 320 else 0.075, color=c)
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
        courbe.set_points_smoothly([ax.c2p(T, P) for T, P in zip(T_MES, self.psat[320])])
        self.p(Create(courbe), rt=1.2)
        self.dire("La pression de vapeur saturante croît très vite avec la température : chaque degré de plus fait franchir le seuil à beaucoup plus de molécules.",
                  lire=2.4)
        # comparaison avec l'eau réelle, échelles ramenées l'une sur l'autre
        Pm = self.psat[320]

        def reel(T):
            theta = 20 + 80 * (T - 0.12) / 0.08
            return antoine(theta) / antoine(100) * Pm[-1]
        vraie = ax.plot(reel, x_range=[0.12, 0.2], color=WHITE, stroke_width=2.5)
        vraie = DashedVMobject(vraie, num_dashes=40)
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
        # la courbe et la pression extérieure
        ymax = max(Pm) * 1.15
        rp = repere((0.11, 0.21, 0.01), (0, ymax, 2 if ymax < 12 else 4), 4.6, 2.6, [-3.0, 0.45, 0], r"T",
                    r"P_{sat}", xnums=[0.12, 0.16, 0.2], ynums=[0], xticks=[0.11 + 0.01 * k for k in range(11)],
                    yticks=list(range(0, int(ymax) + 1, 2)), fs=18)
        ax = rp[0]
        courbe = VMobject(stroke_color=PC, stroke_width=3)
        courbe.set_points_smoothly([ax.c2p(T, P) for T, P in zip(T_MES, Pm)])
        self.dire("Et l'ébullition ? Dans le liquide, une bulle de vapeur n'est pas écrasée seulement si sa vapeur pousse aussi fort que l'air au-dessus.",
                  lire=0.8)
        self.p(FadeIn(rp), Create(courbe), rt=1.2)
        lext = DashedLine(ax.c2p(0.11, P_ext), ax.c2p(0.21, P_ext), color=WHITE, stroke_width=2, dash_length=0.08)
        lab = mx(r"P_{ext}", WHITE, 30).next_to(lext, RIGHT, buff=0.1)
        veb = DashedLine(ax.c2p(T_eb, P_ext), ax.c2p(T_eb, 0), color=TC, stroke_width=2, dash_length=0.07)
        leb = mx(r"T_{eb}", TC, 30).next_to(ax.c2p(T_eb, 0), DOWN, buff=0.35)
        self.p(Create(lext), FadeIn(lab), rt=0.6)
        self.p(Create(veb), FadeIn(leb), rt=0.6)
        self.dire("Les bulles tiennent dès que $P_{sat}(T)$ atteint la pression extérieure : c'est la température d'ébullition.", lire=2.0)
        gP = VGroup(rp, courbe, lext, lab, veb, leb)
        cible = gP.copy().scale(0.6)
        cible.move_to([4.45, 0, 0]).shift(UP * (2.75 - cible.get_top()[1]))
        self.p(Transform(gP, cible), rt=1.0)
        # le modèle chauffé, récipient ouvert sous l'air
        x_g, x_d, y_b, y_h = -6.3, 1.95, -2.2, 2.45
        mod = ModeleEau(cols=40, rows=14, a=0.2, x0=-6.0, yb=-1.95, ytop=2.35, E0=0.125, frac=1.0, tours=3, v0=2.2,
                        vides=3, reserve=0, graine=6)
        mod.convection = 0.05
        mod.couvercle, mod.p_sortie, mod.T_eb = False, 0.25, T_eb
        dots, parois, couv, eclats, etat = self.afficher(mod, 0.085, x_g, x_d, y_b, y_h)
        air = VGroup(*[Arrow([x, 2.9, 0], [x, 2.45, 0], buff=0, color=SOFT, stroke_width=3, tip_length=0.14,
                             max_tip_length_to_length_ratio=0.4) for x in (-5.0, -2.2, 0.6)])
        lair = mx(r"P_{ext}", WHITE, 26).next_to(air[2], RIGHT, buff=0.1)
        self.p(Create(parois), FadeIn(dots, lag_ratio=0.001), FadeIn(air), FadeIn(lair), rt=1.4)
        chauffe = Rectangle(width=x_d - x_g, height=0.12, stroke_width=0, fill_color=TC, fill_opacity=0.9)
        chauffe.move_to([(x_g + x_d) / 2, y_b - 0.12, 0])
        # courbe T(t)
        rpT = repere((0, 50, 10), (0.1, 0.2, 0.02), 3.2, 1.05, [4.45, -0.75, 0], r"t\ (\mathrm{s})", r"T",
                     xnums=[0, 20, 40], ynums=[], xticks=range(0, 51, 10), yticks=[0.12, 0.14, 0.16, 0.18, 0.2], fs=18)
        axT = rpT[0]
        lTeb = DashedLine(axT.c2p(0, T_eb), axT.c2p(50, T_eb), color=TC, stroke_width=1.5, dash_length=0.06)
        lTebl = mx(r"T_{eb}", TC, 22).next_to(lTeb, LEFT, buff=0.08)
        # barres d'énergie
        W0, L0 = mod.W, mod.billets()
        bx, by, hb = 4.15, -2.25, 0.26
        echelle = [None]

        def barre(fn, c, y):
            def f():
                v = max(fn(), 0.0)
                if echelle[0] is None:
                    echelle[0] = 2.4 / 230.0
                return Rectangle(width=max(0.01, v * echelle[0]), height=hb, stroke_width=0, fill_color=c,
                                 fill_opacity=0.9).move_to([bx + max(0.01, v * echelle[0]) / 2, y, 0])
            return always_redraw(f)
        b1 = barre(lambda: (mod.W - W0) - (mod.billets() - L0), TC, by + 0.36)
        b2 = barre(lambda: mod.billets() - L0, EC, by)
        lb1 = tx("agitation", 18, TC).next_to([bx, by + 0.36, 0], LEFT, buff=0.1)
        lb2 = tx("liaisons rompues", 18, EC).next_to([bx, by, 0], LEFT, buff=0.1)
        self.dire("Chauffons le fond. L'énergie apportée se partage en deux : de l'agitation (la température monte) et des liaisons rompues (des molécules partent).",
                  lire=0.6)
        self.p(FadeIn(chauffe), FadeIn(rpT), Create(lTeb), FadeIn(lTebl), FadeIn(lb1), FadeIn(lb2), rt=0.8)
        self.add(b1, b2)
        mod.Q = 0.08
        t0 = mod.t
        trace, pl, serie = self.courbe_temps(lambda: (mod.t - t0, etat["T"]), axT, TC, 50, 0.2)
        self.add(trace, pl)
        self.attendre(lambda: mod.bulles >= 3, 25)
        self.dire("La température atteint $T_{eb}$ : des bulles naissent au fond et montent (en orange).", lire=2.0)
        t_pal = mod.t - t0
        self.attendre(lambda: mod.t - t0 > t_pal + 8, 10)
        acc = accolade(Line(axT.c2p(max(t_pal - 3, 0), 0.192), axT.c2p(min(mod.t - t0, 50), 0.192)), r"\text{palier}", UP, WHITE, 22)
        self.p(FadeIn(acc), rt=0.5)
        self.dire("Palier : toute l'énergie apportée sert maintenant à rompre des liaisons. La barre rose grandit, l'agitation ne bouge plus.",
                  lire=2.6)
        self.dire("Chauffons deux fois plus fort…", lire=0.6)
        mod.Q = 0.16
        self.p(chauffe.animate.set_fill(opacity=1).stretch(1.6, 1, about_edge=UP), rt=0.4)
        self.attendre(lambda: mod.t - t0 > t_pal + 22, 14)
        self.dire("Deux fois plus de bulles, mais la même température : chauffer plus fort fait bouillir plus vite, pas plus chaud.",
                  lire=2.6)
        cU = self.carte_def("Énergie interne U", "agitation + liaisons. Fonction d'état : elle ne dépend que de l'état présent, pas du chemin suivi.",
                            EC, [-2.2, 1.7, 0])
        self.pause(3.4)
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
        vl = Line([0, 2.85, 0], [0, -2.35, 0], color=SOFT, stroke_width=2)
        self.p(Create(hl), Create(vl), FadeIn(tm, lag_ratio=0.1), FadeIn(tu, lag_ratio=0.1), rt=1.0)
        lignes = [
            ("Température", TC, "agitation moyenne (sur beaucoup de molécules)"),
            ("Pression", PC, "effet moyen des chocs sur les parois"),
            ("Pression de vapeur saturante", PC, "autant de départs que de retours ; fixée par T"),
            ("Ébullition", WHITE, "les bulles tiennent quand $P_{sat}(T) = P_{ext}$"),
            ("Palier", EC, "l'énergie apportée sert à rompre des liaisons"),
        ]
        groupes = []
        for i, (a, c, b) in enumerate(lignes):
            y = 1.6 - 0.88 * i
            ga = tx(a, 24, c, w=5.6).move_to([-3.4, y, 0])
            gb = (txm(b, 20, WHITE, w=5.8) if "$" in b else tx(b, 20, WHITE, w=5.8)).move_to([3.35, y, 0])
            self.p(FadeIn(ga, shift=RIGHT * 0.15), rt=0.5)
            self.p(FadeIn(gb, lag_ratio=0.05), rt=0.7)
            groupes.append(VGroup(ga, gb))
            self.pause(1.2)
        self.dire("Rien n'est commandé à distance : chaque molécule ne sent que ses voisines. T, P et le palier émergent de milliards de chocs.",
                  lire=2.6)
        self.p(*[g.animate.set_opacity(0.2) for k, g in enumerate(groupes) if k not in (2, 4)], rt=0.6)
        self.entourer(VGroup(groupes[2], groupes[4]), buff=0.15)
        self.pause(3.0)
        self.effacer_sous_titre()
        self.pause(1.5)
