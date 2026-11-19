"""Segundo lote de ícones do Arcano Lab (tipos novos, estados extras e ações).
Reaproveita as primitivas e o estilo de gen_icons.py."""
import math, os
from gen_icons import (OUT, STYLE, DARK, f, R, RR, C, E, P, ARCH, ARCH_FRAME, RING, STAR,
                       quad_map, QR, path, line, svg, add_lock)


def stroke(d, w=14, color="#000000"):
    cut = ' data-cut="1"' if color == "#000000" else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{cut}/>'


def wire(d, w=16):
    """Linha branca com contorno fino (correntes, cordas) — fica visível, não é recorte."""
    return (f'<path d="{d}" fill="none" stroke="#000000" stroke-width="{w + 8}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def chord_rect(cx, cy, r, x, w, pad=18):
    """Retângulo vertical (x..x+w) cortado para caber dentro do círculo, com folga pad."""
    xm = max(abs(x - cx), abs(x + w - cx))
    if xm >= r - pad:
        return ""
    h = math.sqrt((r - pad) ** 2 - xm ** 2)
    return R(x, cy - h, w, 2 * h)


# ---------- 13. Porta de taverna (vaivém) ----------
def saloon_leaf(x, w, flip=False):
    # topo recortado em curva, ripas horizontais recortadas
    y0, y1 = 150, 370
    if not flip:
        d = f"M{x} {y0+30}Q{x+w*0.5} {y0-10} {x+w} {y0}V{y1}H{x}Z"
    else:
        d = f"M{x} {y0}Q{x+w*0.5} {y0-10} {x+w} {y0+30}V{y1}H{x}Z"
    slats = "".join(R(x + 26, y, w - 52, 24) for y in (222, 290))
    return path(d, slats)


def saloon_frame():
    return [path(R(72, 40, 28, 452)), path(R(412, 40, 28, 452)), path(R(72, 40, 368, 24))]


def saloon_closed():
    return svg(*saloon_frame(), saloon_leaf(102, 152), saloon_leaf(258, 152, flip=True))


def saloon_open():
    ql = [(100, 160), (36, 130), (36, 400), (100, 370)]
    qr = [(412, 160), (476, 130), (476, 400), (412, 370)]
    els = [path(R(100, 64, 312, 428), style=DARK)] + saloon_frame()
    for q in (ql, qr):
        els.append(path(P(q), *(QR(q, 0.2, v, 0.8, v + 0.1) for v in (0.32, 0.62))))
    return svg(*els)


# ---------- 14. Porta redonda ----------
def round_closed():
    ring = RING(256, 256, 232, 204)
    door = C(256, 256, 196)
    slits = "".join(chord_rect(256, 256, 196, x, 22, pad=34) for x in (170, 320))
    return svg(path(ring), path(door, slits), path(C(256, 256, 32)),
               path(R(40, 440, 432, 40)))


def round_open():
    return svg(
        path(C(256, 256, 204), style=DARK),
        path(RING(256, 256, 232, 204)),
        path(E(80, 270, 46, 190)),
        path(C(96, 270, 16)),
        path(R(40, 440, 432, 40)),
    )


# ---------- 15. Cripta ----------
def skull(cx, cy, s=1.0):
    head = (f"M{f(cx-60*s)} {f(cy)}A{f(60*s)} {f(60*s)} 0 1 1 {f(cx+60*s)} {f(cy)}V{f(cy+30*s)}"
            f"H{f(cx+36*s)}V{f(cy+60*s)}H{f(cx-36*s)}V{f(cy+30*s)}H{f(cx-60*s)}Z")
    eyes = C(cx - 26 * s, cy + 4 * s, 18 * s) + C(cx + 26 * s, cy + 4 * s, 18 * s)
    return path(head, eyes)


def crypt_frame():
    return path(ARCH_FRAME(72, 32, 368, 460, 36))


def crypt_closed():
    slab = ARCH(108, 68, 296, 424)
    return svg(crypt_frame(), path(slab), skull(256, 240, 1.3), path(R(160, 400, 192, 30)))


def crypt_open():
    slab = ARCH(262, 92, 236, 400)
    return svg(path(ARCH(108, 68, 296, 424), style=DARK), crypt_frame(),
               f'<g transform="translate(0,0)">{path(slab)}</g>',
               path(R(300, 404, 160, 30)))


# ---------- 16. Ponte levadiça ----------
def tower():
    return path(P([(40, 492), (40, 60), (100, 60), (100, 96), (160, 96), (160, 60), (220, 60), (220, 96),
                   (292, 96), (292, 60), (352, 60), (352, 96), (412, 96), (412, 60), (472, 60), (472, 492)]),
                ARCH(146, 196, 220, 296))


def drawbridge_closed():
    bridge = R(150, 210, 212, 282)
    planks = "".join(R(x, 240, 20, 230) for x in (208, 284))
    return svg(path(bridge, planks), tower(),
               wire("M112 150L156 222", 14), wire("M400 150L356 222", 14),
               path(C(112, 150, 18)), path(C(400, 150, 18)))


def drawbridge_open():
    q = [(150, 492), (362, 492), (470, 508), (42, 508)]
    bridge = [(150, 440), (362, 440), (480, 508), (32, 508)]
    els = [path(ARCH(146, 196, 220, 296), style=DARK), tower()]
    els.append(path(P(bridge)))
    els.append(wire("M112 150L70 450", 14))
    els.append(wire("M400 150L442 450", 14))
    els.append(path(C(112, 150, 14)))
    els.append(path(C(400, 150, 14)))
    return svg(*els)


# ---------- 17. Cofre ----------
def vault_door(cx, cy, r):
    els = [path(C(cx, cy, r), C(cx, cy, r - 30))]
    els.append(path(C(cx, cy, r - 30)))
    wheel = RING(cx, cy, 86, 60)
    els.append(path(wheel))
    spokes = "".join(P([(cx + 70 * math.cos(math.radians(a - 6)), cy + 70 * math.sin(math.radians(a - 6))),
                        (cx + 70 * math.cos(math.radians(a + 6)), cy + 70 * math.sin(math.radians(a + 6))),
                        (cx + 14 * math.cos(math.radians(a + 40)), cy + 14 * math.sin(math.radians(a + 40))),
                        (cx + 14 * math.cos(math.radians(a - 40)), cy + 14 * math.sin(math.radians(a - 40)))])
                     for a in (90, 210, 330))
    els.append(path(spokes))
    els.append(path(C(cx, cy, 22)))
    return els


def vault_frame():
    return path(RING(256, 256, 244, 214))


def vault_closed():
    return svg(vault_frame(), *vault_door(256, 256, 206))


def vault_open():
    door = E(420, 256, 70, 210)
    return svg(vault_frame(), path(door), path(E(420, 256, 30, 92)), path(R(412, 244, 16, 24)))


# ---------- 18. Porta sci-fi ----------
SCI_OUT = [(120, 32), (392, 32), (456, 96), (456, 492), (56, 492), (56, 96)]
SCI_IN = [(140, 64), (372, 64), (424, 116), (424, 492), (88, 492), (88, 116)]


def scifi_closed():
    left = P([(140, 64), (252, 64), (252, 492), (88, 492), (88, 116)])
    right = P([(260, 64), (372, 64), (424, 116), (424, 492), (260, 492)])
    return svg(path(P(SCI_OUT), P(SCI_IN)),
               path(left, R(190, 230, 34, 120)), path(right, R(288, 230, 34, 120)),
               path(R(150, 100, 56, 22), R(306, 100, 56, 22)))


def scifi_open():
    return svg(path(P(SCI_IN), style=DARK), path(P(SCI_OUT), P(SCI_IN)),
               path(P([(140, 64), (164, 64), (164, 492), (88, 492), (88, 116)])),
               path(P([(348, 64), (372, 64), (424, 116), (424, 492), (348, 492)])),
               path(R(110, 240, 28, 100)), path(R(374, 240, 28, 100)))


# ---------- 19. Portal mágico ----------
def portal_ring():
    els = [path(RING(256, 236, 200, 160))]
    els.append(path(P([(150, 400), (362, 400), (420, 492), (92, 492)])))
    return els


def spiral(cx, cy, turns=2.2, r0=10, r1=140, arms=3):
    out = []
    for k in range(arms):
        pts = []
        n = 60
        for i in range(n + 1):
            t = i / n
            a = 2 * math.pi * turns * t + k * 2 * math.pi / arms
            r = r0 + (r1 - r0) * t
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
        out.append(wire(d, 22))
    return out


def portal_closed():
    return svg(path(C(256, 236, 160)), *portal_ring(),
               path(STAR(256, 236, 80, 28, n=4)))


def portal_open():
    return svg(path(C(256, 236, 160), style=DARK), *spiral(256, 236, 0.8, 10, 120, 2), *portal_ring())


# ---------- 20. Entrada de caverna ----------
ROCK = P([(20, 492), (52, 330), (110, 210), (190, 120), (290, 96), (380, 150), (448, 260), (492, 492)])
MOUTH = "M140 492V360Q140 230 256 230Q372 230 372 360V492Z"


def cave_closed():
    els = [path(ROCK), line(190, 120, 230, 200, w=14), line(380, 150, 340, 210, w=14)]
    els.append(path(MOUTH, style=DARK))
    for cx, cy, r in ((196, 430, 70), (316, 430, 70), (256, 316, 62)):
        els.append(path(C(cx, cy, r)))
    return svg(*els)


def cave_open():
    return svg(path(ROCK, MOUTH), line(190, 120, 230, 200, w=14), line(380, 150, 340, 210, w=14),
               path(MOUTH, style=DARK), path(C(96, 452, 40)), path(C(424, 452, 40)))


# ---------- 21. Grade de esgoto ----------
def grate(cx, cy, rx, ry, slots=True):
    d = E(cx, cy, rx, ry)
    if slots:
        for i, dx in enumerate((-0.5, 0.0, 0.5)):
            x = cx + dx * rx
            h = ry * math.sqrt(max(0, 1 - (dx * 1.0) ** 2)) * 0.78
            d += R(x - 18, cy - h, 36, 2 * h)
    return d


def sewer_closed():
    return svg(path(E(256, 300, 230, 120), E(256, 300, 200, 100)), path(grate(256, 300, 196, 96)))


def sewer_open():
    return svg(path(E(256, 300, 230, 120), E(256, 300, 200, 100)), path(E(256, 300, 200, 100), style=DARK),
               path(grate(380, 140, 120, 56)))


# ---------- 22. Porta de árvore ----------
CANOPY = C(150, 190, 110) + C(362, 190, 110) + C(256, 130, 120) + C(256, 250, 110)
TRUNK = "M150 492Q186 460 190 400V300H322V400Q326 460 362 492Z"
TREE_DOOR = ARCH(214, 330, 84, 162)


def tree_base():
    # contorno grosso da copa unida: borda preta embaixo, preenchimento branco por cima
    return [f'<path d="{CANOPY}" fill="#000000" stroke="#000000" stroke-width="24" stroke-linejoin="round"/>',
            path(TRUNK), f'<path d="{CANOPY}" fill="#ffffff" stroke="none"/>']


def tree_closed():
    return svg(*tree_base(), path(TREE_DOOR), line(256, 352, 256, 486, w=14), path(C(282, 420, 10)))


def tree_open():
    return svg(*tree_base(), path(TREE_DOOR, style=DARK))


# ---------- 23. Tenda ----------
TENT = P([(256, 40), (488, 470), (24, 470)])


def tent_closed():
    return svg(path(TENT), stroke("M256 70L256 470", 16),
               path(R(8, 462, 496, 28)), path(C(256, 40, 18)))


def tent_open():
    door = P([(256, 150), (346, 470), (166, 470)])
    flap_l = P([(256, 150), (166, 470), (120, 470), (200, 300)])
    flap_r = P([(256, 150), (346, 470), (392, 470), (312, 300)])
    return svg(path(TENT, door), path(door, style=DARK), path(flap_l), path(flap_r),
               path(R(8, 462, 496, 28)), path(C(256, 40, 18)))


# ---------- 24. Estante giratória ----------
def shelf(q):
    els = [path(P(q))]
    for v0, v1 in ((0.07, 0.3), (0.38, 0.61), (0.69, 0.92)):
        els.append(path(QR(q, 0.08, v0, 0.92, v1), style=DARK))
        for u, top in ((0.12, 0.02), (0.31, 0.06), (0.5, 0.02)):
            els.append(path(QR(q, u, v0 + top, u + 0.15, v1)))
    return els


def bookshelf_closed():
    return svg(*shelf([(80, 40), (432, 40), (432, 488), (80, 488)]), path(R(60, 24, 392, 22)))


def bookshelf_open():
    return svg(path(R(80, 46, 352, 442), style=DARK),
               *shelf([(204, 70), (300, 40), (300, 488), (204, 458)]), path(R(60, 24, 392, 22)))


# ---------- 25. Escotilha de navio ----------
def hatch_frame():
    return path(RR(60, 28, 392, 464, 196), RR(100, 68, 312, 384, 156))


def hatch_closed():
    els = [hatch_frame(), path(RR(108, 76, 296, 368, 148))]
    els.append(path(RING(256, 260, 86, 58)))
    els.append(path(R(244, 186, 24, 148), R(182, 248, 148, 24)))
    return svg(*els)


def hatch_open():
    return svg(path(RR(100, 68, 312, 384, 156), style=DARK), hatch_frame(),
               path(RR(408, 80, 76, 360, 38)))


# ---------- 26. Portão de jardim ----------
def picket(x, y0=200, w=26, h=260):
    return P([(x, y0 + 26), (x + w / 2, y0), (x + w, y0 + 26), (x + w, y0 + h), (x, y0 + h)])


def fence():
    els = []
    for x in (24, 86, 394, 456):
        els.append(path(picket(x, w=34)))
    els.append(path(R(16, 280, 132, 26)))
    els.append(path(R(364, 280, 132, 26)))
    els.append(path(R(144, 150, 30, 330)))
    els.append(path(R(338, 150, 30, 330)))
    els.append(path(C(159, 140, 22)))
    els.append(path(C(353, 140, 22)))
    return els


def garden_closed():
    els = fence()
    for x in (186, 238, 290):
        els.append(path(picket(x, 190, 36, 266)))
    els.append(path(R(174, 270, 164, 28), R(174, 390, 164, 28)))
    return svg(*els)


def garden_open():
    q = [(174, 200), (70, 160), (70, 504), (174, 470)]
    els = fence()
    els.append(path(P(q), QR(q, 0.2, 0.1, 0.8, 0.4), QR(q, 0.2, 0.55, 0.8, 0.9)))
    return svg(*els)


# ---------- estados extras ----------
def bg(cx, cy, s):
    return path(C(cx, cy, 200 * s))


def T(cx, cy, s, pts):
    return [(cx + x * s, cy + y * s) for x, y in pts]


def st_trapped(cx=256, cy=256, s=1.0):
    tri = P(T(cx, cy, s, [(0, -150), (150, 110), (-150, 110)]))
    bang = R(cx - 14 * s, cy - 70 * s, 28 * s, 110 * s) + C(cx, cy + 70 * s, 16 * s)
    return [bg(cx, cy, s), path(tri, bang)]


def st_broken(cx=256, cy=256, s=1.0):
    a = P(T(cx, cy, s, [(-90, -150), (40, -150), (10, -60), (40, -10), (-20, 60), (0, 150), (-90, 150)]))
    b = P(T(cx, cy, s, [(60, -150), (110, -150), (110, 150), (24, 150), (4, 64), (64, -10), (34, -60)]))
    return [bg(cx, cy, s), path(a), f'<g transform="rotate(8 {f(cx)} {f(cy)})">{path(b)}</g>']


def flame_d(cx, cy, s):
    p = T(cx, cy, s, [(0, -160), (60, -60), (110, 20), (100, 90), (50, 150), (-50, 150), (-100, 90), (-110, 20), (-50, -40)])
    (x0, y0), (x1, y1), (x2, y2), (x3, y3), (x4, y4), (x5, y5), (x6, y6), (x7, y7), (x8, y8) = p
    return (f"M{f(x0)} {f(y0)}Q{f(cx+20*s)} {f(cy-90*s)} {f(x1)} {f(y1)}Q{f(cx+130*s)} {f(cy-40*s)} {f(x3)} {f(y3)}"
            f"Q{f(cx+80*s)} {f(cy+160*s)} {f(cx)} {f(cy+150*s)}Q{f(cx-80*s)} {f(cy+160*s)} {f(x6)} {f(y6)}"
            f"Q{f(cx-130*s)} {f(cy-10*s)} {f(x8)} {f(y8)}Q{f(cx-30*s)} {f(cy-10*s)} {f(cx-10*s)} {f(cy-50*s)}"
            f"Q{f(cx+10*s)} {f(cy-100*s)} {f(x0)} {f(y0)}Z")


def st_burnt(cx=256, cy=256, s=1.0):
    inner = (f"M{f(cx)} {f(cy-10*s)}Q{f(cx+60*s)} {f(cy+40*s)} {f(cx+40*s)} {f(cy+100*s)}"
             f"Q{f(cx)} {f(cy+130*s)} {f(cx-40*s)} {f(cy+100*s)}Q{f(cx-50*s)} {f(cy+40*s)} {f(cx)} {f(cy-10*s)}Z")
    return [bg(cx, cy, s), path(flame_d(cx, cy - 10 * s, s * 0.95), inner)]


def st_frozen(cx=256, cy=256, s=1.0):
    els = [bg(cx, cy, s)]
    d = ""
    for a in (90, 210, 330, 30, 150, 270):
        x, y = cx + 130 * s * math.cos(math.radians(a)), cy + 130 * s * math.sin(math.radians(a))
        d += f"M{f(cx)} {f(cy)}L{f(x)} {f(y)}"
        for side in (-1, 1):
            bx, by = cx + 80 * s * math.cos(math.radians(a)), cy + 80 * s * math.sin(math.radians(a))
            ex = bx + 44 * s * math.cos(math.radians(a + side * 45))
            ey = by + 44 * s * math.sin(math.radians(a + side * 45))
            d += f"M{f(bx)} {f(by)}L{f(ex)} {f(ey)}"
    els.append(stroke(d, 46 * s + 8) + stroke(d, 46 * s - 14, "#ffffff"))
    return els


def key_d(cx, cy, s):
    bow = C(cx - 90 * s, cy, 56 * s) + C(cx - 90 * s, cy, 26 * s)
    shaft = P(T(cx, cy, s, [(-40, -14), (140, -14), (140, 60), (114, 60), (114, 14), (90, 14), (90, 46), (64, 46), (64, 14), (-40, 14)]))
    return bow, shaft


def st_key(cx=256, cy=256, s=1.0):
    bow, shaft = key_d(cx, cy - 10 * s, s)
    return [bg(cx, cy, s), path(shaft), path(bow)]


def st_riddle(cx=256, cy=256, s=1.0):
    bubble = (f"M{f(cx-140*s)} {f(cy-120*s)}H{f(cx+140*s)}Q{f(cx+160*s)} {f(cy-120*s)} {f(cx+160*s)} {f(cy-100*s)}"
              f"V{f(cy+50*s)}Q{f(cx+160*s)} {f(cy+70*s)} {f(cx+140*s)} {f(cy+70*s)}H{f(cx-30*s)}L{f(cx-90*s)} {f(cy+140*s)}"
              f"L{f(cx-80*s)} {f(cy+70*s)}H{f(cx-140*s)}Q{f(cx-160*s)} {f(cy+70*s)} {f(cx-160*s)} {f(cy+50*s)}"
              f"V{f(cy-100*s)}Q{f(cx-160*s)} {f(cy-120*s)} {f(cx-140*s)} {f(cy-120*s)}Z")
    q = (f"M{f(cx-42*s)} {f(cy-50*s)}A{f(42*s)} {f(42*s)} 0 1 1 {f(cx+14*s)} {f(cy-12*s)}"
         f"Q{f(cx)} {f(cy-4*s)} {f(cx)} {f(cy+14*s)}")
    return [bg(cx, cy, s), path(bubble), stroke(q, 34 * s), path(C(cx, cy + 46 * s, 20 * s), style='fill="#000000"')]


def ghost_d(cx, cy, s):
    d = (f"M{f(cx-110*s)} {f(cy+140*s)}V{f(cy-30*s)}A{f(110*s)} {f(110*s)} 0 0 1 {f(cx+110*s)} {f(cy-30*s)}"
         f"V{f(cy+140*s)}")
    for i in range(4):
        x0 = cx + 110 * s - i * 55 * s
        d += f"Q{f(x0-27*s)} {f(cy+100*s)} {f(x0-55*s)} {f(cy+140*s)}"
    d += "Z"
    eyes = E(cx - 40 * s, cy - 30 * s, 18 * s, 26 * s) + E(cx + 40 * s, cy - 30 * s, 18 * s, 26 * s)
    mouth = E(cx, cy + 40 * s, 22 * s, 30 * s)
    return d + eyes + mouth


def st_haunted(cx=256, cy=256, s=1.0):
    return [bg(cx, cy, s), path(ghost_d(cx, cy - 6 * s, s))]


def eye_d(cx, cy, s, w=150, h=80):
    return (f"M{f(cx-w*s)} {f(cy)}Q{f(cx)} {f(cy-h*2*s)} {f(cx+w*s)} {f(cy)}Q{f(cx)} {f(cy+h*2*s)} {f(cx-w*s)} {f(cy)}Z")


def st_watched(cx=256, cy=256, s=1.0):
    return [bg(cx, cy, s), path(eye_d(cx, cy, s), C(cx, cy, 52 * s)), path(C(cx, cy, 30 * s), style='fill="#000000"')]


# ---------- ações ----------
def ui_listen():
    ear = ("M200 130Q210 50 300 50Q400 56 404 170Q406 250 340 300Q300 330 296 380Q292 450 230 460"
           "Q170 466 150 410L196 392Q206 418 230 414Q252 410 254 376Q260 300 316 262Q362 230 360 170"
           "Q356 100 300 98Q250 100 246 140Z")
    inner = "M262 190Q270 140 304 146Q336 152 330 196Q326 230 296 250L282 226Q302 210 302 190Q300 174 290 174Q282 176 280 196Z"
    return svg(path(ear), path(inner), stroke("M110 200Q76 256 110 312", 22), stroke("M62 168Q14 256 62 344", 22))


def peek_icon():
    hole = "M256 40A110 110 0 0 1 320 240L376 472H136L192 240A110 110 0 0 1 256 40Z"
    eye = eye_d(256, 150, 0.6, 150, 80)
    return svg(path(hole), path(eye, style=DARK), path(C(256, 150, 30)))


def ui_peek():
    hole = ("M256 40A110 110 0 0 1 320 240L376 472H136L192 240A110 110 0 0 1 256 40Z")
    return svg(path(hole), path(eye_d(256, 150, 0.52, 150, 80), C(256, 150, 26)), path(C(256, 150, 12), style='fill="#000000"'))


def ui_force():
    boot = ("M140 60H280V250L420 300Q470 316 470 360V420H140Z")
    sole = R(132, 420, 346, 40)
    burst = STAR(110, 400, 100, 44, n=8)
    return svg(path(burst), path(boot, R(140, 110, 140, 18)), path(sole),
               stroke("M300 196L360 150", 20), stroke("M322 240L400 216", 20))


def ui_picklock():
    els = []
    els.append(padlock_big())
    els.append(stroke("M256 330L420 120", 36) + stroke("M256 330L420 120", 16, "#ffffff"))
    els.append(stroke("M420 120L456 102L466 136", 36) + stroke("M420 120L456 102L466 136", 16, "#ffffff"))
    els.append(stroke("M262 340L466 300", 36) + stroke("M262 340L466 300", 16, "#ffffff"))
    els.append(stroke("M466 300L488 334", 36) + stroke("M466 300L488 334", 16, "#ffffff"))
    return svg(*els)


def padlock_big():
    from gen_icons import padlock
    return f'<g transform="translate(-120,-90) scale(1.5)">{padlock(256, 280)}</g>'


def ui_noise():
    door = R(196, 120, 120, 280)
    els = [path(door), path(C(286, 264, 16))]
    for k, r in enumerate((70, 140)):
        w = 26
        els.append(stroke(f"M{f(196-r*0.35)} {f(260-r)}Q{f(196-r)} 260 {f(196-r*0.35)} {f(260+r)}", w + 8)
                   + stroke(f"M{f(196-r*0.35)} {f(260-r)}Q{f(196-r)} 260 {f(196-r*0.35)} {f(260+r)}", w - 2, "#ffffff"))
        els.append(stroke(f"M{f(316+r*0.35)} {f(260-r)}Q{f(316+r)} 260 {f(316+r*0.35)} {f(260+r)}", w + 8)
                   + stroke(f"M{f(316+r*0.35)} {f(260-r)}Q{f(316+r)} 260 {f(316+r*0.35)} {f(260+r)}", w - 2, "#ffffff"))
    els.append(path(R(150, 400, 212, 20)))
    return svg(*els)


TYPES2 = {
    "saloon": (saloon_closed, saloon_open),
    "round": (round_closed, round_open),
    "crypt": (crypt_closed, crypt_open),
    "drawbridge": (drawbridge_closed, drawbridge_open),
    "vault": (vault_closed, vault_open),
    "scifi": (scifi_closed, scifi_open),
    "portal": (portal_closed, portal_open),
    "cave": (cave_closed, cave_open),
    "sewer-grate": (sewer_closed, sewer_open),
    "tree": (tree_closed, tree_open),
    "tent": (tent_closed, tent_open),
    "bookshelf": (bookshelf_closed, bookshelf_open),
    "ship-hatch": (hatch_closed, hatch_open),
    "garden-gate": (garden_closed, garden_open),
}
STATES2 = {"trapped": st_trapped, "broken": st_broken, "burnt": st_burnt, "frozen": st_frozen,
           "key-required": st_key, "riddle": st_riddle, "haunted": st_haunted, "watched": st_watched}
ACTIONS = {"listen": ui_listen, "peek": ui_peek, "force": ui_force, "pick-lock": ui_picklock, "noise": ui_noise}


def main():
    n = 0
    for name, (closed, opened) in TYPES2.items():
        c = closed()
        for fn, txt in ((f"{name}-closed.svg", c), (f"{name}-open.svg", opened()), (f"{name}-locked.svg", add_lock(c))):
            open(os.path.join(OUT, fn), "w").write(txt)
            n += 1
    for name, fn in STATES2.items():
        open(os.path.join(OUT, f"state-{name}.svg"), "w").write(svg(*fn()))
        open(os.path.join(OUT, f"state-{name}-overlay.svg"), "w").write(svg(*fn(cx=108, cy=108, s=0.46)))
        n += 2
    open(os.path.join(OUT, "peek.svg"), "w").write(peek_icon())
    for name, fn in ACTIONS.items():
        open(os.path.join(OUT, f"action-{name}.svg"), "w").write(fn())
        n += 1
    print(n, "arquivos")


if __name__ == "__main__":
    main()
