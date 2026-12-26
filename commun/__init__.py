"""Module commun des vidéos : DA, textes, objets, scène de base.

Dans une vidéo :
    from manim import *
    from commun import *

    class MaVideo(VideoBase):
        def construct(self):
            self.demarrer("Chapitre 2.2 · Spectrophotométrie")
            ...

Ce dossier n'est pas une vidéo : l'envoyer sur GitHub ne lance aucun rendu (voir main.yml).
Une modification ici change le prochain rendu de TOUTES les vidéos qui utilisent le module :
ajouter plutôt que modifier, et rendre commun/demonstration.py après chaque changement.
"""
from .da import *
from .textes import *
from .objets import *
from .dessins import *
from .scene import *
