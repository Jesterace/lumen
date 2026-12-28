#!/usr/bin/env python3
"""Draws the window frame to docs/preview.png off screen, the way KWin slices it. Never opens a window."""
import os, sys, pathlib, configparser
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PySide6.QtGui import QGuiApplication, QImage, QPainter, QColor, QFont
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import QRectF, Qt
app = QGuiApplication([])
R = pathlib.Path(__file__).resolve().parent.parent; A = R/'aurorae/Lumen'
svg = QSvgRenderer(str(A/'decoration.svg')); btn = {n: QSvgRenderer(str(A/f'{n}.svg')) for n in ('minimize','maximize','restore','close')}
c = configparser.ConfigParser(); c.optionxform = str; c.read(A/'Lumenrc'); L = {k: int(v) for k, v in c['Layout'].items()}
S = 2 if '--2x' in sys.argv else 1
img = QImage(900*S, 560*S, QImage.Format_ARGB32_Premultiplied); img.fill(QColor('#6f8ba6')); p = QPainter(img); p.scale(S, S)
def size(e):
    assert svg.elementExists(e), e
    return svg.boundsOnElement(e)
def buttons(x_right, y, states):
    for n in reversed(states):
        x_right -= 18; btn[n[0]].render(p, n[1]+'-center', QRectF(x_right, y, 18, 17)); x_right -= L['ButtonSpacing']
    return x_right
def text(r, t, col):
    f = QFont('Liberation Sans'); f.setPixelSize(13); f.setBold(True); p.setFont(f); p.setPen(QColor(col)); p.drawText(r, Qt.AlignVCenter | Qt.AlignLeft, t)
def window(x, y, w, h, pre, title, col, states):
    X, Y = x-L['PaddingLeft'], y-L['PaddingTop']; W, H = w+L['PaddingLeft']+L['PaddingRight'], h+L['PaddingTop']+L['PaddingBottom']
    l, r, t, b = (size(f'{pre}-{n}') for n in ('left','right','top','bottom')); lw, rw, th, bh = l.width(), r.width(), t.height(), b.height()
    print(pre, 'slices', lw, rw, th, bh, 'expected', L['PaddingLeft']+8, L['PaddingRight']+8, L['PaddingTop']+30, L['PaddingBottom']+8)
    for n, q in dict(topleft=(X,Y,lw,th), top=(X+lw,Y,W-lw-rw,th), topright=(X+W-rw,Y,rw,th), left=(X,Y+th,lw,H-th-bh), center=(X+lw,Y+th,W-lw-rw,H-th-bh),
        right=(X+W-rw,Y+th,rw,H-th-bh), bottomleft=(X,Y+H-bh,lw,bh), bottom=(X+lw,Y+H-bh,W-lw-rw,bh), bottomright=(X+W-rw,Y+H-bh,rw,bh)).items():
        size(f'{pre}-{n}'); svg.render(p, f'{pre}-{n}', QRectF(*q))
    p.fillRect(QRectF(x+4, y+30, w-8, h-34), QColor('#dde4ea'))
    e = buttons(x+w-L['TitleEdgeRight'], y+L['TitleEdgeTop']+L['ButtonMarginTop'], states)
    text(QRectF(x+14, y+L['TitleEdgeTop'], e-x-20, 22), title, col)
window(330, 90, 500, 260, 'decoration-inactive', 'Inactive window', '#26323d', [('minimize','inactive'),('maximize','inactive'),('close','inactive')])
window(50, 170, 520, 270, 'decoration', 'Active window (close is hovered, maximise pressed)', '#ffffff', [('minimize','active'),('maximize','pressed'),('close','hover')])
for y, pre, col, st, t in ((500, 'decoration-maximized', '#ffffff', 'active', 'Maximised, active'), (530, 'decoration-maximized-inactive', '#26323d', 'inactive', 'Maximised, inactive')):
    svg.render(p, pre+'-center', QRectF(0, y, 900, 25)); buttons(900-4, y+4, [('minimize',st),('restore',st),('close',st)]); text(QRectF(12, y+1, 500, 22), t, col)
p.end(); (R/'docs').mkdir(exist_ok=True); out = R/'docs'/('preview@2x.png' if S == 2 else 'preview.png'); img.save(str(out)); print(out)
