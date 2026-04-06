import math
# distancia promedio 

def centroide(pacmanXY,ghostposition,ghostposition2,):

    pacmanx, _, pacmany = pacmanXY # cordenadas del pacman
    ghostx,_,ghosty = ghostposition
    ghost2x,_,ghost2y = ghostposition2

    cordx = (ghostx + ghost2x) / 2
    cordy = (ghosty + ghost2y) / 2

    disCP = math.sqrt((abs(cordy-pacmany))**2+(abs(cordx -pacmanx))**2)

    return disCP/400.76