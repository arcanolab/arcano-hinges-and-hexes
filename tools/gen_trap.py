import math, sys
sys.path.insert(0, '.')
from gen_icons import path, svg, C, RR, R, P, f
# Armadilha de urso aberta (vista de cima): barra central com molas, duas mandíbulas em arco
# com dentes para dentro e o pedal quadrado no meio.
CX, CY = 256, 256
def jaw(up, ro=172, ri=146, rt=86, n=4):
    s = -1 if up else 1
    cy = CY + s*20
    pts = [(CX - ro*math.cos(math.pi*i/40), cy + s*ro*math.sin(math.pi*i/40)) for i in range(41)]
    k = 2*n
    a0, a1 = 0.10*math.pi, 0.90*math.pi
    pts.append((CX + ri, cy))
    for i in range(k+1):
        a = a1 - (a1-a0)*i/k
        r = ri if i % 2 == 0 else rt
        pts.append((CX - r*math.cos(a), cy + s*r*math.sin(a)))
    pts.append((CX - ri, cy))
    return P(pts)
bar = path(RR(10, CY-17, 492, 34, 16))
jaws = path(jaw(True), jaw(False))
pan = path(RR(CX-46, CY-46, 92, 92, 14))
out = svg(bar, jaws, pan)
open('module/arcano-doors/icons/trap.svg','w').write(out)
