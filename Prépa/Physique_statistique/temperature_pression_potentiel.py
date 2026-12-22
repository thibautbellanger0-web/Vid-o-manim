# =====================================================================
#  PRÉPA – Physique statistique : température, pression, potentiel chimique, trois pentes d'une même fonction S(E, V, N).
#  (Diu et al., Éléments de physique statistique, chap. II, § III, p. 156 à 171.)
#  Vidéo autonome sous-titrée, sans son, en 6 parties :
#  1. Trois cloisons, d'abord concrètement (plaque de cuivre à l'échelle des atomes, disque de cuivre mobile, plaque percée),
#     puis trois échanges simulés (énergie, volume, particules) : qu'est-ce qui décide du sens ?
#  2. Un petit système, réalisé par des atomes posés sur un cristal (5 cases, 2 particules, 2 grains d'énergie) : ses 30 états dessinés, Ω, S = k ln Ω,
#     et le tableau de bord E, V, N avec ses cadenas.
#  3. Température, 4. Pression, 5. Potentiel chimique, toujours dans le même ordre : le geste (une variable poussée, deux
#     bloquées), le compte (30 → 40, 45, 60), la pente (un pas énorme qui rétrécit), l'échange (bilan d'entropie puis
#     simulation), la mise à l'épreuve (signe, unité, cas limite, question posée avant la simulation).
#     Calculs numériques : kT à 300 K, pression d'une mole de gaz, Δμ pour un facteur 10 de concentration.
#  6. Une seule surface S(E, V) vue de profil, de face puis de dessus ; dE = T dS − P dV + μ dN ; bilan ; idées fausses.
#  Notations : P est la pression (jamais une probabilité) ; systèmes 1 et 2 ; E se compte en grains (ε), V en cases ;
#  S, T, P, μ sont les S*, T*, P*, μ* du livre.
#  Couleurs d'accent : énergie (orange), volume (bleu), nombre d'états et entropie (rose). Particules en blanc.
#  Jaune : mises en évidence ; vert : résultats ; or : expressions encadrées. Une seule classe Scene.
# =====================================================================
from manim import *
import math
import numpy as np

config.background_color = "#111318"
if config.frame_rate < 30:
    config.frame_rate = 30

# ---------- Couleurs (les mêmes dans les 3 vidéos) ----------
KC = "#58C4DD"      # vecteur d'onde k, ondes, réseau de l'espace des k (bleu)
EN = "#FF862F"      # énergie, niveaux (orange)
NB = "#FF6F91"      # nombre d'états, Φ, ρ (rose)
ABSO = "#F4D03F"    # mises en évidence (jaune)
RES = "#3BE07A"     # résultats (vert)
OR = "#E3B23C"      # cadres des expressions littérales (or)
UNIT = "#C8C8C8"
SOFT = "#9AA0A6"
GRILLE = "#6B7280"
LUEUR = "#FFB86B"
ROUGE = "#FF5555"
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


def repere(xr, yr, xl, yl, centre, xlab, ylab, xnums=None, ynums=None, xticks=None, yticks=None, fs=22, c=GRILLE):
    """Repère orienté et gradué (axes en bas et à gauche). Retourne VGroup(ax, decor)."""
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


def axes_k(centre, demi_x, demi_y, labx=r"k_x", laby=r"k_y", c=GRILLE, fs=28):
    """Axes de l'espace des k (croix fléchée centrée sur l'origine)."""
    O = np.array(centre, dtype=float)
    kw = dict(buff=0, color=c, stroke_width=2.5, tip_length=0.16, max_tip_length_to_length_ratio=0.5,
              max_stroke_width_to_length_ratio=50)
    fx = Arrow(O + LEFT * demi_x, O + RIGHT * (demi_x + 0.25), **kw)
    fy = Arrow(O + DOWN * demi_y, O + UP * (demi_y + 0.25), **kw)
    lx = MathTex(labx, color=SOFT, font_size=fs).next_to(fx.get_end(), DOWN, buff=0.12).shift(LEFT * 0.1)
    ly = MathTex(laby, color=SOFT, font_size=fs).next_to(fy.get_end(), RIGHT, buff=0.12)
    return VGroup(fx, fy, lx, ly)


def opacite_bord(p, centre, rx, ry, marge=0.9):
    """1 au centre d'un panneau, s'éteint vers ses bords (la série ne s'arrête jamais net)."""
    dx = rx - abs(p[0] - centre[0])
    dy = ry - abs(p[1] - centre[1])
    return max(0.0, min(1.0, min(dx, dy) / marge))


def reseau(centre, ax_, ay_, nx, ny, rx, ry, r=0.05, c=KC, marge=0.9):
    """Points (ℓx, ℓy) de l'espace des k, pas ax_ et ay_, qui s'éteignent vers les bords du panneau.
    Retourne (VGroup de points, liste des couples (ℓx, ℓy))."""
    pts, idx = VGroup(), []
    for i in range(-nx, nx + 1):
        for j in range(-ny, ny + 1):
            p = np.array(centre, dtype=float) + np.array([i * ax_, j * ay_, 0.0])
            op = opacite_bord(p, centre, rx, ry, marge)
            if op <= 0.02:
                continue
            d = Dot(p, radius=r, color=c).set_opacity(op)
            d.op0 = op
            pts.add(d)
            idx.append((i, j))
    return pts, idx


def segment_dans_rect(u, c, O, x0, x1, y0, y1):
    """Segment de la droite {r : u·(r − O) = c} découpé par le rectangle [x0, x1] × [y0, y1] (None si vide)."""
    ux, uy = u
    pts = []
    if abs(uy) > 1e-9:
        for x in (x0, x1):
            y = O[1] + (c - ux * (x - O[0])) / uy
            if y0 - 1e-9 <= y <= y1 + 1e-9:
                pts.append((x, y))
    if abs(ux) > 1e-9:
        for y in (y0, y1):
            x = O[0] + (c - uy * (y - O[1])) / ux
            if x0 - 1e-9 <= x <= x1 + 1e-9:
                pts.append((x, y))
    uniq = []
    for p in pts:
        if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 1e-6 for q in uniq):
            uniq.append(p)
    if len(uniq) < 2:
        return None
    a, b = max(((p, q) for p in uniq for q in uniq), key=lambda pq: (pq[0][0] - pq[1][0]) ** 2 + (pq[0][1] - pq[1][1]) ** 2)
    if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 < 1e-6:
        return None
    return [a[0], a[1], 0], [b[0], b[1], 0]


def fronts(kx, ky, rect, O=None, phi=0.0, c=KC, sw=3.0, creux=True):
    """Fronts d'onde de e^{i(k·(r−O) − φ)} dans un rectangle (x0, x1, y0, y1) :
    crêtes (phase multiple de 2π) en trait plein, creux (phase π) en trait fin estompé."""
    x0, x1, y0, y1 = rect
    O = (x0, y0) if O is None else O
    k = math.hypot(kx, ky)
    g = VGroup()
    if k < 1e-6:
        return g
    u = (kx / k, ky / k)
    coins = [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]
    proj = [u[0] * (p[0] - O[0]) + u[1] * (p[1] - O[1]) for p in coins]
    lam = 2 * PI / k
    m0 = math.floor((min(proj) * k + phi) / (2 * PI)) - 1
    m1 = math.ceil((max(proj) * k + phi) / (2 * PI)) + 1
    for m in range(m0, m1 + 1):
        for demi, est_creux in ((0.0, False), (0.5, True)):
            if est_creux and not creux:
                continue
            cc = ((m + demi) * 2 * PI - phi) / k
            s = segment_dans_rect(u, cc, O, x0, x1, y0, y1)
            if s is None:
                continue
            if est_creux:
                g.add(Line(*s, color=c, stroke_width=sw * 0.45, stroke_opacity=0.35))
            else:
                g.add(Line(*s, color=c, stroke_width=sw))
    return g


def fleche(a, b, c=WHITE, sw=4, tip=0.2):
    return Arrow(a, b, buff=0, color=c, stroke_width=sw, tip_length=tip, max_tip_length_to_length_ratio=0.35,
                 max_stroke_width_to_length_ratio=50)


def fleche_vide(p, c=WHITE):
    """Point d'appui quand une flèche a une longueur nulle."""
    return Dot(p, radius=0.001, color=c).set_opacity(0)


def point_lumineux(c=ABSO, r=0.07, halo=0.5, n=10):
    """Équivalent du GlowDot de 3B1B : point vif + halo de même couleur (valeur courante sur un graphe)."""
    disques = VGroup(*[Circle(radius=halo * (k + 1) / n, stroke_width=0, fill_color=c,
                              fill_opacity=min(0.9, 0.8 / (k + 2) ** 2 * 3)) for k in range(n)])
    return VGroup(disques, Dot(radius=r, color=c))


def accolade(m, s, direction=DOWN, c=WHITE, fs=30):
    b = Brace(m, direction, buff=0.08, color=SOFT)
    t = MathTex(s, color=c, font_size=fs)
    b.put_at_tip(t)
    return VGroup(b, t)


# =====================================================================
class Base:
    TITRE = ""

    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    def demarrer(self):
        self.t = 0.0
        self.sous_titre = None
        self.chip = None
        self.hdr = tx(self.TITRE, 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr)

    def partie(self, s):
        """Pastille grise de partie, à droite de l'en-tête (le jaune reste aux mises en évidence)."""
        t = Text(s, font_size=20, color="#E6E8EB", weight=BOLD)
        r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=t.height + 0.2,
                             stroke_width=0, fill_color="#2A2F38", fill_opacity=1)
        chip = VGroup(r, t.move_to(r))
        dispo = config.frame_width / 2 - 0.45 - (self.hdr.get_right()[0] + 0.3)
        if chip.width > dispo:
            chip.scale_to_fit_width(dispo)
        chip.next_to(self.hdr, RIGHT, buff=0.3)
        if self.chip is None:
            self.p(FadeIn(chip, shift=LEFT * 0.2), rt=0.5)
        else:
            self.p(ReplacementTransform(self.chip, chip), rt=0.5)
        self.chip = chip

    def vider(self, rt=0.8, garder=()):
        proteges = set()
        for g in (self.hdr, self.sous_titre, self.chip, *garder):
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

    def sortir(self, *mobs, rt=0.6):
        fam = set()
        for t in self.mobjects:
            fam.update(id(x) for x in t.get_family())
        anims, vus = [], set()
        for m in mobs:
            ids = set(id(x) for x in m.get_family())
            cibles = [t for t in self.mobjects if id(t) in ids]
            if not cibles and id(m) in fam:
                cibles = [m]
            for c_ in cibles:
                if id(c_) not in vus:
                    vus.add(id(c_))
                    for x in c_.get_family():
                        x.clear_updaters()
                    anims.append(FadeOut(c_))
        if anims:
            self.p(*anims, rt=rt)

    def ligne(self, s, fs):
        return txm(s, fs, WHITE, w=12.6) if "$" in s else tx(s, fs, WHITE, w=12.6)

    def dire(self, s, rt=0.6, lire=None, fs=25):
        """Sous-titre (deux lignes au-delà de 78 caractères). lire : temps laissé pour lire."""
        brut = s.replace("$", "")
        if len(brut) > 78:
            dedans, coupes = False, []
            for k, ch in enumerate(s):
                if ch == "$":
                    dedans = not dedans
                elif ch == " " and not dedans and s[k + 1:k + 2] not in tuple(":;!?»=−") and s[k - 1] not in "«=−":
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

    def encadre(self, m, c=OR, rt=0.6, buff=0.15):
        r = SurroundingRectangle(m, color=c, buff=buff, stroke_width=2.5)
        self.p(Create(r), rt=rt)
        return r

    def entourer(self, m, c=ABSO, rt=0.6, buff=0.12):
        r = SurroundingRectangle(m, color=c, buff=buff, stroke_width=2)
        self.p(Create(r), rt=rt)
        return r

    def designer(self, m, c=ABSO, rt=0.8):
        self.p(Indicate(m, scale_factor=1.1, color=c), rt=rt)

    def grossir(self, m, f=1.25, rt=0.8):
        self.p(m.animate(rate_func=there_and_back).scale(f), rt=rt)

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

    def deduire(self, a, b, rt=1.4):
        self.p(TransformMatchingTex(a, b, path_arc=-20 * DEGREES), rt=rt)

    def retenir_pages(self, pages, suite):
        """Écran « À retenir » sur plusieurs pages : formule colorée à gauche, idée à droite."""
        self.dire("À retenir.", lire=0.6)
        for k, lignes in enumerate(pages):
            n = len(lignes)
            pas = min(1.05, 5.0 / max(n, 1))
            for i, (f, t, c) in enumerate(lignes):
                y = 2.35 - pas * i
                gf = mx(f, c, 34)
                ajuster(gf, 4.8, pas * 0.85)
                gf.move_to([-3.6, y, 0])
                gt = (txm(t, 20, WHITE, w=6.8) if "$" in t else tx(t, 20, WHITE, w=6.8)).move_to([3.0, y, 0]).align_to([-0.7, 0, 0], LEFT)
                self.p(FadeIn(gf, shift=RIGHT * 0.1), FadeIn(gt), rt=0.6)
                self.pause(1.6)
            if k < len(pages) - 1:
                self.pause(2.0)
                self.vider()
        self.dire(suite, lire=2.6)
        self.pause(2.5)
        self.effacer_sous_titre()
        self.pause(3.0)

    def retenir(self, lignes, suite, garder_k=None):
        """Écran « À retenir » : formule colorée à gauche, idée à droite."""
        self.dire("À retenir.", lire=0.6)
        groupes = []
        n = len(lignes)
        pas = min(0.95, 4.8 / max(n, 1))
        for i, (f, t, c) in enumerate(lignes):
            y = 2.3 - pas * i
            gf = mx(f, c, 34)
            ajuster(gf, 4.6, pas * 0.85)
            gf.move_to([-3.6, y, 0])
            gt = (txm(t, 20, WHITE, w=6.6) if "$" in t else tx(t, 20, WHITE, w=6.6)).move_to([3.0, y, 0]).align_to([-0.6, 0, 0], LEFT)
            self.p(FadeIn(gf, shift=RIGHT * 0.1), FadeIn(gt), rt=0.6)
            groupes.append(VGroup(gf, gt))
            self.pause(1.4)
        self.dire(suite, lire=2.6)
        if garder_k is not None:
            self.p(*[g.animate.set_opacity(0.25) for k, g in enumerate(groupes) if k not in garder_k], rt=0.6)
            self.entourer(VGroup(*[groupes[k] for k in garder_k]), buff=0.15)
        self.pause(2.5)
        self.effacer_sous_titre()
        self.pause(3.0)


class Nombre(DecimalNumber):
    """Nombre qui défile, avec une virgule décimale (format français)."""

    def __init__(self, *a, **k):
        k.setdefault("group_with_commas", False)
        super().__init__(*a, **k)

    def _string_to_mob(self, string, mob_class=None, **kw):
        m = super()._string_to_mob("{,}" if string == "." else string, mob_class, **kw)
        m.est_virgule = (string == ".")
        return m

    def _set_submobjects_from_number(self, number):
        super()._set_submobjects_from_number(number)
        for s in self.submobjects:
            if getattr(s, "est_virgule", False):
                s.shift(DOWN * s.height * 0.45)




# =====================================================================
#  Température, pression, potentiel chimique (Diu, chap. II, § III)
# =====================================================================
from itertools import combinations
from math import comb, lgamma, log

GRIS_P = "#8A93A3"      # particule sans énergie (gaz) : la teinte va vers l'orange quand elle en gagne


def ln_comb(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)


def omega(E, V, N):
    return comb(V, N) * comb(E + N - 1, E)


def lisse(a, n=14):
    """Moyenne glissante sur les n images passées (le passé affiché ne bouge jamais)."""
    a = np.asarray(a, dtype=float)
    return np.convolve(np.pad(a, (n - 1, 0), mode="edge"), np.ones(n) / n, "valid")


def carte_donnees(lignes, titre="Données", fs=30):
    dons = VGroup(*lignes).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    cad = SurroundingRectangle(dons, color=SOFT, buff=0.22, corner_radius=0.12, stroke_width=1.5)
    tit = tx(titre, 18, SOFT).next_to(cad, UP, buff=0.08).align_to(cad, LEFT)
    return VGroup(tit, cad, dons)


# ---------- Le petit système : cases, particules, grains ----------
def cases(nx, ny, c, centre, col=KC, sw=2.0, op=0.8):
    """Grille nx × ny de cases de côté c, en un seul tracé."""
    x0, y0 = centre[0] - nx * c / 2, centre[1] - ny * c / 2
    g = VMobject(stroke_color=col, stroke_width=sw, stroke_opacity=op)
    for i in range(nx + 1):
        g.start_new_path(np.array([x0 + i * c, y0, 0]))
        g.add_line_to(np.array([x0 + i * c, y0 + ny * c, 0]))
    for j in range(ny + 1):
        g.start_new_path(np.array([x0, y0 + j * c, 0]))
        g.add_line_to(np.array([x0 + nx * c, y0 + j * c, 0]))
    return g


def jouet(V, pos, q, c, centre, sw=2.0):
    """Une rangée de V cases ; particules (disques blancs) aux places pos, leurs q grains empilés au-dessus d'elles.
    Retourne VGroup(cases, particules, piles de grains)."""
    centre = np.array(centre, dtype=float)
    parts, piles = VGroup(), VGroup()
    rg = max(0.17 * c, 0.03)
    for p, n in zip(pos, q):
        o = centre + RIGHT * c * (p - (V - 1) / 2)
        parts.add(Dot(o, radius=0.34 * c, color=WHITE))
        piles.add(VGroup(*[Dot(o + UP * (c / 2 + rg * 1.25 + 2.2 * rg * m), radius=rg, color=EN) for m in range(n)]))
    return VGroup(cases(V, 1, c, centre, sw=sw), parts, piles)


def partages(E, N):
    """Toutes les façons de répartir E grains entre N particules."""
    if N == 1:
        return [(E,)]
    return [(a,) + r for a in range(E, -1, -1) for r in partages(E - a, N - 1)]


def tous_etats(E, V, N, c, dx, dy, centre):
    """Tableau de tous les états : une colonne par placement, une ligne par partage. Retourne une liste de lignes."""
    P, R = list(combinations(range(V), N)), partages(E, N)
    return [VGroup(*[jouet(V, p, q, c, [centre[0] + dx * (i - (len(P) - 1) / 2), centre[1] - dy * (j - (len(R) - 1) / 2), 0],
                           sw=1.2) for i, p in enumerate(P)]) for j, q in enumerate(R)]


# ---------- Tableau de bord ----------
def cadenas(centre, h=0.34, c=SOFT):
    corps = RoundedRectangle(corner_radius=0.04, width=0.72 * h, height=0.55 * h, stroke_width=0, fill_color=c, fill_opacity=1)
    anse = Arc(radius=0.22 * h, start_angle=0, angle=PI, color=c, stroke_width=3)
    anse.next_to(corps, UP, buff=-0.01)
    return VGroup(corps, anse).move_to(centre)


COUL = {"E": EN, "V": KC, "N": WHITE}


def bord(pousse="", centre=(5.05, 2.62, 0)):
    """Trois boutons E, V, N : celui qu'on pousse porte une flèche, les autres un cadenas."""
    g = VGroup()
    for k, l in enumerate("EVN"):
        actif = l == pousse
        o = np.array(centre, dtype=float) + RIGHT * 1.12 * (k - 1)
        r = RoundedRectangle(corner_radius=0.1, width=1.0, height=0.62, stroke_width=2.5 if actif else 1.5,
                             stroke_color=ABSO if actif else GRILLE, fill_color="#1B1F27", fill_opacity=1).move_to(o)
        t = mx(l, COUL[l], 36).move_to(o + LEFT * 0.22)
        ic = fleche(o + RIGHT * 0.24 + DOWN * 0.19, o + RIGHT * 0.24 + UP * 0.21, ABSO, 5, 0.16) if actif else cadenas(o + RIGHT * 0.24)
        if not pousse:
            ic.set_opacity(0)
        g.add(VGroup(r, t, ic))
    return g


# ---------- Films ----------
def teinte(e, emax):
    return interpolate_color(ManimColor(GRIS_P), ManimColor(EN), float(min(1.0, max(0.0, e / emax))))


class Nuage(VGroup):
    """Gaz précalculé : positions X[image, particule], énergies K ; suit un ValueTracker (numéro d'image)."""

    def __init__(self, X, K, centre, ech, L=4.0, H=2.0, emax=3.0, r=0.06, t=None):
        super().__init__(*[Dot(ORIGIN, radius=r) for _ in range(X.shape[1])])
        self.X, self.K, self.ech, self.emax = X, K, ech, emax
        self.o = np.array(centre, dtype=float) - np.array([L * ech / 2, H * ech / 2, 0])
        self.poser(0.0)
        if t is not None:
            self.add_updater(lambda m: m.poser(t.get_value()))

    def poser(self, f):
        i = int(min(max(f, 0), len(self.X) - 1.001))
        u = min(f - i, 1.0)
        P = (1 - u) * self.X[i] + u * self.X[i + 1]
        for d, p, k in zip(self.submobjects, P, self.K[i]):
            d.move_to(self.o + np.array([p[0] * self.ech, p[1] * self.ech, 0]))
            d.set_fill(teinte(k, self.emax), opacity=1)
        return self


class Damier(VGroup):
    """Particules sur une grille : positions P[image, particule] en cases, grains Q lissés (teinte)."""

    def __init__(self, P, Q, nx, ny, c, centre, qmax=5.0, t=None):
        super().__init__(*[Dot(ORIGIN, radius=0.36 * c) for _ in range(P.shape[1])])
        self.P, self.qmax, self.c = P, qmax, c
        self.Q = np.stack([lisse(Q[:, i], 8) for i in range(Q.shape[1])], axis=1)
        self.o = np.array(centre, dtype=float) + np.array([-(nx - 1) * c / 2, -(ny - 1) * c / 2, 0])
        self.poser(0.0)
        if t is not None:
            self.add_updater(lambda m: m.poser(t.get_value()))

    def poser(self, f):
        i = int(min(max(f, 0), len(self.P) - 1.001))
        u = smooth(min(f - i, 1.0))
        A = (1 - u) * self.P[i] + u * self.P[i + 1]
        for d, p, q in zip(self.submobjects, A, self.Q[i]):
            d.move_to(self.o + np.array([p[0] * self.c, p[1] * self.c, 0]))
            d.set_fill(interpolate_color(WHITE, ManimColor(EN), float(min(1.0, q / self.qmax))), opacity=1)
        return self


def trace_film(ax, Y, t, c, pointille=False, sw=4):
    """Courbe Y[image] tracée jusqu'à l'image courante ; les points passés ne bougent pas."""
    pts = [ax.c2p(i, y) for i, y in enumerate(Y)]

    def dessin():
        n = int(min(max(t.get_value(), 1), len(pts) - 1))
        m = VMobject(stroke_color=c, stroke_width=sw)
        if not pointille:
            return m.set_points_as_corners(pts[:n + 1])
        for a in range(0, n, 12):
            seg = pts[a:min(a + 7, n) + 1]
            if len(seg) > 1:
                m.start_new_path(seg[0])
                for q in seg[1:]:
                    m.add_line_to(q)
        return m
    return always_redraw(dessin)


def barre(x, y0, h, w, f, c):
    """Barre verticale de hauteur h × f(), base en (x, y0)."""
    return always_redraw(lambda: Rectangle(width=w, height=max(0.01, h * f()), stroke_width=0, fill_color=c, fill_opacity=0.9)
                         .move_to([x, y0, 0], aligned_edge=DOWN))


def paroi(x, y0, y1, genre, c=WHITE):
    """Cloison : « chaleur » (fixe, orange), « mobile » (bleue, avec sa double flèche), « poreuse » (trou au milieu)."""
    if genre == "chaleur":
        return VGroup(Line([x, y0, 0], [x, y1, 0], color=EN, stroke_width=9))
    if genre == "mobile":
        ym = (y0 + y1) / 2
        g = VGroup(Line([x, y0, 0], [x, y1, 0], color=KC, stroke_width=9))
        d = (y1 - y0) * 0.14
        for s in (-1, 1):
            g.add(fleche([x + s * 0.08, ym, 0], [x + s * (0.08 + d), ym, 0], KC, 4, 0.14))
        return g
    h = (y1 - y0) * 0.33
    return VGroup(Line([x, y0, 0], [x, y0 + h, 0], color=WHITE, stroke_width=9), Line([x, y1 - h, 0], [x, y1, 0], color=WHITE, stroke_width=9))


def tableau(lignes, fs=24, pad_x=0.28, pad_y=0.2, couleur_grille=SOFT):
    """Petit tableau (boîte à outils) : lignes = liste de listes de chaînes LaTeX. Retourne VGroup(cellules, grille)."""
    cells = [[mx(s, WHITE, fs) for s in ligne] for ligne in lignes]
    ncol = max(len(l) for l in cells)
    colw = [max(cells[i][j].width for i in range(len(cells)) if j < len(cells[i])) + 2 * pad_x for j in range(ncol)]
    rowh = [max(c.height for c in l) + 2 * pad_y for l in cells]
    W, H = sum(colw), sum(rowh)
    grp = VGroup()
    y = H / 2
    for i, l in enumerate(cells):
        x = -W / 2
        for j, c in enumerate(l):
            c.move_to([x + colw[j] / 2, y - rowh[i] / 2, 0])
            grp.add(c)
            x += colw[j]
        y -= rowh[i]
    grille = VGroup(Rectangle(width=W, height=H, stroke_color=couleur_grille, stroke_width=2))
    y = H / 2
    for i in range(len(rowh) - 1):
        y -= rowh[i]
        grille.add(Line([-W / 2, y, 0], [W / 2, y, 0], stroke_color=couleur_grille, stroke_width=1.5))
    x = -W / 2
    for j in range(ncol - 1):
        x += colw[j]
        grille.add(Line([x, H / 2, 0], [x, -H / 2, 0], stroke_color=couleur_grille, stroke_width=1.5))
    return VGroup(grp, grille)


def a_gauche(m, x, y):
    """Place m : bord gauche en x, centre à la hauteur y."""
    return m.move_to([0, y, 0]).align_to([x, 0, 0], LEFT)


# ---------- Les cloisons, concrètement ----------
def voyants(passe, centre=(5.05, 2.62, 0)):
    """E, V, N pour une cloison : double flèche si la grandeur passe d'un côté à l'autre, cadenas si elle est bloquée."""
    g = VGroup()
    for k, l in enumerate("EVN"):
        ok = l in passe
        o = np.array(centre, dtype=float) + RIGHT * 1.12 * (k - 1)
        r = RoundedRectangle(corner_radius=0.1, width=1.0, height=0.62, stroke_width=2.5 if ok else 1.5,
                             stroke_color=ABSO if ok else GRILLE, fill_color="#1B1F27", fill_opacity=1).move_to(o)
        ic = DoubleArrow(o + RIGHT * 0.02, o + RIGHT * 0.45, buff=0, color=ABSO, stroke_width=4, tip_length=0.13,
                         max_tip_length_to_length_ratio=0.5) if ok else cadenas(o + RIGHT * 0.24)
        g.add(VGroup(r, mx(l, COUL[l], 36).move_to(o + LEFT * 0.24), ic))
    return g


class Plaque(VGroup):
    """Film de sim_plaque : ressorts, atomes (d'autant plus orange qu'ils vibrent) et molécules."""

    def __init__(self, film, centre, t, a=0.62, ea=0.7, em=4.5):
        self.U, self.EA, self.X, self.K = film
        self.o, self.ea, self.em = np.array(centre, dtype=float), ea, em
        R = self.U[0]
        self.liens = [(p, q) for p in range(len(R)) for q in range(p + 1, len(R)) if np.linalg.norm(R[p] - R[q]) < 1.1 * a]
        self.ress = VMobject(stroke_color=SOFT, stroke_width=2.5)
        self.at = VGroup(*[Dot(ORIGIN, radius=0.17) for _ in R])
        self.mol = VGroup(*[Dot(ORIGIN, radius=0.11) for _ in self.X[0]])
        super().__init__(self.ress, self.at, self.mol)
        self.poser(0.0)
        self.add_updater(lambda m: m.poser(t.get_value()))

    def poser(self, f):
        i = int(min(max(f, 0), len(self.U) - 1.001))
        s = min(f - i, 1.0)
        U, X = [(1 - s) * A[i] + s * A[i + 1] for A in (self.U, self.X)]
        P = [self.o + np.array([p[0], p[1], 0]) for p in U]
        self.ress.clear_points()
        for p, q in self.liens:
            self.ress.start_new_path(P[p])
            self.ress.add_line_to(P[q])
        for d, p, e in zip(self.at, P, self.EA[i]):
            d.move_to(p).set_fill(interpolate_color(ManimColor("#5B6472"), ManimColor(EN), float(min(1, (e / self.ea) ** 0.5))), opacity=1)
        for d, p, e in zip(self.mol, X, self.K[i]):
            d.move_to(self.o + np.array([p[0], p[1], 0])).set_fill(interpolate_color(WHITE, ManimColor(EN), float(min(1, (e / self.em) ** 0.5))), opacity=1)
        return self


# =====================================================================
#  Simulations (précalculées, rejouées par un ValueTracker)
# =====================================================================
def gaz(mode, seed, n1, n2, v1=1.0, v2=1.0, L=4.0, H=2.0, nfr=300, sous=6, dt=0.012, xp0=2.0, M=30.0, xp1=3.0, trou=0.34, attente=0):
    """Gaz de points dans une boîte L × H, avec une cloison en x = xp0. Modes :
    'chaleur' (cloison fixe, échanges d'énergie entre voisins de cloison), 'mobile' (cloison de masse M, même température),
    'poreuse' (trou dans la cloison), 'vide' (détente : la cloison disparaît à l'image « attente »), 'piston' (paroi droite qui recule lentement de xp0 à xp1).
    Retourne X (nfr, n, 2), K (nfr, n) énergies, W (nfr) position de la cloison."""
    r = np.random.default_rng(seed)
    n = n1 + n2
    x = np.empty((n, 2))
    gauche = np.arange(n) < n1
    x[:, 0] = np.where(gauche, r.uniform(0.05, xp0 - 0.05, n), r.uniform(xp0 + 0.05, max(L, xp0 + 0.2) - 0.05, n))
    x[:, 1] = r.uniform(0.05, H - 0.05, n)
    v = r.normal(size=(n, 2))
    for g, vv in ((gauche, v1), (~gauche, v2)):
        if g.any():
            v[g] -= v[g].mean(axis=0) if g.sum() > 1 else 0
            v[g] *= vv * math.sqrt(2 * g.sum() / (v[g] ** 2).sum())
    w, vw = xp0, 0.0
    X, K, W = [], [], []
    for f in range(nfr):
        X.append(x.copy())
        K.append(0.5 * (v ** 2).sum(axis=1))
        W.append(w)
        for _ in range(sous):
            xa = x[:, 0].copy()
            x += v * dt
            if mode == "piston":
                vw = (xp1 - xp0) / (nfr * sous * dt)
                w += vw * dt
            elif mode == "mobile":
                w += vw * dt
            b = x[:, 1] < 0
            x[b, 1] *= -1
            v[b, 1] *= -1
            b = x[:, 1] > H
            x[b, 1] = 2 * H - x[b, 1]
            v[b, 1] *= -1
            b = x[:, 0] < 0
            x[b, 0] *= -1
            v[b, 0] *= -1
            droite = w if mode == "piston" or (mode == "vide" and f < attente) else L
            b = x[:, 0] > droite
            x[b, 0] = 2 * droite - x[b, 0]
            v[b, 0] = 2 * (vw if mode == "piston" else 0.0) - v[b, 0]
            if mode in ("chaleur", "mobile", "poreuse"):
                for i in np.nonzero(np.where(gauche, x[:, 0] > w, x[:, 0] < w))[0]:
                    if mode == "poreuse":
                        if abs(x[i, 1] - H / 2) < trou * H / 2:
                            gauche[i] = not gauche[i]
                            continue
                    if mode == "mobile":
                        u = v[i, 0]
                        v[i, 0] = ((1 - M) * u + 2 * M * vw) / (1 + M)
                        vw = ((M - 1) * vw + 2 * u) / (1 + M)
                    else:
                        v[i, 0] *= -1
                    x[i, 0] = 2 * w - x[i, 0]
                    if (x[i, 0] > w) == gauche[i]:
                        x[i, 0] = w - 0.01 if gauche[i] else w + 0.01
            if mode == "mobile":
                vw *= 0.97
                b = r.random(n) < 0.02            # thermostat : tout reste à la même température
                v[b] = r.normal(size=(b.sum(), 2)) * v1
            if mode in ("chaleur", "piston"):     # chocs entre voisins : redistribuent énergie et direction
                for _ in range(2 if mode == "chaleur" else 9):
                    i, j = r.integers(n, size=2)
                    if i == j or (mode == "chaleur" and gauche[i] != gauche[j] and r.random() > 0.55):
                        continue
                    e = 0.5 * ((v[i] ** 2).sum() + (v[j] ** 2).sum())
                    q = r.random()
                    for m, em in ((i, e * q), (j, e * (1 - q))):
                        a = r.uniform(0, TAU)
                        v[m] = math.sqrt(2 * em) * np.array([math.cos(a), math.sin(a)])
    return np.array(X), np.array(K), np.array(W)


def sim_grains(seed, n1, n2, e1, e2, nfr, par_image):
    """Grains d'énergie échangés entre n1 + n2 particules immobiles : tous les partages sont équiprobables."""
    r = np.random.default_rng(seed)
    q = np.zeros(n1 + n2, int)
    for _ in range(e1):
        q[r.integers(n1)] += 1
    for _ in range(e2):
        q[n1 + r.integers(n2)] += 1
    F = []
    for f in range(nfr):
        F.append(q.copy())
        for _ in range(par_image):
            i, j = r.integers(n1 + n2, size=2)
            if q[i] > 0:
                q[i] -= 1
                q[j] += 1
    return np.array(F)


def sim_cases(seed, mode, n1, n2, nx, ny, mur, nfr, par_image, gain=0, grains=2, mur_essais=1):
    """Particules sur une grille nx × ny (une par case au plus), cloison après la colonne « mur ».
    'mur' : la cloison avance d'une colonne si la colonne d'en face est vide. 'poreuse' : les particules traversent ;
    une particule qui passe à droite gagne « gain » grains (sites attractifs), et doit les rendre pour repartir.
    Tous les mouvements sont réversibles et équiprobables : la simulation visite tous les états de même énergie."""
    r = np.random.default_rng(seed)
    n = n1 + n2
    occ = -np.ones((nx, ny), int)
    pos = np.empty((n, 2), int)
    for i in range(n):
        while True:
            a = r.integers(0, mur) if i < n1 else r.integers(mur, nx)
            b = r.integers(ny)
            if occ[a, b] < 0:
                break
        occ[a, b] = i
        pos[i] = a, b
    q = np.zeros(n, int)
    for _ in range(grains * n):
        q[r.integers(n)] += 1
    P, Q, W = [], [], []
    for f in range(nfr):
        P.append(pos.copy())
        Q.append(q.copy())
        W.append(mur)
        for _ in range(par_image):
            i = r.integers(n)
            a, b = pos[i] + np.array([(1, 0), (-1, 0), (0, 1), (0, -1)][r.integers(4)])
            if 0 <= a < nx and 0 <= b < ny and occ[a, b] < 0:
                sens = int(a >= mur) - int(pos[i, 0] >= mur)
                if (sens == 0 or mode == "poreuse") and q[i] + sens * gain >= 0:
                    q[i] += sens * gain
                    occ[tuple(pos[i])] = -1
                    occ[a, b] = i
                    pos[i] = a, b
            i, j = r.integers(n, size=2)
            if q[i] > 0:
                q[i] -= 1
                q[j] += 1
        if mode == "mur":
            for _ in range(mur_essais):
                if r.random() < 0.5:
                    if mur < nx - 1 and (occ[mur] < 0).all():
                        mur += 1
                elif mur > 1 and (occ[mur - 1] < 0).all():
                    mur -= 1
    return np.array(P), np.array(Q), np.array(W)


def sim_plaque(gauche, droite, nfr, sous=40, dt=0.004, nx=5, ny=7, a=0.62, k=60.0, ks=8.0, ma=2.0, xg=-5.6, xd=5.6, yh=2.0):
    """Plaque solide vue de près : nx × ny atomes retenus par des ressorts (voisins : k, place fixe : ks), entre deux gaz.
    gauche, droite : listes (x, y, vx, vy) de molécules de masse 1, repoussées par les atomes à courte distance.
    Retourne positions des atomes, leurs énergies, positions des molécules, leurs énergies cinétiques."""
    R0 = np.array([[(i - (nx - 1) / 2) * a, (j - (ny - 1) / 2) * a] for i in range(nx) for j in range(ny)])
    voisins = [(p, q) for p in range(len(R0)) for q in range(p + 1, len(R0)) if abs(np.linalg.norm(R0[p] - R0[q]) - a) < 1e-6]
    I, J = np.array([v[0] for v in voisins]), np.array([v[1] for v in voisins])
    M = np.array(list(gauche) + list(droite), dtype=float)
    x, v = M[:, :2].copy(), M[:, 2:].copy()
    u, w = np.zeros_like(R0), np.zeros_like(R0)
    A, l = 400.0, 0.07

    def forces():
        fu = -ks * u
        d = u[J] - u[I]
        np.add.at(fu, I, k * d)
        np.add.at(fu, J, -k * d)
        D = x[:, None, :] - (R0 + u)[None, :, :]
        r = np.sqrt((D ** 2).sum(axis=2))
        F = (A * np.exp(-r / l) / (l * r))[:, :, None] * D
        return fu - F.sum(axis=0), F.sum(axis=1)
    fu, fx = forces()
    U, EA, X, K = [], [], [], []
    for f in range(nfr):
        e = 0.5 * ma * (w ** 2).sum(axis=1) + 0.5 * ks * (u ** 2).sum(axis=1)
        d = 0.25 * k * ((u[J] - u[I]) ** 2).sum(axis=1)
        np.add.at(e, I, d)
        np.add.at(e, J, d)
        U.append(R0 + u)
        EA.append(e)
        X.append(x.copy())
        K.append(0.5 * (v ** 2).sum(axis=1))
        for _ in range(sous):
            w += 0.5 * dt * fu / ma
            v += 0.5 * dt * fx
            u += dt * w
            x += dt * v
            fu, fx = forces()
            w += 0.5 * dt * fu / ma
            v += 0.5 * dt * fx
            for c, lo, hi in ((0, xg, xd), (1, -yh, yh)):
                b = x[:, c] < lo
                x[b, c], v[b, c] = 2 * lo - x[b, c], -v[b, c]
                b = x[:, c] > hi
                x[b, c], v[b, c] = 2 * hi - x[b, c], -v[b, c]
    return np.array(U), np.array(EA), np.array(X), np.array(K)


def gaz_plaque(seed, n, vg, vd):
    """Conditions initiales : n molécules rapides à gauche, n lentes à droite."""
    r = np.random.default_rng(seed)
    G, D = [], []
    for L, s, v0 in ((G, -1, vg), (D, 1, vd)):
        for i in range(n):
            t = r.uniform(0, 2 * np.pi)
            L.append((s * r.uniform(2.0, 5.4), -1.8 + 3.6 * (i + 0.5) / n, v0 * np.cos(t), v0 * np.sin(t)))
    return G, D


class TroisPentes(Base, Scene):
    TITRE = "Prépa · Physique statistique · T, P et μ"

    def construct(self):
        self.demarrer()
        # 1. L'énigme
        self.boite_isolee()
        self.zoom_plaque()
        self.echange_energie()
        self.piston_cuivre()
        self.echange_volume()
        self.zoom_poreux()
        self.echange_particules()
        self.question()
        # 2. Une seule fonction
        self.petit_systeme()
        self.realisation()
        self.trente_etats()
        self.formule_omega()
        self.entropie()
        self.boutons()
        # 3. Température
        self.compte_T()
        self.gains_T()
        self.pente_T()
        self.bilan_T()
        self.simulation_T()
        self.calcul_kT()
        self.epreuve_T()
        # 4. Pression
        self.geste_P()
        self.compte_P()
        self.pente_P()
        self.gaz_parfait()
        self.calcul_P()
        self.bilan_P()
        self.simulation_P()
        self.piston()
        self.ligne_30()
        # 5. Potentiel chimique
        self.compte_mu()
        self.pente_mu()
        self.sens_mu()
        self.bilan_mu()
        self.simulation_mu()
        self.calcul_mu()
        self.signe_mu()
        self.sites()
        # 6. Les trois ensemble
        self.surface()
        self.differentielle()
        self.tableau_final()
        self.idees_fausses()
        self.retour()
        self.a_retenir()

    # ---------------- outils propres à la vidéo ----------------
    def film(self, t, a, b, rt):
        """Rejoue les images a à b d'un film précalculé, à vitesse constante."""
        t.set_value(a)
        self.p(t.animate.set_value(b), rt=rt, rate_func=linear)

    def suite(self, lignes, textes, rt=1.0):
        for l, (s, d) in zip(lignes, textes):
            self.p(Write(l), rt=rt)
            self.dire(s, lire=d)

    def calcul(self, dons, E, AN, vols, R, texte_E, texte_R, fs_page=4.6):
        """Rédaction d'un calcul : carte « Données », expression littérale encadrée, application numérique
        (les valeurs volent depuis la carte), résultat. vols : couples (donnée, rang du morceau dans AN)."""
        carte = carte_donnees(dons)
        carte.to_edge(LEFT, buff=0.6).set_y(0.9)
        self.p(FadeIn(carte), rt=0.8)
        page = VGroup(E, AN, R).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        xg = carte.get_right()[0] + 0.5
        ajuster(page, 6.6 - xg, fs_page)
        page.move_to([0, 0, 0]).align_to([xg, 0, 0], LEFT).align_to([0, 2.45, 0], UP)
        R[1].set_color(RES)
        lab_e = tx("Expression littérale", 16, OR).next_to(E, UP, buff=0.22).align_to(E, LEFT)
        lab_a = tx("Application numérique", 16, SOFT).next_to(AN, UP, buff=0.2).align_to(AN, LEFT)
        self.p(FadeIn(lab_e), Write(E), rt=1.0)
        self.encadre(E)
        self.dire(texte_E, lire=2.6)
        cibles = [k for _, k in vols]
        self.p(FadeIn(lab_a), *[Write(AN[i]) for i in range(len(AN)) if i not in cibles], rt=1.0)
        for src, k in vols:
            self.p(TransformFromCopy(src, AN[k], path_arc=-60 * DEGREES), rt=0.8)
        self.p(Write(R), rt=0.9)
        self.briller(R[1])
        self.dire(texte_R, lire=3.0)

    def enceinte(self, centre, ech, L=4.0, H=2.0):
        return Rectangle(width=L * ech, height=H * ech, stroke_color=SOFT, stroke_width=4).move_to(centre)

    def pente_en_image(self, f, xr, yr, nums, lab, nom, coul, x0, dx0, dx1, textes, definition, texte_def, unite,
                       plage=None, yn=(5, 10, 15, 20)):
        """Un pas énorme, puis de plus en plus petit : les deux accroissements sont nommés sur le dessin, leur rapport
        s'affiche, et la corde devient la tangente. Retourne (axes, tracker de x, groupe de la tangente)."""
        R = repere(xr, yr, 6.2, 3.9, [-3.0, 0.35, 0], lab, r"S/k", xnums=nums, ynums=yn, xticks=nums, yticks=yn)
        ax = R[0]
        a0, a1 = plage or xr[:2]
        courbe = ax.plot(f, x_range=[a0, a1, (a1 - a0) / 60], color=NB, stroke_width=4)
        self.p(FadeIn(R), rt=0.7)
        self.p(Create(courbe), rt=1.4)
        self.dire(textes[0], lire=3.0)
        x, d = ValueTracker(x0), ValueTracker(dx0)
        nx, ns = mx("d" + nom, coul, 34), mx("dS", NB, 34)

        def corde():
            a, h = x.get_value(), d.get_value()
            A, B = ax.c2p(a, f(a)), ax.c2p(a + h, f(a + h))
            C = np.array([B[0], A[1], 0])
            u = (B - A) / np.linalg.norm(B - A)
            k = max(0.55, min(1.0, h / dx0 * 1.3))
            lx = nx.copy().scale(k).next_to((A + C) / 2, DOWN, buff=0.1)
            ls = ns.copy().scale(k).next_to((B + C) / 2, RIGHT, buff=0.1)
            op = min(1.0, max(0.0, (h - dx1) / (0.12 * dx0)))
            contour(lx).set_opacity(op)
            contour(ls).set_opacity(op)
            return VGroup(Line(A - u * 0.9, B + u * 0.9, color=ABSO, stroke_width=3),
                          Line(A, C, color=coul, stroke_width=6), Line(C, B, color=NB, stroke_width=6),
                          Dot(A, radius=0.06), Dot(B, radius=0.06), lx, ls)
        g = always_redraw(corde)
        self.p(FadeIn(g), rt=0.7)
        self.dire(textes[1], lire=3.4)
        rap = mx(r"\frac{1}{k}\,\frac{dS}{d%s} =" % nom, WHITE, 40)
        val = Nombre(0, num_decimal_places=3, font_size=42, color=ABSO)
        val.add_updater(lambda m: m.set_value((f(x.get_value() + d.get_value()) - f(x.get_value())) / d.get_value())
                        .next_to(rap, RIGHT, buff=0.2))
        rap.move_to([3.2, 1.6, 0])
        val.update()
        self.p(FadeIn(rap), FadeIn(val), rt=0.6)
        self.p(d.animate.set_value(dx1), rt=5.0)
        self.dire(textes[2], lire=3.4)
        DEF = mx(definition, WHITE, 46).move_to([3.9, 0.15, 0])
        self.p(Write(DEF), rt=1.2)
        cadre = self.encadre(DEF)
        self.dire(texte_def, lire=4.6)
        U = txm(unite, 22, SOFT, w=5.4).move_to([3.9, -1.1, 0])
        self.p(FadeIn(U), rt=0.6)
        return ax, x, d

    def bilan(self, quoi, coul, sens, lig, textes, grand, petit):
        """Deux corps en contact : qui gagne, qui perd ? sens = 1 : passe de 1 vers 2 ; −1 : de 2 vers 1.
        grand, petit : (indice du corps, texte LaTeX) des variations d'entropie."""
        xs = {1: -5.0, 2: -1.9}
        b1, b2 = [VGroup(RoundedRectangle(corner_radius=0.12, width=2.0, height=1.2, stroke_color=SOFT, stroke_width=3).move_to([xs[i], 1.75, 0]),
                         mx(str(i), WHITE, 44).move_to([xs[i], 1.75, 0])) for i in (1, 2)]
        a, b = (-4.2, -2.7) if sens == 1 else (-2.7, -4.2)
        fl = fleche([a, 1.75, 0], [b, 1.75, 0], coul, 9, 0.28)
        nq = mx(quoi, coul, 36).next_to(fl, UP, buff=0.12)
        self.p(FadeIn(b1), FadeIn(b2), rt=0.6)
        self.p(GrowArrow(fl), FadeIn(nq), rt=0.8)
        self.dire(textes[0], lire=3.6)
        base = Line([-6.1, -0.95, 0], [-0.8, -0.95, 0], color=GRILLE, stroke_width=2)
        ig, tg = grand
        ip, tp = petit
        fg = fleche([xs[ig], -0.95, 0], [xs[ig], 0.65, 0], NB, 10, 0.3)
        fp = fleche([xs[ip], -0.95, 0], [xs[ip], -1.6, 0], NB, 10, 0.24)
        lg = mx(tg, NB, 32).next_to(fg, RIGHT, buff=0.15)
        lp = mx(tp, NB, 32).next_to(fp, RIGHT, buff=0.15)
        L = VGroup(*[mx(s, WHITE, 38) for s in lig]).arrange(DOWN, buff=0.75)
        ajuster(L, 5.6).move_to([3.65, 0.5, 0])
        self.p(FadeIn(base), GrowArrow(fg), FadeIn(lg), rt=0.8)
        self.p(GrowArrow(fp), FadeIn(lp), rt=0.8)
        self.dire(textes[1], lire=4.0)
        for l, s in zip(L, textes[2:]):
            self.p(Write(l), rt=1.0)
            if l is L[len(L) - 1]:
                self.encadre(l)
            self.dire(s, lire=4.0)

    # =================================================================
    #  1. Trois échanges
    # =================================================================
    def boite_isolee(self):
        self.partie("1 · Trois échanges")
        cad = self.enceinte([0, 0.75, 0], 1.75)
        ext = SurroundingRectangle(cad, color=SOFT, buff=0.14, stroke_width=2)
        self.p(Create(cad), FadeIn(ext), rt=0.9)
        self.dire("Une boîte isolée : rien n'y entre, rien n'en sort. L'idéal d'une bouteille thermos, avec du vide entre deux parois rigides.", lire=3.4)
        cl = Line([0, -1.0, 0], [0, 2.5, 0], color=WHITE, stroke_width=9)
        self.p(Create(cl), rt=0.7)
        self.dire("Une cloison la coupe en deux. Selon sa nature, elle laisse passer l'énergie E, le volume V ou des particules.", lire=3.0)
        self.p(cl.animate.set_color(EN), rt=0.5)
        self.dire("Première cloison : fixe et étanche, elle ne laisse passer que l'énergie. Comment est-ce possible ?", lire=2.8)
        self.vider()

    def echange_energie(self):
        o, e = [0, 0.75, 0], 1.75
        X, K, W = gaz("chaleur", 36, 30, 30, 1.6, 0.6)
        t = ValueTracker(0)
        cad, cl = self.enceinte(o, e), paroi(0, 0.75 - e, 0.75 + e, "chaleur")
        nu = Nuage(X, K, o, e, t=t)
        self.p(FadeIn(cad), rt=0.5)
        g, d = lisse(K[:, :30].mean(axis=1), 30), lisse(K[:, 30:].mean(axis=1), 30)
        f = lambda Y: Y[int(min(t.get_value(), len(Y) - 1))]
        b1, b2 = barre(-4.6, -1.0, 1.15, 0.5, lambda: f(g), EN), barre(4.6, -1.0, 1.15, 0.5, lambda: f(d), EN)
        n1, n2 = [tx("énergie\nmoyenne", 18, SOFT).move_to([s * 5.65, -0.6, 0]) for s in (-1, 1)]
        self.p(FadeIn(cl), FadeIn(nu), FadeIn(b1), FadeIn(b2), FadeIn(n1), FadeIn(n2), rt=0.8)
        self.dire("Revenons à la boîte entière. La plaque de cuivre est la barre orange. Plus une particule est orange, plus elle est rapide.", lire=3.2)
        self.film(t, 0, 299, 14)
        self.dire("À gauche les particules ont ralenti, à droite elles ont accéléré, puis en moyenne plus rien n'a changé.", lire=3.0)
        self.dire("Aucune particule n'a pourtant reçu la consigne d'aller vers l'égalité. Qu'est-ce qui a choisi ce sens ?", lire=3.0)
        self.vider()

    def echange_volume(self):
        o, e = [0, 0.75, 0], 1.75
        X, K, W = gaz("mobile", 14, 45, 15, 1.0, 1.0, M=20)
        t = ValueTracker(0)
        nu = Nuage(X, 0 * K, o, e, t=t)
        x_cl = lambda: (np.interp(t.get_value(), np.arange(len(W)), W) - 2) * e
        cl = always_redraw(lambda: paroi(x_cl(), 0.75 - e, 0.75 + e, "mobile"))
        cad = self.enceinte(o, e)
        self.p(FadeIn(cad), FadeIn(cl), FadeIn(nu), rt=0.8)
        self.dire("Même boîte, avec le disque mobile en bleu. La température est la même des deux côtés, mais il y a 45 particules contre 15.", lire=3.4)
        self.film(t, 0, 299, 13)
        self.dire("La cloison avance, puis tremble autour des trois quarts de la boîte : le côté gauche a gagné du volume.", lire=3.2)
        self.vider()

    def echange_particules(self):
        o, e = [0, 0.75, 0], 1.75
        X, K, W = gaz("poreuse", 1, 50, 10, 1.2, 1.2)
        n = (X[:, :, 0] < 2).sum(axis=1)
        t = ValueTracker(0)
        nu = Nuage(X, 0 * K, o, e, t=t)
        cl = paroi(0, 0.75 - e, 0.75 + e, "poreuse")
        self.p(FadeIn(self.enceinte(o, e)), rt=0.4)
        val = lambda s: (lambda: int(n[int(min(t.get_value(), 299))]) if s < 0 else 60 - int(n[int(min(t.get_value(), 299))]))
        I = []
        for s in (-1, 1):
            m = Integer(0, font_size=48).move_to([s * 4.6, 0.75, 0])
            v = val(s)
            m.set_value(v())
            m.add_updater(lambda q, v=v, s=s: q.set_value(v()).move_to([s * 4.6, 0.75, 0]))
            I.append(m)
        self.p(FadeIn(cl), FadeIn(nu), *[FadeIn(m) for m in I], rt=0.8)
        self.dire("Même boîte, avec la plaque percée. La température est la même des deux côtés, et il y a 50 particules contre 10.", lire=3.0)
        self.film(t, 0, 299, 13)
        self.dire("Elles se répartissent peu à peu, puis les passages se compensent : autant dans un sens que dans l'autre.", lire=3.0)
        self.vider()

    def vignettes(self, y=0.9):
        V = VGroup()
        for k, (genre, q, c) in enumerate([("chaleur", "E", EN), ("mobile", "V", KC), ("poreuse", "N", WHITE)]):
            x = -4.4 + 4.4 * k
            r = Rectangle(width=3.0, height=1.5, stroke_color=SOFT, stroke_width=3).move_to([x, y, 0])
            pts = VGroup()
            rg = np.random.default_rng(k + 3)
            for i in range(24):
                gche = i < (12 if k == 0 else 17)
                p = [x + (-1 if gche else 1) * rg.uniform(0.2, 1.38), y + rg.uniform(-0.62, 0.62), 0]
                pts.add(Dot(p, radius=0.045, color=(EN if gche else GRIS_P) if k == 0 else GRIS_P))
            V.add(VGroup(r, pts, paroi(x, y - 0.75, y + 0.75, genre), mx(q, c, 44).next_to(r, UP, buff=0.18)))
        return V

    def question(self):
        V = self.vignettes()
        mots = ["température", "pression", "?"]
        for k, s in enumerate([
                "Quand l'énergie s'échange, on a un mot courant pour ce qui s'égalise : la température.",
                "Quand le volume s'échange, on en a un aussi : la pression.",
                "Quand les particules s'échangent, le langage courant n'a pas de mot. Les physiciens disent : potentiel chimique, μ."]):
            m = tx(mots[k], 28, WHITE).next_to(V[k][0], DOWN, buff=0.3)
            self.p(FadeIn(V[k]), rt=0.6)
            self.p(FadeIn(m), rt=0.5)
            self.dire(s, lire=2.8)
            if k == 2:
                self.p(ReplacementTransform(m, mx(r"\mu", WHITE, 48).move_to(m)), rt=0.6)
        self.dire("Trois expériences, une seule question : qu'est-ce qui décide du sens de l'échange, et du moment où il s'arrête ?", lire=3.2)
        self.dire("La réponse sera trois fois la même. Il suffit de compter des états.", lire=2.8)
        self.vider()

    # =================================================================
    #  2. Une seule fonction
    # =================================================================
    def petit_systeme(self):
        self.partie("2 · Une seule fonction : S(E, V, N)")
        J = jouet(5, (0, 2), (2, 0), 1.2, [0, 0.6, 0], sw=3)
        self.p(Create(J[0]), rt=0.9)
        self.dire("Prenons un système assez petit pour tout compter à la main. Son volume : V = 5 cases.", lire=2.6)
        self.p(*[FadeIn(q, scale=0.5) for q in J[1]], rt=0.7)
        self.dire("Dedans, N = 2 particules identiques, une par case au plus : échanger les deux ne change rien.", lire=3.0)
        self.p(FadeIn(J[2][0], shift=DOWN * 0.3), rt=0.7)
        self.dire(r"L'énergie se donne par grains, tous égaux à $\varepsilon$. Ici E = 2 grains, empilés au-dessus de leur propriétaire.", lire=3.2)
        self.dire("Une particule sans grain est au repos : elle est là, elle occupe sa case, mais n'apporte aucune énergie.", lire=3.2)
        J2 = jouet(5, (1, 4), (1, 1), 1.2, [0, 0.6, 0], sw=3)
        self.p(Transform(J[1], J2[1]), ReplacementTransform(J[2][0], VGroup(J2[2][0], J2[2][1])), rt=1.4)
        self.dire("Un état microscopique, c'est la donnée complète : où sont les particules, et qui possède quels grains.", lire=3.2)
        self.vider()

    def trente_etats(self):
        L = tous_etats(2, 5, 2, 0.2, 1.14, 0.95, [-0.35, 0.65, 0])
        tit = mx(r"E = 2,\quad V = 5,\quad N = 2", WHITE, 34).move_to([-4.3, -1.45, 0])
        self.p(FadeIn(tit), rt=0.5)
        self.p(LaggedStart(*[FadeIn(m, scale=0.7) for m in L[0]], lag_ratio=0.12), rt=2.0)
        b1 = accolade(VGroup(*L[0]), r"10\ \text{placements}", UP, KC, 32)
        self.p(FadeIn(b1), rt=0.5)
        self.dire("Placer 2 particules dans 5 cases : 10 façons. Ici, la particule de gauche a les deux grains.", lire=2.8)
        self.p(LaggedStart(*[FadeIn(m, scale=0.7) for l in L[1:] for m in l], lag_ratio=0.05), rt=2.0)
        b2 = accolade(VGroup(*[l[-1] for l in L]), r"3", RIGHT, EN, 36)
        self.p(FadeIn(b2), rt=0.5)
        self.dire("Et 3 façons de partager les grains : 2 et 0, 1 et 1, 0 et 2. Une ligne par partage.", lire=2.8)
        r = MathTex(r"\Omega = ", r"10", r"\times", r"3", r"= 30", font_size=46).move_to([0, -1.45, 0])
        r[1].set_color(KC)
        r[3].set_color(EN)
        r[0].set_color(NB)
        self.p(Write(r), rt=0.9)
        self.dire(r"En tout 30 états. Ce nombre d'états accessibles se note Ω.", lire=2.6)
        self.dire("Postulat fondamental : si le système est isolé et à l'équilibre, ces 30 états sont équiprobables, 1 chance sur 30 chacun.", lire=3.6)
        self.vider()

    def formule_omega(self):
        self.dire("Pour des systèmes plus gros, on ne dessinera plus. Il faut une formule pour chaque facteur.", lire=2.6)
        f1 = mx(r"\binom{V}{N}", KC, 46).move_to([-5.2, 1.9, 0])
        t1 = txm(r"placements : choisir $N$ cases parmi $V$", 24, w=6.2)
        t1.move_to([0, 1.9, 0]).align_to([-4.2, 0, 0], LEFT)
        e1 = mx(r"\binom{5}{2} = 10", KC, 38).move_to([4.9, 1.9, 0])
        self.p(FadeIn(f1), FadeIn(t1), FadeIn(e1), rt=0.8)
        self.dire(r"Les placements : on choisit quelles cases, parmi les V, seront occupées. C'est le coefficient binomial.", lire=3.0)
        # grains et séparateurs
        x0 = -4.6
        S = VGroup()
        for i, mot in enumerate(["oo|", "o|o", "|oo"]):
            g = VGroup()
            for j, ch in enumerate(mot):
                p = [x0 + 3.5 * i + 0.55 * j, 0.35, 0]
                g.add(Dot(p, radius=0.13, color=EN) if ch == "o" else Line([p[0], 0.05, 0], [p[0], 0.65, 0], color=WHITE, stroke_width=5))
            S.add(g)
        lab = VGroup(*[mx(s, SOFT, 30).next_to(S[i], DOWN, buff=0.25) for i, s in enumerate([r"2\ \text{et}\ 0", r"1\ \text{et}\ 1", r"0\ \text{et}\ 2"])])
        self.p(FadeIn(S[0]), FadeIn(lab[0]), rt=0.8)
        self.dire("Les partages : on aligne les grains et on glisse une barre entre les particules. À gauche de la barre, les grains de l'une.", lire=3.4)
        self.p(FadeIn(S[1]), FadeIn(lab[1]), FadeIn(S[2]), FadeIn(lab[2]), rt=0.8)
        self.dire("Avec N particules il faut N − 1 barres. Un partage, c'est choisir quels sont les grains parmi les E + N − 1 symboles.", lire=3.6)
        f2 = mx(r"\binom{E+N-1}{E}", EN, 46).move_to([-5.2, -1.35, 0])
        t2 = tx("partages des grains entre les particules", 24, WHITE, w=6.2)
        t2.move_to([0, -1.35, 0]).align_to([-3.6, 0, 0], LEFT)
        e2 = mx(r"\binom{3}{2} = 3", EN, 38).move_to([4.9, -1.35, 0])
        self.p(FadeIn(f2), FadeIn(t2), FadeIn(e2), rt=0.8)
        self.pause(1.5)
        self.sortir(S, lab, t1, t2, e1, e2)
        F = MathTex(r"\Omega(E,V,N) = ", r"\binom{V}{N}", r"\binom{E+N-1}{E}", font_size=52).move_to([0, 0.6, 0])
        F[0].set_color(NB)
        F[1].set_color(KC)
        F[2].set_color(EN)
        self.p(ReplacementTransform(f1, F[1]), ReplacementTransform(f2, F[2]), FadeIn(F[0]), rt=1.2)
        self.encadre(F)
        self.dire("Chaque placement se combine avec chaque partage : les deux nombres se multiplient.", lire=2.8)
        self.vider()

    def entropie(self):
        A = jouet(5, (0, 3), (1, 1), 0.62, [-3.7, 1.7, 0], sw=2.5)
        B = jouet(5, (1, 2), (2, 0), 0.62, [3.7, 1.7, 0], sw=2.5)
        nA, nB = mx(r"30\ \text{états}", NB, 36).next_to(A, DOWN, buff=0.25), mx(r"30\ \text{états}", NB, 36).next_to(B, DOWN, buff=0.25)
        self.p(FadeIn(A), FadeIn(B), FadeIn(nA), FadeIn(nB), rt=0.8)
        m = mx(r"30 \times 30 = 900\ \text{états}", NB, 42).move_to([0, 0.1, 0])
        self.p(Write(m), rt=0.8)
        self.dire("Deux systèmes ensemble : à chaque état de l'un correspondent 30 états de l'autre. Les nombres d'états se multiplient.", lire=3.4)
        F = MathTex(r"S = k\ln\Omega", font_size=54, color=NB).move_to([-3.6, -1.35, 0])
        G = MathTex(r"\ln(30\times 30) = \ln 30 + \ln 30", font_size=38).move_to([2.6, -1.35, 0])
        self.p(Write(F), rt=0.8)
        self.encadre(F)
        self.dire("L'entropie prend le logarithme pour transformer ce produit en somme : les entropies de deux systèmes s'ajoutent.", lire=3.0)
        self.p(FadeIn(G), rt=0.7)
        self.dire(r"La constante de Boltzmann $k = 1{,}38\times10^{-23}\ \mathrm{J/K}$ fixe seulement l'unité. Sans elle, S serait un simple nombre.", lire=3.8)
        self.dire("Et si on libère un échange, la situation la plus probable est celle qui a le plus d'états : l'entropie totale augmente.", lire=3.8)
        self.vider()

    def boutons(self):
        g = VGroup(*[bord(l, (0, 1.7 - 1.35 * i, 0)).scale(1.15).move_to([-4.4, 1.7 - 1.35 * i, 0]) for i, l in enumerate("EVN")])
        J = jouet(5, (1, 3), (1, 1), 0.7, [3.4, 0.5, 0], sw=2.5)
        neutre = bord("").scale(1.15).move_to([-4.4, 1.7, 0])
        self.p(FadeIn(J), FadeIn(neutre), rt=0.8)
        self.dire("Le petit système a donc trois boutons : son énergie E, son volume V, son nombre de particules N.", lire=2.8)
        self.p(ReplacementTransform(neutre, g[0]), rt=0.7)
        self.dire("Pour voir l'effet d'un seul, on le pousse un peu et on met un cadenas sur les deux autres.", lire=3.0)
        self.p(FadeIn(g[1]), FadeIn(g[2]), rt=0.8)
        self.dire("C'est exactement ce que dit une dérivée partielle. Changer de cadenas, c'est changer d'expérience, donc de résultat.", lire=3.4)
        D = VGroup(*[mx(r"\left(\frac{\partial S}{\partial %s}\right)_{\!%s}" % (a, b), WHITE, 38).move_to([-0.9, 1.7 - 1.35 * i, 0])
                     for i, (a, b) in enumerate([("E", "V,N"), ("V", "E,N"), ("N", "E,V")])])
        self.p(*[FadeIn(d) for d in D], rt=0.8)
        self.dire("En indice, à droite de la parenthèse, on écrit ce qui est sous cadenas. Trois boutons, trois pentes : nos trois inconnues.", lire=3.8)
        self.vider()

    # =================================================================
    #  Le compte, commun aux trois grandeurs
    # =================================================================
    def compte(self, bouton, av, ap, Jav, Jap, prop, geste, textes, geometrie):
        """Avant / après : le petit système (E, V, N) = av puis ap ; geometrie = (c, dx, dy) des deux tableaux d'états."""
        B = bord(bouton)
        Ja, Jb = jouet(*Jav, 0.66, [-4.0, 1.75, 0], sw=2.5), jouet(*Jap, 0.66, [-4.0 + (0.33 if ap[1] > av[1] else 0), 1.75, 0], sw=2.5)
        self.p(FadeIn(B), FadeIn(Ja), rt=0.8)
        self.dire(textes[0], lire=3.0)
        (c1, x1, y1), (c2, x2, y2) = geometrie
        T1 = VGroup(*[m for l in tous_etats(*av, c1, x1, y1, [0, -0.62, 0]) for m in l])
        T2 = VGroup(*[m for l in tous_etats(*ap, c2, x2, y2, [0, -0.62, 0]) for m in l])
        o = VGroup(mx(r"\Omega =", NB, 44), mx(str(omega(*av)), NB, 44)).arrange(RIGHT, buff=0.18).move_to([0.2, 1.75, 0])
        self.p(FadeIn(T1), FadeIn(o), rt=1.0)
        self.pause(1.2)
        geste(Ja, Jb)
        self.dire(textes[1], lire=3.0)
        fl = fleche(o[1].get_right() + RIGHT * 0.15, o[1].get_right() + RIGHT * 0.95, SOFT, 4)
        n2 = mx(str(omega(*ap)), NB, 44).next_to(fl, RIGHT, buff=0.15)
        self.p(FadeOut(T1), rt=0.5)
        self.p(LaggedStart(*[FadeIn(m) for m in T2], lag_ratio=0.02), FadeIn(fl), FadeIn(n2), rt=1.8)
        self.entourer(n2)
        self.dire(textes[2], lire=3.6)
        for s in textes[3:]:
            self.dire(s, lire=3.2)
        self.vider()

    # =================================================================
    #  3. Température
    # =================================================================
    def compte_T(self):
        self.partie("3 · Température : pousser E")

        def geste(Ja, Jb):
            gr = Dot([-6.4, 2.6, 0], radius=0.66 * 0.17, color=EN)
            self.p(FadeIn(gr), rt=0.4)
            self.p(gr.animate.move_to(Jb[2][0][1]), rt=1.2)
            self.p(Flash(gr, color=EN, flash_radius=0.25, line_length=0.12), rt=0.5)
        self.compte("E", (2, 5, 2), (3, 5, 2), (5, (1, 3), (1, 1)), (5, (1, 3), (2, 1)), None, geste,
                    ["Le geste : on chauffe une boîte rigide et fermée, par exemple avec une résistance électrique. Le volume et le nombre de particules sont sous cadenas.",
                     "Un grain d'énergie de plus. Les placements ne changent pas, il y en a toujours 10.",
                     "Mais 3 grains se partagent de 4 façons au lieu de 3 : une ligne de plus, 40 états au lieu de 30.",
                     "Donner de l'énergie ouvre des états. Toute la question est : combien, en proportion ?"],
                    ((0.19, 1.2, 0.72), (0.19, 1.2, 0.72)))

    def gains_T(self):
        self.p(FadeIn(bord("E")), rt=0.4)
        xs = [-5.0 + 2.5 * i for i in range(5)]
        base = -1.7
        lab = VGroup()
        self.dire("Reprenons depuis le début, sans aucun grain, et donnons-les un par un.", lire=2.2)
        prec = None
        for i in range(5):
            o = omega(i, 5, 2)
            h = 0.055 * o
            b = Rectangle(width=0.8, height=h, stroke_width=0, fill_color=NB, fill_opacity=0.85).move_to([xs[i], base, 0], aligned_edge=DOWN)
            n = mx(str(o), NB, 34).next_to(b, UP, buff=0.12)
            e = VGroup(*[Dot([xs[i] + 0.24 * (j - (i - 1) / 2), base - 0.25, 0], radius=0.09, color=EN) for j in range(i)])
            if i == 0:
                e = mx("E=0", EN, 26).move_to([xs[i], base - 0.27, 0])
            self.p(GrowFromEdge(b, DOWN), FadeIn(n), FadeIn(e), rt=0.6)
            if prec is not None:
                f = mx(r"\times " + ["", "2", r"1{,}50", r"1{,}33", r"1{,}25"][i], ABSO, 34).move_to([(xs[i] + xs[i - 1]) / 2, base + 0.3, 0])
                self.p(FadeIn(f), rt=0.4)
                lab.add(f)
            prec = b
        self.dire("Chaque grain ajoute ici 10 états. Mais le premier double leur nombre, alors que le quatrième ne le multiplie que par 1,25.", lire=4.0)
        self.dire("C'est ce facteur qui compte : le logarithme, dans S = k ln Ω, transforme « multiplier par » en « ajouter ».", lire=3.4)
        self.dire("Même cadeau, effet différent : 100 € changent la vie de qui n'a rien, pas celle d'un millionnaire.", lire=3.2)
        self.dire("Un système pauvre en énergie gagne beaucoup d'entropie par grain reçu. C'est ce qu'on appellera être froid.", lire=3.6)
        self.vider()

    def pente_T(self):
        self.p(FadeIn(bord("E")), rt=0.4)
        f = lambda E: ln_comb(E + 9, E)
        ax, x, d = self.pente_en_image(
            f, [0, 40, 10], [0, 23, 5], [10, 20, 30, 40], r"E/\varepsilon", "E", EN, 6, 24, 0.05,
            ["Plus de particules : N = 10. Voici le logarithme du nombre d'états en fonction du nombre de grains.",
             "Un pas énorme dans E, noté dE, en orange. L'entropie monte de dS, en rose. La corde jaune relie les deux points.",
             "On réduit le pas : dE et dS rétrécissent ensemble, mais leur rapport se stabilise. La corde devient la tangente."],
            r"\frac{1}{T} = \left(\frac{\partial S}{\partial E}\right)_{\!V,N}",
            "Cette pente définit la température. Elle dit combien d'entropie rapporte chaque joule reçu, à V et N bloqués.",
            r"S en $\mathrm{J/K}$, E en $\mathrm{J}$ : la pente est en $\mathrm{K^{-1}}$")
        self.p(x.animate.set_value(1.5), rt=2.5)
        self.dire("Peu d'énergie : pente raide, 1/T est grand, donc T est petite. Le système est froid.", lire=3.0)
        self.p(x.animate.set_value(36), rt=4.0)
        self.dire("Beaucoup d'énergie : pente douce, 1/T est petit, donc T est grande. Le système est chaud.", lire=3.0)
        self.dire("C'est pour cela qu'on prend l'inverse : on veut un nombre qui soit grand quand le corps est chaud.", lire=3.2)
        self.vider()

    def bilan_T(self):
        self.dire("Mettons en contact un corps chaud, 1, et un corps froid, 2. Une petite énergie dE passe de 1 à 2.", lire=2.8)
        self.bilan("dE", EN, 1,
                   [r"dS_1 = -\frac{dE}{T_1}\qquad dS_2 = +\frac{dE}{T_2}",
                    r"dS_1 + dS_2 = \left(\frac{1}{T_2}-\frac{1}{T_1}\right)dE\ \geq 0"],
                   ["L'énergie totale est fixée : ce que 1 perd, 2 le gagne. Mais leurs entropies ne varient pas d'autant.",
                    "Le froid a la pente la plus raide : il gagne beaucoup. Le chaud a une pente douce : il perd peu.",
                    "Chaque variation est la pente multipliée par le pas. Le signe moins vient de ce que le corps 1 cède l'énergie.",
                    "Total positif si $1/T_2$ dépasse $1/T_1$, donc si 1 est le plus chaud. Il reste nul quand les deux pentes sont égales."],
                   (2, r"dS_2"), (1, r"dS_1"))
        self.dire("Voilà pourquoi la chaleur va du chaud vers le froid : dans ce sens, il y a de plus en plus d'états.", lire=3.4)
        self.vider()

    def simulation_T(self):
        n1, n2 = 10, 20
        F = sim_grains(24, n1, n2, 50, 10, 360, 7)
        E1 = lisse(F[:, :n1].sum(axis=1), 14)
        t = ValueTracker(0)
        c = 0.5
        Q = np.stack([lisse(F[:, i], 5) for i in range(n1 + n2)], axis=1)
        g1, g2 = cases(5, 2, c, [-5.2, 1.55, 0], SOFT), cases(5, 4, c, [-2.1, 1.55, 0], SOFT)
        pts = VGroup()
        for i in range(n1 + n2):
            o, nx, ny, k = ([-5.2, 1.55], 5, 2, i) if i < n1 else ([-2.1, 1.55], 5, 4, i - n1)
            pts.add(Dot([o[0] + c * (k % nx - (nx - 1) / 2), o[1] - c * (k // nx - (ny - 1) / 2), 0], radius=0.19))

        def colorer(m):
            q = Q[int(min(t.get_value(), 359))]
            for p, v in zip(m, q):
                p.set_fill(interpolate_color(WHITE, ManimColor(EN), float(min(1, v / 5))), opacity=1)
        colorer(pts)
        pts.add_updater(colorer)
        l1 = tx("1 : 10 particules,\n50 grains", 18, SOFT).move_to([-5.2, 2.45, 0])
        l2 = tx("2 : 20 particules, 10 grains", 18, SOFT).move_to([-2.0, 2.77, 0])
        self.p(FadeIn(g1), FadeIn(g2), FadeIn(pts), FadeIn(l1), FadeIn(l2), rt=0.8)
        self.dire("À vous de prévoir : deux corps de tailles différentes échangent leurs grains au hasard. Où s'arrêtera l'échange ?", lire=3.8)
        A1 = repere([0, 360, 120], [0, 60, 20], 4.6, 1.7, [-3.5, -0.85, 0], r"t", r"E", ynums=[20, 40, 60], yticks=[20, 40, 60])
        A2 = repere([0, 360, 120], [0, 1.5, 0.5], 4.6, 3.6, [3.4, 0.4, 0], r"t", r"\varepsilon/kT", ynums=[0.5, 1, 1.5], yticks=[0.5, 1, 1.5])
        b1, b2 = np.log(1 + n1 / E1), np.log(1 + n2 / (60 - E1))
        self.p(FadeIn(A1), FadeIn(A2), rt=0.7)
        cs = [trace_film(A1[0], E1, t, EN), trace_film(A1[0], 60 - E1, t, EN, True), trace_film(A2[0], b1, t, NB), trace_film(A2[0], b2, t, NB, True)]
        self.add(*cs)
        leg = VGroup(row(Line(ORIGIN, RIGHT * 0.5, color=WHITE, stroke_width=4), tx("corps 1", 18, SOFT)),
                     row(DashedLine(ORIGIN, RIGHT * 0.5, color=WHITE, stroke_width=4), tx("corps 2", 18, SOFT))).arrange(RIGHT, buff=0.5).move_to([3.4, 2.85, 0])
        acc = tx("accéléré", 16, SOFT).move_to([-0.2, 0.35, 0])
        self.p(FadeIn(leg), FadeIn(acc), rt=0.5)
        self.film(t, 0, 359, 17)
        self.dire("Les énergies, à gauche, ne s'égalisent pas : le corps 1 finit près de 20 grains, le corps 2 près de 40.", lire=3.4)
        self.dire("Ce qui s'égalise, à droite, c'est la pente. Quand elle est la même des deux côtés, un échange ne rapporte plus rien.", lire=3.8)
        F_ = mx(r"\frac{\varepsilon}{kT} \simeq \ln\!\left(1+\frac{N}{E/\varepsilon}\right)", WHITE, 34).move_to([4.5, 1.6, 0])
        contour(F_)
        self.p(FadeIn(F_), rt=0.7)
        self.dire("Cette pente vient de la formule de Ω : un grain de plus le multiplie par (E + N)/(E + 1), soit environ 1 + N/E.", lire=4.2)
        self.vider()

    def calcul_kT(self):
        L = VGroup(mx(r"dS = \frac{\delta E}{T} = k", WHITE, 42),
                   mx(r"\ln\Omega\ \text{augmente de } 1 \iff \Omega\ \text{est multiplié par } e \simeq 2{,}7", WHITE, 36)).arrange(DOWN, buff=0.8).move_to([0, 0.9, 0])
        self.suite(L, [("Que vaut concrètement une température ? Cherchons l'énergie δE qui augmente l'entropie d'exactement k.", 3.2),
                       ("Comme S = k ln Ω, gagner k, c'est multiplier le nombre d'états par e, environ 2,7.", 3.2)])
        self.vider()
        dons = [mx(r"k = 1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", WHITE, 32), mx(r"T = 300\ \mathrm{K}", WHITE, 32),
                mx(r"1\ \mathrm{eV} = 1{,}60\times10^{-19}\ \mathrm{J}", WHITE, 32)]
        E = mx(r"\delta E = k\,T", WHITE, 46)
        AN = MathTex(r"\delta E = ", r"1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", r"\times", r"300\ \mathrm{K}", font_size=40)
        R = MathTex(r"\delta E = ", r"4{,}14\times10^{-21}\ \mathrm{J} = 0{,}026\ \mathrm{eV}", font_size=42)
        self.calcul(dons, E, AN, [(dons[0], 1), (dons[1], 3)], R,
                    "On isole δE dans δE/T = k. La température, multipliée par k, est donc une énergie.",
                    "À 300 K, il faut 26 millièmes d'électronvolt pour multiplier par 2,7 le nombre d'états, quel que soit le corps, petit ou gros.")
        self.dire("Lire T ainsi : le prix, en énergie, d'une unité d'entropie. Un corps chaud est un corps où l'entropie coûte cher.", lire=4.0)
        self.vider()

    def epreuve_T(self):
        self.p(FadeIn(bord("E")), rt=0.4)
        q = VGroup(tx("Signe", 24, ABSO), tx("Cas limite", 24, ABSO), tx("Piège", 24, ABSO))
        R = VGroup(txm(r"un grain de plus $\Rightarrow$ toujours plus de partages $\Rightarrow$ $T > 0$", 26, w=9.6),
                   txm(r"$E \gg N\varepsilon$ :  $\ln(1+x)\simeq x$  donc  $E \simeq N\,kT$", 26, w=9.6),
                   tx("T n'est pas une énergie : c'est une pente", 26, WHITE, w=9.6))
        for i in range(3):
            q[i].move_to([0, 1.6 - 1.15 * i, 0]).align_to([-6.3, 0, 0], LEFT)
            R[i].move_to([0, 1.6 - 1.15 * i, 0]).align_to([-3.6, 0, 0], LEFT)
        T = ["Le signe : tant qu'on peut ajouter des grains sans limite, Ω augmente, la pente est positive et T aussi.",
             "Cas limite : beaucoup de grains par particule. La formule de la pente donne E = N kT, soit une énergie moyenne kT par particule.",
             "Le lien entre T et l'énergie moyenne dépend du système. La définition par la pente, elle, vaut pour tous."]
        for i in range(3):
            self.p(FadeIn(q[i]), FadeIn(R[i]), rt=0.6)
            self.dire(T[i], lire=3.8)
            if i == 0:
                self.dire("Si l'énergie est bornée, comme pour des spins dans un champ, la pente peut s'inverser : ce sont les températures négatives.", lire=3.6)
        self.vider()

    # =================================================================
    #  Réalisations concrètes : les trois cloisons, puis le petit système
    # =================================================================
    def zoom_plaque(self):
        """Cloison 1 vue à l'échelle des atomes : la vibration traverse, les molécules non."""
        o = [0, 0.45, 0]
        t = ValueTracker(0)
        D = Plaque(sim_plaque([(-4.6, 0.0, 3.0, 0.0)], [(3.7, 0.0, -0.6, 0.0)], 200, sous=10), o, t)
        self.p(FadeIn(D), rt=0.8)
        self.dire("Concrètement, c'est une plaque de cuivre vissée à la boîte. Grossie : des atomes serrés, tenus en place comme par des ressorts.", lire=4.0)
        self.dire("À gauche arrive une molécule rapide, en orange. À droite, une molécule lente s'approche de l'autre face.", lire=3.0)
        self.film(t, 0, 42, 4.5)
        self.dire("Le choc : la molécule repart plus lentement, et l'atome qu'elle a touché se met à vibrer.", lire=2.8)
        self.film(t, 42, 199, 11)
        self.dire("La vibration passe d'atome en atome. L'autre face, qui vibre, renvoie la molécule lente plus vite : son énergie a presque triplé.", lire=3.6)
        for x in D.get_family():
            x.clear_updaters()
        self.p(FadeOut(D), rt=0.4)
        G, Dr = gaz_plaque(3, 8, 3.0, 0.7)
        t2 = ValueTracker(0)
        D2 = Plaque(sim_plaque(G, Dr, 300), o, t2)
        self.p(FadeIn(D2), rt=0.6)
        self.dire("Avec beaucoup de chocs, l'énergie passe du côté rapide au côté lent, sans qu'aucune molécule ne traverse.", lire=2.6)
        self.film(t2, 0, 299, 12)
        V = voyants("E")
        self.p(FadeIn(V), rt=0.6)
        self.dire("N est bloqué : les atomes sont trop serrés. V est bloqué : ils oscillent sur place, la plaque n'avance pas. Seule E passe.", lire=4.4)
        self.dire("Ce transfert d'énergie sans déplacement d'ensemble, c'est la chaleur. On prendra une plaque très mince, qui ne garde presque rien.", lire=4.0)
        self.vider()

    def piston_cuivre(self):
        """Cloison 2 : disque conducteur qui coulisse ; les chocs les plus nombreux l'emportent."""
        y0, y1 = -0.85, 1.75
        ym = (y0 + y1) / 2
        cyl = VGroup(*[Line([-5.4, y, 0], [5.4, y, 0], color=SOFT, stroke_width=5) for y in (y0, y1)],
                     *[Line([x, y0, 0], [x, y1, 0], color=SOFT, stroke_width=5) for x in (-5.4, 5.4)])
        dis = Rectangle(width=0.7, height=y1 - y0 - 0.08, stroke_color=KC, stroke_width=4, fill_color="#5B6472", fill_opacity=1).move_to([-1.2, ym, 0])
        nom = tx("cuivre", 18, WHITE).rotate(PI / 2).move_to(dis)
        fg = VGroup(*[fleche([-2.6, y0 + 0.3 + 0.4 * i, 0], [-1.6, y0 + 0.3 + 0.4 * i, 0], WHITE, 4) for i in range(6)])
        fd = VGroup(*[fleche([0.2, y0 + 0.7 + 1.2 * i, 0], [-0.8, y0 + 0.7 + 1.2 * i, 0], WHITE, 4) for i in range(2)])
        self.p(FadeIn(cyl), FadeIn(dis), FadeIn(nom), rt=0.8)
        self.dire("Deuxième cloison. Concrètement : un disque de cuivre étanche, qui coulisse sans frottement dans un cylindre.", lire=3.2)
        self.p(FadeIn(fg), FadeIn(fd), rt=0.7)
        self.dire("Chaque molécule qui rebondit le pousse un peu. Ici le côté gauche frappe plus souvent : le disque avance vers la droite.", lire=3.4)
        m = VGroup(dis, nom)
        self.p(*[x.animate.shift(RIGHT * 1.5) for x in (dis, nom, fg, fd)], rt=2.5)
        self.p(FadeIn(voyants("EV")), rt=0.6)
        self.dire("N est bloqué, V passe. Mais E passe aussi, forcément : pousser le disque coûte de l'énergie à celui qui pousse.", lire=3.8)
        self.dire("Et comme le cuivre conduit la chaleur, la température reste la même des deux côtés pendant tout l'échange.", lire=3.4)
        self.vider(garder=())

    def zoom_poreux(self):
        """Cloison 3 : plaque fixe, percée d'un canal."""
        a, o = 0.62, np.array([0, 0.45, 0])
        at = VGroup(*[Dot(o + np.array([(i - 2) * a, (j - 3) * a, 0]), radius=0.17, color="#5B6472") for i in range(5) for j in range(7) if j != 3])
        self.p(FadeIn(at), rt=0.7)
        self.dire("Troisième cloison. Concrètement : une céramique poreuse, ou une plaque fixe percée d'un trou minuscule.", lire=3.0)
        M = [Dot(o + np.array(p), radius=0.11, color=WHITE) for p in ([-5, 0, 0], [-5, 1.24, 0], [5, 0.1, 0])]
        self.p(*[FadeIn(m) for m in M], rt=0.4)
        self.p(M[0].animate.move_to(o + np.array([4.6, 0, 0])), M[1].animate.move_to(o + np.array([-1.55, 1.24, 0])), rt=3.0, rate_func=linear)
        self.p(M[1].animate.move_to(o + np.array([-5, 1.9, 0])), M[2].animate.move_to(o + np.array([-4.6, 0.0, 0])), rt=3.0, rate_func=linear)
        self.dire("Celle qui tombe en face du trou traverse, dans un sens comme dans l'autre. Les autres rebondissent.", lire=2.8)
        self.p(FadeIn(voyants("EN")), rt=0.6)
        self.dire("V est bloqué, la plaque est vissée. N passe, et E avec lui : chaque particule emporte son énergie.", lire=3.4)
        self.dire("À retenir pour la suite : seule l'énergie peut s'échanger seule. Le volume et les particules en font toujours passer aussi.", lire=4.0)
        self.vider()

    def realisation(self):
        """Le petit système existe presque : atomes posés dans les creux d'une surface cristalline, vibrant par marches ħω."""
        d, r, x0, ys = 0.96, 0.46, -6.1, -1.35
        sub = VGroup(*[Circle(radius=r, stroke_color=SOFT, stroke_width=2, fill_color="#2F3642", fill_opacity=1).move_to([x0 + d * i, ys, 0]) for i in range(7)])
        creux = lambda i: x0 + d * (i + 0.5)
        yr = ys + 0.62
        h = ValueTracker(0)
        na, nb = ValueTracker(2), ValueTracker(0)

        def atome(i, n, ph):
            return always_redraw(lambda: Dot([creux(i), yr + 0.12 + 0.1 * math.sqrt(n.get_value()) * (1 + math.sin(5 * h.get_value() + ph)), 0], radius=0.24, color=WHITE))
        A, B = atome(0, na, 0.0), atome(2, nb, 1.0)
        bar = Line([x0 + 5 * d, yr - 0.25, 0], [x0 + 5 * d, yr + 1.1, 0], color=KC, stroke_width=7)
        h.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(h)
        self.p(FadeIn(sub), rt=0.7)
        self.dire("Ce modèle existe presque dans la nature : des atomes posés sur la surface d'un cristal, ici vue par la tranche.", lire=3.2)
        self.p(FadeIn(A), FadeIn(B), FadeIn(bar), rt=0.7)
        self.dire("Les cases sont les creux de cette surface, un atome par creux au plus. V compte les creux accessibles, jusqu'à la barrière bleue.", lire=4.0)
        gr = cases(5, 1, d, [x0 + 2.5 * d, yr + 0.23, 0])
        self.p(FadeIn(gr), rt=0.8)
        self.pause(1.5)
        self.p(FadeOut(gr), rt=0.5)
        # échelle des niveaux
        X, Y, w = 3.9, -1.2, 0.75
        puits = ParametricFunction(lambda s: np.array([X + s, Y - 0.35 + 0.92 * s ** 2, 0]), t_range=[-1.85, 1.85, 0.05], color=SOFT, stroke_width=3)
        niv = VGroup(*[Line([X - math.sqrt((0.35 + w * n) / 0.92), Y + w * n, 0], [X + math.sqrt((0.35 + w * n) / 0.92), Y + w * n, 0], color=EN, stroke_width=3) for n in range(4)])
        mar = DoubleArrow([X + 2.1, Y, 0], [X + 2.1, Y + w, 0], buff=0, color=ABSO, stroke_width=3, tip_length=0.12)
        lab = mx(r"\hbar\omega = \varepsilon", WHITE, 32).next_to(mar, UP, buff=0.12)
        num = VGroup(*[mx(str(n), EN, 28).move_to([X - 2.1, Y + w * n, 0]) for n in range(4)])
        pa = always_redraw(lambda: Dot([X - 0.25, Y + w * na.get_value(), 0], radius=0.11, color=WHITE))
        pb = always_redraw(lambda: Dot([X + 0.25, Y + w * nb.get_value(), 0], radius=0.11, color=WHITE))
        self.p(FadeIn(puits), FadeIn(niv), FadeIn(num), rt=0.8)
        self.dire("Chaque atome vibre dans son creux, comme une masse au bout d'un ressort. En mécanique quantique, son énergie n'est pas libre.", lire=3.6)
        self.p(FadeIn(mar), FadeIn(lab), FadeIn(pa), FadeIn(pb), rt=0.7)
        self.dire(r"Elle monte par marches égales $\hbar\omega$, où $\omega$ est la pulsation de la vibration : une marche, c'est un grain.", lire=3.6)
        self.dire("« Au repos » veut dire : sur la marche la plus basse, à partir de laquelle on compte l'énergie.", lire=3.0)
        self.p(na.animate.set_value(1), nb.animate.set_value(1), rt=1.4)
        self.dire("Les atomes échangent leurs grains par les vibrations du cristal : l'un descend d'une marche, l'autre monte d'une.", lire=3.4)
        self.p(na.animate.set_value(2), rt=1.0)
        self.dire("Pousser E : chauffer un peu, par exemple avec un éclair de lumière. Un atome monte d'une marche.", lire=2.8)
        self.p(na.animate.set_value(1), rt=0.6)
        self.p(bar.animate.shift(RIGHT * d), rt=1.2)
        self.dire("Pousser V : reculer la barrière d'un creux. Aucun atome n'est touché, donc E ne change pas.", lire=2.8)
        C = Dot([creux(4), 2.2, 0], radius=0.24, color=WHITE)
        self.p(FadeIn(C), rt=0.3)
        self.p(C.animate.move_to([creux(4), yr + 0.12, 0]), rt=1.4)
        self.dire("Pousser N : déposer un atome de plus, sur la marche la plus basse.", lire=2.6)
        self.dire("C'est un modèle : il ignore les forces entre voisins et ne garde qu'une vibration par atome. En échange, tout s'y compte.", lire=3.8)
        h.clear_updaters()
        self.vider()

    # =================================================================
    #  4. Pression
    # =================================================================
    def geste_P(self):
        self.partie("4 · Pression : pousser V")
        B = bord("V")
        o, e = [-1.0, 0.35, 0], 1.9
        X, K, W = gaz("vide", 1, 40, 0, 1.0, 1.0, L=3.0, nfr=200, attente=40)
        t = ValueTracker(0)
        cad = self.enceinte(o, e, L=3.0)
        cl = Line([-1.0 + 0.5 * e, 0.35 - e, 0], [-1.0 + 0.5 * e, 0.35 + e, 0], color=KC, stroke_width=8)
        nu = Nuage(X, K, o, e, L=3.0, t=t)
        self.p(FadeIn(B), FadeIn(cad), FadeIn(cl), FadeIn(nu), rt=0.8)
        self.dire("Le geste : agrandir la boîte, avec l'énergie et le nombre de particules sous cadenas. Comment faire en vrai ?", lire=3.4)
        self.dire("Tirer un piston ne convient pas : le gaz le pousse, il lui cède de l'énergie. Le cadenas sur E sauterait.", lire=3.4)
        lab = tx("vide", 24, SOFT).move_to([-1.0 + e, 0.35, 0])
        br = barre(3.4, -1.2, 2.0, 0.55, lambda: float(K[int(min(t.get_value(), 199))].sum() / K[0].sum()), EN)
        nb = tx("énergie\ntotale", 20, SOFT).move_to([4.6, -0.8, 0])
        self.p(FadeIn(lab), FadeIn(br), FadeIn(nb), rt=0.7)
        self.film(t, 0, 40, 2.5)
        self.dire("Concrètement : on perce d'un coup une membrane qui donne sur le vide. Les particules ne rencontrent aucune paroi mobile.", lire=2.6)
        self.p(FadeOut(cl), FadeOut(lab), rt=0.3)
        self.film(t, 40, 199, 8)
        self.dire("Le volume a augmenté de moitié et l'énergie n'a pas bougé. C'est la détente de Joule : elle pousse V, et rien d'autre.", lire=3.6)
        self.vider()

    def compte_P(self):
        def geste(Ja, Jb):
            self.p(ReplacementTransform(Ja, Jb), rt=1.2)
        self.compte("V", (2, 5, 2), (2, 6, 2), (5, (1, 3), (1, 1)), (6, (1, 3), (1, 1)), None, geste,
                    ["Même compte que pour la température, sur le même petit système de 30 états.",
                     "Une case de plus. Les grains se partagent toujours de 3 façons.",
                     "Mais il y a maintenant 15 placements au lieu de 10 : 45 états au lieu de 30.",
                     "Agrandir la boîte ouvre toujours des états, puisque les anciens placements restent possibles. L'entropie augmente avec V."],
                    ((0.19, 1.2, 0.72), (0.125, 0.87, 0.72)))

    def pente_P(self):
        self.p(FadeIn(bord("V")), rt=0.4)
        f = lambda V: ln_comb(V, 10)
        ax, x, d = self.pente_en_image(
            f, [10, 60, 10], [0, 27, 5], [10, 20, 30, 40, 50, 60], r"V", "V", KC, 15, 32, 0.05,
            ["Plus grand : 10 particules, de 10 à 60 cases. On trace la part de S due aux placements. Boîte pleine : un seul placement, elle est nulle.",
             "Un pas énorme dV, en bleu, et la hausse d'entropie dS qui va avec, en rose.",
             "On réduit le pas. La corde devient la tangente, et le rapport devient la pente en un point."],
            r"\frac{P}{T} = \left(\frac{\partial S}{\partial V}\right)_{\!E,N}",
            "Cette pente définit P divisée par T. Nous vérifierons que ce P est bien la pression, la force par unité de surface.",
            r"$\mathrm{J\,K^{-1}\,m^{-3}} = \mathrm{Pa\,K^{-1}}$, car $\mathrm{J/m^3 = N/m^2}$")
        self.p(x.animate.set_value(12), rt=1.5)
        self.dire("Boîte presque pleine : pente raide, forte pression. Une case de plus change tout.", lire=3.0)
        self.p(x.animate.set_value(55), rt=4.0)
        self.dire("Grande boîte presque vide : pente douce, faible pression. Une case de plus ne change presque rien.", lire=3.0)
        self.dire("Pourquoi diviser par T ? T est le prix d'une unité d'entropie : P = T dS/dV convertit ce gain d'entropie en énergie.", lire=4.0)
        self.vider()

    def gaz_parfait(self):
        self.dire("Première épreuve : retrouver le gaz parfait, sans parler d'un seul choc contre une paroi.", lire=2.8)
        L = VGroup(mx(r"\Omega \propto V\times V\times\cdots\times V = V^N", WHITE, 44),
                   mx(r"S = N\,k\ln V + \text{(terme sans } V)", WHITE, 44),
                   mx(r"\frac{P}{T} = \left(\frac{\partial S}{\partial V}\right)_{\!E,N} = \frac{N\,k}{V}", WHITE, 44)).arrange(DOWN, buff=0.7).move_to([0, 0.75, 0])
        self.suite(L, [("Gaz dilué : chaque particule se place où elle veut, comme si elle était seule. Chacune apporte un facteur V.", 3.4),
                       ("Le logarithme transforme la puissance en facteur N. L'énergie n'intervient que dans l'autre terme.", 3.4),
                       ("On dérive par rapport à V : la dérivée de ln V est 1/V. C'est PV = NkT.", 3.2)])
        self.vider()

    def calcul_P(self):
        dons = [mx(r"N = 6{,}02\times10^{23}", WHITE, 32), mx(r"k = 1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", WHITE, 32),
                mx(r"T = 300\ \mathrm{K}", WHITE, 32), mx(r"V = 24{,}9\ \mathrm{L} = 2{,}49\times10^{-2}\ \mathrm{m^3}", WHITE, 32)]
        E = mx(r"P = \frac{N\,k\,T}{V}", WHITE, 44)
        AN = MathTex(r"P = \frac{", r"6{,}02\times10^{23}", r"\times", r"1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", r"\times", r"300\ \mathrm{K}",
                     r"}{", r"2{,}49\times10^{-2}\ \mathrm{m^3}", r"}", font_size=36)
        R = MathTex(r"P = ", r"1{,}00\times10^{5}\ \mathrm{Pa}", font_size=42)
        self.calcul(dons, E, AN, [(dons[0], 1), (dons[1], 3), (dons[2], 5), (dons[3], 7)], R,
                    "Une mole de gaz, à température ambiante, dans 24,9 litres.",
                    "La pression atmosphérique, obtenue en comptant des placements.")
        self.vider()

    def bilan_P(self):
        self.dire("Deux gaz à la même température T, séparés par le disque de cuivre mobile. Elle avance un peu vers le corps 2.", lire=2.8)
        self.bilan("dV", KC, -1,
                   [r"dS_1 = +\frac{P_1}{T}\,dV\qquad dS_2 = -\frac{P_2}{T}\,dV",
                    r"dS_1 + dS_2 = \frac{P_1-P_2}{T}\,dV\ \geq 0"],
                   ["Le volume total est fixé : le corps 1 gagne dV, le corps 2 le perd.",
                    "Si 1 a la plus forte pression, sa pente est la plus raide : il gagne plus d'entropie que 2 n'en perd.",
                    "Même recette que pour la température : la pente multipliée par le pas, un plus pour qui gagne, un moins pour qui perd.",
                    "La cloison avance donc du côté de la plus faible pression, et s'arrête quand les deux pressions sont égales."],
                   (1, r"dS_1"), (2, r"dS_2"))
        self.vider()

    def grille_film(self, P, Q, nx, ny, t, centre, c, genre):
        """Damier du film, son contour et sa cloison ; retourne les objets à afficher."""
        g = cases(nx, ny, c, centre, GRILLE, 1.2, 0.6)
        r = Rectangle(width=nx * c, height=ny * c, stroke_color=SOFT, stroke_width=3).move_to(centre)
        return g, r, Damier(P, Q, nx, ny, c, centre, t=t)

    def compteur(self, f, pos, c=WHITE, fs=34):
        m = Integer(f(), font_size=fs, color=c).move_to(pos)
        m.add_updater(lambda q: q.set_value(f()).move_to(pos))
        return m

    def simulation_P(self):
        P, Q, W = sim_cases(12, "mur", 30, 10, 20, 6, 10, 360, 90, mur_essais=3)
        t = ValueTracker(0)
        c, o = 0.34, [-3.1, 1.35, 0]
        g, r, D = self.grille_film(P, Q, 20, 6, t, o, c, "mur")
        w = lambda: float(np.interp(t.get_value(), np.arange(360), W))
        cl = always_redraw(lambda: Line([o[0] + (w() - 10) * c, o[1] - 3 * c, 0], [o[0] + (w() - 10) * c, o[1] + 3 * c, 0], color=KC, stroke_width=9))
        self.p(FadeIn(g), FadeIn(r), FadeIn(D), FadeIn(cl), rt=0.8)
        self.dire("Vérifions sur une grille de 120 cases : 30 particules à gauche, 10 à droite, 60 cases chacune, même température.", lire=3.4)
        self.dire("La cloison essaie d'avancer d'une colonne, au hasard, dans un sens ou dans l'autre. Elle passe si la colonne est vide.", lire=3.4)
        V1 = 6 * lisse(W, 24)
        p1, p2 = -np.log(1 - 30 / V1), -np.log(1 - 10 / (120 - V1))
        A = repere([0, 360, 120], [0, 0.8, 0.2], 4.2, 3.4, [3.9, 0.55, 0], "t", r"Pv/kT", ynums=[0.2, 0.4, 0.6, 0.8], yticks=[0.2, 0.4, 0.6, 0.8])
        im = lambda: int(min(t.get_value(), 359))
        v1, v2 = self.compteur(lambda: 6 * int(W[im()]), [-4.6, -0.35, 0], KC), self.compteur(lambda: 120 - 6 * int(W[im()]), [-1.2, -0.35, 0], KC)
        lv = tx("cases de chaque côté", 18, SOFT).move_to([-2.9, -0.9, 0])
        cs = [trace_film(A[0], p1, t, NB), trace_film(A[0], p2, t, NB, True)]
        leg = VGroup(row(Line(ORIGIN, RIGHT * 0.5, color=WHITE, stroke_width=4), tx("gauche", 18, SOFT)),
                     row(DashedLine(ORIGIN, RIGHT * 0.5, color=WHITE, stroke_width=4), tx("droite", 18, SOFT))).arrange(RIGHT, buff=0.5).move_to([4.3, 2.8, 0])
        self.p(FadeIn(A), FadeIn(v1), FadeIn(v2), FadeIn(lv), FadeIn(leg), rt=0.7)
        self.add(*cs)
        self.film(t, 0, 16, 4)
        acc = tx("accéléré", 16, SOFT).move_to([-2.9, -1.4, 0])
        self.p(FadeIn(acc), rt=0.4)
        self.film(t, 16, 359, 15)
        self.dire("Personne ne pousse cette cloison. Elle dérive vers la droite parce qu'il y a plus d'états de ce côté-là.", lire=3.4)
        self.dire("Les volumes finissent à peu près dans le rapport 3 pour 1, comme les particules : ce sont les pressions qui s'égalisent.", lire=3.6)
        F = mx(r"\frac{Pv}{kT} = -\ln\!\left(1-\frac{N}{V}\right) \simeq \frac{N}{V}", WHITE, 32).move_to([-3.0, -1.62, 0])
        self.sortir(acc, rt=0.3)
        self.p(FadeIn(F), rt=0.7)
        self.dire("Ici v est le volume d'une case. Une case de plus multiplie les placements par V/(V − N) environ. Boîte peu remplie : c'est N/V.", lire=4.4)
        self.vider()

    def piston(self):
        nfr, e = 240, 1.45
        Xa, Ka, _ = gaz("vide", 1, 40, 0, 1.2, 1.2, L=3.0, nfr=nfr)
        Xb, Kb, Wb = gaz("piston", 0, 40, 0, 1.2, 1.0, xp0=2, xp1=3, sous=60, nfr=nfr)
        t = ValueTracker(0)
        im = lambda: int(min(t.get_value(), nfr - 1))
        ea, eb = Ka.sum(axis=1) / Ka[0].sum(), lisse(Kb.sum(axis=1) / Kb[0].sum(), 10)
        sa = np.log(1.5) * np.clip((np.arange(nfr) - 5) / 40, 0, 1)
        sb = np.log(Wb / 2) + np.log(eb)
        oa, ob = [-4.1, 1.05, 0], [2.9, 1.05, 0]
        ca, cb = self.enceinte(oa, e, L=3.0), self.enceinte(ob, e, L=3.0)
        na, nb = Nuage(Xa, Ka, oa, e, L=3.0, emax=4, t=t), Nuage(Xb, Kb, ob, e, L=3.0, emax=4, t=t)
        xw = lambda: ob[0] + (float(np.interp(t.get_value(), np.arange(nfr), Wb)) - 1.5) * e
        pis = always_redraw(lambda: VGroup(Line([xw(), 1.05 - e, 0], [xw(), 1.05 + e, 0], color=KC, stroke_width=9),
                                           Line([xw(), 1.05, 0], [xw() + 0.9, 1.05, 0], color=KC, stroke_width=6)))
        cl = Line([oa[0] + 0.5 * e, 1.05 - e, 0], [oa[0] + 0.5 * e, 1.05 + e, 0], color=KC, stroke_width=7)
        ta, tb = tx("on ouvre sur le vide", 20, SOFT).move_to([-4.1, -0.7, 0]), tx("on recule un piston, lentement", 20, SOFT).move_to([2.9, -0.7, 0])
        self.p(*[FadeIn(m) for m in (ca, cb, na, nb, pis, cl, ta, tb)], rt=0.8)
        self.dire("Et le piston, justement ? Comparons : le même gaz gagne le même volume, de deux façons.", lire=3.0)
        J = VGroup()
        for x0, ee, ss in ((-4.1, ea, sa), (2.9, eb, sb)):
            for k, (Y, col, s, f) in enumerate([(ee, EN, "E", lambda v: 1.6 * v), (ss, NB, "S", lambda v: 1.6 + 1.2 * v)]):
                y = -1.2 - 0.55 * k
                xg = x0 - 1.6
                J.add(mx(s, col, 32).move_to([xg - 0.3, y, 0]))
                J.add(always_redraw(lambda Y=Y, f=f, col=col, xg=xg, y=y: Rectangle(width=max(0.02, f(float(Y[im()]))), height=0.26, stroke_width=0,
                                    fill_color=col, fill_opacity=0.9).move_to([xg, y, 0], aligned_edge=LEFT)))
                J.add(DashedLine([xg + 1.6, y - 0.2, 0], [xg + 1.6, y + 0.2, 0], color=WHITE, stroke_width=2, dash_length=0.05))
        self.effacer_sous_titre()
        self.p(FadeIn(J), FadeOut(cl), rt=0.7)
        self.film(t, 0, nfr - 1, 14)
        self.dire("À gauche, le vide : E est restée la même, S a augmenté.", lire=3.0)
        self.dire("À droite, le piston : E a diminué, S est restée presque la même. La place gagnée compense l'énergie perdue.", lire=3.8)
        self.vider()

    def ligne_30(self):
        Vs, Es = [4, 5, 6, 7], [0, 1, 2, 3]
        w, h, x0, y0 = 1.15, 0.72, -5.0, 1.55
        pos = lambda E, V: np.array([x0 + w * (V - 4), y0 - h * (3 - E), 0])
        N = {(E, V): mx(str(omega(E, V, 2)), SOFT, 34).move_to(pos(E, V)) for E in Es for V in Vs}
        axV = VGroup(*[mx(str(V), KC, 30).move_to(pos(0, V) + DOWN * 0.7) for V in Vs], mx(r"V", KC, 34).move_to(pos(0, 7) + DOWN * 0.7 + RIGHT * 0.7))
        axE = VGroup(*[mx(str(E), EN, 30).move_to(pos(E, 4) + LEFT * 0.95) for E in Es], mx(r"E", EN, 34).move_to(pos(3, 4) + LEFT * 0.95 + UP * 0.62))
        self.p(FadeIn(axV), FadeIn(axE), *[FadeIn(m) for m in N.values()], rt=1.0)
        self.dire("Le petit système explique cette compensation. Voici son nombre d'états pour N = 2, selon V et selon E.", lire=3.4)
        a = self.entourer(N[(2, 5)])
        self.dire("Partons de 5 cases et 2 grains : nos 30 états.", lire=2.2)
        f1 = fleche(pos(2, 5) + RIGHT * 0.32, pos(2, 6) + LEFT * 0.32, KC, 5, 0.16)
        self.p(GrowArrow(f1), N[(2, 6)].animate.set_color(WHITE), rt=0.7)
        self.dire("Une case de plus : 45 états.", lire=2.0)
        f2 = fleche(pos(2, 6) + DOWN * 0.2, pos(1, 6) + UP * 0.2, EN, 5, 0.16)
        self.p(GrowArrow(f2), N[(1, 6)].animate.set_color(WHITE), rt=0.7)
        b = self.entourer(N[(1, 6)])
        self.dire("Un grain de moins : 30 à nouveau. À nombre d'états fixé, une case gagnée coûte exactement un grain.", lire=3.6)
        L = VGroup(mx(r"0 = dS = \frac{1}{T}\,dE + \frac{P}{T}\,dV", WHITE, 38),
                   mx(r"dE = -P\,dV", WHITE, 44),
                   mx(r"-F\,dx = -\frac{F}{A}\,\underbrace{A\,dx}_{dV}\ \Rightarrow\ P = \frac{F}{A}", WHITE, 36)).arrange(DOWN, buff=0.55).move_to([3.4, 0.75, 0])
        ajuster(L, 5.9)
        self.p(Write(L[0]), rt=1.0)
        self.dire("Écrivons-le : on change E et V ensemble, sans changer S. Chaque pente est multipliée par son pas, et la somme est nulle.", lire=4.2)
        self.p(Write(L[1]), rt=0.8)
        self.encadre(L[1])
        self.dire("T se simplifie. P est donc l'énergie cédée par unité de volume gagné, quand le nombre d'états ne change pas.", lire=3.8)
        self.p(Write(L[2]), rt=1.0)
        self.dire("Or le gaz qui pousse un piston d'aire A avec une force F, sur une distance dx, cède l'énergie F dx. Les deux P sont le même.", lire=4.6)
        self.dire("La pente de l'entropie est bien la pression du manomètre, à condition que le piston aille assez lentement pour garder S fixée.", lire=4.0)
        self.vider()

    # =================================================================
    #  5. Potentiel chimique
    # =================================================================
    def compte_mu(self):
        self.partie("5 · Potentiel chimique : pousser N")

        def geste(Ja, Jb):
            pa = Dot([-6.4, 2.7, 0], radius=0.34 * 0.66, color=WHITE)
            self.p(FadeIn(pa), rt=0.4)
            self.p(pa.animate.move_to(Jb[1][2]), rt=1.3)
        self.compte("N", (2, 5, 2), (2, 5, 3), (5, (1, 3), (1, 1)), (5, (1, 3, 4), (1, 1, 0)), None, geste,
                    ["Dernier bouton. Le geste : ajouter une particule sans apporter d'énergie ni de place. On la dépose donc au repos.",
                     "La troisième particule arrive sans grain : E = 2 et V = 5 n'ont pas changé.",
                     "Il y a toujours 10 placements, mais les 2 grains se partagent maintenant entre 3 particules, de 6 façons : 60 états.",
                     "La nouvelle venue n'apporte rien, et pourtant elle double le nombre d'états : elle offre de nouvelles façons de partager."],
                    ((0.19, 1.2, 0.72), (0.17, 1.2, 0.5)))

    def pente_mu(self):
        self.p(FadeIn(bord("N")), rt=0.4)
        f = lambda N: ln_comb(60, N) + ln_comb(N + 19, 20)
        ax, x, d = self.pente_en_image(
            f, [0, 60, 10], [0, 80, 20], [10, 20, 30, 40, 50, 60], r"N", "N", WHITE, 3, 26, 0.05,
            ["Plus grand : 60 cases et 20 grains, fixés. Seul le nombre de particules varie.",
             "Un pas énorme dN, en blanc, et la variation d'entropie dS, en rose.",
             "On réduit le pas, comme les deux premières fois : la corde devient la tangente."],
            r"-\frac{\mu}{T} = \left(\frac{\partial S}{\partial N}\right)_{\!E,V}",
            "Cette pente définit le potentiel chimique μ, avec un signe moins qu'il va falloir justifier.",
            r"$\mu$ est une énergie par particule, en $\mathrm{J}$",
            plage=(1, 60), yn=[20, 40, 60, 80])
        self.p(x.animate.set_value(36.5), rt=4.0)
        self.dire("La boîte se remplit : la pente diminue, puis s'annule. Une particule de plus ne rapporte alors plus aucun état.", lire=3.6)
        self.p(x.animate.set_value(50), rt=2.5)
        self.dire("Au-delà la pente est négative : trop serrées, les particules perdent plus de placements qu'elles n'ouvrent de partages.", lire=3.8)
        self.vider()

    def sens_mu(self):
        J = [jouet(5, (1, 3), (1, 1), 0.6, [-4.9, 1.5, 0], sw=2.5), jouet(5, (1, 3, 4), (1, 1, 0), 0.6, [0, 1.5, 0], sw=2.5),
             jouet(5, (1, 3, 4), (1, 0, 0), 0.6, [4.9, 1.5, 0], sw=2.5)]
        n = [mx(str(v), NB, 44).next_to(J[i], DOWN, buff=0.25) for i, v in enumerate((30, 60, 30))]
        f1, f2 = fleche([-3.1, 1.5, 0], [-1.8, 1.5, 0], WHITE, 5), fleche([1.8, 1.5, 0], [3.1, 1.5, 0], EN, 5)
        l1, l2 = tx("+ 1 particule", 16, WHITE).next_to(f1, UP, buff=0.15), tx("− 1 grain", 16, EN).next_to(f2, UP, buff=0.15)
        self.dire("Que mesure μ ? Refaisons la compensation de tout à l'heure.", lire=2.0)
        self.p(FadeIn(J[0]), FadeIn(n[0]), rt=0.7)
        self.p(GrowArrow(f1), FadeIn(l1), FadeIn(J[1]), FadeIn(n[1]), rt=0.9)
        self.p(GrowArrow(f2), FadeIn(l2), FadeIn(J[2]), FadeIn(n[2]), rt=0.9)
        self.dire("Une particule de plus double le nombre d'états. Pour revenir à 30, il faut retirer exactement un grain.", lire=3.6)
        L = VGroup(mx(r"0 = dS = \frac{1}{T}\,dE - \frac{\mu}{T}\,dN\ \Rightarrow\ dE = \mu\,dN", WHITE, 40),
                   mx(r"\mu = -1\ \text{grain par particule}", WHITE, 40)).arrange(DOWN, buff=0.5).move_to([0, -0.9, 0])
        self.p(Write(L[0]), rt=1.0)
        self.dire("À S fixée, dE = μ dN : μ est l'énergie à fournir pour ajouter une particule sans changer le nombre d'états.", lire=4.0)
        self.p(Write(L[1]), rt=0.8)
        self.dire("Ici μ est négatif : au lieu de fournir de l'énergie, il faut en retirer.", lire=3.0)
        self.dire("D'où le signe moins de la définition. Grâce à lui, μ est un coût, et les particules iront vers le coût le plus bas.", lire=4.0)
        self.vider()

    def bilan_mu(self):
        self.dire("Deux gaz à la même température T, avec un trou dans la cloison. Un petit nombre dN de particules passe de 1 à 2.", lire=3.0)
        self.bilan("dN", WHITE, 1,
                   [r"dS_1 = +\frac{\mu_1}{T}\,dN\qquad dS_2 = -\frac{\mu_2}{T}\,dN",
                    r"dS_1 + dS_2 = \frac{\mu_1-\mu_2}{T}\,dN\ \geq 0"],
                   ["Même raisonnement, troisième fois. Le corps 2 gagne des particules, le corps 1 en perd autant.",
                    "Le corps 2, au μ le plus bas, a la pente la plus raide : il gagne plus d'entropie que 1 n'en perd.",
                    "Pente multipliée par pas. Les μ sont négatifs ici : le premier terme est bien une perte, le second un gain.",
                    "Les particules vont du μ le plus haut vers le μ le plus bas, comme une bille descend, jusqu'à l'égalité des deux."],
                   (2, r"dS_2"), (1, r"dS_1"))
        self.vider()

    def simulation_mu(self):
        P, Q, W = sim_cases(12, "poreuse", 36, 8, 20, 6, 10, 360, 70)
        n = (P[:, :, 0] < 10).sum(axis=1)
        t = ValueTracker(0)
        c, o = 0.34, [-3.1, 1.35, 0]
        g, r, D = self.grille_film(P, Q, 20, 6, t, o, c, "poreuse")
        cl = DashedLine([o[0], o[1] - 3 * c, 0], [o[0], o[1] + 3 * c, 0], color=WHITE, stroke_width=6, dash_length=0.12)
        im = lambda: int(min(t.get_value(), 359))
        v1, v2 = self.compteur(lambda: int(n[im()]), [-4.8, -0.2, 0]), self.compteur(lambda: 44 - int(n[im()]), [-1.4, -0.2, 0])
        lv = tx("particules de chaque côté", 18, SOFT).move_to([-3.1, -0.75, 0])
        self.p(*[FadeIn(m) for m in (g, r, D, cl, v1, v2, lv)], rt=0.8)
        self.dire("Sur la grille : 36 particules à gauche, 8 à droite, même température, et une cloison poreuse.", lire=3.0)
        n1 = lisse(n, 20)
        m = lambda q: -(np.log((60 - q) / q) + np.log(3))
        A = repere([0, 360, 120], [-3.5, 0, 1], 4.2, 3.4, [4.0, 0.55, 0], "t", r"\mu/kT", ynums=[-3, -2, -1, 0], yticks=[-3, -2, -1, 0])
        self.p(FadeIn(A), rt=0.6)
        self.add(trace_film(A[0], m(n1), t, NB), trace_film(A[0], m(44 - n1), t, NB, True))
        leg = VGroup(row(Line(ORIGIN, RIGHT * 0.5, color=WHITE, stroke_width=4), tx("gauche", 18, SOFT)),
                     row(DashedLine(ORIGIN, RIGHT * 0.5, color=WHITE, stroke_width=4), tx("droite", 18, SOFT))).arrange(RIGHT, buff=0.5).move_to([4.4, -1.65, 0])
        self.p(FadeIn(leg), rt=0.4)
        self.film(t, 0, 16, 4)
        acc = tx("accéléré", 16, SOFT).move_to([-3.1, -1.25, 0])
        self.p(FadeIn(acc), rt=0.4)
        self.film(t, 16, 359, 15)
        self.dire("Chaque particule saute au hasard, sans préférence. Pourtant le bilan va du μ le plus haut vers le plus bas.", lire=3.4)
        self.sortir(acc, rt=0.3)
        F = mx(r"\frac{\mu}{kT} \simeq -\left[\ln\frac{V-N}{N} + \ln\!\left(1+\frac{E}{N\varepsilon}\right)\right]", WHITE, 32).move_to([-3.1, -1.55, 0])
        self.p(FadeIn(F), rt=0.7)
        self.dire("Les deux termes se lisent : ce qu'une particule de plus change aux placements, puis aux partages de l'énergie.", lire=4.0)
        self.vider()

    def calcul_mu(self):
        L = VGroup(mx(r"N \ll V:\quad \ln\frac{V-N}{N} \simeq \ln\frac{V}{N} = -\ln c", WHITE, 42),
                   mx(r"\mu = kT\ln c + \text{(terme qui ne dépend que de } T)", WHITE, 42),
                   mx(r"\mu_1-\mu_2 = kT\ln\frac{c_1}{c_2}", WHITE, 42)).arrange(DOWN, buff=0.7).move_to([0, 0.8, 0])
        self.suite(L, [("Milieu dilué : presque toutes les cases sont libres. On note c = N/V la concentration.", 3.2),
                       ("À T fixée, l'énergie moyenne par particule est fixée, donc le second terme aussi. Il reste le logarithme de c.", 3.8),
                       ("Entre deux régions à la même température, ce terme commun disparaît dans la différence.", 3.2)])
        self.vider()
        dons = [mx(r"kT = 4{,}14\times10^{-21}\ \mathrm{J}\ \ (300\ \mathrm{K})", WHITE, 32), mx(r"c_1/c_2 = 10", WHITE, 32),
                mx(r"1\ \mathrm{eV} = 1{,}60\times10^{-19}\ \mathrm{J}", WHITE, 32)]
        E = mx(r"\mu_1-\mu_2 = kT\ln\frac{c_1}{c_2}", WHITE, 44)
        AN = MathTex(r"\mu_1-\mu_2 = ", r"4{,}14\times10^{-21}\ \mathrm{J}", r"\times \ln(", r"10", r")", font_size=38)
        R = MathTex(r"\mu_1-\mu_2 = ", r"9{,}5\times10^{-21}\ \mathrm{J} = 0{,}060\ \mathrm{eV}", font_size=40)
        self.calcul(dons, E, AN, [(dons[0], 1), (dons[1], 3)], R,
                    "Une région dix fois plus concentrée que l'autre, à 300 K.",
                    "Pour des ions de charge e, cela correspond à 60 millivolts : l'ordre de grandeur des membranes cellulaires et des piles de concentration.")
        self.vider()

    def signe_mu(self):
        self.p(FadeIn(bord("N")), rt=0.4)
        self.dire("Épreuve du signe. μ est-il toujours négatif ? Prenons la même boîte, mais presque pleine.", lire=3.0)
        J1, J2 = jouet(5, (0, 1, 2, 3), (1, 0, 1, 0), 0.72, [-3.9, 1.3, 0], sw=2.5), jouet(5, (0, 1, 2, 3, 4), (1, 0, 1, 0, 0), 0.72, [2.2, 1.3, 0], sw=2.5)
        a = MathTex(r"\Omega = ", r"5", r"\times", r"10", r"= 50", font_size=44).next_to(J1, DOWN, buff=0.45)
        b = MathTex(r"\Omega = ", r"1", r"\times", r"15", r"= 15", font_size=44).next_to(J2, DOWN, buff=0.45)
        for m in (a, b):
            m[1].set_color(KC)
            m[3].set_color(EN)
        fl = fleche([-1.75, 1.3, 0], [0.05, 1.3, 0], WHITE, 5)
        self.p(FadeIn(J1), Write(a), rt=0.9)
        self.dire("4 particules dans 5 cases : 5 placements, car il suffit de choisir la case vide, et 10 partages des 2 grains.", lire=3.4)
        self.p(GrowArrow(fl), FadeIn(J2), Write(b), rt=0.9)
        self.dire("La cinquième ouvre des partages, 15 au lieu de 10, mais ne laisse plus qu'un seul placement. Bilan : 50 devient 15.", lire=3.8)
        r = mx(r"\frac{\partial S}{\partial N} < 0 \quad\Rightarrow\quad \mu > 0", WHITE, 44).move_to([0, -1.3, 0])
        self.p(Write(r), rt=0.8)
        self.encadre(r)
        self.dire("L'entropie baisse, donc μ est positif : pour garder autant d'états, il faudrait fournir de l'énergie avec la particule.", lire=3.8)
        self.dire("μ est négatif quand la place abonde, comme dans un gaz dilué. Il devient positif quand les particules se gênent assez.", lire=3.8)
        self.vider()

    def sites(self):
        P, Q, W = sim_cases(0, "poreuse", 14, 22, 20, 6, 10, 360, 90, gain=3, grains=1)
        n = (P[:, :, 0] < 10).sum(axis=1)
        t = ValueTracker(0)
        c, o = 0.42, [0, 1.15, 0]
        fond = Rectangle(width=10 * c, height=6 * c, stroke_width=0, fill_color=EN, fill_opacity=0.16).move_to([o[0] + 5 * c, o[1], 0])
        g, r, D = self.grille_film(P, Q, 20, 6, t, o, c, "poreuse")
        cl = DashedLine([o[0], o[1] - 3 * c, 0], [o[0], o[1] + 3 * c, 0], color=WHITE, stroke_width=6, dash_length=0.12)
        im = lambda: int(min(t.get_value(), 359))
        v1, v2 = self.compteur(lambda: int(n[im()]), [-5.3, 1.15, 0], fs=48), self.compteur(lambda: 36 - int(n[im()]), [5.3, 1.15, 0], fs=48)
        lab = tx("sites attractifs", 18, EN).move_to([5 * c, -0.35, 0])
        self.p(*[FadeIn(m) for m in (fond, g, r, D, cl, v1, v2, lab)], rt=0.8)
        self.dire("Dernière épreuve. À droite, un autre cristal, dont les creux retiennent mieux les atomes : s'y poser libère 3 grains, à rendre pour repartir.", lire=3.8)
        self.dire("Au départ, 14 particules à gauche et 22 à droite, pour 60 cases chacune. Dans quel sens iront-elles ? Prévoyez avant de regarder.", lire=5.0)
        self.film(t, 0, 16, 4)
        acc = tx("accéléré", 16, SOFT).move_to([-5 * c, -0.35, 0])
        self.p(FadeIn(acc), rt=0.4)
        self.film(t, 16, 359, 15)
        self.dire("Elles vont vers le côté qui était déjà le plus concentré ! « Du plus vers le moins concentré » n'est pas la bonne règle.", lire=4.0)
        F = MathTex(r"\mu = kT\ln c", r"\; - \;", r"u", r"\; + \;", r"\text{(terme en } T)", font_size=40).move_to([0, -1.25, 0])
        F[2].set_color(EN)
        self.p(Write(F), rt=0.9)
        self.dire("Les grains libérés se partagent entre toutes les particules, ce qui ouvre des états. Le site d'énergie − u abaisse μ d'autant.", lire=4.4)
        self.dire("À l'équilibre, les deux μ sont égaux alors que les concentrations ne le sont pas. C'est μ qui décide, pas c.", lire=3.8)
        self.vider()

    # =================================================================
    #  6. Les trois ensemble
    # =================================================================
    def surface(self):
        self.partie("6 · Trois pentes, une seule fonction")
        psi, th = ValueTracker(35 * DEGREES), ValueTracker(24 * DEGREES)
        O = np.array([-2.6, 0.3, 0])
        S = lambda v, e: log(v) + log(e)

        def pr(v, e, s=None):
            """Projection orthogonale : lacet psi, hauteur du regard th (0 : de profil, 90° : de dessus)."""
            s = S(v, e) if s is None else s
            X, Y, Z = (v - 1.7) * 1.35, (e - 1.7) * 1.35, (s - 0.2) * 0.74
            a, h = psi.get_value(), th.get_value()
            u, w = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
            return O + np.array([u, Z * math.cos(h) + w * math.sin(h), 0])
        G = np.linspace(0.4, 3.0, 9)
        fin = np.linspace(0.4, 3.0, 16)
        v0, e0 = G[3], G[3]

        def courbe(pts, col, sw, op):
            return VMobject(stroke_color=col, stroke_width=sw, stroke_opacity=op).set_points_smoothly(pts)
        maille = always_redraw(lambda: VGroup(
            *[courbe([pr(v, e) for e in fin], EN, 1.8, 0.45) for v in G], *[courbe([pr(v, e) for v in fin], KC, 1.8, 0.45) for e in G]))

        def axes():
            b = (0.4, 0.4, -1.85)
            g = VGroup()
            for fin_, s, col in (((3.3, 0.4, -1.85), "V", KC), ((0.4, 3.3, -1.85), "E", EN), ((0.4, 0.4, 2.6), "S", NB)):
                p, q = pr(*b), pr(*fin_)
                L = np.linalg.norm(q - p)
                if L < 0.5:
                    continue
                g.add(fleche(p, q, GRILLE, 3, 0.16), mx(s, col, 34).move_to(q + (q - p) / L * 0.28).set_opacity(min(1, (L - 0.5) / 0.8)))
            return g
        ax = always_redraw(axes)
        pt = always_redraw(lambda: Dot(pr(v0, e0), radius=0.09, color=WHITE))
        self.p(FadeIn(ax), rt=0.6)
        self.p(FadeIn(maille), rt=1.2)
        self.dire("Laissons N sous cadenas. S dépend alors de E et de V : c'est la hauteur d'une surface au-dessus du plan (V, E).", lire=3.8)
        self.p(FadeIn(pt), rt=0.4)
        self.p(psi.animate.set_value(-20 * DEGREES), rt=3.0)
        self.dire("Notre système est ce point blanc. L'objet ne changera pas : c'est nous qui allons tourner autour.", lire=3.2)
        # de profil, V vers le fond : on lit la pente en E
        lE = always_redraw(lambda: courbe([pr(v0, e) for e in fin], EN, 6, 1))
        d = 0.75
        tE = always_redraw(lambda: Line(pr(v0, e0 - d, S(v0, e0) - d / e0), pr(v0, e0 + d, S(v0, e0) + d / e0), color=ABSO, stroke_width=4))
        self.p(psi.animate.set_value(90 * DEGREES), th.animate.set_value(0.0), rt=3.5)
        self.p(FadeIn(lE), FadeIn(tE), rt=0.6)
        def1 = mx(r"\text{pente en } E:\ \ \frac{1}{T}", WHITE, 40).move_to([3.9, 1.9, 0])
        self.p(FadeIn(def1), rt=0.5)
        self.dire("Regard aligné avec l'axe V : V disparaît, on ne voit plus que E. La pente au point blanc est 1/T.", lire=3.6)
        self.p(FadeOut(lE), FadeOut(tE), rt=0.4)
        lV = always_redraw(lambda: courbe([pr(v, e0) for v in fin], KC, 6, 1))
        tV = always_redraw(lambda: Line(pr(v0 - d, e0, S(v0, e0) - d / v0), pr(v0 + d, e0, S(v0, e0) + d / v0), color=ABSO, stroke_width=4))
        self.p(psi.animate.set_value(0.0), rt=3.5)
        self.p(FadeIn(lV), FadeIn(tV), rt=0.6)
        def2 = mx(r"\text{pente en } V:\ \ \frac{P}{T}", WHITE, 40).move_to([3.9, 0.6, 0])
        self.p(FadeIn(def2), rt=0.5)
        self.dire("Regard aligné avec l'axe E : cette fois c'est E qui disparaît. Même point, même surface, et la pente est P/T.", lire=3.6)
        self.dire("Mettre un cadenas sur une variable, c'est couper la surface par un plan où cette variable ne bouge pas.", lire=3.4)
        self.p(FadeOut(lV), FadeOut(tV), rt=0.4)
        k0 = v0 * e0
        niv = always_redraw(lambda: courbe([pr(v, k0 / v) for v in np.linspace(k0 / 3.0, 3.0, 24)], NB, 6, 1))
        self.p(th.animate.set_value(90 * DEGREES), rt=3.5)
        self.p(FadeIn(niv), rt=0.6)
        tN = Line(pr(v0 - 0.8, e0 + 0.8), pr(v0 + 0.8, e0 - 0.8), color=ABSO, stroke_width=4)
        def3 = mx(r"\text{à } S \text{ fixée}:\ \ \frac{dE}{dV} = -P", WHITE, 40).move_to([3.9, -0.7, 0])
        self.p(Create(tN), FadeIn(def3), rt=0.7)
        self.dire("Vue de dessus : la ligne rose relie les états de même entropie, comme une courbe de niveau. Le piston lent la suit.", lire=3.8)
        self.dire("Elle descend : si V augmente, E doit diminuer. Sa pente est − P, l'énergie cédée par unité de volume gagné.", lire=3.8)
        self.vider()

    def differentielle(self):
        A = MathTex(r"dS = ", r"\frac{1}{T}\,dE", r"+", r"\frac{P}{T}\,dV", r"-", r"\frac{\mu}{T}\,dN", font_size=50).move_to([0, 1.7, 0])
        for i, c in ((0, NB), (1, EN), (3, KC)):
            A[i].set_color(c)
        self.p(Write(A), rt=1.4)
        self.dire("Si les trois boutons bougent un peu, chacun contribue pour sa pente multipliée par son pas. Les trois effets s'ajoutent.", lire=3.8)
        self.dire("Rien ne dit que l'un entraîne l'autre : ce n'est pas une chaîne de causes, mais une relation entre variations simultanées.", lire=3.8)
        B = MathTex(r"dE = ", r"T\,dS", r"-", r"P\,dV", r"+", r"\mu\,dN", font_size=54).move_to([0, -0.2, 0])
        for i, c in ((0, EN), (1, NB), (3, KC)):
            B[i].set_color(c)
        self.p(TransformFromCopy(A, B), rt=1.4)
        self.encadre(B)
        self.dire("On multiplie par T et on isole dE : c'est l'identité thermodynamique. Elle dit la même chose, vue depuis l'énergie.", lire=3.8)
        noms = [tx(s, 20, SOFT).move_to([B[i].get_x(), B.get_bottom()[1] - 0.5, 0]) for i, s in ((1, "chaleur"), (3, "travail"), (5, "matière"))]
        self.p(*[FadeIn(n) for n in noms], rt=0.6)
        self.dire("Pour une transformation lente : l'énergie reçue par chaleur, par travail, et celle qui accompagne les particules.", lire=3.6)
        self.dire("T, P et μ y sont trois prix : l'énergie associée à une unité d'entropie, de volume cédé, ou à une particule de plus.", lire=4.0)
        self.vider()

    def tableau_final(self):
        T = tableau([[r"\text{on pousse}", r"\text{sous cadenas}", r"\text{pente de } S", r"\text{un pas de plus}", r"\text{sens de l'échange}"],
                     [r"E", r"V,\ N", r"1/T", r"30 \to 40", r"\text{l'énergie va vers le plus petit } T"],
                     [r"V", r"E,\ N", r"P/T", r"30 \to 45", r"\text{le volume va vers le plus grand } P"],
                     [r"N", r"E,\ V", r"-\mu/T", r"30 \to 60", r"\text{les particules vont vers le plus petit } \mu"]], fs=34, pad_x=0.25, pad_y=0.26)
        ajuster(T, 13.0).move_to([0, 1.1, 0])
        for k, c in ((5, EN), (10, KC)):
            T[0][k].set_color(c)
        for k in (8, 13, 18):
            T[0][k].set_color(NB)
        self.p(FadeIn(T), rt=1.0)
        self.dire("Trois fois la même histoire. Dans chaque cas, la grandeur échangée va là où la pente de S est la plus raide.", lire=5.0)
        N = mx(r"dS_{\rm tot} = \left(\frac{1}{T_2}-\frac{1}{T_1}\right)dE + \left(\frac{P_2}{T_2}-\frac{P_1}{T_1}\right)dV - \left(\frac{\mu_2}{T_2}-\frac{\mu_1}{T_1}\right)dN\ \geq 0", WHITE, 34)
        N.move_to([0, -1.45, 0])
        self.p(FadeIn(N), rt=0.8)
        self.dire("Attention : V et N passent toujours avec de l'énergie. Les deux dernières lignes supposent donc les températures égales.", lire=4.2)
        self.dire("Ici 2 reçoit dE, dV et dN, cédés par 1. Si les T diffèrent, seule la somme doit être positive : P ou μ ne décident plus seuls.", lire=4.2)
        self.vider()

    def idees_fausses(self):
        L = [("T mesure l'énergie contenue dans un corps.", "T dit combien d'énergie coûte une unité d'entropie."),
             ("À l'équilibre, chaque corps a la même énergie.", "À l'équilibre, chaque corps a la même pente."),
             ("La pente en V se mesure en tirant un piston.", "Elle est à E fixée : on ouvre sur le vide."),
             ("Les particules vont vers le moins concentré.", "Elles vont vers le μ le plus bas."),
             ("μ est toujours négatif.", "Il est positif si une particule de plus gêne les autres.")]
        S = ["La température n'est pas une quantité d'énergie : un lac tiède en contient bien plus qu'une tasse brûlante.",
             "Deux corps de tailles différentes l'ont montré : 20 et 40 grains, mais une pente commune.",
             "Le piston lent suit une ligne d'entropie constante : il donne − P, mais par un autre chemin.",
             "C'est vrai si les deux régions sont de même nature, à même T. Les sites attractifs ont montré le contraire.",
             "Le signe se lit sur le compte des états : la pente de S en fonction de N peut changer de signe."]
        self.dire("Cinq idées à corriger avant de conclure.", lire=1.4)
        for i, (a, b) in enumerate(L):
            y = 2.35 - 0.98 * i
            ta = a_gauche(tx(a, 20, SOFT, w=5.9), -6.0, y)
            tb = a_gauche(tx(b, 20, WHITE, w=6.4), 0.2, y)
            croix = VGroup(*[Line([-6.45, y - 0.1 * q, 0], [-6.25, y + 0.1 * q, 0], color=ROUGE, stroke_width=5) for q in (-1, 1)])
            self.p(FadeIn(ta), rt=0.5)
            self.pause(0.6)
            self.p(Create(croix), FadeIn(tb), rt=0.6)
            self.dire(S[i], lire=3.2)
        self.vider()

    def retour(self):
        V = self.vignettes()
        self.p(*[FadeIn(v) for v in V], rt=0.8)
        self.dire("Revenons aux trois cloisons du début. Personne ne donnait de consigne aux particules.", lire=3.0)
        E = [mx(s, WHITE, 42).next_to(V[k][0], DOWN, buff=0.35) for k, s in enumerate([r"T_1 = T_2", r"P_1 = P_2", r"\mu_1 = \mu_2"])]
        for k, s in enumerate(["L'énergie passe tant qu'elle ouvre plus d'états d'un côté qu'elle n'en ferme de l'autre. Elle s'arrête à T égales.",
                               "Le volume passe tant qu'il ouvre plus d'états d'un côté. Il s'arrête à P égales.",
                               "Les particules passent, elles aussi, tant que le nombre total d'états augmente. Elles s'arrêtent à μ égaux."]):
            self.p(FadeIn(E[k]), rt=0.6)
            self.dire(s, lire=3.4)
        self.dire("Trois échanges, une seule règle : le système explore ses états au hasard, et finit là où il y en a le plus.", lire=4.0)
        self.vider()

    def a_retenir(self):
        self.retenir_pages([
            [(r"S = k\ln\Omega(E,V,N)", "Une seule fonction, qui compte les états accessibles.", NB),
             (r"\frac{1}{T} = \left(\frac{\partial S}{\partial E}\right)_{V,N}", "Froid : chaque joule reçu rapporte beaucoup d'entropie.", EN),
             (r"\frac{P}{T} = \left(\frac{\partial S}{\partial V}\right)_{E,N}", "La place ouvre des états. Même P que la force par unité de surface.", KC),
             (r"-\frac{\mu}{T} = \left(\frac{\partial S}{\partial N}\right)_{E,V}", "μ : énergie à fournir pour ajouter une particule à S fixée.", WHITE)],
            [(r"dE = T\,dS - P\,dV + \mu\,dN", "Les trois pentes réunies.", RES),
             (r"T_1=T_2,\ \ P_1=P_2,\ \ \mu_1=\mu_2", "À l'équilibre, ce qui s'échange librement a des pentes égales.", WHITE),
             (r"(\ \cdot\ )_{V,N}", "Une dérivée partielle est une expérience : dire ce qui est bloqué.", ABSO)]],
            "Pousser un bouton, bloquer les deux autres, compter les états.")
