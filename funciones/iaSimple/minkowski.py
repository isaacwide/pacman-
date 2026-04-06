#siempre se me olvida el nombre de la funcion pero usaremos una estandar de p = 5 

def h4(pacmanXY,ghostposition):

    p = 5
    pacmanx, _, pacmany = pacmanXY # cordenadas del pacman
    ghostx,_,ghosty = ghostposition

    d = ((abs(ghosty-pacmany))**p+(abs(ghostx-pacmanx))**p)**(1/p)


    return d / 412.359