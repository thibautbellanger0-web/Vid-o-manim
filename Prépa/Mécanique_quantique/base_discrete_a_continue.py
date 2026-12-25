# =====================================================================
#  PRÉPA – Mécanique quantique : passer d'une base discrète à une base continue.
#  (Passage du livre : Cohen-Tannoudji, tome I, chap. II, § A-3.)
#  Vidéo autonome sous-titrée, sans son. Une seule scène continue : la boîte en haut, l'axe des p en bas,
#  au même endroit du début à la fin ; un compteur affiche L et Δp.
#  1. La question : une impulsion n'est pas un numéro.
#  2. La boîte de longueur L = 4π : axes numérotés, de longueur 1, dans F.
#  3. Pourquoi agrandir : hors de la boîte, la somme donne une copie de ψ tous les L.
#  4. Les axes se resserrent et les coordonnées c_n s'écrasent (échelle verticale FIXE, comme dans la partie 5).
#  5. PLAN CLÉ : compter par unité de p. c_n/√Δp garde sa hauteur ; la somme devient une intégrale.
#  6. Le prix à payer : le Kronecker divisé par Δp devient un pic d'aire 1 ; v_p sort de F.
#  7. La transformée de Fourier : la liste des coordonnées de ψ sur les ondes planes.
#  8. Bilan en deux colonnes.
#  Fonction unique : ψ(x) = π^(-1/4) exp(-x²/2). Dessins avec ħ = 1, formules avec ħ. L = 4π, 8π, 16π, 32π.
#  Couleurs (un objet garde la sienne du discret au continu) : ψ blanc ; ondes u_n puis v_p bleu ;
#  c_n puis ψ̄(p) orange ; Δp puis dp vert ; Kronecker puis pic violet ; idée fausse rouge barré.
#  Jaune : mises en évidence. Une seule classe Scene.
# =====================================================================
from manim import *
import math
import numpy as np

config.background_color = "#111318"
if config.frame_rate < 30:
    config.frame_rate = 30
config.tex_template.add_to_preamble(r"\usepackage{mathrsfs}")

# ---------- Couleurs ----------
PSI = WHITE          # l'état ψ
ONDE = "#58C4DD"     # ondes u_n, puis v_p
COORD = "#FF862F"    # coordonnées c_n, puis ψ̄(p)
DP = "#83C167"       # écart Δp, puis dp
KRO = "#C77DFF"      # Kronecker, puis pic δ
FAUX = "#FF5555"     # idée fausse
ABSO = "#F4D03F"     # mises en évidence
SOFT = "#9AA0A6"
GRILLE = "#6B7280"
LUEUR = "#FFB86B"
POLICE = "Liberation Sans"

# ---------- Géométrie : la boîte en haut, l'axe des p en bas ----------
XC = -2.05           # centre commun aux deux graphes
XG, XD = -6.1, 1.95  # bords des deux graphes
HX = 3.95            # demi-largeur du graphe du haut
YB = 1.35            # zéro vertical du graphe du haut
YX = 0.50            # axe des x (sous les ondes)
YH = 2.72            # haut de la boîte
EX = 1.75            # échelle verticale du graphe du haut
YP = -1.72           # axe des p
EP = 2.0             # échelle verticale du graphe du bas (FIXE dans les parties 4 et 5)
SP = 1.25            # unités d'écran par unité de p
PM = 3.05            # plus grande impulsion dessinée
XPAN = 4.85          # centre du panneau de droite

PB = r"\overline\psi"
FF = r"\mathscr F"
RDP = r"\sqrt{\Delta p}"


def psi(x):
    return math.pi ** -0.25 * math.exp(-x * x / 2)


psib = psi           # même formule pour ψ̄(p) quand ħ = 1


# =====================================================================
#  Outils d'écriture
# =====================================================================
def tx(s, fs=26, c=WHITE, w=13.2, bold=False):
    t = Text(s, font_size=fs, color=c, font=POLICE, weight=BOLD if bold else NORMAL, line_spacing=0.9)
    return ajuster(t, w)


def ajuster(m, w=13.2, h=None):
    if m.width > w:
        m.scale_to_fit_width(w)
    if h is not None and m.height > h:
        m.scale_to_fit_height(h)
    return m


_CACHE = {}


def mo(tex, c=WHITE, fs=40):
    """Morceau de formule posé sur l'axe mathématique (y = 0 à la hauteur du signe =)."""
    cle = (tex, fs)
    if cle not in _CACHE:
        m = MathTex("(", tex, font_size=fs)
        y = m[0].get_center()[1]
        g = VGroup(*[x for x in m[1].get_family() if x.has_points()])
        g.shift(DOWN * y + LEFT * g.get_left()[0])
        _CACHE[cle] = g
    g = _CACHE[cle].copy().set_color(c)
    g.bloc = tex
    return g


def fr(n, d, c=WHITE, fs=40):
    """Fraction : [0] numérateur, [1] barre (sur l'axe mathématique), [2] dénominateur. n et d : (tex, couleur)."""
    N = n if isinstance(n, Mobject) else mo(n[0], n[1], fs)
    D = d if isinstance(d, Mobject) else mo(d[0], d[1], fs)
    b = Line(LEFT, RIGHT, color=c, stroke_width=fs / 16).set_width(max(N.width, D.width) + 0.14)
    N.next_to(b, UP, buff=0.0023 * fs)
    D.next_to(b, DOWN, buff=0.0023 * fs)
    return VGroup(N, b, D)


def fl(*items, fs=40, buff=None):
    """Formule en morceaux colorés, alignés sur l'axe mathématique. item : texte (blanc), (texte, couleur),
    objet déjà aligné, ou nombre (écart supplémentaire)."""
    buff = 0.0032 * fs if buff is None else buff
    g, x = VGroup(), 0.0
    for it in items:
        if isinstance(it, (int, float)):
            x += it
            continue
        m = it if isinstance(it, Mobject) else (mo(it, WHITE, fs) if isinstance(it, str) else mo(it[0], it[1], fs))
        m.shift(RIGHT * (x - m.get_left()[0]))
        x = m.get_right()[0] + buff
        g.add(m)
    return g


def nb(v, dec=3, c=WHITE, fs=30):
    """Nombre avec une virgule décimale, chiffres alignés (rapide : les chiffres sont gardés en mémoire)."""
    g, x = VGroup(), 0.0
    for ch in ("%.*f" % (dec, v)).replace(".", ","):
        m = mo("{,}" if ch == "," else ch, c, fs)
        m.shift(RIGHT * x)
        x += m.width + 0.0007 * fs + (0.0004 * fs if ch == "1" else 0)
        g.add(m)
    g.bloc = "%.*f" % (dec, v)
    return g


def ligne(s, fs=25, c=WHITE, w=12.6):
    """Ligne de texte avec formules entre $…$, texte et formules posés sur la même ligne de base."""
    g, x = VGroup(), 0.0
    for k, m in enumerate(s.split("$")):
        if not m.strip():
            continue
        if k % 2:
            t = MathTex("H", "\\textstyle " + m, font_size=fs * 1.42, color=c)
            y0, bloc = t[0].get_bottom()[1], VGroup(*[a for a in t[1].get_family() if a.has_points()])
        else:
            t = Text("H " + m.strip(), font_size=fs, color=c, font=POLICE)
            y0, bloc = t[0].get_bottom()[1], VGroup(*t[1:])
        if len(g):
            x += 0.03 if m[0] in ",.)" else 0.11
        bloc.shift(DOWN * y0 + RIGHT * (x - bloc.get_left()[0]))
        x = bloc.get_right()[0]
        g.add(bloc)
    g.bloc = s
    return ajuster(g, w)


def contour(m, w=5):
    m.set_stroke("#111318", width=w, background=True)
    return m


def courbe(f, xs, c, sw):
    """Courbe lisse passant par les points (x, f(x)) déjà en unités d'écran."""
    m = VMobject(stroke_color=c, stroke_width=sw)
    m.set_points_smoothly([[x, f(x), 0] for x in xs])
    return m


def fleche(a, b, c=GRILLE, sw=2.5, tip=0.16):
    return Arrow(a, b, buff=0, color=c, stroke_width=sw, tip_length=tip, max_tip_length_to_length_ratio=0.5,
                 max_stroke_width_to_length_ratio=50)


def suivre(m, construire):
    """Reconstruit m à chaque image. Les anciens morceaux sont vidés : sinon Manim, qui dresse la liste des objets
    mobiles au début de l'animation, continuerait à les dessiner (état précédent figé sous le nouveau)."""
    def maj(g):
        for x in g.get_family()[1:]:
            x.points = np.zeros((0, 3))
        g.submobjects = list(construire().submobjects)
    m.add_updater(maj)
    return maj


def point_lumineux(c=ABSO, r=0.06, halo=0.36, n=9):
    d = VGroup(*[Circle(radius=halo * (k + 1) / n, stroke_width=0, fill_color=c,
                        fill_opacity=min(0.9, 2.4 / (k + 2) ** 2)) for k in range(n)])
    return VGroup(d, Dot(radius=r, color=c))


# =====================================================================
class BaseContinue(Scene):
    TITRE = "Prépa · Mécanique quantique"

    # ---------------- Horloge, sous-titres, gestes ----------------
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def pause(self, d):
        if d > 0.02:
            self.wait(d)
            self.t += d

    def fini(self, marge=0.3):
        """Attend que le sous-titre courant ait pu être lu."""
        self.pause(self.libre + marge - self.t)

    def dire(self, s, lire=None):
        """Sous-titre (coupé en deux lignes s'il est long). Les animations qui suivent se jouent pendant la lecture."""
        self.fini()
        brut = s.replace("$", "")
        if ligne(s, w=99).width > 11.2:
            dedans, coupes = False, []
            for k, ch in enumerate(s):
                if ch == "$":
                    dedans = not dedans
                elif ch == " " and not dedans and s[k + 1] not in ":;!?»=" and s[k - 1] not in "«=":
                    coupes.append(k)
            tout = ligne(s, w=99).width
            k = min(coupes, key=lambda c: abs(ligne(s[:c], w=99).width - tout / 2) - (1.7 if s[c - 1] in ".:?;" else 0.5 if s[c - 1] == "," else 0))
            t = VGroup(ligne(s[:k]), ligne(s[k + 1:]))
            t[1].next_to(t[0], DOWN, buff=0.13)
            t[1].set_x(t[0].get_x())
        else:
            t = VGroup(ligne(s))
        fond = SurroundingRectangle(t, color=SOFT, buff=0.17, corner_radius=0.12, stroke_width=1.2)
        fond.set_fill("#1B1F27", opacity=0.92)
        g = VGroup(fond, t).set_x(0).to_edge(DOWN, buff=0.4).set_z_index(10)
        anims = [FadeIn(g, shift=UP * 0.12)]
        if self.st is not None:
            anims.append(FadeOut(self.st, shift=UP * 0.12))
        self.journal.append((self.t, s))
        self.p(*anims, rt=0.5)
        self.st = g
        self.libre = self.t + (max(2.0, 0.058 * len(brut)) if lire is None else lire)

    def partie(self, s):
        t = tx(s, 19, "#E6E8EB", bold=True)
        r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=0.42,
                             stroke_width=0, fill_color="#2A2F38", fill_opacity=1)
        chip = VGroup(r, t.move_to(r)).next_to(self.hdr, RIGHT, buff=0.3)
        self.journal.append((max(self.t, self.libre + 0.3), "## " + s))
        self.fini()
        if self.chip is None:
            self.p(FadeIn(chip, shift=LEFT * 0.2), rt=0.5)
        else:
            self.p(FadeOut(self.chip), FadeIn(chip, shift=LEFT * 0.2), rt=0.5)
        self.chip = chip

    def entourer(self, m, c=ABSO, rt=0.6, buff=0.12):
        r = SurroundingRectangle(m, color=c, buff=buff, stroke_width=2)
        self.p(Create(r), rt=rt)
        return r

    def briller(self, m, rt=0.8):
        """Surbrillance du résultat : lueur ambre qui pulse derrière m."""
        g = VGroup()
        for i in range(4, 0, -1):
            cp = m.copy().set_fill(opacity=0).set_stroke(LUEUR, width=5 * i, opacity=0.13 / i ** 0.6)
            g.add(cp)
        g.set_z_index(-1)
        base = [x.get_family()[-1].get_stroke_opacity() for x in g]
        h = [0.0]

        def pulser(x, dt):
            h[0] += dt
            for y, b in zip(x, base):
                y.set_stroke(opacity=b * (0.75 + 0.25 * math.sin(2.6 * h[0])))
        g.add_updater(pulser)
        self.p(FadeIn(g), rt=rt)
        return g

    # ---------------- Objets « vivants » : reconstruits seulement pendant qu'un paramètre bouge ----------------
    def montre(self, *noms):
        """Animations d'apparition d'objets vivants, dans leur état actuel."""
        out = []
        for n in noms:
            self.v[n] = getattr(self, "b_" + n)()
            out.append(FadeIn(self.v[n]))
        return out

    def cache(self, *noms):
        return [FadeOut(self.v.pop(n)) for n in noms if n in self.v]

    def bouger(self, *anims, rt=3.0, **kw):
        """Joue des animations de paramètres ; tous les objets vivants suivent."""
        fs = {n: suivre(m, getattr(self, "b_" + n)) for n, m in self.v.items()}
        self.p(*anims, rt=rt, **kw)
        for n, f in fs.items():
            self.v[n].remove_updater(f)
            f(self.v[n])

    def grandir(self, k, rt=3.0, *extra):
        """Fait passer la boîte à L = k π (k = 4, 8, 16, 32)."""
        self.bouger(self.lg.animate.set_value(math.log2(k / 4)), *extra, rt=rt)

    def L(self):
        return 4 * math.pi * 2 ** self.lg.get_value()

    def dp(self):
        return 2 * math.pi / self.L()

    def xe(self, x):
        return XC + HX * x / self.W.get_value()

    @staticmethod
    def xp(p):
        return XC + SP * p

    # ---- compteur
    def b_compteur(self):
        k = self.L() / math.pi
        fs, y = 32, 3.24
        exact = {4: "1/2", 8: "1/4", 16: "1/8", 32: "1/16"}
        if abs(k - round(k)) < 1e-6 and round(k) in exact:
            a = fl("L", "=", str(round(k)) + r"\pi", fs=fs)
            b = fl((r"\Delta p", DP), ("=", DP), (exact[round(k)], DP), fs=fs)
        else:
            a = fl("L", "=", nb(k, 1, WHITE, fs), r"\pi", fs=fs, buff=0.08)
            b = fl((r"\Delta p", DP), ("=", DP), nb(self.dp(), 3, DP, fs), fs=fs)
        return VGroup(a.shift([3.45, y, 0]), b.shift([5.12, y, 0]))

    # ---- graphe du haut
    def b_murs(self):
        a = self.L() / 2
        x1, x2 = max(self.xe(-a), XC - HX), min(self.xe(a), XC + HX)
        g = VGroup(Rectangle(width=x2 - x1, height=YH - YX, stroke_width=0, fill_color=WHITE, fill_opacity=0.05)
                   .move_to([(x1 + x2) / 2, (YH + YX) / 2, 0]))
        if a <= self.W.get_value() * 1.001:
            for x in (x1, x2):
                g.add(Line([x, YX, 0], [x, YH, 0], color="#C8CDD5", stroke_width=3))
        return g

    def b_nbx(self):
        W = self.W.get_value()
        pas = 2 if W < 14 else (10 if W < 38 else 20)
        g = VGroup()
        for k in range(-int(W / pas), int(W / pas) + 1):
            x = self.xe(k * pas)
            g.add(Line([x, YX - 0.05, 0], [x, YX + 0.05, 0], color=GRILLE, stroke_width=2))
            g.add(mo(str(k * pas) if k >= 0 else "{-}%d" % (-k * pas), SOFT, 22).move_to([x, YX - 0.19, 0]))
        return g

    def b_psi(self):
        g = VGroup(self.bosse(0, PSI, 5))
        a = min(self.L() / 2, self.W.get_value())
        for s in (-1, 1):
            if a > 6.0:
                g.add(Line([self.xe(6.0 * s), YB, 0], [self.xe(a * s), YB, 0], color=PSI, stroke_width=5))
        g.add(self.nom_h(("\\psi(x)", PSI)))
        return g

    @staticmethod
    def nom_h(*items, fs=28):
        """Nom de la grandeur portée par l'axe vertical du haut, au bout de la flèche."""
        return fl(*items, fs=fs).move_to([XG + 0.2, 2.92, 0], aligned_edge=LEFT)

    def bosse(self, x0, c, sw):
        W = self.W.get_value()
        d = min(6.0, W)
        us = [XC + HX * (x0 + d * (2 * i / 80 - 1)) / W for i in range(81)]
        us = [u for u in us if XC - HX <= u <= XC + HX]
        b = VGroup()
        if len(us) > 3:
            b.add(courbe(lambda u: YB + EX * psi((u - XC) * W / HX - x0), us, c, sw))
        return b

    def b_somme(self):
        """Σ c_n u_n(x) sur tout l'axe : périodique, une copie de ψ tous les L."""
        W, L = self.W.get_value(), self.L()
        g = VGroup()
        coul = interpolate_color(ManimColor(WHITE), ManimColor(FAUX), self.rouge.get_value())
        plat = interpolate_color(coul, ManimColor(WHITE), min(1.0, max(0.0, (L - 12.6) / 10)))
        K = int((W + 6) / L) + 1
        for k in range(-K, K + 1):
            g.add(self.bosse(k * L, PSI if k == 0 else coul, 5 if k == 0 else 3.5))
        for k in range(-K, K):                     # raccords à zéro entre deux bosses
            u1, u2 = self.xe(k * L + 6), self.xe((k + 1) * L - 6)
            u1, u2 = max(u1, XC - HX), min(u2, XC + HX)
            if u2 > u1 + 0.01:
                m = min(max(self.xe((k + 0.5) * L), u1), u2)
                for a, b, dedans in ((u1, m, k == 0), (m, u2, k == -1)):
                    if b > a + 0.01:
                        g.add(Line([a, YB, 0], [b, YB, 0], color=PSI if dedans else plat, stroke_width=5 if dedans else 3.5))
        g.add(self.nom_h("\\textstyle\\sum_n", ("c_n", COORD), ("u_n(x)", ONDE), fs=26))
        return g

    def b_onde(self):
        """Partie réelle d'une onde de la boîte, de hauteur self.hauteur et d'impulsion self.imp."""
        a = min(self.L() / 2, self.W.get_value())
        u1, u2 = self.xe(-a), self.xe(a)
        W, q, h = self.W.get_value(), self.imp, self.hauteur
        n = max(40, int(14 * abs(q) * a / math.pi * 2))
        us = [u1 + (u2 - u1) * i / n for i in range(n + 1)]
        return VGroup(courbe(lambda u: YB + EX * h * math.cos(q * (u - XC) * W / HX), us, ONDE, 3))

    # ---- graphe du bas
    def fondu(self, q):
        return max(0.0, min(1.0, (PM + 0.02 - abs(q)) / 0.35))

    def b_traits(self):
        d = self.dp()
        g = VGroup()
        for n in range(-int(PM / d), int(PM / d) + 1):
            x = self.xp(n * d)
            g.add(Line([x, YP - 0.09, 0], [x, YP + 0.09, 0], color=ONDE, stroke_width=3 if d > 0.1 else 2,
                       stroke_opacity=self.fondu(n * d)))
        return g

    def b_barres(self):
        """Barres c_n (m = 0), qui deviennent des rectangles de largeur Δp et de hauteur c_n/√Δp (m = 1) ;
        q = 1 : hauteurs au carré."""
        d, m, q = self.dp(), self.m.get_value(), self.q.get_value()
        w = (1 - m) * min(0.15, 0.5 * d * SP) + m * d * SP
        g = VGroup()
        for n in range(-int(PM / d), int(PM / d) + 1):
            h = psib(n * d) * math.sqrt(d) * d ** (-m / 2)
            h = (1 - q) * h + q * h * h
            if h < 0.002:
                continue
            g.add(Rectangle(width=w, height=EP * h, stroke_color=COORD, stroke_width=1.2 * m, fill_color=COORD,
                            fill_opacity=(0.9 - 0.45 * m)).move_to([self.xp(n * d), YP + EP * h / 2, 0]))
        return g

    def b_haut0(self):
        h = psib(0) * math.sqrt(self.dp())
        return VGroup(contour(nb(h, 3, COORD, 32)).move_to([XC, YP + EP * h + 0.2, 0]))

    def b_fixe(self):
        """La courbe fixe ψ̄(p) (ou son carré)."""
        q = self.q.get_value()
        us = [self.xp(-PM + 2 * PM * i / 100) for i in range(101)]

        def f(u):
            h = psib((u - XC) / SP)
            return YP + EP * ((1 - q) * h + q * h * h)
        return VGroup(courbe(f, us, COORD, 5))

    # ---- le Kronecker et le pic
    EK = 1.55 / 16

    def b_case(self):
        d = self.dp()
        h = self.EK / d
        g = VGroup(Rectangle(width=d * SP, height=h, stroke_color=KRO, stroke_width=2, fill_color=KRO, fill_opacity=0.55)
                   .move_to([self.xp(1), YP + h / 2, 0]))
        k = 1 / d
        g.add(contour(nb(k, 0 if abs(k - round(k)) < 1e-6 else 1, KRO, 32)).move_to([self.xp(1), YP + h + 0.2, 0]))
        return g

    CM, COTE = np.array([4.95, 1.25, 0.0]), 2.3

    def b_matrice(self):
        """Tableau des (v_pn, v_pm) : seules les cases de la diagonale ne sont pas nulles."""
        d, R, e = self.dp(), 1.25, self.COTE / 2.5
        g = VGroup()
        for n in range(-int(R / d + 0.5), int(R / d + 0.5) + 1):
            a, b = max(-R, (n - 0.5) * d), min(R, (n + 0.5) * d)
            if b - a > 1e-3:
                c = (a + b) / 2 * e
                g.add(Rectangle(width=(b - a) * e, height=(b - a) * e, stroke_width=0, fill_color=KRO,
                                fill_opacity=0.45 + 0.12 * math.log2(1 / d)).move_to(self.CM + np.array([c, -c, 0])))
        return g

    # ---- le cadre F
    def b_mini_v(self):
        k = 1 / self.dp()
        y = 1.62 - 0.55 * self.lg.get_value() / 3 - self.sort.get_value() * 2.35
        xs = [-0.62 + 1.24 * i / 60 for i in range(61)]
        w = courbe(lambda u: 0.2 * math.cos(u * 22), xs, ONDE, 3)
        lab = mo(r"v_p", ONDE, 34).next_to(w, UP, buff=0.12)
        if self.sort.get_value() > 0:
            v = mo(r"\infty", ONDE, 34)
        else:
            v = nb(k, 0 if abs(k - round(k)) < 1e-6 else 1, ONDE, 30)
        t = VGroup(ligne("total :", 18, SOFT).move_to([-0.25, -0.45, 0]))
        v.next_to(t, RIGHT, buff=0.1).set_y(-0.42)
        return VGroup(w, lab, t, v).shift([5.72, y, 0])

    # =================================================================
    def construct(self):
        self.t = self.libre = 0.0
        self.st = self.chip = None
        self.journal = []
        self.v = {}
        self.lg, self.W = ValueTracker(0.0), ValueTracker(7.5)
        self.m, self.q = ValueTracker(0.0), ValueTracker(0.0)
        self.rouge, self.sort = ValueTracker(0.0), ValueTracker(0.0)
        self.imp, self.hauteur = 0.0, 0.0
        self.hdr = tx(self.TITRE, 20, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)
        self.decor()
        self.s1_question()
        self.s2_boite()
        self.s3_agrandir()
        self.s4_resserrer()
        self.s5_par_unite()
        self.s6_prix()
        self.s7_fourier()
        self.s8_bilan()

    def decor(self):
        """Axes fixes : ils ne bougent jamais de place."""
        fx = fleche([XG, YX, 0], [XD + 0.25, YX, 0])
        fy = fleche([XG, YX, 0], [XG, YH + 0.12, 0])
        gr = VGroup(*[VGroup(Line([XG - 0.05, YB + EX * h, 0], [XG + 0.05, YB + EX * h, 0], color=GRILLE, stroke_width=2),
                             mo(s, SOFT, 22).next_to([XG, YB + EX * h, 0], LEFT, buff=0.12))
                      for h, s in ((0, "0"), (0.25, "0{,}25"), (0.5, "0{,}5"), (0.75, "0{,}75"))])
        zero = DashedLine([XG, YB, 0], [XD, YB, 0], color=GRILLE, stroke_width=1.2, dash_length=0.06, stroke_opacity=0.6)
        self.axe_x = VGroup(fx, fy, gr, zero, mo("x", SOFT, 30).next_to(fx.get_end(), RIGHT, buff=0.1))
        fp = fleche([XG, YP, 0], [XD + 0.25, YP, 0])
        nbp = VGroup(*[VGroup(Line([self.xp(k), YP - 0.05, 0], [self.xp(k), YP + 0.05, 0], color=GRILLE, stroke_width=2),
                              mo(str(k) if k >= 0 else "{-}%d" % -k, SOFT, 24).move_to([self.xp(k), YP - 0.27, 0]))
                       for k in range(-3, 4)])
        self.axe_p = VGroup(fp, nbp, mo("p", SOFT, 32).next_to(fp.get_end(), RIGHT, buff=0.1))
        self.axe_v = self.vertical([(0.25, "0{,}25"), (0.5, "0{,}5"), (0.75, "0{,}75")], EP)

    def vertical(self, vals, ech):
        fv = fleche([XG, YP, 0], [XG, 0.02, 0])
        return VGroup(fv, *[VGroup(Line([XG - 0.05, YP + ech * h, 0], [XG + 0.05, YP + ech * h, 0], color=GRILLE, stroke_width=2),
                                   mo(s, SOFT, 22).next_to([XG, YP + ech * h, 0], LEFT, buff=0.12)) for h, s in vals])

    def nom_v(self, *items, fs=30):
        """Nom de la grandeur portée par l'axe vertical du bas."""
        g = fl(*items, fs=fs)
        return g.move_to([XG + 0.18, -0.2, 0], aligned_edge=LEFT)

    # ================= 1. La question =================
    def s1_question(self):
        self.partie("1. La question")
        self.dire("But de la vidéo : comprendre comment des axes numérotés deviennent des axes repérés par un nombre continu.")
        f = fl(("\\psi", PSI), "=", "\\sum_i", ("c_i", COORD), ("u_i", ONDE), fs=72).move_to([-3.6, 1.55, 0])
        O = np.array([3.0, 0.95, 0])
        dirs = [(np.array([-1.35, -0.75, 0]), "u_1", LEFT), (np.array([2.6, -0.3, 0]), "u_2", RIGHT), (np.array([0, 1.8, 0]), "u_3", LEFT)]
        axes = VGroup(*[VGroup(fleche(O, O + d, ONDE, 4, 0.2), mo(n, ONDE, 34).next_to(O + d, c, buff=0.12)) for d, n, c in dirs])
        vec = fleche(O, O + np.array([1.75, 1.35, 0]), WHITE, 6, 0.24)
        lv = mo("\\psi", PSI, 38).next_to(vec.get_end(), UR, buff=0.05)
        self.p(FadeIn(f[0], shift=UP * 0.1), FadeIn(f[1]), rt=0.6)
        self.p(FadeIn(f[2:], shift=UP * 0.1), rt=0.6)
        self.p(LaggedStart(*[FadeIn(a) for a in axes], lag_ratio=0.3), rt=1.2)
        self.p(GrowArrow(vec), FadeIn(lv), rt=0.8)
        self.dire("Tu connais ceci : $\\psi$ est un vecteur, les $u_i$ sont ses axes, numérotés 1, 2, 3… et les $c_i$ ses coordonnées.")
        for a in axes:
            self.p(a[1].animate(rate_func=there_and_back).scale(1.4), rt=0.6)
        self.dire("Et si tu veux connaître l'impulsion de la particule ? Une impulsion n'est pas un numéro.")
        self.p(FadeIn(self.axe_p), rt=0.8)
        q = ValueTracker(1.0)
        pt = point_lumineux(ABSO)
        pt.move_to([self.xp(1), YP, 0])
        val = VGroup(nb(1, 2, ABSO, 40).move_to([self.xp(1), YP + 0.55, 0]))
        self.p(FadeIn(pt), FadeIn(val), rt=0.6)
        pt.add_updater(lambda m: m.move_to([self.xp(q.get_value()), YP, 0]))
        suivre(val, lambda: VGroup(nb(q.get_value(), 2, ABSO, 40).move_to([self.xp(q.get_value()), YP + 0.55, 0])))
        self.dire("Elle peut valoir 1, ou 1,5, ou 1,37…")
        self.p(q.animate.set_value(1.5), rt=1.2)
        self.pause(0.4)
        self.p(q.animate.set_value(1.37), rt=1.0)
        pt.clear_updaters()
        val.clear_updaters()
        self.dire("Il faut donc un axe pour chaque nombre $p$. Comment passer des numéros à tous les nombres ?")
        self.p(FadeOut(axes), FadeOut(vec), FadeOut(lv), FadeOut(f), rt=0.8)
        fs = 60
        t1 = fl(("i", WHITE), 0.1, "\\to", 0.1, ("p", WHITE), fs=fs)
        t2 = fl(("\\sum_i", WHITE), 0.1, "\\to", 0.1, "\\int", ("dp", DP), fs=fs)
        t3 = fl(("\\delta_{ij}", KRO), 0.1, "\\to", 0.1, ("\\delta(p-p')", KRO), fs=fs)
        for t, x in ((t1, -4.7), (t2, -0.6), (t3, 4.1)):
            t.shift([x - t.get_x(), 1.45, 0])
        self.p(LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in (t1, t2, t3)], lag_ratio=0.4), rt=1.6)
        self.dire("Trois écritures vont alors changer dans les formules. Tu vas voir qu'un seul geste les explique toutes.")
        self.fini(0.4)
        self.p(*[FadeOut(m) for m in (t1, t2, t3, pt, val)], rt=0.7)

    # ================= 2. La boîte =================
    def s2_boite(self):
        self.partie("2. La boîte")
        self.dire("But de cette étape : partir d'une situation où tout est normal.")
        self.p(FadeIn(self.axe_x), *self.montre("nbx"), rt=0.8)
        self.p(*self.montre("murs", "compteur"), rt=0.8)
        self.note = ligne("dessins : $\\hbar = 1$", 15, SOFT).move_to([6.7, 2.9, 0], aligned_edge=RIGHT)
        self.p(FadeIn(self.note), rt=0.4)
        self.dire("Une particule est dans une boîte de longueur $L = 4\\pi$. Voici son état, $\\psi$.")
        dl = DoubleArrow([self.xe(-2 * PI), 0.92, 0], [self.xe(2 * PI), 0.92, 0], buff=0, color=SOFT, stroke_width=2.5, tip_length=0.15)
        ll = contour(mo("L=4\\pi", WHITE, 30)).move_to([XC, 0.92, 0])
        ll = VGroup(BackgroundRectangle(ll, color="#1D1F24", fill_opacity=1, buff=0.08), ll)
        self.p(FadeIn(dl), FadeIn(ll), rt=0.6)
        ps = self.b_psi()
        self.v["psi"] = ps
        self.p(FadeIn(ps[-1]), Create(ps[0][0]), *[Create(l) for l in ps[1:-1]], rt=1.4)
        self.remove(ps[0][0], *ps[1:])
        self.add(ps)
        self.dire("Pour axes, on choisit les ondes qui se referment exactement dans la boîte : la fin rejoint le début.")
        self.p(FadeOut(dl), FadeOut(ll), *self.cache("psi"), rt=0.6)
        fu = fl(("u_n(x)", ONDE), "=", fr(("1", WHITE), ("\\sqrt L", WHITE), fs=38), ("e^{ip_nx/\\hbar}", ONDE), fs=38).move_to([XPAN, 2.05, 0])
        self.p(FadeIn(fu, shift=UP * 0.1), rt=0.8)
        self.hauteur = self.L() ** -0.5
        noms = VGroup()
        bords = VGroup()
        reel = ligne("partie réelle de $u_n$", 18, ONDE).move_to([XG + 0.2, 2.9, 0], aligned_edge=LEFT)
        traits = self.b_traits()
        nmax = len(traits) // 2
        for n in (0, 1, 2):
            self.imp = 0.5 * n
            o = self.b_onde()[0]
            y = YB + EX * self.hauteur * math.cos(n * PI)
            b = VGroup(*[Dot([self.xe(s * 2 * PI), y, 0], radius=0.07, color=ABSO) for s in (-1, 1)])
            nm = mo("n=%d" % n, ONDE, 34).move_to([XC, 2.45, 0])
            if n == 0:
                self.p(Create(o), FadeIn(nm), FadeIn(reel), rt=1.0)
            else:
                self.p(FadeOut(bords), FadeOut(noms), FadeOut(onde), rt=0.4)
                self.p(Create(o), FadeIn(nm), rt=1.1)
            self.p(FadeIn(b, scale=1.6), rt=0.4)
            tr = traits[nmax + n]
            ln = mo("n=%d" % n if n == 0 else str(n), ONDE, 24).move_to([self.xp(0.5 * n), YP + 0.3, 0])
            if n == 0:
                self.dire("Chaque onde a son impulsion $p_n = n\\,\\Delta p$ : elle devient un trait sur l'axe des $p$.")
                lns = VGroup()
            self.p(TransformFromCopy(o, tr), FadeIn(ln), rt=0.9)
            lns.add(ln)
            onde, noms, bords = o, nm, b
        self.p(LaggedStart(*[FadeIn(traits[nmax + s * k]) for k in range(1, nmax + 1) for s in (-1, 1) if s * k not in (1, 2)],
                           lag_ratio=0.15), rt=1.0)
        self.remove(*traits)
        self.v["traits"] = traits
        self.add(traits)
        fd = fl(("\\Delta p", DP), "=", fr(("2\\pi\\hbar", WHITE), ("L", WHITE), fs=38), fs=38).move_to([XPAN, 0.85, 0])
        acc = BraceBetweenPoints([self.xp(1), YP + 0.12, 0], [self.xp(1.5), YP + 0.12, 0], direction=UP, color=DP)
        lac = mo("\\Delta p", DP, 32).next_to(acc, UP, buff=0.06)
        self.dire("L'écart entre deux traits vaut $\\Delta p = 2\\pi\\hbar/L$. Ici, $\\Delta p = 1/2$. Un trait, c'est une onde, donc un axe.")
        self.p(FadeIn(fd, shift=UP * 0.1), rt=0.7)
        self.p(FadeOut(lns), rt=0.3)
        self.p(FadeIn(acc), FadeIn(lac), rt=0.6)
        self.dire("La coordonnée de $\\psi$ sur chaque axe, tu sais la calculer : $c_n = (u_n, \\psi)$. Dessinons-la en hauteur.")
        self.p(FadeOut(acc), FadeOut(lac), FadeOut(onde), FadeOut(noms), FadeOut(bords), FadeOut(reel), FadeOut(fu), FadeOut(fd),
               *self.montre("psi"), rt=0.7)
        self.nv = self.nom_v(("c_n", COORD))
        self.p(FadeIn(self.axe_v), FadeIn(self.nv), rt=0.5)
        ba = self.b_barres()
        self.v["barres"] = ba
        self.p(LaggedStart(*[GrowFromEdge(b, DOWN) for b in ba], lag_ratio=0.12), rt=1.8)
        self.remove(*ba)
        self.add(ba)
        self.bring_to_front(traits)
        # la colonne des coordonnées
        vals = [0.322, 0.469, 0.531, 0.469, 0.322]
        nums = VGroup(*[nb(x, 3, COORD, 32) for x in vals])
        for i, x in enumerate(nums):
            x.move_to([XPAN, 1.95 - 0.44 * i, 0])
        vd = VGroup(*[mo("\\vdots", COORD, 28).move_to([XPAN, y, 0]) for y in (2.36, -0.24)])
        g = MathTex(r"\left(\vphantom{\rule{0pt}{2.2cm}}\right.", r"\left.\vphantom{\rule{0pt}{2.2cm}}\right)", font_size=48)
        par = VGroup(*[a for a in g.get_family() if a.has_points()])
        par.stretch_to_fit_height(3.0)
        mil = len(par) // 2
        VGroup(*par[:mil]).move_to([XPAN - 0.72, 1.07, 0])
        VGroup(*par[mil:]).move_to([XPAN + 0.72, 1.07, 0])
        etiq = ligne("base $\\{u_n\\}$", 20, ONDE).move_to([XPAN, -0.72, 0])
        idx = VGroup(*[mo("c_{%s}" % s, SOFT, 24).move_to([XPAN - 1.25, 1.95 - 0.44 * i, 0]) for i, s in enumerate(("{-}2", "{-}1", "0", "1", "2"))])
        self.p(FadeIn(par), FadeIn(etiq), FadeIn(vd), rt=0.6)
        im = len(ba) // 2
        self.p(*[TransformFromCopy(ba[im - 2 + i], nums[i], path_arc=-40 * DEGREES) for i in range(5)], FadeIn(idx), rt=1.3)
        self.dire("Leurs carrés ont pour total 1 : $\\sum_n |c_n|^2 = 1$.")
        fn = fl("\\sum_n", ("|c_n|^2", COORD), "=", "1", fs=40).move_to([XPAN, -1.6, 0])
        self.p(FadeIn(fn, shift=UP * 0.1), rt=0.8)
        self.pause(1.6)
        self.dire("Des axes numérotés, de longueur 1, dans $\\mathscr F$ : leur total $\\int |u_n|^2\\,dx$ est fini. Rien de nouveau.")
        self.fini(0.5)
        self.p(*[FadeOut(m) for m in (par, etiq, vd, nums, idx, fn)], rt=0.7)

    # ================= 3. Pourquoi agrandir =================
    def s3_agrandir(self):
        self.partie("3. Pourquoi agrandir")
        self.dire("But de cette étape : voir pourquoi cette boîte ne suffit pas.")
        self.p(*self.cache("barres", "traits"), FadeOut(self.nv), FadeOut(self.axe_v), self.axe_p.animate.set_opacity(0.25), rt=0.7)
        fs_ = fl("\\sum_n", ("c_n", COORD), ("u_n(x)", ONDE), fs=44).move_to([XPAN, 1.75, 0])
        self.p(FadeIn(fs_, shift=UP * 0.1), rt=0.6)
        self.dire("Dans la boîte, cette somme redonne bien $\\psi$. Traçons-la maintenant sur tout l'axe des $x$.")
        s = self.b_somme()
        self.remove(self.v.pop("psi"))
        self.v["somme"] = s
        self.add(s)
        self.pause(1.6)
        self.bouger(self.W.animate.set_value(55), rt=4.0)
        self.dire("Dehors, une copie apparaît tous les $L$ : toutes les ondes de la boîte se répètent à l'identique.")
        x1, x2 = self.xe(self.L()), self.xe(2 * self.L())
        dl = DoubleArrow([x1, 2.86, 0], [x2, 2.86, 0], buff=0, color=ABSO, stroke_width=2.5, tip_length=0.13)
        ll = mo("L", ABSO, 30).next_to(dl, RIGHT, buff=0.12)
        self.p(FadeIn(dl), FadeIn(ll), rt=0.6)
        self.fini(0.2)
        self.p(FadeOut(dl), FadeOut(ll), rt=0.4)
        self.dire("Dans la boîte, c'est juste. Dehors, c'est faux : il n'y a qu'une seule particule.")
        cad = self.entourer(self.v["murs"], buff=0.06)
        self.bouger(self.rouge.animate.set_value(1), rt=0.8)
        lf = VGroup(*[tx("faux", 18, FAUX).move_to([self.xe(s * 1.5 * self.L()), 2.2, 0]) for s in (-1, 1)])
        self.p(FadeIn(lf), rt=0.5)
        self.fini(0.4)
        self.p(FadeOut(cad), FadeOut(lf), rt=0.4)
        self.dire("Alors, agrandissons la boîte. L'état $\\psi$ ne change pas, mais les copies s'éloignent.")
        self.grandir(32, 7.0)
        self.dire("À la limite $L \\to \\infty$, il n'en reste qu'une : la bonne. Voilà pourquoi on fait grandir $L$.")
        self.fini(0.6)
        self.p(FadeOut(fs_), rt=0.5)

    # ---- petits tableaux du panneau de droite
    def tableau(self, tetes, xs, y=2.35):
        t = VGroup(*[h.shift([x - h.get_x(), y, 0]) for h, x in zip(tetes, xs)])
        li = Line([xs[0] - 0.55, y - 0.34, 0], [xs[-1] + 0.6, y - 0.34, 0], color=GRILLE, stroke_width=1.5)
        return VGroup(t, li)

    # ================= 4. Les axes se resserrent =================
    def s4_resserrer(self):
        self.partie("4. Les axes se resserrent")
        self.dire("But de cette étape : regarder ce que deviennent les axes et les coordonnées quand $L$ grandit.")
        self.rouge.set_value(0)
        self.p(*self.cache("somme"), *self.montre("psi"), rt=0.4)
        self.grandir(4, 1.5)
        self.p(self.axe_p.animate.set_opacity(1), FadeIn(self.axe_v), FadeIn(self.nv), rt=0.5)
        self.p(*self.montre("barres", "traits", "haut0"), rt=0.8)
        xs = (3.55, 4.75, 6.0)
        T = self.tableau([mo("L", WHITE, 32), fl(("c_0", COORD), fs=32), fl("\\textstyle\\sum_n", ("|c_n|^2", COORD), fs=30)], xs)
        ligs = []
        vals = ["0{,}531", "0{,}376", "0{,}266", "0{,}188"]
        for i, k in enumerate((4, 8, 16, 32)):
            y = 1.68 - 0.46 * i
            ligs.append([mo("%d\\pi" % k, WHITE, 32).shift([xs[0], y, 0]), mo(vals[i], COORD, 32), mo("1", WHITE, 32)])
            for c, x in zip(ligs[-1], xs):
                c.set_x(x)
                c.set_y(y)
        self.p(FadeIn(T[0][:2]), FadeIn(T[1]), rt=0.5)

        def remplir(i):
            self.p(FadeIn(ligs[i][0]), TransformFromCopy(self.v["haut0"][0], ligs[i][1], path_arc=-30 * DEGREES), rt=0.8)
        remplir(0)
        self.dire("Boîte 2 fois plus longue, écart $\\Delta p$ 2 fois plus petit : les traits se resserrent. L'échelle verticale ne change pas.")
        self.grandir(8, 3.5)
        remplir(1)
        self.dire("En même temps, les barres s'écrasent. En $p = 0$ : 0,531, puis 0,376, puis 0,266, puis 0,188.")
        self.grandir(16, 2.4)
        remplir(2)
        self.grandir(32, 2.4)
        remplir(3)
        self.dire("On est alors tenté de conclure : « à la limite, toutes les coordonnées valent 0, donc il ne reste rien ».")
        idee = VGroup(*[tx(s, 21, FAUX) for s in ("À la limite, toutes les", "coordonnées valent 0 :", "il ne reste rien.")])
        idee.arrange(DOWN, buff=0.14).move_to([XPAN, -1.15, 0])
        self.p(FadeIn(idee, shift=UP * 0.1), rt=0.8)
        self.dire("La conclusion est fausse. Regarde le total des carrés : il vaut 1 à chaque étape.")
        self.p(FadeIn(T[0][2]), rt=0.5)
        self.p(LaggedStart(*[FadeIn(l[2], shift=UP * 0.1) for l in ligs], lag_ratio=0.4), rt=1.6)
        cad = self.entourer(VGroup(*[l[2] for l in ligs]))
        bar = VGroup(*[Line(l.get_left() + LEFT * 0.06, l.get_right() + RIGHT * 0.06, color=WHITE, stroke_width=2.5) for l in idee])
        self.p(LaggedStart(*[Create(b) for b in bar], lag_ratio=0.3), rt=0.9)
        self.dire("Le même total est partagé entre des axes de plus en plus nombreux : chaque part est plus petite, mais il y en a plus.")
        self.fini(0.6)
        self.p(*[FadeOut(m) for m in (T[0], T[1], cad, idee, bar)], *[FadeOut(c) for l in ligs for c in l], *self.cache("haut0"), rt=0.7)

    # ================= 5. Compter par unité de p (plan clé) =================
    HAUT = ("murs", "nbx", "psi")

    def s5_par_unite(self):
        self.partie("5. Compter par unité de p")
        self.dire("But de cette étape : trouver une grandeur qui garde un sens quand l'écart $\\Delta p$ devient minuscule.")
        self.p(*self.cache(*self.HAUT), FadeOut(self.axe_x), rt=0.7)
        self.quartier()
        self.dire("Même idée ici : on compte par unité de $p$. Revenons à la petite boîte.")
        self.p(FadeIn(self.axe_x), *self.montre(*self.HAUT), rt=0.7)
        self.grandir(4, 1.8)
        self.dire("Chaque barre devient un rectangle, de largeur $\\Delta p$ et de hauteur $c_n/\\sqrt{\\Delta p}$.")
        nv2 = self.nom_v(fr(("c_n", COORD), (RDP, DP), fs=26))
        nv2.move_to([XG + 0.18, -0.36, 0], aligned_edge=LEFT)
        self.bouger(self.m.animate.set_value(1), FadeOut(self.nv), FadeIn(nv2), rt=2.2)
        self.nv = nv2
        acc = BraceBetweenPoints([self.xp(1.25), YP + EP * 0.456 + 0.05, 0], [self.xp(0.75), YP + EP * 0.456 + 0.05, 0], direction=UP, color=DP)
        lac = mo("\\Delta p", DP, 30).next_to(acc, UP, buff=0.06)
        self.p(FadeIn(acc), FadeIn(lac), rt=0.6)
        self.fini(0.2)
        # tableau des hauteurs
        xs = (3.55, 4.8, 6.05)
        ti = ligne("hauteur $c_n/\\sqrt{\\Delta p}$", 19, COORD).move_to([XPAN, 2.5, 0])
        T = self.tableau([mo("L", WHITE, 32), mo("p=0", COORD, 30), mo("p=1", COORD, 30)], xs, 1.98)
        pts = VGroup(*[point_lumineux(COORD).move_to([self.xp(q), YP + EP * h, 0]) for q, h in ((0, 0.751), (1, 0.456))])
        lp = VGroup(contour(nb(0.751, 3, COORD, 30)).move_to([XC - 0.02, YP + EP * 0.751 + 0.24, 0]),
                    contour(nb(0.456, 3, COORD, 30)).move_to([self.xp(1) + 0.55, YP + EP * 0.456 + 0.17, 0]))
        self.p(FadeOut(acc), FadeOut(lac), FadeIn(pts), FadeIn(lp), FadeIn(ti), FadeIn(T), rt=0.7)
        ligs = VGroup()

        def remplir(i, k):
            y = 1.32 - 0.46 * i
            r = VGroup(mo("%d\\pi" % k, WHITE, 32), mo("0{,}751", COORD, 32), mo("0{,}456", COORD, 32))
            for c, x in zip(r, xs):
                c.set_x(x)
                c.set_y(y)
            self.p(FadeIn(r[0]), *[TransformFromCopy(lp[j], r[j + 1], path_arc=-30 * DEGREES) for j in (0, 1)], rt=0.7)
            ligs.add(r)
        remplir(0, 4)
        self.dire("Faisons grandir la boîte à nouveau. Cette fois, les hauteurs ne bougent plus : 0,751 en $p = 0$ et 0,456 en $p = 1$.")
        for i, k in enumerate((8, 16, 32)):
            self.grandir(k, 2.2)
            remplir(i + 1, k)
        self.dire("Les rectangles s'affinent sous une courbe fixe. Donnons-lui un nom : $\\overline\\psi(p)$.")
        co = self.b_fixe()
        self.p(Create(co[0]), rt=1.6)
        self.remove(co[0])
        self.v["fixe"] = co
        self.add(co)
        lc = contour(mo(PB + "(p)", COORD, 40)).move_to([self.xp(-1.35), YP + 1.3, 0])
        self.p(FadeIn(lc, shift=UP * 0.1), FadeOut(pts), FadeOut(lp), rt=0.6)
        self.dire("Attention : $c_n$ lui-même tend vers 0. C'est $c_n/\\sqrt{\\Delta p}$ qui tend vers $\\overline\\psi(p)$.")
        lim = VGroup(fl(("c_n", COORD), "\\to", "0", fs=36),
                     fl(fr(("c_n", COORD), (RDP, DP), fs=36), "\\to", (PB + "(p)", COORD), fs=36)).arrange(DOWN, buff=0.25)
        lim.move_to([XPAN, -1.25, 0])
        self.p(FadeIn(lim[0]), rt=0.5)
        self.p(FadeIn(lim[1]), rt=0.7)
        self.fini(0.6)
        self.p(*[FadeOut(m) for m in (ti, T, ligs, lim, self.axe_x)], *self.cache(*self.HAUT), rt=0.7)
        self.transformation()
        self.racine(lc)

    def quartier(self):
        """Analogie : la population tend vers 0 avec la taille du quartier, pas la densité."""
        rng = np.random.default_rng(4)
        C, a = np.array([-4.6, 1.5, 0]), 2.3
        pts = VGroup()
        for i in range(8):
            for j in range(8):
                u = rng.uniform(-0.3, 0.3, 2)
                q = np.array([(i + 0.5 + u[0]) / 8 - 0.5, (j + 0.5 + u[1]) / 8 - 0.5, 0]) * a
                pts.add(Dot(C + q, radius=0.035, color=WHITE))
                pts[-1].niv = max(abs(i - 3.5), abs(j - 3.5))
        cad = Square(a, color=ABSO, stroke_width=2.5).move_to(C)
        xs = (-1.5, 1.4, 4.7)
        T = self.tableau([tx("Surface", 22, SOFT), tx("Habitants", 22, SOFT), tx("Densité", 22, SOFT)], xs, 2.45)
        T[1].put_start_and_end_on([xs[0] - 0.9, 2.12, 0], [xs[2] + 1.5, 2.12, 0])
        km = "\\ \\mathrm{km^2}"
        don = [("1" + km, "6\\,400"), ("\\tfrac14" + km, "1\\,600"), ("\\tfrac1{16}" + km, "400")]
        self.dire("Prends un quartier de plus en plus petit : son nombre d'habitants tend vers 0, mais sa densité garde un sens.")
        self.p(FadeIn(pts), FadeIn(cad), FadeIn(T), rt=0.8)
        R = VGroup()
        for i, (s, h) in enumerate(don):
            r = VGroup(mo(s, WHITE, 34), mo(h, WHITE, 34), mo("6\\,400\\ \\mathrm{hab./km^2}", ABSO, 34))
            for c, x in zip(r, xs):
                c.set_x(x)
                c.shift(UP * (1.7 - 0.6 * i))
            if i:
                self.p(cad.animate.scale(0.5), *[d.animate.set_opacity(0.2) for d in pts if d.niv > 4 / 2 ** i], rt=1.1)
            self.p(FadeIn(r, shift=UP * 0.1), rt=0.5)
            R.add(r)
        self.fini(0.4)
        self.p(FadeOut(pts), FadeOut(cad), FadeOut(T), FadeOut(R), rt=0.6)

    def transformation(self):
        """La somme devient une intégrale, morceau par morceau, au même endroit."""
        fs, Y = 58, 1.75
        g = lambda f: f.shift(UP * Y).set_x(0)
        vp = "v_{p_n}(x)"
        A = g(fl(("\\psi(x)", PSI), "=", "\\sum_n", ("c_n", COORD), ("u_n(x)", ONDE), fs=fs))
        B = g(fl(("\\psi(x)", PSI), "=", "\\sum_n", ("\\Delta p", DP), 0.12, fr(("c_n", COORD), (RDP, DP), fs=fs), 0.12,
                 fr(("u_n(x)", ONDE), (RDP, DP), fs=fs), fs=fs))
        C = g(fl(("\\psi(x)", PSI), "=", "\\sum_n", ("\\Delta p", DP), 0.05, (PB + "(p_n)", COORD), 0.05, (vp, ONDE), fs=fs))
        D = g(fl(("\\psi(x)", PSI), "=", "\\int", ("dp", DP), 0.05, (PB + "(p)", COORD), 0.05, ("v_p(x)", ONDE), fs=fs))
        self.dire("Réécrivons la somme sans rien changer à $\\psi$. Dans chaque terme, on sépare $c_n\\,u_n$ en trois morceaux.")
        self.p(FadeIn(A, shift=UP * 0.1), rt=0.8)
        self.pause(1.6)
        T = ReplacementTransform
        self.p(*[T(A[i], B[i]) for i in range(3)], T(A[3], B[4][0]), T(A[4], B[5][0]), rt=1.3)
        self.p(FadeIn(B[4][1:], shift=UP * 0.1), FadeIn(B[5][1:], shift=UP * 0.1), rt=0.7)
        self.p(FadeIn(B[3], shift=DOWN * 0.1), rt=0.7)
        self.dire("Diviser deux fois par $\\sqrt{\\Delta p}$, multiplier par $\\Delta p$ : la somme n'a pas changé.")
        self.pause(2.2)
        self.dire("La hauteur $c_n/\\sqrt{\\Delta p}$, c'est $\\overline\\psi(p_n)$. L'onde divisée par $\\sqrt{\\Delta p}$, appelons-la $v_{p_n}(x)$.")
        a1 = Brace(B[4], DOWN, buff=0.08, color=SOFT)
        a2 = Brace(B[5], DOWN, buff=0.08, color=SOFT)
        l1 = mo(PB + "(p_n)", COORD, 40).next_to(a1, DOWN, buff=0.08)
        l2 = mo(vp, ONDE, 40).next_to(a2, DOWN, buff=0.08)
        self.p(FadeIn(a1), FadeIn(l1), rt=0.7)
        self.pause(0.8)
        self.p(FadeIn(a2), FadeIn(l2), rt=0.7)
        self.fini(0.5)
        self.p(*[T(B[i], C[i]) for i in range(4)], T(l1, C[4]), T(l2, C[5]), FadeOut(B[4]), FadeOut(B[5]), FadeOut(a1), FadeOut(a2), rt=1.3)
        self.dire("À la limite $L \\to \\infty$, l'écart $\\Delta p$ devient $dp$, et la somme se déforme en intégrale.")
        lim = mo("L\\to\\infty", SOFT, 34).move_to([5.2, 2.6, 0])
        self.p(FadeIn(lim), T(C[3], D[3]), rt=0.9)
        self.p(*[T(C[i], D[i]) for i in (0, 1, 2)], *[FadeTransform(C[i], D[i]) for i in (4, 5)], rt=1.3)
        self.eclat = self.briller(D)
        self.cadre = SurroundingRectangle(D, color=ABSO, buff=0.2, stroke_width=2)
        self.p(Create(self.cadre), rt=0.7)
        self.pause(2.2)
        self.eclat.clear_updaters()
        self.p(FadeOut(self.eclat), FadeOut(lim), rt=0.5)
        self.D = D

    def racine(self, lc):
        self.dire("Pourquoi une racine ? Parce que c'est l'aire des carrés qui doit rester égale à 1.")
        r1 = fl(mo("\\Bigl(", WHITE, 34), fr(("c_n", COORD), (RDP, DP), fs=34), mo("\\Bigr)^{2}", WHITE, 34), ("\\Delta p", DP), "=",
                ("|c_n|^2", COORD), fs=34, buff=0.09).move_to([XPAN, -0.3, 0])
        nv3 = self.nom_v(("|" + PB + "(p)|^2", COORD))
        self.p(FadeIn(r1, shift=UP * 0.1), rt=0.8)
        self.bouger(self.q.animate.set_value(1), FadeOut(self.nv), FadeOut(lc), FadeIn(nv3), rt=1.6)
        aire = contour(ligne("aire = 1", 22)).move_to([self.xp(1.75), YP + 0.85, 0])
        self.p(FadeIn(aire), rt=0.5)
        self.pause(1.0)
        self.dire("Donc $|\\overline\\psi(p)|^2$ est une densité. La probabilité, c'est l'aire d'une tranche : $|\\overline\\psi(p)|^2\\,dp$.")
        r2 = fl(("|" + PB + "(p)|^2", COORD), ("dp", DP), fs=40).move_to([XPAN, -1.45, 0])
        ba = self.v["barres"]
        k = min(range(len(ba)), key=lambda i: abs(ba[i].get_x() - self.xp(0.5)))
        tr = ba[k].copy().set_fill(ABSO, 1).set_stroke(ABSO, 1)
        self.p(FadeIn(tr), FadeIn(r2, shift=UP * 0.1), rt=0.7)
        self.fini(0.6)
        self.p(FadeOut(tr), FadeOut(aire), FadeOut(r1), FadeOut(r2), FadeOut(self.cadre), FadeOut(self.D), FadeOut(nv3),
               *self.cache("barres", "fixe"), FadeOut(self.axe_v), rt=0.8)
        self.q.set_value(0)

    # ================= 6. Le prix à payer =================
    def s6_prix(self):
        self.partie("6. Le prix à payer")
        self.dire("But de cette étape : voir ce que ce même geste, diviser par $\\sqrt{\\Delta p}$, fait aux axes eux-mêmes.")
        self.p(FadeIn(self.axe_x), *self.montre("murs", "nbx"), rt=0.7)
        self.grandir(4, 1.5)
        # --- le Kronecker
        bord = Square(self.COTE, color=SOFT, stroke_width=1.5).move_to(self.CM)
        e = self.COTE / 5
        chif = VGroup(*[mo("2" if i == j else "0", WHITE if i == j else SOFT, 26).move_to(self.CM + np.array([(j - 2) * e, (2 - i) * e, 0]))
                        for i in range(5) for j in range(5)])
        lm = mo("p_m", SOFT, 26).next_to(bord, UP, buff=0.08)
        ln = mo("p_n", SOFT, 26).next_to(bord, LEFT, buff=0.1)
        self.dire("Les nouveaux axes ne sont plus de longueur 1. Leurs produits scalaires valent $(v_{p_n}, v_{p_m}) = \\delta_{nm}/\\Delta p$.")
        fk = fl(("(v_{p_n},v_{p_m})", ONDE), "=", fr(("\\delta_{nm}", KRO), ("\\Delta p", DP), fs=36), fs=36).move_to([XPAN, -0.62, 0])
        self.p(FadeIn(fk, shift=UP * 0.1), rt=0.8)
        self.p(FadeIn(bord), FadeIn(lm), FadeIn(ln), *self.montre("matrice"), FadeIn(chif), rt=1.0)
        self.pause(1.2)
        self.dire("Zéro partout, sauf sur la diagonale. Dessinons une case : largeur $\\Delta p$, hauteur $1/\\Delta p$, donc aire 1.")
        av = VGroup(self.vertical([(2, "2"), (4, "4"), (8, "8"), (16, "16")], self.EK),
                    self.nom_v(("(v_{p_n},v_{p_m})", ONDE), fs=26))
        lpp = mo("p'=1", KRO, 26).move_to([self.xp(1) + 0.72, YP + 0.3, 0])
        self.p(FadeIn(av), FadeIn(lpp), *self.montre("case"), rt=0.8)
        fa = fl(("\\Delta p", DP), "\\times", fr(("1", KRO), ("\\Delta p", DP), fs=36), "=", 0.08, "1", fs=36).move_to([XPAN, -1.65, 0])
        self.p(FadeIn(fa, shift=UP * 0.1), rt=0.6)
        self.pause(1.0)
        self.dire("Quand $L$ grandit, la case devient plus fine et plus haute : 2, 4, 8, 16. Son aire reste égale à 1.")
        self.p(FadeOut(chif), rt=0.4)
        for k in (8, 16, 32):
            self.grandir(k, 1.7)
            self.pause(0.4)
        cad = self.entourer(fa[-1], buff=0.09)
        self.dire("À la limite, c'est un pic d'aire 1 : $\\delta(p-p')$. C'est le Kronecker des nombres continus.")
        pic = fleche([self.xp(1), YP, 0], [self.xp(1), 0.1, 0], KRO, 6, 0.24)
        lpic = contour(mo("\\delta(p-p')", KRO, 38)).next_to([self.xp(1), -0.25, 0], RIGHT, buff=0.18)
        fk2 = fl(("(v_p,v_{p'})", ONDE), "=", ("\\delta(p-p')", KRO), fs=38).move_to([XPAN, -0.62, 0])
        self.p(FadeOut(self.v["case"]), GrowArrow(pic), rt=0.9)
        self.v.pop("case")
        self.p(FadeIn(lpic), FadeOut(fk, shift=UP * 0.15), FadeIn(fk2, shift=UP * 0.15), rt=0.8)
        self.pause(2.2)
        self.fini(0.4)
        self.p(*[FadeOut(m) for m in (cad, fa, fk2, bord, lm, ln, pic, lpic, av, lpp)], *self.cache("matrice"), rt=0.7)
        # --- hors de F
        self.hauteur, self.imp = (2 * PI) ** -0.5, 0.5
        self.dire("Et l'onde ? Divisée par $\\sqrt{\\Delta p}$, elle ne dépend plus de $L$ : voilà d'où vient le facteur $1/\\sqrt{2\\pi\\hbar}$.")
        self.grandir(4, 1.2)
        fv = fl(("v_p(x)", ONDE), "=", fr(("u_n(x)", ONDE), (RDP, DP), fs=38), "=", fr(("1", WHITE), ("\\sqrt{2\\pi\\hbar}", WHITE), fs=38),
                ("e^{ipx/\\hbar}", ONDE), fs=38).move_to([XC, -0.75, 0])
        self.p(FadeIn(fv, shift=UP * 0.1), rt=0.8)
        hh = VGroup(DashedLine([XG, YB + EX * 0.399, 0], [XD, YB + EX * 0.399, 0], color=ONDE, stroke_width=1.5, dash_length=0.08),
                    contour(mo("0{,}399", ONDE, 26)).next_to([XD, YB + EX * 0.399, 0], RIGHT, buff=0.1))
        reel = ligne("partie réelle de $v_p$", 18, ONDE).move_to([XG + 0.2, 2.9, 0], aligned_edge=LEFT)
        self.p(*self.montre("onde"), FadeIn(hh), FadeIn(reel), rt=0.8)
        self.pause(1.0)
        F = RoundedRectangle(corner_radius=0.18, width=3.7, height=2.55, color=WHITE, stroke_width=2.5).move_to([XPAN, 1.42, 0])
        lF = mo(FF, WHITE, 44).move_to([3.4, 2.32, 0])
        xs = [-0.62 + 1.24 * i / 60 for i in range(61)]
        mp = courbe(lambda u: -0.2 + 0.5 * math.exp(-(u / 0.2) ** 2 / 2), xs, PSI, 4)
        tp = ligne("total :", 18, SOFT).move_to([-0.2, -0.45, 0])
        mpsi = VGroup(mp, mo("\\psi", PSI, 34).move_to([-0.42, 0.25, 0]), tp, mo("1", PSI, 30).next_to(tp, RIGHT, buff=0.1).set_y(-0.42))
        mpsi.shift([4.1, 1.2, 0])
        self.p(FadeIn(F), FadeIn(lF), FadeIn(mpsi), *self.montre("mini_v"), rt=0.8)
        self.dire("Sa hauteur reste 0,399, mais elle occupe toute la boîte. Son total $\\int |v_p|^2\\,dx$ vaut 2, puis 4, 8, 16…")
        ft = fl("\\int", ("|v_p(x)|^2", ONDE), "dx", "=", fr(("1", WHITE), ("\\Delta p", DP), fs=36), fs=36).move_to([XPAN, -1.5, 0])
        ft.set_x(XC).set_y(-0.75)
        self.p(FadeOut(fv, shift=UP * 0.1), FadeIn(ft, shift=UP * 0.1), rt=0.7)
        for k in (8, 16, 32):
            self.grandir(k, 1.7)
            self.pause(0.3)
        self.dire("Avec une hauteur constante sur une longueur infinie, le total est infini : à la limite, $v_p$ sort de $\\mathscr F$.")
        ft2 = fl("\\int", ("|v_p(x)|^2", ONDE), "dx", "=", ("+\\infty", ONDE), fs=36)
        ft2.shift([ft.get_left()[0] - ft2.get_left()[0], ft[3].get_y() - ft2[3].get_y(), 0])
        self.p(*[ReplacementTransform(ft[i], ft2[i]) for i in range(5)], rt=0.7)
        self.bouger(self.sort.animate.set_value(1), rt=2.4)
        self.dire("$\\psi$, lui, reste dans le cadre. L'état doit être dans $\\mathscr F$ ; les axes, non : ils servent seulement à repérer.")
        rr = self.entourer(mpsi, buff=0.1)
        self.fini(0.6)
        self.p(*[FadeOut(m) for m in (rr, F, lF, mpsi, ft2, hh, reel, self.axe_x)], *self.cache("mini_v", "onde", "murs", "nbx"), rt=0.7)

    # ================= 7. Fourier =================
    def s7_fourier(self):
        self.partie("7. Fourier")
        self.dire("But de cette étape : donner un nom à la liste des coordonnées $\\overline\\psi(p)$.")
        self.nv = self.nom_v((PB + "(p)", COORD))
        self.p(FadeIn(self.axe_v), FadeIn(self.nv), *self.montre("fixe"), rt=0.8)
        fs, Y = 52, 1.7
        g = lambda f: f.shift(UP * Y).set_x(0)
        A = g(fl(("c_n", COORD), "=", "(", ("u_n", ONDE), ",", ("\\psi", PSI), ")", fs=fs))
        B = g(fl(fr(("c_n", COORD), (RDP, DP), fs=fs), "=", mo("\\biggl(", WHITE, fs), fr(("u_n", ONDE), (RDP, DP), fs=fs), ",", ("\\psi", PSI),
                 mo("\\biggr)", WHITE, fs), fs=fs))
        C = g(fl((PB + "(p)", COORD), "=", "(", ("v_p", ONDE), ",", ("\\psi", PSI), ")", fs=fs))
        E = g(fl((PB + "(p)", COORD), "=", fr(("1", WHITE), ("\\sqrt{2\\pi\\hbar}", WHITE), fs=fs), "\\int", "dx", 0.05,
                 ("e^{-ipx/\\hbar}", ONDE), ("\\psi(x)", PSI), fs=fs))
        T = ReplacementTransform
        self.dire("On part de $c_n = (u_n, \\psi)$, et on divise les deux côtés par $\\sqrt{\\Delta p}$.")
        self.p(FadeIn(A, shift=UP * 0.1), rt=0.8)
        self.pause(1.0)
        self.p(T(A[0], B[0][0]), T(A[1], B[1]), T(A[2], B[2]), T(A[3], B[3][0]), T(A[4], B[4]), T(A[5], B[5]), T(A[6], B[6]), rt=1.0)
        self.p(FadeIn(B[0][1:]), FadeIn(B[3][1:]), rt=0.7)
        self.pause(1.6)
        self.dire("À la limite : $\\overline\\psi(p) = (v_p, \\psi)$. Même recette : multiplier deux fonctions, puis prendre l'aire.")
        self.p(*[(FadeTransform if i in (0, 3) else T)(B[i], C[i]) for i in range(7)], rt=1.2)
        self.pause(2.2)
        self.p(T(C[0], E[0]), T(C[1], E[1]), FadeOut(C[2]), FadeOut(C[4]), FadeOut(C[6]), FadeOut(C[3]), T(C[5], E[6]),
               *[FadeIn(E[i], shift=UP * 0.1) for i in (2, 3, 4, 5)], rt=1.2)
        self.pause(1.8)
        self.dire("Cette liste de coordonnées s'appelle la transformée de Fourier de $\\psi$. Rien de plus.")
        cad = SurroundingRectangle(E, color=ABSO, buff=0.2, stroke_width=2)
        self.p(Create(cad), rt=0.7)
        nom = tx("transformée de Fourier de ψ", 26, ABSO).next_to(cad, DOWN, buff=0.18)
        self.p(FadeIn(nom, shift=UP * 0.1), rt=0.6)
        self.pause(1.6)
        self.fini(0.4)
        self.p(*[FadeOut(m) for m in (cad, nom, *E)], rt=0.6)
        # les deux sens
        self.W.set_value(7.5)
        self.lg.set_value(3)
        self.dire("Projeter $\\psi$ sur les axes donne $\\overline\\psi$. Recoller les morceaux redonne $\\psi$. C'est le même vecteur.")
        self.p(FadeIn(self.axe_x), *self.montre("nbx", "psi"), rt=0.7)
        f1 = fl((PB + "(p)", COORD), "=", ("(v_p", ONDE), ",", ("\\psi", PSI), ")", fs=34, buff=0.07)
        f2 = fl(("\\psi(x)", PSI), "=", "\\int", ("dp", DP), (PB + "(p)", COORD), ("v_p(x)", ONDE), fs=34, buff=0.08)
        ajuster(f2, 3.05)
        XA = 3.0
        d1 = fleche([XA, 1.6, 0], [XA, -1.0, 0], COORD, 5, 0.22)
        d2 = fleche([XA + 0.35, -1.0, 0], [XA + 0.35, 1.6, 0], WHITE, 5, 0.22)
        t1 = VGroup(tx("Projeter", 24, COORD), f1).arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to([3.65, -0.6, 0], aligned_edge=LEFT)
        t2 = VGroup(tx("Recoller", 24, WHITE), f2).arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to([3.65, 1.2, 0], aligned_edge=LEFT)
        self.p(GrowArrow(d1), FadeIn(t1), rt=0.7)
        g1 = self.v["psi"][0][0].copy()
        self.p(g1.animate.become(self.v["fixe"][0].copy()), rt=1.3)
        self.remove(g1)
        self.p(GrowArrow(d2), FadeIn(t2), rt=0.7)
        g2 = self.v["fixe"][0].copy()
        self.p(g2.animate.become(self.v["psi"][0][0].copy()), rt=1.3)
        self.remove(g2)
        self.fini(0.8)
        self.p(*[FadeOut(m) for m in (d1, d2, t1, t2, self.axe_x, self.axe_p, self.axe_v, self.nv, self.note)],
               *self.cache("nbx", "psi", "fixe", "compteur", "traits"), rt=0.8)

    # ================= 8. Bilan =================
    def s8_bilan(self):
        self.partie("8. Bilan")
        self.dire("Le bilan : chaque ligne de droite se déduit de celle de gauche.")
        fs = 38
        O, C_, D_, K = ONDE, COORD, DP, KRO
        G = [
            fl(ligne("numéro", 24).shift(DOWN * 0.1), ("i", WHITE), fs=fs),
            fl("\\psi", "=", "\\textstyle\\sum_i", ("c_i", C_), ("u_i", O), fs=fs),
            fl(("c_i", C_), 0.05, "=", 0.05, "(", ("u_i", O), ",", "\\psi", ")", fs=fs, buff=0.08),
            fl("(", ("u_i", O), ",", ("u_j", O), ")", 0.05, "=", 0.05, ("\\delta_{ij}", K), fs=fs, buff=0.08),
            fl("\\textstyle\\sum_i", ("u_i(x)\\,u_i^*(x')", O), "=", "\\delta(x-x')", fs=fs),
            fl(("u_i", O), "\\in", FF, fs=fs),
        ]
        D = [
            fl(ligne("nombre", 24).shift(DOWN * 0.1), ("p", WHITE), fs=fs),
            fl("\\psi", "=", "\\textstyle\\int", ("dp", D_), (PB + "(p)", C_), ("v_p", O), fs=fs),
            fl((PB + "(p)", C_), 0.05, "=", 0.05, "(", ("v_p", O), ",", "\\psi", ")", fs=fs, buff=0.08),
            fl("(", ("v_p", O), ",", ("v_{p'}", O), ")", 0.05, "=", 0.05, ("\\delta(p-p')", K), fs=fs, buff=0.08),
            fl("\\textstyle\\int", ("dp", D_), ("v_p(x)\\,v_p^*(x')", O), "=", "\\delta(x-x')", fs=fs),
            fl(("v_p", O), "\\notin", FF, fs=fs),
        ]
        xg, xd, y0, pas = -3.3, 3.3, 1.92, 0.74
        t = VGroup(tx("Base discrète", 27, SOFT).move_to([xg, 2.62, 0]), tx("Base continue", 27, SOFT).move_to([xd, 2.62, 0]))
        tr = VGroup(Line([-6.4, 2.3, 0], [6.4, 2.3, 0], color=GRILLE, stroke_width=1.5),
                    Line([0, 2.85, 0], [0, y0 - 5.5 * pas, 0], color=GRILLE, stroke_width=1.5))
        self.p(FadeIn(t), Create(tr), rt=0.8)
        for i, (a, b) in enumerate(zip(G, D)):
            a.shift([xg - a.get_x(), y0 - pas * i, 0])
            b.shift([xd - b.get_x(), y0 - pas * i, 0])
            self.p(FadeIn(a, shift=UP * 0.1), rt=0.5)
            self.pause(0.5)
            self.p(FadeTransform(a.copy(), b), rt=0.9)
            self.pause(1.5)
        self.dire("Voici les trois changements du début. Un seul geste les explique : diviser par $\\sqrt{\\Delta p}$, puis faire tendre $L$ vers l'infini.")
        cads = [SurroundingRectangle(D[i], color=ABSO, buff=0.08, stroke_width=2) for i in (0, 1, 3)]
        for c in cads:
            self.p(Create(c), rt=0.6)
        self.dire("Les bases numérotées restent valables. On change d'axes parce qu'on pose une autre question : « quelle impulsion ? »")
        self.fini(0.4)
        self.p(*[FadeOut(c) for c in cads], rt=0.4)
        self.dire("Même vecteur, même recette. Seuls les axes se sont resserrés.")
        self.fini(3.5)
