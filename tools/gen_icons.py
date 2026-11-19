"""Gera os ícones de porta do Arcano Lab no estilo dos ícones nativos do Foundry:
silhueta branca, contorno preto (stroke 4), viewBox 512x512, recortes via evenodd."""
import math, os, re

OUT = os.path.join(os.path.dirname(__file__), "icons")
os.makedirs(OUT, exist_ok=True)

STYLE = 'fill="#ffffff" fill-opacity="1" stroke="#000000" stroke-opacity="1" stroke-width="4" stroke-linejoin="round" fill-rule="evenodd"'
DARK = 'fill="#000000" stroke="#000000" stroke-width="4" stroke-linejoin="round" data-cut="1"'


def f(n):
    return f"{n:.1f}".rstrip("0").rstrip(".")


# ---------- primitivas (subpaths) ----------
def R(x, y, w, h):
    return f"M{f(x)} {f(y)}H{f(x+w)}V{f(y+h)}H{f(x)}Z"


def RR(x, y, w, h, r):
    return (f"M{f(x+r)} {f(y)}H{f(x+w-r)}A{f(r)} {f(r)} 0 0 1 {f(x+w)} {f(y+r)}V{f(y+h-r)}"
            f"A{f(r)} {f(r)} 0 0 1 {f(x+w-r)} {f(y+h)}H{f(x+r)}A{f(r)} {f(r)} 0 0 1 {f(x)} {f(y+h-r)}"
            f"V{f(y+r)}A{f(r)} {f(r)} 0 0 1 {f(x+r)} {f(y)}Z")


def C(cx, cy, r):
    return f"M{f(cx-r)} {f(cy)}A{f(r)} {f(r)} 0 1 0 {f(cx+r)} {f(cy)}A{f(r)} {f(r)} 0 1 0 {f(cx-r)} {f(cy)}Z"


def E(cx, cy, rx, ry):
    return f"M{f(cx-rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx+rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx-rx)} {f(cy)}Z"


def P(pts):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"


def ARCH(x, y, w, h):
    r = w / 2
    return f"M{f(x)} {f(y+h)}V{f(y+r)}A{f(r)} {f(r)} 0 0 1 {f(x+w)} {f(y+r)}V{f(y+h)}Z"


def ARCH_FRAME(x, y, w, h, t):
    """Moldura em arco (U invertido) de espessura t, aberta embaixo."""
    r = w / 2
    cx, cy = x + r, y + r
    ri = r - t
    return (f"M{f(x)} {f(y+h)}V{f(cy)}A{f(r)} {f(r)} 0 0 1 {f(x+w)} {f(cy)}V{f(y+h)}H{f(x+w-t)}"
            f"V{f(cy)}A{f(ri)} {f(ri)} 0 0 0 {f(x+t)} {f(cy)}V{f(y+h)}Z")


def RING(cx, cy, ro, ri):
    return C(cx, cy, ro) + C(cx, cy, ri)


def STAR(cx, cy, ro, ri, n=4, rot=-90):
    pts = []
    for i in range(2 * n):
        r = ro if i % 2 == 0 else ri
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return P(pts)


def quad_map(q, u, v):
    """Mapeia (u,v) do quadrado unitário para o quadrilátero q = [tl, tr, br, bl]."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = q
    tx, ty = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    bx, by = x3 + (x2 - x3) * u, y3 + (y2 - y3) * u
    return tx + (bx - tx) * v, ty + (by - ty) * v


def QR(q, u0, v0, u1, v1):
    """Retângulo (em coordenadas u,v) desenhado dentro do quadrilátero q."""
    return P([quad_map(q, u0, v0), quad_map(q, u1, v0), quad_map(q, u1, v1), quad_map(q, u0, v1)])


def path(*subs, style=STYLE):
    return f'<path d="{"".join(subs)}" {style}/>'


def line(x1, y1, x2, y2, w=14, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" fill="none" stroke="#000000" '
            f'stroke-width="{w}" stroke-linecap="round"{d} data-cut="1"/>')


def _split(el):
    """Separa uma string com vários <path/> em tags individuais (grupos <g> ficam inteiros)."""
    if "<g" in el:
        return [el]
    return re.findall(r"<path[^>]*/>", el) or [el]


def svg(*els):
    """Monta o SVG. Elementos marcados com data-cut viram RECORTES (transparentes) em tudo que
    foi desenhado antes deles — igual aos ícones do Foundry, onde aberturas e detalhes são vazados."""
    defs, body, n = [], [], 0
    for el in els:
        if not el:
            continue
        for part in _split(el):
            if 'data-cut="1"' in part:
                n += 1
                cut = part.replace(' data-cut="1"', "")
                defs.append(f'<mask id="c{n}" maskUnits="userSpaceOnUse" x="0" y="0" width="512" height="512">'
                            f'<rect width="512" height="512" fill="#ffffff"/>{cut}</mask>')
                body = [f'<g mask="url(#c{n})">' + "".join(body) + "</g>"]
            else:
                body.append(part)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">'
            + (f"<defs>{''.join(defs)}</defs>" if defs else "") + "".join(body) + "</svg>")


# ---------- peças reutilizáveis ----------
def padlock(cx, cy, s=1.0):
    def S(v):
        return v * s
    shackle = (f"M{f(cx-S(34))} {f(cy-S(8))}V{f(cy-S(40))}A{f(S(34))} {f(S(34))} 0 0 1 {f(cx+S(34))} {f(cy-S(40))}"
               f"V{f(cy-S(8))}H{f(cx+S(18))}V{f(cy-S(40))}A{f(S(18))} {f(S(18))} 0 0 0 {f(cx-S(18))} {f(cy-S(40))}"
               f"V{f(cy-S(8))}Z")
    body = RR(cx - S(52), cy - S(14), S(104), S(84), S(12))
    key = (f"M{f(cx-S(6))} {f(cy+S(24))}L{f(cx-S(11))} {f(cy+S(52))}H{f(cx+S(11))}L{f(cx+S(6))} {f(cy+S(24))}"
           f"A{f(S(12))} {f(S(12))} 0 1 0 {f(cx-S(6))} {f(cy+S(24))}Z")
    return path(shackle) + path(body, key)


def lock_badge():
    cx, cy = 400, 404
    return path(C(cx, cy, 96)) + padlock(cx, cy + 4, 1.05)


def door_frame():
    return path(P([(92, 492), (92, 28), (420, 28), (420, 492), (392, 492), (392, 56), (120, 56), (120, 492)]))


# ---------- 1. Porta de madeira ----------
def wood_closed():
    body = R(120, 40, 272, 444)
    slits = "".join(R(x, 84, 22, 360) for x in (196, 290))
    return svg(
        path(body, slits),
        path(R(120, 104, 176, 30), R(120, 382, 176, 30)),
        path(C(352, 262, 22)),
    )


def wood_open():
    q = [(120, 58), (26, 22), (26, 504), (120, 484)]
    return svg(door_frame(), path(R(120, 56, 272, 432), style=DARK), wood_leaf_mirror(q))


def wood_leaf_mirror(q):
    # dobradiças do lado do batente (u=0 é o batente)
    qq = [q[0], q[1], q[2], q[3]]
    leaf = path(P(qq), *(QR(qq, u, 0.1, u + 0.12, 0.9) for u in (0.3, 0.62)))
    straps = path(QR(qq, 0.0, 0.17, 0.6, 0.23), QR(qq, 0.0, 0.77, 0.6, 0.83))
    knob = path(C(*quad_map(qq, 0.86, 0.52), 16))
    return leaf + straps + knob


# ---------- 2. Porta reforçada de ferro ----------
def iron_closed():
    body = R(120, 40, 272, 444)
    grille = RR(190, 88, 132, 80, 10)
    els = [path(body, grille)]
    els.append(path(R(246, 88, 20, 80)))
    els.append(path(R(120, 206, 272, 44), R(120, 384, 272, 44)))
    els.append(path(RING(340, 310, 34, 14)))
    return svg(*els)


def iron_open():
    q = [(120, 58), (26, 22), (26, 504), (120, 484)]
    els = [door_frame(), path(R(120, 56, 272, 432), style=DARK)]
    els.append(path(P(q), QR(q, 0.28, 0.1, 0.82, 0.26)))
    els.append(path(QR(q, 0.0, 0.38, 1.0, 0.47), QR(q, 0.0, 0.78, 1.0, 0.87)))
    return svg(*els)


# ---------- 3. Janela ----------
def window_closed():
    frame = R(72, 72, 368, 336)
    panes = R(100, 100, 146, 130) + R(266, 100, 146, 130) + R(100, 250, 146, 130) + R(266, 250, 146, 130)
    return svg(
        path(frame, panes),
        path(R(48, 404, 416, 36)),
        path(R(60, 52, 392, 24)),
    )


def window_open():
    frame = R(72, 72, 368, 336) + R(100, 100, 312, 280)
    ql = [(72, 84), (22, 58), (22, 430), (72, 400)]
    qr = [(440, 84), (490, 58), (490, 430), (440, 400)]
    return svg(
        path(R(100, 100, 312, 280), style=DARK),
        path(frame),
        path(P(ql)),
        path(P(qr)),
        path(R(48, 404, 416, 36)),
        path(R(60, 52, 392, 24)),
    )


# ---------- 4. Portão de grade (portcullis) ----------
def portcullis_bars(y_top, y_bottom, cross):
    els = []
    for x in (138, 210, 278, 350):
        els.append(path(P([(x, y_top), (x + 24, y_top), (x + 24, y_bottom), (x + 12, y_bottom + 32), (x, y_bottom)])))
    for y in cross:
        els.append(path(R(108, y, 296, 24)))
    return els


def portcullis_closed():
    return svg(*portcullis_bars(70, 436, (200, 340)), path(ARCH_FRAME(64, 40, 384, 448, 48)))


def portcullis_open():
    return svg(
        path(ARCH(112, 88, 288, 400), style=DARK),
        *portcullis_bars(70, 250, (200,)),
        path(ARCH_FRAME(64, 40, 384, 448, 48)),
        path(R(40, 470, 432, 22)),
    )


# ---------- 5. Alçapão ----------
TRAP_OUT = [(120, 150), (392, 150), (486, 424), (26, 424)]
TRAP_IN = [(144, 172), (368, 172), (446, 400), (66, 400)]


def trapdoor_closed():
    els = [path(P(TRAP_OUT)), path(P(TRAP_IN))]
    for u in (0.33, 0.67):
        a = quad_map(TRAP_IN, u, 0.04)
        b = quad_map(TRAP_IN, u, 0.96)
        els.append(line(*a, *b, w=14))
    els.append(path(E(256, 300, 44, 26) + E(256, 300, 18, 8)))
    return svg(*els)


def trapdoor_open():
    lid = [(140, 30), (372, 30), (368, 174), (144, 174)]
    els = [path(P(TRAP_OUT), P(TRAP_IN)), path(P(TRAP_IN), style=DARK)]
    # escada saindo do buraco
    els.append(path(R(200, 230, 24, 194), R(288, 230, 24, 194)))
    for y in (276, 352):
        els.append(path(R(224, y, 64, 22)))
    els.append(path(P(lid)))
    for u in (0.33, 0.67):
        a, b = quad_map(lid, u, 0.12), quad_map(lid, u, 0.88)
        els.append(line(*a, *b, w=14))
    return svg(*els)


# ---------- 6. Passagem secreta de pedra ----------
def bricks(skip=None):
    els = []
    rows = [(48, 0), (156, 84), (264, 0), (372, 84)]
    for y, off in rows:
        x = 36 - off
        while x < 476:
            x0, x1 = max(x, 36), min(x + 156, 476)
            if x1 - x0 > 40:
                b = (x0, y, x1 - x0, 92)
                if not (skip and skip(b)):
                    els.append(path(RR(x0, y, x1 - x0, 92, 8)))
            x += 172
    return els


def secret_closed():
    els = bricks()
    els.append(f'<path d="{ARCH(168, 140, 176, 340)[:-1]}" fill="none" stroke="#000000" stroke-width="16" '
               f'stroke-dasharray="26 20" stroke-linecap="round" data-cut="1"/>')
    return svg(*els)


def secret_open():
    def hits(b):
        x, y, w, h = b
        return x < 344 and x + w > 168 and y + h > 140
    els = bricks(skip=hits)
    els.append(path(ARCH(168, 140, 176, 340), style=DARK))
    slab = [(226, 168), (298, 186), (298, 470), (226, 486)]
    els.append(path(P(slab)))
    a, b = quad_map(slab, 0.0, 0.5), quad_map(slab, 1.0, 0.5)
    els.append(line(*a, *b, w=14))
    return svg(*els)


# ---------- 7. Porta dupla ----------
def double_closed():
    body = ARCH(96, 40, 320, 448)
    slit = R(252, 46, 8, 442)
    panels = (RR(128, 172, 100, 116, 8) + RR(128, 316, 100, 140, 8)
              + RR(284, 172, 100, 116, 8) + RR(284, 316, 100, 140, 8))
    return svg(path(body, slit, panels), path(C(228, 300, 16)), path(C(284, 300, 16)))


def double_open():
    frame = ARCH_FRAME(92, 36, 328, 456, 28)
    ql = [(120, 190), (40, 150), (40, 500), (120, 486)]
    qr = [(392, 190), (472, 150), (472, 500), (392, 486)]
    return svg(
        path(ARCH(120, 64, 272, 428), style=DARK),
        path(frame),
        path(P(ql), QR(ql, 0.24, 0.12, 0.76, 0.88)),
        path(P(qr), QR(qr, 0.24, 0.12, 0.76, 0.88)),
    )


# ---------- 8. Porta de correr / shoji ----------
def shoji_panel(x):
    holes = []
    for r in range(3):
        for c in range(2):
            holes.append(R(x + 20 + c * 82, 74 + r * 132, 54, 108))
    return path(R(x, 50, 176, 420), *holes)


def shoji_closed():
    return svg(shoji_panel(80), shoji_panel(256), path(R(56, 30, 400, 22)), path(R(56, 468, 400, 22)))


def shoji_open():
    return svg(
        path(R(80, 52, 176, 416), style=DARK),
        shoji_panel(236), shoji_panel(256),
        path(R(56, 30, 400, 22)), path(R(56, 468, 400, 22)),
    )


# ---------- 9. Cortina ----------
def rod():
    return [path(R(36, 44, 440, 24)), path(C(36, 56, 22)), path(C(476, 56, 22))]


def drape(x0, x1, mirror=False):
    w = x1 - x0
    n = 3
    seg = w / n
    d = f"M{f(x0)} 66H{f(x1)}V462"
    for i in range(n):
        xa = x1 - seg * i
        d += f"Q{f(xa - seg/2)} 484 {f(xa - seg)} 462"
    d += "Z"
    folds = "".join(line(x0 + w * k, 110, x0 + w * k, 430, w=14) for k in (0.36, 0.68))
    return path(d) + folds


def curtain_closed():
    return svg(drape(64, 252), drape(260, 448), *rod())


def gathered(left=True):
    if left:
        d = ("M56 66H178Q150 190 132 262Q160 330 176 470Q130 486 92 470Q70 486 46 470"
             "Q66 330 92 262Q72 190 56 66Z")
        tie = RR(84, 250, 60, 22, 6)
    else:
        d = ("M456 66H334Q362 190 380 262Q352 330 336 470Q382 486 420 470Q442 486 466 470"
             "Q446 330 420 262Q440 190 456 66Z")
        tie = RR(368, 250, 60, 22, 6)
    return path(d) + path(tie)


def curtain_open():
    return svg(path(R(160, 66, 192, 404), style=DARK), gathered(True), gathered(False), *rod())


# ---------- 10. Barreira mágica ----------
def magic_frame():
    return path(ARCH_FRAME(72, 32, 368, 460, 30))


def magic_closed():
    sig = RING(256, 286, 132, 96)
    star = STAR(256, 286, 92, 40, n=6)
    return svg(
        path(ARCH(102, 62, 308, 430), style='fill="#ffffff" fill-opacity="0.25" stroke="none"'),
        magic_frame(),
        path(sig),
        path(star),
    )


def magic_open():
    arcs = []
    for a0 in range(0, 360, 90):
        a1 = a0 + 45
        r = 118
        x0, y0 = 256 + r * math.cos(math.radians(a0)), 286 + r * math.sin(math.radians(a0))
        x1, y1 = 256 + r * math.cos(math.radians(a1)), 286 + r * math.sin(math.radians(a1))
        arcs.append(f'<path d="M{f(x0)} {f(y0)}A{r} {r} 0 0 1 {f(x1)} {f(y1)}" fill="none" stroke="#000000" '
                    f'stroke-width="40" stroke-linecap="round"/>'
                    f'<path d="M{f(x0)} {f(y0)}A{r} {r} 0 0 1 {f(x1)} {f(y1)}" fill="none" stroke="#ffffff" '
                    f'stroke-width="18" stroke-linecap="round"/>')
    return svg(
        path(ARCH(102, 62, 308, 430), style=DARK),
        magic_frame(),
        *arcs,
        path(STAR(256, 286, 44, 14)),
    )


# ---------- 11. Cela de prisão ----------
def cell_posts():
    return [path(R(64, 32, 28, 460)), path(R(420, 32, 28, 460)), path(R(64, 24, 384, 28))]


def cell_closed():
    els = cell_posts()
    for x in (132, 208, 284, 360):
        els.append(path(R(x, 52, 24, 432)))
    els.append(path(R(92, 90, 328, 28)))
    els.append(path(R(92, 400, 328, 28)))
    els.append(path(RR(330, 220, 76, 84, 8), C(368, 254, 12) + R(362, 258, 12, 28)))
    return svg(*els)


def cell_open():
    q = [(92, 70), (8, 30), (8, 506), (92, 476)]
    els = [path(R(92, 52, 328, 440), style=DARK)] + cell_posts()
    for u in (0.2, 0.65):
        els.append(path(QR(q, u, 0.0, u + 0.2, 1.0)))
    for v in (0.08, 0.86):
        els.append(path(QR(q, 0.0, v, 1.0, v + 0.07)))
    return svg(*els)


# ---------- 12. Portão de muralha ----------
def wall_path(arch_hole=True):
    pts = [(24, 492), (24, 96)]
    x = 24
    w, gap = 72, 44
    while x < 488:
        pts += [(x, 56), (min(x + w, 488), 56), (min(x + w, 488), 96)]
        x += w
        if x >= 488:
            break
        pts += [(min(x + gap, 488), 96)]
        x += gap
    pts += [(488, 96), (488, 492)]
    d = P(pts)
    stones = ""
    hole = ARCH(150, 196, 212, 296) if arch_hole else ""
    return path(d, stones, hole)


def gate_closed():
    gate = ARCH(162, 208, 188, 284)
    slits = "".join(R(x, 260, 18, 210) for x in (198, 296))
    split = R(248, 216, 16, 276)
    return svg(wall_path(), path(gate, slits, split), path(R(162, 320, 188, 26)))


def gate_open():
    ql = [(150, 300), (96, 270), (96, 504), (150, 492)]
    qr = [(362, 300), (416, 270), (416, 504), (362, 492)]
    return svg(
        wall_path(),
        path(ARCH(150, 196, 212, 296), style=DARK),
        path(P(ql)),
        path(P(qr)),
    )


# ---------- selos de estado ----------
def badge_jammed(cx=256, cy=256, s=1.0, bg=True):
    def T(pts):
        return P([(cx + x * s, cy + y * s) for x, y in pts])
    els = [path(C(cx, cy, 200 * s))] if bg else []
    els.append(path(T([(-44, -160), (44, -160), (44, 50), (-44, 50)])))  # borda da porta
    els.append(path(T([(-128, 136), (136, 136), (136, 50)])))  # cunha presa embaixo
    pts = [(cx + x * s, cy + y * s) for x, y in [(-10, -130), (14, -96), (-12, -60), (12, -24), (-6, 20)]]
    els.append('<path d="M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + '" fill="none" stroke="#000000" '
               f'stroke-width="{22*s:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
    return els


def badge_barred(cx=256, cy=256, s=1.0, bg=True):
    def T(x, y):
        return cx + x * s, cy + y * s
    els = [path(C(cx, cy, 200 * s))] if bg else []
    for bx in (-110, 70):
        x, y = T(bx, -60)
        els.append(path(P([(x, y), (x + 40 * s, y), (x + 40 * s, y + 120 * s), (x, y + 120 * s)]),
                        R(x + 10 * s, y + 30 * s, 20 * s, 60 * s)))
    x, y = T(-170, -26)
    els.append(path(RR(x, y, 340 * s, 52 * s, 8 * s)))
    return els


def badge_sealed(cx=256, cy=256, s=1.0, bg=True):
    els = [path(C(cx, cy, 200 * s))] if bg else []
    els.append(path(RING(cx, cy, 160 * s, 120 * s)))
    tri = [(cx + 112 * s * math.cos(math.radians(a)), cy + 112 * s * math.sin(math.radians(a))) for a in (-90, 30, 150)]
    tri2 = [(cx + 112 * s * math.cos(math.radians(a)), cy + 112 * s * math.sin(math.radians(a))) for a in (90, 210, 330)]
    els.append(path(STAR(cx, cy, 104 * s, 52 * s, n=3)))
    return els


TYPES = {
    "wood": (wood_closed, wood_open),
    "iron": (iron_closed, iron_open),
    "window": (window_closed, window_open),
    "portcullis": (portcullis_closed, portcullis_open),
    "trapdoor": (trapdoor_closed, trapdoor_open),
    "secret-stone": (secret_closed, secret_open),
    "double": (double_closed, double_open),
    "sliding": (shoji_closed, shoji_open),
    "curtain": (curtain_closed, curtain_open),
    "magic-barrier": (magic_closed, magic_open),
    "cell": (cell_closed, cell_open),
    "wall-gate": (gate_closed, gate_open),
}


def add_lock(svg_text):
    return svg_text.replace("</svg>", lock_badge() + "</svg>")


def main():
    written = []
    for name, (closed, opened) in TYPES.items():
        c = closed()
        files = {
            f"{name}-closed.svg": c,
            f"{name}-open.svg": opened(),
            f"{name}-locked.svg": add_lock(c),
        }
        for fn, txt in files.items():
            with open(os.path.join(OUT, fn), "w") as fh:
                fh.write(txt)
            written.append(fn)
    badges = {"jammed": badge_jammed, "barred": badge_barred, "sealed": badge_sealed}
    for name, fn in badges.items():
        with open(os.path.join(OUT, f"state-{name}.svg"), "w") as fh:
            fh.write(svg(*fn()))
        # sobreposição: selo pequeno no canto superior esquerdo, para compor com o ícone da porta
        with open(os.path.join(OUT, f"state-{name}-overlay.svg"), "w") as fh:
            fh.write(svg(*fn(cx=108, cy=108, s=0.46)))
        written += [f"state-{name}.svg", f"state-{name}-overlay.svg"]
    print(len(written), "arquivos")


if __name__ == "__main__":
    main()
