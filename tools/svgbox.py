"""Shared drawing helper for the Lumen build scripts."""

class Svg:
    def __init__(s, folder): s.d, s.b, s.y, s.n, s.folder = [], [], 0, 0, folder
    def grad(s, y0, y1, stops):
        s.n += 1
        s.d.append(f'<linearGradient id="g{s.n}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + '</linearGradient>')
        return f'url(#g{s.n})'
    def box(s, prefix, layers, corner, margins, mid=16, clear=0):
        """layers: (inset l,t,r,b, radius, fill). Each layer is drawn whole, then clipped into 9 slices."""
        p = prefix + '-' if prefix else ''; C = corner; W = H = 2 * C + mid; y = s.y
        s.b.append('')
        cuts = {'topleft': (0, 0, C, C), 'top': (C, 0, mid, C), 'topright': (C+mid, 0, C, C), 'left': (0, C, C, mid), 'center': (C, C, mid, mid),
                'right': (C+mid, C, C, mid), 'bottomleft': (0, C+mid, C, C), 'bottom': (C, C+mid, mid, C), 'bottomright': (C+mid, C+mid, C, C)}
        for name, (cx, cy, cw, ch) in cuts.items():
            parts = [f'<rect x="{cx}" y="{y+cy}" width="{cw}" height="{ch}" fill="#000" fill-opacity="0"/>']
            for (l, t, r, b), rad, fill in layers:
                x0, y0, x1, y1 = l, t, W - r, H - b
                ax, ay, bx, by = max(cx, x0), max(cy, y0), min(cx+cw, x1), min(cy+ch, y1)
                if bx <= ax or by <= ay: continue
                f = fill(y) if callable(fill) else fill
                rr = rad if name in ('topleft', 'topright', 'bottomleft', 'bottomright') else 0
                if not rr: parts.append(f'<rect x="{ax}" y="{y+ay}" width="{bx-ax}" height="{by-ay}" fill="{f}"/>'); continue
                X, X2, Y, Y2 = ax, bx, y+ay, y+by
                d = {'topleft': f'M{X2} {Y}H{X+rr}A{rr} {rr} 0 0 0 {X} {Y+rr}V{Y2}H{X2}Z', 'topright': f'M{X} {Y}H{X2-rr}A{rr} {rr} 0 0 1 {X2} {Y+rr}V{Y2}H{X}Z',
                     'bottomleft': f'M{X2} {Y2}H{X+rr}A{rr} {rr} 0 0 1 {X} {Y2-rr}V{Y}H{X2}Z', 'bottomright': f'M{X} {Y2}H{X2-rr}A{rr} {rr} 0 0 0 {X2} {Y2-rr}V{Y}H{X}Z'}[name]
                parts.append(f'<path d="{d}" fill="{f}"/>')
            s.b.append(f'<g id="{p}{name}">' + ''.join(parts) + '</g>')
        for i, (side, m) in enumerate(zip(('left', 'top', 'right', 'bottom'), margins)):
            w, h = (m, 4) if side in ('left', 'right') else (4, m)
            s.b.append(f'<rect id="{p}hint-{side}-margin" x="{W+10+i*30}" y="{y}" width="{w}" height="{h}" fill="#f0f"/>')
        s.y += H + 6
    def save(s, *paths, hint=True):
        if hint: s.b.append('<rect id="hint-stretch-borders" x="190" y="0" width="4" height="4" fill="#f0f"/>')
        t = f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="{s.y}" viewBox="0 0 200 {s.y}"><defs>{"".join(s.d)}</defs>' + '\n'.join(s.b) + '</svg>\n'
        for p in paths: (s.folder/p).parent.mkdir(parents=True, exist_ok=True); (s.folder/p).write_text(t)
