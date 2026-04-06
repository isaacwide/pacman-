import math
# distancia promedio 

def promedio(pacmanXY,ghostposition,ghostposition2):

    pacmanx, _, pacmany = pacmanXY # cordenadas del pacman
    ghostx,_,ghosty = ghostposition
    ghost2x,_,ghost2y = ghostposition2

    d = math.sqrt((abs(ghosty-pacmany))**2+(abs(ghostx-pacmanx))**2)
    d2 = math.sqrt((abs(ghost2y-pacmany))**2+(abs(ghost2x-pacmanx))**2)

    promedio = (d+d2)/2
    
    return promedio/432.85