"""Première spé, « De la structure à la polarité d'une entité » : cours autonome sous-titré, molécules en 3D.
Fil : les 2 schémas de Lewis de CH2Cl2 (Cl opposés ou voisins) sont 2 ombres de la même molécule.
Données : électronégativités (Pauling) H 2,20 ; C 2,55 ; Cl 3,16 ; O 3,44. Angles : 109,5° (CH4), 107° (NH3), 104,5° (H2O), 180° (CO2)."""
import math
from functools import lru_cache
import numpy as np
from manim import *
from commun import *

DOUB, POL, ANGLE = BLEU, ORANGE, ROSE            # doublets, polarisation des liaisons, angles
C_, H_, CL_, O_, N_ = "#6E645A", "#F3E9DA", "#79B957", "#E4553F", "#5877D6"      # couleurs habituelles des modèles moléculaires


# =====================================================================
#  Petite 3D : caméra Manim fixe, points tournés puis projetés, dessin du plus loin au plus près
# =====================================================================
CERCLE = Circle(radius=1.0).points.copy()


def rot(axe, a):
    c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axe])


class Vue:
    """Vue 3D : lacet, tangage (radians), échelle, centre à l'écran, légère perspective."""

    def __init__(self, lacet=0.0, tangage=0.25, echelle=1.0, centre=ORIGIN, recul=16.0):
        self.lacet, self.tangage, self.echelle = (ValueTracker(v) for v in (lacet, tangage, echelle))
        self.cx, self.cy = ValueTracker(centre[0]), ValueTracker(centre[1])
        self.recul = recul

    def __call__(self, p):
        """(point à l'écran, profondeur vers l'œil, facteur de taille)"""
        x, y, z = rot("x", self.tangage.get_value()) @ rot("y", self.lacet.get_value()) @ np.asarray(p, dtype=float)
        f = self.echelle.get_value() * self.recul / (self.recul - z)
        return np.array([self.cx.get_value() + x * f, self.cy.get_value() + y * f, 0.0]), z, f


def disque(p, r, c, op=1.0):
    m = VMobject(stroke_width=0, fill_color=c, fill_opacity=op)
    m.points = CERCLE * r + p
    return m


def _teinte(c, u):
    """u = 0 : bord dans l'ombre ; u = 1 : reflet."""
    return o_mix(o_mix(c, "#000000", 0.5), c, u / 0.55) if u < 0.55 else o_mix(c, "#FFFFFF", 0.75 * ((u - 0.55) / 0.45) ** 2)


COIN = np.array([-0.34, 0.36, 0])               # lumière en haut à gauche


def boule(p, r, c, op=1.0, n=14, brume=0.0):
    return VGroup(*[disque(p + COIN * r * u, r * (1 - 0.88 * u ** 1.15), o_mix(_teinte(c, u), FOND, brume), op)
                    for u in np.linspace(0, 1, n)])


def fleche(a, b, c, w=0.1, op=1.0):
    """Flèche pleine entre 2 points de l'écran (w : épaisseur). Vue de face (très courte) : un simple disque."""
    d = b - a
    L = np.linalg.norm(d)
    if L < 0.12:
        return VGroup(disque(b, 1.5 * w, c, op), disque(b, 0.5 * w, "#FFFFFF", 0.7 * op))
    u = d / L
    n = np.array([-u[1], u[0], 0])
    t = min(0.55 * L, 3.4 * w)
    q = b - u * t
    pts = [a + n * w / 2, q + n * w / 2, q + n * 1.45 * w, b, q - n * 1.45 * w, q - n * w / 2, a - n * w / 2]
    return VGroup(Polygon(*pts, stroke_width=1.2, stroke_color=FOND, stroke_opacity=op, fill_color=c, fill_opacity=op), disque(a, 0.01, c, 0))


def pointille(a, b, c, sw=2, op=1.0, n=14):
    """Pointillés en nombre FIXE (DashedLine en change quand la longueur varie : plantage pendant un fondu)."""
    return VGroup(*[Line(a + (b - a) * k / n, a + (b - a) * (k + 0.55) / n, color=c, stroke_width=sw, stroke_opacity=op) for k in range(n)])


@lru_cache(maxsize=200)
def _tex(s, c, fs):
    return mx(s, c, fs)


def ecrit(s, p, c=WHITE, fs=36):
    return contour(_tex(s, str(c), fs).copy().move_to(p))


def rendu(vue, prims, brouillard=0.35):
    """prims : ("b", p, r, couleur, op) boule ; ("l", p, q, épaisseur, op) liaison ; ("d", u, op, taille) doublet en ballon, issu de
    l'origine o (5e champ) ; ("f", a, b, couleur, op, épaisseur) flèche. Le tout trié en profondeur."""
    zs = [vue(q)[1] for pr in prims for q in ([pr[1]] if pr[0] in "bd" else [pr[1], pr[2]])] or [0]
    z0, dz = min(zs), max(zs) - min(zs)
    br = lambda z: brouillard * (1 - (z - z0) / dz) if dz > 0.3 else 0.0
    E = []
    for pr in prims:
        k = pr[0]
        if pr[4 if k != "d" else 2] < 0.02:
            continue
        if k == "b":
            p, z, f = vue(pr[1])
            E.append((z, boule(p, pr[2] * f, pr[3], pr[4], brume=br(z))))
        elif k == "l":
            (a, za, fa), (b, zb, fb) = vue(pr[1]), vue(pr[2])
            z = (za + zb) / 2
            E.append((z, VGroup(*[Line(a, b, stroke_width=100 * e * pr[3] * (fa + fb) / 2, color=o_mix(c, FOND, br(z)), stroke_opacity=pr[4])
                                  for e, c in ((1, "#6E6256"), (0.65, "#A89A88"), (0.25, "#E9DCC8"))])))
        elif k == "f":
            (a, za, fa), (b, zb, fb) = vue(pr[1]), vue(pr[2])
            E.append((max(za, zb) * 0.6 + min(za, zb) * 0.4 + 0.25, fleche(a, b, pr[3], pr[5] * (fa + fb) / 2, pr[4])))
        else:                                      # doublet : ballon, fin près du noyau, rond au bout
            u, op, t = np.asarray(pr[1], dtype=float), pr[2], pr[3]
            o = np.asarray(pr[4], dtype=float)
            C = []
            for s in np.linspace(0, 1, 18):
                p, z, f = vue(o + u * t * (0.3 + 0.95 * s))
                C.append((p, z, f * t * (0.06 + 0.34 * math.sin(0.5 * PI * s ** 1.15) * (1 if s < 0.85 else 1 - 2.2 * (s - 0.85) ** 2 * 4))))
            zm = np.mean([c[1] for c in C])
            C.sort(key=lambda c: c[1])
            g = VGroup()
            for v in (0.0, 0.2, 0.4, 0.55, 0.72):
                for p, z, r in C:
                    g.add(disque(p + COIN * r * v, r * (1 - 0.8 * v), o_mix(_teinte(DOUB, v), FOND, br(zm)), op))
            p, z, r = max(C, key=lambda c: c[2])
            g.add(disque(p + COIN * r * 0.95, 0.16 * r, "#FFFFFF", 0.75 * op))
            E.append((zm, g))
    # groupe PLAT, de taille constante : l'ordre peut changer pendant un fondu sans changer la structure
    return VGroup(*[x for _, m in sorted(E, key=lambda e: e[0]) for x in m])


def liaison(p, q, rp, rq, w=0.17, op=1.0):
    """Bâton entre les surfaces de 2 boules."""
    p, q = np.asarray(p, dtype=float), np.asarray(q, dtype=float)
    d = (q - p) / np.linalg.norm(q - p)
    return ("l", p + 0.9 * rp * d, q - 0.9 * rq * d, w, op)


# ---------- Géométries ----------
TETRA = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) / math.sqrt(3)
RAY = {"C": 0.42, "H": 0.27, "Cl": 0.46, "O": 0.42, "N": 0.42}
COUL = {"C": C_, "H": H_, "Cl": CL_, "O": O_, "N": N_}
LONG = {"H": 1.2, "Cl": 1.6, "O": 1.45}


def molecule(centre, liees, M=np.eye(3), doublets=(), op_d=1.0, o=(0, 0, 0)):
    """liees : [(symbole, direction)] autour de l'atome central."""
    o = np.asarray(o, dtype=float)
    P = [("b", o, RAY[centre], COUL[centre], 1.0)]
    for s, u in liees:
        q = o + M @ np.asarray(u) * LONG[s]
        P += [("b", q, RAY[s], COUL[s], 1.0), liaison(o, q, RAY[centre], RAY[s])]
    return P + [("d", M @ np.asarray(u), op_d, 1.0, o) for u in doublets]


def coude(theta):
    """2 directions séparées de theta, symétriques autour de l'axe x (eau)."""
    a = math.radians(theta) / 2
    w = np.array([0, 1, 1]) / math.sqrt(2)
    return [math.cos(a) * np.array([1.0, 0, 0]) + s * math.sin(a) * w for s in (1, -1)]


def pyramide(theta):
    """3 directions séparées 2 à 2 de theta, à l'opposé du doublet TETRA[0] (ammoniac)."""
    c = TETRA[0]
    sa = math.sqrt((1 - math.cos(math.radians(theta))) / 1.5)
    out = []
    for t in TETRA[1:]:
        r = t - (t @ c) * c
        out.append(-c * math.sqrt(1 - sa * sa) + sa * r / np.linalg.norm(r))
    return out


def pose(t):
    """Orientation de CH2Cl2 (Cl : TETRA[0] et [1]). Vue selon z : t = 0, Cl voisins ; t = 1, Cl opposés."""
    return rot("z", PI / 4) @ rot("y", -PI / 2 * t)


CH2CL2 = [("Cl", TETRA[0]), ("Cl", TETRA[1]), ("H", TETRA[2]), ("H", TETRA[3])]


def lewis(t, centre, e=1.0, fs=54):
    """Schéma de Lewis de CH2Cl2 : la molécule projetée (selon z), lettres et doublets."""
    c = np.asarray(centre, dtype=float)
    g = VGroup()
    for s, u in CH2CL2:
        q = pose(t) @ u
        d = np.array([q[0], q[1], 0]) * 1.5 * e
        L = np.linalg.norm(d)
        if L > 0.75 * e:
            n = d / L
            g.add(Line(c + n * 0.34 * e, c + d - n * 0.36 * e, stroke_width=4, color=WHITE))
        g.add(ecrit(r"\mathrm{%s}" % s, c + d, WHITE, fs * e))
        if s == "Cl":
            n = d / max(L, 1e-6)
            m = np.array([-n[1], n[0], 0])
            for v in (n, m, -m):
                w = np.array([-v[1], v[0], 0])
                k = c + d + v * (0.4 + 0.1 * abs(v[0])) * e
                g.add(Line(k - w * 0.19 * e, k + w * 0.19 * e, stroke_width=5, color=DOUB))
    g.add(ecrit(r"\mathrm{C}", c, WHITE, fs * e))
    return g


# ---------- Répulsion des doublets : trajectoires calculées une fois ----------
def angle_min(P):
    c = max(P[i] @ P[j] for i in range(len(P)) for j in range(i))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def repousser(P, duree=60.0, dt=0.01, pas=5):
    """Points d'une sphère qui se repoussent (force en 1/d²), mouvement très amorti. Renvoie les positions successives."""
    P = np.array(P, dtype=float)
    P /= np.linalg.norm(P, axis=1)[:, None]
    out = [P.copy()]
    for k in range(int(duree / dt)):
        D = P[:, None] - P[None]
        r = np.linalg.norm(D, axis=2) + np.eye(len(P))
        F = (D / r[..., None] ** 3).sum(axis=1)
        F -= (F * P).sum(axis=1)[:, None] * P
        P = P + F * dt
        P /= np.linalg.norm(P, axis=1)[:, None]
        if k % pas == 0:
            out.append(P.copy())
    fin = angle_min(P)                              # on s'arrête quand l'angle final est atteint à 0,02° près
    n = next(i for i, Q in enumerate(out) if abs(angle_min(Q) - fin) < 0.02)
    return np.array(out[:n + 1])


e_ = 0.012
CROIX = repousser([[1, 0, e_], [0, 1, -e_], [-1, 0, e_], [0, -1, -e_]])
DEUX = repousser([[1, 0.5, 0], [1, -0.5, 0.1]])
TROIS = repousser([[1, 0.4, 0], [1, -0.4, 0.05], [0.9, 0.0, 0.5]])


def instant(T, s):
    """Positions à la fraction s (0 à 1) de la trajectoire."""
    x = max(0.0, min(1.0, s)) * (len(T) - 1)
    i = min(int(x), len(T) - 2)
    P = T[i] + (T[i + 1] - T[i]) * (x - i)
    return P / np.linalg.norm(P, axis=1)[:, None]


def arc3d(vue, u, v, r, c=ANGLE, sw=4):
    th = math.acos(max(-1.0, min(1.0, float(u @ v))))
    w = v - (u @ v) * u
    if np.linalg.norm(w) < 1e-6:
        return VGroup()
    w /= np.linalg.norm(w)
    m = VMobject(stroke_color=c, stroke_width=sw)
    m.set_points_smoothly([vue(r * (math.cos(a) * u + math.sin(a) * w))[0] for a in np.linspace(0, th, 14)])
    return m


# =====================================================================
class GeometriePolarite(VideoBase):
    def construct(self):
        self.ouvrir("Première · Géométrie et polarité", "De la structure à la polarité d'une entité", "Cours")
        self.pause(1.4)
        self.demarrer()
        self.ombre()
        self.repulsion()
        self.formes()
        self.liaison_polarisee()
        self.somme_ccl4()
        self.a_vous()
        self.piege()
        self.a_retenir()

    # ---------------- outils de la vidéo ----------------
    def tourner(self, *vues, v=0.45, amp=None):
        """Rotation lente : continue (v), ou va-et-vient autour de la position actuelle (amp)."""
        for vue in vues:
            if amp is None:
                vue.lacet.add_updater(lambda m, dt: m.increment_value(v * dt))
            else:
                vue.lacet._h, vue.lacet._0 = 0.0, vue.lacet.get_value()

                def balance(m, dt):
                    m._h += dt
                    m.set_value(m._0 + amp * math.sin(v * m._h))
                vue.lacet.add_updater(balance)
            self.add(vue.lacet)

    def arreter(self, *vues):
        for vue in vues:
            vue.lacet.clear_updaters()
            self.remove(vue.lacet)

    # ---------------- 1. Le schéma de Lewis est une ombre ----------------
    def ombre(self):
        self.set_q("1 · Schéma plat")
        A = lewis(1, [-3.2, 0.0, 0], 1.15)
        B = lewis(0, [3.2, 0.0, 0], 1.15)
        nA, nB = tx("Schéma A", 30, SOFT).move_to([-3.2, 2.45, 0]), tx("Schéma B", 30, SOFT).move_to([3.2, 2.45, 0])
        self.p(FadeIn(A, shift=UP * 0.15), FadeIn(B, shift=UP * 0.15), FadeIn(nA), FadeIn(nB), rt=1.0)
        self.dire(r"Voici 2 schémas de Lewis du dichlorométhane, $\mathrm{CH_2Cl_2}.$")
        self.dire("Dans A, les 2 atomes de chlore sont opposés. Dans B, ils sont voisins.")
        self.dire("Pourtant, c'est la même molécule. Regardons-la en 3 dimensions.")
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

        vue = Vue(lacet=0.95, tangage=0.2, echelle=0.92, centre=[-2.9, 0.4, 0], recul=20)
        t, lum = ValueTracker(0.45), ValueTracker(0.0)
        X0, XF, D = -1.6, 3.3, 2.1                     # molécule, feuille, demi-côté de la feuille
        W = np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0]], dtype=float)      # (horizontale, verticale, axe) -> (z, y, x) du monde

        def scene():
            M, l = pose(t.get_value()), lum.get_value()
            # la feuille voit la molécule depuis sa face éclairée : l'horizontale du schéma est +z
            o = np.array([X0, 0, 0])
            g = VGroup(Polygon(*[vue((XF, y, z))[0] for y, z in ((-D, -D), (-D, D), (D, D), (D, -D))], stroke_width=2, stroke_color=LUM,
                               fill_color="#D9CBB3", fill_opacity=0.9))
            at = [("C", np.zeros(3))] + [(s, M @ u * LONG[s]) for s, u in CH2CL2]
            pts = [(s, W @ (p * [1, 1, -1])) for s, p in at]
            c0 = vue((XF, 0, 0))[0]
            for s, q in pts[1:]:
                b = vue((XF, q[1], q[2]))[0]
                g.add(Line(c0, b, stroke_width=11, color="#8A775E", stroke_opacity=l))
            for s, q in pts:
                r = RAY[s]
                ov = [vue((XF, q[1] + r * math.cos(a), q[2] + r * math.sin(a)))[0] for a in np.linspace(0, TAU, 28, endpoint=False)]
                g.add(Polygon(*ov, stroke_width=0, fill_color="#8A775E", fill_opacity=l))
            for s, q in pts:
                a, b = vue(o + q)[0], vue((XF, q[1], q[2]))[0]
                g.add(Line(a, b, stroke_width=2, color=ABSO, stroke_opacity=0.5 * l))
            P = [("b", o + q, RAY[s], COUL[s], 1.0) for s, q in pts] + [liaison(o, o + q, RAY["C"], RAY[s]) for s, q in pts[1:]]
            return g.add(rendu(vue, P))
        d3 = always_redraw(scene)
        plat = always_redraw(lambda: lewis(t.get_value(), [4.4, 0.1, 0], 1.0))
        self.p(FadeIn(d3), rt=1.0)
        self.dire("Éclairons la molécule : son ombre se dessine sur la feuille.", lire=1.4)
        self.p(lum.animate.set_value(1), rt=1.2)
        self.p(FadeIn(plat), rt=0.8)
        self.pause(0.8)
        self.dire("Selon son orientation, l'ombre est le schéma A…", lire=0.9)
        self.p(t.animate.set_value(1), rt=3.0)
        nom = tx("Schéma A", 30, SOFT).move_to([4.4, 2.5, 0])
        self.p(FadeIn(nom), rt=0.4)
        self.pause(1.2)
        self.dire("… ou le schéma B. La molécule, elle, n'a pas changé : elle a tourné.", lire=1.8)
        self.p(FadeOut(nom), rt=0.3)
        self.p(t.animate.set_value(0), rt=4.0)
        nom = tx("Schéma B", 30, SOFT).move_to([4.4, 2.5, 0])
        self.p(FadeIn(nom), rt=0.4)
        self.pause(1.0)
        self.dire("Un schéma de Lewis dit qui est lié à qui. Il ne donne pas les vrais angles.")
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- 2. La répulsion fabrique l'angle ----------------
    def repulsion(self):
        self.set_q("2 · Répulsion")
        vue = Vue(lacet=0.0, tangage=0.0, echelle=1.55, centre=[-2.6, 0.4, 0])
        s = ValueTracker(0.0)

        def dessin():
            P = instant(CROIX, s.get_value()) if s.get_value() > 0.001 else np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0.0]])
            g = rendu(vue, [("b", np.zeros(3), 0.34, C_, 1.0)] + [("d", u, 1.0, 1.0, (0, 0, 0)) for u in P])
            return g.add(arc3d(vue, P[0], P[1], 0.95))
        d = always_redraw(dessin)
        self.p(FadeIn(d), rt=0.9)
        self.dire("Autour du carbone : 4 doublets d'électrons, dessinés comme des ballons.")
        th = mx(r"\theta =", ANGLE, 72)
        nb = Nombre(90.0, num_decimal_places=1, font_size=72, color=ANGLE)
        dg = mx(r"^{\circ}", ANGLE, 72)
        VGroup(th, nb, dg).arrange(RIGHT, buff=0.2).move_to([3.7, 0.8, 0])

        def suivre(m):
            P = instant(CROIX, s.get_value())
            m.set_value(90.0 if s.get_value() < 0.001 else angle_min(P)).next_to(th, RIGHT, buff=0.2)
        nb.add_updater(suivre)
        dg.add_updater(lambda m: m.next_to(nb, RIGHT, buff=0.06).align_to(nb, UP))
        leg = tx("Angle entre 2 doublets voisins", 24, SOFT).next_to(VGroup(th, nb, dg), DOWN, buff=0.35)
        self.p(FadeIn(th), FadeIn(nb), FadeIn(dg), FadeIn(leg), rt=0.6)
        self.dire("À plat, en croix, ils sont à 90°. Mais tous sont chargés négativement : ils se repoussent.")
        self.p(vue.tangage.animate.set_value(0.42), vue.lacet.animate.set_value(0.5), rt=1.8)
        self.dire("Laissons-les s'écarter : ils quittent le plan !", lire=1.0)
        self.tourner(vue, v=0.28)
        self.p(s.animate(rate_func=linear).set_value(1), rt=8.0)
        nb.clear_updaters()
        lu = self.briller(nb, rt=0.6)
        self.dire("Écartés au maximum, ils pointent vers les 4 sommets d'un tétraèdre : 109,5° au lieu de 90°.")
        # tétraèdre
        P = CROIX[-1]
        ar = always_redraw(lambda: VGroup(*[pointille(vue(1.28 * P[i])[0], vue(1.28 * P[j])[0], CLAIR)
                                            for i in range(4) for j in range(i)]))
        self.p(FadeIn(ar), rt=0.8)
        self.pause(2.6)
        self.arreter(vue)
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)
        # 2, 3, 4 : la même règle
        vs = [Vue(lacet=0.3, tangage=0.35, echelle=1.05, centre=[x, 0.95, 0]) for x in (-4.4, 0, 4.4)]
        q = ValueTracker(0.0)
        cas = [DEUX, TROIS, CROIX]
        ds = [always_redraw(lambda v=v, T=T, a=a: rendu(v, [("b", np.zeros(3), 0.34, C_, 1.0)] + [("d", u, 1.0, 1.0, (0, 0, 0)) for u in instant(T, a + (1 - a) * q.get_value())]))
              for v, T, a in zip(vs, cas, (0.0, 0.0, 0.45))]
        noms = VGroup()
        for x, a, b in ((-4.4, "2 directions : une droite", r"180^{\circ}"), (0, "3 directions : un plan", r"120^{\circ}"), (4.4, "4 directions : un tétraèdre", r"109{,}5^{\circ}")):
            noms.add(VGroup(mx(b, ANGLE, 54), tx(a, 23, WHITE)).arrange(DOWN, buff=0.2).move_to([x, -1.35, 0]))
        self.p(*[FadeIn(m) for m in ds], rt=0.7)
        self.dire("Même règle pour tous : les doublets s'écartent le plus possible.", lire=1.2)
        self.tourner(*vs, v=0.4, amp=0.35)
        self.p(q.animate(rate_func=lambda x: 1 - (1 - x) ** 2).set_value(1), rt=4.0)
        self.p(LaggedStart(*[FadeIn(n, shift=UP * 0.15) for n in noms], lag_ratio=0.3), rt=1.4)
        self.dire("Une liaison double compte pour une seule direction.")
        self.arreter(*vs)
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- 3. Liants, non liants : le nom de la forme ----------------
    def formes(self):
        self.set_q("3 · Doublets non liants")
        X = (-4.4, 0, 4.4)
        M = rot("x", -0.25) @ rot("z", -0.95) @ rot("y", 0.5)
        MN = rot("z", math.atan2(TETRA[0][0], TETRA[0][1])) @ rot("y", 0.35)          # doublet de N vers le haut
        ME = rot("z", -PI / 2) @ rot("x", 0.55)                                         # H de l'eau vers le bas
        vs = [Vue(lacet=-0.35, tangage=0.16, echelle=1.0, centre=[x, 1.2, 0]) for x in X]
        op, op4 = ValueTracker(1.0), ValueTracker(1.0)
        mols = [lambda: molecule("C", [("H", u) for u in TETRA], M, TETRA, op4.get_value()),
                lambda: molecule("N", [("H", u) for u in pyramide(107)], MN, [TETRA[0]], op.get_value()),
                lambda: molecule("O", [("H", u) for u in coude(104.5)], ME, [TETRA[2], TETRA[3]], op.get_value())]
        ds = [always_redraw(lambda v=v, f=f: rendu(v, f())) for v, f in zip(vs, mols)]
        self.tourner(*vs, v=0.7, amp=0.55)
        lab = VGroup(*[VGroup(mx(r"\mathrm{%s}" % f, WHITE, 52), tx(n, 28, WHITE), mx(a + r"^{\circ}", ANGLE, 46)).arrange(DOWN, buff=0.16).move_to([x, -1.05, 0])
                       for x, f, n, a in zip(X, ("CH_4", "NH_3", "H_2O"), ("Tétraédrique", "Pyramidale", "Coudée"), ("109{,}5", "107", "104{,}5"))])
        self.p(FadeIn(ds[0]), FadeIn(lab[0][0]), rt=0.8)
        self.dire("Méthane : 4 doublets liants. Chaque ballon relie le carbone à un atome H.", lire=3.0)
        self.p(op4.animate.set_value(0.0), rt=1.4)
        self.pause(1.0)
        self.p(FadeIn(ds[1]), FadeIn(lab[1][0]), rt=0.8)
        self.dire("Ammoniac : 3 doublets liants et 1 non liant, en bleu. Il prend sa place, lui aussi.")
        self.p(FadeIn(ds[2]), FadeIn(lab[2][0]), rt=0.8)
        self.dire("Eau : 2 doublets liants et 2 non liants. Toujours 4 directions.")
        self.dire("Mais on nomme la forme d'après les atomes seuls : on efface les doublets.", lire=1.6)
        self.p(op.animate.set_value(0.0), rt=1.6)
        self.p(LaggedStart(*[FadeIn(l[1], shift=UP * 0.1) for l in lab], lag_ratio=0.35), rt=1.6)
        self.p(op.animate.set_value(1.0), *[FadeIn(l[2]) for l in lab], rt=1.2)
        self.dire("Les doublets non liants repoussent un peu plus fort : l'angle se resserre.")
        self.arreter(*vs)
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- 4. Une liaison polarisée = une flèche ----------------
    def liaison_polarisee(self):
        self.set_q("4 · Liaison polarisée")

        def ligne(y, s, dx, chi1, chi2):
            a, b = np.array([-4.2, y, 0]), np.array([-0.2, y, 0])
            r1, r2 = 0.62, (0.72 if s == "Cl" else 0.45)
            baton = VGroup(*[Line(a, b, stroke_width=100 * e, color=c) for e, c in ((0.2, "#6E6256"), (0.13, "#A89A88"), (0.05, "#E9DCC8"))])
            A = VGroup(boule(a, r1, C_), mx(r"\mathrm{C}", WHITE, 48).move_to(a))
            B = VGroup(boule(b, r2, COUL[s]), mx(r"\mathrm{%s}" % s, FOND if s == "H" else WHITE, 48).move_to(b))
            el = VGroup(electron(0.13, DOUB), electron(0.13, DOUB)).arrange(DOWN, buff=0.06).move_to((a + b) / 2)
            ka = mx(r"\chi = " + chi1, SOFT, 34).next_to(A, DOWN, buff=0.2)
            kb = mx(r"\chi = " + chi2, SOFT, 34).next_to(B, DOWN, buff=0.2).set_y(ka.get_y())
            return a, b, VGroup(baton, A, B), el, VGroup(ka, kb)
        a, b, m1, e1, k1 = ligne(1.55, "Cl", 0.8, r"2{,}55", r"3{,}16")
        self.p(FadeIn(m1), FadeIn(e1), rt=0.8)
        self.p(FadeIn(k1), rt=0.5)
        self.dire(r"L'électronégativité $\chi$ mesure la force avec laquelle un atome attire le doublet de la liaison.")
        self.dire("Le chlore est plus électronégatif que le carbone : le doublet se rapproche de lui.", lire=2.2)
        self.p(e1.animate.shift(RIGHT * 0.75), rt=1.6)
        dp, dm = mx(r"\delta^{+}", POL, 52).move_to(a + UP * 1.0), mx(r"\delta^{-}", POL, 52).move_to(b + UP * 1.05)
        self.p(FadeIn(dp, shift=UP * 0.1), FadeIn(dm, shift=UP * 0.1), rt=0.6)
        ec = mx(r"3{,}16 - 2{,}55 = 0{,}61", WHITE, 44).move_to([4.0, 2.0, 0])
        v1 = tx("Liaison polarisée", 28, POL).next_to(ec, DOWN, buff=0.25)
        self.p(FadeIn(ec), rt=0.6)
        self.p(FadeIn(v1), rt=0.4)
        fl = fleche(a + RIGHT * 0.7, b + LEFT * 0.78, POL, 0.15)
        self.dire("On résume par une flèche, vers l'atome le plus électronégatif.", lire=1.4)
        self.p(FadeOut(e1), GrowFromPoint(fl, a + RIGHT * 0.7), rt=1.2)
        self.pause(0.8)
        a2, b2, m2, e2, k2 = ligne(-0.95, "H", 0.0, r"2{,}55", r"2{,}20")
        ec2 = mx(r"2{,}55 - 2{,}20 = 0{,}35", WHITE, 44).move_to([4.0, -0.6, 0])
        v2 = tx("Quasi apolaire : pas de flèche", 24, SOFT).next_to(ec2, DOWN, buff=0.25)
        self.p(FadeIn(m2), FadeIn(e2), FadeIn(k2), rt=0.7)
        self.p(FadeIn(ec2), FadeIn(v2), rt=0.6)
        self.dire("Entre C et H, l'écart est faible : on néglige la polarisation.")
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- 5. CCl4 : la somme se referme ----------------
    def somme_ccl4(self):
        self.set_q("5 · Somme des flèches")
        M = rot("z", 0.25)                              # ordre choisi : la boucle fermée, vue de face, est presque un carré
        U = [M @ TETRA[i] for i in (0, 1, 3, 2)]
        v1 = Vue(lacet=0.35, tangage=0.3, echelle=1.05, centre=[-3.6, 0.3, 0])
        v2 = Vue(lacet=0.35, tangage=0.3, echelle=1.7, centre=[3.3, -0.1, 0])
        v2.lacet = v1.lacet                             # même orientation : une flèche se déplace sans tourner
        voir = ValueTracker(0.0)
        S = [ValueTracker(0.0) for _ in U]
        lg = 1.35
        sommet = [sum((U[j] for j in range(i)), np.zeros(3)) * lg for i in range(5)]
        ctr = sum(sommet[:4]) / 4
        self.tourner(v1, v=0.5, amp=0.45)                # va-et-vient : la boucle n'est jamais vue par la tranche
        mol = always_redraw(lambda: rendu(v1, molecule("C", [("Cl", u) for u in U])
                                          + [("f", u * 0.3, u * 1.32, POL, voir.get_value(), 0.13) for u in U]))

        def volantes():
            g = []
            for i, u in enumerate(U):
                s = S[i].get_value()
                if s < 0.002:
                    continue
                (a1, z, f), (b1, _, _) = v1(u * 0.0), v1(u * lg)
                (a2, z2, _), (b2, _, _) = v2(sommet[i] - ctr), v2(sommet[i] + u * lg - ctr)
                k = s * s * (3 - 2 * s)
                h = UP * 0.5 * math.sin(PI * k)
                g.append((z2, fleche(a1 + (a2 - a1) * k + h, b1 + (b2 - b1) * k + h, POL, 0.13 * f * (1 + 0.35 * k))))
                if s > 0.98:
                    m = (a2 + b2) / 2
                    c = v2(np.zeros(3))[0]
                    w = m - c
                    g.append((9, ecrit(r"\vec{p_%d}" % (i + 1), m + 0.42 * w / max(np.linalg.norm(w), 0.3), POL, 44)))
            return VGroup(*[m for _, m in sorted(g, key=lambda e: e[0])])
        self.p(FadeIn(mol), rt=0.8)
        nom = mx(r"\mathrm{CCl_4}", WHITE, 54).move_to([-5.9, 2.0, 0])
        self.p(FadeIn(nom), rt=0.4)
        self.dire("Le tétrachlorométhane a 4 liaisons C–Cl, toutes polarisées.", lire=1.6)
        self.p(voir.animate.set_value(1.0), rt=1.2)
        self.dire("Est-il polaire ? Ajoutons les 4 flèches : on les met bout à bout, sans les tourner.", lire=2.8)
        bout = always_redraw(volantes)
        self.add(bout)
        F = MathTex(r"\vec{p_1}", "+", r"\vec{p_2}", "+", r"\vec{p_3}", "+", r"\vec{p_4}", "=", r"\vec{0}", font_size=64).move_to([3.3, 2.35, 0])
        for i in (0, 2, 4, 6):
            F[i].set_color(POL)
        F[8].set_color(RES)
        for i in range(4):
            self.p(S[i].animate(rate_func=linear).set_value(1), *([FadeIn(F[2 * i - 1])] if i else []), FadeIn(F[2 * i]), rt=1.5)
        self.p(Write(F[7]), Write(F[8]), rt=0.6)
        self.briller(F[8], rt=0.6)
        self.dire("La 4ᵉ flèche ramène au point de départ : la boucle se ferme, la somme est nulle.")
        self.dire("4 liaisons polarisées, mais une molécule apolaire : la géométrie compense tout.")
        self.pause(1.0)
        self.arreter(v1)
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- 6. À vous : CO2 et H2O ----------------
    def a_vous(self):
        self.set_q("6 · À vous")
        vc = Vue(lacet=0.25, tangage=0.12, echelle=1.0, centre=[-3.5, 1.45, 0])
        ve = Vue(lacet=0.0, tangage=0.0, echelle=1.15, centre=[3.5, 1.75, 0])
        voir = ValueTracker(0.0)
        k = ValueTracker(0.0)

        def co2():
            P = [("b", np.zeros(3), RAY["C"], C_, 1.0)]
            for s in (1, -1):
                q = np.array([s * 1.65, 0, 0])
                P.append(("b", q, RAY["O"], O_, 1.0))
                P += [("l", np.array([s * 0.3, d, 0]), np.array([s * 1.35, d, 0]), 0.11, 1.0) for d in (0.13, -0.13)]
                P.append(("f", np.array([s * 0.3, 0, 0.1]), np.array([s * 1.4, 0, 0.1]), POL, voir.get_value(), 0.13))
            return rendu(vc, P)
        a = math.radians(104.5 / 2)
        H = [np.array([s * math.sin(a), -math.cos(a), 0]) * 1.3 for s in (-1, 1)]

        def eau():
            P = [("b", np.zeros(3), RAY["O"], O_, 1.0)]
            for h in H:
                P += [("b", h, RAY["H"], H_, 1.0), liaison(np.zeros(3), h, RAY["O"], RAY["H"]), ("f", h * 0.88 + [0, 0, 0.3], h * 0.2 + [0, 0, 0.3], POL, voir.get_value(), 0.13)]
            return rendu(ve, P)
        dc, de = always_redraw(co2), always_redraw(eau)
        nc, ne = mx(r"\mathrm{CO_2}", WHITE, 54).move_to([-6.0, 2.4, 0]), mx(r"\mathrm{H_2O}", WHITE, 54).move_to([1.2, 2.4, 0])
        self.p(FadeIn(dc), FadeIn(de), FadeIn(nc), FadeIn(ne), rt=0.8)
        self.dire(r"Avec $\chi = 3{,}44$, l'oxygène attire plus que C et H : chaque molécule a 2 liaisons polarisées.", lire=3.4)
        self.p(voir.animate.set_value(1.0), rt=1.0)
        self.dire("À vous : laquelle de ces 2 molécules est polaire ? Additionnez les flèches.", lire=6.5)
        # sommes, dessinées sous chaque molécule
        L = 1.5
        c1 = np.array([-3.5 - L / 2, -0.55, 0])
        f1, f2 = fleche(c1 + UP * 0.13, c1 + RIGHT * L + UP * 0.13, POL, 0.13), fleche(c1 + RIGHT * L + DOWN * 0.13, c1 + DOWN * 0.13, POL, 0.13)
        u1, u2 = (np.array([s * math.sin(a), math.cos(a), 0]) * L for s in (1, -1))
        o = np.array([2.5, -1.55, 0])
        g1, g2 = fleche(o, o + u1, POL, 0.13), fleche(o + u1, o + u1 + u2, POL, 0.13)
        som = fleche(o, o + u1 + u2, RES, 0.16)
        self.p(FadeIn(f1, shift=DOWN * 0.8), rt=0.8)
        self.p(FadeIn(f2, shift=DOWN * 0.8), rt=0.8)
        r1 = VGroup(mx(r"\vec{p_1} + \vec{p_2} = \vec{0}", WHITE, 46), tx("Apolaire", 34, RES, bold=True)).arrange(DOWN, buff=0.2).move_to([-3.5, -1.45, 0])
        self.p(FadeIn(r1), rt=0.6)
        self.dire("Dioxyde de carbone : molécule droite, 2 flèches opposées, somme nulle.")
        self.p(FadeIn(g1, shift=DOWN * 0.8), rt=0.8)
        self.p(FadeIn(g2, shift=DOWN * 0.8), rt=0.8)
        self.p(GrowFromPoint(som, o), rt=0.9)
        r2 = VGroup(mx(r"\vec{p_1} + \vec{p_2} \neq \vec{0}", WHITE, 46), tx("Polaire", 34, RES, bold=True)).arrange(DOWN, buff=0.2).move_to([5.2, -0.95, 0])
        self.p(FadeIn(r2), rt=0.6)
        self.dire("Eau : molécule coudée, les flèches ne se compensent plus. L'eau est polaire.")
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- 7. Retour au piège ----------------
    def piege(self):
        self.set_q("7 · Retour au piège")
        cA, cB = np.array([-3.4, 0.45, 0]), np.array([3.4, 0.45, 0])
        A, B = lewis(1, cA, 1.1), lewis(0, cB, 1.1)
        self.p(FadeIn(A), FadeIn(B), rt=0.7)

        def plates(t, c):
            g = VGroup()
            for i in (0, 1):
                q = pose(t) @ TETRA[i]
                d = np.array([q[0], q[1], 0]) * 1.5 * 1.1
                n = d / np.linalg.norm(d)
                g.add(fleche(c + n * 0.36, c + d - n * 0.36, POL, 0.13))
            return g
        fA, fB = plates(1, cA), plates(0, cB)
        self.p(FadeIn(fA), FadeIn(fB), rt=0.7)
        tA = tx("Somme nulle : apolaire ?", 30, WHITE).move_to([-3.4, -1.85, 0])
        tB = tx("Somme non nulle : polaire ?", 30, WHITE).move_to([3.4, -1.85, 0])
        self.p(FadeIn(tA), rt=0.5)
        self.p(FadeIn(tB), rt=0.5)
        self.dire("Sur le papier, A et B se contredisent. Or c'est la même molécule !")
        self.p(Create(barre(tA)), rt=0.7)
        self.dire("Le schéma A trompe : il cache une dimension.")
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

        vue = Vue(lacet=0.0, tangage=0.0, echelle=1.35, centre=[-2.4, 0.35, 0], recul=22)
        t, som = ValueTracker(1.0), ValueTracker(0.0)

        def dessin():
            M = pose(t.get_value())
            u, v = M @ TETRA[0], M @ TETRA[1]
            R = (u + v) * 1.25
            P = molecule("C", CH2CL2, M) + [("f", w * 0.3, w * 1.3, POL, 1.0, 0.13) for w in (u, v)]
            g = rendu(vue, P)
            if som.get_value() > 0.02:
                a, b, o = vue(u * 1.25)[0], vue(v * 1.25)[0], vue(np.zeros(3))[0]
                r = vue(R)[0]
                for q in (a, b):
                    if np.linalg.norm(r - q) > 0.1:
                        g.add(pointille(q, r, SOFT, 2.5, som.get_value()))
                g.add(fleche(o, r, RES, 0.17 * vue(R)[2], som.get_value()))
            return g
        d = always_redraw(dessin)
        self.p(FadeIn(d), rt=0.8)
        nom = tx("Vue du schéma A", 28, SOFT).move_to([3.9, 1.9, 0])
        self.p(FadeIn(nom), rt=0.4)
        self.dire("Voici la vraie molécule, vue comme dans le schéma A. Ajoutons les 2 flèches.", lire=2.4)
        self.p(som.animate.set_value(1), rt=1.2)
        self.dire("La somme semble réduite à un point : en fait, elle pointe vers nous.", lire=2.8)
        self.p(FadeOut(nom), rt=0.3)
        self.p(t.animate.set_value(0.0), rt=6.0)
        nom = tx("Vue du schéma B", 28, SOFT).move_to([3.9, 1.9, 0])
        F = mx(r"\vec{p_1} + \vec{p_2} \neq \vec{0}", WHITE, 60).move_to([3.9, 0.7, 0])
        R = tx("Molécule polaire", 36, RES, bold=True).move_to([3.9, -0.3, 0])
        self.p(FadeIn(nom), rt=0.4)
        self.p(Write(F), rt=0.8)
        self.p(FadeIn(R), rt=0.5)
        self.briller(R, rt=0.6)
        self.dire("On tourne la molécule, et la somme apparaît. Le dichlorométhane est polaire.")
        self.p(vue.lacet.animate.set_value(0.9), vue.tangage.animate.set_value(0.35), rt=3.0)
        self.dire("La somme est la même quel que soit le point de vue : c'est la 3D qui décide.")
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- À retenir ----------------
    def a_retenir(self):
        self.set_q("À retenir")
        P = CROIX[-1]
        y = (1.75, 0.0, -1.75)
        vi = [Vue(lacet=0.5, tangage=0.4, echelle=0.5, centre=[-5.3, y[0], 0]), Vue(lacet=0.0, tangage=0.2, echelle=0.4, centre=[-5.3, y[1], 0]),
              Vue(lacet=0.0, tangage=0.0, echelle=0.62, centre=[-5.3, y[2] + 0.2, 0])]
        a = math.radians(104.5 / 2)
        H = [np.array([s * math.sin(a), -math.cos(a), 0]) * 1.3 for s in (-1, 1)]
        ics = [always_redraw(lambda: rendu(vi[0], [("b", np.zeros(3), 0.34, C_, 1.0)] + [("d", u, 1.0, 1.0, (0, 0, 0)) for u in P])),
               always_redraw(lambda: rendu(vi[1], molecule("C", CH2CL2, pose(0.6)))),
               VGroup(rendu(vi[2], [("b", np.zeros(3), RAY["O"], O_, 1.0)] + [("b", h, RAY["H"], H_, 1.0) for h in H] + [liaison(np.zeros(3), h, RAY["O"], RAY["H"]) for h in H]),
                      fleche(np.array([-5.3, y[2] - 0.5, 0]), np.array([-5.3, y[2] + 0.75, 0]), RES, 0.12))]
        self.tourner(vi[0], vi[1], v=0.6)
        S = ["Les doublets se repoussent et s'écartent au maximum : c'est ce qui fixe la géométrie.",
             "Un schéma de Lewis est plat, la molécule ne l'est pas toujours.",
             "Molécule polaire : des liaisons polarisées dont la somme n'est pas nulle."]
        for ic, s, yy in zip(ics, S, y):
            t = paragraphe(s, 30, WHITE, w=10.0)
            t.shift(np.array([-3.9, yy, 0]) - t.get_left())
            self.p(FadeIn(ic), FadeIn(t, shift=UP * 0.15), rt=0.8)
            self.pause(3.0)
        self.pause(4.0)
        self.arreter(vi[0], vi[1])
