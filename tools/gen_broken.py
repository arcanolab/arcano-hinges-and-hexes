"""Gera a variante 'quebrada' de cada tipo: o ícone fechado partido em dois por uma rachadura em zigue-zague,
com as metades afastadas e inclinadas, e alguns estilhaços no chão."""
import re, glob, os
D = 'module/arcano-doors/icons'
ZIG = [(262,-10),(292,86),(236,168),(288,252),(228,332),(282,414),(250,522)]
def pts(p): return " ".join(f"{x},{y}" for x,y in p)
LEFT = [(-20,-10)] + ZIG + [(-20,522)]
RIGHT = ZIG + [(532,522),(532,-10)]
SH = 'fill="#ffffff" stroke="#000000" stroke-width="4" stroke-linejoin="round"'
SHARDS = [[(214,470),(244,456),(236,488)], [(268,488),(300,470),(304,494)], [(246,430),(262,420),(258,446)]]
def broken(src):
    s = open(src).read()
    inner = re.sub(r'^<svg[^>]*>|</svg>\s*$', '', s.strip())
    defs = ''.join(re.findall(r'<defs>.*?</defs>', inner, re.S))
    body = re.sub(r'<defs>.*?</defs>', '', inner, flags=re.S)
    out = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 512 512" width="512" height="512">'
        f'<defs>{defs[6:-7] if defs else ""}<g id="door">{body}</g>'
        f'<clipPath id="cl"><polygon points="{pts(LEFT)}"/></clipPath>'
        f'<clipPath id="cr"><polygon points="{pts(RIGHT)}"/></clipPath></defs>'
        '<g transform="translate(256 262) scale(0.88) translate(-256 -256)">'
        '<g transform="translate(-16 8) rotate(-8 120 490)"><g clip-path="url(#cl)"><use href="#door" xlink:href="#door"/></g>'
        '</g>'
        '<g transform="translate(18 16) rotate(10 392 490)"><g clip-path="url(#cr)"><use href="#door" xlink:href="#door"/></g>'
        '</g>'
        + ''.join(f'<polygon points="{pts(p)}" {SH}/>' for p in SHARDS) +
        '</g></svg>')
    return out
for f in sorted(glob.glob(f'{D}/*-closed.svg')):
    open(f.replace('-closed.svg','-broken.svg'),'w').write(broken(f))
print(len(glob.glob(f'{D}/*-broken.svg')))
