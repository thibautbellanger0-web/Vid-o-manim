"""Démonstration du module commun (environ 45 s) : à rendre après chaque modification du module.
Sur GitHub : Actions → Rendu Manim → Run workflow, fichier = commun/demonstration.py (jamais rendu tout seul)."""
from manim import *
from commun import *


class Demonstration(VideoBase):
    def construct(self):
        # 0. Écran d'ouverture : la première ligne devient l'en-tête
        self.ouvrir("Première · Chapitre 2.2", "Spectrophotométrie", "Bilan")
        self.pause(1.0)
        self.demarrer()
        # 1. Titre à écart fixe, cartes estompées sans bloc gris
        self.set_q("1 · Titres et estompage")
        self.titre("Trois familles de propriétés")
        cartes = VGroup()
        for icone, nom in ((mx(r"\rho", RHO, 80), "Propriétés physiques"), (tube_essai(h=1.3), "Tests chimiques"),
                           (becher(1.3, 1.3), "Dissolution")):
            cadre = RoundedRectangle(corner_radius=0.2, width=4.0, height=2.9, stroke_color=GRIS2, stroke_width=TR_CARTE)
            cartes.add(VGroup(cadre, VGroup(icone, tx(nom, 24)).arrange(DOWN, buff=0.35).move_to(cadre)))
        cartes.arrange(RIGHT, buff=0.4).set_y(-0.2)
        self.apparait(cartes[0])
        self.estomper(cartes[0], extra=[FadeIn(cartes[1])])
        self.estomper(cartes[1], extra=[FadeIn(cartes[2])])
        self.pause(0.5)
        self.raviver(cartes[0], cartes[1])
        self.pause(0.5)
        self.vider()
        # 2. Page de calcul : étiquettes et cadres ne se touchent jamais
        self.set_q("2 · Calcul rédigé")
        self.question(r"Calculer la masse volumique $\rho$ du liquide (780 g pour 1,00 L).")
        fs = 56
        E = row(mx(r"\rho", RHO, fs), mx("=", WHITE, fs), frac(mx("m", MASSE, fs), mx("V", VOL, fs)))
        AN = row(mx(r"\rho", RHO, fs), mx("=", WHITE, fs),
                 frac(val("780", r"\mathrm{g}", MASSE, fs), val(r"1{,}00", r"\mathrm{L}", VOL, fs)))
        RR = row(mx(r"\rho", RHO, fs), mx("=", WHITE, fs), val("780", r"\mathrm{g\cdot L^{-1}}", RES, fs))
        self.page(E, AN, RR)
        self.p(Write(E))
        cadre = self.encadre(E)
        tag = self.tag_an(AN)
        self.p(Write(AN[0]), Write(AN[1]), Write(AN[2][1]), rt=0.6)
        self.vol(E[2][0], AN[2][0], rt=0.8)
        self.vol(E[2][2], AN[2][2], rt=0.8)
        self.p(Write(RR))
        lu = self.briller(RR[2])
        rep = self.reponse("La masse volumique du liquide vaut 780 g par litre.")
        self.pause(1.0)
        self.sortir(E, cadre, AN, tag, RR, rep, lu)
        self.vider()
        # 3. Sous-titres : toujours la même taille
        self.set_q("3 · Sous-titres et objets")
        objets = VGroup(fiole_jaugee(r=0.55), pipette_jaugee(h=2.4), becher(1.6, 1.7), tube_essai(h=1.7),
                        atome("Cu", BLEU, r=0.4, fs=34, charge="2+"), electron(0.2), point_lumineux(BLEU),
                        lentille(0, 0, 0.9)).arrange(RIGHT, buff=0.6).set_y(0.3)
        self.apparait(objets)
        self.dire("Un sous-titre court.", lire=0.5)
        self.dire("L'énergie apportée rompt des liaisons au lieu d'agiter les molécules : "
                  "la température $T$ reste égale à $T_{eb}$, c'est le palier.", lire=0.5)
        self.effacer_sous_titre()
        self.vider()
        # 4. Verrerie : catalogue complet, puis une dilution
        self.set_q("4 · Verrerie")
        rangs = [[becher(), erlenmeyer(), ballon(), tube_essai(), verre_a_pied(), cristallisoir(), cuve_spectro(), cuve_ccm()],
                 [fiole_jaugee(bouchon=True), pipette_jaugee(poire=True), eprouvette(), burette(verse=8), compte_gouttes(), pissette(),
                  entonnoir(filtre=True), agitateur(), verre_de_montre(solide=ORANGE), ampoule_a_decanter(), refrigerant()],
                 [flacon(), bouteille(etiquette="?"), dosette(), cloche(), glacon(), potence(), seringue(30)]]
        for r in rangs:
            g = ajuster(VGroup(*r).arrange(RIGHT, buff=0.45, aligned_edge=DOWN), 12.8, 4.8).move_to([0, -0.3, 0])
            self.apparait(g, rt=0.6)
            self.pause(1.2)
            self.vider(rt=0.4)
        b = becher(niveau=0.6, c=CONC).move_to([-4, -1, 0])
        p = pipette_jaugee(h=2.4, niveau=0, c=CONC, poire=True).move_to(b.fond() + UP * 0.12, aligned_edge=DOWN)
        f = fiole_jaugee(r=0.6, niveau=0, c=CONC).move_to([3, -0.85, 0])
        self.p(FadeIn(p), FadeIn(b), FadeIn(f), rt=0.6)
        self.p(p.remplir(1), b.remplir(0.5), rt=1.5)
        self.p(p.animate.move_to(f.ouverture(-0.25), aligned_edge=DOWN), rt=1.2)
        self.p(p.remplir(0), f.remplir(0.2), rt=1.5)
        self.estomper(b, extra=[FadeOut(p)])
        self.p(f.remplir(1, op=0.25), rt=1.5)
        self.raviver(b)
        self.p(f.pencher(1.0), rt=1.2)
        self.conclusion("On prélève à la pipette, puis on complète avec de l'eau jusqu'au trait de jauge.")
        self.pause(1.5)
        self.vider()
