"""Vidéo exemple (3 min, sous-titrée) : tout ce que les chantiers ont produit, sur un vrai cas de cours.
Fil unique : une solution de permanganate de potassium, de l'ion (3D) à la loi de Beer-Lambert.
Valeurs : 25,0 mL à 4,00e-4 mol/L dilués dans 100,0 mL -> 1,00e-4 mol/L ; k = 2,30e3 L/mol (525 nm, cuve de 1 cm)
-> A = 0,920 puis 0,230 ; lumière transmise 10^(-A) = 12 % puis 59 %, soit 3 et 15 photons sur 25."""
import math
import numpy as np
from manim import *
from commun import *

PERM = SOLUTE                    # couleur réelle de la solution
LUM_V = "#4FD65A"                # lumière verte (525 nm)
OXY, MANG, HYD = "#E4553F", "#9A86B8", "#F3E9DA"      # couleurs habituelles des modèles moléculaires
UL_MOL = r"\mathrm{mol\cdot L^{-1}}"
CP, VP = r"C_{\mathrm{pipette}}", r"V_{\mathrm{pipette}}"
CF, VF = r"C_{\mathrm{fiole}}", r"V_{\mathrm{fiole}}"
OP4, OP1 = 0.72, 0.2             # opacité de la solution concentrée, puis diluée


# =====================================================================
#  Petite 3D : la caméra Manim reste fixe, les points sont tournés puis projetés
# =====================================================================
CERCLE = Circle(radius=1.0).points.copy()


class Vue:
    """Vue 3D : lacet et tangage (radians), échelle, centre à l'écran, légère perspective."""

    def __init__(self, lacet=0.0, tangage=0.3, echelle=1.0, centre=ORIGIN, recul=14.0):
        self.lacet, self.tangage, self.echelle = (ValueTracker(v) for v in (lacet, tangage, echelle))
        self.cx, self.cy = ValueTracker(centre[0]), ValueTracker(centre[1])
        self.recul = recul

    def __call__(self, p):
        """Renvoie (point à l'écran, profondeur vers l'œil, facteur de taille)."""
        a, b, s = self.lacet.get_value(), self.tangage.get_value(), self.echelle.get_value()
        x, y, z = p
        x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
        y, z = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)
        f = s * self.recul / (self.recul - z)
        return np.array([self.cx.get_value() + x * f, self.cy.get_value() + y * f, 0.0]), z, f


def disque(p, r, c, op=1.0):
    m = VMobject(stroke_width=0, fill_color=c, fill_opacity=op)
    m.points = CERCLE * r + p
    return m


def boule(p, r, c, op=1.0, n=14, brume=0.0):
    """Boule éclairée d'en haut à gauche : disques emboîtés, du bord sombre au reflet clair."""
    g = VGroup()
    for k in range(n):
        u = k / (n - 1)
        col = o_mix(o_mix(c, "#000000", 0.5), c, min(1.0, u / 0.55)) if u < 0.55 else o_mix(c, "#FFFFFF", 0.75 * ((u - 0.55) / 0.45) ** 2)
        g.add(disque(p + np.array([-0.34, 0.36, 0]) * r * u, r * (1 - 0.88 * u ** 1.15), o_mix(col, FOND, brume), op))
    return g


def dessiner_molecules(vue, atomes, liaisons, op=1.0):
    """atomes : (position, rayon, couleur, opacité) ; liaisons : (i, j). Du plus loin au plus près."""
    A = [(*vue(p), p, r, c, o * op) for p, r, c, o in atomes]
    zs = [a[1] for a in A]
    z0, dz = min(zs), max(1e-6, max(zs) - min(zs))
    brume = lambda z: 0.42 * (1 - (z - z0) / dz) if dz > 0.1 else 0.0
    elems = [(a[1], boule(a[0], a[4] * a[2], a[5], a[6], brume=brume(a[1]))) for a in A if a[6] > 0.01]
    for i, j in liaisons:
        if min(A[i][6], A[j][6]) <= 0.01:
            continue
        p, q = np.array(A[i][3]), np.array(A[j][3])
        d = (q - p) / np.linalg.norm(q - p)
        (a, za, fa), (b, zb, fb) = vue(p + d * A[i][4] * 0.9), vue(q - d * A[j][4] * 0.9)
        l = VGroup()
        for e, c in ((0.2, "#6E6256"), (0.13, "#A89A88"), (0.05, "#E9DCC8")):
            l.add(Line(a, b, stroke_width=100 * e * (fa + fb) / 2, color=o_mix(c, FOND, brume((za + zb) / 2)),
                       stroke_opacity=min(A[i][6], A[j][6])))
        elems.append(((za + zb) / 2, l))
    return VGroup(*[m for _, m in sorted(elems, key=lambda e: e[0])])


# ---------- Ion permanganate : Mn au centre, 4 O aux sommets d'un tétraèdre (Mn-O : 1,6 Å) ----------
TETRA = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) / math.sqrt(3)
ION = [((0, 0, 0), 0.62, MANG, 1.0)] + [(tuple(1.6 * d), 0.5, OXY, 1.0) for d in TETRA]
LIAISONS_ION = [(0, k) for k in range(1, 5)]


def eau_autour(k, loin):
    """k-ième molécule d'eau, un H tourné vers l'ion (chargé −). loin = 0 : en place ; 1 : à l'extérieur."""
    n = 8
    y = 1 - 2 * (k + 0.5) / n
    a = k * math.pi * (3 - math.sqrt(5))
    u = np.array([math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)])
    v = np.cross(u, [0.3, 1.0, 0.2])
    v /= np.linalg.norm(v)
    O = u * (3.7 + 2.5 * loin)
    t = math.radians(104.5)
    H1 = O - 0.96 * u
    H2 = O + 0.96 * (-math.cos(t) * u + math.sin(t) * v)
    return O, H1, H2


# ---------- Faisceau 3D qui traverse la solution ----------
class Faisceau:
    """Faisceau cylindrique de lumière qui traverse une tranche de solution. 25 photons envoyés, un nombre fixé ressort."""
    X0, XA, XB, X1, R = -4.35, -1.35, 1.35, 4.35, 0.6

    def __init__(self, vue, n_ions, transmis, A, graine, horloge):
        self.vue, self.A, self.h = vue, A, horloge
        rnd = np.random.default_rng(graine)
        ions = []
        while len(ions) < n_ions:                     # ions répartis dans le faisceau, sans se toucher
            y, z = rnd.uniform(-0.5, 0.5, 2)
            x = rnd.uniform(self.XA + 0.2, self.XB - 0.2)
            if math.hypot(y, z) < 0.48 and all(np.linalg.norm(np.array([x, y, z]) - q) > 0.33 for q in ions):
                ions.append(np.array([x, y, z]))
        self.ions = ions
        self.autour = []                               # autant d'ions hors du faisceau : la solution est homogène
        while len(self.autour) < n_ions:
            q = np.array([rnd.uniform(self.XA + 0.2, self.XB - 0.2), *rnd.uniform(-0.68, 0.68, 2)])
            if math.hypot(q[1], q[2]) > 0.72 and all(np.linalg.norm(q - w) > 0.3 for w in ions + self.autour):
                self.autour.append(q)
        ordre = rnd.permutation(25)
        self.photons = []                              # (instant de départ, y, z, abscisse d'absorption ou None, ion)
        for i in range(25):
            if ordre[i] < transmis:
                while True:
                    y, z = rnd.uniform(-0.55, 0.55, 2)
                    d = min(math.hypot(y - q[1], z - q[2]) for q in ions)
                    if math.hypot(y, z) < 0.55 and d > (0.1 if n_ions > 8 else 0.16):
                        break
                self.photons.append((0.32 * i, y, z, None, None))
            else:
                k = int(rnd.integers(n_ions))
                self.photons.append((0.32 * i, ions[k][1], ions[k][2], ions[k][0], k))

    V = 2.3                                            # vitesse à l'écran (unités par seconde)

    def recus(self):
        t = self.h.get_value()
        return sum(1 for t0, y, z, xa, k in self.photons if xa is None and self.X0 + self.V * (t - t0) >= self.X1 - 0.1)

    def section(self, x, n=40):
        return np.array([self.vue((x, self.R * math.cos(a), self.R * math.sin(a)))[0] for a in np.linspace(0, TAU, n, endpoint=False)])

    def tranche(self, xa, xb, op):
        """Morceau de faisceau entre xa et xb : les morceaux se touchent sans se recouvrir."""
        P, Q = self.section(xa), self.section(xb)
        d = Q.mean(axis=0) - P.mean(axis=0)
        s = d[0] * (P - P.mean(axis=0))[:, 1] - d[1] * (P - P.mean(axis=0))[:, 0]
        i, j = int(np.argmax(s)), int(np.argmin(s))
        n = len(P)
        arc1 = [(i + k) % n for k in range((j - i) % n + 1)]
        arc2 = [(i - k) % n for k in range((i - j) % n + 1)]
        arc = min((arc1, arc2), key=lambda a: P[a][:, 0].mean())
        return Polygon(*P[arc], *Q[arc][::-1], stroke_width=0, fill_color=LUM_V, fill_opacity=op)

    def dessin(self):
        t = self.h.get_value()
        T = 10 ** (-self.A)
        avance = min(self.X1, self.X0 + 4.5 * t)        # le faisceau s'allume de gauche à droite
        g = VGroup()
        # tranche de solution (pavé translucide)
        a = 0.8
        S = {(i, j, k): self.vue((self.XA if i == 0 else self.XB, (-a, a)[j], (-a, a)[k]))[0]
             for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        face = lambda *c, o: Polygon(*[S[q] for q in c], stroke_width=0, fill_color=PERM, fill_opacity=o)
        o = 0.32 if self.A > 0.5 else 0.1
        g.add(face((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), o=o), face((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0), o=o))
        if avance > self.X0 + 0.05:
            bornes = [self.X0] + list(np.linspace(self.XA, self.XB, 13)) + [self.X1]
            for xa, xb in zip(bornes[:-1], bornes[1:]):
                if avance <= xa:
                    break
                xb = min(xb, avance)
                u = min(1.0, max(0.0, ((xa + xb) / 2 - self.XA) / (self.XB - self.XA)))
                g.add(self.tranche(xa, xb, 0.42 * T ** u))
            u = min(1.0, max(0.0, (avance - self.XA) / (self.XB - self.XA)))
            g.add(Polygon(*self.section(avance), stroke_width=0, fill_color=o_mix(LUM_V, WHITE, 0.25), fill_opacity=0.5 * T ** u))
        elems = []
        for k, q in enumerate(self.ions):
            p, z, f = self.vue(q)
            choc = max([0.0] + [math.exp(-5 * dt) for t0, _, _, xa, j in self.photons if j == k
                                for dt in [t - t0 - (xa - self.X0) / self.V] if dt >= 0])
            elems.append((z, boule(p, 0.125 * f * (1 + 0.5 * choc), o_mix(PERM, "#FFFFFF", 0.35 * choc), n=6)))
        for q in self.autour:
            p, z, f = self.vue(q)
            elems.append((z, boule(p, 0.125 * f, PERM, n=6)))
        for t0, y, z_, xa, k in self.photons:
            x = self.X0 + self.V * (t - t0)
            if t < t0 or x > (self.X1 if xa is None else xa):
                continue
            p, z, f = self.vue((x, y, z_))
            elems.append((z, VGroup(disque(p, 0.15 * f, LUM_V, 0.22), disque(p, 0.095 * f, LUM_V, 0.45), disque(p, 0.05 * f, "#F2FFE9"))))
        g.add(*[m for _, m in sorted(elems, key=lambda e: e[0])])
        g.add(face((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1), o=0.4 * o), face((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1), o=0.6 * o))
        for c in (((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)), ((0, 1, 1), (0, 1, 0), (1, 1, 0), (1, 1, 1)),
                  ((0, 1, 0), (0, 0, 0), (0, 0, 1)), ((1, 0, 1), (1, 0, 0), (1, 1, 0))):
            g.add(o_ligne(np.array([S[q][:2] for q in c]), LUM, 1.5, 0.55))
        return g


def chemin(*pts):
    m = VMobject()
    m.set_points_as_corners([np.array(p, dtype=float) for p in pts])
    return m


# =====================================================================
class ExempleChantiers(VideoBase):
    def construct(self):
        self.ouvrir("Première · Chapitre 2.2", "Spectrophotométrie", "Cours · Vidéo exemple")
        self.pause(1.2)
        self.demarrer()
        self.phenomene()
        self.ion_3d()
        self.dilution()
        self.calcul()
        self.faisceaux_3d()
        self.beer_lambert()
        self.a_retenir()

    # ---------------- 1. Le phénomène ----------------
    def deux_bechers(self):
        b1 = becher(w=2.7, h=3.2, niveau=0.6, c=PERM, op=OP4).move_to([-2.8, 0.2, 0])
        b2 = becher(w=2.7, h=3.2, niveau=0.6, c=PERM, op=OP1).move_to([2.8, 0.2, 0])
        return b1, b2

    def phenomene(self):
        self.set_q("1 · Couleur")
        b1, b2 = self.deux_bechers()
        v = verre_de_montre(w=2.6, solide="#6E2A66").move_to([0, 0.2, 0])
        self.p(FadeIn(v, shift=UP * 0.15), rt=0.8)
        self.dire("Quelques cristaux de permanganate de potassium, puis de l'eau…", lire=2.6)
        self.p(FadeOut(v, scale=0.6), FadeIn(b1, shift=UP * 0.15), FadeIn(b2, shift=UP * 0.15), rt=1.0)
        self.dire("Le même soluté colore ces 2 solutions.")
        self.dire("Mais celle de droite est 4 fois moins concentrée : sa couleur est plus pâle.")
        self.b1, self.b2 = b1, b2

    # ---------------- 2. L'ion permanganate, en 3D ----------------
    def ion_3d(self):
        vue = Vue(lacet=0.5, tangage=0.32, echelle=0.02, centre=self.b1.surface() + DOWN * 0.5)
        eau, loin = ValueTracker(0.0), ValueTracker(1.0)
        voir = ValueTracker(0.0)

        def dessin():
            at, li = list(ION), list(LIAISONS_ION)
            if eau.get_value() > 0.01:
                for k in range(8):
                    O, H1, H2 = eau_autour(k, loin.get_value())
                    i = len(at)
                    at += [(O, 0.5, OXY, eau.get_value()), (H1, 0.32, HYD, eau.get_value()), (H2, 0.32, HYD, eau.get_value())]
                    li += [(i, i + 1), (i, i + 2)]
            return dessiner_molecules(vue, at, li, voir.get_value())
        mol = always_redraw(dessin)
        tourne = lambda m, dt: m.increment_value(0.55 * dt)
        vue.lacet.add_updater(tourne)
        self.add(vue.lacet, mol)
        self.set_q("2 · Ion permanganate")
        # zoom continu : du bécher à l'ion
        self.effacer_sous_titre(rt=0.3)
        self.p(FadeOut(self.b1, scale=7, target_position=vue.cx.get_value() * RIGHT + vue.cy.get_value() * UP),
               FadeOut(self.b2, shift=RIGHT * 3), voir.animate(rate_func=rush_into).set_value(1),
               vue.echelle.animate.set_value(0.88), vue.cx.animate.set_value(-2.7), vue.cy.animate.set_value(0.35), rt=2.2)
        nom = mx(r"\mathrm{MnO_4^{-}}", WHITE, 96)
        l1 = VGroup(boule(ORIGIN, 0.27, MANG), tx("1 atome de manganèse", 30)).arrange(RIGHT, buff=0.3)
        l2 = VGroup(boule(ORIGIN, 0.22, OXY), tx("4 atomes d'oxygène", 30)).arrange(RIGHT, buff=0.35)
        leg = VGroup(nom, l1, l2).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to([3.6, 0.4, 0])
        self.p(Write(nom), rt=0.9)
        self.p(FadeIn(l1, shift=UP * 0.15), FadeIn(l2, shift=UP * 0.15), rt=0.7)
        self.dire("Voici l'ion permanganate : c'est lui qui colore la solution.")
        cadre = self.entourer(nom)
        self.dire("Sa charge − appartient à l'ion entier, pas à un seul atome.")
        self.sortir(cadre, rt=0.3)
        # l'eau arrive autour de lui
        self.p(eau.animate(rate_func=rush_from).set_value(1), loin.animate.set_value(0), vue.echelle.animate.set_value(0.5), rt=2.4)
        self.dire("Dans la solution, il est entouré de molécules d'eau, qui sont incolores.")
        # retour au macro : l'ion redevient un point de la solution
        b = becher(w=2.1, h=2.3, niveau=0.6, c=PERM, op=OP4).move_to([-4.7, -0.95, 0])
        cible = b.places(16, r=0.1, graine=4)
        self.sortir(leg, rt=0.4)
        self.effacer_sous_titre(rt=0.3)
        self.set_q("3 · Dilution")
        vue.lacet.clear_updaters()
        self.p(eau.animate(rate_func=rush_into).set_value(0), vue.echelle.animate.set_value(0.035), vue.cx.animate.set_value(cible[0][0]),
               vue.cy.animate.set_value(cible[0][1]), FadeIn(b, scale=0.3), rt=1.8)
        self.ions = VGroup(*[Dot(q, radius=0.062, color="#FFD3EC") for q in cible])
        self.remove(vue.lacet)
        mol.clear_updaters()
        self.p(FadeOut(mol), FadeIn(self.ions, lag_ratio=0.05), rt=0.7)
        self.b = b

    # ---------------- 3. Dilution : verrerie et particules conservées ----------------
    def dilution(self):
        b, ions = self.b, self.ions
        p = pipette_jaugee(h=2.05, niveau=0, c=PERM, op=0.85, poire=True).move_to(b.fond() + UP * 0.12, aligned_edge=DOWN)
        f = fiole_jaugee(r=0.62, niveau=0, c=PERM, op=OP4, bouchon=False).move_to([0.6, -0.72, 0])
        e1 = VGroup(tx("Pipette jaugée", 24, SOFT), mx(r"25{,}0\ \mathrm{mL}", VOL, 36)).arrange(DOWN, buff=0.12).next_to(p, RIGHT, buff=0.35).set_y(0.85)
        e2 = VGroup(tx("Fiole jaugée", 24, SOFT), mx(r"100{,}0\ \mathrm{mL}", VOL, 36)).arrange(DOWN, buff=0.12).next_to(f, LEFT, buff=0.35).set_y(-1.2)
        self.p(FadeIn(p, shift=DOWN * 0.4), FadeIn(f, shift=UP * 0.15), rt=0.8)
        self.p(FadeIn(e1), FadeIn(e2), rt=0.4)
        self.dire("On prélève 25,0 mL de solution concentrée : la solution mère est celle qu'on pipette.", lire=3.2)
        # 8 ions sur 16 montent dans la pipette avec la moitié du liquide
        bout = p.get_bottom()
        pris = sorted(ions, key=lambda d: np.linalg.norm(d.get_center() - bout))[:8]
        reste = [d for d in ions if d not in pris]
        dans = sorted(p.places(8, r=0.05, graine=2, niveau=1), key=lambda q: -q[1])
        bas = b.places(8, r=0.1, graine=7, niveau=0.3)
        self.p(p.remplir(1), b.remplir(0.3),
               *[MoveAlongPath(d, chemin(d.get_center(), bout, q)) for d, q in zip(pris, dans)],
               *[d.animate.move_to(q) for d, q in zip(reste, sorted(bas, key=lambda q: q[0]))], rt=2.2)
        # la pipette et ses ions passent au-dessus de la fiole
        lot = VGroup(*pris)
        fin = f.ouverture(-0.25) + UP * p.height / 2
        dep = fin - p.get_center()
        haut_d = min(3.55 - p.get_top()[1], dep[1] + 0.05)
        self.p(p.animate.shift(UP * haut_d), lot.animate.shift(UP * haut_d), FadeOut(e1), rt=0.8)
        self.p(p.animate.shift(dep - UP * haut_d), lot.animate.shift(dep - UP * haut_d), rt=1.0)
        bout, col = p.get_bottom(), f.ouverture(-1.2)
        fond = sorted(f.places(8, r=0.07, graine=3, niveau=0.25), key=lambda q: q[1])
        self.p(p.remplir(0), f.remplir(0.25),
               *[MoveAlongPath(d, chemin(d.get_center(), bout, col, q)) for d, q in zip(reversed(pris), fond)], rt=2.0)
        self.p(FadeOut(p, shift=UP * 0.4), rt=0.4)
        # on complète avec de l'eau
        w = pissette(h=2.2)
        bec = lambda: min(w.tube.get_all_points(), key=lambda q: q[0])
        w.shift(f.ouverture(0.42) - bec())
        jet = Line(f.ouverture(0.38), f.ouverture(-1.0), color="#9ED8F7", stroke_width=4, stroke_opacity=0.8)
        self.estomper(b, *reste, extra=[FadeIn(w, shift=LEFT * 0.4)])
        self.dire("On complète avec de l'eau jusqu'au trait de jauge : c'est la solution fille.", lire=2.6)
        partout = sorted(f.places(8, r=0.09, graine=5, niveau=0.93), key=lambda q: q[1])
        self.p(Create(jet), rt=0.3)
        self.p(f.remplir(1, op=OP1), *[d.animate.move_to(q) for d, q in zip(sorted(pris, key=lambda d: d.get_center()[1]), partout)], rt=2.6)
        self.p(FadeOut(jet), FadeOut(w, shift=RIGHT * 0.4), rt=0.5)
        cadre = self.entourer(lot, rt=0.6)
        self.dire("Les 8 ions prélevés sont toujours là, dans 4 fois plus de volume.")
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- Calcul rédigé ----------------
    def calcul(self):
        self.question(r"Calculer la concentration $%s$ : 25,0 mL à $4{,}00\times 10^{-4}\ %s$, dilués dans 100,0 mL." % (CF, UL_MOL), rt=0.8)
        fs = 50
        x = lambda: mx(r"\times", WHITE, fs)
        E = row(mx(CF, CONC, fs), mx("=", WHITE, fs), frac(row(mx(CP, CONC, fs), x(), mx(VP, VOL, fs)), mx(VF, VOL, fs)))
        AN = row(mx(CF, CONC, fs), mx("=", WHITE, fs),
                 frac(row(val(r"4{,}00\times 10^{-4}", UL_MOL, CONC, fs), x(), val(r"25{,}0", r"\mathrm{mL}", VOL, fs)),
                      val(r"100{,}0", r"\mathrm{mL}", VOL, fs)))
        RR = row(mx(CF, CONC, fs), mx("=", WHITE, fs), val(r"1{,}00\times 10^{-4}", UL_MOL, RES, fs))
        self.page(E, AN, RR)
        # la relation de départ, en grand, et son sens ; puis on isole C_fiole
        R0 = row(mx(CP, CONC, 72), mx(r"\times", WHITE, 72), mx(VP, VOL, 72), mx("=", WHITE, 72),
                 mx(CF, CONC, 72), mx(r"\times", WHITE, 72), mx(VF, VOL, 72)).move_to([0, 0.3, 0])
        self.p(Write(R0), rt=1.2)
        g1 = accolade(VGroup(R0[0], R0[1], R0[2]).copy(), r"n\ \text{(soluté prélevé)}", fs=38)
        g2 = accolade(VGroup(R0[4], R0[5], R0[6]).copy(), r"n\ \text{(soluté dans la fiole)}", fs=38)
        self.p(FadeIn(g1), FadeIn(g2), rt=0.6)
        self.dire("L'eau ajoutée n'apporte pas de soluté : la quantité de matière $n$ reste la même.")
        self.dire(r"On cherche $%s$ : on divise les 2 membres par $%s.$" % (CF, VF), lire=2.2)
        self.sortir(g1, g2, rt=0.3)
        self.glisser([(R0[4], E[0]), (R0[3], E[1]), (R0[0], E[2][0][0]), (R0[1], E[2][0][1]), (R0[2], E[2][0][2]),
                      (R0[5], E[2][1]), (R0[6], E[2][2])], rt=1.6)
        cadre = self.encadre(E, rt=0.8)
        self.effacer_sous_titre(rt=0.3)
        tag = self.tag_an(AN)
        n, d = AN[2][0], AN[2][2]
        self.p(Write(AN[0]), Write(AN[1]), Write(AN[2][1]), rt=0.5)
        self.vol(E[2][0][0], n[0], rt=0.8)
        self.vol(E[2][0][2], n[2], FadeIn(n[1]), rt=0.8)
        self.vol(E[2][2], d, rt=0.8)
        self.barrer(n[2][1], d[1], rt=0.6)
        self.p(Write(RR), rt=1.0)
        self.briller(RR[2], rt=0.6)
        self.conclusion("La solution de la fiole est bien 4 fois moins concentrée.", rt=0.7)
        self.pause(2.6)
        self.vider(rt=0.5)

    # ---------------- 4. Absorption : 2 faisceaux en 3D ----------------
    def faisceaux_3d(self):
        self.set_q("4 · Absorption")
        h = ValueTracker(-0.2)
        lac = ValueTracker(0.0)
        F, S = [], []
        for y, n, tr, A, gr in ((1.45, 16, 3, 0.92, 11), (-0.95, 4, 15, 0.23, 5)):
            vue = Vue(lacet=-0.34, tangage=0.24, echelle=1.0, centre=[-0.05, y, 0], recul=22)
            vue.lacet.add_updater(lambda m: m.set_value(-0.34 + 0.14 * math.sin(0.4 * lac.get_value())))
            fx = Faisceau(vue, n, tr, A, gr, h)
            F.append(fx)
            S.append(vue.lacet)
        noms, comptes = VGroup(), VGroup()
        for y, sym, v in ((1.45, CP, r"4{,}00"), (-0.95, CF, r"1{,}00")):
            noms.add(VGroup(mx(sym, CONC, 38), mx(v + r"\times 10^{-4}\ " + UL_MOL, CONC, 26)).arrange(DOWN, buff=0.12).move_to([-5.7, y, 0]))
        dessins = [always_redraw(fx.dessin) for fx in F]
        lac.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(lac, *S)
        # macro : les 2 solutions dans des cuves ; puis micro : une tranche de solution, en 3D
        cuves = [cuve_spectro(w=1.0, h=1.95, niveau=0.8, c=PERM, op=o).move_to([-0.05, y - 0.05, 0]) for y, o in ((1.45, OP4), (-0.95, OP1))]
        self.p(*[FadeIn(c, shift=UP * 0.15) for c in cuves], FadeIn(noms), rt=0.8)
        self.dire("On verse chaque solution dans une cuve de même largeur : 1 cm.")
        self.p(*[FadeOut(c, scale=1.7) for c in cuves], *[FadeIn(d, scale=0.6) for d in dessins], rt=1.4)
        self.dire("On les éclaire avec une lumière verte : c'est celle que l'ion permanganate absorbe le mieux.")
        for y, fx in zip((1.45, -0.95), F):
            nb = Integer(0, font_size=64, color=WHITE).move_to([5.6, y + 0.18, 0])
            nb.add_updater(lambda m, fx=fx, y=y: m.set_value(fx.recus()).move_to([5.6, y + 0.18, 0]))
            comptes.add(nb, VGroup(tx("photons sortis", 22, SOFT), tx("sur 25", 22, SOFT)).arrange(DOWN, buff=0.1).move_to([5.6, y - 0.5, 0]))
        self.p(FadeIn(comptes), rt=0.4)
        h.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(h)
        debut = self.t
        self.dire("Un photon qui rencontre un ion peut être absorbé : son énergie passe à l'ion.")
        self.dire("Plus il y a d'ions sur le trajet, moins il ressort de lumière.")
        self.pause(max(0.0, 12.6 - (self.t - debut)))
        self.dire("L'absorbance $A$ traduit cela : plus la lumière est absorbée, plus $A$ est grande.")
        for m in (h, lac, *S):
            m.clear_updaters()
            self.remove(m)
        self.effacer_sous_titre(rt=0.3)
        self.vider(rt=0.5)

    # ---------------- 5. Loi de Beer-Lambert ----------------
    def beer_lambert(self):
        self.set_q("5 · Beer-Lambert")
        R = repere([0, 5], [0, 1.2], 5.4, 3.7, [-3.0, 0.2, 0], xlab=r"C\ (10^{-4}\ %s)" % UL_MOL, ylab="A",
                   xticks=[1, 2, 3, 4, 5], xnums=[0, 1, 2, 3, 4, 5], yticks=[0.2, 0.4, 0.6, 0.8, 1.0], ynums=[0.2, 0.4, 0.6, 0.8, 1])
        ax = R[0]
        CE = [0.5, 1.5, 2.5, 3.5, 4.5]
        tubes = VGroup(*[tube_essai(h=1.7, r=0.24, niveau=0.6, c=PERM, op=0.05 + 0.17 * c) for c in CE]).arrange(RIGHT, buff=0.35).move_to([4.2, 0.9, 0])
        leg = tx("Solutions étalons", 26, SOFT).next_to(tubes, DOWN, buff=0.3)
        pts = VGroup(*[Dot(ax.c2p(c, 0.23 * c), radius=0.075, color=ABSORBANCE) for c in CE])
        self.p(FadeIn(R), LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in tubes], lag_ratio=0.1), FadeIn(leg), rt=1.0)
        self.dire("Chaque solution étalon, de concentration connue, donne un point.", lire=1.8)
        self.p(LaggedStart(*[TransformFromCopy(t, q, path_arc=-0.6) for t, q in zip(tubes, pts)], lag_ratio=0.2), rt=2.0)
        droite = Line(ax.c2p(0, 0), ax.c2p(5, 1.15), color=ABSORBANCE, stroke_width=TR_COURBE)
        ombre = aire(ax, lambda c: 0.23 * c, 0, 5, ABSORBANCE, op=0.12)
        self.p(Create(droite), rt=1.0)
        self.bring_to_back(ombre)
        fs = 72
        L = row(mx("A", ABSORBANCE, fs), mx("=", WHITE, fs), mx("k", WHITE, fs), mx(r"\times", WHITE, fs), mx("C", CONC, fs)).move_to([4.0, 1.95, 0])
        k = mx(r"k = 2{,}30\times 10^{3}\ \mathrm{L\cdot mol^{-1}}", SOFT, 32).next_to(L, DOWN, buff=0.42)
        self.p(FadeIn(ombre), FadeOut(tubes), FadeOut(leg), rt=0.5)
        self.p(Write(L), FadeIn(k), rt=1.0)
        self.dire("Droite qui passe par l'origine : $A$ est proportionnelle à $C$. C'est la loi de Beer-Lambert.")
        # la valeur courante : point lumineux, pointillés, nombres qui défilent, couleur du bécher
        c = ValueTracker(4.0)
        P = lambda: ax.c2p(c.get_value(), 0.23 * c.get_value())
        pt = point_lumineux(ABSORBANCE).move_to(P())
        pt.add_updater(lambda m: m.move_to(P()))
        fil = always_redraw(lambda: VGroup(DashedLine(ax.c2p(c.get_value(), 0), P(), color=CONC, stroke_width=TR_CARTE, dash_length=0.08),
                                           DashedLine(ax.c2p(0, 0.23 * c.get_value()), P(), color=ABSORBANCE, stroke_width=TR_CARTE, dash_length=0.08)))
        b = becher(w=1.35, h=1.5, niveau=0.6, c=PERM, op=OP4).move_to([2.2, -0.62, 0])
        ligne = lambda s, col, n, suite: (mx(s + r" =", col, 40), Nombre(n[0], num_decimal_places=n[1], font_size=40, color=col), suite)
        lc, nc, uc = ligne("C", CONC, (4.0, 2), mx(r"\times 10^{-4}\ " + UL_MOL, UNIT, 27))
        la, na, _ = ligne("A", ABSORBANCE, (0.92, 3), None)
        lc.move_to([3.1, -0.3, 0], aligned_edge=LEFT)
        la.move_to([3.1, -1.0, 0], aligned_edge=LEFT)
        nc.add_updater(lambda m: m.set_value(c.get_value()).next_to(lc, RIGHT, buff=0.14))
        na.add_updater(lambda m: m.set_value(0.23 * c.get_value()).next_to(la, RIGHT, buff=0.14))
        nc.update(), na.update()
        uc.next_to(nc, RIGHT, buff=0.1).align_to(nc, DOWN)
        self.p(FadeIn(fil), FadeIn(pt), FadeIn(b), FadeIn(VGroup(lc, la)), FadeIn(nc), FadeIn(na), FadeIn(uc), rt=0.8)
        self.dire("Concentration divisée par 4 : absorbance divisée par 4, et couleur plus pâle.", lire=2.6)
        self.p(c.animate.set_value(1.0), b.remplir(op=OP1), rt=4.0)
        self.pause(0.8)
        nc.clear_updaters(), na.clear_updaters()
        # vérification par le calcul, rédigé
        self.effacer_sous_titre(rt=0.3)
        self.encadre(L, rt=0.8)
        fs = 44
        AN = row(mx("A", ABSORBANCE, fs), mx("=", WHITE, fs), val(r"2{,}30\times 10^{3}", r"\mathrm{L\cdot mol^{-1}}", WHITE, fs), mx(r"\times", WHITE, fs),
                 val(r"1{,}00\times 10^{-4}", UL_MOL, CONC, fs), mx("=", WHITE, fs), mx(r"0{,}230", RES, fs)).move_to([0, -2.85, 0])
        self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), rt=0.5)
        self.vol(k, AN[2], rt=0.9)
        self.vol(VGroup(*[x.copy() for x in nc.submobjects], uc.copy()), AN[4], FadeIn(AN[3]), rt=0.9)
        self.p(Write(AN[5]), Write(AN[6]), rt=0.7)
        self.briller(AN[6], rt=0.6)
        self.pause(2.6)
        self.vider(rt=0.5)

    # ---------------- À retenir, puis retour aux 2 béchers ----------------
    def a_retenir(self):
        self.set_q("À retenir")
        f = fiole_jaugee(r=0.27, niveau=1, c=PERM, op=0.35)
        g = VGroup(*[Line([0, 0.16 * k, 0], [0.55, 0.16 * k, 0], color=LUM_V, stroke_width=4) for k in range(3)],
                   *[Line([1.0, 0.16 * k, 0], [1.5, 0.16 * k, 0], color=LUM_V, stroke_width=4, stroke_opacity=0.35) for k in range(3)])
        g.add(*[boule(np.array([x, y, 0]), 0.09, PERM, n=6) for x, y in ((0.68, 0.02), (0.86, 0.2), (0.7, 0.34))])
        m = VGroup(o_ligne([[0, 0.95], [0, 0], [1.25, 0]], GRIS_AXES, 2.5), o_ligne([[0, 0], [1.1, 0.8]], ABSORBANCE, TR_COURBE))
        textes = ["Diluer : même quantité de soluté, volume plus grand.",
                  "Plus d'ions sur le trajet : plus de lumière absorbée.",
                  None]                                # loi de Beer-Lambert, en couleurs
        L = VGroup()
        for i, (ic, s) in enumerate(zip((f, g, m), textes)):
            y = 1.75 - 1.65 * i
            ic.move_to([-5.2, y, 0])
            t = paragraphe(s, 32, WHITE, w=10.4) if s else row(tx("Loi de Beer-Lambert :", 32), mx("A", ABSORBANCE, 60), mx("=", WHITE, 60),
                                                                 mx("k", WHITE, 60), mx(r"\times", WHITE, 60), mx("C", CONC, 60))
            t.shift(np.array([-3.9, y, 0]) - t.get_left())
            L.add(VGroup(ic, t))
        for l in L:
            self.p(FadeIn(l, shift=UP * 0.15), rt=0.7)
            self.pause(1.7)
        self.pause(0.6)
        self.vider(rt=0.5)
        b1, b2 = self.deux_bechers()
        leg = VGroup()
        for b, cv, av in ((b1, r"4{,}00", r"0{,}920"), (b2, r"1{,}00", r"0{,}230")):
            leg.add(VGroup(mx(r"C = %s\times 10^{-4}\ %s" % (cv, UL_MOL), CONC, 38), mx("A = " + av, ABSORBANCE, 44)).arrange(DOWN, buff=0.2).next_to(b, DOWN, buff=0.3))
        VGroup(b1, b2, leg).shift(UP * 0.85)
        self.p(FadeIn(b1), FadeIn(b2), rt=0.7)
        self.p(FadeIn(leg, shift=UP * 0.15), rt=0.7)
        self.conclusion("La couleur pâle, c'est moins d'ions sur le trajet de la lumière.", rt=0.7)
        self.pause(5.0)
