"""Scène de base : calage sur l'audio, en-tête, rédaction d'un calcul, gestes, sous-titres."""
import math
import re
import numpy as np
from manim import *
from .da import *
from .textes import *
from .textes import _ligne, _unites, _HAUT, _BAS, _INTER      # (import * ne prend pas les noms en _)
from .objets import lueur


# =====================================================================
#  Estompage : multiplie les opacités EXISTANTES (un intérieur vide reste vide, un liquide à 35 % passe à 7 %).
#  set_opacity, lui, remplit l'intérieur des cadres et des courbes : c'était l'origine des « blocs gris ».
# =====================================================================
_COUCHES = ("fill_rgbas", "stroke_rgbas", "background_stroke_rgbas")


def _memoriser(m):
    for x in m.get_family():
        if not hasattr(x, "_alpha"):
            x._alpha = {k: getattr(x, k)[:, 3].copy() for k in _COUCHES if hasattr(x, k)}


def _attenuer(m, f):
    """Opacité = opacité mémorisée × f, pour chaque morceau (contour, remplissage, contour sombre)."""
    for x in m.get_family():
        for k, a in getattr(x, "_alpha", {}).items():
            rgbas = getattr(x, k).copy()
            rgbas[:, 3] = f * (a if len(a) == len(rgbas) else a[0])
            setattr(x, k, rgbas)
    return m


def _pages(s):
    """Découpe un sous-titre en écrans de 2 lignes au plus, de préférence à la fin d'une phrase."""
    lignes_ = couper(s, T_SOUS_TITRE, LARGEUR_ST)
    if len(lignes_) <= 2:
        return [lignes_]
    U = _unites(s)
    bonus = lambda f: 60 if f in ".?!…" else 45 if f in ":;" else 25 if f == "," else 0
    k = min(range(1, len(U)), key=lambda i: abs(len(" ".join(U[:i])) - len(" ".join(U[i:]))) - bonus(U[i - 1][-1]))
    return _pages(" ".join(U[:k])) + _pages(" ".join(U[k:]))


class OutilsVideo:
    """Tous les outils self.… À combiner avec une scène Manim : VideoBase (2D) ci-dessous, ou, pour des molécules
    en 3D, class MaVideo(OutilsVideo, ThreeDScene)."""

    def setup(self):
        super().setup()
        self.t = 0.0                 # horloge (secondes de l'audio)
        self.hdr_ex = None           # en-tête
        self.carte_titre = None      # écran d'ouverture
        self._repere = ""             # « Première · Chapitre 2.3 »
        self.hdr_q = None            # pastille
        self.cur_q = None            # question affichée
        self.cur_titre = None        # titre affiché
        self.sous_titre = None
        self.avertissements = []

    def avertir(self, msg):
        """Signale un défaut de mise en page dans le journal du rendu et dans verif_reel.py."""
        self.avertissements.append((round(self.t, 1), msg))
        print("[commun] %.1f s : %s" % (self.t, msg))

    # ---------------- Calage sur l'audio ----------------
    def p(self, *anims, rt=1.0, **kw):
        self.play(*anims, run_time=rt, **kw)
        self.t += rt

    def at(self, t):
        """Attend jusqu'à l'instant t (en secondes) de l'audio."""
        if t > self.t + 0.02:
            self.wait(t - self.t)
            self.t = t

    def pause(self, d):
        if d > 0:
            self.wait(d)
            self.t += d

    # ---------------- En-tête, pastille, titre, question ----------------
    def ouvrir(self, repere_, titre, sorte, rt=1.0):
        """Écran d'ouverture, le même dans toutes les vidéos (à appeler en premier dans construct) :
        self.ouvrir("Première · Chapitre 2.3", "Réactions d'oxydo-réduction", "Correction · Exercices 3 et 4").
        sorte : « Bilan », « Cours », « Cours · 1 sur 2 », « Correction · Exercices 3 et 4 ».
        Ensuite, self.demarrer() : la première ligne vole en haut à gauche et devient l'en-tête."""
        self._verifier_entete(repere_)
        self._repere = repere_
        t = paragraphe(titre, T_OUVERTURE, WHITE, w=11.5, bold=True, centre=True).move_to(ORIGIN)
        haut = tx(repere_, T_OUVERTURE_2, SOFT).next_to(t, UP, buff=0.45)
        bas = tx(sorte, T_OUVERTURE_2, SOFT).next_to(t, DOWN, buff=0.45)
        self.carte_titre = VGroup(haut, t, bas)
        self.p(FadeIn(self.carte_titre, shift=UP * 0.15), rt=rt)
        return self.carte_titre

    def demarrer(self, en_tete=None, rt=0.8):
        """En-tête permanent « Classe · Chapitre N.N », IDENTIQUE du début à la fin de la vidéo.
        Après self.ouvrir : self.demarrer() sans argument. Sans écran d'ouverture : self.demarrer("Première · Chapitre 2.3")."""
        en_tete = en_tete or self._repere
        self._verifier_entete(en_tete)
        self.hdr_ex = tx(en_tete, T_ENTETE, SOFT).to_corner(UL, buff=0.56)
        if self.carte_titre is None:
            self.add(self.hdr_ex)
            return
        haut, t, bas = self.carte_titre
        self.remove(self.carte_titre)
        self.add(haut, t, bas)
        self.p(ReplacementTransform(haut, self.hdr_ex), FadeOut(t), FadeOut(bas), rt=rt)
        self.carte_titre = None

    def _verifier_entete(self, s):
        if not re.match(r"^((Seconde|Première) · Chapitre \d+\.\d+|(Seconde|Première|Prépa) · [^·]+)$", s):
            self.avertir("en-tête « %s » : forme attendue « Première · Chapitre 2.3 » ou « Prépa · Physique statistique »" % s)

    def set_ex(self, label, rt=0.6):
        """ANCIEN geste, gardé pour les vidéos qui l'utilisent : change l'en-tête. Désormais l'en-tête ne change jamais ;
        l'exercice est dans la pastille : self.set_q("Exercice 4 · Question 2")."""
        new = tx(label, T_ENTETE, SOFT).to_corner(UL, buff=0.56)
        anims = [ReplacementTransform(self.hdr_ex, new)]
        if self.hdr_q is not None:
            anims.append(FadeOut(self.hdr_q))
            self.hdr_q = None
        self.p(*anims, rt=rt)
        self.hdr_ex = new

    def set_q(self, label):
        """Pastille à droite de l'en-tête, toujours sous l'une de ces formes : « 3 · Périodicité spatiale » (cours, bilan,
        prépa ; 3 mots au plus), « Exercice 4 · Question 2 » (correction), « À retenir », « Vérifiez vos réponses »."""
        if not re.match(r"^(\d+ · \S.*|Exercice \d+( · Questions? .+)?|À retenir|Vérifiez vos réponses)$", label):
            self.avertir("pastille « %s » : forme attendue « 3 · Mot-clé » ou « Exercice 4 · Question 2 »" % label)
        t = Text(label, font_size=T_PASTILLE, color=CLAIR, weight=BOLD)
        r = RoundedRectangle(corner_radius=0.12, width=t.width + 0.35, height=t.height + 0.2,
                             stroke_width=0, fill_color=GRIS3, fill_opacity=1)
        chip = VGroup(r, t.move_to(r))
        ajuster(chip, config.frame_width / 2 - MARGE - (self.hdr_ex.get_right()[0] + 0.3))
        chip.next_to(self.hdr_ex, RIGHT, buff=0.3)
        if self.hdr_q is None:
            self.p(FadeIn(chip, shift=LEFT * 0.2), rt=0.5)
        else:
            self.p(ReplacementTransform(self.hdr_q, chip), rt=0.5)
        self.hdr_q = chip

    def _bas_entete(self):
        """Bas du bandeau d'en-tête. Même valeur avec ou sans pastille : les titres sont toujours à la même hauteur."""
        y = config.frame_height / 2 - 0.56 - 0.36
        for m in (self.hdr_ex, self.hdr_q):
            if m is not None:
                y = min(y, m.get_bottom()[1])
        return y

    def _sous_entete(self):
        """Haut du prochain bloc : sous l'en-tête, ou sous le titre ou la question déjà affichés."""
        y = self._bas_entete() - ECART_ENTETE
        for m in (self.cur_titre, self.cur_q):
            if m is not None and self._dans_scene(m):
                y = min(y, m.get_bottom()[1] - 0.3)
        return y

    haut = _sous_entete

    def titre(self, s, fs=T_TITRE, rt=0.6):
        """Titre d'écran centré, à écart fixe sous l'en-tête ; 2 lignes s'il est long, jamais réduit."""
        t = paragraphe(s, fs, WHITE, w=12.4, bold=True, centre=True)
        t.set_x(0).shift(UP * (self._bas_entete() - ECART_ENTETE - t.get_top()[1]))
        ancien = self.cur_titre if self.cur_titre is not None and self._dans_scene(self.cur_titre) else None
        self.p(FadeIn(t, shift=DOWN * 0.15), *([FadeOut(ancien)] if ancien is not None else []), rt=rt)
        self.cur_titre = t
        return t

    def question(self, s, rt=1.2):
        """Énoncé en bandeau, à écart fixe sous l'en-tête. s : chaîne (coupée en lignes si besoin) ou liste de lignes."""
        q = paragraphe(s, T_QUESTION, WHITE, w=12.6)
        q.to_edge(LEFT, buff=0.6)
        self.cur_q = None
        q.shift(UP * (self._sous_entete() - q.get_top()[1]))
        barre_g = Line(q.get_corner(UL) + LEFT * 0.15, q.get_corner(DL) + LEFT * 0.15, color=ABSO, stroke_width=TR_LITTERALE)
        g = VGroup(barre_g, q)
        self.p(FadeIn(g, shift=RIGHT * 0.2), rt=rt)
        self.cur_q = g
        return g

    # ---------------- Effacer ----------------
    def vider(self, rt=0.6, garder=()):
        """Fait disparaître tout l'écran sauf l'en-tête, la pastille et les objets de « garder ».
        Les objets animés (always_redraw, updaters) sont arrêtés avant de partir."""
        proteges = set()
        for g in (self.hdr_ex, self.hdr_q, *garder):
            if g is not None:
                proteges.update(id(x) for x in g.get_family())
        mobs = [m for m in self.mobjects if id(m) not in proteges]
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.p(*[FadeOut(m) for m in mobs], rt=rt)
        for nom in ("cur_q", "cur_titre", "sous_titre"):
            m = getattr(self, nom)
            if m is not None and not self._dans_scene(m):
                setattr(self, nom, None)

    vider_tout = vider               # ancien nom, gardé pour les habitudes

    def sortir(self, *mobs, rt=0.6, extra=()):
        """Fait disparaître des objets précis, y compris ceux dont les morceaux ont été ajoutés un à un
        (un FadeOut du groupe seul laisserait ces morceaux à l'écran).
        extra : autres animations jouées en même temps (ex. eq.animate.move_to(...))."""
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

    # ---------------- Mise en page ----------------
    def caser(self, g, top=None, bottom=ZONE_BAS, x=0.0, w=LARGEUR):
        """Place g dans la zone de travail : réduit si besoin, colle en haut, centre en x.
        Pour les lignes d'un calcul : self.page, qui ne réduit jamais les écarts."""
        top = self.haut() if top is None else top
        ajuster(g, w, top - bottom)
        g.shift(UP * (top - g.get_top()[1]))
        g.set_x(x)
        return g

    def page(self, *lignes_, top=None, bottom=ZONE_BAS, x=0.0, w=LARGEUR, colonnes=None):
        """Page de calcul : expression littérale, application numérique, résultat, alignés à gauche.
        La place du cadre et des étiquettes est réservée et n'est JAMAIS réduite : s'il manque de la place, seules
        les formules rapetissent. Renvoie le VGroup des lignes.
        colonnes : True = expression à gauche, application numérique et résultat à droite ; None = automatique,
        seulement si une seule colonne obligerait à réduire les formules sous 85 %."""
        etiq = etiquette("Application numérique", SOFT).height + ECART_ETIQUETTE
        top = (self.haut() if top is None else top) - (0.2 + 0.06 + etiq)
        ecarts = [0.95] + [0.35] * (len(lignes_) - 2) if len(lignes_) > 1 else []
        dispo = top - bottom - sum(ecarts)
        f = min(1.0, w / max(l.width for l in lignes_), dispo / sum(l.height for l in lignes_))
        if colonnes or (colonnes is None and f < 0.85 and len(lignes_) > 1):
            E, D = lignes_[0], lignes_[1:]
            f2 = min(1.0, (w - 1.6) / (E.width + max(l.width for l in D)), (top - bottom - 0.45 * (len(D) - 1)) / sum(l.height for l in D),
                     (top - bottom) / E.height)
            if colonnes or f2 > f + 0.05:
                for l in lignes_:
                    l.scale(f2)
                large = max(l.width for l in D)
                vide = min(2.6, w - E.width - large)
                y = top - max(0.0, (E.height - D[0].height) / 2)      # l'expression ne monte pas dans la question
                for l in D:
                    l.shift([-l.get_left()[0], y - l.get_top()[1], 0])
                    y = l.get_bottom()[1] - 0.45
                E.shift([-vide - E.get_right()[0], D[0].get_center()[1] - E.get_center()[1], 0])
                return VGroup(*lignes_).set_x(x)
        if f < 0.6:
            self.avertir("page de calcul trop remplie (formules réduites à %d %%) : la découper en 2 écrans" % (100 * f))
        for l in lignes_:
            l.scale(f)
        g = VGroup(*lignes_)
        y = top
        for l, e in zip(lignes_, ecarts + [0]):
            l.shift(RIGHT * (lignes_[0].get_left()[0] - l.get_left()[0]) + UP * (y - l.get_top()[1]))
            y = l.get_bottom()[1] - e
        return g.set_x(x)

    def a_droite(self, m, ref, buff=0.5, marge=MARGE):
        """Place m à droite de ref (alignés en haut) et le réduit s'il dépasse le bord droit."""
        m.next_to(ref, RIGHT, buff=buff).align_to(ref, UP)
        dispo = config.frame_width / 2 - marge - m.get_left()[0]
        if m.width > dispo:
            m.scale_to_fit_width(dispo)
            m.next_to(ref, RIGHT, buff=buff).align_to(ref, UP)
        return m

    def _libre(self, lab, ignorer=()):
        """Vrai si lab est dans l'écran et à ECART_ETIQUETTE au moins de tout ce qui est affiché
        (testé trait par trait : une étiquette peut être à l'intérieur d'un grand cadre)."""
        (x0, y0), (x1, y1) = lab.get_corner(DL)[:2], lab.get_corner(UR)[:2]
        if max(-x0, x1) > config.frame_width / 2 - MARGE or max(-y0, y1) > config.frame_height / 2 - MARGE:
            return False
        e = ECART_ETIQUETTE
        exclus = set(id(x) for m in ignorer for x in m.get_family())
        for haut_ in self.mobjects:
            for x in haut_.get_family():
                if id(x) in exclus or not isinstance(x, VMobject) or len(x.points) < 4:
                    continue
                if x.get_fill_opacity() < 0.05 and (x.get_stroke_opacity() < 0.05 or x.get_stroke_width() == 0):
                    continue
                pts = x.points[:len(x.points) // 4 * 4, :2].reshape(-1, 4, 2)
                lo, hi = pts.min(axis=1), pts.max(axis=1)
                if np.any((lo[:, 0] < x1 + e) & (hi[:, 0] > x0 - e) & (lo[:, 1] < y1 + e) & (hi[:, 1] > y0 - e)):
                    return False
        return True

    def _poser_etiquette(self, lab, ref, buff, ignorer=()):
        """Pose l'étiquette contre ref : au-dessus à gauche ; si la place est prise, au-dessus à droite, puis à droite,
        puis à gauche. Aucune place : position habituelle et avertissement."""
        places = [lambda: lab.next_to(ref, UP, buff=buff).align_to(ref, LEFT),
                  lambda: lab.next_to(ref, UP, buff=buff).align_to(ref, RIGHT),
                  lambda: lab.next_to(ref, RIGHT, buff=0.25),
                  lambda: lab.next_to(ref, LEFT, buff=0.25)]
        for place in places:
            place()
            if self._libre(lab, ignorer):
                return lab
        self.avertir("pas de place pour l'étiquette « %s » : écarter les lignes (self.page)" % lab[1].text)
        return places[0]()

    # ---------------- Rédaction d'un calcul ----------------
    def encadre(self, eq, rt=1.0):
        """Cadre or + étiquette « Expression littérale ». Garder le résultat pour l'effacer avec self.sortir."""
        rect = SurroundingRectangle(eq, color=BOX, buff=0.2, corner_radius=0.08, stroke_width=TR_LITTERALE)
        lab = self._poser_etiquette(etiquette("Expression littérale", BOX), rect, 0.06, (eq,))
        self.p(Create(rect), FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return VGroup(rect, lab)

    def tag_an(self, m, rt=0.4):
        """Étiquette « Application numérique ». Garder le résultat pour l'effacer avec self.sortir."""
        lab = self._poser_etiquette(etiquette("Application numérique", SOFT), m, 0.08, (m,))
        self.p(FadeIn(lab, shift=DOWN * 0.1), rt=rt)
        return lab

    def reponse(self, s, rt=1.8, fs=23):
        """Phrase réponse encadrée avec son étiquette : VIDÉOS DE CORRECTION D'EXERCICES UNIQUEMENT."""
        t = paragraphe(s, fs, RES, w=12.0)
        box = SurroundingRectangle(t, color=RES, buff=0.2, corner_radius=0.12, stroke_width=TR_REPONSE)
        box.set_fill(RES, opacity=0.08)
        g = VGroup(box, t).set_x(0).to_edge(DOWN, buff=MARGE)
        lab = self._poser_etiquette(etiquette("Phrase réponse", RES), box, 0.06)
        self.p(Create(box), FadeIn(lab), FadeIn(t, shift=UP * 0.15), rt=rt)
        return VGroup(g, lab)

    def conclusion(self, s, rt=1.0, fs=30):
        """Vidéos de cours et bilans : phrase de conclusion en blanc, sans cadre ni étiquette « Phrase réponse »."""
        t = paragraphe(s, fs, WHITE, w=12.4, centre=True).set_x(0).to_edge(DOWN, buff=0.5)
        self.p(FadeIn(t, shift=UP * 0.15), rt=rt)
        return t

    def barrer(self, *mobs, rt=0.6):
        """Barre les unités qui se simplifient. Garder le résultat pour l'effacer avec self.sortir."""
        traits = VGroup(*[barre(m) for m in mobs])
        self.p(LaggedStart(*[Create(l) for l in traits], lag_ratio=0.3), rt=rt)
        return traits

    # ---------------- Gestes (style-3b1b.md) ----------------
    def vol(self, source, cible, *extra, arc=-60 * DEGREES, rt=1.0):
        """Une copie de la source « vole » en arc jusqu'à la cible (donnée → application numérique)."""
        self.p(TransformFromCopy(source, cible, path_arc=arc), *extra, rt=rt)

    def morph(self, pairs, *extra, rt=1.0):
        """Une copie de chaque source « vole » vers sa cible (la cible reste intacte)."""
        fantomes, anims = [], []
        for src, cible in pairs:
            g = cible.copy()
            fantomes.append((g, cible))
            anims.append(ReplacementTransform(src.copy(), g))
        self.p(*anims, *extra, rt=rt)
        for g, cible in fantomes:
            self.remove(g)
            self.add(cible)

    def deduire(self, ancienne, nouvelle, *extra, rt=1.5, **kw):
        """La nouvelle formule se déduit de l'ancienne : les morceaux identiques glissent à leur place.
        Les deux formules doivent être découpées en morceaux : MathTex("V", "=", "50", r"\\times", ...)."""
        self.p(TransformMatchingTex(ancienne, nouvelle, path_arc=-20 * DEGREES, **kw), *extra, rt=rt)

    def glisser(self, paires, nouveaux=(), anciens=(), rt=1.4):
        """Même geste que deduire, pour des formules construites en morceaux (row, frac…) :
        paires = [(morceau de l'ancienne, morceau de la nouvelle), …]."""
        anims = [ReplacementTransform(a, b, path_arc=-20 * DEGREES) for a, b in paires]
        anims += [FadeIn(m) for m in nouveaux] + [FadeOut(m) for m in anciens]
        self.p(*anims, rt=rt)

    def apparait(self, m, rt=0.8, shift=UP * 0.15):
        self.p(FadeIn(m, shift=shift), rt=rt)
        return m

    def _dans_scene(self, m):
        return any(x is m for t in self.mobjects for x in t.get_family())

    def _morceaux(self, m):
        """Les morceaux de m réellement présents à l'écran (m lui-même s'il y est en entier). Animer un groupe formé
        pour l'occasion retirerait ses morceaux de leurs groupes : ils disparaîtraient ensuite."""
        if self._dans_scene(m):
            return [m]
        out = []
        for s_ in m.submobjects:
            out += self._morceaux(s_)
        return out

    def designer(self, m, c=ABSO, echelle=1.1, rt=1.0):
        """« On parle de lui » : m grossit un instant (×1,1) en jaune puis revient (geste normal avec la voix du prof)."""
        self.p(*[Indicate(x, scale_factor=echelle, color=c) for x in self._morceaux(m)], rt=rt)

    def grossir(self, m, *extra, f=1.25, rt=0.8):
        """Un dessin (tache, molécule, barre…) grossit un instant puis revient, en gardant ses couleurs."""
        self.p(*[x.animate(rate_func=there_and_back).scale(f) for x in self._morceaux(m)], *extra, rt=rt)

    def eclair(self, m, c=ABSO, rt=1.0):
        """Un cadre lumineux fait le tour de m. EXCEPTIONNEL (moment fort) ; pour un résultat : self.briller."""
        self.p(Circumscribe(m, color=c, buff=0.1), rt=rt)

    def souligner(self, m, c=ABSO, rt=0.6):
        """Souligne le mot ou la formule clé. Le trait est rattaché à m : il disparaît (ou bouge) avec lui."""
        u = Underline(m, color=c, buff=0.06, stroke_width=TR_FRACTION)
        self.p(Create(u), rt=rt)
        self.remove(u)
        m.add(u)
        return u

    def entourer(self, m, c=ABSO, rt=0.8):
        """Cadre jaune fin autour de m : la mise en évidence normale en sous-titré. À effacer avec self.sortir."""
        r = SurroundingRectangle(m, color=c, buff=0.12, stroke_width=TR_EVIDENCE)
        self.p(Create(r), rt=rt)
        return r

    def briller(self, m, c=LUEUR, force=1.0, periode=2.4, rt=0.8):
        """Surbrillance du résultat : lueur qui pulse doucement derrière m. Part avec self.sortir / vider.
        Se garde (lu = self.briller(r)) pour l'estomper avec le résultat : self.estomper(r, lu)."""
        g = lueur(m, c, 0.42 * force)
        g._plan = g._plan_voulu = 1.0
        horloge = [0.0]

        def pulser(x, dt):
            horloge[0] += dt
            f = 0.78 + 0.22 * math.cos(2 * PI * horloge[0] / periode)      # part de 1 : pas de saut après le fondu
            x._plan += (x._plan_voulu - x._plan) * min(1.0, 5 * dt)              # estompée ou ravivée en douceur
            x.set_opacity(f * x._plan)
        g.add_updater(pulser)
        self.p(FadeIn(g), rt=rt)
        return g

    # ---------------- Estomper, raviver ----------------
    def estomper(self, *mobs, op=0.2, rt=0.6, extra=()):
        """Met au second plan sans effacer : contours, textes et remplissages passent à op × leur opacité d'origine.
        Ne JAMAIS écrire m.animate.set_opacity(…) dans une vidéo : un cadre vide deviendrait un bloc gris.
        extra : animations jouées en même temps, ex. self.estomper(C1, extra=[FadeIn(C2)])."""
        anims = []
        for m in mobs:
            for x in self._morceaux(m):
                if hasattr(x, "_plan_voulu"):        # lueur de self.briller : son updater la pâlit
                    x._plan_voulu = op
                    continue
                _memoriser(x)
                anims.append(ApplyFunction(lambda y: _attenuer(y, op), x))
        if anims or extra:
            self.p(*anims, *extra, rt=rt)

    def raviver(self, *mobs, rt=0.6, extra=()):
        """Rend aux objets estompés leur opacité d'origine (sans effet sur un objet qui n'a pas été estompé)."""
        for m in mobs:
            if hasattr(m, "_plan_voulu"):
                m._plan_voulu = 1.0
        cibles = [x for m in mobs for x in self._morceaux(m) if any(hasattr(y, "_alpha") for y in x.get_family())]
        anims = [ApplyFunction(lambda y: _attenuer(y, 1.0), x) for x in cibles]
        if anims or extra:
            self.p(*anims, *extra, rt=rt)
        for x in cibles:
            for y in x.get_family():
                if hasattr(y, "_alpha"):
                    del y._alpha

    def activer(self, items, k, rt=0.5):
        """Étapes (voir puces) : l'étape k est pleine, les autres estompées."""
        for it in items:
            _memoriser(it)
        self.p(*[ApplyFunction(lambda y, f=(1.0 if i == k else 0.35): _attenuer(y, f), it)
                 for i, it in enumerate(items)], rt=rt)

    def mettre_en_avant(self, items, k, rt=1.0):
        """Liste de points clés : l'item k grossit (×1,25), les autres rapetissent (×0,75) et passent à 50 %.
        Tailles comptées depuis la taille d'origine, même après plusieurs appels. Items alignés à gauche."""
        anims = []
        for i, it in enumerate(items):
            _memoriser(it)
            voulu, op = (1.25, 1.0) if i == k else (0.75, 0.5)
            f = voulu / getattr(it, "_facteur", 1.0)
            it._facteur = voulu
            anims.append(ApplyFunction(lambda y, f=f, op=op: _attenuer(y.scale(f, about_edge=LEFT), op), it))
        self.p(*anims, rt=rt)

    def tracer(self, rayons, rt=2.4, lag=0.08):
        """Optique : la lumière se propage, chaque rayon (voir rayon) est tracé de sa source vers l'aval."""
        self.p(LaggedStart(*[AnimationGroup(Create(r[0], rate_func=linear), FadeIn(r[1])) for r in rayons],
                           lag_ratio=lag), rt=rt)

    # ---------------- Sous-titres (vidéos autonomes) ----------------
    def dire(self, s, c=WHITE, rt=0.6, lire=None):
        """Sous-titre en bas de l'écran (remplace le précédent). TAILLE FIXE : 1 ligne, ou 2 s'il est long.
        Au-delà de 2 lignes, il est montré en plusieurs fois (et signalé : une idée par sous-titre).
        s : texte avec formules entre $…$, ou liste de morceaux (« $ » en tête = formule).
        lire : temps laissé pour lire (par défaut selon la longueur ; jamais moins que le minimum lisible)."""
        if not isinstance(s, str):
            s = "".join("$%s$" % m.strip("$") if m.startswith("$") else m for m in s)
        pages = _pages(s)
        if len(pages) > 1:
            self.avertir("sous-titre trop long, montré en %d fois : « %s… »" % (len(pages), s[:40]))
        total = len(s.replace("$", ""))
        for bout in pages:
            t = VGroup(*[_ligne(l, T_SOUS_TITRE, c) for l in bout])
            for j, l in enumerate(t):
                l.set_x(0).shift(DOWN * j * _INTER * T_SOUS_TITRE)
            haut = max(_HAUT * T_SOUS_TITRE, t.get_top()[1])
            bas = min(-(len(bout) - 1) * _INTER * T_SOUS_TITRE - _BAS * T_SOUS_TITRE, t.get_bottom()[1])
            fond = RoundedRectangle(corner_radius=0.12, width=t.width + 0.36, height=haut - bas + 0.36,
                                    stroke_color=SOFT, stroke_width=TR_ETIQUETTE, fill_color=FOND_ST, fill_opacity=0.92)
            fond.move_to([0, (haut + bas) / 2, 0])
            g = VGroup(fond, t).to_edge(DOWN, buff=MARGE).set_z_index(10)
            anims = [FadeIn(g, shift=UP * 0.12)]
            if self.sous_titre is not None:
                anims.append(FadeOut(self.sous_titre, shift=UP * 0.12))
            self.p(*anims, rt=rt)
            self.sous_titre = g
            n = sum(len(l.replace("$", "")) for l in bout)
            self.pause(max(1.6, 0.06 * n) if lire is None else max(lire * n / total, 0.035 * n))
        return g

    def effacer_sous_titre(self, rt=0.4):
        if self.sous_titre is not None:
            self.p(FadeOut(self.sous_titre), rt=rt)
            self.sous_titre = None


class VideoBase(OutilsVideo, Scene):
    """À utiliser pour toute vidéo 2D : class MaVideo(VideoBase). Une seule classe par fichier."""
