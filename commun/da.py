"""Direction artistique commune : LA référence des couleurs, tailles et écarts (style-3b1b.md, partie 0).
Changer une valeur ici la change dans toutes les vidéos qui utilisent le module. Jamais de police imposée (font=)."""
from manim import config

# ---------- Fond et gris ----------
FOND = "#111318"
config.background_color = FOND
if config.frame_rate < 30:      # au moins 30 images/s, même en 480p
    config.frame_rate = 30
SOFT = "#9AA0A6"       # en-tête, textes secondaires, nombres des axes
GRIS_AXES = "#6B7280"  # axes et graduations
GRIS2 = GRIS_AXES      # même gris, nom utilisé dans les vidéos existantes
GRIS3 = "#2A2F38"      # fond des pastilles
CLAIR = "#E6E8EB"      # texte des pastilles, onde lumineuse, lentilles
UNIT = "#C8C8C8"       # unités
FOND_ST = "#1B1F27"    # fond des sous-titres

# ---------- Couleurs d'accent (3 au plus par vidéo, une par grandeur) ----------
BLEU = "#58C4DD"
ORANGE = "#FF862F"
VERT = "#83C167"
VIOLET = "#C77DFF"
ROSE = "#FF6F91"

# ---------- Rôles fixes ----------
ABSO = "#F4D03F"       # jaune : mises en évidence UNIQUEMENT (nom historique ; pour l'absorbance : ABSORBANCE)
HL = ABSO
RES = "#3BE07A"        # résultat, phrase réponse
BOX = "#FFD166"        # cadre « Expression littérale »
LUEUR = "#FFB86B"      # surbrillance du résultat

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
SOLUTE = "#E040FB"
MAGENTA = SOLUTE

# ---------- Tailles de texte ----------
T_ENTETE = 22
T_PASTILLE = 20
T_SOUS_TITRE = 25
T_QUESTION = 25
T_TITRE = 38
T_ETIQUETTE = 16

# ---------- Zones et écarts ----------
MARGE = 0.4            # distance minimale au bord de l'écran
LARGEUR = 13.2         # largeur utile
LARGEUR_ST = 12.4      # largeur du texte d'un sous-titre (au-delà : 2 lignes)
ZONE_BAS = -2.3        # bas de la zone de travail (dessous : sous-titre de 2 lignes, conclusion, phrase réponse)
ECART_ENTETE = 0.35    # entre l'en-tête (pastille comprise) et le titre ou la question
ECART_ETIQUETTE = 0.12 # vide minimal entre une étiquette et tout ce qui l'entoure
