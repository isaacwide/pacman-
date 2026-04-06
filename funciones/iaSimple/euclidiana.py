#mediremos en diagonal que tan legos esta el fantasma del pacman 
import math
def h2(pacmanXY,ghostposition):

    pacmanx, _, pacmany = pacmanXY # cordenadas del pacman
    ghostx,_,ghosty = ghostposition

    d = math.sqrt((abs(ghosty-pacmany))**2+(abs(ghostx-pacmanx))**2)

    return d /525.132