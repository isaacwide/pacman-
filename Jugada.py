import math
from funciones.miklobin import h4
from funciones.diferencia import h3
from funciones.euclidiana import h2
from funciones.man import h1

DEEP_MAX = 4 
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
    
    d = h1(pacmanXY,pos_fantasma) +h2(pacmanXY,pos_fantasma) + h3(pacmanXY,pos_fantasma) + h4(pacmanXY,pos_fantasma)

    return d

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
        if ix < 0 or iz < 0 or ix >= len(XPxToMC) or iz >= len(YPxToMC):
            break
        if XPxToMC[ix] != -1 and YPxToMC[iz] != -1:
            return nueva
    return pos

def get_opciones(celId, dir_actual):
    if celId == 0:
        return [dir_actual]
    opciones = OPTIONS.get(celId, [dir_actual])[:]
    inv = DIR_INV[dir_actual]
    if celId not in [26, 27] and inv in opciones:
        opciones.remove(inv)  # ← quitar la inversa para no rebotar
    return opciones

def alpha_beta(jugada, alpha, beta, es_max, d, MC):
    if jugada.deep == d:
        return heuristica(jugada.pos, jugada.pacmanXY)
    if not jugada.hijos:
        return heuristica(jugada.pos, jugada.pacmanXY)

    if es_max:
        mejor_val = math.inf
        for child in jugada.hijos:
            val = alpha_beta(child, alpha, beta, False, d, MC)
            mejor_val = min(mejor_val, val)
            beta = min(beta, val)
            if beta <= alpha:
                break
        return mejor_val
    else:
        mejor_val = -math.inf
        for child in jugada.hijos:
            val = alpha_beta(child, alpha, beta, True, d, MC)
            mejor_val = max(mejor_val, val)
            alpha = max(alpha, val)
            if beta <= alpha:
                break
        return mejor_val
    
def generarArbol(nodo, celId, pacmanXY, dir_actual, MC, XPxToMC, YPxToMC, profundidad, nodo_max):
    if profundidad < DEEP_MAX:
        pos = nodo.pos
        ix = pos[0] - 20
        iz = pos[2] - 20
        if ix < 0 or iz < 0 or ix >= len(XPxToMC) or iz >= len(YPxToMC):
            return nodo
        
        mc_x = XPxToMC[ix]
        mc_z = YPxToMC[iz]
        celId = MC[mc_z][mc_x]
        opciones = get_opciones(celId, dir_actual)

        nodo_max_hijo = not nodo_max

        if nodo_max:
            for direccion in opciones:
                nueva_pos = simular_movimiento(pos, direccion, XPxToMC, YPxToMC)
                if nueva_pos == pos:
                    continue
                hijo = Jugada(nueva_pos, nodo, [], nodo.deep + 1, pacmanXY)  # ← pacmanXY igual
                generarArbol(hijo, celId, pacmanXY, direccion, MC, XPxToMC, YPxToMC, profundidad + 1, nodo_max_hijo)
                nodo.hijos.append(hijo)
        else:
            px, _, pz = pacmanXY
            pac_pos = [px, 1, pz]
            pac_ix = pac_pos[0] - 20
            pac_iz = pac_pos[2] - 20
            if pac_ix < 0 or pac_iz < 0 or pac_ix >= len(XPxToMC) or pac_iz >= len(YPxToMC):
                return nodo
            pac_mc_x = XPxToMC[pac_ix]
            pac_mc_z = YPxToMC[pac_iz]
            if pac_mc_x == -1 or pac_mc_z == -1:
                return nodo
            pac_celId = MC[pac_mc_z][pac_mc_x]
            pac_opciones = OPTIONS.get(pac_celId, [0])[:]

            for direccion in pac_opciones:
                nueva_pac_pos = simular_movimiento(pac_pos, direccion, XPxToMC, YPxToMC)
                if nueva_pac_pos == pac_pos:
                    continue
                nueva_pacmanXY = (nueva_pac_pos[0], 1, nueva_pac_pos[2])
                hijo = Jugada(pos, nodo, [], nodo.deep + 1, nueva_pacmanXY)  # ← pacmanXY actualizado
                generarArbol(hijo, celId, nueva_pacmanXY, dir_actual, MC, XPxToMC, YPxToMC, profundidad + 1, nodo_max_hijo)
                nodo.hijos.append(hijo)

            else:
                return nodo

    return nodo


def mejor_path(celId, pacmanXY, position, MC, XPxToMC, YPxToMC):
    opciones = OPTIONS.get(celId, [0])[:]
    nodo_max = True
    
    padre = Jugada(position, None, [], 0, pacmanXY)  # ← agrega pacmanXY
    generarArbol(padre, celId, pacmanXY, opciones[0], MC, XPxToMC, YPxToMC, padre.deep, nodo_max)
    
    mejor_dir = opciones[0]
    mejor_val = math.inf

    for i, hijo in enumerate(padre.hijos):
        val = alpha_beta(hijo, -math.inf, math.inf, False, DEEP_MAX, MC)  # ← sin pacmanXY
        if val < mejor_val:
            mejor_val = val
            mejor_dir = opciones[i]

    return mejor_dir


