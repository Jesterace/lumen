#!/usr/bin/env python3
"""Draws images/launch.svg. The word is stored as outlines, so no font is needed. Never opens a window."""
import os, pathlib
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PySide6.QtGui import QGuiApplication, QFont, QPainterPath
app = QGuiApplication([])
f = QFont('Liberation Sans'); f.setPixelSize(14); f.setBold(True)
p = QPainterPath(); p.addText(34, 20, f, 'Launch')
d = []; i = 0
while i < p.elementCount():
    e = p.elementAt(i); n = lambda k: f'{p.elementAt(k).x:.2f} {p.elementAt(k).y:.2f}'
    if e.isMoveTo(): d.append('M' + n(i)); i += 1
    elif e.isLineTo(): d.append('L' + n(i)); i += 1
    else: d.append(f'C{n(i)} {n(i+1)} {n(i+2)}'); i += 3
w = round(p.boundingRect().right()) + 14; h = 30
out = pathlib.Path(__file__).resolve().parent.parent / 'images/launch.svg'
out.write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3f6f9"/><stop offset=".52" stop-color="#d3dbe2"/><stop offset="1" stop-color="#bcc7d1"/></linearGradient></defs>
<rect width="{w}" height="{h}" rx="3" fill="#5c6a77"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="2" fill="#a3b0bc"/><rect x="1" y="1" width="{w-3}" height="{h-3}" rx="2" fill="#fff"/><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="1" fill="url(#g)"/>
<path d="M18 8v14M11 15h14M13 10l10 10M23 10L13 20" stroke="#2f5d8c" stroke-width="2" stroke-linecap="round"/>
<path d="{''.join(d)}" fill="#18222c"/>
</svg>
''')
print(out, w, h)
