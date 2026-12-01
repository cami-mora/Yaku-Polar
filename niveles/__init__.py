"""Distribución espacial de la campaña; coordenadas en píxeles del mundo."""
from .piso1 import POINTS as P1
from .piso2 import POINTS as P2, ROOMS
from .piso3 import POINTS as P3

def points_for(level,room=None):
    """Devuelve una copia para que la sesión no modifique los datos base."""
    return list(ROOMS[room] if level==2 and room in ROOMS else {1:P1,2:P2,3:P3}[level])
