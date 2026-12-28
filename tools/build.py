#!/usr/bin/env python3
"""Generates Lumen's colour scheme and window frame. Run: python3 tools/build.py"""
import math, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
AUR = ROOT / "aurorae" / "Lumen"
COL = ROOT / "color-schemes"

# ---- palette (change colours here) ----
ACCENT = "#2f5d8c"; INACTIVE = "#a9b6c2"
FACE = "#ccd4dc"; PANEL = "#dde4ea"; LIGHT = "#f4f7fa"; SHADE = "#8896a3"
EDGE = "#46535f"; TEXT = "#18222c"; TEXT_INACTIVE = "#26323d"

# ---- frame geometry in pixels ----
PL = PR = 16; PT = 12; PB = 20      # room for the shadow
B = 4; TOP = 30; C = 8; R = 5       # side border, title area, corner slice, rounding
MAXH = 25                           # title bar height when maximised

def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def rect(x, y, w, h, fill, o=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"' + (f' fill-opacity="{o}"' if o != 1 else '') + '/>'

def shadow_stops(alpha, r0=0.0):
    out = []
    for i in range(9):
        t = i / 8
        a = alpha * (0.5 * (1 + math.cos(math.pi * t))) ** 1.5
        out.append(f'<stop offset="{r0 + (1 - r0) * t:.4f}" stop-color="#101c28" stop-opacity="{a:.4f}"/>')
    return ''.join(out)

defs = []; body = []
def lin(id, x1, y1, x2, y2, stops):
    defs.append(f'<linearGradient id="{id}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient>')
def rad(id, cx, cy, r, stops):
    defs.append(f'<radialGradient id="{id}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" fx="{cx}" fy="{cy}" r="{r}">{stops}</radialGradient>')

def title_stops(dark):
    f = lambda c, p: '#%02x%02x%02x' % tuple(round(v + ((255 if p > 0 else 0) - v) * abs(p)) for v in rgb(c))
    return (f'<stop offset="0" stop-color="{f(dark, .20)}"/><stop offset=".48" stop-color="{dark}"/>'
            f'<stop offset="1" stop-color="{f(dark, -.16)}"/>')

def frame(prefix, title, alpha, oy):
    """One 9-slice frame laid out as a real window, then grouped by slice."""
    p = prefix; MID = 40; SR = 8; SP = 16; DY = 4
    W = PL + C + MID + C + PR; H = PT + TOP + MID + C + PB
    x0, y0, x1, y1 = PL, oy + PT, W - PR, oy + H - PB       # window outline
    sx0, sx1 = x0 + SR, x1 - SR                             # shadow curve centres
    sy0, sy1 = y0 + DY + SR, y1 + DY - SR
    rr = SR + SP; st = shadow_stops(alpha, SR / rr)
    lin(p+'sl', sx0, 0, sx0 - rr, 0, st); lin(p+'sr', sx1, 0, sx1 + rr, 0, st)
    lin(p+'st', 0, sy0, 0, sy0 - rr, st); lin(p+'sb', 0, sy1, 0, sy1 + rr, st)
    for n, cx, cy in (('tl', sx0, sy0), ('tr', sx1, sy0), ('bl', sx0, sy1), ('br', sx1, sy1)):
        rad(p+'s'+n, cx, cy, rr, st)
    lin(p+'t', 0, y0 + 3, 0, y0 + 28, title_stops(title))
    xa, xb = PL + C, W - PR - C; ya, yb = oy + PT + TOP, oy + H - PB - C; yE = oy + H
    u = lambda n: f'url(#{p}{n})'
    def half(l, inset, r):   # rounded top corner, open towards the middle
        i = inset
        if l: return f'M{xa} {y0+i}H{x0+i+r}A{r} {r} 0 0 0 {x0+i} {y0+i+r}V{ya}H{xa}Z'
        return f'M{xb} {y0+i}H{x1-i-r}A{r} {r} 0 0 1 {x1-i} {y0+i+r}V{ya}H{xb}Z'
    def g(name, *parts): body.append(f'<g id="{p}-{name}">' + ''.join(parts) + '</g>')
    for l in (True, False):
        X = 0 if l else xb; w = PL + C; s = 'l' if l else 'r'
        cx = xa if l else xb
        tp = (f'M{xa} {y0+3}H{x0+6}A3 3 0 0 0 {x0+3} {y0+6}V{y0+28}H{xa}Z' if l else
              f'M{xb} {y0+3}H{x1-6}A3 3 0 0 1 {x1-3} {y0+6}V{y0+28}H{xb}Z')
        g('topleft' if l else 'topright',
          rect(X, oy, w, sy0 - oy, u('st' + s)), rect(X, sy0, w, ya - sy0, u('s' + s)),
          f'<path d="{half(l,0,R)}" fill="{EDGE}"/>',
          f'<path d="{half(l,1,R-1)}" fill="{LIGHT if l else SHADE}"/>',
          rect(cx - 3 if l else cx, y0 + 1, 3, 1, LIGHT),
          f'<path d="{half(l,2,R-2)}" fill="{FACE}"/>', f'<path d="{tp}" fill="{u("t")}"/>')
        side = [rect(X, ya, w, yb - ya, u('s' + s))]
        if l: side += [rect(x0, ya, 1, yb-ya, EDGE), rect(x0+1, ya, 1, yb-ya, LIGHT), rect(x0+2, ya, C-2, yb-ya, FACE)]
        else: side += [rect(x1-1, ya, 1, yb-ya, EDGE), rect(x1-2, ya, 1, yb-ya, SHADE), rect(xb, ya, C-2, yb-ya, FACE)]
        g('left' if l else 'right', *side)
        wx = x0 if l else xb
        bot = [rect(X, yb, w, sy1 - yb, u('s' + s)), rect(X, sy1, w, yE - sy1, u('sb' + ('l' if l else 'r'))),
               rect(wx, yb, C, C, EDGE)]
        if l: bot += [rect(x0+1, yb, C-1, C-1, SHADE), rect(x0+1, yb, 1, C-1, LIGHT), rect(x0+2, yb, C-2, C-2, FACE)]
        else: bot += [rect(xb, yb, C-1, C-1, SHADE), rect(xb, yb, C-2, C-2, FACE)]
        g('bottomleft' if l else 'bottomright', *bot)
    g('top', rect(xa, oy, MID, ya-oy, u('st')), rect(xa, y0, MID, ya-y0, EDGE), rect(xa, y0+1, MID, ya-y0-1, LIGHT),
      rect(xa, y0+2, MID, ya-y0-2, FACE), rect(xa, y0+3, MID, 25, u('t')))
    g('bottom', rect(xa, yb, MID, yE-yb, u('sb')), rect(xa, yb, MID, C, EDGE), rect(xa, yb, MID, C-1, SHADE), rect(xa, yb, MID, C-2, FACE))
    g('center', rect(xa, ya, MID, yb-ya, FACE))
    return H

y = 0
for prefix, title, a in (('decoration', ACCENT, .50), ('decoration-inactive', INACTIVE, .30)):
    y += frame(prefix, title, a, y) + 10
for prefix, title in (('decoration-maximized', ACCENT), ('decoration-maximized-inactive', INACTIVE)):
    lin(prefix+'t', 0, y, 0, y + MAXH - 1, title_stops(title))
    body.append(f'<g id="{prefix}-center">{rect(0, y, 40, MAXH-1, f"url(#{prefix}t)")}{rect(0, y+MAXH-1, 40, 1, EDGE)}</g>')
    body.append(rect(60, y, 4, 4, FACE).replace('<rect', f'<rect id="{prefix}-hint-tile-center"'))
    y += MAXH + 10
AUR.mkdir(parents=True, exist_ok=True); COL.mkdir(exist_ok=True)
(AUR/'decoration.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="{y}" viewBox="0 0 100 {y}"><defs>\n' + '\n'.join(defs) + '\n</defs>\n' + '\n'.join(body) + '\n</svg>\n')

# ---- buttons: 18x17, one drawing per state ----
GLYPH = {
 'minimize': '<path d="M5 11h8v2H5z" fill="{c}"/>',
 'maximize': '<path d="M5 4h8v9H5zM6.500 6.500v5h5v-5z" fill-rule="evenodd" fill="{c}"/>',
 'restore': '<path d="M7 3h7v7h-2V5H7zM4 6h7v8H4zM5.500 8.500v4h4v-4z" fill-rule="evenodd" fill="{c}"/>',
 'close': '<path d="M5.500 4.500l7 8M12.500 4.500l-7 8" stroke="{c}" stroke-width="2" fill="none"/>',
 'alldesktops': '<circle cx="9" cy="8.500" r="2.800" fill="{c}"/>',
 'keepabove': '<path d="M5 10.500l4-4 4 4z" fill="{c}"/>',
 'keepbelow': '<path d="M5 6.500l4 4 4-4z" fill="{c}"/>',
 'shade': '<path d="M5 4h8v2H5zM6 11.500l3-3 3 3z" fill="{c}"/>',
 'help': '<path d="M6.600 6.300a2.400 2.400 0 1 1 3.500 2.100q-1.100.6-1.100 1.700" stroke="{c}" stroke-width="1.700" fill="none"/><path d="M8.100 11.500h1.800v1.800H8.100z" fill="{c}"/>',
}
STATE = {  # top, middle, bottom, highlight, lowlight, glyph
 'active': ('#f3f6f9', '#d3dbe2', '#bcc7d1', '#ffffff', '#a3b0bc', TEXT),
 'inactive': ('#dfe5ea', '#ccd4dc', '#bdc7d0', '#eef2f5', '#a3b0bc', '#3c4955'),
 'hover': ('#ffffff', '#e6ecf1', '#d0dae2', '#ffffff', '#a9b6c2', TEXT),
 'pressed': ('#a9b6c2', '#b4c0cb', '#bfcad4', '#7f8d9a', '#d3dbe2', TEXT),
 'deactivated': ('#ccd4dc', '#c6cfd8', '#c0cad3', '#d9e0e6', '#a9b6c2', '#7b8894'),
}
for name, glyph in GLYPH.items():
    d = []; b = []
    for i, (s, (t, m, e, hi, lo, c)) in enumerate(STATE.items()):
        ox = i * 24
        d.append(f'<linearGradient id="{s}g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="17"><stop offset="0" stop-color="{t}"/><stop offset=".52" stop-color="{m}"/><stop offset="1" stop-color="{e}"/></linearGradient>')
        b.append(f'<g id="{s}-center" transform="translate({ox} 0)"><rect width="18" height="17" rx="3" fill="#5c6a77"/><rect x="1" y="1" width="16" height="15" rx="2" fill="{lo}"/><rect x="1" y="1" width="15" height="14" rx="2" fill="{hi}"/><rect x="2" y="2" width="14" height="13" rx="1" fill="url(#{s}g)"/>' + glyph.replace('{c}', c) + '</g>')
    (AUR/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="17" viewBox="0 0 120 17"><defs>{"".join(d)}</defs>\n' + '\n'.join(b) + '\n</svg>\n')

(AUR/'metadata.desktop').write_text("""[Desktop Entry]
Name=Lumen
Comment=Soft bevelled window frame in blue-grey
Type=Service
X-KDE-PluginInfo-Author=Jesterace
X-KDE-PluginInfo-Name=Lumen
X-KDE-PluginInfo-Version=0.1
X-KDE-PluginInfo-Category=
""")
ct = lambda h: ','.join(map(str, rgb(h))) + ',255'
(AUR/'Lumenrc').write_text(f"""[General]
ActiveTextColor=255,255,255,255
InactiveTextColor={ct(TEXT_INACTIVE)}
UseTextShadow=false
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=0
Shadow=true

[Layout]
BorderLeft={B}
BorderRight={B}
BorderBottom={B}
TitleEdgeTop=4
TitleEdgeBottom=4
TitleEdgeLeft=8
TitleEdgeRight=7
TitleEdgeTopMaximized=1
TitleEdgeBottomMaximized=2
TitleEdgeLeftMaximized=6
TitleEdgeRightMaximized=4
TitleBorderLeft=6
TitleBorderRight=6
TitleHeight=22
ButtonWidth=18
ButtonWidthMenu=16
ButtonHeight=17
ButtonSpacing=5
ButtonMarginTop=3
ButtonMarginTopMaximized=3
ExplicitButtonSpacer=8
PaddingLeft={PL}
PaddingRight={PR}
PaddingTop={PT}
PaddingBottom={PB}
""")

# ---- colour scheme ----
def sec(name, bg, alt, fg, dim, link='#1f4b78', act='#1f4b78', neg='#a3262f', neu='#8a4b00', pos='#1a6337', vis='#6a4a86', focus=ACCENT, hover='#5c86b0'):
    v = dict(BackgroundAlternate=alt, BackgroundNormal=bg, DecorationFocus=focus, DecorationHover=hover, ForegroundActive=act, ForegroundInactive=dim,
             ForegroundLink=link, ForegroundNegative=neg, ForegroundNeutral=neu, ForegroundNormal=fg, ForegroundPositive=pos, ForegroundVisited=vis)
    CHECK.append((name, bg, v)); return f'[{name}]\n' + '\n'.join(f'{k}={",".join(map(str, rgb(c)))}' for k, c in v.items()) + '\n'
CHECK = []
DARK = dict(link='#bcd9f7', act='#bcd9f7', neg='#ffc4c4', neu='#ffd08a', pos='#a8e6bd', vis='#e3d2f3', focus='#8fb8e0', hover='#a9cdf2')
s = """[ColorEffects:Disabled]
Color=120,132,143
ColorAmount=0
ColorEffect=0
ContrastAmount=0.55
ContrastEffect=1
IntensityAmount=0
IntensityEffect=0

[ColorEffects:Inactive]
ChangeSelectionColor=false
Color=112,111,110
ColorAmount=0
ColorEffect=0
ContrastAmount=0
ContrastEffect=0
Enable=false
IntensityAmount=0
IntensityEffect=0

"""
s += '\n'.join([
 sec('Colors:Button', '#d3dbe2', '#bcc7d1', TEXT, '#46535f'),
 sec('Colors:Complementary', '#17212b', '#26323d', '#eef2f6', '#a9b6c2', **DARK),
 sec('Colors:Header', FACE, PANEL, TEXT, '#46535f'),
 sec('Colors:Header][Inactive', FACE, PANEL, TEXT_INACTIVE, '#46535f'),
 sec('Colors:Selection', ACCENT, '#274f78', '#ffffff', '#dbe5ee', **DARK),
 sec('Colors:Tooltip', '#fffbe0', '#f4efcf', TEXT, '#4d5a66'),
 sec('Colors:View', '#ffffff', '#eef2f6', TEXT, '#5a6874'),
 sec('Colors:Window', FACE, PANEL, TEXT, '#46535f')])
s += f"""
[General]
ColorScheme=Lumen
Name=Lumen
shadeSortColumn=true

[KDE]
contrast=6

[WM]
activeBackground={','.join(map(str, rgb(ACCENT)))}
activeBlend={','.join(map(str, rgb(ACCENT)))}
activeForeground=255,255,255
inactiveBackground={','.join(map(str, rgb(INACTIVE)))}
inactiveBlend={','.join(map(str, rgb(INACTIVE)))}
inactiveForeground={','.join(map(str, rgb(TEXT_INACTIVE)))}
"""
(COL/'Lumen.colors').write_text(s)

def lum(h): return sum(k * ((c/255/12.92) if c/255 <= .03928 else ((c/255+.055)/1.055)**2.4) for k, c in zip((.2126, .7152, .0722), rgb(h)))
for n, bg, v in CHECK:
    for k, c in v.items():
        if k.startswith('Fore'):
            a, b = sorted((lum(bg), lum(c)), reverse=True); r = (a+.05)/(b+.05)
            if r < 4.5: print(f'low contrast {n} {k} {r:.2f}')
print('built')
