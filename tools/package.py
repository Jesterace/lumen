#!/usr/bin/env python3
"""Packs Lumen for the KDE Store, one file per listing.
Run: python3 tools/package.py [output folder]   Default: ../lumen-store/upload
The Global Theme is only built once every listing it needs has a number in store-ids.txt,
which sits next to the output folder."""
import io, json, pathlib, re, sys, tarfile, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / 'lumen-store' / 'upload'
VERSION = '1.0'
NEWER = {'org.lumen.launchers': '1.1'}   # widgets updated since then
WEB = 'https://github.com/Jesterace/lumen'
INFO = {'License': 'GPL-3.0-or-later', 'Website': WEB, 'Version': VERSION}
OUT.mkdir(parents=True, exist_ok=True)
SKIP = {'__pycache__', '.directory'}

def plain(info):   # no user names from this computer inside the archives
    info.uid = info.gid = 0; info.uname = info.gname = ''; return info
def with_info(text):
    d = json.loads(text); p = d.setdefault('KPlugin', {}); p.update(INFO); p['Version'] = NEWER.get(p.get('Id'), VERSION); return json.dumps(d, indent=4) + '\n'
def tar(name, folder, top, extra=()):
    """extra: (path in archive, bytes) or (path in archive, link target as text)"""
    with tarfile.open(OUT / name, 'w:gz') as t:
        for f in sorted(folder.rglob('*')):
            if SKIP & set(f.parts) or (f.is_dir() and not f.is_symlink()): continue
            rel = f.relative_to(folder).as_posix(); arc = f'{top}/{rel}' if top else rel
            if rel == 'metadata.json': add(t, arc, with_info(f.read_text()).encode())
            elif rel == 'metadata.desktop': add(t, arc, re.sub(r'(?m)^X-KDE-PluginInfo-Version=.*$', f'X-KDE-PluginInfo-Version={VERSION}\nX-KDE-PluginInfo-License=GPL-3.0-or-later\nX-KDE-PluginInfo-Website={WEB}', f.read_text()).encode())
            else: t.add(f, arc, recursive=False, filter=plain)
        if top: add(t, f'{top}/LICENSE', (ROOT / 'LICENSE').read_bytes())
        for arc, body in extra:
            if isinstance(body, bytes): add(t, arc, body)
            else:
                i = plain(tarfile.TarInfo(arc)); i.type = tarfile.SYMTYPE; i.linkname = body; t.addfile(i)
    print('  ' + name)
def add(t, arc, data):
    i = plain(tarfile.TarInfo(arc)); i.size = len(data); i.mode = 0o644; t.addfile(i, io.BytesIO(data))

print('Packed into', OUT)
tar('lumen-colours.tar.gz', ROOT / 'color-schemes', '')
tar('lumen-plasma-style.tar.gz', ROOT / 'desktoptheme/Lumen', 'Lumen')
tar('lumen-window-frame.tar.gz', ROOT / 'aurorae/Lumen', 'Lumen')
# The store does not run install.sh, so the link to Breeze's own icons goes in the archive.
tar('lumen-icons.tar.gz', ROOT / 'icons/Lumen', 'Lumen', [('Lumen/breeze', '/usr/share/icons/breeze')])
tar('lumen-kvantum.tar.gz', ROOT / 'kvantum/Lumen', 'Lumen')
tar('lumen-wallpaper.tar.gz', ROOT / 'wallpapers/Lumen', 'Lumen')
for w in sorted((ROOT / 'plasmoids').iterdir()):
    name = f"lumen-{w.name.split('.')[-1]}.plasmoid"
    with zipfile.ZipFile(OUT / name, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(w.rglob('*')):
            if f.is_file() and not SKIP & set(f.parts):
                rel = f.relative_to(w).as_posix()
                z.writestr(rel, with_info(f.read_text()) if rel == 'metadata.json' else f.read_bytes())
        z.write(ROOT / 'LICENSE', 'LICENSE')
    print('  ' + name)

# ---- Global Theme: points at the other listings by number ----
NEEDS = {'colours': 'colorschemes', 'plasma-style': 'plasma-themes', 'window-frame': 'window-decorations', 'icons': 'icons', 'wallpaper': 'wallpaper',
         'clock': 'plasmoids', 'launchers': 'plasmoids', 'load': 'plasmoids', 'media': 'plasmoids', 'workspaces': 'plasmoids'}
ids_file = OUT.parent / 'store-ids.txt'
if not ids_file.exists():
    ids_file.write_text('# The number at the end of each store page address, for example 1234567\n' + ''.join(f'{n} = \n' for n in NEEDS))
ids = dict(re.findall(r'(?m)^([\w-]+)[ \t]*=[ \t]*(\d+)[ \t]*$', ids_file.read_text()))
missing = [n for n in NEEDS if n not in ids]
if missing and '--test' not in sys.argv:
    print('Global Theme not built yet. Still needs numbers for:', ', '.join(missing)); sys.exit()
ID = 'org.lumen.desktop'
meta = {'KPackageStructure': 'Plasma/LookAndFeel', 'X-Plasma-APIVersion': '2', 'KPlugin': {'Authors': [{'Name': 'Jesterace'}], 'Category': '', 'Description': 'A soft, bevelled blue-grey desktop with a side Shelf', 'Id': ID, 'Name': 'Lumen', **INFO}}
if not missing: meta['X-KPackage-Dependencies'] = [f'kns://{k}.knsrc/api.kde-look.org/{ids[n]}' for n, k in NEEDS.items()]
defaults = """[kdeglobals][General]
ColorScheme=Lumen

[kdeglobals][Icons]
Theme=Lumen

[plasmarc][Theme]
name=Lumen

[Wallpaper]
Image=Lumen

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae.v2
theme=__aurorae__svg__Lumen
"""
def body(name, start):   # reuse the panel templates, without the part that looks for free edges
    return (ROOT / f'layout-templates/org.lumen.{name}/contents/layout.js').read_text().split(start, 1)[1]
look = 'panel.lengthMode = "fill"'
layout = ('for (var i = 0, all = desktopsForActivity(currentActivity()); i < all.length; ++i) all[i].wallpaperPlugin = "org.kde.image"\n\n'
    'function taskbar() {\nvar panel = new Panel\npanel.location = "bottom"\npanel.height = 38\n' + look + body('taskbar', look).replace('"/lumen/launch.svg"', f'"/plasma/look-and-feel/{ID}/contents/launch.svg"') + '}\n\n'
    'function shelf() {\nvar panel = new Panel\npanel.location = "right"\npanel.height = 176\n' + look + body('shelf', look) + '}\n\ntaskbar()\nshelf()\n')
shot = OUT.parent / 'pictures'
files = {'metadata.json': json.dumps(meta, indent=4).encode() + b'\n', 'contents/defaults': defaults.encode(), 'contents/layouts/org.kde.plasma.desktop-layout.js': layout.encode(),
         'contents/launch.svg': (ROOT / 'images/launch.svg').read_bytes(), 'contents/previews/preview.png': (ROOT / 'docs/desktop.png').read_bytes(),
         'contents/previews/fullscreenpreview.jpg': (shot / 'fullscreen.jpg').read_bytes() if (shot / 'fullscreen.jpg').exists() else b'', 'LICENSE': (ROOT / 'LICENSE').read_bytes()}
with tarfile.open(OUT / 'lumen-global-theme.tar.gz', 'w:gz') as t:
    for k, b in files.items():
        if b: add(t, f'{ID}/{k}', b)
print('  lumen-global-theme.tar.gz')
