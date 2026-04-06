# funcion que nos ayudara a medir ditancia en forma de l 

def h1(pacmanXY,ghostposition):

    pacmanx, _, pacmany = pacmanXY # cordenadas del pacman
    ghostx,_,ghosty = ghostposition

    d = abs(ghosty-pacmany)+abs(ghostx-pacmanx)

    return d / 718
