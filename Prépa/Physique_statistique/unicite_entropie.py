# =====================================================================
#  PRÉPA – Physique statistique : unicité de l'entropie statistique (formule de Shannon).
#  (Diu et al., Éléments de physique statistique, complément I.G, § I.)
#  Vidéo autonome sous-titrée, sans son (charte 3B1B v2, style-3b1b.md), en 6 parties :
#  1. Le problème : objet caché dans des tiroirs, référence = information complète, information = baisse du manque.
#  2. Les 5 hypothèses (pastilles en haut d'écran, activées quand elles servent) : (i) certitude, (ii) symétrie et continuité,
#     (iii) tiroir vide, (iv) croissance de I(M), (v) additivité (tableau M × M', puis arbre tiroirs → boîtes, poids P_m).
#  3. Pourquoi le logarithme : I(6) = I(2) + I(3), questions oui/non (I(8) = 3 I(2)), contre-exemple Ω(M) (additif non croissant),
#     encadrement 2^m ≤ 3^n < 2^(m+1) (n = 1, 2, 5, 12, 53) → I(3)/I(2) = ln 3/ln 2 → I = λ ln M.
#  4. Cas général : 6 cases en tiroirs de 3, 2, 1 (1,011 λ des deux côtés), démonstration avec P = Q_m/Q, continuité.
#  5. Autres « entropies » : Hartley (viole (ii)), Gini-Simpson (viole (v)), Rényi (viole (v) par étapes : 0,944), Tsallis ;
#     leurs usages légitimes ailleurs. 6. λ = k_B ou 1/ln 2 (bits) ; à retenir.
#  Couleurs d'accent : probabilités (rose), information manquante (bleu), objets et ln (orange).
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
#  Unicité de l'entropie statistique (Diu, complément I.G, § I)
# =====================================================================
from math import floor, log

HYP = ["(i) certitude", "(ii) continuité, symétrie", "(iii) impossibles", "(iv) croissance", "(v) additivité"]


def objet(c=EN):
    return Star(n=5, outer_radius=0.13, inner_radius=0.06, stroke_width=0, fill_color=c, fill_opacity=1)


def commode(P, centre, w=1.7, hd=0.5, etiq=True, fs=22):
    """Commode : un tiroir par probabilité ; barre rose de longueur proportionnelle à P."""
    M = len(P)
    g = VGroup()
    for m, p in enumerate(P):
        y = centre[1] + hd * ((M - 1) / 2 - m)
        t = Rectangle(width=w, height=hd * 0.88, stroke_color=WHITE, stroke_width=2, fill_color="#2A2F38", fill_opacity=1).move_to([centre[0], y, 0])
        poignee = Line([centre[0] - 0.12, y + hd * 0.25, 0], [centre[0] + 0.12, y + hd * 0.25, 0], color=SOFT, stroke_width=3)
        barre = Rectangle(width=max(w * 0.86 * p, 0.001), height=hd * 0.22, stroke_width=0, fill_color=NB, fill_opacity=0.9)
        barre.move_to([centre[0] - w * 0.43, y - hd * 0.12, 0], aligned_edge=LEFT)
        tiroir = VGroup(t, poignee, barre)
        if etiq:
            tiroir.add(mx(p if isinstance(p, str) else _nb(round(p, 3)), NB, fs).next_to(t, RIGHT, buff=0.15))
        g.add(tiroir)
    return g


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


class EntropieUnique(Base, Scene):
    TITRE = "Prépa · Physique statistique · Unicité de l'entropie"

    def construct(self):
        self.demarrer()
        self.hyp = None
        self.probleme()
        self.hypotheses()
        self.logarithme()
        self.cas_general()
        self.autres()
        self.lambda_bits()
        self.partie("À retenir")
        self.vider()
        self.retenir_pages(
            [
                [
                    (r"S(0,\dots,1,\dots,0)=0", "(i) certitude : rien ne manque", WHITE),
                    (r"S\ \text{continue, symétrique}", "(ii) ; (iii) un événement impossible n'ajoute rien", WHITE),
                    (r"I(M)\nearrow", "(iv) plus de cas équiprobables, plus d'information manquante", WHITE),
                    (r"S=S(P_m)+\sum_m P_m\,S(P_{m'|m})", "(v) l'information manquante s'additionne par étapes", KC),
                ],
                [
                    (r"I(MM')=I(M)+I(M')", "(v) : un produit devient une somme", KC),
                    (r"I(M)=\lambda\ln M", "(iv) en plus : l'encadrement force le logarithme", KC),
                    (r"S=-\lambda\sum_m P_m\ln P_m", "Shannon : la seule fonction compatible avec (i) à (v)", NB),
                    (r"\text{Rényi, Tsallis, Gini...}", "violent (v) ou (ii) : elles mesurent autre chose", WHITE),
                    (r"\lambda=k_B\ \text{ou}\ 1/\ln 2", "physique statistique, ou bits", WHITE),
                ],
            ],
            "L'entropie statistique n'est pas un choix arbitraire : c'est la seule mesure cohérente de l'information manquante.",
        )

    # ---------------- pastilles des hypothèses ----------------
    def creer_hyp(self):
        g = VGroup()
        for s in HYP:
            t = Text(s, font_size=17, color="#E6E8EB")
            r = RoundedRectangle(corner_radius=0.1, width=t.width + 0.3, height=t.height + 0.22, stroke_width=0, fill_color="#2A2F38", fill_opacity=1)
            g.add(VGroup(r, t.move_to(r)))
        g.arrange(RIGHT, buff=0.15)
        ajuster(g, 12.8)
        g.move_to([0, 2.72, 0])
        self.hyp = g
        return g

    def activer(self, ks, rt=0.6):
        anims = []
        for k, c in enumerate(self.hyp):
            if k in ks:
                anims += [c[0].animate.set_stroke(ABSO, width=2.5, opacity=1).set_fill(opacity=1), c[1].animate.set_opacity(1)]
            else:
                anims += [c[0].animate.set_stroke(width=0, opacity=0).set_fill(opacity=0.5), c[1].animate.set_opacity(0.45)]
        self.p(*anims, rt=rt)

    def vider_h(self, rt=0.8):
        self.vider(rt=rt, garder=(self.hyp,) if self.hyp is not None else ())

    # =================================================================
    #  1. Le problème
    # =================================================================
    def probleme(self):
        self.partie("1 · Le problème")
        C = np.array([-3.6, 0.2, 0.0])
        Cm = commode([0.25] * 4, C, w=2.4, hd=0.75, etiq=False)
        self.p(LaggedStart(*[FadeIn(t, shift=UP * 0.1) for t in Cm], lag_ratio=0.15), rt=1.2)
        q = [mx("?", WHITE, 40).move_to(t[0]) for t in Cm]
        self.p(*[FadeIn(x) for x in q], rt=0.5)
        self.dire("On cherche un objet. On sait seulement qu'il est dans l'un des 4 tiroirs de la commode.", lire=2.0)
        self.dire("Cette information n'est pas nulle (on a écarté le reste de la maison), mais elle est incomplète : il manque de l'information.", lire=2.4)
        ref = tx("Référence : l'information complète\n(on sait quel tiroir contient l'objet)", 22, WHITE).move_to([3.2, 1.4, 0])
        self.p(FadeIn(ref), rt=0.6)
        self.dire("Pour chiffrer ce qui manque, on part d'une référence : la situation où l'information serait complète.", lire=2.2)
        croix = VGroup(Line(Cm[0][0].get_corner(UL), Cm[0][0].get_corner(DR), color=ROUGE, stroke_width=4),
                       Line(Cm[0][0].get_corner(DL), Cm[0][0].get_corner(UR), color=ROUGE, stroke_width=4))
        self.p(FadeOut(q[0]), Create(croix), rt=0.8)
        f = tx("information apportée = manque avant − manque après", 22, KC).move_to([3.2, 0.0, 0])
        ajuster(f, 6.4)
        self.p(FadeIn(f), rt=0.6)
        self.dire("On ouvre un tiroir : il est vide. On a quand même appris quelque chose : il ne reste que 3 tiroirs. L'information gagnée = la baisse du manque.", lire=2.8)
        self.sortir(*q[1:], croix, rt=0.4)
        P = [0.4, 0.3, 0.2, 0.1]
        Cm2 = commode(P, C, w=2.4, hd=0.75)
        self.p(ReplacementTransform(Cm, Cm2), rt=1.2)
        fS = mx(r"S(P_1, P_2, \dots, P_M)\ ?", NB, 46).move_to([3.2, -1.2, 0])
        self.p(Write(fS), rt=1.0)
        self.dire("En général, chaque tiroir m a une probabilité $P_m$ (barres roses). On cherche une fonction S de ces probabilités qui mesure le manque.", lire=2.6)
        self.dire("Shannon (1948) a montré qu'il n'en existe qu'une, dès qu'on lui impose quelques propriétés naturelles. Prenons-les une à une.", lire=2.6)
        self.vider()

    # =================================================================
    #  2. Les hypothèses
    # =================================================================
    def hypotheses(self):
        self.partie("2 · Les hypothèses")
        H = self.creer_hyp()
        self.p(LaggedStart(*[FadeIn(c, shift=DOWN * 0.1) for c in H], lag_ratio=0.15), rt=1.2)
        self.dire("Cinq hypothèses, résumées en haut de l'écran. Elles resteront là : on verra où chacune sert.", lire=2.0)
        C = np.array([-3.6, -0.1, 0.0])
        # (i)
        self.activer([0])
        c1 = commode([0, 1, 0, 0], C, w=2.4, hd=0.7)
        ob = objet().move_to(c1[1][0].get_center() + LEFT * 0.7)
        f1 = mx(r"S(0, \dots, 0, 1, 0, \dots, 0) = 0", WHITE, 42).move_to([3.0, 0.4, 0])
        self.p(FadeIn(c1), FadeIn(ob), Write(f1), rt=1.0)
        self.dire("(i) Si l'un des événements est certain (probabilité 1), l'information est complète : rien ne manque, S = 0. C'est la référence.", lire=2.6)
        self.vider_h()
        # (ii)
        self.activer([1])
        c2 = commode([0.5, 0.3, 0.2], C, w=2.4, hd=0.8)
        f2 = mx(r"S(P_2, P_1, P_3) = S(P_1, P_2, P_3)", WHITE, 40).move_to([3.0, 1.3, 0])
        self.p(FadeIn(c2), Write(f2), rt=1.0)
        self.p(c2[0].animate.move_to(c2[1].get_center()), c2[1].animate.move_to(c2[0].get_center()), rt=1.2)
        self.dire("(ii) Symétrie : renuméroter les tiroirs ne change pas ce qu'on ignore. S est aussi positive (ou nulle).", lire=2.2)
        rp = repere((0, 1, 0.5), (0, 1, 0.5), 3.6, 1.6, [3.0, -1.0, 0], r"p", r"S(p,1-p)", xnums=[0, 0.5, 1], ynums=[], xticks=[0.5, 1], yticks=[], fs=18)
        ax = rp[0]
        cour = ax.plot(lambda p: 0.85 * (4 * p * (1 - p)) ** 0.8, x_range=[0, 1], color=SOFT, stroke_width=3)
        cour.set_stroke(opacity=0.8)
        lq = contour(tx("forme encore inconnue", 16, SOFT)).next_to(ax.c2p(0.5, 0.85), UP, buff=0.08)
        pt = ValueTracker(0.2)
        pl = always_redraw(lambda: point_lumineux(NB, r=0.06, halo=0.35).move_to(ax.c2p(pt.get_value(), 0.85 * (4 * pt.get_value() * (1 - pt.get_value())) ** 0.8)))
        self.p(FadeIn(rp), Create(cour), FadeIn(lq), FadeIn(pl), rt=1.0)
        self.p(pt.animate.set_value(0.35), rt=2.5)
        self.dire("Continuité : une petite variation des probabilités ne change S que d'un petit peu, sans saut. (La forme de la courbe reste à trouver.)",
                  lire=2.6)
        self.vider_h()
        # (iii)
        self.activer([2])
        c3 = commode([0.5, 0.3, 0.2], C + UP * 0.3, w=2.4, hd=0.7)
        f3 = mx(r"S(P_1, \dots, P_M, 0) = S(P_1, \dots, P_M)", WHITE, 38).move_to([3.0, 0.4, 0])
        self.p(FadeIn(c3), Write(f3), rt=1.0)
        nouveau = commode([0], [C[0], -1.2, 0], w=2.4, hd=0.7)
        self.p(FadeIn(nouveau, shift=UP * 0.2), rt=0.8)
        self.dire("(iii) Ajouter un tiroir dont on sait qu'il est vide (probabilité 0) ne change rien à la situation : S ne doit pas changer.", lire=2.4)
        self.vider_h()
        # (iv)
        self.activer([3])
        cs = VGroup(*[commode([1 / M] * M, [-5.4 + 1.55 * i, -0.1, 0], w=1.2, hd=0.45, etiq=False) for i, M in enumerate((2, 3, 4))])
        lab = VGroup(*[mx(r"I(%d)" % M, WHITE, 32).next_to(cs[i], DOWN, buff=0.2) for i, M in enumerate((2, 3, 4))])
        self.p(FadeIn(cs), FadeIn(lab), rt=1.0)
        f4 = VGroup(mx(r"I(M) = S\!\left(\tfrac{1}{M},\dots,\tfrac{1}{M}\right)", WHITE, 38), mx(r"I(M)\ \text{croît avec}\ M", WHITE, 38))
        f4.arrange(DOWN, buff=0.4).move_to([3.0, 0.2, 0])
        self.p(Write(f4), rt=1.0)
        self.dire("(iv) Avec M tiroirs équiprobables, on note I(M) le manque d'information. Plus il y a de tiroirs, plus il manque d'information.", lire=2.6)
        self.vider_h()
        # (v) cas indépendant : tableau M × M'
        self.activer([4])
        self.dire("(v) L'additivité, l'hypothèse décisive. D'abord deux recherches indépendantes : un objet dans 2 tiroirs, un autre dans 3 boîtes.", lire=2.6)
        x0, y0, dx, dy = -4.6, 1.2, 1.0, 0.8
        ligne = VGroup(*[mx(r"P'_{%d}" % (j + 1), KC, 28).move_to([x0 + dx * (j + 1), y0 + 0.65, 0]) for j in range(3)])
        colonne = VGroup(*[mx(r"P_{%d}" % (i + 1), NB, 28).move_to([x0 - 0.1, y0 - dy * i, 0]) for i in range(2)])
        cases = VGroup(*[VGroup(Rectangle(width=dx * 0.92, height=dy * 0.85, stroke_color=SOFT, stroke_width=1.5),
                                mx(r"P_{%d}P'_{%d}" % (i + 1, j + 1), WHITE, 24)).move_to([x0 + dx * (j + 1), y0 - dy * i, 0])
                         for i in range(2) for j in range(3)])
        for c_ in cases:
            c_[1].move_to(c_[0])
        self.p(FadeIn(ligne), FadeIn(colonne), rt=0.6)
        self.p(LaggedStart(*[FadeIn(c_) for c_ in cases], lag_ratio=0.1), rt=1.2)
        f5 = mx(r"S(\{P_mP'_{m'}\}) = S(\{P_m\}) + S(\{P'_{m'}\})", WHITE, 38).move_to([2.9, 0.75, 0])
        ajuster(f5, 6.6)
        self.p(Write(f5), rt=1.0)
        self.dire("Les 2 × 3 = 6 couples ont les probabilités $P_mP'_{m'}$. Ce qui manque sur le couple doit être la somme de ce qui manque sur chacun.", lire=2.8)
        self.vider_h()
        # (v) forme générale : tiroirs puis boîtes
        R = np.array([-5.2, 0.0, 0.0])
        tiroirs = [np.array([-3.4, 1.2, 0]), np.array([-3.4, -0.1, 0]), np.array([-3.4, -1.4, 0])]
        boites = [[np.array([-1.6, 1.65, 0]), np.array([-1.6, 1.2, 0]), np.array([-1.6, 0.75, 0])],
                  [np.array([-1.6, 0.15, 0]), np.array([-1.6, -0.35, 0])], [np.array([-1.6, -1.4, 0])]]
        racine = Dot(R, radius=0.08, color=WHITE)
        a1 = VGroup(*[Line(R, t, color=NB, stroke_width=3) for t in tiroirs])
        n1 = VGroup(*[Dot(t, radius=0.07, color=NB) for t in tiroirs])
        l1 = VGroup(*[contour(mx(r"P_{%d}" % (i + 1), NB, 26)).next_to(Line(R, t).get_center(), UP, buff=0.05) for i, t in enumerate(tiroirs)])
        a2 = VGroup(*[Line(tiroirs[i], b, color=KC, stroke_width=2.5) for i in range(3) for b in boites[i]])
        n2 = VGroup(*[Dot(b, radius=0.05, color=KC) for i in range(3) for b in boites[i]])
        l2 = VGroup(*[contour(mx(r"P_{m'|%d}" % (i + 1), KC, 22)).next_to(boites[i][0], RIGHT, buff=0.15) for i in range(3)])
        tt = VGroup(tx("tiroirs", 18, NB).next_to(tiroirs[0], UP, buff=0.55), tx("boîtes", 18, KC).next_to(boites[0][0], UP, buff=0.2))
        self.p(FadeIn(racine), Create(a1), FadeIn(n1), FadeIn(l1), FadeIn(tt[0]), rt=1.0)
        self.p(Create(a2), FadeIn(n2), FadeIn(l2), FadeIn(tt[1]), rt=1.0)
        self.dire("Forme générale : l'objet est dans un tiroir m (probabilité $P_m$), puis, dans ce tiroir, dans une boîte m' (probabilité $P_{m'|m}$).",
                  lire=2.8)
        g1 = mx(r"S(\{P_m\,P_{m'|m}\}) = S(\{P_m\}) + \sum_m P_m\,S(\{P_{m'|m}\})", WHITE, 34).move_to([3.3, 1.3, 0])
        ajuster(g1, 6.4)
        self.p(Write(g1), rt=1.2)
        self.encadre(g1)
        self.dire("Ce qui manque au total = ce qui manque sur le tiroir + ce qui manque sur la boîte, une fois le tiroir connu, en moyenne sur les tiroirs.", lire=2.8)
        g2 = VGroup(txm("Pourquoi le poids $P_m$ ?", 22, ABSO),
                    txm("$P_m = 0$ : tiroir impossible, ne compte pas (iii)", 20, WHITE),
                    txm("$P_m = 1$ : tiroir certain, compte en entier", 20, WHITE),
                    txm("cas indépendant : il faut $\\sum_m f(P_m) = 1$, donc $f(P) = P$", 20, WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        ajuster(g2, 6.0)
        g2.move_to([3.3, -0.9, 0])
        self.p(FadeIn(g2[0]), rt=0.4)
        for k in (1, 2, 3):
            self.p(FadeIn(g2[k], shift=UP * 0.1), rt=0.5)
            self.pause(1.6)
        self.dire("Un poids f($P_m$) devrait valoir 0 si le tiroir est impossible, 1 s'il est certain, et redonner le cas indépendant : seul f(P) = P convient.",
                  lire=2.8)
        self.vider_h()

    # =================================================================
    #  3. Pourquoi le logarithme
    # =================================================================
    def logarithme(self):
        self.partie("3 · Pourquoi le logarithme")
        self.activer([3, 4])
        # 6 = 2 × 3
        cel = VGroup(*[Square(0.55, stroke_color=WHITE, stroke_width=2).set_fill(NB, 0.25).move_to([-5.2 + 0.62 * j, 1.3 - 0.62 * i, 0])
                       for i in range(2) for j in range(3)])
        self.p(FadeIn(cel), rt=0.6)
        g = VGroup(SurroundingRectangle(cel[0:3], color=KC, buff=0.06, stroke_width=2), SurroundingRectangle(cel[3:6], color=KC, buff=0.06, stroke_width=2))
        self.p(Create(g), rt=0.6)
        f1 = mx(r"I(6) = I(2) + \tfrac{1}{2}I(3) + \tfrac{1}{2}I(3) = I(2) + I(3)", WHITE, 36).move_to([2.5, 1.3, 0])
        ajuster(f1, 7.6)
        self.p(Write(f1), rt=1.0)
        self.dire("6 cas équiprobables = choisir une ligne parmi 2, puis une case parmi 3. Avec (v) : I(6) = I(2) + I(3).", lire=2.4)
        f2 = mx(r"I(M\,M') = I(M) + I(M')", KC, 50).move_to([0.6, 0.1, 0])
        self.p(Write(f2), rt=1.0)
        self.encadre(f2)
        self.dire("En général, I transforme un produit en somme. C'est la propriété du logarithme… mais est-ce forcément lui ? C'est toute la question.", lire=2.6)
        self.vider_h()
        # puissances de 2 : questions oui/non
        C8 = commode([1 / 8] * 8, [-4.2, -0.15, 0], w=2.2, hd=0.42, etiq=False)
        self.p(FadeIn(C8), rt=0.6)
        ob = objet().move_to(C8[5][0].get_center() + LEFT * 0.7)
        self.p(FadeIn(ob), rt=0.3)
        quest = ["Dans les 4 du haut ? non", "Dans les 2 du haut restants ? oui", "Dans le premier des 2 ? non"]
        restes = [(4, 8), (4, 6), (5, 6)]
        lq = VGroup()
        for k, (q, (a_, b_)) in enumerate(zip(quest, restes)):
            t = tx(q, 22, WHITE).move_to([1.6, 1.5 - 0.6 * k, 0]).align_to([-1.6, 0, 0], LEFT)
            lq.add(t)
            self.p(FadeIn(t), *[C8[i].animate.set_opacity(0.2) for i in range(8) if not (a_ <= i < b_)], rt=0.8)
            self.pause(0.6)
        f3 = mx(r"I(8) = 3\,I(2),\qquad I(2^n) = n\,I(2)", KC, 44).move_to([1.6, -0.9, 0])
        self.p(Write(f3), rt=1.0)
        self.dire("Parmi 8 tiroirs, 3 questions oui/non suffisent : I(8) = I(2 × 2 × 2) = 3 I(2). I compte le nombre de questions binaires.", lire=2.6)
        self.vider_h()
        # le contre-exemple : nombre de facteurs premiers
        self.activer([4])
        lignes = [[r"M"] + [str(M) for M in range(1, 9)], [r"\Omega(M)"] + [str(v) for v in (0, 1, 1, 2, 1, 2, 1, 3)],
                  [r"\ln M"] + ["0", "0{,}69", "1{,}10", "1{,}39", "1{,}61", "1{,}79", "1{,}95", "2{,}08"]]
        tab = tableau(lignes, fs=28).move_to([0, 1.2, 0])
        ajuster(tab, 12.4)
        self.p(FadeIn(tab), rt=1.0)
        self.dire("Contre-exemple : Ω(M), le nombre de facteurs premiers de M (6 = 2 × 3 en a 2, 8 = 2 × 2 × 2 en a 3). Lui aussi change les produits en sommes.",
                  lire=2.8)
        c45 = VGroup(SurroundingRectangle(tab[0][13], color=ROUGE, buff=0.08, stroke_width=2.5), SurroundingRectangle(tab[0][14], color=ROUGE, buff=0.08, stroke_width=2.5))
        self.p(Create(c45), rt=0.6)
        self.activer([3, 4])
        self.dire("Mais Ω(4) = 2 > Ω(5) = 1 : il ne croît pas. L'additivité seule ne suffit pas. C'est (iv), la croissance, qui va forcer le logarithme.", lire=2.8)
        self.vider_h()
        # l'encadrement
        t1 = mx(r"2^m \leq 3^n < 2^{m+1}", WHITE, 40)
        t2 = mx(r"\overset{\text{(iv)}}{\Longrightarrow}\ m\,I(2) \leq n\,I(3) < (m+1)\,I(2)", WHITE, 38)
        t3 = mx(r"\frac{m}{n} \leq \frac{I(3)}{I(2)} < \frac{m+1}{n}", KC, 42)
        col = VGroup(t1, t2, t3).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([-3.0, 0.7, 0])
        ajuster(col, 6.6)
        self.p(Write(t1), rt=0.8)
        self.dire("Comparons 3 et 2. Pour tout entier n, la puissance $3^n$ tombe entre deux puissances de 2 consécutives : $2^m \\leq 3^n < 2^{m+1}$.", lire=2.6)
        self.p(Write(t2), rt=1.0)
        self.dire("I est croissante (iv) et $I(2^m) = m\\,I(2)$, $I(3^n) = n\\,I(3)$ : on encadre $n\\,I(3)$ entre $m\\,I(2)$ et $(m+1)\\,I(2)$.", lire=2.8)
        self.p(Write(t3), rt=1.0)
        # axe des rapports
        X0, X1, Y = 0.6, 6.2, -1.15
        xr = lambda v: X0 + (X1 - X0) * (v - 1.0)
        axe = fleche([X0 - 0.1, Y, 0], [X1 + 0.3, Y, 0], GRILLE, 2.5, 0.16)
        gr = VGroup(*[Line([xr(v), Y - 0.07, 0], [xr(v), Y + 0.07, 0], color=GRILLE, stroke_width=2) for v in (1.0, 1.25, 1.5, 1.75, 2.0)])
        nums = VGroup(*[mx(_nb(v), SOFT, 22).next_to([xr(v), Y, 0], DOWN, buff=0.12) for v in (1.0, 1.5, 2.0)])
        self.p(GrowArrow(axe), FadeIn(gr), FadeIn(nums), rt=0.6)
        ln32 = log(3) / log(2)
        pln = Dot([xr(ln32), Y, 0], radius=0.07, color=EN)
        lln = contour(mx(r"\tfrac{\ln 3}{\ln 2} = 1{,}585", EN, 26)).next_to(pln, DOWN, buff=0.45)
        intervalle = Rectangle(width=xr(2.0) - xr(1.0), height=0.4, stroke_color=ABSO, stroke_width=2.5, fill_color=ABSO, fill_opacity=0.12)
        intervalle.move_to([(xr(1.0) + xr(2.0)) / 2, Y, 0])
        lq = contour(mx(r"\tfrac{I(3)}{I(2)}\ \text{est ici}", ABSO, 24)).next_to(intervalle, UP, buff=0.1)
        ligne_n = mx(r"n = 1 :\ 2^1 \leq 3 < 2^2", WHITE, 34).move_to([3.4, 1.3, 0])
        self.p(FadeIn(intervalle), FadeIn(lq), FadeIn(ligne_n), rt=0.8)
        for n in (2, 5, 12, 53):
            m = floor(n * ln32)
            nv = Rectangle(width=max(xr((m + 1) / n) - xr(m / n), 0.02), height=0.4, stroke_color=ABSO, stroke_width=2.5, fill_color=ABSO, fill_opacity=0.12)
            nv.move_to([(xr(m / n) + xr((m + 1) / n)) / 2, Y, 0])
            nl = mx(r"n = %d :\ 2^{%d} \leq 3^{%d} < 2^{%d}" % (n, m, n, m + 1), WHITE, 34).move_to(ligne_n)
            nlq = contour(mx(r"\tfrac{I(3)}{I(2)}\ \text{est ici}", ABSO, 24)).next_to(nv, UP, buff=0.1)
            self.p(Transform(intervalle, nv), Transform(ligne_n, nl), Transform(lq, nlq), rt=1.4)
            self.pause(1.4)
        self.p(FadeIn(pln), FadeIn(lln), rt=0.6)
        self.dire("Plus n est grand, plus la fenêtre se resserre : elle a une largeur 1/n. Or ln est elle aussi croissante et additive : ln 3/ln 2 est dans la même fenêtre.",
                  lire=2.9)
        self.dire("Deux nombres dans une fenêtre aussi petite qu'on veut sont égaux : I(3)/I(2) = ln 3/ln 2. Et de même pour n'importe quels entiers.", lire=2.6)
        self.vider_h()
        f4 = mx(r"\frac{I(M)}{\ln M} = \frac{I(2)}{\ln 2} = \lambda", WHITE, 46)
        f5 = mx(r"I(M) = \lambda\,\ln M", KC, 64)
        VGroup(f4, f5).arrange(DOWN, buff=0.7).move_to([0, 0.2, 0])
        self.p(Write(f4), rt=1.0)
        self.p(Write(f5), rt=1.0)
        self.encadre(f5)
        self.briller(f5)
        self.dire("Le rapport I(M)/ln M est le même pour tous les entiers : I(M) = λ ln M, avec λ > 0 car I est positive et croissante. Le logarithme est forcé.",
                  lire=2.8)
        self.dire("Ce qui l'impose : (v) transforme les produits en sommes, et (iv) interdit les fonctions additives « en dents de scie » comme Ω.", lire=2.6)
        self.vider_h()

    # =================================================================
    #  4. Le cas général : formule de Shannon
    # =================================================================
    def cas_general(self):
        self.partie("4 · Le cas général")
        self.activer([4])
        cel = VGroup(*[Square(0.6, stroke_color=WHITE, stroke_width=2).set_fill(NB, 0.25).move_to([-5.4 + 0.7 * j, 1.6, 0]) for j in range(6)])
        self.p(FadeIn(cel), rt=0.6)
        grp = VGroup(SurroundingRectangle(cel[0:3], color=KC, buff=0.07, stroke_width=2.5), SurroundingRectangle(cel[3:5], color=KC, buff=0.07, stroke_width=2.5),
                     SurroundingRectangle(cel[5:6], color=KC, buff=0.07, stroke_width=2.5))
        lp = VGroup(*[mx(s, NB, 30).next_to(grp[i], DOWN, buff=0.15) for i, s in enumerate((r"\tfrac{3}{6}", r"\tfrac{2}{6}", r"\tfrac{1}{6}"))])
        self.p(Create(grp), FadeIn(lp), rt=1.0)
        self.dire("Des probabilités quelconques, par exemple 1/2, 1/3, 1/6 : imaginons 6 cases équiprobables, rangées en tiroirs de 3, 2 et 1 cases.", lire=2.6)
        e1 = mx(r"I(6) = S\!\left(\tfrac{1}{2},\tfrac{1}{3},\tfrac{1}{6}\right) + \tfrac{1}{2}I(3) + \tfrac{1}{3}I(2) + \tfrac{1}{6}I(1)", WHITE, 34)
        e2 = mx(r"S = \lambda\left(\ln 6 - \tfrac{1}{2}\ln 3 - \tfrac{1}{3}\ln 2\right) = 1{,}011\,\lambda", WHITE, 36)
        e3 = mx(r"-\lambda\left(\tfrac{1}{2}\ln\tfrac{1}{2} + \tfrac{1}{3}\ln\tfrac{1}{3} + \tfrac{1}{6}\ln\tfrac{1}{6}\right) = 1{,}011\,\lambda", NB, 36)
        col = VGroup(e1, e2, e3).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        ajuster(col, 12.4)
        col.move_to([0, -1.0, 0])
        self.p(Write(e1), rt=1.2)
        self.dire("Tirer une case parmi 6 = choisir le tiroir, puis une case dans le tiroir. La règle (v) relie I(6) à la fonction S cherchée.", lire=2.6)
        self.p(Write(e2), rt=1.0)
        self.dire("Avec I = λ ln M, on en tire S : 1,011 λ.", lire=1.6)
        self.p(Write(e3), rt=1.0)
        self.briller(e3)
        self.dire("Et $-\\lambda\\sum P_m\\ln P_m$ donne exactement la même valeur. Ce n'est pas un hasard : le calcul se fait pour toute distribution.", lire=2.6)
        self.vider_h()
        g1 = mx(r"P_m = \frac{Q_m}{Q}\quad(\text{nombres rationnels})", WHITE, 40)
        g2 = mx(r"\lambda\ln Q = S(\{P_m\}) + \sum_m P_m\,\lambda\ln Q_m", WHITE, 40)
        g3 = mx(r"S(\{P_m\}) = -\lambda\sum_m P_m\ln\frac{Q_m}{Q} = -\lambda\sum_m P_m\ln P_m", NB, 42)
        col = VGroup(g1, g2, g3).arrange(DOWN, buff=0.6).move_to([0, 0.2, 0])
        ajuster(col, 12.4)
        self.p(Write(g1), rt=1.0)
        self.dire("En général : on écrit les probabilités avec un même dénominateur Q, et on range Q cases équiprobables en tiroirs de $Q_m$ cases.", lire=2.6)
        self.p(Write(g2), rt=1.0)
        self.dire("La règle (v) donne cette égalité (même raisonnement que l'exemple).", lire=1.6)
        self.p(Write(g3), rt=1.0)
        self.encadre(g3)
        self.briller(g3)
        self.dire("On isole S : c'est la formule de Shannon. Elle est obtenue, pas choisie.", lire=2.0)
        self.activer([1, 4])
        self.dire("Et si les $P_m$ sont irrationnels ? On les approche d'aussi près qu'on veut par des rationnels ; S étant continue (ii), la formule reste vraie.",
                  lire=2.8)
        self.vider_h()

    # =================================================================
    #  5. Les autres « entropies »
    # =================================================================
    def autres(self):
        self.partie("5 · Et les autres fonctions ?")
        self.activer([0, 1, 2, 3, 4])
        rp = repere((0, 1, 0.5), (0, 1.1, 0.5), 5.0, 2.6, [-3.0, 0.2, 0], r"p", r"S(p,1-p)", xnums=[0, 0.5, 1], ynums=[0.5, 1], xticks=[0.5, 1],
                    yticks=[0.5, 1], fs=18)
        ax = rp[0]
        sh = lambda p: -(p * log(p) + (1 - p) * log(1 - p)) / log(2) if 0 < p < 1 else 0
        gi = lambda p: 2 * (1 - p * p - (1 - p) ** 2)
        re = lambda p: -log(p * p + (1 - p) ** 2) / log(2)
        cs = VGroup(ax.plot(sh, x_range=[0.0005, 0.9995], color=NB, stroke_width=4), ax.plot(gi, x_range=[0, 1], color=KC, stroke_width=3),
                    ax.plot(re, x_range=[0, 1], color=EN, stroke_width=3))
        leg = VGroup(row(Line(ORIGIN, RIGHT * 0.4, color=NB, stroke_width=4), tx("Shannon", 18, WHITE), buff=0.12),
                     row(Line(ORIGIN, RIGHT * 0.4, color=KC, stroke_width=3), tx("Gini-Simpson", 18, WHITE), buff=0.12),
                     row(Line(ORIGIN, RIGHT * 0.4, color=EN, stroke_width=3), tx("Rényi (α = 2)", 18, WHITE), buff=0.12)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        leg.move_to([2.6, 0.5, 0])
        self.p(FadeIn(rp), LaggedStart(*[Create(c) for c in cs], lag_ratio=0.4), FadeIn(leg), rt=2.0)
        self.dire("D'autres « entropies » ont été proposées. Pour deux événements, elles se ressemblent : nulles à la certitude, symétriques, maximales à p = 1/2.",
                  lire=2.8)
        self.dire("Elles respectent (i), (iii), (iv)… La différence est ailleurs. Passons-les en revue.", lire=2.0)
        self.vider_h()
        cas = [
            ("Hartley (1928)", r"S_H = \ln(\text{nombre de cas possibles})", r"S_H(0{,}999\,;\,0{,}001) = \ln 2,\quad S_H(1\,;\,0) = 0",
             "Elle ignore les probabilités : un cas presque impossible compte autant qu'un cas probable. Elle saute brutalement : (ii) est violée.", [1]),
            ("Gini-Simpson", r"G = 1 - \sum_m P_m^2", r"\text{deux pièces : } G = 0{,}5\ \text{chacune},\ 0{,}75\ \text{ensemble}\ (\neq 1)",
             "Deux pièces indépendantes : 0,75 au lieu de 0,5 + 0,5. Elle n'est pas additive : (v) est violée, même dans sa forme simple.", [4]),
            ("Rényi (1961)", r"H_\alpha = \frac{1}{1-\alpha}\ln\sum_m P_m^{\alpha}", r"H_2\!\left(\tfrac12,\tfrac13,\tfrac16\right) = 0{,}944\ \neq\ 1{,}011\ \text{(exigé par (v))}",
             "Additive pour des systèmes indépendants, mais pas par étapes : sur l'exemple des tiroirs, 0,944 au lieu de 1,011. (v) est violée.", [4]),
            ("Tsallis (1988)", r"S_q = \frac{1 - \sum_m P_m^{q}}{q-1}", r"S_q(A,B) = S_q(A) + S_q(B) + (1-q)\,S_q(A)\,S_q(B)",
             "Le terme croisé (1 − q)S(A)S(B) casse l'additivité : (v) est violée. Pour q = 2, c'est Gini-Simpson.", [4]),
        ]
        for nom, formule, test, texte, viol in cas:
            t = tx(nom, 30, WHITE, bold=True).move_to([0, 1.75, 0])
            f = mx(formule, WHITE, 44).move_to([0, 0.75, 0])
            e = mx(test, WHITE, 34).move_to([0, -0.45, 0])
            ajuster(e, 12.4)
            self.p(FadeIn(t), Write(f), rt=1.0)
            self.p(Write(e), rt=1.0)
            k = viol[0]
            cr = VGroup(Line(self.hyp[k].get_corner(DL), self.hyp[k].get_corner(UR), color=ROUGE, stroke_width=4),
                        Line(self.hyp[k].get_corner(UL), self.hyp[k].get_corner(DR), color=ROUGE, stroke_width=4))
            self.p(Create(cr), rt=0.6)
            self.dire(texte, lire=2.8)
            self.sortir(t, f, e, cr, rt=0.5)
        self.dire("Rényi et Tsallis redonnent Shannon quand α ou q tend vers 1. Ces fonctions ne sont pas « fausses » : elles servent ailleurs.", lire=2.6)
        usages = VGroup(tx("Gini-Simpson : diversité des espèces (écologie), « impureté » (apprentissage automatique)", 20, WHITE),
                        tx("Rényi : information quantique, dimensions fractales", 20, WHITE),
                        tx("Tsallis : proposée pour des systèmes à interactions de longue portée", 20, WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        ajuster(usages, 12.4)
        usages.move_to([0, 0.6, 0])
        self.p(LaggedStart(*[FadeIn(u, shift=UP * 0.1) for u in usages], lag_ratio=0.4), rt=1.6)
        self.dire("Mais elles ne mesurent pas un manque d'information qui s'additionne quand on l'acquiert par étapes : c'est exactement ce qu'exige (v).", lire=2.8)
        self.dire("L'unicité est donc un théorème relatif aux hypothèses : abandonner (v), c'est changer de question, pas trouver une autre réponse.", lire=2.6)
        self.vider_h()

    # =================================================================
    #  6. Le facteur λ
    # =================================================================
    def lambda_bits(self):
        self.partie("6 · Le facteur λ")
        g1 = mx(r"\lambda = k_B = 1{,}38\times10^{-23}\ \mathrm{J\cdot K^{-1}}", WHITE, 42)
        g2 = mx(r"\lambda = \frac{1}{\ln 2}\ :\ S\ \text{en bits}", WHITE, 42)
        g3 = VGroup(mx(r"\text{pile ou face : } I(2) = 1\ \text{bit}", KC, 36), mx(r"\text{un dé : } I(6) = \frac{\ln 6}{\ln 2} \approx 2{,}58\ \text{bits}", KC, 36),
                    mx(r"\text{8 tiroirs : } I(8) = 3\ \text{bits} = 3\ \text{questions}", KC, 36)).arrange(DOWN, buff=0.3)
        col = VGroup(g1, g2, g3).arrange(DOWN, buff=0.55).move_to([0, 0.0, 0])
        ajuster(col, 12.0, 4.6)
        self.p(Write(g1), rt=1.0)
        self.dire("Reste λ, qui fixe seulement l'unité. En physique statistique, λ = $k_B$ : S coïncide alors avec l'entropie thermodynamique de Clausius.", lire=2.6)
        self.p(Write(g2), rt=1.0)
        self.dire("En théorie de l'information, λ = 1/ln 2 : l'unité est le bit, l'information manquante sur un pile ou face.", lire=2.2)
        self.p(LaggedStart(*[Write(x) for x in g3], lag_ratio=0.5), rt=2.0)
        self.dire("Un dé : 2,58 bits. Huit tiroirs : 3 bits, les 3 questions oui/non du début.", lire=2.0)
