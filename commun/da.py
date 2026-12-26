"""Direction artistique commune : LA référence des couleurs, polices, traits, tailles et écarts (style-3b1b.md, partie 0).
DA « B, fond uni », figée le 26/12/2026. Changer une valeur ici la change dans toutes les vidéos qui utilisent le module.
La police est réglée ici UNE fois : jamais de font= dans une vidéo."""
from manim import config, ManimColor

# ---------- Fond et gris ----------
FOND = "#1A120F"       # brun-noir uni, sans halo
config.background_color = FOND
if config.frame_rate < 30:      # au moins 30 images/s, même en 480p
    config.frame_rate = 30
WHITE = ManimColor("#FFF4E3")   # LE blanc des vidéos : crème (remplace le blanc pur de Manim, même nom)
BLACK = ManimColor(FOND)        # contour sombre derrière un texte posé sur un dessin
SOFT = "#B0A08E"       # en-tête, textes secondaires, nombres des axes
GRIS_AXES = "#93826F"  # axes et graduations
GRIS2 = GRIS_AXES      # même gris, nom utilisé dans les vidéos existantes
GRIS3 = "#3A2B1F"      # fond des pastilles
CLAIR = "#FFF4E3"      # texte des pastilles, onde lumineuse, lentilles
UNIT = "#D8CAB6"       # unités
FOND_ST = "#281D18"    # fond des sous-titres

# ---------- Couleurs d'accent (3 au plus par vidéo, une par grandeur) ----------
BLEU = "#62C1DB"
ORANGE = "#FF9A52"
VERT = "#AACD5E"
VIOLET = "#C993F2"
ROSE = "#F98397"

# ---------- Rôles fixes ----------
ABSO = "#FFD76A"       # jaune : mises en évidence UNIQUEMENT (nom historique ; pour l'absorbance : ABSORBANCE)
HL = ABSO
RES = "#6FE59A"        # résultat, phrase réponse
BOX = "#F5B94F"        # cadre « Expression littérale »
LUEUR = "#FF9F4A"      # surbrillance du résultat
ROUGE = "#F0644F"      # barrer (unités simplifiées, idée fausse)

# ---------- Grandeurs ----------
CONC = BLEU
VOL = VERT
MASSE = ORANGE
ABSORBANCE = ORANGE
KCOL = VIOLET
RHO = ROSE
NU_C = BLEU            # lumière : fréquence et période
LAMBDA_C = ORANGE     # longueur d'onde
ENER_C = ROSE          # énergie, célérité
FA = BLEU              # optique : faisceau issu de A (sur l'axe)
FB = ORANGE           # faisceau issu de B (hors axe)
ANG = ROSE             # angles

# ---------- Objets dessinés ----------
LUM = CLAIR
LENT = CLAIR
EAU = "#4FA3E0"
SOLUTE = "#D2489F"
MAGENTA = SOLUTE
ZINC = "#8F8579"        # couleurs réelles, réchauffées
CUIVRE = "#D97838"
ION_CU = "#3C8BD0"

# ---------- Police (paquet Ubuntu fonts-cmu, installé par main.yml) ----------
POLICE = "CMU Serif"   # même dessin que les formules LaTeX
ECHELLE_TEXTE = 1.22   # CMU Serif paraît plus petite : les tailles ci-dessous gardent leur valeur habituelle
PETIT_TEXTE = 20       # jusqu'à cette taille, lettres renforcées par un trait de RENFORT
RENFORT = 0.8

# ---------- Épaisseurs des traits (bouts et angles arrondis) ----------
TR_LITTERALE = 4.8     # cadre or « Expression littérale »
TR_REPONSE = 3.6       # cadre « Phrase réponse »
TR_EVIDENCE = 2.7      # cadre jaune
TR_CARTE = 2.7         # carte « Données », document, tableau
TR_ETIQUETTE = 2.0     # étiquettes, sous-titres, pastilles d'étapes, bord des atomes
TR_AXE = 3.4           # axes ; graduations : TR_CARTE
TR_COURBE = 4.8        # courbes, ondes
TR_FRACTION = 3.6      # barre de fraction, soulignement
TR_BARRER = 6.0        # trait qui barre

# ---------- Tailles de texte ----------
T_ENTETE = 22
T_PASTILLE = 20
T_SOUS_TITRE = 25
T_QUESTION = 25
T_TITRE = 38
T_OUVERTURE = 46       # titre du chapitre, écran d'ouverture
T_OUVERTURE_2 = 28     # lignes 1 et 3 de l'écran d'ouverture
T_ETIQUETTE = 16

# ---------- Zones et écarts ----------
MARGE = 0.4            # distance minimale au bord de l'écran
LARGEUR = 13.2         # largeur utile
LARGEUR_ST = 12.4      # largeur du texte d'un sous-titre (au-delà : 2 lignes)
ZONE_BAS = -2.3        # bas de la zone de travail (dessous : sous-titre de 2 lignes, conclusion, phrase réponse)
ECART_ENTETE = 0.35    # entre l'en-tête (pastille comprise) et le titre ou la question
ECART_ETIQUETTE = 0.12 # vide minimal entre une étiquette et tout ce qui l'entoure
