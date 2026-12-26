"""Textes, formules, unités, cartes et tableaux."""
from functools import lru_cache
import manimpango
import manim
from manim import *
from manim.constants import CapStyleType, LineJointType
from .da import *

if POLICE not in manimpango.list_fonts():
    raise RuntimeError("Police %s absente : installer le paquet fonts-cmu (main.yml 5.6)" % POLICE)
MathTex.set_default(color=WHITE)


class Text(manim.Text):
    """Texte de la DA : police POLICE, taille nominale (× ECHELLE_TEXTE), petites tailles renforcées."""

    def __init__(self, text, font_size=48, color=WHITE, **k):
        k.pop("font", None)                             # une seule police dans toutes les vidéos
        super().__init__(text, font_size=font_size * ECHELLE_TEXTE, color=color, font=POLICE, **k)
        if font_size <= PETIT_TEXTE:
            for x in self.submobjects:
                x.set_stroke(x.get_fill_color(), RENFORT, 1)


def arrondir(m):
    """Bouts et angles de traits arrondis (tous les traits de la DA)."""
    for x in m.get_family():
        if isinstance(x, VMobject):
            x.joint_type, x.cap_style = LineJointType.ROUND, CapStyleType.ROUND
    return m


def tx(s, fs=28, c=WHITE, w=LARGEUR, bold=False):
    """Texte sur UNE ligne : réduit s'il dépasse w. Pour un texte qui doit garder sa taille : paragraphe.
    Jamais un texte fait seulement d'espaces (objet vide : la ligne se replie) : écarter avec buff."""
    t = Text(s, font_size=fs, color=c, weight=BOLD if bold else NORMAL)
    if t.width > w:
        t.scale_to_fit_width(w)
    return t


def mx(s, c=WHITE, fs=40):
    return MathTex(s, color=c, font_size=fs)


# =====================================================================
#  Texte à taille fixe, coupé en lignes (sous-titres, questions, titres, conclusions)
# =====================================================================
_HAUT, _BAS, _INTER = 0.0148, 0.0035, 0.0185    # É au-dessus de la ligne de base, g dessous, interligne (× taille)


def _ligne(s, fs, c, bold=False):
    """Une ligne de texte, formules entre $…$ comprises, posée sur la ligne de base y = 0, à partir de x = 0.
    Un « H » de repère donne la ligne de base de chaque morceau, puis il est retiré."""
    g, x = VGroup(), 0.0
    for k, m in enumerate(s.split("$")):
        if not m.strip():
            continue
        if k % 2:
            t = MathTex("H", r"\textstyle " + m, font_size=fs * 1.45, color=c)
        else:
            t = Text("H " + m.strip(), font_size=fs, color=c, weight=BOLD if bold else NORMAL)
        repere_ = t[0]
        base = repere_.get_bottom()[1]
        t.remove(repere_)
        if len(g):
            x += 0.03 if m.strip()[0] in ",.)" else 0.11
        t.shift(DOWN * base + RIGHT * (x - t.get_left()[0]))
        x = t.get_right()[0]
        g.add(t)
    return g


def _unites(s):
    """Découpe s aux espaces où l'on a le droit d'aller à la ligne (jamais dans une formule, avant « : ; ! ? » »,
    après « « », dans « 1 000 », entre un nombre et son unité, autour d'un signe =)."""
    out, debut, dedans = [], 0, False
    for k, ch in enumerate(s):
        if ch == "$":
            dedans = not dedans
        elif ch in " \u00a0\u202f" and not dedans:
            suite = s[k + 1:].split(" ")[0]
            if ch != " " or not suite or suite[0] in ":;!?»=%×" or (k and s[k - 1] in "«=×"):
                continue
            if k and s[k - 1].isdigit() and (suite[0].isdigit() or len(suite.rstrip(".,;")) <= 3):
                continue
            out.append(s[debut:k])
            debut = k + 1
    out.append(s[debut:])
    return [u for u in out if u.strip()]


@lru_cache(maxsize=4000)
def _largeur(s, fs, bold):
    return _ligne(s, fs, WHITE, bold).width


def couper(s, fs, w, bold=False):
    """Coupe s en lignes équilibrées de largeur w au plus, SANS changer la taille. Renvoie une liste de chaînes."""
    L = lambda u: _largeur(u, fs, bold)
    s = s.strip()
    if L(s) <= w:
        return [s]
    U = _unites(s)
    lu = [L(u) for u in U]
    esp = (L(s) - sum(lu)) / max(1, len(U) - 1)         # largeur moyenne d'une espace dans ce texte

    def remplir(lim):
        lignes, cur, larg = [], [], 0.0
        for u, l in zip(U, lu):
            if cur and larg + esp + l > lim:
                lignes.append(cur)
                cur, larg = [], 0.0
            larg += l + (esp if cur else 0.0)
            cur.append(u)
        return lignes + [cur]
    n = len(remplir(w * 0.985))
    if n == 2:                                          # deux lignes : coupe près du milieu, de préférence après un signe
        cands = []
        for k in range(1, len(U)):
            a, b = sum(lu[:k]) + esp * (k - 1), sum(lu[k:]) + esp * (len(U) - k - 1)
            if max(a, b) <= w * 0.985:
                fin = U[k - 1][-1]
                cands.append((abs(a - b) - (2.0 if fin in ".:?!;…" else 0.8 if fin == "," else 0.0), k))
        k = min(cands)[1]
        return [" ".join(U[:k]), " ".join(U[k:])]
    lo, hi = 0.0, w * 0.985                             # plus de deux lignes : la plus petite largeur qui donne n lignes
    for _ in range(20):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if len(remplir(mid)) <= n else (mid, hi)
    return [" ".join(l) for l in remplir(hi)]


def paragraphe(s, fs=T_SOUS_TITRE, c=WHITE, w=LARGEUR_ST, bold=False, centre=False):
    """Texte à TAILLE FIXE : jamais réduit, mis sur plusieurs lignes s'il dépasse w. s : chaîne ($formules$ comprises)
    ou liste de lignes imposées. La cale invisible [-1] donne à la boîte une hauteur qui ne dépend pas des lettres."""
    imposees = [s] if isinstance(s, str) else list(s)
    lignes_ = [l for m in imposees for l in couper(m, fs, w, bold)]
    g = VGroup()
    for i, l in enumerate(lignes_):
        g.add(_ligne(l, fs, c, bold).shift(DOWN * i * _INTER * fs))
    if centre:
        for l in g:
            l.set_x(0)
    haut = max(_HAUT * fs, g.get_top()[1])
    bas = min(-(len(lignes_) - 1) * _INTER * fs - _BAS * fs, g.get_bottom()[1])
    cale = Rectangle(width=max(g.width, 0.01), height=haut - bas, stroke_width=0, stroke_opacity=0, fill_opacity=0)
    g.add(cale.move_to([g.get_center()[0], (haut + bas) / 2, 0]))
    return g


# =====================================================================
#  Formules, unités
# =====================================================================
def val(num, unit, c=WHITE, fs=40):
    """Valeur + unité. unit : texte LaTeX ou tuple de morceaux (pour barrer un morceau).
    val(...)[0] = nombre ; val(...)[1] = unité ; val(...)[1][i] = i-ème morceau de l'unité."""
    parts = unit if isinstance(unit, tuple) else (unit,)
    m = MathTex(num + r"\,", *parts, font_size=fs)
    m[0].set_color(c)
    for k in range(1, len(parts) + 1):
        m[k].set_color(UNIT)
    return VGroup(m[0], VGroup(*[m[k] for k in range(1, len(parts) + 1)]))


def frac(n, d, c=WHITE):
    """Fraction construite à la main : [0] numérateur, [1] barre, [2] dénominateur."""
    w = max(n.width, d.width) + 0.2
    bar = arrondir(Line(LEFT * w / 2, RIGHT * w / 2, color=c, stroke_width=TR_FRACTION))
    return VGroup(n, bar, d).arrange(DOWN, buff=0.12)


def row(*m, buff=0.18):
    return VGroup(*m).arrange(RIGHT, buff=buff)


def barre(m, c=ROUGE):
    return arrondir(Line(m.get_corner(DL) + DL * 0.03, m.get_corner(UR) + UR * 0.03, color=c, stroke_width=TR_BARRER))


def phrase(items, fs=30, w=LARGEUR):
    """Phrase mêlant texte (chaînes) et formules colorées ((latex, couleur)).
    Ex. phrase(["Plus ", (r"\\nu", NU_C), " est grande…"])."""
    parts = []
    for it in items:
        if isinstance(it, tuple):
            parts.append(MathTex(it[0], color=it[1], font_size=fs * 1.45))
        else:
            parts.append(Text(it, font_size=fs, color=WHITE))
    g = VGroup(*parts).arrange(RIGHT, buff=0.12)
    return ajuster(g, w)


def ajuster(m, w=LARGEUR, h=None):
    """Réduit m s'il dépasse la largeur w ou la hauteur h (jamais d'agrandissement)."""
    if m.width > w:
        m.scale_to_fit_width(w)
    if h is not None and m.height > h:
        m.scale_to_fit_height(h)
    return m


def etiquette(s, c):
    """Petite étiquette arrondie (« Expression littérale », « Application numérique »…)."""
    t = Text(s, font_size=T_ETIQUETTE, color=c)
    r = RoundedRectangle(corner_radius=0.08, width=t.width + 0.25, height=t.height + 0.16,
                         stroke_color=c, stroke_width=TR_ETIQUETTE, fill_color=c, fill_opacity=0.12)
    return VGroup(r, t.move_to(r))


def contour(m, w=5):
    """Contour sombre derrière un texte posé sur un graphe ou un dessin (lisibilité)."""
    m.set_stroke(BLACK, width=w, background=True)
    return m


def txm(s, fs=26, c=WHITE, w=LARGEUR):
    """Texte avec formules en ligne entre $…$ (ex. « au-dessus de $T_C$ »), sur UNE ligne : réduit s'il dépasse w.
    Pour un texte qui doit garder sa taille : paragraphe."""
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


def carte(titre, contenu, c=SOFT):
    """Document présenté comme une carte (cadre arrondi + titre)."""
    cadre = SurroundingRectangle(contenu, color=SOFT, buff=0.3, corner_radius=0.15, stroke_width=TR_CARTE)
    t = tx(titre, 22, c).next_to(cadre, UP, buff=0.12).align_to(cadre, LEFT).shift(RIGHT * 0.15)
    return VGroup(t, cadre, contenu)


def tableau(lignes, fs=24, couleurs_tetes=None, pad_x=0.28, pad_y=0.2, couleur_grille=SOFT):
    """Petit tableau : lignes = liste de listes de chaînes LaTeX. Retourne VGroup(cellules, grille)."""
    cells = [[mx(s, WHITE, fs) for s in ligne] for ligne in lignes]
    if couleurs_tetes:
        for i, c in enumerate(couleurs_tetes):
            cells[i][0].set_color(c)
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
    grille = VGroup(Rectangle(width=W, height=H, stroke_color=couleur_grille, stroke_width=TR_CARTE))
    y = H / 2
    for i in range(len(rowh) - 1):
        y -= rowh[i]
        grille.add(Line([-W / 2, y, 0], [W / 2, y, 0], stroke_color=couleur_grille, stroke_width=TR_ETIQUETTE))
    x = -W / 2
    for j in range(ncol - 1):
        x += colw[j]
        grille.add(Line([x, H / 2, 0], [x, -H / 2, 0], stroke_color=couleur_grille, stroke_width=TR_ETIQUETTE))
    return VGroup(grp, grille)


def puiss(exp, fs=56, base_col=WHITE):
    """10 puissance (exposant) ; exp = liste de (texte LaTeX, couleur). [0] = « 10 », [1] = exposant (morceaux indexables)."""
    b = mx("10", base_col, fs)
    e = VGroup(*[mx(s, c, fs * 0.62) for s, c in exp]).arrange(RIGHT, buff=0.04)
    e.next_to(b, RIGHT, buff=0.05).align_to(b, UP).shift(UP * 0.2 * fs / 56)
    # cale invisible, symétrique de l'exposant : le CENTRE du groupe est celui du « 10 »,
    # donc dans une ligne (row) le 10 reste à la hauteur du signe =
    h = 2 * (e.get_top()[1] - b.get_center()[1])
    cale = Rectangle(width=0.001, height=h, stroke_opacity=0, fill_opacity=0).move_to(b.get_center())
    return VGroup(b, e, cale)


def chiffres(s, fs=72, col=WHITE):
    """Nombre écrit chiffre par chiffre (les espaces donnent un petit écart, la virgule est serrée)."""
    g = VGroup()
    x = 0.0
    for ch in s:
        if ch == " ":
            x += 0.18 * fs / 72
            continue
        m = mx("{,}" if ch == "," else ch, col, fs)
        if ch == ",":
            m.move_to([x + m.width / 2 + 0.02, -0.25 * fs / 72, 0])
            x += m.width + 0.06
        else:
            m.move_to([x + m.width / 2, 0, 0])
            x += m.width + 0.05 * fs / 72
        g.add(m)
    return g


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


def carte_donnees(*lignes_m, titre="Données"):
    """Carte « Données » d'un calcul : [0] lignes, [1] cadre, [2] titre."""
    g = VGroup(*lignes_m).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
    b = SurroundingRectangle(g, color=GRIS2, buff=0.25, corner_radius=0.12, stroke_width=TR_CARTE)
    t = tx(titre, 22, SOFT).next_to(b, UP, buff=0.08).align_to(b, LEFT)
    return VGroup(g, b, t)


def accolade(m, s, direction=DOWN, c=WHITE, fs=36):
    """Accolade + étiquette LaTeX. [0] accolade, [1] étiquette."""
    b = Brace(m, direction, buff=0.1, color=SOFT)
    t = MathTex(s, color=c, font_size=fs)
    b.put_at_tip(t)
    return VGroup(b, t)


def puces(labels, y=0.0, fs=22, w=12.6):
    """Rangée d'étapes en pastilles, toutes à la même taille de police (voir self.activer)."""
    g = VGroup()
    for s in labels:
        t = txm(s, fs, WHITE, w=99)
        r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=0.5, stroke_color=GRIS2,
                             stroke_width=TR_ETIQUETTE, fill_color=GRIS3, fill_opacity=1)
        g.add(VGroup(r, t.move_to(r)))
    g.arrange(RIGHT, buff=0.2).move_to([0, y, 0])
    return ajuster(g, w)
