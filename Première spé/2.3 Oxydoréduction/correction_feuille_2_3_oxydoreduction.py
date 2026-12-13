from manim import *
import math

# =====================================================================
#  Première spécialité · Chapitre 2.3 · Réactions d'oxydo-réduction
#  Correction en vidéo de la feuille d'exercices (4 questions-méthodes) :
#   - Exercice 3, question 1 : demi-équation Cr2O7^2- / Cr3+ en milieu acide (4 étapes)
#   - Exercice 4, question 2 : aluminium et ions H+ (multiplier par 2 et par 3)
#   - Exercice 5, questions 1 à 3 : clou de fer dans le sulfate de cuivre
#   - Exercice 7, questions 3 et 4 : la vitamine C, un antioxydant
#  Vidéo muette calée sur le SRT de l'enregistrement (dictionnaire T, self.at).
#  Construite à partir de boite_a_outils_manim.py ; charte style-3b1b.md.
#  Couleurs d'accent : oxydant bleu, réducteur orange, électrons rose (jaune = mises en évidence).
# =====================================================================

config.background_color = "#111318"

# ---------- Code couleur ----------
ABSO = "#F4D03F"     # jaune : mises en évidence uniquement
RES = "#3BE07A"      # résultats / phrases réponses (vert vif)
BOX = "#FFD166"      # cadre « expression littérale » (or)
UNIT = "#C8C8C8"
SOFT = "#9AA0A6"     # textes secondaires
GRIS2 = "#6B7280"
GRIS3 = "#2A2F38"
INK = "#111318"
OX_ = "#58C4DD"      # oxydant (bleu)
RD_ = "#FF862F"      # réducteur (orange)
EL_ = "#FF6F91"      # électrons (rose)
# objets dessinés : couleurs réelles
CU_ION = "#2F7FD1"   # solution de sulfate de cuivre (bleue)
VERT_P = "#B7D98B"   # solution vert pâle (ions Fe2+)
CU_MET = "#C8642F"   # cuivre métallique (rouge-orangé)
FER = "#8E98A3"      # fer (gris)
FE2_C = "#7FA86A"    # ion Fe2+ (vert)
PREC_V = "#5E8C3A"   # précipité vert d'hydroxyde de fer(II)
BETA = "#7A3B12"     # bétadine (brun)
O_C = "#E5533D"      # atome d'oxygène

ZONE_BAS = -2.55
LARGEUR = 13.2

# ---------- Minutage : début de chaque passage lu, d'après le SRT ----------
T = {
    # Introduction
    "titre": 0.65, "quatre": 2.39, "l1": 6.23, "l2": 9.2, "l3": 11.9, "l4": 15.2, "pas_tout": 17.23,
    "methodes": 19.27, "autres": 21.61,
    # Exercice 3, question 1
    "ex3": 27.33, "q31": 30.63, "ox_g": 37.97, "ecrit": 41.91, "quatre_et": 45.47, "ordre": 48.75,
    "ordre_o": 50.3, "ordre_h": 52.09, "ordre_q": 53.0,
    "e1": 55.41, "cr_g": 59.65, "cr_d": 62.93, "deux": 64.43, "donc": 66.61,
    "e2": 71.65, "o_g": 74.37, "o_d": 76.6, "eau": 78.11, "ajout_eau": 81.51, "donne_eau": 85.15,
    "e3": 89.87, "h_d": 92.49, "h_g": 97.75, "h_acide": 99.63, "ajout_h": 102.59,
    "e4": 107.33, "q_m2": 109.51, "q_14": 112.1, "q_12": 114.4, "q_d": 116.33, "q_6": 119.45,
    "trop": 121.07, "elec": 123.95, "obtient": 129.31, "verif": 136.59, "v_o": 139.9, "v_h": 141.69,
    "v_q": 143.3, "demi": 146.33, "autres_q": 153.23,
    # Exercice 4, question 2
    "ex4": 159.23, "al": 164.17, "couples": 168.13, "red": 174.15, "sens": 178.41, "eq1": 181.51,
    "ox": 185.63, "eq2": 188.19, "egal": 194.01, "n3": 198.95, "n2": 201.3, "ppcm": 202.87, "six": 206.0,
    "x2": 208.39, "x3": 210.97, "six_e": 212.61, "add": 215.25, "elim": 217.2, "somme": 219.87,
    "verif4": 223.99, "q_dr": 227.43, "eq_fin": 230.81, "ds": 236.93,
    # Exercice 5
    "ex5": 243.45, "clou": 247.37, "cu2": 251.6, "obs3": 253.39, "q51": 257.33, "o1": 261.63,
    "cu": 266.13, "o2": 270.43, "o3": 274.83, "data": 280.73, "fe2": 285.63, "vert": 289.23,
    "bleu": 292.27, "rep51": 296.83,
    "q52": 303.57, "fe": 308.03, "perdu": 311.63, "cuion": 313.85, "gagne": 317.67, "passe": 319.23,
    "transfert": 323.25, "oxy": 326.73, "redu": 329.45,
    "q53": 333.83, "cu_red": 337.35, "eq_cu": 339.09, "fe_ox": 342.19, "eq_fe": 344.01, "deja": 347.29,
    "add5": 351.47, "eq5": 354.15,
    # Exercice 7
    "ex7": 362.09, "vitc": 366.35, "beta": 369.6, "i2": 371.55, "prec": 373.53, "ox7": 374.77,
    "red7": 376.99,
    "q73": 379.15, "couple7": 380.73, "ecrit7": 386.83, "red_d": 392.05, "etapes7": 394.93,
    "c7": 397.17, "o7": 400.79, "h7": 404.65, "manque": 407.29, "hplus7": 409.51, "q7": 412.35,
    "elec7": 415.91, "demi7": 420.21,
    "page2": 427.59, "eqv": 433.91, "i2red": 438.23, "eqi": 442.23, "meme": 445.63, "somme7": 450.91,
    "charges7": 460.21, "pas_e": 464.79,
    "q74": 469.89, "reduc": 474.35, "cede": 476.53, "o2air": 479.23, "place": 481.89, "oxydee": 486.67,
    "anti": 491.01, "ds7": 493.39, "so2": 496.29,
    # Fin
    "fin": 500.63, "a_vous": 502.09, "ecrite": 506.35, "fin_audio": 509.19,
}
FIN_VIDEO = T["fin_audio"] + 10.0          # 10 s de marge pour le montage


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


def row(*m, buff=0.18):
    return VGroup(*m).arrange(RIGHT, buff=buff)


def barre(m, c="#FF5555"):
    return Line(m.get_corner(DL) + DL * 0.03, m.get_corner(UR) + UR * 0.03, color=c, stroke_width=5)


def txm(s, fs=26, c=WHITE, w=LARGEUR):
    """Texte avec formules en ligne entre $…$."""
    morceaux = s.split("$")
    parts = []
    for k, m in enumerate(morceaux):
        if not m.strip():
            continue
        parts.append(MathTex(m, color=c, font_size=fs * 1.45) if k % 2 else Text(m.strip(), font_size=fs, color=c))
    g = VGroup(*parts).arrange(RIGHT, buff=0.12)
    if g.width > w:
        g.scale_to_fit_width(w)
    return g


def ajuster(m, w=LARGEUR, h=None):
    if m.width > w:
        m.scale_to_fit_width(w)
    if h is not None and m.height > h:
        m.scale_to_fit_height(h)
    return m


def etiquette(s, c):
    t = Text(s, font_size=16, color=c)
    r = RoundedRectangle(corner_radius=0.08, width=t.width + 0.25, height=t.height + 0.16,
                         stroke_color=c, stroke_width=1.5, fill_color=c, fill_opacity=0.12)
    return VGroup(r, t.move_to(r))


def carte(titre, contenu, c=SOFT):
    cadre = SurroundingRectangle(contenu, color=SOFT, buff=0.25, corner_radius=0.15, stroke_width=2)
    t = tx(titre, 20, c).next_to(cadre, UP, buff=0.1).align_to(cadre, LEFT).shift(RIGHT * 0.15)
    return VGroup(t, cadre, contenu)


def contour(m, w=5):
    m.set_stroke(BLACK, width=w, background=True)
    return m


def eqx(*pieces, fs=60, couleurs=None):
    """Équation découpée en morceaux ; couleurs = {indice: couleur}."""
    m = MathTex(*pieces, font_size=fs)
    for i, c in (couleurs or {}).items():
        m[i].set_color(c)
    return m


def coche(c=RES, s=1.0):
    v = VMobject(stroke_color=c, stroke_width=6)
    v.set_points_as_corners([[-0.16, 0.0, 0], [-0.05, -0.13, 0], [0.2, 0.18, 0]])
    return v.scale(s)


# ---------- Vision microscopique ----------
def atome(sym, c, r=0.24, fs=20, charge=None, lab=WHITE, bord=WHITE):
    """Atome ou ion : boule colorée, symbole ET charge à l'intérieur."""
    d = Circle(radius=r, stroke_color=bord, stroke_width=1.5, fill_color=c, fill_opacity=1)
    g = VGroup(d)
    if sym or charge:
        s = (r"\mathrm{%s}" % sym if sym else "") + (r"^{%s}" % charge if charge else "")
        t = MathTex(s, font_size=fs, color=lab)
        if t.width > 1.62 * r:
            t.scale_to_fit_width(1.62 * r)
        g.add(t.move_to(d))
    return g


def electron(r=0.1, c=EL_):
    """Électron : petite boule rose avec son signe « − »."""
    d = Dot(radius=r, color=c)
    m = MathTex("-", color=INK, font_size=40)
    m.scale_to_fit_width(1.1 * r).move_to(d)
    return VGroup(d, m)


# ---------- Objets dessinés (d'après leur forme réelle) ----------
def _profil(rf, y0, y1, n=60, dr=0.0):
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    droite = [[max(rf(y) - dr, 0.005), y, 0] for y in ys]
    gauche = [[-max(rf(y) - dr, 0.005), y, 0] for y in reversed(ys)]
    return droite + gauche


def becher(w=2.6, h=2.8, c=CU_ION, op=0.65, niveau=0.72):
    """Bécher : [0] liquide, [1] verre (avec bec), [2] graduations."""
    x0, x1, y0, y1 = -w / 2, w / 2, -h / 2, h / 2
    rc = 0.18
    verre = VMobject(stroke_color=WHITE, stroke_width=3)
    verre.set_points_as_corners([[x0 - 0.16, y1 + 0.1, 0], [x0, y1 - 0.06, 0], [x0, y0 + rc, 0],
                                 [x0 + rc * 0.3, y0 + rc * 0.3, 0], [x0 + rc, y0, 0], [x1 - rc, y0, 0],
                                 [x1 - rc * 0.3, y0 + rc * 0.3, 0], [x1, y0 + rc, 0], [x1, y1, 0]])
    yl = y0 + niveau * h
    liq = Polygon([x0 + 0.05, yl, 0], [x0 + 0.05, y0 + rc, 0], [x0 + rc, y0 + 0.05, 0], [x1 - rc, y0 + 0.05, 0],
                  [x1 - 0.05, y0 + rc, 0], [x1 - 0.05, yl, 0], stroke_width=0, fill_color=c, fill_opacity=op)
    grad = VGroup(*[Line([x1 - 0.3, y0 + h * k / 5, 0], [x1 - 0.08, y0 + h * k / 5, 0], color=GRIS2,
                         stroke_width=1.5) for k in (1, 2, 3)])
    return VGroup(liq, verre, grad)


def _rf_tube(r):
    def rf(y):
        return math.sqrt(max(r * r - (r - y) ** 2, 0)) if y < r else r
    return rf


def tube_essai(h=1.8, r=0.22, c=WHITE, op=0.25, niveau=0.55):
    """Tube à essai (fond rond, ouvert en haut) : [0] liquide, [1] verre."""
    rf = _rf_tube(r)
    P = _profil(rf, 0, h, 50)
    n = len(P) // 2
    ouvert = P[n:] + P[:n]
    verre = VMobject(stroke_color=WHITE, stroke_width=2.5)
    verre.set_points_as_corners([[ouvert[0][0] - 0.06, h + 0.02, 0]] + ouvert + [[ouvert[-1][0] + 0.06, h + 0.02, 0]])
    liq = Polygon(*_profil(rf, 0.03, niveau * h, 40, 0.035), stroke_width=0, fill_color=c, fill_opacity=op)
    g = VGroup(liq, verre)
    g.shift(DOWN * h / 2)
    return g


def precipite(tube, n=26, c=WHITE):
    liq = tube[0]
    cx, yb, w = liq.get_center()[0], liq.get_bottom()[1], liq.width
    pts = []
    for k in range(n):
        u = (math.sin(12.9898 * k) * 43758.5453) % 1
        v = (math.sin(78.233 * k) * 12345.678) % 1
        pts.append(Dot([cx + (u - 0.5) * w * 0.7, yb + 0.08 + v * liq.height * 0.6, 0], radius=0.035, color=c))
    return VGroup(*pts)


def clou_fer(h=2.3):
    """Clou en fer, pointe en bas : [0] tige, [1] tête."""
    tete = RoundedRectangle(corner_radius=0.03, width=0.5, height=0.11, stroke_width=0, fill_color="#B5BDC6",
                            fill_opacity=1).move_to([0, h / 2, 0])
    tige = Polygon([-0.06, h / 2 - 0.05, 0], [0.06, h / 2 - 0.05, 0], [0.06, -h / 2 + 0.22, 0], [0, -h / 2, 0],
                   [-0.06, -h / 2 + 0.22, 0], stroke_color="#B5BDC6", stroke_width=1, fill_color=FER, fill_opacity=1)
    return VGroup(tige, tete)


def depot_clou(cl, y_bas, y_haut, c=CU_MET):
    """Dépôt irrégulier de cuivre sur la partie immergée du clou."""
    xl, xr = cl[0].get_left()[0], cl[0].get_right()[0]
    n = 14
    ys = [y_bas + (y_haut - y_bas) * k / n for k in range(n + 1)]
    gauche = [[xl - 0.03 - 0.03 * (1 + math.sin(2.7 * k)), y, 0] for k, y in enumerate(ys)]
    droite = [[xr + 0.03 + 0.03 * (1 + math.sin(1.9 * k + 1)), y, 0] for k, y in enumerate(reversed(ys))]
    return Polygon(*gauche, *droite, stroke_width=0, fill_color=c, fill_opacity=0.95)


def comprime(r=0.32):
    """Comprimé blanc vu de profil."""
    c = RoundedRectangle(corner_radius=0.1, width=2 * r, height=0.26, stroke_color="#D8D8D8", stroke_width=1.5,
                         fill_color="#F4F4F4", fill_opacity=1)
    sillon = Line(c.get_top(), c.get_bottom(), color="#C8C8C8", stroke_width=1.5)
    return VGroup(c, sillon)


def mol_o2(s=1.0):
    """Molécule de dioxygène : deux atomes O."""
    a = atome("O", O_C, r=0.22, fs=18).shift(LEFT * 0.19)
    b = atome("O", O_C, r=0.22, fs=18).shift(RIGHT * 0.19)
    return VGroup(a, b).scale(s)


# =====================================================================
class Correction(Scene):
    # ---------------- Calage sur l'audio ----------------
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def at(self, t):
        if t > self.t + 0.02:
            self.wait(t - self.t)
            self.t = t

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    # ---------------- Éléments récurrents ----------------
    def set_ex(self, label, rt=0.6):
        """Change l'en-tête permanent (exercice) et retire la pastille de question."""
        new = tx(label, 22, SOFT).to_corner(UL, buff=0.56)
        anims = [ReplacementTransform(self.hdr_ex, new)]
        if self.hdr_q is not None:
            anims.append(FadeOut(self.hdr_q))
            self.hdr_q = None
        self.p(*anims, rt=rt)
        self.hdr_ex = new

    def set_q(self, label):
        t = Text(label, font_size=20, color="#E6E8EB", weight=BOLD)
        r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=t.height + 0.2,
                             stroke_width=0, fill_color=GRIS3, fill_opacity=1)
        chip = VGroup(r, t.move_to(r)).next_to(self.hdr_ex, RIGHT, buff=0.3)
        if self.hdr_q is None:
            self.p(FadeIn(chip, shift=LEFT * 0.2), rt=0.5)
        else:
            self.p(ReplacementTransform(self.hdr_q, chip), rt=0.5)
        self.hdr_q = chip

    def vider(self, rt=0.6, garder=()):
        proteges = set()
        for g in (self.hdr_ex, self.hdr_q, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)
        self.cur_q = None if self.cur_q is not None and self.cur_q not in self.mobjects else self.cur_q

    def sortir(self, *mobs, rt=0.6, extra=()):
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
                    anims.append(FadeOut(c_))
        if anims or extra:
            self.p(*anims, *extra, rt=rt)

    def question(self, s, rt=1.0):
        lignes = s if isinstance(s, (list, tuple)) else [s]
        q = VGroup(*[txm(l, 25, WHITE, w=12.8) if "$" in l else tx(l, 25, WHITE, w=12.8) for l in lignes])
        q.arrange(DOWN, aligned_edge=LEFT, buff=0.14).to_edge(UP, buff=0.95).to_edge(LEFT, buff=0.6)
        barre_g = Line(q.get_corner(UL) + LEFT * 0.15, q.get_corner(DL) + LEFT * 0.15, color=ABSO, stroke_width=4)
        g = VGroup(barre_g, q)
        self.p(FadeIn(g, shift=RIGHT * 0.2), rt=rt)
        self.cur_q = g
        return g

    def reponse(self, s, rt=1.6, fs=23):
        """Phrase réponse encadrée avec son étiquette (vidéo de correction d'exercices)."""
        t = txm(s, fs, RES, w=12.0) if "$" in s else tx(s, fs, RES, w=12.0)
        box = SurroundingRectangle(t, color=RES, buff=0.2, corner_radius=0.12, stroke_width=3)
        box.set_fill(RES, opacity=0.08)
        g = VGroup(box, t).to_edge(DOWN, buff=0.4)
        lab = etiquette("Phrase réponse", RES).next_to(box, UP, buff=0.06).align_to(box, LEFT)
        self.p(Create(box), FadeIn(lab), FadeIn(t, shift=UP * 0.15), rt=rt)
        return VGroup(g, lab)

    # ---------------- Gestes 3Blue1Brown ----------------
    def _dans_scene(self, m):
        fam = set()
        for t in self.mobjects:
            fam.update(id(x) for x in t.get_family())
        return id(m) in fam

    def _morceaux(self, m):
        if self._dans_scene(m):
            return [m]
        out = []
        for s_ in m.submobjects:
            out += self._morceaux(s_)
        return out

    def designer(self, m, c=ABSO, echelle=1.1, rt=1.0):
        self.p(*[Indicate(x, scale_factor=echelle, color=c) for x in self._morceaux(m)], rt=rt)

    def grossir(self, m, *extra, f=1.25, rt=0.8):
        self.p(*[x.animate(rate_func=there_and_back).scale(f) for x in self._morceaux(m)], *extra, rt=rt)

    def eclair(self, m, c=ABSO, rt=1.0):
        self.p(Circumscribe(m, color=c, buff=0.1), rt=rt)

    def souligner(self, m, c=ABSO, rt=0.6):
        u = Underline(m, color=c, buff=0.06, stroke_width=3)
        self.p(Create(u), rt=rt)
        self.remove(u)
        m.add(u)
        return u

    def estomper(self, *mobs, op=0.2, rt=0.6, extra=()):
        self.p(*[m.animate.set_opacity(op) for m in mobs], *extra, rt=rt)

    def raviver(self, *mobs, rt=0.6, extra=()):
        self.p(*[m.animate.set_opacity(1) for m in mobs], *extra, rt=rt)

    def barrer(self, *mobs, rt=0.6):
        traits = VGroup(*[barre(m) for m in mobs])
        self.p(LaggedStart(*[Create(l) for l in traits], lag_ratio=0.3), rt=rt)
        return traits

    def apparait(self, m, rt=0.8, shift=UP * 0.15):
        self.p(FadeIn(m, shift=shift), rt=rt)
        return m

    def puces(self, labels, y, fs=21):
        """Rangée d'étapes en pastilles, toutes à la même taille de police."""
        g = VGroup()
        for s in labels:
            t = txm(s, fs, WHITE, w=99)
            r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=0.5, stroke_color=GRIS2,
                                 stroke_width=1.5, fill_color=GRIS3, fill_opacity=1)
            g.add(VGroup(r, t.move_to(r)))
        g.arrange(RIGHT, buff=0.2).move_to([0, y, 0])
        ajuster(g, 12.6)
        return g

    def activer(self, items, k, rt=0.5):
        """Étape k pleine et cerclée de jaune, les autres estompées."""
        self.p(*[it.animate.set_opacity(1 if i == k else 0.35) for i, it in enumerate(items)], rt=rt)
        self.eclair(items[k], rt=0.6)

    def nb(self, s, x, y, c=WHITE, fs=38):
        return mx(s, c, fs).move_to([x, y, 0])

    # =================================================================
    def construct(self):
        self.t = 0.0
        self.hdr_q = None
        self.cur_q = None
        self.hdr_ex = tx("Chapitre 2.3 · Réactions d'oxydo-réduction", 22, SOFT).to_corner(UL, buff=0.56)
        self.add(self.hdr_ex)
        ETAPES = ["1 · Éléments autres que O et H", "2 · O avec $\\mathrm{H_2O}$", "3 · H avec $\\mathrm{H^+}$",
                  "4 · Charges avec $e^-$"]

        # =============================================================
        #  INTRODUCTION
        # =============================================================
        self.at(T["titre"])
        TIT = VGroup(tx("Correction en vidéo", 30, SOFT),
                     tx("Feuille d'exercices · Oxydoréduction", 46, WHITE, bold=True)).arrange(DOWN, buff=0.25)
        TIT.move_to([0, 2.0, 0])
        self.p(FadeIn(TIT, shift=UP * 0.2), rt=1.0)
        self.at(T["quatre"])
        L4 = tx("4 questions corrigées", 30, WHITE).move_to([0, 0.75, 0])
        self.apparait(L4, rt=0.7)
        lignes = [("Ex. 3 · Q1", "Demi-équation en milieu acide"),
                  ("Ex. 4 · Q2", "Multiplier deux demi-équations"),
                  ("Ex. 5 · Q1 à 3", "Un clou de fer dans du sulfate de cuivre"),
                  ("Ex. 7 · Q3 et 4", "La vitamine C")]
        LST = VGroup()
        for a, b in lignes:
            LST.add(row(tx(a, 26, WHITE, bold=True), tx(b, 26, SOFT), buff=0.35))
        LST.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, -1.0, 0])
        for k, cle in enumerate(["l1", "l2", "l3", "l4"]):
            self.at(T[cle])
            self.p(FadeIn(LST[k], shift=RIGHT * 0.2), rt=0.7)
        self.at(T["pas_tout"])
        self.p(FadeOut(L4), rt=0.4)
        L5 = tx("Pas toute la feuille : une question par méthode", 28, WHITE).move_to([0, 0.75, 0])
        self.apparait(L5, rt=0.7)
        self.at(T["methodes"])
        self.souligner(L5)
        self.at(T["autres"])
        AV = tx("Les autres exercices : à faire vous-même, sur une feuille,\npuis à vérifier avec la correction écrite",
                24, ABSO).move_to([0, -3.0, 0])
        self.apparait(AV, rt=0.8)

        # =============================================================
        #  EXERCICE 3 · QUESTION 1 : demi-équation en milieu acide
        # =============================================================
        self.at(T["ex3"] - 0.6)
        self.vider(rt=0.5)
        self.set_ex("Exercice 3")
        self.set_q("Question 1")
        self.at(T["q31"])
        self.question(r"Écrire la demi-équation électronique du couple $\mathrm{Cr_2O_7^{2-}/Cr^{3+}}$ en milieu acide.")
        CH = self.puces(ETAPES, 2.05)
        EQ = eqx(r"\mathrm{Cr_2O_7^{2-}}", "+", r"14\,\mathrm{H^+}", "+", r"6\,e^-", "=", "2", r"\,\mathrm{Cr^{3+}}",
                 "+", r"7\,\mathrm{H_2O}", fs=60, couleurs={0: OX_, 4: EL_, 7: RD_}).move_to([0, 0.95, 0])
        XG = EQ[0:5].get_center()[0]
        XD = EQ[6:10].get_center()[0]
        X_OK = 5.7
        LIG = [-0.55, -1.0, -1.45, -1.9]
        LBL = VGroup(*[tx(s, 24, WHITE, bold=True).move_to([0, y, 0]).align_to([-6.2, 0, 0], LEFT)
                       for s, y in zip(["Cr", "O", "H", "Charges"], LIG)])
        TG = tx("à gauche", 20, SOFT).move_to([XG, -0.12, 0])
        TD = tx("à droite", 20, SOFT).move_to([XD, -0.12, 0])
        Y_CH = 0.22
        self.at(T["ox_g"])
        LOX = tx("oxydant", 22, OX_).next_to(EQ[0], UP, buff=0.25)
        LRD = tx("réducteur", 22, RD_).next_to(EQ[7], UP, buff=0.25)
        self.p(FadeIn(LOX, shift=DOWN * 0.1), rt=0.5)
        self.pause(0.5)
        self.p(FadeIn(LRD, shift=DOWN * 0.1), rt=0.5)
        self.at(T["ecrit"])
        self.p(Write(EQ[0]), Write(EQ[5]), Write(EQ[7]), rt=1.2)
        self.at(T["quatre_et"])
        self.p(FadeOut(LOX), FadeOut(LRD), rt=0.4)
        self.at(T["ordre"])
        self.p(FadeIn(CH[0], shift=DOWN * 0.1), rt=0.5)
        self.at(T["ordre_o"])
        self.p(FadeIn(CH[1], shift=DOWN * 0.1), rt=0.5)
        self.at(T["ordre_h"])
        self.p(FadeIn(CH[2], shift=DOWN * 0.1), rt=0.4)
        self.at(T["ordre_q"])
        self.p(FadeIn(CH[3], shift=DOWN * 0.1), rt=0.4)
        # étape 1 : le chrome
        self.at(T["e1"])
        self.activer(CH, 0)
        self.p(FadeIn(TG), FadeIn(TD), FadeIn(LBL[0]), rt=0.5)
        self.at(T["cr_g"])
        self.designer(EQ[0], rt=0.9)
        CRG = self.nb("2", XG, LIG[0])
        self.p(FadeIn(CRG), rt=0.4)
        self.at(T["cr_d"])
        CRD = self.nb("1", XD, LIG[0])
        self.p(FadeIn(CRD), rt=0.4)
        self.at(T["deux"])
        EQ[6].set_color(ABSO)
        CRD2 = self.nb("2", XD, LIG[0])
        self.p(Write(EQ[6]), FadeTransform(CRD, CRD2), rt=0.8)
        OK1 = coche().move_to([X_OK, LIG[0], 0])
        self.p(EQ[6].animate.set_color(WHITE), Create(OK1), rt=0.5)
        self.at(T["donc"])
        self.designer(VGroup(EQ[0], EQ[5], EQ[6], EQ[7]), rt=1.0)
        # étape 2 : l'oxygène
        self.at(T["e2"])
        self.activer(CH, 1)
        self.at(T["o_g"])
        OG = self.nb("7", XG, LIG[1])
        self.p(FadeIn(LBL[1]), FadeIn(OG), rt=0.5)
        self.at(T["o_d"])
        OD = self.nb("0", XD, LIG[1])
        self.p(FadeIn(OD), rt=0.4)
        self.at(T["eau"])
        self.designer(CH[1], rt=0.9)
        self.at(T["ajout_eau"])
        EQ[9].set_color(ABSO)
        OD2 = self.nb("7", XD, LIG[1])
        self.p(Write(EQ[8]), Write(EQ[9]), FadeTransform(OD, OD2), rt=1.0)
        OK2 = coche().move_to([X_OK, LIG[1], 0])
        self.p(EQ[9].animate.set_color(WHITE), Create(OK2), rt=0.5)
        self.at(T["donne_eau"])
        self.designer(EQ[9], rt=0.9)
        # étape 3 : l'hydrogène
        self.at(T["e3"])
        self.activer(CH, 2)
        self.at(T["h_d"])
        self.designer(EQ[9], rt=0.8)
        CALC_H = mx(r"7\times 2 = 14", SOFT, 30).next_to(EQ[9], DOWN, buff=0.18)
        HD = self.nb("14", XD, LIG[2])
        self.p(FadeIn(CALC_H), rt=0.6)
        self.p(FadeIn(LBL[2]), FadeIn(HD), rt=0.5)
        self.at(T["h_g"])
        HG = self.nb("0", XG, LIG[2])
        self.p(FadeIn(HG), FadeOut(CALC_H), rt=0.5)
        self.at(T["h_acide"])
        self.designer(CH[2], rt=0.9)
        self.at(T["ajout_h"])
        EQ[2].set_color(ABSO)
        HG2 = self.nb("14", XG, LIG[2])
        self.p(Write(EQ[1]), Write(EQ[2]), FadeTransform(HG, HG2), rt=1.0)
        OK3 = coche().move_to([X_OK, LIG[2], 0])
        self.p(EQ[2].animate.set_color(WHITE), Create(OK3), rt=0.5)
        # étape 4 : les charges
        self.at(T["e4"])
        self.activer(CH, 3)
        self.p(FadeOut(TG), FadeOut(TD), rt=0.3)
        self.at(T["q_m2"])
        CM2 = self.nb("-2", EQ[0].get_center()[0], Y_CH, fs=30)
        self.designer(EQ[0], rt=0.7)
        self.p(FadeIn(CM2, shift=UP * 0.1), rt=0.4)
        self.at(T["q_14"])
        CP14 = self.nb("+14", EQ[2].get_center()[0], Y_CH, fs=30)
        self.p(FadeIn(CP14, shift=UP * 0.1), rt=0.5)
        self.at(T["q_12"])
        QG = self.nb("+12", XG, LIG[3])
        self.p(FadeIn(LBL[3]), FadeIn(QG), rt=0.6)
        self.at(T["q_d"])
        CP6 = self.nb(r"2\times(+3)", EQ[6:8].get_center()[0], Y_CH, fs=30)
        C0 = self.nb("0", EQ[9].get_center()[0], Y_CH, fs=30)
        self.p(FadeIn(CP6, shift=UP * 0.1), FadeIn(C0, shift=UP * 0.1), rt=0.6)
        self.at(T["q_6"])
        QD = self.nb("+6", XD, LIG[3])
        self.p(FadeIn(QD), rt=0.5)
        self.at(T["trop"])
        self.designer(QG, rt=0.7)
        self.designer(QD, rt=0.7)
        self.at(T["elec"])
        EQ[4].set_color(ABSO)
        CM6 = self.nb("-6", EQ[4].get_center()[0], Y_CH, c=EL_, fs=30)
        self.p(Write(EQ[3]), Write(EQ[4]), FadeIn(CM6, shift=UP * 0.1), rt=1.0)
        self.p(EQ[4].animate.set_color(EL_), rt=0.4)
        QG2 = self.nb("+6", XG, LIG[3])
        OK4 = coche().move_to([X_OK, LIG[3], 0])
        self.p(FadeTransform(QG, QG2), rt=0.6)
        self.p(Create(OK4), rt=0.4)
        # la demi-équation ajustée
        self.at(T["obtient"])
        self.p(FadeOut(VGroup(CM2, CP14, CP6, C0, CM6)), rt=0.5)
        self.eclair(EQ, rt=1.2)
        # vérification à voix haute
        self.at(T["verif"])
        self.designer(VGroup(LBL[0], CRG, CRD2, OK1), rt=0.9)
        self.at(T["v_o"])
        self.designer(VGroup(LBL[1], OG, OD2, OK2), rt=0.9)
        self.at(T["v_h"])
        self.designer(VGroup(LBL[2], HG2, HD, OK3), rt=0.9)
        self.at(T["v_q"])
        self.designer(VGroup(LBL[3], QG2, QD, OK4), rt=0.9)
        self.at(T["demi"])
        CAD = SurroundingRectangle(EQ, color=RES, buff=0.2, corner_radius=0.1, stroke_width=4)
        self.p(Create(CAD), rt=0.7)
        REP3 = self.reponse(r"En milieu acide : $\mathrm{Cr_2O_7^{2-}(aq) + 14\,H^+(aq) + 6\,e^- "
                            r"= 2\,Cr^{3+}(aq) + 7\,H_2O(\ell)}$")
        self.at(T["autres_q"])
        AUT = tx("Questions 2, 3 et 4 : mêmes 4 étapes", 26, ABSO, bold=True)
        self.p(FadeOut(CH), rt=0.4)
        AUT.move_to(CH)
        self.apparait(AUT, rt=0.7)

        # =============================================================
        #  EXERCICE 4 · QUESTION 2 : aluminium et ions H+
        # =============================================================
        self.at(T["ex4"] - 0.6)
        self.vider(rt=0.5)
        self.set_ex("Exercice 4")
        self.set_q("Question 2")
        self.question(r"Établir l'équation de la réaction entre l'aluminium $\mathrm{Al}$ et les ions $\mathrm{H^+}.$")
        XL = -5.6
        self.at(T["couples"])
        COUP = VGroup(tx("Couples :", 24, SOFT),
                      eqx(r"\mathrm{Al^{3+}}", "/", r"\mathrm{Al}", fs=46, couleurs={0: OX_, 2: RD_}),
                      tx("et", 24, SOFT),
                      eqx(r"\mathrm{H^+}", "/", r"\mathrm{H_2}", fs=46, couleurs={0: OX_, 2: RD_})).arrange(RIGHT, buff=0.3)
        COUP.move_to([0, 1.95, 0]).align_to([XL, 0, 0], LEFT)
        self.p(FadeIn(COUP[0]), Write(COUP[1]), rt=0.8)
        self.pause(0.6)
        self.p(FadeIn(COUP[2]), Write(COUP[3]), rt=0.8)
        FS4 = 54
        E1 = eqx(r"\mathrm{Al}", "=", r"\mathrm{Al^{3+}}", "+", r"3\,e^-", fs=FS4, couleurs={0: RD_, 2: OX_, 4: EL_})
        E2 = eqx(r"2\,\mathrm{H^+}", "+", r"2\,e^-", "=", r"\mathrm{H_2}", fs=FS4, couleurs={0: OX_, 2: EL_, 4: RD_})
        E1.move_to([0, 0.95, 0]).align_to([XL, 0, 0], LEFT)
        E2.move_to([0, 0.0, 0]).align_to([XL, 0, 0], LEFT)
        X_COM = 0.9
        X_MUL = 4.9
        self.at(T["red"])
        self.designer(COUP[1][2], rt=0.8)
        LR1 = tx("réducteur : cède des électrons", 22, RD_).move_to([0, 0.95, 0]).align_to([X_COM, 0, 0], LEFT)
        self.apparait(LR1, rt=0.6)
        self.at(T["sens"])
        LS1 = tx("sens de l'oxydation", 20, SOFT).next_to(LR1, DOWN, buff=0.1).align_to(LR1, LEFT)
        self.apparait(LS1, rt=0.5)
        self.at(T["eq1"])
        self.p(Write(E1), rt=1.4)
        self.at(T["ox"])
        self.designer(COUP[3][0], rt=0.8)
        LO2 = tx("oxydant : capte des électrons", 22, OX_).move_to([0, 0.0, 0]).align_to([X_COM, 0, 0], LEFT)
        self.apparait(LO2, rt=0.6)
        self.at(T["eq2"])
        self.p(Write(E2), rt=1.4)
        self.at(T["egal"])
        self.p(FadeOut(LR1), FadeOut(LS1), FadeOut(LO2), rt=0.5)
        EGA = txm("$e^-$ cédés $=$ $e^-$ captés", 26, WHITE).move_to([3.4, 0.5, 0])
        self.apparait(EGA, rt=0.7)
        self.at(T["n3"])
        self.designer(E1[4], rt=0.8)
        self.at(T["n2"])
        self.designer(E2[2], rt=0.8)
        self.at(T["ppcm"])
        PP = tx("Plus petit multiple commun de 3 et de 2 :", 24, WHITE)
        PP6 = mx("6", ABSO, 44)
        PPG = row(PP, PP6, buff=0.2).move_to([0, -1.15, 0]).align_to([XL, 0, 0], LEFT)
        self.p(FadeIn(PP), rt=0.6)
        self.at(T["six"])
        self.p(FadeIn(PP6, scale=1.4), rt=0.5)
        self.at(T["x2"])
        self.p(FadeOut(EGA), rt=0.3)
        M2 = mx(r"\times\,2", ABSO, 46).move_to([X_MUL, E1.get_y(), 0])
        self.p(FadeIn(M2, shift=LEFT * 0.2), rt=0.6)
        self.at(T["x3"])
        M3 = mx(r"\times\,3", ABSO, 46).move_to([X_MUL, E2.get_y(), 0])
        self.p(FadeIn(M3, shift=LEFT * 0.2), rt=0.6)
        self.at(T["six_e"])
        E1m = eqx(r"2\,\mathrm{Al}", "=", r"2\,\mathrm{Al^{3+}}", "+", r"6\,e^-", fs=FS4,
                  couleurs={0: RD_, 2: OX_, 4: EL_}).move_to(E1).align_to([XL, 0, 0], LEFT)
        E2m = eqx(r"6\,\mathrm{H^+}", "+", r"6\,e^-", "=", r"3\,\mathrm{H_2}", fs=FS4,
                  couleurs={0: OX_, 2: EL_, 4: RD_}).move_to(E2).align_to([XL, 0, 0], LEFT)
        self.p(TransformMatchingShapes(E1, E1m), TransformMatchingShapes(E2, E2m), rt=1.2)
        self.designer(VGroup(E1m[4], E2m[2]), rt=0.8)
        self.at(T["add"])
        self.p(FadeOut(PPG), rt=0.4)
        TRAIT = Line([XL, -0.55, 0], [2.6, -0.55, 0], color=SOFT, stroke_width=2.5)
        PLUS = mx("+", SOFT, 44).next_to(TRAIT, LEFT, buff=0.15).shift(UP * 0.4)
        self.p(Create(TRAIT), FadeIn(PLUS), rt=0.6)
        self.at(T["elim"])
        BAR = self.barrer(E1m[4], E2m[2], rt=0.7)
        SUM = eqx(r"2\,\mathrm{Al}", "+", r"6\,\mathrm{H^+}", r"\longrightarrow", r"2\,\mathrm{Al^{3+}}", "+",
                  r"3\,\mathrm{H_2}", fs=FS4, couleurs={0: RD_, 2: OX_, 4: OX_, 6: RD_})
        SUM.move_to([0, -1.15, 0]).align_to([XL, 0, 0], LEFT)
        self.at(T["somme"])
        self.p(TransformFromCopy(E1m[0], SUM[0], path_arc=-30 * DEGREES),
               TransformFromCopy(E2m[0], SUM[2], path_arc=30 * DEGREES), FadeIn(SUM[1]), rt=1.0)
        self.p(FadeIn(SUM[3]), TransformFromCopy(E1m[2], SUM[4], path_arc=-30 * DEGREES),
               TransformFromCopy(E2m[4], SUM[6], path_arc=30 * DEGREES), FadeIn(SUM[5]), rt=1.0)
        self.at(T["verif4"])
        QL = self.nb("+6", SUM[2].get_center()[0], -1.8, fs=30)
        self.p(FadeIn(QL, shift=UP * 0.1), rt=0.5)
        self.at(T["q_dr"])
        QR = self.nb(r"2\times(+3) = +6", SUM[4].get_center()[0] + 0.6, -1.8, fs=30)
        self.p(FadeIn(QR, shift=UP * 0.1), rt=0.6)
        OKQ = coche().next_to(QR, RIGHT, buff=0.3)
        self.p(Create(OKQ), rt=0.4)
        self.at(T["eq_fin"])
        self.eclair(SUM, rt=1.0)
        REP4 = self.reponse(r"Équation de la réaction : $\mathrm{2\,Al(s) + 6\,H^+(aq) \longrightarrow "
                            r"2\,Al^{3+}(aq) + 3\,H_2(g)}$")
        self.at(T["ds"])
        DS = tx("Même calcul (× 2 et × 3) : l'exercice sur l'aluminium du DS", 22, ABSO).move_to([0, 1.95, 0])
        self.p(FadeOut(COUP), rt=0.4)
        self.apparait(DS, rt=0.7)

        # =============================================================
        #  EXERCICE 5 : clou de fer dans le sulfate de cuivre
        # =============================================================
        self.at(T["ex5"] - 0.6)
        self.vider(rt=0.5)
        self.set_ex("Exercice 5")
        TIT5 = tx("Un clou en fer dans du sulfate de cuivre", 32, WHITE, bold=True).move_to([0, 2.6, 0])
        self.apparait(TIT5, rt=0.6)
        BEC = becher(2.3, 2.6, CU_ION, 0.65, 0.72).move_to([-4.4, -0.25, 0])
        CL = clou_fer(2.6).move_to([-4.4, 0.1, 0])
        y_liq = BEC[0].get_top()[1]
        self.at(T["clou"])
        self.p(FadeIn(BEC), rt=0.8)
        self.p(FadeIn(CL, shift=DOWN * 0.6), rt=0.9)
        LBEC = txm("sulfate de cuivre : ions $\\mathrm{Cu^{2+}}$", 20, WHITE).next_to(BEC, DOWN, buff=0.25)
        self.at(T["cu2"])
        self.p(FadeIn(LBEC), rt=0.6)
        self.designer(LBEC[1], rt=0.8)
        self.at(T["obs3"])
        H1 = tx("Après 1 h : 3 observations", 26, SOFT).move_to([2.0, 1.7, 0])
        self.apparait(H1, rt=0.6)
        # Question 1
        self.at(T["q51"] - 0.5)
        self.p(FadeOut(TIT5), FadeOut(H1), rt=0.4)
        self.set_q("Question 1")
        self.question("Identifier les espèces formées à partir des observations.")
        XO = -1.6
        O1 = tx("1.  Dépôt rouge-orangé sur le clou", 24, WHITE)
        O1b = txm("couleur du cuivre métallique : $\\mathrm{Cu}$ formé", 22, RD_)
        O2 = tx("2.  Solution : bleue → vert pâle", 24, WHITE)
        O3 = tx("3.  Soude + solution filtrée : précipité vert", 24, WHITE)
        O1.move_to([0, 1.65, 0]).align_to([XO, 0, 0], LEFT)
        O1b.next_to(O1, DOWN, buff=0.15).align_to([XO + 0.5, 0, 0], LEFT)
        O2.move_to([0, 0.75, 0]).align_to([XO, 0, 0], LEFT)
        O3.move_to([0, -0.2, 0]).align_to([XO, 0, 0], LEFT)
        self.at(T["o1"])
        DEP = depot_clou(CL, y_liq - 1.4, y_liq - 0.05)
        self.p(FadeIn(O1, shift=RIGHT * 0.2), FadeIn(DEP), rt=1.0)
        self.grossir(DEP, rt=0.8)
        self.at(T["cu"])
        self.apparait(O1b, rt=0.7)
        self.at(T["o2"])
        LIQV = BEC[0].copy().set_fill(VERT_P, opacity=0.55)
        self.p(FadeIn(O2, shift=RIGHT * 0.2), Transform(BEC[0], LIQV), rt=1.6)
        self.at(T["o3"])
        TUB = tube_essai(1.7, 0.22, VERT_P, 0.45, 0.55).move_to([-2.45, -0.75, 0])
        self.p(FadeIn(O3, shift=RIGHT * 0.2), FadeIn(TUB), rt=0.8)
        PRE = precipite(TUB, 30, PREC_V)
        self.at(T["o3"] + 3.0)
        self.p(LaggedStart(*[FadeIn(d, scale=0.3) for d in PRE], lag_ratio=0.05), rt=1.2)
        self.at(T["data"])
        DON = carte("Données", txm("ions $\\mathrm{Fe^{2+}}$ + soude : précipité vert", 22, WHITE))
        DON.move_to([0, -1.35, 0]).align_to([XO, 0, 0], LEFT)
        self.apparait(DON, rt=0.7)
        self.designer(VGroup(O3, DON[2]), rt=0.9)
        self.at(T["fe2"])
        FEF = txm("$\\mathrm{Fe^{2+}}$ formés", 22, OX_).next_to(DON[1], RIGHT, buff=0.3)
        self.apparait(FEF, rt=0.6)
        self.at(T["vert"])
        self.designer(O2, rt=0.9)
        self.grossir(BEC[0], rt=0.8)
        self.at(T["bleu"])
        CUC = txm("ions $\\mathrm{Cu^{2+}}$ en grande partie consommés", 22, SOFT).next_to(O2, DOWN, buff=0.12)
        CUC.align_to([XO + 0.5, 0, 0], LEFT)
        self.p(FadeIn(CUC, shift=RIGHT * 0.2), rt=0.5)
        self.at(T["rep51"])
        REP51 = self.reponse(r"Les espèces formées sont le cuivre $\mathrm{Cu}$ et les ions fer(II) $\mathrm{Fe^{2+}}.$")

        # Question 2 : transfert d'électrons (vision microscopique)
        self.at(T["q52"] - 0.6)
        self.vider(rt=0.5)
        self.set_q("Question 2")
        self.question("Montrer qu'il y a eu un transfert d'électrons.")
        FE_A = atome("Fe", FER, r=0.5, fs=34).move_to([-3.6, 0.6, 0])
        CU_I = atome("Cu", CU_ION, r=0.5, fs=34, charge="2+").move_to([3.6, 0.6, 0])
        LFE = tx("atome de fer", 22, SOFT).next_to(FE_A, DOWN, buff=0.25)
        LCU = tx("ion cuivre", 22, SOFT).next_to(CU_I, DOWN, buff=0.25)
        self.at(T["fe"])
        self.p(FadeIn(FE_A, scale=0.6), FadeIn(LFE), rt=0.7)
        ELS = VGroup(electron(0.13), electron(0.13)).arrange(RIGHT, buff=0.12).move_to([-2.5, 1.45, 0])
        FE_I = atome("Fe", FE2_C, r=0.5, fs=34, charge="2+").move_to(FE_A)
        LFE2 = txm("ion $\\mathrm{Fe^{2+}}$ : a perdu 2 $e^-$", 22, WHITE).next_to(FE_A, DOWN, buff=0.25)
        self.pause(0.6)
        self.p(Transform(FE_A, FE_I), LaggedStart(*[FadeIn(e, shift=UR * 0.4) for e in ELS], lag_ratio=0.3), rt=1.2)
        self.at(T["perdu"])
        self.p(FadeTransform(LFE, LFE2), rt=0.6)
        self.grossir(ELS, rt=0.7)
        self.at(T["cuion"])
        self.p(FadeIn(CU_I, scale=0.6), FadeIn(LCU), rt=0.7)
        ARC = ArcBetweenPoints([-2.3, 1.5, 0], [2.9, 1.35, 0], angle=-PI / 3)
        self.p(*[MoveAlongPath(e, ArcBetweenPoints(e.get_center(), [2.9 + 0.3 * k, 1.3, 0], angle=-PI / 3))
                 for k, e in enumerate(ELS)], rt=1.6)
        CU_A = atome("Cu", CU_MET, r=0.5, fs=34).move_to(CU_I)
        self.p(Transform(CU_I, CU_A), FadeOut(ELS, scale=0.3, target_position=CU_I.get_center()), rt=1.0)
        self.at(T["gagne"])
        LCU2 = txm("atome $\\mathrm{Cu}$ : a gagné 2 $e^-$", 22, WHITE).next_to(CU_I, DOWN, buff=0.25)
        self.p(FadeTransform(LCU, LCU2), rt=0.6)
        self.at(T["passe"])
        FL = Arrow([-2.6, 1.9, 0], [2.6, 1.9, 0], buff=0, color=EL_, stroke_width=5, tip_length=0.25)
        LFL = txm("$e^-$ : du fer vers les ions cuivre", 24, EL_).next_to(FL, DOWN, buff=0.12)
        self.p(GrowArrow(FL), FadeIn(LFL), rt=1.0)
        self.at(T["transfert"])
        REP52 = self.reponse(r"Il y a eu un transfert d'électrons du fer $\mathrm{Fe}$ vers les ions $\mathrm{Cu^{2+}}.$")
        self.at(T["oxy"])
        TOX = tx("oxydant : capte les électrons", 22, OX_).next_to(LCU2, DOWN, buff=0.2)
        LOXN = txm("$\\mathrm{Cu^{2+}}$", 26, OX_).next_to(TOX, DOWN, buff=0.1)
        self.p(FadeIn(TOX), FadeIn(LOXN), rt=0.6)
        self.at(T["redu"])
        TRD = tx("réducteur : cède les électrons", 22, RD_).next_to(LFE2, DOWN, buff=0.2)
        LRDN = txm("$\\mathrm{Fe}$", 26, RD_).next_to(TRD, DOWN, buff=0.1)
        self.p(FadeIn(TRD), FadeIn(LRDN), rt=0.6)

        # Question 3 : demi-équations et équation
        self.at(T["q53"] - 0.6)
        self.vider(rt=0.5)
        self.set_q("Question 3")
        self.question("Établir les demi-équations électroniques puis l'équation de la réaction.")
        XL5 = -5.6
        FS5 = 56
        A5 = eqx(r"\mathrm{Cu^{2+}}", "+", r"2\,e^-", "=", r"\mathrm{Cu}", fs=FS5, couleurs={0: OX_, 2: EL_, 4: RD_})
        B5 = eqx(r"\mathrm{Fe}", "=", r"\mathrm{Fe^{2+}}", "+", r"2\,e^-", fs=FS5, couleurs={0: RD_, 2: OX_, 4: EL_})
        A5.move_to([0, 1.5, 0]).align_to([XL5, 0, 0], LEFT)
        B5.move_to([0, 0.5, 0]).align_to([XL5, 0, 0], LEFT)
        XC5 = 1.3
        self.at(T["cu_red"])
        LA5 = txm("$\\mathrm{Cu^{2+}}$ réduit", 22, SOFT).move_to([0, 1.5, 0]).align_to([XC5, 0, 0], LEFT)
        self.apparait(LA5, rt=0.6)
        self.at(T["eq_cu"])
        self.p(Write(A5), rt=1.3)
        self.at(T["fe_ox"])
        LB5 = txm("$\\mathrm{Fe}$ oxydé", 22, SOFT).move_to([0, 0.5, 0]).align_to([XC5, 0, 0], LEFT)
        self.apparait(LB5, rt=0.6)
        self.at(T["eq_fe"])
        self.p(Write(B5), rt=1.3)
        self.at(T["deja"])
        self.designer(VGroup(A5[2], B5[4]), rt=0.9)
        DEJ = VGroup(txm("Déjà 2 $e^-$ de chaque côté :", 22, ABSO), tx("pas de multiplication", 22, ABSO))
        DEJ.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([0, 1.0, 0]).align_to([XC5, 0, 0], LEFT)
        self.p(FadeOut(LA5), FadeOut(LB5), FadeIn(DEJ), rt=0.6)
        self.at(T["add5"])
        TR5 = Line([XL5, -0.05, 0], [0.6, -0.05, 0], color=SOFT, stroke_width=2.5)
        PL5 = mx("+", SOFT, 44).next_to(TR5, LEFT, buff=0.15).shift(UP * 0.4)
        self.p(Create(TR5), FadeIn(PL5), rt=0.6)
        BAR5 = self.barrer(A5[2], B5[4], rt=0.7)
        SUM5 = eqx(r"\mathrm{Cu^{2+}}", "+", r"\mathrm{Fe}", r"\longrightarrow", r"\mathrm{Cu}", "+",
                   r"\mathrm{Fe^{2+}}", fs=FS5, couleurs={0: OX_, 2: RD_, 4: RD_, 6: OX_})
        SUM5.move_to([0, -0.75, 0]).align_to([XL5, 0, 0], LEFT)
        self.at(T["eq5"])
        self.p(TransformFromCopy(A5[0], SUM5[0], path_arc=-30 * DEGREES),
               TransformFromCopy(B5[0], SUM5[2], path_arc=30 * DEGREES), FadeIn(SUM5[1]), rt=1.0)
        self.p(FadeIn(SUM5[3]), TransformFromCopy(A5[4], SUM5[4], path_arc=-30 * DEGREES),
               TransformFromCopy(B5[2], SUM5[6], path_arc=30 * DEGREES), FadeIn(SUM5[5]), rt=1.0)
        self.eclair(SUM5, rt=0.9)
        REP53 = self.reponse(r"Équation de la réaction : $\mathrm{Cu^{2+}(aq) + Fe(s) \longrightarrow "
                             r"Cu(s) + Fe^{2+}(aq)}$")

        # =============================================================
        #  EXERCICE 7 : la vitamine C
        # =============================================================
        self.at(T["ex7"] - 0.6)
        self.vider(rt=0.5)
        self.set_ex("Exercice 7")
        TIT7 = tx("La vitamine C, un antioxydant", 32, WHITE, bold=True).move_to([0, 2.6, 0])
        self.apparait(TIT7, rt=0.6)
        BET = becher(2.3, 2.4, BETA, 0.8, 0.7).move_to([0, -0.9, 0])
        CPR = comprime(0.38).move_to([0, 1.3, 0])
        self.at(T["vitc"])
        LVC = txm("vitamine C : $\\mathrm{C_6H_8O_6}$", 24, WHITE).next_to(CPR, LEFT, buff=0.5)
        self.p(FadeIn(CPR, scale=0.6), FadeIn(LVC), rt=0.8)
        self.at(T["beta"])
        LBE = txm("bétadine : diiode $\\mathrm{I_2}$", 24, WHITE).next_to(BET, RIGHT, buff=0.5)
        self.p(FadeIn(BET), FadeIn(LBE[0]), rt=0.8)
        self.at(T["i2"])
        self.p(FadeIn(LBE[1:]), rt=0.6)
        self.p(CPR.animate.move_to([0, BET[0].get_top()[1] - 0.45, 0]), rt=1.0)
        self.at(T["prec"])
        self.p(FadeOut(TIT7), rt=0.3)
        self.at(T["ox7"])
        TO7 = tx("oxydant", 24, OX_).next_to(LBE, DOWN, buff=0.2)
        self.p(FadeIn(TO7), rt=0.5)
        self.designer(LBE[1:], rt=0.8)
        self.at(T["red7"])
        TR7 = tx("réducteur", 24, RD_).next_to(LVC, DOWN, buff=0.2)
        self.p(FadeIn(TR7), rt=0.5)
        self.designer(LVC[1:], rt=0.8)

        # Question 3, page 1 : demi-équation du couple C6H6O6 / C6H8O6
        self.at(T["q73"] - 0.6)
        self.vider(rt=0.5)
        self.set_q("Question 3")
        self.question("Établir l'équation de la réaction entre le diiode et la vitamine C.")
        CH7 = self.puces(ETAPES, 2.05)
        EQ7 = eqx(r"\mathrm{C_6H_6O_6}", "+", r"2\,\mathrm{H^+}", "+", r"2\,e^-", "=", r"\mathrm{C_6H_8O_6}",
                  fs=62, couleurs={0: OX_, 4: EL_, 6: RD_}).move_to([0, 0.95, 0])
        XG7 = EQ7[0:5].get_center()[0]
        XD7 = EQ7[6].get_center()[0]
        LBL7 = VGroup(*[tx(s, 24, WHITE, bold=True).move_to([0, y, 0]).align_to([-6.2, 0, 0], LEFT)
                        for s, y in zip(["C", "O", "H", "Charges"], LIG)])
        self.at(T["couple7"])
        CP7 = eqx(r"\mathrm{C_6H_6O_6}", "/", r"\mathrm{C_6H_8O_6}", fs=50, couleurs={0: OX_, 2: RD_})
        CP7.move_to([0, 0.95, 0])
        self.p(Write(CP7), rt=1.0)
        self.at(T["ecrit7"])
        self.p(FadeOut(CP7, shift=UP * 0.3), Write(EQ7[0]), Write(EQ7[5]), rt=1.0)
        L7O = tx("oxydant", 22, OX_).next_to(EQ7[0], UP, buff=0.25)
        self.p(FadeIn(L7O), rt=0.4)
        self.at(T["red_d"])
        L7R = tx("réducteur", 22, RD_).next_to(EQ7[6], UP, buff=0.25)
        self.p(Write(EQ7[6]), FadeIn(L7R), rt=0.9)
        self.at(T["etapes7"])
        self.p(FadeOut(L7O), FadeOut(L7R), LaggedStart(*[FadeIn(c) for c in CH7], lag_ratio=0.2), rt=1.0)
        self.at(T["c7"])
        self.activer(CH7, 0)
        C7G, C7D = self.nb("6", XG7, LIG[0]), self.nb("6", XD7, LIG[0])
        OK71 = coche().move_to([X_OK, LIG[0], 0])
        self.p(FadeIn(LBL7[0]), FadeIn(C7G), FadeIn(C7D), rt=0.5)
        self.p(Create(OK71), rt=0.4)
        self.at(T["o7"])
        self.activer(CH7, 1)
        O7G, O7D = self.nb("6", XG7, LIG[1]), self.nb("6", XD7, LIG[1])
        OK72 = coche().move_to([X_OK, LIG[1], 0])
        self.p(FadeIn(LBL7[1]), FadeIn(O7G), FadeIn(O7D), rt=0.5)
        self.p(Create(OK72), rt=0.4)
        self.at(T["h7"])
        self.activer(CH7, 2)
        H7G, H7D = self.nb("6", XG7, LIG[2]), self.nb("8", XD7, LIG[2])
        self.p(FadeIn(LBL7[2]), FadeIn(H7G), FadeIn(H7D), rt=0.5)
        self.at(T["manque"])
        self.designer(VGroup(H7G, H7D), rt=0.8)
        self.at(T["hplus7"])
        EQ7[2].set_color(ABSO)
        H7G2 = self.nb("8", XG7, LIG[2])
        self.p(Write(EQ7[1]), Write(EQ7[2]), FadeTransform(H7G, H7G2), rt=0.9)
        OK73 = coche().move_to([X_OK, LIG[2], 0])
        self.p(EQ7[2].animate.set_color(WHITE), Create(OK73), rt=0.5)
        self.at(T["q7"])
        self.activer(CH7, 3)
        Q7G, Q7D = self.nb("+2", XG7, LIG[3]), self.nb("0", XD7, LIG[3])
        self.p(FadeIn(LBL7[3]), FadeIn(Q7G), FadeIn(Q7D), rt=0.5)
        self.at(T["elec7"])
        EQ7[4].set_color(ABSO)
        Q7G2 = self.nb("0", XG7, LIG[3])
        self.p(Write(EQ7[3]), Write(EQ7[4]), FadeTransform(Q7G, Q7G2), rt=0.9)
        OK74 = coche().move_to([X_OK, LIG[3], 0])
        self.p(EQ7[4].animate.set_color(EL_), Create(OK74), rt=0.5)
        self.at(T["demi7"])
        CAD7 = SurroundingRectangle(EQ7, color=RES, buff=0.2, corner_radius=0.1, stroke_width=4)
        self.p(Create(CAD7), rt=0.7)
        self.eclair(EQ7, rt=1.0)

        # Question 3, page 2 : équation de la réaction
        self.at(T["page2"] - 0.4)
        self.vider(rt=0.5, garder=(self.cur_q,))
        FS7 = 48
        XL7 = -6.0
        V7 = eqx(r"\mathrm{C_6H_8O_6}", "=", r"\mathrm{C_6H_6O_6}", "+", r"2\,\mathrm{H^+}", "+", r"2\,e^-",
                 fs=FS7, couleurs={0: RD_, 2: OX_, 6: EL_})
        I7 = eqx(r"\mathrm{I_2}", "+", r"2\,e^-", "=", r"2\,\mathrm{I^-}", fs=FS7, couleurs={0: OX_, 2: EL_, 4: RD_})
        V7.move_to([0, 1.75, 0]).align_to([XL7, 0, 0], LEFT)
        I7.move_to([0, 0.8, 0]).align_to([XL7, 0, 0], LEFT)
        XC7 = 2.5
        LV7 = VGroup(tx("vitamine C oxydée :", 22, SOFT), tx("écrite dans l'autre sens", 20, SOFT))
        LV7.arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([0, 1.75, 0]).align_to([XC7, 0, 0], LEFT)
        self.apparait(LV7, rt=0.6)
        self.at(T["eqv"])
        self.p(Write(V7), rt=1.5)
        self.at(T["i2red"])
        LI7 = tx("diiode réduit", 22, SOFT).move_to([0, 0.8, 0]).align_to([XC7, 0, 0], LEFT)
        self.apparait(LI7, rt=0.6)
        self.at(T["eqi"])
        self.p(Write(I7), rt=1.3)
        self.at(T["meme"])
        self.designer(VGroup(V7[6], I7[2]), rt=0.8)
        TR7b = Line([XL7, 0.25, 0], [1.4, 0.25, 0], color=SOFT, stroke_width=2.5)
        PL7 = mx("+", SOFT, 44).next_to(TR7b, LEFT, buff=0.12).shift(UP * 0.4)
        self.p(Create(TR7b), FadeIn(PL7), rt=0.6)
        BAR7 = self.barrer(V7[6], I7[2], rt=0.7)
        S7 = eqx(r"\mathrm{I_2}", "+", r"\mathrm{C_6H_8O_6}", r"\longrightarrow", r"2\,\mathrm{I^-}", "+",
                 r"\mathrm{C_6H_6O_6}", "+", r"2\,\mathrm{H^+}", fs=FS7, couleurs={0: OX_, 2: RD_, 4: RD_, 6: OX_})
        S7.move_to([0, -0.45, 0]).align_to([XL7, 0, 0], LEFT)
        self.at(T["somme7"])
        self.p(TransformFromCopy(I7[0], S7[0], path_arc=30 * DEGREES), FadeIn(S7[1]),
               TransformFromCopy(V7[0], S7[2], path_arc=-30 * DEGREES), rt=1.2)
        self.p(FadeIn(S7[3]), TransformFromCopy(I7[4], S7[4], path_arc=30 * DEGREES), FadeIn(S7[5]),
               TransformFromCopy(V7[2], S7[6], path_arc=-30 * DEGREES), FadeIn(S7[7]),
               TransformFromCopy(V7[4], S7[8], path_arc=-30 * DEGREES), rt=1.5)
        self.at(T["charges7"])
        QZ = self.nb("0", S7[0:3].get_center()[0], -1.1, fs=30)
        self.p(FadeIn(QZ, shift=UP * 0.1), rt=0.5)
        self.at(T["charges7"] + 2.5)
        QZD = self.nb(r"-2 + 2 = 0", S7[4:9].get_center()[0], -1.1, fs=30)
        self.p(FadeIn(QZD, shift=UP * 0.1), rt=0.6)
        OK7 = coche().next_to(QZD, RIGHT, buff=0.3)
        self.p(Create(OK7), rt=0.4)
        self.at(T["pas_e"])
        PAS = txm("Aucun $e^-$ dans l'équation de la réaction", 24, ABSO).move_to([0, -1.8, 0])
        self.apparait(PAS, rt=0.6)
        self.eclair(S7, rt=0.9)
        REP73 = self.reponse(r"$\mathrm{I_2(aq) + C_6H_8O_6(aq) \longrightarrow 2\,I^-(aq) + C_6H_6O_6(aq) "
                             r"+ 2\,H^+(aq)}$", rt=1.2)

        # Question 4 : le mot « antioxydant »
        self.at(T["q74"] - 0.6)
        self.vider(rt=0.5)
        self.set_q("Question 4")
        self.question("Expliquer le mot « antioxydant ».")
        ALI = VGroup(RoundedRectangle(corner_radius=0.2, width=2.0, height=1.3, stroke_color=SOFT, stroke_width=2,
                                      fill_color="#3A3F47", fill_opacity=1))
        ALI.add(tx("aliment", 24, WHITE).move_to(ALI[0]))
        ALI.move_to([-4.6, 0.8, 0])
        VC = VGroup(Circle(radius=0.95, stroke_color=RD_, stroke_width=3, fill_color=RD_, fill_opacity=0.2))
        VC.add(tx("vitamine C", 22, WHITE).move_to(VC[0]))
        VC.move_to([0, 0.8, 0])
        OXY = mol_o2(1.3).move_to([4.6, 0.8, 0])
        LOXY = txm("$\\mathrm{O_2}$ de l'air : oxydant", 22, OX_).next_to(OXY, DOWN, buff=0.3)
        self.at(T["reduc"])
        self.p(FadeIn(VC, scale=0.7), rt=0.7)
        LVC4 = tx("réducteur", 22, RD_).next_to(VC, DOWN, buff=0.25)
        self.p(FadeIn(LVC4), rt=0.4)
        self.at(T["cede"])
        LCE = tx("cède facilement des électrons", 22, WHITE).next_to(LVC4, DOWN, buff=0.12)
        self.apparait(LCE, rt=0.6)
        self.at(T["o2air"])
        self.p(FadeIn(ALI), FadeIn(OXY, scale=0.6), FadeIn(LOXY), rt=0.9)
        self.at(T["place"])
        E4 = VGroup(electron(0.13), electron(0.13)).arrange(RIGHT, buff=0.12).move_to(VC.get_top() + UP * 0.35)
        self.p(FadeIn(E4, scale=0.4), rt=0.5)
        self.p(*[MoveAlongPath(e, ArcBetweenPoints(e.get_center(), OXY.get_top() + UP * 0.3 + RIGHT * 0.3 * (k - 0.5),
                                                    angle=-PI / 3)) for k, e in enumerate(E4)], rt=1.6)
        self.at(T["oxydee"])
        PROT = tx("protégé", 24, RES).next_to(ALI, DOWN, buff=0.3)
        BOUC = SurroundingRectangle(ALI, color=RES, buff=0.15, corner_radius=0.25, stroke_width=3)
        self.p(Create(BOUC), FadeIn(PROT), rt=0.8)
        self.at(T["anti"])
        ANTI = tx("antioxydant : oxydé à la place de l'aliment", 26, WHITE).move_to([0, -1.6, 0])
        self.apparait(ANTI, rt=0.6)
        self.souligner(ANTI, rt=0.6)
        self.at(T["ds7"])
        REP74 = self.reponse("La vitamine C, réducteur, est oxydée à la place des aliments :\n"
                             "elle les protège de l'oxydation, elle est antioxydante.", rt=1.4)
        self.at(T["so2"])
        DS7 = txm("Même rôle dans les DS : vitamine C, dioxyde de soufre $\\mathrm{SO_2}$", 22, ABSO)
        DS7.move_to([0, 2.3, 0])
        self.apparait(DS7, rt=0.6)

        # =============================================================
        #  FIN : à vous !
        # =============================================================
        self.at(T["fin"] - 0.5)
        self.vider(rt=0.5)
        self.set_ex("Chapitre 2.3 · Réactions d'oxydo-réduction")
        self.at(T["a_vous"])
        AVS = tx("À vous !", 72, WHITE, bold=True).move_to([0, 1.3, 0])
        self.p(FadeIn(AVS, scale=0.8), rt=0.7)
        L_A = tx("Faites les autres exercices de la feuille avec les mêmes méthodes", 28, WHITE).move_to([0, -0.2, 0])
        self.apparait(L_A, rt=0.7)
        self.at(T["ecrite"])
        L_B = tx("Ne regardez la correction qu'une fois votre réponse écrite", 28, ABSO).move_to([0, -1.0, 0])
        self.apparait(L_B, rt=0.7)
        self.souligner(L_B, rt=0.6)
        self.at(FIN_VIDEO)
