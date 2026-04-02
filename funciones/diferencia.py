#esta es experimental al ser la consecuencia de dM >= dE  
from funciones.man import h1
from funciones.euclidiana import h2

def h3 (pacmanXY,ghostposition):
    
    delta = h1(pacmanXY,ghostposition) - h2(pacmanXY,ghostposition)
    return delta

