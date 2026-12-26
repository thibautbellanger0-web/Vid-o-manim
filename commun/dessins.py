"""OBJETS DESSINÉS COMMUNS À TOUTES LES VIDÉOS (Manim Community 0.22) : vue de face, 2D, jamais de 3D.

UTILISER : « from commun import * » suffit. Le même fichier est dans le projet, sous le nom outils/objets_manim.py : garder les
deux copies identiques. Les outils du kit commencent par o_ : pas de conflit avec les fonctions d'une vidéo. Aucune classe
Scene ici.

CATALOGUE (chaque fonction a ses réglages par défaut)
  Contenir   becher, erlenmeyer, ballon, tube_essai, verre_a_pied, cristallisoir, cuve_spectro, cuve_ccm
  Mesurer    fiole_jaugee, pipette_jaugee, eprouvette, burette, seringue
  Verser     compte_gouttes, pissette, entonnoir, agitateur, verre_de_montre
  Séparer    ampoule_a_decanter, refrigerant
  Conserver  flacon, bouteille, dosette, cloche
  Autour     potence, glacon

EXEMPLES
    b = becher(niveau=0.6, c=CONC).move_to([-4, -1, 0])       # b[0] = b.liquide, b[1] = b.verre, b[2] = b.reperes
    self.p(b.remplir(0.8), rt=2)                              # le niveau monte
    self.p(b.remplir(c="#BFD9EE", op=0.2), rt=2)              # la solution se décolore
    becher(couches=[(0.12, "#B08D57", 1), (0.42, EAU, 0.5), (0.24, "#E9C46A", 0.85)])     # mélange hétérogène

    # dilution : 20 mL dans une fiole de 100 mL ; le niveau est un VOLUME (1 = trait de jauge)
    # tailles réduites (h=2.4, r=0.6) : avec les tailles par défaut, la pipette tenue au-dessus de la fiole sort de l'écran
    p = pipette_jaugee(h=2.4, niveau=0, c=CONC, poire=True).move_to(b.fond() + UP * 0.12, aligned_edge=DOWN)
    f = fiole_jaugee(r=0.6, niveau=0, c=CONC, bouchon=False).move_to([3, -0.85, 0])
    self.p(p.remplir(1), b.remplir(0.5), rt=2)
    self.p(p.animate.move_to(f.ouverture(-0.25), aligned_edge=DOWN), rt=1.5)
    self.p(p.remplir(0), f.remplir(0.2), rt=2)                # 20 mL sur 100 mL
    self.p(f.remplir(1, op=0.25), rt=3)                       # on complète avec de l'eau jusqu'au trait
    self.p(f.pencher(1.0), rt=1.5)                            # la surface reste horizontale (rotate la ferait tourner)
    S = VGroup(*[Dot(q, radius=0.06) for q in b.places(12, niveau=0.5)])   # particules de soluté réparties dans le liquide

    # titrage
    bu = burette(vmax=25, c=CONC).move_to([0, 1, 0]) ; self.p(bu.verser(12.5), rt=4) ; bu.pointe()    # d'où tombe la goutte
    # gaz : la seringue
    s = seringue(50) ; self.p(s.pousser(20), rt=2)            # s.volume : valeur courante

À SAVOIR
  - Points utiles : ouverture(dy), surface(), fond(), places(n, r, graine, niveau). Tout reste juste après move_to, scale,
    rotate, copy.
  - Une seule animation à la fois par objet : ne pas jouer b.remplir(…) et b.animate… dans le même self.p.
  - remplir ne marche pas sur un objet à couches (mélange hétérogène, ampoule à décanter) : son contenu est fixe.
  - Pour désigner un morceau, préférer les noms (b.liquide, b.verre, b.reperes, b.bouchon, b.robinet…) aux numéros.
  - Estomper : self.estomper(b) pâlit tout dans la même proportion ; self.raviver(b) rend l'état d'origine (raviver avant
    de remplir).
  - Mettre en évidence : self.grossir(b) (garde ses couleurs), pas self.designer (tout deviendrait jaune).
  - Un objet placé DANS un récipient (lame, plaque de CCM, tube, glaçon) s'ajoute à la scène AVANT le récipient.

RÈGLES DE DESSIN (charte style-3b1b.md, partie F) : une seule lumière, en haut à gauche ; contour TRAIT = 2,5 (2 si l'objet est
fin), DETAIL = 1,5, en LUM ; angles arrondis ; verre à paroi épaisse ; liquide en léger dégradé avec ménisque ; matière opaque sans
contour blanc, en dégradé ; un reflet à gauche ; ombre seulement à l'intérieur, à droite ; ni ombre portée ni halo.

AJOUTER UN OBJET (il doit avoir l'air de sortir de la même boîte)
  1. Partir de la forme réelle, vue de face, et la décrire avec o_chemin (segments et courbes), jamais Rectangle ou Circle nus.
  2. Récipient : return Verre(profil_droit, …), qui donne seul paroi, reflet, ombre, ménisque et animations.
     Autre objet : Objet(…) fait de o_plein (matière opaque), o_aplat (surface), o_tuyau (tuyau, baguette), o_ligne (détail).
  3. controle_style(objet) doit renvoyer une liste vide.
  4. Le comparer en image à côté du bécher et de la fiole, sur le fond #111318, puis l'ajouter ici et au catalogue.
  Exemple :
    def capsule(w=1.6, niveau=0.4, c=EAU):
        P = o_chemin((0, 0), ((0.5 * w * 0.6, 0), (w / 2, 0.15), (w / 2, 0.55)))
        return Verre(P, niveau=niveau, c=c)
"""
from manim import *
from manim.constants import CapStyleType, LineJointType
import math
import numpy as np

try:                      # couleurs de la DA commune quand le fichier est dans commun/
    from .da import LUM, EAU
except ImportError:
    LUM = "#E6E8EB"       # contour du verre
    EAU = "#4FA3E0"
GRIS_F, GRIS_M, GRIS_C = "#3A4150", "#6B7280", "#9AA0A6"   # matières opaques : foncé, moyen, clair
TRAIT, DETAIL = 2.5, 1.5


# =====================================================================
#  Outils de tracé
# =====================================================================
def o_mix(c, d, t):
    return interpolate_color(ManimColor(c), ManimColor(d), t)


def o_chemin(*cmd, n=26):
    """Courbe échantillonnée : premier point, puis (x, y) = segment ou (c1, c2, fin) = arc de Bézier."""
    P = [np.array(cmd[0], dtype=float)]
    for e in cmd[1:]:
        a = P[-1]
        if np.isscalar(e[0]):
            P += [a + (np.array(e, dtype=float) - a) * k / 8 for k in range(1, 9)]
        else:
            b, c, d = (np.array(q, dtype=float) for q in e)
            for k in range(1, n + 1):
                t = k / n
                P.append((1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * d)
    return np.array(P)


def _pt(P):
    P = np.asarray(P, dtype=float)
    return np.column_stack([P, np.zeros(len(P))])


def o_ligne(P, c=LUM, sw=TRAIT, op=1.0, ferme=False):
    m = VMobject(stroke_color=c, stroke_width=sw, stroke_opacity=op, fill_opacity=0,
                 joint_type=LineJointType.ROUND, cap_style=CapStyleType.ROUND)
    P = _pt(P)
    m.set_points_as_corners(np.vstack([P, P[:1]]) if ferme else P)
    return m


def o_aplat(P, c, op=1.0, bord=None, sw=0, direction=None):
    """Surface fermée. c : couleur, ou (haut, bas) pour un dégradé vertical (direction=RIGHT : gauche → droite)."""
    m = VMobject(stroke_width=sw, stroke_color=bord or LUM, stroke_opacity=1 if bord else 0,
                 joint_type=LineJointType.ROUND)
    P = _pt(P)
    if len(P) > 2:
        m.set_points_as_corners(np.vstack([P, P[:1]]))
    if isinstance(c, (tuple, list)):
        m.set_sheen_direction(DOWN if direction is None else direction)
        m.set_fill(list(c), opacity=op)
    else:
        m.set_fill(c, opacity=op)
    return m


def o_arrondi(x0, x1, y0, y1, r=0.05):
    """Contour d'un rectangle à coins arrondis."""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    out = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(9):
            t = math.radians(a + 90 * k / 8)
            out.append([cx + r * math.cos(t), cy + r * math.sin(t)])
    return np.array(out)


def o_adoucir(P, k=0.12, n=6):
    """Polygone aux sommets arrondis (k : part de chaque côté remplacée par l'arrondi)."""
    P = np.asarray(P, dtype=float)
    out = []
    for i, p in enumerate(P):
        a, b = p + (P[i - 1] - p) * k, p + (P[(i + 1) % len(P)] - p) * k
        t = np.linspace(0, 1, n)[:, None]
        out.append((1 - t) ** 2 * a + 2 * t * (1 - t) * p + t ** 2 * b)
    return np.vstack(out)


def o_plein(x0, x1, y0, y1, c, r=0.05, horizontal=True):
    """Pièce opaque (bouchon, caoutchouc, piston) : volume suggéré par un dégradé clair → foncé, sans contour blanc."""
    return o_aplat(o_arrondi(x0, x1, y0, y1, r), (o_mix(c, WHITE, 0.22), o_mix(c, BLACK, 0.22)),
                 direction=RIGHT if horizontal else DOWN)


def o_tuyau(P, ep=0.1, c=LUM, op=0.22, sw=TRAIT):
    """Tuyau ou baguette d'épaisseur ep qui suit la courbe P (paroi translucide, bouts arrondis)."""
    P = np.asarray(P, dtype=float)
    P = P[np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6])]
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.column_stack([-T[:, 1], T[:, 0]]) * ep / 2
    k = np.linspace(0, PI, 9)[:, None]
    bout = lambda p, n, t: p + n * np.cos(k) + t * np.sin(k)
    C = np.vstack([P + N, bout(P[-1], N[-1], T[-1] * ep / 2), (P - N)[::-1], bout(P[0], -N[0], -T[0] * ep / 2)])
    return o_aplat(C, c, op, LUM, sw)


# =====================================================================
#  Classe commune
# =====================================================================
class Objet(VGroup):
    """Groupe dont set_opacity est RELATIF : à 0.2, tout pâlit dans la même proportion (reflets et parois compris),
    au lieu de devenir un bloc gris."""

    def set_opacity(self, opacity, family=True, quoi="tout"):
        for x in self.get_family():
            if x is self or not len(x.points):
                continue
            if not hasattr(x, "_base"):
                x._base = (x.fill_rgbas[:, 3].copy(), x.stroke_rgbas[:, 3].copy())
            for rgbas, b, ok in ((x.fill_rgbas, x._base[0], quoi != "trait"), (x.stroke_rgbas, x._base[1], quoi != "fond")):
                if ok:
                    rgbas[:, 3] = np.resize(b, len(rgbas)) * opacity
        return self

    # un VGroup qui contient l'objet appelle set_fill / set_stroke(opacity=…) : même traitement
    def set_fill(self, color=None, opacity=None, family=True):
        if color is None and opacity is not None and family:
            return self.set_opacity(opacity, quoi="fond")
        return super().set_fill(color, opacity, family)

    def set_stroke(self, color=None, width=None, opacity=None, background=False, family=True):
        if color is None and width is None and opacity is not None and family:
            return self if background else self.set_opacity(opacity, quoi="trait")
        return super().set_stroke(color, width, opacity, background, family)


class Remplir(Animation):
    """Fait varier le niveau (et la couleur, l'opacité) du liquide."""

    def __init__(self, v, niveau=None, c=None, op=None, **kw):
        self.fin = (niveau, c, op)
        super().__init__(v, **kw)

    def begin(self):
        v = self.mobject
        n, c, o = self.fin
        self.a = (v.niveau, ManimColor(v.couleur), v.op)
        self.b = (v.niveau if n is None else n, ManimColor(v.couleur if c is None else c), v.op if o is None else o)
        super().begin()

    def interpolate_mobject(self, alpha):
        t = self.rate_func(alpha)
        a, b = self.a, self.b
        self.mobject.regler(a[0] + (b[0] - a[0]) * t, interpolate_color(a[1], b[1], t), a[2] + (b[2] - a[2]) * t)


class Pencher(Animation):
    """Incline le récipient : la surface du liquide reste horizontale."""

    def __init__(self, v, angle, about_point=None, **kw):
        self.angle, self.pivot = angle, about_point
        super().__init__(v, **kw)

    def begin(self):
        self.fait = 0.0
        if self.pivot is None:
            self.pivot = self.mobject.contour.get_center()
        super().begin()

    def interpolate_mobject(self, alpha):
        a = self.angle * self.rate_func(alpha)
        self.mobject.rotate(a - self.fait, about_point=self.pivot)
        self.fait = a
        self.mobject.regler()


def _coupe(P, u, s):
    """Partie du polygone P sous la droite p·u = s ; renvoie (polygone, points de la surface)."""
    Q = np.roll(P, -1, axis=0)
    a, b = P @ u - s, Q @ u - s
    x = a * b < 0
    t = np.where(x, a / np.where(x, a - b, 1), 0)[:, None]
    I = P + (Q - P) * t
    tous = np.stack([P, I], axis=1).reshape(-1, 2)
    return tous[np.stack([a <= 0, x], axis=1).ravel()], I[x]


def _surface(P):
    x, y = P[:, 0], P[:, 1]
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2 if len(P) > 2 else 0.0


class Verre(Objet):
    """Récipient en verre. droite (et gauche si le profil n'est pas symétrique) : profil extérieur, du fond vers le haut.
    [0] liquide, [1] verre, [2] repères (graduations, trait de jauge), puis les accessoires."""

    def __init__(self, droite, gauche=None, e=0.05, fond=0.09, plein_a=None, niveau=0.0, c=EAU, op=0.6, menisque=0.06,
                 reflet=(0.12, 0.88), teinte=LUM, voile=0.05, sw=TRAIT, perce=False, reperes=None, couches=None, ombre=True, bas=None):
        super().__init__()
        D = np.asarray(droite, dtype=float)
        G = D * [-1, 1] if gauche is None else np.asarray(gauche, dtype=float)
        Di, Gi = self._dedans(D, 1, e, fond, perce), self._dedans(G, -1, e, fond, perce)
        self._int = (Di, Gi)
        self.y0 = max(Di[0][1], Gi[0][1]) if bas is None else bas     # bas : le liquide s'arrête au robinet
        self.y1 = min(Di[-1][1], Gi[-1][1])
        self._ymax = self.y1 if plein_a is None else plein_a
        self._table()
        self.menisque, self.couches = menisque, couches
        ext = np.vstack([G[::-1], D[1:]])
        inter = np.vstack([Gi[::-1], Di])
        if perce:                                   # pipette, compte-gouttes : deux parois séparées, pointe ouverte
            parois = VGroup(*[o_aplat(np.vstack([a, b[::-1]]), teinte, 0.22) for a, b in ((D, Di), (G, Gi))])
            contour = VGroup(o_ligne(np.vstack([D, Di[-1:]]), LUM, sw), o_ligne(np.vstack([G, Gi[-1:]]), LUM, sw))
        else:
            parois = o_aplat(np.vstack([ext, inter[::-1]]), teinte, 0.22)
            contour = o_ligne(np.vstack([Gi[-1:], ext, Di[-1:]]), LUM, sw)
        self.contour = contour
        vitre = o_aplat(inter, teinte, voile)
        self.liquide = VGroup(VMobject(stroke_width=0), VMobject(stroke_width=0))
        h = self.y1 - self.y0
        ya, yb = self.y0 + reflet[0] * h, self.y0 + reflet[1] * h
        self.verre = VGroup(vitre, self._ombre(0.3 if ombre else 0.0), parois,
                            self._bande(ya, yb, -0.84, -0.7, WHITE, 0.3), contour)
        self.reperes = VGroup(*(reperes or []))
        self.add(self.liquide, self.verre, self.reperes)
        P = contour.get_all_points()
        self._k = np.linspace(0, len(P) - 1, 40).astype(int)
        self._ref = np.column_stack([P[self._k][:, :2], np.ones(40)])
        self.niveau, self.couleur, self.op = niveau, c, op
        self.regler(niveau, c, op)

    # ---------- géométrie ----------
    @staticmethod
    def _dedans(P, s, e, fond, perce):
        """Profil intérieur : décalé de l'épaisseur e (paroi) à fond (sous le liquide)."""
        T = np.gradient(P, axis=0)
        T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
        N = np.column_stack([-T[:, 1], T[:, 0]]) * s
        k = np.clip(np.linspace(1 - len(P) / 12, 1, len(P)), 0, 1)[:, None]     # bord supérieur coupé à l'horizontale
        N = N * (1 - k) + np.array([-s, 0]) * k
        ep = np.full(len(P), e) if perce else e + (fond - e) * np.clip(N[:, 1], 0, 1) ** 2
        Q = P + N * ep[:, None]
        Q[:, 0] = s * np.maximum(s * Q[:, 0], 0.004)
        for i in range(1, len(Q)):
            Q[i, 1] = max(Q[i, 1], Q[i - 1, 1])
        return Q

    def _x(self, y, cote):
        """Abscisse de la paroi intérieure à la hauteur y (cote 0 : droite, 1 : gauche)."""
        P = self._int[cote]
        k = np.searchsorted(P[:, 1], P[0, 1] + 1e-6)
        Q = P[max(k - 1, 0):]
        return np.interp(y, Q[:, 1], Q[:, 0])

    def _table(self):
        ys = np.linspace(self.y0, self._ymax, 400)
        r = (self._x(ys, 0) - self._x(ys, 1)) / 2
        v = np.concatenate([[0], np.cumsum((r[1:] ** 2 + r[:-1] ** 2) / 2)])
        self._ys, self._vs = ys, v / v[-1]

    def _y_de(self, niveau):
        return float(np.interp(niveau, self._vs, self._ys))

    def _bande(self, ya, yb, u0, u1, c, op):
        """Reflet ou ombre : bande qui suit la paroi, amincie aux deux bouts."""
        ys = ya + (yb - ya) * (1 - np.cos(np.linspace(0, PI, 90))) / 2
        x = self._x(ys, 0) if u0 > 0 else -self._x(ys, 1)
        d = np.minimum(1, np.minimum(ys - ya, yb - ys) / min(0.12 * (yb - ya), abs(u0 - u1) * x.max() * 0.6))
        f = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1))
        m, d = (u0 + u1) / 2, (u0 - u1) / 2
        return o_aplat(np.vstack([np.column_stack([x * (m + d * f), ys]), np.column_stack([x * (m - d * f), ys])[::-1]]), c, op)

    def _ombre(self, op):
        """Ombre intérieure à droite, de plus en plus forte vers la paroi."""
        ys = np.unique(np.concatenate([np.linspace(self.y0, self.y1, 60), self._int[0][:, 1]]))
        x = self._x(ys, 0)
        q = max(0.4 * x.max(), x.max() - 0.7)
        m = o_aplat(np.vstack([np.column_stack([np.maximum(x, q), ys]), [[q, ys[-1]], [q, ys[0]]]]), BLACK, 1)
        m.set_sheen_direction(RIGHT)
        m.set_fill([BLACK, BLACK], opacity=[0.0, op])
        return m

    def _tranche(self, ya, yb, menisque):
        """Liquide compris entre ya et yb (surface en ménisque) et liseré de la surface."""
        ys = np.unique(np.concatenate([np.linspace(ya, yb, 50), self._int[0][:, 1].clip(ya, yb)]))
        xd, xg = self._x(yb, 0), self._x(yb, 1)
        xs = (xg + xd) / 2 - (xd - xg) / 2 * np.cos(np.linspace(0, PI, 61))
        r, ell = (xd - xg) / 2, 0.09
        m = min(menisque, 0.55 * r, max(0.0, 0.8 * (yb - ya)))
        surf = yb + m * (np.cosh((xs - (xd + xg) / 2) / ell) - 1) / (math.cosh(r / ell) - 1)
        h = min(0.035, 0.3 * r, 0.4 * (yb - ya))
        S = np.column_stack([xs, surf])
        corps = np.vstack([np.column_stack([self._x(ys, 1), ys]), S, np.column_stack([self._x(ys, 0), ys])[::-1]])
        return corps, np.vstack([S, (S - [0, h])[::-1]])

    def _incline(self, angle):
        """Liquide d'un récipient penché : même quantité, surface horizontale à l'écran."""
        voulu = _surface(self._tranche(self.y0, self._y_de(self.niveau), 0.0)[0])
        P = np.vstack([self._int[0], self._int[1][::-1]])
        u = np.array([math.sin(angle), math.cos(angle)])
        a, b = (P @ u).min(), (P @ u).max()
        for _ in range(22):
            m = (a + b) / 2
            a, b = (m, b) if _surface(_coupe(P, u, m)[0]) < voulu else (a, m)
        corps, S = _coupe(P, u, a)
        S = S[np.argsort(S @ [u[1], -u[0]])] if len(S) > 1 else np.repeat(corps[:1], 2, axis=0)
        k = 2 * int(np.argmax([np.linalg.norm(S[i + 1] - S[i]) for i in range(0, len(S) - 1, 2)]))
        S = S[k:k + 2]
        return corps, np.vstack([S, (S - 0.035 * u)[::-1]])

    def _A(self):
        """Position actuelle de l'objet (déplacé, réduit, tourné) : matrice locale → écran."""
        P = self.contour.get_all_points()[self._k][:, :2]
        return np.linalg.lstsq(self._ref, P, rcond=None)[0]

    def _ecran(self, P):
        P = np.atleast_2d(np.asarray(P, dtype=float))
        return _pt(np.column_stack([P, np.ones(len(P))]) @ self._A())

    # ---------- à utiliser dans les vidéos ----------
    def regler(self, niveau=None, c=None, op=None):
        """Change tout de suite le niveau, la couleur ou l'opacité (à l'écran : self.p(obj.remplir(…)))."""
        self.niveau = self.niveau if niveau is None else max(0.0, min(1.0, niveau))
        self.couleur = self.couleur if c is None else c
        self.op = self.op if op is None else op
        A = self._A()
        t_ = math.atan2(A[0, 1], A[0, 0])
        self.verre[1].set_sheen_direction(np.array([math.cos(t_), math.sin(t_), 0.0]))
        ech = lambda P: (np.column_stack([P, np.ones(len(P))]) @ A)
        if self.couches:
            g, y = [], self.y0
            for part, c_, o_ in self.couches:
                y2 = self._y_de(self._v(y) + part)
                corps, lis = self._tranche(y, y2, 0.0 if o_ >= 1 else self.menisque * 0.5)
                g += [self._colorer(ech(corps), c_, o_), o_aplat(ech(lis), o_mix(c_, WHITE, 0.35), 0.5 * o_)]
                y = y2
            self.liquide.submobjects = g
            return self
        if self.niveau < 1e-3:
            vide = np.repeat(ech(np.array([[0.0, self.y0]])), 3, axis=0)
            corps, lis = vide, vide
        elif abs(math.atan2(A[0, 1], A[0, 0])) > 0.02:
            corps, lis = (ech(P) for P in self._incline(math.atan2(A[0, 1], A[0, 0])))
        else:
            corps, lis = (ech(P) for P in self._tranche(self.y0, self._y_de(self.niveau), self.menisque))
        for vieux, neuf in zip(self.liquide, (self._colorer(corps, self.couleur, self.op),
                                              o_aplat(lis, o_mix(self.couleur, WHITE, 0.55), min(0.85, 0.25 + self.op)))):
            vieux.become(neuf)
            if hasattr(vieux, "_base"):
                del vieux._base
        return self

    @staticmethod
    def _colorer(P, c, op):
        return o_aplat(P, (o_mix(c, WHITE, 0.10), o_mix(c, BLACK, 0.16)), op)

    def _v(self, y):
        return float(np.interp(y, self._ys, self._vs))

    def remplir(self, niveau=None, c=None, op=None, **kw):
        """Animation : niveau (0 à 1, en volume ; 1 = trait de jauge ou bord), couleur c, opacité op."""
        return Remplir(self, niveau, c, op, **kw)

    def pencher(self, angle, about_point=None, **kw):
        """Animation : incline l'objet, la surface du liquide reste horizontale (rotate la ferait tourner avec le verre)."""
        return Pencher(self, angle, about_point, **kw)

    def ouverture(self, dy=0.0):
        """Point au centre de l'ouverture (dy au-dessus)."""
        return self._ecran([[(self._int[0][-1][0] + self._int[1][-1][0]) / 2, self.y1 + dy]])[0]

    def surface(self):
        """Point au centre de la surface du liquide."""
        y = self._y_de(self.niveau)
        return self._ecran([[(self._x(y, 0) + self._x(y, 1)) / 2, y]])[0]

    def fond(self):
        """Point au fond du récipient (à l'intérieur)."""
        return self._ecran([[0, self.y0]])[0]

    def places(self, n, r=0.07, graine=1, niveau=None):
        """n points bien répartis dans le liquide, à r au moins des parois (particules de soluté)."""
        rnd = np.random.default_rng(graine)
        yh = self._y_de(self.niveau if niveau is None else niveau)
        while True:
            C = np.column_stack([rnd.uniform(self._int[1][:, 0].min(), self._int[0][:, 0].max(), 4000),
                                 rnd.uniform(self.y0 + r, max(self.y0 + 1.1 * r, yh - r), 4000)])
            C = C[(C[:, 0] > self._x(C[:, 1], 1) + 1.2 * r) & (C[:, 0] < self._x(C[:, 1], 0) - 1.2 * r)]
            if len(C) >= n:
                break
            r *= 0.8                                # récipient trop étroit : marge réduite
        choisis = [C[0]]
        d = np.linalg.norm(C - C[0], axis=1)
        while len(choisis) < n:                     # le point le plus loin des précédents, avec un peu de hasard
            k = int(np.argmax(d * rnd.uniform(0.75, 1.0, len(C))))
            choisis.append(C[k])
            d = np.minimum(d, np.linalg.norm(C - C[k], axis=1))
        return self._ecran(choisis)


def _grad(x1, ys, longs=(), L=0.2, sens=-1):
    """Graduations du verre : traits fins, un sur deux plus long."""
    return [o_ligne([[x1, y], [x1 + sens * (L if k in longs else 0.6 * L), y]], LUM, DETAIL, 0.6) for k, y in enumerate(ys)]


# =====================================================================
#  Verrerie
# =====================================================================
def becher(w=2.2, h=2.6, niveau=0.6, c=EAU, op=0.6, grad=True, couches=None):
    """Bécher (bec verseur à gauche). couches = [(part du volume, couleur, opacité), …] du bas vers le haut ;
    opacité 1 = solide (surface plane)."""
    a, r, b = w / 2, 0.1 * w, 0.07 * w
    droite = o_chemin((0, 0), (a - r, 0), ((a - 0.45 * r, 0), (a, 0.45 * r), (a, r)), (a, h - 0.14),
                    ((a, h - 0.07), (a + 0.015, h - 0.03), (a + 0.06, h)))
    gauche = o_chemin((0, 0), (-a + r, 0), ((-a + 0.45 * r, 0), (-a, 0.45 * r), (-a, r)), (-a, h - 0.42),
                    ((-a, h - 0.2), (-a - 0.3 * b, h - 0.07), (-a - 1.4 * b, h + 0.02)))
    ys = [h * k / 10 for k in range(2, 9)]
    return Verre(droite, gauche, e=0.05, fond=0.1, niveau=niveau, c=c, op=op, couches=couches, reflet=(0.1, 0.82),
                 reperes=_grad(a - 0.13, ys, (0, 2, 4, 6), 0.1 * w) if grad else None)


def cristallisoir(w=4.4, h=1.4, niveau=0.7, c=EAU, op=0.45):
    """Cristallisoir : large et bas, sans graduation."""
    a, r = w / 2, 0.2
    P = o_chemin((0, 0), (a - r, 0), ((a - 0.45 * r, 0), (a, 0.45 * r), (a, r)), (a, h - 0.12),
               ((a, h - 0.05), (a + 0.02, h - 0.02), (a + 0.06, h)))
    o = Verre(P, e=0.05, fond=0.09, niveau=niveau, c=c, op=op)
    o.verre[3].become(o._bande(o.y0 + 0.15 * h, o.y0 + 0.75 * h, -0.955, -0.925, WHITE, 0.3))
    return o


def glacon(a=0.34, angle=0.0):
    """Glaçon (bain froid) : à ajouter avant le cristallisoir."""
    g = Objet(o_aplat(o_arrondi(-a / 2, a / 2, -a / 2, a / 2, 0.07), ("#FFFFFF", "#A9D8F0"), 0.75, LUM, DETAIL),
              o_aplat(o_arrondi(-0.32 * a, -0.2 * a, -0.25 * a, 0.3 * a, 0.03), WHITE, 0.6))
    return g.rotate(angle)


def fiole_jaugee(r=0.8, niveau=1.0, c=EAU, op=0.6, bouchon=False):
    """Fiole jaugée. niveau = part du volume jaugé (1 : bas du ménisque sur le trait). Le trait est dans [2]."""
    R, n = r, 0.17 * r
    H, ye = 4.7 * R, 2.3 * R                        # haut du col, fin de l'épaule
    yt = ye + 0.5 * (H - ye)
    P = o_chemin((0, 0), (0.5 * R, 0), ((0.86 * R, 0), (R, 0.36 * R), (R, 0.82 * R)),
               ((R, 1.42 * R), (n, 1.5 * R), (n, ye)), (n, H - 0.12), ((n, H - 0.05), (n + 0.01, H - 0.02), (n + 0.05, H)))
    o = Verre(P, e=0.035, fond=0.07, plein_a=yt, niveau=niveau, c=c, op=op, menisque=0.07, reflet=(0.05, 0.4),
              reperes=[o_ligne([[-n - 0.1, yt], [n + 0.1, yt]], LUM, TRAIT)])
    o.verre.add(o._bande(ye + 0.1 * R, H - 0.2 * R, -0.7, -0.35, WHITE, 0.28))
    if bouchon:
        o.bouchon = VGroup(o_plein(-n + 0.025, n - 0.025, H - 0.22, H + 0.05, GRIS_M, 0.03),
                           o_plein(-n - 0.07, n + 0.07, H + 0.02, H + 0.17, GRIS_M, 0.05))
        o.add(o.bouchon)
    return o


def pipette_jaugee(h=3.6, niveau=1.0, c=EAU, op=0.75, poire=False):
    """Pipette jaugée à un trait. poire=True : avec sa propipette. La pointe est en bas (get_bottom)."""
    t, b = 0.062, 0.2
    P = o_chemin((0.024, 0), ((0.03, 0.06 * h), (t, 0.08 * h), (t, 0.15 * h)), (t, 0.27 * h),
               ((t, 0.33 * h), (b, 0.32 * h), (b, 0.4 * h)), (b, 0.5 * h),
               ((b, 0.58 * h), (t, 0.57 * h), (t, 0.63 * h)), (t, h))
    yt = 0.8 * h
    o = Verre(P, e=0.02, perce=True, plein_a=yt, niveau=niveau, c=c, op=op, menisque=0.03, sw=2, reflet=(0.34, 0.56),
              reperes=[o_ligne([[-t - 0.09, yt], [t + 0.09, yt]], LUM, TRAIT)])
    if poire:
        B = o_chemin((0, 0), (0.08, 0), ((0.1, 0.12), (0.26, 0.14), (0.26, 0.42)), ((0.26, 0.68), (0.1, 0.74), (0, 0.74)))
        B = np.vstack([B, (B * [-1, 1])[::-1]]) + [0, h - 0.08]
        o.poire = VGroup(o_aplat(B, (o_mix("#B4483C", WHITE, 0.2), o_mix("#B4483C", BLACK, 0.25)), direction=RIGHT))
        o.add(o.poire)
    return o


def tube_essai(h=2.0, r=0.25, niveau=0.45, c=EAU, op=0.6):
    """Tube à essai : fond rond, ouvert en haut."""
    k = 0.5523 * r
    P = o_chemin((0, 0), ((k, 0), (r, r - k), (r, r)), (r, h - 0.1), ((r, h - 0.04), (r + 0.01, h - 0.01), (r + 0.05, h)))
    return Verre(P, e=0.035, fond=0.035, niveau=niveau, c=c, op=op, reflet=(0.12, 0.9))


def cuve_spectro(w=0.9, h=1.9, niveau=0.8, c="#D63AA8", op=0.6):
    """Cuve de spectrophotométrie : section carrée, fond épais, ouverte en haut (w = longueur traversée)."""
    a, r = w / 2, 0.06
    P = o_chemin((0, 0), (a - r, 0), ((a - 0.45 * r, 0), (a, 0.45 * r), (a, r)), (a, h))
    return Verre(P, e=0.055, fond=0.14, niveau=niveau, c=c, op=op, menisque=0.05, reflet=(0.06, 0.94))


def cuve_ccm(w=3.0, h=3.2, niveau=0.1, c="#9ED8F7", op=0.5, couvercle=True):
    """Cuve à chromatographie, avec son couvercle ([3]). Ajouter la plaque AVANT la cuve (elle est derrière le verre).
    Vérifier que l'éluant reste sous la ligne de dépôt : o.surface()[1]."""
    a, r = w / 2, 0.16
    P = o_chemin((0, 0), (a - r, 0), ((a - 0.45 * r, 0), (a, 0.45 * r), (a, r)), (a, h))
    o = Verre(P, e=0.055, fond=0.1, niveau=niveau, c=c, op=op, reflet=(0.2, 0.92), ombre=False)
    o.verre[3].become(o._bande(o.y0 + 0.25 * h, o.y0 + 0.88 * h, -0.95, -0.91, WHITE, 0.3))
    if couvercle:
        o.couvercle = VGroup(o_aplat(o_arrondi(-a - 0.12, a + 0.12, h + 0.02, h + 0.12, 0.05), LUM, 0.25, LUM, TRAIT))
        o.add(o.couvercle)
    return o


def compte_gouttes(h=1.5, niveau=0.35, c=EAU, op=0.6):
    """Compte-gouttes : tube effilé et tétine en caoutchouc."""
    t = 0.085
    P = o_chemin((0.025, 0), ((0.03, 0.14 * h), (t, 0.2 * h), (t, 0.36 * h)), (t, h))
    o = Verre(P, e=0.022, perce=True, niveau=niveau, c=c, op=op, menisque=0.03, sw=2, reflet=(0.4, 0.92))
    B = o_chemin((0.15, 0), (0.15, 0.1), ((0.15, 0.14), (0.11, 0.12), (0.12, 0.18)), ((0.19, 0.3), (0.17, 0.56), (0, 0.56)))
    B = np.vstack([B, (B * [-1, 1])[::-1]]) + [0, h - 0.14]
    o.tetine = VGroup(o_aplat(B, (o_mix("#B4483C", WHITE, 0.2), o_mix("#B4483C", BLACK, 0.25)), direction=RIGHT))
    o.add(o.tetine)
    return o


def _etiquette(tex, x, y, w, h, fs=26, dechiree=False):
    """Étiquette en papier : formule (LaTeX) ou « ? »."""
    if dechiree:
        P = [[-w / 2, h / 2], [w / 2, h / 2], [w / 2, -0.12 * h], [0.32 * w, -0.34 * h], [0.18 * w, -0.16 * h],
             [0.02 * w, -0.46 * h], [-0.14 * w, -0.2 * h], [-0.33 * w, -0.5 * h], [-w / 2, -0.26 * h]]
    else:
        P = o_arrondi(-w / 2, w / 2, -h / 2, h / 2, 0.04)
    p = o_aplat(np.array(P) + [x, y], ("#F6F1E4", "#DDD6C4"), direction=RIGHT)
    g = VGroup(p)
    if tex:
        t = MathTex(tex, color="#22262E", font_size=fs)
        if t.width > 0.84 * w:
            t.scale_to_fit_width(0.84 * w)
        g.add(t.move_to([x, y + (0.12 * h if dechiree else 0), 0]))
    return g


def bouteille(h=2.8, niveau=0.8, c=EAU, op=0.6, etiquette=None, dechiree=False):
    """Bouteille bouchée. etiquette : texte LaTeX ; dechiree=True : étiquette déchirée."""
    a, n, r = 0.21 * h, 0.075 * h, 0.05 * h
    P = o_chemin((0, 0), (a - r, 0), ((a - 0.4 * r, 0), (a, 0.4 * r), (a, r)), (a, 0.58 * h),
               ((a, 0.74 * h), (n, 0.7 * h), (n, 0.85 * h)), (n, 0.95 * h))
    o = Verre(P, e=0.045, fond=0.09, plein_a=0.82 * h, niveau=niveau, c=c, op=op, reflet=(0.06, 0.6))
    o.bouchon = VGroup(o_plein(-n - 0.05, n + 0.05, 0.915 * h, h, GRIS_M, 0.04))
    o.add(o.bouchon)
    if etiquette is not None or dechiree:
        o.etiquette = _etiquette(etiquette, 0, 0.33 * h, 2 * a - 0.02, 0.26 * h, 34, dechiree)
        o.add(o.etiquette)
    return o


def flacon(tex=r"\mathrm{H_2O_2}", h=1.7, niveau=0.75, verre="#C77B3B"):
    """Flacon de réactif en verre brun, avec étiquette."""
    a, n, r = 0.29 * h, 0.12 * h, 0.07 * h
    P = o_chemin((0, 0), (a - r, 0), ((a - 0.4 * r, 0), (a, 0.4 * r), (a, r)), (a, 0.6 * h),
               ((a, 0.75 * h), (n, 0.7 * h), (n, 0.82 * h)), (n, 0.9 * h))
    o = Verre(P, e=0.045, fond=0.07, plein_a=0.72 * h, niveau=niveau, c="#6B3F1D", op=0.75, teinte=verre, voile=0.38,
              reflet=(0.06, 0.66))
    o.bouchon = VGroup(o_plein(-n - 0.07, n + 0.07, 0.83 * h, h, "#2F3542", 0.04))
    o.etiquette = _etiquette(tex, 0, 0.33 * h, 2 * a - 0.02, 0.3 * h, 28)
    o.add(o.bouchon, o.etiquette)
    return o


def dosette(h=1.8, niveau=0.8, c="#E040FB", op=0.8):
    """Unidose en plastique souple, avec sa languette à tourner."""
    a, n, r = 0.2 * h, 0.05 * h, 0.09 * h
    P = o_chemin((0, 0), (a - r, 0), ((a - 0.4 * r, 0), (a, 0.4 * r), (a, r)), (a, 0.5 * h),
               ((a, 0.66 * h), (n, 0.6 * h), (n, 0.74 * h)), (n, 0.78 * h))
    o = Verre(P, e=0.035, fond=0.04, plein_a=0.68 * h, niveau=niveau, c=c, op=op, reflet=(0.08, 0.62))
    o.languette = VGroup(o_aplat(o_arrondi(-0.13 * h, 0.13 * h, 0.78 * h, h, 0.05), LUM, 0.3, LUM, TRAIT),
                         *[o_ligne([[x, 0.82 * h], [x, 0.96 * h]], LUM, DETAIL, 0.5) for x in (-0.06 * h, 0, 0.06 * h)])
    o.add(o.languette)
    return o


def cloche(w=2.0, h=2.4):
    """Cloche en verre posée sur son socle. L'objet à couvrir s'ajoute avant."""
    a = w / 2
    P = o_chemin((a, 0), (a, h - a), ((a, h - 0.45 * a), (0.55 * a, h), (0, h)))
    E = np.vstack([P, (P * [-1, 1])[::-1][1:]])
    T = np.gradient(E, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    I_ = E + np.column_stack([-T[:, 1], T[:, 0]]) * 0.045
    Q = o_chemin((-0.84 * a, 0.12 * h), (-0.84 * a, h - a), ((-0.84 * a, h - 0.62 * a), (-0.62 * a, h - 0.32 * a), (-0.4 * a, h - 0.2 * a)))
    Qi = o_chemin((-0.75 * a, 0.12 * h), (-0.75 * a, h - a), ((-0.75 * a, h - 0.66 * a), (-0.56 * a, h - 0.38 * a), (-0.4 * a, h - 0.22 * a)))
    k = np.linspace(0, PI, 12)
    B = np.column_stack([-0.795 * a + 0.045 * a * np.cos(k), 0.12 * h - 0.045 * a * np.sin(k)])
    return Objet(o_aplat(E, LUM, 0.05), o_aplat(np.vstack([E, I_[::-1]]), LUM, 0.22), o_aplat(np.vstack([Q, Qi[::-1], B]), WHITE, 0.26),
                 o_ligne(E), VGroup(o_plein(-0.1, 0.1, h - 0.02, h + 0.16, GRIS_C, 0.08)),
                 o_plein(-a - 0.25, a + 0.25, -0.16, -0.01, GRIS_M, 0.05, horizontal=False))


class Pousser(Animation):
    """Déplace le piston d'une seringue jusqu'au volume v."""

    def __init__(self, s, v, **kw):
        self.v1 = v
        super().__init__(s, **kw)

    def begin(self):
        self.v0 = self.mobject.volume
        super().begin()

    def interpolate_mobject(self, alpha):
        self.mobject.regler(self.v0 + (self.v1 - self.v0) * self.rate_func(alpha))


class Seringue(Objet):
    """[0] contenu, [1] piston, [2] corps, [3] graduations. s.volume : volume courant ; self.p(s.pousser(20))."""

    def __init__(self, volume=30, vmax=60, L=5.4, h=1.1, c=EAU, op=0.35, pas=10, nombres=True, bouchee=True):
        super().__init__()
        self.L, self.h, self.vmax, self.volume = L, h, vmax, volume
        b, e = h / 2, 0.05
        T = o_chemin((L + 0.35, b), (0.12, b), ((0.03, b), (0, b - 0.05), (0, b - 0.14)), (0, 0.13), (-0.42, 0.09))
        Ti = o_chemin((L + 0.35, b - e), (0.13, b - e), ((0.07, b - e), (0.05, b - e - 0.03), (0.05, b - e - 0.1)), (0.05, 0.075), (-0.42, 0.05))
        bas = lambda P: P * [1, -1]
        self.contenu = VGroup(o_aplat(Ti, c, op))
        self._ti = Ti
        yb = b - e - 0.01
        self.piston = VGroup(o_plein(0.18, L + 0.9, -0.09, 0.09, GRIS_M, 0.02, False),
                             o_plein(L + 0.86, L + 1.02, -0.62 * h, 0.62 * h, GRIS_C, 0.06, False),
                             o_plein(0, 0.26, -yb, yb, GRIS_F, 0.05, False),
                             *[o_ligne([[x, -yb + 0.02], [x, yb - 0.02]], BLACK, DETAIL, 0.45) for x in (0.09, 0.17)])
        self.corps = VGroup(*[o_aplat(np.vstack([P, Q[::-1]]), LUM, 0.22) for P, Q in ((T, Ti), (bas(T), bas(Ti)))],
                            o_aplat(np.vstack([Ti, bas(Ti)[::-1]]), LUM, 0.05),
                            o_aplat(o_arrondi(0.3, L, b - 0.27, b - 0.17, 0.05), WHITE, 0.22),
                            o_ligne(T), o_ligne(bas(T)),
                            *[o_plein(L + 0.33, L + 0.45, y0, y1, GRIS_C, 0.04, False) for y0, y1 in ((b - 0.05, b + 0.24), (-b - 0.24, -b + 0.05))])
        if bouchee:
            self.corps.add(o_plein(-0.62, -0.36, -0.17, 0.17, GRIS_M, 0.05, False))
        self.grad = VGroup()
        for k in range(0, 2 * int(vmax / pas) + 1):
            v = k * pas / 2
            x = self._xv(v)
            self.grad.add(o_ligne([[x, -b + e], [x, -b + e + (0.24 if k % 2 == 0 else 0.13)]], LUM, DETAIL, 0.8))
            if nombres and k % 2 == 0:
                self.grad.add(MathTex("%g" % v, color=GRIS_C, font_size=24).move_to([x, -b - 0.24, 0]))
        if nombres:
            self.grad.add(MathTex(r"\mathrm{mL}", color=GRIS_C, font_size=24).move_to([self.L + 0.8, -b - 0.24, 0]))
        self.add(self.contenu, self.piston, self.corps, self.grad)
        P = self.corps[4].points
        self._ref = np.column_stack([np.vstack([P[:, :2], self.corps[5].points[:, :2]]), np.ones(2 * len(P))])
        self._c, self._op, self._pose = c, op, 0.0
        self.regler(volume)

    def _xv(self, v):
        return 0.05 + (self.L - 0.05) * v / self.vmax

    def _A(self):
        P = np.vstack([self.corps[4].points[:, :2], self.corps[5].points[:, :2]])
        return np.linalg.lstsq(self._ref, P, rcond=None)[0]

    def regler(self, v):
        A = self._A()
        x = self._xv(v)
        self.piston.shift(_pt([(np.array([x - self._pose, 0]) @ A[:2])])[0])
        self._pose, self.volume = x, v
        Q = self._ti[self._ti[:, 0] < x]
        Q = np.vstack([[[x, self.h / 2 - 0.05]], Q])
        C = np.vstack([Q, (Q * [1, -1])[::-1]])
        self.contenu[0].set_points_as_corners(_pt(np.column_stack([np.vstack([C, C[:1]]), np.ones(len(C) + 1)]) @ A))
        return self

    def pousser(self, v, **kw):
        return Pousser(self, v, **kw)


def seringue(volume=30, **kw):
    """Seringue graduée horizontale, pointe à gauche (bouchée : gaz enfermé)."""
    return Seringue(volume, **kw)


# ---------- Mesurer et verser ----------
def erlenmeyer(w=2.1, h=2.6, niveau=0.4, c=EAU, op=0.6, grad=True):
    """Erlenmeyer : fond large, flancs coniques, col étroit."""
    a, n = w / 2, 0.19 * w
    pente = (a - n - 0.13) / (0.66 * h - 0.2)       # raccord lisse entre le flanc et le col
    P = o_chemin((0, 0), (a - 0.16, 0), ((a - 0.02, 0), (a + 0.03, 0.08), (a - 0.03, 0.2)), (n + 0.1, 0.66 * h),
                 ((n + 0.1 - 0.06 * h * pente, 0.72 * h), (n, 0.75 * h), (n, 0.82 * h)), (n, h - 0.13), ((n, h - 0.06), (n + 0.015, h - 0.02), (n + 0.06, h)))
    o = Verre(P, e=0.045, fond=0.09, plein_a=0.72 * h, niveau=niveau, c=c, op=op, reflet=(0.08, 0.62))
    if grad:
        for k in range(1, 5):
            y = o._y_de(0.18 * k + 0.08)
            o.reperes.add(o_ligne([[0.1, y], [0.1 + (0.2 if k % 2 else 0.32), y]], LUM, DETAIL, 0.6))
    return o


def eprouvette(vmax=100, h=3.6, r=0.3, niveau=0.6, c=EAU, op=0.6, nombres=True):
    """Éprouvette graduée. niveau = volume lu / vmax (bas du ménisque sur la graduation)."""
    H = h - 0.12
    P = o_chemin((0, 0), (r - 0.1, 0), ((r - 0.04, 0), (r, 0.04), (r, 0.1)), (r, H - 0.12), ((r, H - 0.05), (r + 0.015, H - 0.02), (r + 0.06, H)))
    G = o_chemin((0, 0), (-r + 0.1, 0), ((-r + 0.04, 0), (-r, 0.04), (-r, 0.1)), (-r, H - 0.24), ((-r, H - 0.12), (-r - 0.04, H - 0.04), (-r - 0.17, H + 0.02)))
    o = Verre(P, G, e=0.035, fond=0.09, plein_a=0.86 * H, niveau=niveau, c=c, op=op, menisque=0.05, reflet=(0.06, 0.88))
    for k in range(1, 21):
        y, L = o._y_de(k / 20), 0.24 if k % 2 == 0 else 0.13
        o.reperes.add(o_ligne([[r - 0.05 - L, y], [r - 0.05, y]], LUM, DETAIL, 0.7))
        if nombres and k % 4 == 0:
            o.reperes.add(MathTex("%g" % (vmax * k / 20), color=GRIS_C, font_size=20).move_to([r + 0.12, y, 0], aligned_edge=LEFT))
    a = 0.62
    F = o_chemin((0, 0.02), (0.16, 0.02), ((0.3, 0.02), (a, -0.02), (a, -0.1)), ((a, -0.14), (a - 0.03, -0.14), (a - 0.06, -0.14)), (0, -0.14))
    o.pied = VGroup(o_aplat(np.vstack([F, (F * [-1, 1])[::-1]]), LUM, 0.25, LUM, TRAIT))
    o.add(o.pied)
    return o


class Burette(Verre):
    """Burette graduée, zéro en haut. self.p(b.verser(12.5)) : la lecture passe à 12,5 mL."""

    def __init__(self, vmax=25, h=5.0, c=EAU, op=0.7, verse=0.0, nombres=True):
        t = 0.115
        P = o_chemin((0.025, 0), ((0.03, 0.1), (0.05, 0.16), (0.05, 0.28)), (0.05, 0.66), ((0.05, 0.76), (t, 0.76), (t, 0.9)), (t, h))
        self.vmax, self._haut, self._bas = vmax, h - 0.35, 1.05
        super().__init__(P, e=0.022, perce=True, plein_a=h - 0.35, c=c, op=op, menisque=0.035, sw=2, reflet=(0.2, 0.97))
        for k in range(0, 2 * vmax // 5 * 5 + 1 if vmax <= 25 else vmax + 1):
            n = 2 * vmax // 5 * 5 if vmax <= 25 else vmax
            v = vmax * k / n
            gros = abs(v / 5 - round(v / 5)) < 1e-6
            y = self._yv(v)
            self.reperes.add(o_ligne([[t - 0.02 - (0.15 if gros else 0.07), y], [t - 0.02, y]], LUM, DETAIL if gros else 1, 0.8 if gros else 0.5))
            if gros and nombres:
                self.reperes.add(MathTex("%g" % v, color=GRIS_C, font_size=22).move_to([t + 0.1, y, 0], aligned_edge=LEFT))
        self.robinet = VGroup(o_plein(-0.13, 0.13, 0.4, 0.58, "#4C86C6", 0.05, False), o_plein(0.13, 0.42, 0.45, 0.53, "#4C86C6", 0.03, False),
                              o_plein(0.36, 0.45, 0.34, 0.64, "#4C86C6", 0.04, False))
        self.add(self.robinet)
        self.regler(self._niv(verse))

    def _yv(self, v):
        return self._haut - (self._haut - self._bas) * v / self.vmax

    def _niv(self, v):
        return self._v(self._yv(v))

    def verser(self, v, **kw):
        """Animation : le volume versé atteint v (mL), quel que soit le volume déjà versé."""
        return self.remplir(self._niv(v), **kw)

    def pointe(self):
        """Point au bout de la pointe (d'où tombent les gouttes)."""
        return self._ecran([[0, 0]])[0]


def burette(**kw):
    """Burette graduée (vmax, h, c, op, verse, nombres)."""
    return Burette(**kw)


def potence(h=5.6, bras=((3.6, 1.3),)):
    """Support : socle, tige, pinces. bras = [(hauteur, longueur vers la droite), …]. L'objet tenu s'ajoute par-dessus."""
    o = Objet(o_plein(-0.05, 0.05, 0.1, h, GRIS_C, 0.04), o_plein(-0.35, 2.25, -0.02, 0.14, GRIS_F, 0.06, False))
    for y, L in bras:
        o.add(o_plein(0, L - 0.1, y - 0.045, y + 0.045, GRIS_C, 0.03, False), o_plein(-0.12, 0.12, y - 0.11, y + 0.11, GRIS_M, 0.04),
              o_plein(L - 0.22, L + 0.22, y - 0.08, y + 0.08, GRIS_M, 0.05))
    return o


def entonnoir(w=1.5, h=1.7, niveau=0.0, c=EAU, op=0.6, filtre=False):
    """Entonnoir en verre ; filtre=True : avec son papier filtre."""
    a, y = w / 2, 0.45 * h
    P = o_chemin((0.05, 0), (0.07, 0.9 * y), ((0.07, y), (0.1, y + 0.02), (0.14, y + 0.07)), (a - 0.05, h - 0.12), ((a, h - 0.07), (a, h - 0.04), (a, h)))
    o = Verre(P, e=0.03, perce=True, bas=y, niveau=niveau, c=c, op=op, reflet=(0.2, 0.85), menisque=0.04)
    if filtre:
        F = [[0.03, y + 0.05], [a - 0.09, h + 0.05], [-a + 0.09, h + 0.05], [-0.03, y + 0.05]]
        o.filtre = VGroup(o_aplat(o_adoucir(F), ("#F6F1E4", "#DDD6C4"), 0.9, direction=RIGHT))
        o.submobjects.insert(0, o.filtre)
    return o


# ---------- Chauffer, séparer, synthétiser ----------
def ballon(r=0.85, niveau=0.45, c=EAU, op=0.6, col=0.8):
    """Ballon à fond rond. niveau = part du volume de la boule."""
    n, f = 0.24 * r, math.radians(56)
    t = np.linspace(-PI / 2, f, 60)
    B = np.column_stack([r * np.cos(t), r + r * np.sin(t)])
    p, d, y2 = B[-1], np.array([-math.sin(f), math.cos(f)]), 2.12 * r
    H = y2 + col
    Q = o_chemin(p, (p + 0.22 * r * d, (n, y2 - 0.16 * r), (n, y2)), (n, H - 0.1), ((n, H - 0.04), (n + 0.01, H - 0.01), (n + 0.06, H)))
    return Verre(np.vstack([B, Q[1:]]), e=0.045, fond=0.045, plein_a=1.95 * r, niveau=niveau, c=c, op=op, reflet=(0.12, 0.62))


def refrigerant(h=3.2, eau=True):
    """Réfrigérant droit à eau : l'eau entre en bas ([2][0]) et sort en haut ([2][1])."""
    r, t = 0.27, 0.085
    y0, y1 = 0.42, h - 0.42
    M = o_chemin((t, y0), ((t + 0.05, y0), (r, y0 + 0.02), (r, y0 + 0.24)), (r, y1 - 0.24), ((r, y1 - 0.02), (t + 0.05, y1), (t, y1)))
    J = np.vstack([M, (M * [-1, 1])[::-1]])
    tube = VGroup(*[o_aplat(o_arrondi(x0, x1, 0, h, 0.015), LUM, 0.3) for x0, x1 in ((-t, -t + 0.03), (t - 0.03, t))],
                  *[o_ligne([[x, 0], [x, h]], LUM, 2) for x in (-t, t)])
    tet = VGroup(o_tuyau([[r + 0.07, y0 + 0.34], [r + 0.36, y0 + 0.34]], 0.13), o_tuyau([[-r - 0.07, y1 - 0.34], [-r - 0.36, y1 - 0.34]], 0.13))
    E = o_aplat(J, (o_mix(EAU, WHITE, 0.1), o_mix(EAU, BLACK, 0.16)), 0.42 if eau else 0.0)
    vide = o_aplat(o_arrondi(-t, t, y0, y1, 0.01), "#15181F", 0.75)
    refl = o_aplat(o_arrondi(-r + 0.05, -r + 0.1, y0 + 0.3, y1 - 0.55, 0.025), WHITE, 0.3)
    return Objet(E, vide, tet, o_aplat(J, LUM, 0.06), refl, o_ligne(J, ferme=True), tube)


def ampoule_a_decanter(h=3.6, couches=((0.4, EAU, 0.6), (0.35, "#E9C46A", 0.75)), bouchon=True):
    """Ampoule à décanter : couches = [(part du volume, couleur, opacité), …] du bas (phase la plus dense) vers le haut."""
    R, n = 0.2 * h, 0.045 * h
    P = o_chemin((0.03, 0), ((0.035, 0.1), (0.06, 0.12), (0.06, 0.22)), (0.06, 0.2 * h), ((0.07, 0.3 * h), (R, 0.36 * h), (R, 0.6 * h)),
                 ((R, 0.77 * h), (n, 0.75 * h), (n, 0.86 * h)), (n, 0.93 * h), ((n, 0.95 * h), (n + 0.01, 0.955 * h), (n + 0.05, 0.96 * h)))
    o = Verre(P, e=0.04, perce=True, bas=0.185 * h, plein_a=0.78 * h, couches=list(couches), reflet=(0.28, 0.74))
    y = 0.155 * h
    o.robinet = VGroup(o_plein(-0.15, 0.15, y - 0.09, y + 0.09, "#4C86C6", 0.05, False), o_plein(0.15, 0.4, y - 0.04, y + 0.04, "#4C86C6", 0.03, False),
                       o_plein(0.35, 0.44, y - 0.15, y + 0.15, "#4C86C6", 0.04, False))
    o.add(o.robinet)
    if bouchon:
        o.bouchon = VGroup(o_plein(-n + 0.03, n - 0.03, 0.9 * h, 0.97 * h, GRIS_M, 0.03), o_plein(-n - 0.06, n + 0.06, 0.955 * h, h, GRIS_M, 0.05))
        o.add(o.bouchon)
    return o


def verre_a_pied(h=2.4, niveau=0.5, c=EAU, op=0.6):
    """Verre à pied (réactions rapides, précipités)."""
    y, a = 0.34 * h, 0.27 * h
    P = o_chemin((0, y), ((0.12, y), (0.2, y + 0.06), (0.24, y + 0.18)), (a - 0.03, h - 0.12), ((a, h - 0.05), (a + 0.01, h - 0.02), (a + 0.03, h)))
    o = Verre(P, e=0.045, fond=0.09, niveau=niveau, c=c, op=op, reflet=(0.14, 0.86))
    b = 0.24 * h
    F = o_chemin((0.06, y + 0.01), ((0.055, 0.2), (0.08, 0.13), (0.2, 0.1)), ((0.3, 0.08), (b, 0.07), (b, 0.03)), ((b, 0), (b - 0.02, 0), (b - 0.05, 0)), (0, 0))
    o.pied = VGroup(o_aplat(np.vstack([F, (F * [-1, 1])[::-1]]), LUM, 0.22, LUM, TRAIT))
    o.submobjects.insert(3, o.pied)
    return o


def verre_de_montre(w=1.7, solide=None):
    """Verre de montre (coupelle peu profonde). solide = couleur du petit tas de poudre posé dessus."""
    a = w / 2
    A = o_chemin((-a, 0.26), ((-0.55 * a, 0.0), (0.55 * a, 0.0), (a, 0.26)))
    o = Objet()
    if solide:
        T = o_chemin((-0.52 * a, 0.14), ((-0.3 * a, 0.2), (-0.2 * a, 0.42), (0, 0.42)), ((0.2 * a, 0.42), (0.3 * a, 0.2), (0.52 * a, 0.14)), ((0.2 * a, 0.08), (-0.2 * a, 0.08), (-0.52 * a, 0.14)))
        o.add(o_aplat(T, (o_mix(solide, WHITE, 0.15), o_mix(solide, BLACK, 0.18))))
    return o.add(o_tuyau(A, 0.06))


def agitateur(h=3.0):
    """Baguette de verre pour agiter."""
    return Objet(o_tuyau([[0, 0], [0, h]], 0.09, op=0.35, sw=2))


def pissette(h=2.6, niveau=0.75):
    """Pissette d'eau distillée (plastique souple, bec coudé vers la gauche). L'eau sort en o.tube.get_corner(DL)."""
    a, n = 0.2 * h, 0.1 * h
    P = o_chemin((0, 0), (a - 0.12, 0), ((a - 0.04, 0), (a, 0.04), (a, 0.12)), (a, 0.52 * h), ((a, 0.64 * h), (n, 0.62 * h), (n, 0.7 * h)), (n, 0.74 * h))
    tube = o_tuyau(o_chemin((0, 0.12), (0, 0.86 * h), ((0, 0.95 * h), (-0.06 * h, 0.97 * h), (-0.12 * h, 0.94 * h)), (-0.33 * h, 0.8 * h)), 0.06, sw=DETAIL)
    o = Verre(P, e=0.04, fond=0.05, plein_a=0.62 * h, niveau=niveau, c="#9ED8F7", op=0.4, reflet=(0.08, 0.66), voile=0.12)
    o.bouchon = VGroup(o_plein(-n - 0.06, n + 0.06, 0.71 * h, 0.82 * h, "#4C86C6", 0.05))
    o.etiquette = _etiquette(r"\mathrm{H_2O}", 0, 0.27 * h, 2 * a - 0.02, 0.2 * h, 28)
    o.submobjects.insert(1, VGroup(tube))
    o.add(o.bouchon, o.etiquette)
    o.tube = o.submobjects[1]
    return o


# =====================================================================
#  Contrôle : un nouvel objet est-il dans le style commun ?
# =====================================================================
def controle_style(o):
    """Liste des écarts aux règles de dessin (vide = conforme). À lancer sur tout nouvel objet avant de l'utiliser."""
    ecarts = []
    if not isinstance(o, Objet):
        ecarts.append("l'objet doit être un Objet (ou un Verre), sinon il devient un bloc gris quand on l'estompe")
    textes = set()
    for x in o.get_family():
        if isinstance(x, (MathTex, Text)):
            textes.update(id(y) for y in x.get_family())
    for x in o.get_family():
        if id(x) in textes or isinstance(x, VectorizedPoint) or not len(x.points):
            continue
        nom = type(x).__name__
        if type(x) is not VMobject:
            ecarts.append("%s : forme Manim brute, la tracer avec o_chemin / o_arrondi / o_plein / o_aplat" % nom)
        sw, so = x.get_stroke_width(), x.stroke_rgbas[:, 3].max()
        if sw > 0 and so > 0:
            if round(float(sw), 2) not in (1, DETAIL, 2, TRAIT):
                ecarts.append("%s : trait de %g (permis : 2,5 contour, 2 objet fin, 1,5 détail, 1 petite graduation)" % (nom, sw))
            if x.joint_type != LineJointType.ROUND:
                ecarts.append("%s : angles du trait non arrondis" % nom)
            if np.allclose(x.stroke_rgbas[0, :3], 1.0):
                ecarts.append("%s : contour blanc pur, prendre LUM" % nom)
        f = x.fill_rgbas
        if f[:, 3].min() > 0.95 and len(f) == 1:
            ecarts.append("%s : aplat opaque sans volume, prendre un dégradé (o_plein, ou o_aplat avec deux couleurs)" % nom)
    return sorted(set(ecarts))
