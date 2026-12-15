from manim import *
import math

# =====================================================================
#  ESSAI DE DIRECTIONS ARTISTIQUES (DA) pour les vidéos du projet
#  La même séquence (énoncé, demi-équation construite pas à pas, transfert d'électrons,
#  phrase réponse) est jouée dans 5 DA, l'une après l'autre (≈ 20 s chacune).
#   1. Actuelle (3Blue1Brown)   2. Nuit chaleureuse   3. Feuille d'exercices
#   4. Tableau de classe        5. Flat moderne (clair)
#  Une seule classe Scene (main.yml rend toutes les scènes du fichier).
# =====================================================================

config.background_color = "#000000"

# ---------- Gabarits LaTeX ----------
TEX_SERIF = TexTemplate()                       # Computer Modern (comme aujourd'hui)
TEX_SANS = TexTemplate()                        # formules sans empattement, proches d'Arial
TEX_SANS.add_to_preamble(r"\usepackage[scaled]{helvet}\usepackage{sansmath}\sansmath"
                         r"\renewcommand{\familydefault}{\sfdefault}")

DA = [
    dict(nom="1 · Actuelle (3Blue1Brown)", desc="Fond noir uni, texte blanc et gris, formules à empattements",
         fond="#111318", decor="aucun", txt="#FFFFFF", soft="#9AA0A6", ox="#58C4DD", rd="#FF862F", el="#FF6F91",
         res="#3BE07A", hl="#F4D03F", police="DejaVu Sans", tex=TEX_SERIF, carte=None, bandeau=None,
         bord_atome="#FFFFFF", fe="#8E98A3", cu="#2F7FD1"),
    dict(nom="2 · Nuit chaleureuse", desc="Bleu nuit, bandeau couleur du thème, cartes arrondies, texte crème",
         fond="#18202C", decor="nuit", txt="#F3EEE4", soft="#A9B4C4", ox="#5CC8F0", rd="#FFA552", el="#FF7AA8",
         res="#4ADE80", hl="#FFD84D", police="Liberation Sans", tex=TEX_SANS,
         carte=dict(fill="#222D3D", stroke="#34445C", r=0.3), bandeau="#1F7A6B",
         bord_atome="#F3EEE4", fe="#8E98A3", cu="#2F7FD1"),
    dict(nom="3 · Feuille d'exercices", desc="Papier clair ligné, énoncé noir, correction bleue #1F4E9F, Arial",
         fond="#FBF8F1", decor="feuille", txt="#111111", soft="#5A5A5A", ox="#0E7FB8", rd="#C25E12", el="#B0306A",
         res="#1F4E9F", hl="#E07B00", police="Liberation Sans", tex=TEX_SANS,
         carte=dict(fill="#FFFFFF", stroke="#1F4E9F", r=0.0), bandeau=None, corr="#1F4E9F", verbe="#111111",
         bord_atome="#333333", fe="#9AA3AD", cu="#3A86D4"),
    dict(nom="4 · Tableau de classe", desc="Ardoise verte et cadre bois, texte craie, couleurs pastel",
         fond="#7A5A3A", decor="tableau", txt="#F4F1E8", soft="#B9C8BF", ox="#9ED8F0", rd="#F7C08A", el="#F5A9C8",
         res="#A8E6B8", hl="#F2E6A6", police="DejaVu Sans", tex=TEX_SERIF, carte=None, bandeau=None,
         bord_atome="#F4F1E8", fe="#9AA3AD", cu="#6FA8DC"),
    dict(nom="5 · Flat moderne", desc="Fond clair gris-bleu, cartes blanches, pastille de chapitre colorée",
         fond="#EEF1F6", decor="flat", txt="#1E2633", soft="#667085", ox="#2D7FF9", rd="#F26B1D", el="#E0407B",
         res="#16A34A", hl="#FFB800", police="Liberation Sans", tex=TEX_SANS,
         carte=dict(fill="#FFFFFF", stroke="#FFFFFF", r=0.3, ombre="#D5DBE5"), bandeau="#0F9D8A", verbe="#0F9D8A",
         bord_atome="#1E2633", fe="#9AA3AD", cu="#2F7FD1"),
]


class DemoDA(Scene):
    # ---------------- outils ----------------
    def tx(self, s, fs, c, bold=False, w=13.0):
        t = Text(s, font=self.d["police"], font_size=fs, color=c, weight=BOLD if bold else NORMAL)
        if t.width > w:
            t.scale_to_fit_width(w)
        return t

    def mx(self, *s, fs=56, c=None):
        return MathTex(*s, font_size=fs, color=c or self.d["txt"], tex_template=self.d["tex"])

    def atome(self, sym, coul, charge=None, r=0.42):
        d = self.d
        cer = Circle(radius=r, stroke_color=d["bord_atome"], stroke_width=2, fill_color=coul, fill_opacity=1)
        s = r"\mathrm{%s}" % sym + (r"^{%s}" % charge if charge else "")
        t = MathTex(s, font_size=30, color="#FFFFFF", tex_template=d["tex"])
        if t.width > 1.6 * r:
            t.scale_to_fit_width(1.6 * r)
        return VGroup(cer, t.move_to(cer))

    def electron(self):
        d = Dot(radius=0.12, color=self.d["el"])
        m = MathTex("-", color="#FFFFFF", font_size=40).scale_to_fit_width(0.13).move_to(d)
        return VGroup(d, m)

    def carte(self, m, buff=0.35):
        c = self.d["carte"]
        if c is None:
            return VGroup()
        r = RoundedRectangle(corner_radius=max(c["r"], 0.001), width=m.width + 2 * buff, height=m.height + 2 * buff,
                             stroke_color=c["stroke"], stroke_width=3, fill_color=c["fill"], fill_opacity=1).move_to(m)
        g = VGroup()
        if "ombre" in c:
            g.add(r.copy().set_stroke(width=0).set_fill(c["ombre"], 1).shift(DOWN * 0.08 + RIGHT * 0.05))
        g.add(r)
        return g

    def decor(self):
        d = self.d
        W, H = config.frame_width, config.frame_height
        g = VGroup(Rectangle(width=W + 0.2, height=H + 0.2, stroke_width=0, fill_color=d["fond"], fill_opacity=1))
        if d["decor"] == "nuit":
            g.add(Rectangle(width=W + 0.2, height=0.75, stroke_width=0, fill_color=d["bandeau"], fill_opacity=1)
                  .to_edge(UP, buff=0))
        elif d["decor"] == "feuille":
            for k in range(-3, 4):
                g.add(Line([-W / 2, k * 0.95 - 0.2, 0], [W / 2, k * 0.95 - 0.2, 0], color="#E3DDCC", stroke_width=2))
            g.add(Line([-5.9, -H / 2, 0], [-5.9, H / 2, 0], color="#E7A9A9", stroke_width=3))
        elif d["decor"] == "tableau":
            g.add(RoundedRectangle(corner_radius=0.08, width=W - 0.4, height=H - 0.4, stroke_width=0,
                                   fill_color="#26352E", fill_opacity=1))
            g.add(Rectangle(width=3.0, height=0.12, stroke_width=0, fill_color="#5E4630", fill_opacity=1)
                  .move_to([3.8, -H / 2 + 0.26, 0]))
        elif d["decor"] == "flat":
            pas = RoundedRectangle(corner_radius=0.25, width=1.1, height=0.62, stroke_width=0,
                                   fill_color=d["bandeau"], fill_opacity=1).move_to([-6.15, 3.4, 0])
            g.add(pas)
        return g

    def entete(self):
        d = self.d
        if d["decor"] == "nuit":
            a = self.tx("2.3 Réactions d'oxydo-réduction", 24, "#E9FFF9", bold=True).move_to([0, 3.62, 0]).to_edge(LEFT, buff=0.5)
            b = self.tx("Exercice 3 · Question 1", 22, "#BDEFE4").move_to([0, 3.62, 0]).to_edge(RIGHT, buff=0.5)
            return VGroup(a, b)
        if d["decor"] == "feuille":
            a = self.tx("Thème 2 · Chapitre 2.3 : Réactions d'oxydo-réduction", 20, d["soft"]).move_to([0, 3.55, 0])
            a.align_to([-5.6, 0, 0], LEFT)
            b = self.tx("Exercice 3 : 1)", 28, d["txt"], bold=True).next_to(a, DOWN, buff=0.22).align_to(a, LEFT)
            u = Underline(b, color=d["txt"], buff=0.05, stroke_width=2)
            return VGroup(a, b, u)
        if d["decor"] == "flat":
            n = self.tx("2.3", 24, "#FFFFFF", bold=True).move_to([-6.15, 3.4, 0])
            a = self.tx("Oxydoréduction  ·  Exercice 3, question 1", 24, d["txt"], bold=True).move_to([0, 3.4, 0])
            a.align_to([-5.4, 0, 0], LEFT)
            return VGroup(n, a)
        a = self.tx("2.3 Oxydoréduction · Exercice 3, question 1", 22, d["soft"]).to_corner(UL, buff=0.5)
        if d["decor"] == "tableau":
            a.to_corner(UL, buff=0.65)
            return VGroup(a, Line(a.get_corner(DL) + DOWN * 0.08, a.get_corner(DR) + DOWN * 0.08,
                                  color=d["hl"], stroke_width=3))
        return VGroup(a)

    def question(self, y):
        d = self.d
        v = self.tx("Écrire", 26, d.get("verbe", d["hl"]), bold=True)
        r = self.tx("la demi-équation du couple", 26, d["txt"])
        f = self.mx(r"\mathrm{Cr_2O_7^{2-}/Cr^{3+}}", fs=36)
        e = self.tx("en milieu acide.", 26, d["txt"])
        q = VGroup(v, r, f, e).arrange(RIGHT, buff=0.15).move_to([0, y, 0])
        q.align_to([-5.6 if d["decor"] in ("feuille", "flat") else -6.1, 0, 0], LEFT)
        return q

    # ---------------- séquence commune ----------------
    def sequence(self, d):
        self.d = d
        corr = d.get("corr", d["txt"])
        DEC = self.decor()
        self.play(FadeIn(DEC), run_time=0.6)
        # carton de présentation de la DA
        nom = self.tx(d["nom"], 52, d["txt"], bold=True)
        desc = self.tx(d["desc"], 26, d["soft"])
        cart = VGroup(nom, desc).arrange(DOWN, buff=0.35)
        self.play(FadeIn(cart, shift=UP * 0.2), run_time=0.8)
        self.wait(2.2)
        self.play(FadeOut(cart), run_time=0.5)
        # en-tête et énoncé
        H = self.entete()
        yq = 2.35 if d["decor"] == "feuille" else 2.6
        Q = self.question(yq)
        self.play(FadeIn(H), run_time=0.6)
        self.play(FadeIn(Q, shift=RIGHT * 0.2), run_time=0.8)
        if d["decor"] == "feuille":
            C = self.tx("Correction :", 26, corr)
            C.next_to(Q, DOWN, buff=0.35).align_to(Q, LEFT)
            self.play(FadeIn(C), Create(Underline(C, color=corr, buff=0.05, stroke_width=2)), run_time=0.5)
        # équation construite pas à pas
        EQ = self.mx(r"\mathrm{Cr_2O_7^{2-}}", "+", r"14\,\mathrm{H^+}", "+", r"6\,e^-", "=", "2",
                     r"\,\mathrm{Cr^{3+}}", "+", r"7\,\mathrm{H_2O}", fs=58, c=corr).move_to([0, 0.75, 0])
        EQ[0].set_color(d["ox"])
        EQ[7].set_color(d["rd"])
        EQ[4].set_color(d["el"])
        CA = self.carte(EQ)
        if len(CA):
            self.play(FadeIn(CA, scale=0.97), run_time=0.5)
        self.play(Write(EQ[0]), Write(EQ[5]), Write(EQ[7]), run_time=1.0)
        self.play(Write(EQ[6]), run_time=0.5)
        self.play(Write(EQ[8]), Write(EQ[9]), run_time=0.6)
        self.play(Write(EQ[1]), Write(EQ[2]), run_time=0.6)
        self.play(Write(EQ[3]), Write(EQ[4]), run_time=0.6)
        self.play(Indicate(EQ[4], color=d["hl"], scale_factor=1.15), run_time=0.9)
        # mini scène microscopique : transfert d'électrons
        FE = self.atome("Fe", d["fe"]).move_to([-3.0, -1.35, 0])
        CU = self.atome("Cu", d["cu"], "2+").move_to([3.0, -1.35, 0])
        LF = self.tx("réducteur", 22, d["rd"]).next_to(FE, LEFT, buff=0.3)
        LC = self.tx("oxydant", 22, d["ox"]).next_to(CU, RIGHT, buff=0.3)
        self.play(FadeIn(FE, scale=0.6), FadeIn(CU, scale=0.6), FadeIn(LF), FadeIn(LC), run_time=0.7)
        ES = VGroup(self.electron(), self.electron()).arrange(RIGHT, buff=0.1).next_to(FE, UR, buff=0.05)
        self.play(FadeIn(ES, scale=0.4), run_time=0.4)
        self.play(*[MoveAlongPath(e, ArcBetweenPoints(e.get_center(), CU.get_corner(UL) + RIGHT * 0.25 * k,
                                                      angle=-PI / 3)) for k, e in enumerate(ES)], run_time=1.4)
        self.play(FadeOut(ES, scale=0.3, target_position=CU.get_center()), run_time=0.4)
        # phrase réponse
        R = self.tx("La demi-équation est équilibrée en éléments et en charges.", 24, d["res"])
        if d["decor"] == "feuille":
            R.move_to([0, -2.85, 0]).align_to(Q, LEFT)
            self.play(FadeIn(R, shift=UP * 0.1), run_time=0.8)
        else:
            B = RoundedRectangle(corner_radius=0.18 if d["decor"] != "tableau" else 0.05, width=R.width + 0.6,
                                 height=R.height + 0.45, stroke_color=d["res"], stroke_width=3,
                                 fill_color=d["res"], fill_opacity=0.1 if d["decor"] != "flat" else 0.12)
            B.move_to([0, -2.95, 0])
            R.move_to(B)
            self.play(Create(B), FadeIn(R, shift=UP * 0.1), run_time=0.9)
        self.play(Circumscribe(EQ, color=d["hl"], buff=0.12), run_time=1.0)
        self.wait(2.0)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)

    def construct(self):
        intro = VGroup(Text("Essai de directions artistiques", font_size=46, weight=BOLD),
                       Text("Même séquence, 5 styles", font_size=28, color="#9AA0A6")).arrange(DOWN, buff=0.3)
        self.play(FadeIn(intro), run_time=0.8)
        self.wait(1.8)
        self.play(FadeOut(intro), run_time=0.5)
        for d in DA:
            self.sequence(d)
        fin = VGroup(Text("Laquelle préférez-vous ?", font_size=46, weight=BOLD),
                     Text("1 Actuelle · 2 Nuit · 3 Feuille · 4 Tableau · 5 Flat", font_size=28,
                          color="#9AA0A6")).arrange(DOWN, buff=0.35)
        self.play(FadeIn(fin), run_time=0.8)
        self.wait(3)
