from funciones.iaManada.promedio import promedio
from funciones.iaManada.dif import maximo
from funciones.iaManada.potencial import centroide
from funciones.iaManada.p_angulo import angulo

import math

DEEP_MAX = 8
DIR_INV = {0: 2, 1: 3, 2: 0, 3: 1}

OPTIONS = {
    10: [1, 2],
    11: [2, 3],
    12: [0, 1],
    13: [0, 3],
    21: [1, 2, 3],
    22: [0, 2, 3],
    23: [0, 1, 3],
    24: [0, 1, 2],
    25: [0, 1, 2, 3],
    26: [1],
    27: [3]
}


class Jugada:
    def __init__(self, pos,pos2 , padre,hijos, deep,pacmanXY):
        self.pos = pos
        self.pos2 = pos2
        self.padre = padre
        self.hijos = hijos
        self.deep = deep
        self.pacmanXY = pacmanXY

def heuristica(pos_fantasma, pos_fantasma2, pacmanXY):
    
    h = 0.3*promedio(pacmanXY,pos_fantasma,pos_fantasma2) +0.1* maximo(pacmanXY,pos_fantasma,pos_fantasma2)  + 0.4 *centroide(pacmanXY,pos_fantasma,pos_fantasma2) + 0.2*angulo(pacmanXY,pos_fantasma,pos_fantasma2)

    # penalisacion para fantasmas que ocupen la misma celda 
    dist_f1_f2 = math.sqrt((pos_fantasma[0]-pos_fantasma2[0])**2 + (pos_fantasma[2]-pos_fantasma2[2])**2)

    if dist_f1_f2 < 20: 
        h += 150   # penalisasion drastica para que no se junten tanto 

    return h

def get_opciones(celId, dir_actual):
    if celId == 0:
        return [dir_actual]
    
    opciones = OPTIONS.get(celId)[:] 
    inv = DIR_INV.get(dir_actual)

    if (celId != 0) and (celId != 26) and (celId != 27):
        if inv in opciones:
            opciones.remove(inv)
            
    return opciones

def simular_movimiento(pos, direccion, XPxToMC, YPxToMC):
    nueva = pos[:]
    for _ in range(400): 
        if direccion == 0:
            nueva[2] -= 1
        elif direccion == 1:
            nueva[0] += 1
        elif direccion == 2:
            nueva[2] += 1
        elif direccion == 3:
            nueva[0] -= 1
        
        ix = nueva[0] - 20
        iz = nueva[2] - 20
        
        
        if 0 <= ix < len(XPxToMC) and 0 <= iz < len(YPxToMC):
            if XPxToMC[ix] != -1 and YPxToMC[iz] != -1:
                return nueva
        else:
            
            return pos 
            
    return nueva

def generarArbol(nodo, celId, pacmanXY, dir_actual, direccion2, MC, XPxToMC, YPxToMC, profundidad, nodo_max):
    if profundidad < DEEP_MAX:

        if nodo_max: 

            #agregamos el celid lo calcule en caa iteracion
            ix_actual = nodo.pos[0] - 20
            iz_actual = nodo.pos[2] - 20

            gozt1 = nodo.pos2[0] - 20
            gozt2 = nodo.pos2[2] - 20

            
            # Validamos que estemos dentro de la matriz
            if 0 <= ix_actual < len(XPxToMC) and 0 <= iz_actual < len(YPxToMC):

                #primer fantasma 
                mc_x = XPxToMC[ix_actual]
                mc_z = YPxToMC[iz_actual]

                mc_x2 = XPxToMC[gozt1]
                mc_z2 = YPxToMC[gozt2]
            
                celId_real = MC[mc_z][mc_x]
                celId_real2 = MC[mc_z2][mc_x2]
                
                opciones = get_opciones(celId_real, dir_actual)
                opciones2 = get_opciones(celId_real2, direccion2)

                for direccion in opciones:
                    nueva_pos = simular_movimiento(nodo.pos, direccion, XPxToMC, YPxToMC) # mover primer fantasma 
                    if nueva_pos != nodo.pos:
                        for direccion2 in opciones2:
                            nueva_pos2 = simular_movimiento(nodo.pos2, direccion2, XPxToMC, YPxToMC)#mover segundo fantasma 

                            hijo= Jugada(nueva_pos,nueva_pos2, nodo, [], nodo.deep + 1, pacmanXY)#generamos un arbol min estara los dos pacman 
                            generarArbol(hijo, celId, pacmanXY, direccion,direccion2, MC, XPxToMC, YPxToMC, profundidad + 1, False)
                            nodo.hijos.append(hijo)
                    

        else:
            px, _, pz = pacmanXY # obtenemos posiciones del pacman 
            pac_pos = [px, 1, pz]
            
            
            pac_ix, pac_iz =px - 20, pz - 20 # posiciones reales dentro de la matriz 
            if 0 <= pac_ix < len(XPxToMC) and 0 <= pac_iz < len(YPxToMC):
                pac_mc_x = XPxToMC[pac_ix]
                pac_mc_z = YPxToMC[pac_iz]
                

                pac_celId = MC[pac_mc_z][pac_mc_x] if pac_mc_x != -1 else 0
    
                pac_opciones = get_opciones(pac_celId, 0)

                for direccion in pac_opciones:
                    nueva_pac_pos = simular_movimiento(pac_pos, direccion, XPxToMC, YPxToMC)
                    nueva_pacmanXY = (nueva_pac_pos[0], 1, nueva_pac_pos[2])
                    hijo = Jugada(nodo.pos, nodo.pos2, nodo, [], nodo.deep + 1, nueva_pacmanXY)
                    generarArbol(hijo, celId, nueva_pacmanXY, dir_actual,direccion2, MC, XPxToMC, YPxToMC, profundidad + 1, True)
                    nodo.hijos.append(hijo)
            else:
                return nodo

    return nodo

def alpha_beta(jugada, alpha, beta, es_min):
    if jugada.deep == DEEP_MAX:
        return heuristica(jugada.pos, jugada.pos2, jugada.pacmanXY)

    if es_min:
        mejor_val = math.inf
        for child in jugada.hijos:
            val = alpha_beta(child, alpha, beta, False)
            mejor_val = min(mejor_val, val)
            beta = min(beta-0.1, val)
            if alpha >= beta:
                break
        return mejor_val
    else:
        mejor_val = -math.inf
        for child in jugada.hijos:
            val = alpha_beta(child, alpha, beta, True)
            mejor_val = max(mejor_val, val)
            alpha = max(alpha+0.1, val)
            if alpha >= beta:
                break
        return mejor_val
    

def mejor_path(celId , celId2 , pacmanXY, position1 , position2, dir_1, dir_2 ,MC, XPxToMC, YPxToMC ):

    opciones1 = get_opciones(celId, dir_1) 
    opciones2 = get_opciones(celId2, dir_2) 
    
    mejor_dir1 = opciones1[0] if opciones1 else 0
    mejor_val1 = math.inf 
    
    mejor_dir2 = opciones2 [0] if opciones2  else 0
    mejor_val2 = math.inf 
    estado = "g1"

    padre = Jugada(position1,position2, None, [], 0, pacmanXY)\
    
    valor_esperado = 0.4  
    ventana = 0.25

    # generamos los hijos del arbol 
    for direccion in opciones1:
        nueva_pos = simular_movimiento(position1, direccion, XPxToMC, YPxToMC) # mover primer fantasma 
        if nueva_pos != position1:
            for direccion2 in opciones2:
                nueva_pos2 = simular_movimiento(position2, direccion2, XPxToMC, YPxToMC)#mover segundo fantasma 

                hijo_raiz = Jugada(nueva_pos,nueva_pos2, padre, [], 1, pacmanXY)#generamos un arbol min estara los dos pacman 
                generarArbol(hijo_raiz, celId, pacmanXY, direccion,direccion2, MC, XPxToMC, YPxToMC, 1, False)
                padre.hijos.append(hijo_raiz)


    for i, hijo in enumerate(padre.hijos):
        val = alpha_beta(hijo, valor_esperado-ventana, valor_esperado +  ventana, True)
        if val < mejor_val1:
            mejor_val1 = val
            idx1 = i // len(opciones2)
            idx2 = i % len(opciones2)
            mejor_dir1 = opciones1[idx1] if idx1 < len(opciones1) else opciones1[0]
            mejor_dir2 = opciones2[idx2] if idx2 < len(opciones2) else opciones2[0]

    return mejor_dir1, mejor_dir2

    #input("Pause si quiero ver los valores")
    