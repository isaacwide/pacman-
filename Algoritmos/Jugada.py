import math
from funciones.iaSimple.minkowski import h4
from funciones.iaSimple.euclidiana import h2
from funciones.iaSimple.man import h1

DEEP_MAX = 5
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
    def __init__(self, pos, padre,hijos, deep,pacmanXY):
        self.pos = pos
        self.padre = padre
        self.hijos = hijos
        self.deep = deep
        self.pacmanXY = pacmanXY

def heuristica(pos_fantasma, pacmanXY):
    
    distance = 0.333*h1(pacmanXY,pos_fantasma) + 0.333*h2(pacmanXY,pos_fantasma)  + 0.333*h4(pacmanXY,pos_fantasma)

    return distance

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


def get_opciones(celId, dir_actual):
    if celId == 0:
        return [dir_actual]
    
    opciones = OPTIONS.get(celId)[:] 
    inv = DIR_INV.get(dir_actual)

    if (celId != 0) and (celId != 26) and (celId != 27):
        if inv in opciones:
            opciones.remove(inv)
            
    return opciones
#                      /inf inf 
def alpha_beta(jugada, alpha, beta, es_min):
    
    # la poda de inutidades esta dentro de 0.15
    if jugada.deep == DEEP_MAX:
        return heuristica(jugada.pos, jugada.pacmanXY)

    if es_min:
        mejor_val = math.inf
        for child in jugada.hijos:
            val = alpha_beta(child, alpha, beta, False)
            mejor_val = min(mejor_val, val)
            beta = min(beta-0.1, val) #poda de inutilidades
            if alpha >= beta:
                break
        return mejor_val
    
    else:
        mejor_val = -math.inf
        for child in jugada.hijos:
            val = alpha_beta(child, alpha, beta, True)
            mejor_val = max(mejor_val, val)
            alpha = max(alpha+0.1, val) #poda de inutilidades
            if  alpha >= beta:
                break
        return mejor_val
    


def generarArbol(nodo, celId, pacmanXY, dir_actual, MC, XPxToMC, YPxToMC, profundidad, nodo_max):
    if profundidad < DEEP_MAX:

        pos = nodo.pos

        if nodo_max: 

            #agregamos el celid lo calcule en caa iteracion
            ix_actual = nodo.pos[0] - 20
            iz_actual = nodo.pos[2] - 20
            
            # Validamos que estemos dentro de la matriz
            if 0 <= ix_actual < len(XPxToMC) and 0 <= iz_actual < len(YPxToMC):
                mc_x = XPxToMC[ix_actual]
                mc_z = YPxToMC[iz_actual]
            
                celId_real = MC[mc_z][mc_x]
                
                opciones = get_opciones(celId_real, dir_actual)

                for direccion in opciones:
        
                    nueva_pos = simular_movimiento(nodo.pos, direccion, XPxToMC, YPxToMC)

                    if nueva_pos != nodo.pos:
                        hijo = Jugada(nueva_pos, nodo, [], nodo.deep + 1, pacmanXY)
                        generarArbol(hijo, celId_real, pacmanXY, direccion, MC, XPxToMC, YPxToMC, profundidad + 1, False)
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
                    hijo = Jugada(pos, nodo, [], nodo.deep + 1, nueva_pacmanXY)
                    generarArbol(hijo, celId, nueva_pacmanXY, dir_actual, MC, XPxToMC, YPxToMC, profundidad + 1, True)
                    nodo.hijos.append(hijo)
            else:
                return nodo

    return nodo

def mejor_path(celId, pacmanXY, position, MC, XPxToMC, YPxToMC , celmc):
    opciones = get_opciones(celId, celmc) 
    
    mejor_dir = opciones[0] if opciones else 0
    mejor_val = math.inf 

    padre = Jugada(position, None, [], 0, pacmanXY)\
    
    valor_esperado = 0.4  
    ventana = 0.25

    for direccion in opciones:

        nueva_pos = simular_movimiento(position, direccion, XPxToMC, YPxToMC)
        
        if nueva_pos != position:
            hijo_raiz = Jugada(nueva_pos, padre, [], 1, pacmanXY)
            generarArbol(hijo_raiz, celId, pacmanXY, direccion, MC, XPxToMC, YPxToMC, 1, False)
            padre.hijos.append(hijo_raiz)

    for i, hijo in enumerate(padre.hijos):

        val = alpha_beta(hijo, valor_esperado-ventana, valor_esperado +  ventana, True)

        if val < mejor_val:
            mejor_val = val
            mejor_dir = opciones[i]
    #input("Pause si quiero ver los valores")
    return mejor_dir


