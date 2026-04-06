import math
def angulo(pacman,p1, p2):
    
    v = [p1[0] - pacman[0], p1[2] - pacman[2]]
    u = [p2[0] - pacman[0], p2[2] - pacman[2]]
    
    
    mag_v = math.sqrt(v[0]**2 + v[1]**2)
    mag_u = math.sqrt(u[0]**2 + u[1]**2)
    
    if mag_v == 0 or mag_u == 0: return 0
    
    
    dot = v[0] * u[0] + v[1] * u[1]
    
    
    cos_theta = max(-1, min(1, dot / (mag_v * mag_u)))
    theta = math.acos(cos_theta) 
    
    return theta / 3.1416