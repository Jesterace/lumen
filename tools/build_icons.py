#!/usr/bin/env python3
"""Generates the Lumen icon theme in icons/Lumen. All artwork is drawn here.
Run: python3 tools/build_icons.py   Uses only standard Python and never opens a window.
Names that look the same are symbolic links to one drawing. Anything missing comes from Breeze."""
import pathlib, re, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / 'icons' / 'Lumen'
shutil.rmtree(T, ignore_errors=True)

# ---- glyphs on a 16 x 16 grid: (kind, path). s = stroke, f = fill ----
G = {
 'doc': [('s', 'M3 4h10M3 8h10M3 12h6')],
 'down': [('s', 'M8 2v8M4.500 7L8 10.500 11.500 7M3 14h10')],
 'music': [('s', 'M6 12V3.500l7-1.500v8.500'), ('f', 'M6 12.200a2 2 0 1 1-4 0a2 2 0 1 1 4 0zM13 10.700a2 2 0 1 1-4 0a2 2 0 1 1 4 0z')],
 'image': [('s', 'M2 3h12v10H2zM2.500 12l3.500-4 2.500 2.500L10.500 8.500l3 3.500'), ('f', 'M11.800 5.600a1.100 1.100 0 1 1-2.200 0a1.100 1.100 0 1 1 2.200 0z')],
 'video': [('s', 'M2 4h8v8H2zM10 7.200l4-2.200v6l-4-2.200')],
 'desktop': [('s', 'M2 3h12v8H2zM8 11v3M5 14h6')],
 'template': [('s', 'M3 13V3l10 10zM5.800 10.300V8.700')],
 'people': [('s', 'M3 14c0-3 2-4.500 5-4.500s5 1.500 5 4.500'), ('f', 'M10.800 4.800a2.800 2.800 0 1 1-5.600 0a2.800 2.800 0 1 1 5.600 0z')],
 'git': [('s', 'M5 4.500v7M5 8.500c4 0 6-.5 6-3'), ('f', 'M6.700 3.300a1.700 1.700 0 1 1-3.400 0a1.700 1.700 0 1 1 3.400 0zM6.700 12.700a1.700 1.700 0 1 1-3.400 0a1.700 1.700 0 1 1 3.400 0zM12.700 4.500a1.700 1.700 0 1 1-3.400 0a1.700 1.700 0 1 1 3.400 0z')],
 'game': [('s', 'M5 5h6c2.500 0 3.500 2 3.500 4.500S13.500 13 12 11.500L10.500 10h-5L4 11.500C2.500 13 1.500 12 1.500 9.500S2.500 5 5 5zM5.500 6.500v2.400M4.300 7.700h2.400'), ('f', 'M11.700 7.700a1 1 0 1 1-2 0a1 1 0 1 1 2 0z')],
 'globe': [('s', 'M14 8a6 6 0 1 1-12 0a6 6 0 1 1 12 0zM2 8h12M8 2q-5 6 0 12M8 2q5 6 0 12')],
 'cloud': [('s', 'M4.500 12.500a3 3 0 0 1-.3-6A4 4 0 0 1 12 6.800a2.900 2.900 0 0 1-.5 5.700z')],
 'code': [('s', 'M5 4.500L1.800 8 5 11.500M11 4.500L14.200 8 11 11.500M9 3.500l-2 9')],
 'clock': [('s', 'M14 8a6 6 0 1 1-12 0a6 6 0 1 1 12 0zM8 4.500V8l2.500 1.700')],
 'star': [('f', 'M8 1.500l2 4.300 4.700.6-3.500 3.200.9 4.700L8 12l-4.100 2.300.9-4.700L1.300 6.400 6 5.800z')],
 'lock': [('s', 'M5 7V5a3 3 0 0 1 6 0v2'), ('f', 'M3 7h10v7H3z')],
 'trash': [('s', 'M2.500 4h11M6 4V2.500h4V4M4 4l.7 10h6.600L12 4M6.700 6.500v5M9.300 6.500v5')],
 'mail': [('s', 'M2 4h12v9H2zM2 4.500l6 5 6-5')],
 'book': [('s', 'M8 4C6 2.500 4 2.500 2 3v10c2-.5 4-.5 6 1 2-1.500 4-1.500 6-1V3c-2-.5-4-.5-6 1zM8 4v10')],
 'box': [('s', 'M2 5h12v9H2zM2 5l1.500-3h9L14 5M6.500 8h3')],
 'zip': [('s', 'M8 1.500v1.500M6.500 4H8M8 5.500h1.500M6.500 7H8M8 8.500h1.500'), ('s', 'M6 10.500h4v4H6z')],
 'gear': [('s', 'M10.500 8a2.500 2.500 0 1 1-5 0a2.500 2.500 0 1 1 5 0zM8 1.800v2M8 12.200v2M1.800 8h2M12.200 8h2M3.600 3.600L5 5M11 11l1.400 1.400M3.600 12.400L5 11M11 5l1.400-1.400')],
 'disc': [('s', 'M14 8a6 6 0 1 1-12 0a6 6 0 1 1 12 0zM10 8a2 2 0 1 1-4 0a2 2 0 1 1 4 0z')],
 'database': [('s', 'M3 4c0-2.500 10-2.500 10 0v8c0 2.500-10 2.500-10 0zM3 4c0 2.500 10 2.500 10 0M3 8c0 2.500 10 2.500 10 0')],
 'table': [('s', 'M2 3h12v10H2zM2 6.300h12M2 9.700h12M6 3v10')],
 'slides': [('s', 'M2 3h12v8H2zM8 11v3M5.500 9V7M8 9V5M10.500 9V6')],
 'font': [('s', 'M3 13L8 2.500 13 13M4.800 9.500h6.400')],
 'pdf': [('s', 'M3 13c4-2 6-7 5-10-1-1.500-2 0-1 2.500 1.300 3 3.500 5 6 5 1.500-.3 1-1.500-1-1.300C9 9.500 6 10.500 3 13z')],
 'key': [('s', 'M8.500 5.500a3 3 0 1 1-6 0a3 3 0 1 1 6 0zM7.700 7.700L13.500 13.500M11 11l1.500-1.500')],
 'terminal': [('s', 'M3 4l4 4-4 4M8.500 12.500H13')],
 'draw': [('s', 'M3 13l1-3.500L11 2.500 13.500 5 6.500 12zM9.500 4L12 6.500')],
 'unknown': [('s', 'M5 5.500C5 1.500 11 1.500 11 5.500c0 2.500-3 2.500-3 5'), ('f', 'M9.100 13.500a1.100 1.100 0 1 1-2.200 0a1.100 1.100 0 1 1 2.200 0z')],
 'sliders': [('s', 'M2 5h12M2 11h12M6 3v4M10.500 9v4')],
 'folder': [('s', 'M2 3.500h4.500l1.500 2h6v7.500H2z')],
 'find': [('s', 'M11 6.500a4.500 4.500 0 1 1-9 0a4.500 4.500 0 1 1 9 0zM10 10l4 4')],
 'calc': [('s', 'M2 4.500h4.500M4.250 2.300v4.500M9.500 4.500H14M2 11.500h4.500M9.500 10h4.500M9.500 13h4.500')],
 'camera': [('s', 'M2 5h3l1.300-2h3.400L11 5h3v8H2zM10.500 9a2.500 2.500 0 1 1-5 0a2.500 2.500 0 1 1 5 0z')],
 'graph': [('s', 'M2 12l3-4 2.500 2L11 4l3 5')],
 'read': [('s', 'M4 2h8v12H4zM6 5h4M6 8h4M6 11h2')],
}
def glyph(name, colour, x, y, size, w):
    k = size / 16
    return f'<g transform="translate({x:g} {y:g}) scale({k:g})">' + ''.join(
        f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w/k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>' if kind == 's'
        else f'<path d="{d}" fill="{colour}"/>' for kind, d in G[name]) + '</g>'

def write(folder, name, w, body, defs=''):
    p = T / folder; p.mkdir(parents=True, exist_ok=True)
    (p / f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{w}" viewBox="0 0 {w} {w}">' + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')
def link(folder, name, target):
    p = T / folder / f'{name}.svg'
    if name != target and not p.exists(): p.symlink_to(f'{target}.svg')
def grad(id, y0, y1, a, b): return f'<linearGradient id="{id}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'

# ---- folders: back, dark line, light front, ink for the mark ----
TINT = {'': ('#d3a23c', '#5a4515', '#f8d98c', '#ecbf55', '#fdf0c8', '#7a5714'), 'red': ('#b9564e', '#53201c', '#eba19a', '#d67a72', '#f8d5d1', '#6e2620'),
        'green': ('#5f9a62', '#23422a', '#abd3a7', '#82b782', '#ddf0da', '#2c5a35'), 'blue': ('#4c7fb0', '#1d3a57', '#a3c5e4', '#769fc8', '#dbe9f6', '#1f4b78'),
        'violet': ('#7e67a8', '#35284f', '#c2b2de', '#9f8ac4', '#e7dff3', '#4b3872'), 'orange': ('#cc7a35', '#5c3210', '#f3ba84', '#e3985a', '#fbe2cb', '#7d4311'),
        'grey': ('#8896a3', '#39444e', '#ccd4dc', '#aab6c1', '#eef2f6', '#46535f'), 'cyan': ('#479a9f', '#1b4346', '#a1d5d7', '#72b7ba', '#dbf0f1', '#205b5e'),
        'brown': ('#94704a', '#3f2c18', '#d0b18c', '#b18f67', '#ece0d0', '#573d20'), 'magenta': ('#b0578f', '#4c2140', '#e5a6cd', '#cb7dae', '#f6dbec', '#6b2a57')}
def folder(name, mark=None, tint=''):
    b, line, f1, f2, hi, ink = TINT[tint]
    write('64/places', name, 64, f'<path d="M5.500 13.500l3.500-5h16l4 5h27v38h-50.500z" fill="{b}" stroke="{line}" stroke-linejoin="round"/>'
          f'<path d="M5.500 54.500l5-33h50l-5 33z" fill="url(#g)" stroke="{line}" stroke-linejoin="round"/><path d="M11.400 22.500h48" stroke="{hi}" stroke-width="1.500"/>'
          + (glyph(mark, ink, 24, 28, 20, 2.200) if mark else ''), grad('g', 21, 54, f1, f2))
    write('22/places', name, 22, f'<path d="M1.500 5.500l1.500-2h5.500l1.500 2h9v12h-17.500z" fill="{b}" stroke="{line}" stroke-linejoin="round"/>'
          f'<path d="M1.500 18.500V7.500h19v11z" fill="url(#g)" stroke="{line}" stroke-linejoin="round"/><path d="M2 8.500h18" stroke="{hi}"/>'
          + (glyph(mark, ink, 6.500, 8.900, 9, 1.300) if mark else ''), grad('g', 7, 19, f1, f2))
MARK = {'documents': 'doc', 'download': 'down', 'music': 'music', 'pictures': 'image', 'videos': 'video', 'desktop': 'desktop', 'templates': 'template', 'publicshare': 'people',
        'git': 'git', 'games': 'game', 'network': 'globe', 'cloud': 'cloud', 'development': 'code', 'temp': 'clock', 'favorites': 'star', 'locked': 'lock', 'mail': 'mail', 'book': 'book',
        'tar': 'box', 'database': 'database', 'table': 'table', 'log': 'read', 'root': 'gear', 'trash': 'trash', 'print': 'draw'}
SAME = {'text': 'documents', 'txt': 'documents', 'notes': 'documents', 'downloads': 'download', 'sound': 'music', 'podcast': 'music', 'image': 'pictures', 'images': 'pictures', 'picture': 'pictures',
        'image-people': 'pictures', 'paint': 'print', 'drawing': 'print', 'design': 'print', 'video': 'videos', 'public': 'publicshare', 'html': 'network', 'remote': 'network', 'gdrive': 'cloud', 'onedrive': 'cloud',
        'dropbox': 'cloud', 'owncloud': 'cloud', 'script': 'development', 'build': 'development', 'recent': 'temp', 'bookmark': 'favorites', 'important': 'favorites', 'encrypted': 'locked', 'library': 'book', 'comic': 'book',
        'rpm': 'tar', 'deb': 'tar', 'flatpak': 'tar', 'snap': 'tar', 'appimage': 'tar', 'chart': 'table', 'calculate': 'table'}
folder('folder')
for n, m in MARK.items(): folder('folder-' + n, m)
for c in TINT:
    if c: folder('folder-' + c, tint=c)
for size in ('64/places', '22/places'):
    for a, b in SAME.items(): link(size, 'folder-' + a, 'folder-' + b)
    for a in ('folder-yellow', 'folder-open', 'stock_folder', 'folder-activities', 'folder-black', 'folder-unlocked', 'folder-decrypted', 'folder-java', 'folder-mac', 'folder-windows', 'folder-android', 'folder-docker',
              'folder-blender', 'folder-godot', 'folder-language', 'folder-presentation', 'folder-sign', 'folder-crash', 'folder-extension', 'inode-directory'): link(size, a, 'folder')
    link(size, 'folder_html', 'folder-network'); link(size, 'library-music', 'folder-music'); link(size, 'favorites', 'folder-favorites')
    link(size, 'network-server', 'network-workgroup')

# ---- home, desktop, trash, network ----
def place(name, art):
    write('64/places', name, 64, f'<g transform="scale({64/22:.5f})">{art}</g>', PD); write('22/places', name, 22, art, PD)
PD = grad('m', 4, 20, '#eef2f6', '#a9b6c2') + grad('r', 2, 11, '#c9685c', '#9c4038') + grad('s', 4, 14, '#5b8bbb', '#2f5d8c')
LN = '#26323d'
place('user-home', f'<path d="M4.500 10v9h13v-9L11 4z" fill="url(#m)" stroke="{LN}" stroke-width=".8"/><path d="M9.500 19v-5.500h3V19z" fill="#8a5a2c" stroke="{LN}" stroke-width=".6"/><path d="M1.500 11L11 2.500 20.500 11l-1.700 1.700L11 5.700 3.200 12.700z" fill="url(#r)" stroke="{LN}" stroke-width=".8" stroke-linejoin="round"/>')
place('user-desktop', f'<path d="M1.500 3.500h19v12h-19z" fill="url(#m)" stroke="{LN}" stroke-width=".8"/><path d="M3.300 5.300h15.400v8.400H3.300z" fill="url(#s)"/><path d="M9 15.500h4v2.500h3v1.500H6V18h3z" fill="#8896a3" stroke="{LN}" stroke-width=".6"/>')
BIN = f'<path d="M4.500 6.500h13l-1.300 13H5.800z" fill="url(#m)" stroke="{LN}" stroke-width=".8" stroke-linejoin="round"/><path d="M8 9l.5 8M11 9v8M14 9l-.5 8" stroke="#66747f"/><path d="M3.500 4.500h15v2h-15z" fill="#dde4ea" stroke="{LN}" stroke-width=".8"/>'
place('user-trash', BIN + f'<path d="M9 4.500V3h4v1.500" fill="none" stroke="{LN}" stroke-width=".8"/>')
place('user-trash-full', f'<path d="M6 5l1.500-3.500 4 1.500L15 1.500 16.500 5z" fill="#fff" stroke="{LN}" stroke-width=".7"/>' + BIN)
place('network-workgroup', f'<path d="M4.500 2.500h13v9h-13z" fill="url(#m)" stroke="{LN}" stroke-width=".8"/><path d="M6 4h10v6H6z" fill="url(#s)"/><path d="M11 11.500V16M3 16h16" stroke="{LN}"/><path d="M1.500 15h4v4h-4zM9 15h4v4H9zM16.500 15h4v4h-4z" fill="#f0c867" stroke="{LN}" stroke-width=".8"/>')
for size in ('64/places', '22/places'): link(size, 'desktop', 'user-desktop')

# ---- file types: mark and colour on a white page ----
KIND = {'text-x-generic': ('doc', '#4f7299'), 'application-x-executable': ('gear', '#46535f'), 'text-x-script': ('code', '#2d6b6b'), 'text-html': ('globe', '#2f6f9f'), 'image-x-generic': ('image', '#3d7a5c'),
        'audio-x-generic': ('music', '#a04b4b'), 'video-x-generic': ('video', '#6a4a86'), 'package-x-generic': ('zip', '#8a5a2c'), 'application-x-cd-image': ('disc', '#46637f'), 'application-pdf': ('pdf', '#b03a34'),
        'x-office-document': ('doc', '#1f5f9f'), 'x-office-spreadsheet': ('table', '#2e7a46'), 'x-office-presentation': ('slides', '#b8602a'), 'x-office-drawing': ('draw', '#8a6a1c'), 'font-x-generic': ('font', '#46535f'),
        'application-x-sqlite3': ('database', '#5f5596'), 'application-certificate': ('key', '#8a6a1c'), 'application-x-rom': ('game', '#6a4a86'), 'message': ('mail', '#7a5a94'), 'application-epub+zip': ('book', '#2d6b6b'),
        'unknown': ('unknown', '#66747f')}
for n, (m, c) in KIND.items():
    write('64/mimetypes', n, 64, f'<path d="M12.500 4.500h27l12 12v43h-39z" fill="url(#p)" stroke="#44525f" stroke-linejoin="round"/><path d="M39.500 4.500v12h12z" fill="#c3ced8" stroke="#44525f" stroke-linejoin="round"/>'
          f'<path d="M13.500 5.500h25" stroke="#fff"/><path d="M13 52h38v7H13z" fill="{c}"/>' + glyph(m, c, 20, 22, 24, 2.600), grad('p', 4, 60, '#ffffff', '#e4eaf0'))
    write('22/mimetypes', n, 22, f'<path d="M3.500 1.500h10l5 5v14h-15z" fill="#fbfcfd" stroke="#44525f" stroke-linejoin="round"/><path d="M13.500 1.500v5h5z" fill="#c3ced8" stroke="#44525f" stroke-linejoin="round"/>' + glyph(m, c, 5.800, 8, 10.500, 1.300))
RULES = [(r'x-cd-image|x-iso|efi\.iso|x-cue|x-cda|compressed-iso|diskimage|x-k3b|raw-disk|ms-wim|x-toc|x-cdrdao|qemu|x-vdi', 'application-x-cd-image'), (r'-rom|\.rom|nintendo|x-n64|x-nes|x-snes', 'application-x-rom'),
 (r'pdf|postscript|djvu|x-dvi|bzdvi|gzdvi', 'application-pdf'), (r'epub|fictionbook|mobipocket|x-chm|x-cb', 'application-epub+zip'),
 (r'spreadsheet|excel|\.calc|gnumeric|text-csv|tab-separated|\.xl|sheet', 'x-office-spreadsheet'), (r'presentation|powerpoint|impress|\.p[po]t|slide', 'x-office-presentation'),
 (r'sqlite|-sql|database|ms-access|kexi', 'application-x-sqlite3'), (r'drawing|\.draw|graphics|visio|illustrator|x-karbon|x-dia|svg|krita|xcf|photoshop|blender|scribus', 'x-office-drawing'),
 (r'opendocument\.text|msword|ms-word|wordprocessing|writer|abiword|kword|rtf|\.do[ct]|wordperfect|x-lyx|office-document|publisher|onenote|template|infopath', 'x-office-document'),
 (r'certificate|pgp|pkcs|pkix|encrypted|keys|keygroup|pkpass|x509|pem-key', 'application-certificate'), (r'font', 'font-x-generic'),
 (r'zip|rar|7z|tar|compress|archive|x-ar$|-arj|-ace|-arc$|x-deb|debian|x-rpm|flatpak|snap|squashfs|x-lha|lzma|lzop|cpio|x-jar|package|bundle|bittorrent|x-tzo|xz-pkg|x-zoo|source-rpm', 'package-x-generic'),
 (r'html|rss|atom|x-uri|web(?!m)|kml', 'text-html'), (r'message|outlook|mbox|vcard|calendar', 'message'),
 (r'x-executable$|sharedlib|x-object|x-core|appimage|ms-dos|msdownload|x-desktop|application-x-sharedlibrary|ms-shortcut|x-elf', 'application-x-executable'),
 (r'^image', 'image-x-generic'), (r'^audio|application-ogg|realmedia|audacity', 'audio-x-generic'), (r'^video|flash-video|kdenlive|mplayer', 'video-x-generic'),
 (r'x-python|c\+\+|x-c|x-h|java|script|x-perl|x-php|ruby|x-go|rust|json|xml|yaml|toml|cmake|makefile|css|x-tcl|awk|x-m4|qml|lua|x-sh|kotlin|patch|diff|x-godot|haskell|pascal|x-asm|typescript|x-tex|vala|lisp|scheme|fortran|designer|qt\.resource|gettext|gdscript', 'text-x-script'),
 (r'^text|x-srt|subrip|x-sami|troff|partial-download|zerosize', 'text-x-generic')]
NAMES = (ROOT / 'tools/icon-names.txt').read_text().split()
for n in NAMES:
    if n in KIND or n.startswith('inode') or re.search(r'symlink|blockdevice|chardevice', n): continue
    for pat, target in RULES:
        if re.search(pat, n): break
    else: target = 'unknown'
    for size in ('64/mimetypes', '22/mimetypes'): link(size, n, target)

# ---- apps: coloured rounded squares, as on the Shelf in the mockup ----
APPS = {'system-file-manager': ('folder', '#b9852a', 'org.kde.dolphin'), 'utilities-terminal': ('terminal', '#2b3a48', 'org.kde.konsole konsole'), 'accessories-text-editor': ('doc', '#3d7a5c', 'kate org.kde.kate kwrite org.kde.kwrite'),
        'preferences-system': ('sliders', '#5f6f3c', 'systemsettings org.kde.systemsettings'), 'accessories-calculator': ('calc', '#55677a', 'kcalc org.kde.kcalc'), 'system-search': ('find', '#8a5a2c', 'kfind org.kde.kfind'),
        'ark': ('zip', '#8a5a2c', 'org.kde.ark'), 'gwenview': ('image', '#3f6f9f', 'org.kde.gwenview'), 'okular': ('read', '#8c4545', 'org.kde.okular'), 'spectacle': ('camera', '#6a4a86', 'org.kde.spectacle applets-screenshooter'),
        'utilities-system-monitor': ('graph', '#2d6b6b', 'org.kde.plasma-systemmonitor ksysguard')}
def mix(c, t, p): return '#%02x%02x%02x' % tuple(round(int(c[i:i+2], 16) * (1-p) + t * p) for i in (1, 3, 5))
for n, (m, c, same) in APPS.items():
    write('apps', n, 22, '<rect x=".5" y=".5" width="21" height="21" rx="4" fill="url(#a)" stroke="#26323d"/><path d="M2 5a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3" fill="none" stroke="#fff" stroke-opacity=".55"/>'
          + glyph(m, '#ffffff', 5, 5, 12, 1.500), grad('a', 0, 22, mix(c, 255, .15), mix(c, 0, .12)))
    for s in same.split(): link('apps', s, n)

# KDE swaps a missing name for a generic one (audio-volume-high -> audio-x-generic) before it tries the
# inherited theme. Listing Breeze's folders here too lets its exact names win. install.sh adds the
# 'breeze' link they go through. Without Breeze the folders are skipped.
BREEZE = [(f'breeze/{c}/{s}', s, a, b, x, t) for c, x, sizes in (
    ('actions', 'Actions', ((12,), (16,), (22,), (24,), (32, 32, 256), (48, 48, 256), (64, 32, 256))),
    ('status', 'Status', ((16,), (22,), (24,), (32,), (64, 22, 256))),
    ('devices', 'Devices', ((16,), (22,), (32,), (64, 24, 256))),
    ('applets', 'Status', ((16,), (22, 22, 256), (48, 32, 256), (64, 32, 256), (128, 32, 256), (256, 48, 256))),
    ('preferences', 'Applications', ((22,), (32, 32, 256))),
    ('categories', 'Categories', ((22,), (32, 32, 256))),
) for s, a, b, t in ((z[0], z[1], z[2], 'Scalable') if len(z) == 3 else (z[0], z[0], z[0], 'Fixed') for z in sizes)]
(T / 'index.theme').write_text("""[Icon Theme]
Name=Lumen
Comment=Yellow folders, white pages and coloured app tiles
Inherits=breeze,hicolor
Example=folder
FollowsColorScheme=false
Directories=64/places,22/places,64/mimetypes,22/mimetypes,apps,""" + ','.join(d[0] for d in BREEZE) + """

""" + ''.join(f"[{d}]\nSize={s}\nMinSize={a}\nMaxSize={b}\nContext={c}\nType={t}\n\n" for d, s, a, b, c, t in (
    ('64/places', 64, 32, 512, 'Places', 'Scalable'), ('22/places', 22, 8, 31, 'Places', 'Scalable'), ('64/mimetypes', 64, 32, 512, 'MimeTypes', 'Scalable'), ('22/mimetypes', 22, 8, 31, 'MimeTypes', 'Scalable'), ('apps', 22, 8, 512, 'Applications', 'Scalable'), *BREEZE)))
files = list(T.rglob('*.svg')); print('built', sum(not f.is_symlink() for f in files), 'drawings,', sum(f.is_symlink() for f in files), 'links')
