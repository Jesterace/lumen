#!/usr/bin/env python3
"""Generates the Lumen Plasma style (panels, task buttons, popups) and wallpaper.
Run after tools/build.py: python3 tools/build_plasma.py   Never opens a window."""
import json, os, pathlib, shutil
from svgbox import Svg
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / 'desktoptheme' / 'Lumen'
EDGE, LIGHT, SHADE, FACE, ACCENT = '#46535f', '#f4f7fa', '#8896a3', '#ccd4dc', '#2f5d8c'

shutil.rmtree(T, ignore_errors=True)
# panels: dark outline, white highlight, soft top-to-bottom shading
v = Svg(T)
v.box('', [((0,0,0,0), 0, EDGE), ((1,1,0,0), 0, '#ffffff'), ((2,2,0,0), 0, '#dae1e8')], 4, (4, 4, 4, 4))
# replace the flat centre with a gradient that stretches over the panel
y0 = 4; g = v.grad(y0, y0 + 16, [(0, '#dae1e8'), (1, '#c3cdd6')])
v.b = [f'<rect id="center" x="4" y="4" width="16" height="16" fill="{g}"/>' if 'id="center"' in b else b for b in v.b]
v.save('widgets/panel-background.svg', 'solid/widgets/panel-background.svg')

# popups and tooltips
for name, face in (('dialogs/background', FACE), ('widgets/tooltip', '#eef2f6'), ('widgets/background', FACE)):
    v = Svg(T); v.box('', [((0,0,0,0), 3, EDGE), ((1,1,1,1), 2, SHADE), ((1,1,2,2), 2, LIGHT), ((2,2,2,2), 1, face)], 6, (6, 6, 6, 6))
    v.save(name + '.svg', 'solid/' + name + '.svg')

# task buttons, with a 2 px gap built into each side
def task(v, prefix, top, mid, low, hi, lo):
    G = 4                                   # gap above and below, 2 px at each side
    C, M = 10, 16; H = 2*C + M; y = v.y; g = v.grad(y + G + 2, y + H - G - 2, [(0, top), (.52, mid), (1, low)])
    v.box(prefix, [((2,G,2,G), 3, '#5c6a77'), ((3,G+1,3,G+1), 2, lo), ((3,G+1,4,G+2), 2, hi), ((4,G+2,4,G+2), 1, g)], C, (10, 10, 10, 10))
v = Svg(T)
STATES = {'normal': ('#f3f6f9', '#d3dbe2', '#bcc7d1', '#ffffff', '#a3b0bc'), 'hover': ('#ffffff', '#e6ecf1', '#d0dae2', '#ffffff', '#a9b6c2'),
          'focus': ('#a9b6c2', '#b1bdc9', '#bcc7d1', '#6f7e8c', '#dde4ea'), 'minimized': ('#d3dbe2', '#c8d1da', '#bec9d2', '#e6ecf1', '#a9b6c2'),
          'attention': ('#ffe9bd', '#f3cf86', '#e0b45c', '#fff6df', '#b98f3f'), 'progress': ('#a9c6e2', '#8fb2d4', '#7ba1c6', '#c9dcee', '#6f93b6')}
for k, c in STATES.items(): task(v, k, *c)
for i, (side, d) in enumerate({'top': 'M0 6l4-5 4 5z', 'bottom': 'M0 1l4 5 4-5z', 'left': 'M6 0L1 4l5 4z', 'right': 'M1 0l5 4-5 4z'}.items()):
    v.b.append(f'<g id="group-expander-{side}" transform="translate({150+i*12} 0)"><rect width="8" height="8" fill="#000" fill-opacity="0"/><path d="{d}" fill="#26323d"/></g>')
v.save('widgets/tasks.svg')

# separators and frames
v = Svg(T); v.y = 40
v.b += [f'<g id="horizontal-line"><rect width="20" height="1" fill="{SHADE}"/><rect y="1" width="20" height="1" fill="{LIGHT}"/></g>',
        f'<g id="vertical-line"><rect x="30" width="1" height="20" fill="{SHADE}"/><rect x="31" width="1" height="20" fill="{LIGHT}"/></g>']
v.save('widgets/line.svg')
v = Svg(T)
v.box('plain', [((0,0,0,0), 2, SHADE), ((1,1,1,1), 1, '#dde4ea')], 4, (4, 4, 4, 4))
v.box('raised', [((0,0,0,0), 2, SHADE), ((1,1,1,1), 1, LIGHT), ((2,2,1,1), 0, '#dde4ea')], 4, (4, 4, 4, 4))
v.box('sunken', [((0,0,0,0), 2, SHADE), ((1,1,1,1), 1, LIGHT), ((1,1,2,2), 0, '#e6ebf0')], 4, (4, 4, 4, 4))
v.save('widgets/frame.svg')

# selected / hovered rows in menus and lists
v = Svg(T)
v.box('normal', [], 4, (4, 4, 4, 4))
v.box('hover', [((0,0,0,0), 3, '#e4eaf0')], 4, (4, 4, 4, 4))
v.box('selected', [((0,0,0,0), 3, '#a9bdd1')], 4, (4, 4, 4, 4))
v.box('selected+hover', [((0,0,0,0), 3, '#b9cbdd')], 4, (4, 4, 4, 4))
v.save('widgets/viewitem.svg')

shutil.copy(ROOT/'color-schemes/Lumen.colors', T/'colors')
(T/'plasmarc').write_text('[Settings]\nFallbackTheme=default\n\n[AdaptiveTransparency]\nenabled=false\n\n[ContrastEffect]\nenabled=false\n\n[BlurBehindEffect]\nenabled=false\n')
(T/'metadata.json').write_text(json.dumps({'KPlugin': {'Authors': [{'Name': 'Jesterace'}], 'Category': '', 'Description': 'Soft bevelled blue-grey panels', 'EnabledByDefault': True, 'Id': 'Lumen', 'Name': 'Lumen', 'Version': '0.1'}, 'X-Plasma-API': '5.0'}, indent=4) + '\n')

# wallpaper
from PySide6.QtGui import QGuiApplication, QImage, QPainter, QColor, QPen
from PySide6.QtCore import QPointF, Qt
app = QGuiApplication([]); W = ROOT/'wallpapers/Lumen'; (W/'contents/images').mkdir(parents=True, exist_ok=True)
for w, h in ((1920, 1080), (3840, 2160)):
    s = h / 900; im = QImage(w, h, QImage.Format_RGB32); im.fill(QColor('#6f8ba6')); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); p.scale(s, s)
    vw = w / s; p.setPen(Qt.NoPen)
    for r, c in ((900, '#68849f'), (700, '#617d98'), (510, '#5a7691'), (330, '#536f8a')):
        p.setBrush(QColor(c)); p.drawEllipse(QPointF(vw * .82, 960), r, r)
    p.setPen(QPen(QColor('#8ba4bc'), 1.5))
    for i in (0, 1, 2): p.drawLine(QPointF(-20, 700 + 60*i), QPointF(1180 + 100*i, -40))
    p.end(); im.save(str(W/f'contents/images/{w}x{h}.png'))
(W/'metadata.json').write_text(json.dumps({'KPlugin': {'Authors': [{'Name': 'Jesterace'}], 'Id': 'Lumen', 'Name': 'Lumen'}}, indent=4) + '\n')
print('built')
