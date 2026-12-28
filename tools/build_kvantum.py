#!/usr/bin/env python3
"""Generates the Lumen Kvantum theme (buttons, tabs, scrollbars, menus inside apps).
Run: python3 tools/build_kvantum.py   Never opens a window."""
import pathlib
from svgbox import Svg
ROOT = pathlib.Path(__file__).resolve().parent.parent
K = ROOT / 'kvantum' / 'Lumen'
EDGE, SOFT, LIGHT, SHADE, FACE, PANEL, ACCENT, TEXT = '#5c6a77', '#7f8d9a', '#f4f7fa', '#a3b0bc', '#ccd4dc', '#dde4ea', '#2f5d8c', '#18222c'
v = Svg(K)

def nine(name, layers, C=3, M=18, grad=None):
    """Kvantum calls the middle piece just 'name'; the 8 borders get a suffix."""
    y = v.y; H = 2*C + M; n = len(v.b)
    if grad:
        g = v.grad(y + 1, y + H - 1, [(0, grad[0]), (.52, grad[1]), (1, grad[2])])
        layers = layers + [((2, 2, 2, 2), 1, g)]
    v.box(name, layers, C, (), mid=M)
    v.b[n:] = [b.replace(f'id="{name}-center"', f'id="{name}"') for b in v.b[n:]]
def bevel(name, top, mid, low, hi, lo, edge=EDGE):
    nine(name, [((0,0,0,0), 3, edge), ((1,1,1,1), 2, lo), ((1,1,2,2), 2, hi)], grad=(top, mid, low))
def flat(name, fill, edge=None, r=2):
    nine(name, ([((0,0,0,0), r, edge), ((1,1,1,1), max(r-1, 0), fill)] if edge else [((0,0,0,0), r, fill)]))
def sunk(name, fill, edge='#66747f'):
    nine(name, [((0,0,0,0), 1, edge), ((1,1,1,1), 0, '#c3ccd4'), ((2,2,1,1), 0, fill)])

UP = {'normal': ('#f3f6f9', '#d3dbe2', '#bcc7d1', '#ffffff', SHADE), 'focused': ('#ffffff', '#e6ecf1', '#d0dae2', '#ffffff', '#a9b6c2'),
      'pressed': ('#a9b6c2', '#b4c0cb', '#bfcad4', SOFT, PANEL), 'toggled': ('#a9b6c2', '#b1bdc9', '#bcc7d1', '#6f7e8c', PANEL),
      'disabled': ('#d8dfe5', '#d0d8df', '#c8d1d9', '#e6ebef', '#bcc6cf')}
for st, c in UP.items():
    edge = '#97a4b0' if st == 'disabled' else EDGE
    for el in ('button', 'header', 'spin', 'scrollbarslider', 'slidercursor'): bevel(f'{el}-{st}', *c, edge=edge)
for st in ('normal', 'focused', 'pressed', 'toggled', 'disabled'):
    sunk(f'lineedit-{st}', '#e3e8ed' if st == 'disabled' else '#ffffff', {'focused': ACCENT, 'pressed': ACCENT, 'disabled': '#97a4b0'}.get(st, '#66747f'))
    sunk(f'progress-{st}', '#ffffff')
sunk('common-normal', '#ffffff'); sunk('scrollgroove-normal', '#b7c2cc', SOFT); flat('group-normal', '#d5dde4', SOFT, 3)
nine('menu-normal', [((0,0,0,0), 2, '#46535f'), ((1,1,1,1), 1, '#8896a3'), ((1,1,2,2), 1, LIGHT), ((2,2,2,2), 0, PANEL)])
nine('tooltip-normal', [((0,0,0,0), 2, '#46535f'), ((1,1,1,1), 1, '#eef2f6')])
flat('toolbar-normal', FACE, r=0); flat('menubar-normal', FACE, r=0); flat('dock-normal', '#c0cad4', SOFT, 2)
flat('titlebar-normal', '#a9b6c2', r=0); flat('titlebar-focused', ACCENT, r=0)
for st in ('focused', 'pressed', 'toggled'):
    flat(f'menuitem-{st}', ACCENT); flat(f'menubaritem-{st}', '#e4eaf0' if st == 'focused' else ACCENT)
flat('itemview-focused', '#dfe7ef'); flat('itemview-pressed', ACCENT); flat('itemview-toggled', ACCENT); flat('itemview-toggled-inactive', '#a9bdd1')
for st in ('normal', 'focused', 'pressed'): flat(f'splitter-{st}', SHADE, r=0)
# slider groove: empty part, then filled part
sunk('slider-normal', '#ffffff', SOFT); nine('slider-toggled', [((0,0,0,0), 1, '#23486d'), ((1,1,1,1), 0, ACCENT)])
for st in ('normal', 'disabled'): nine(f'progress-pattern-{st}', [((0,0,0,0), 0, '#8fb2d4' if st == 'normal' else '#b9c8d6')])
# tabs: open at the bottom, the active one joins the page below it
nine('tabframe-normal', [((0,0,0,0), 0, EDGE), ((1,1,1,1), 0, SHADE), ((1,1,2,2), 0, '#ffffff'), ((2,2,2,2), 0, PANEL)])
for st, g in (('normal', UP['normal'][:3]), ('focused', UP['focused'][:3]), ('toggled', ('#eef2f5', '#e3e9ee', PANEL)), ('disabled', UP['disabled'][:3])):
    b = -4 if st == 'toggled' else 0
    y = v.y; gr = v.grad(y + 1, y + 23, [(0, g[0]), (.52, g[1]), (1, g[2])]); n = len(v.b); nm = f'tab-{st}'
    v.box(nm, [((0,0,0,b), 3, EDGE), ((1,1,1,b or 1), 2, SHADE), ((1,1,2,b or 1), 2, '#ffffff'), ((2,2,2,b or 1), 1, gr)], 3, (), mid=18)
    v.b[n:] = [x.replace(f'id="{nm}-center"', f'id="{nm}"') for x in v.b[n:]]

# small pictures, each on its own transparent square
def pic(name, size, body):
    v.b.append(f'<g id="{name}" transform="translate(100 {v.y})"><rect width="{size}" height="{size}" fill="#000" fill-opacity="0"/>{body}</g>'); v.y += size + 4
INK = {'normal': '#26323d', 'focused': '#000000', 'pressed': ACCENT, 'toggled': '#26323d', 'disabled': '#8d99a5'}
A = {'up': 'M1 7l4-5 4 5z', 'down': 'M1 3l4 5 4-5z', 'left': 'M7 1L2 5l5 4z', 'right': 'M3 1l5 4-5 4z', 'plus': 'M4 1h2v3h3v2H6v3H4V6H1V4h3z', 'minus': 'M1 4h8v2H1z'}
for st, c in INK.items():
    for a, d in A.items(): pic(f'arrow-{a}-{st}', 10, f'<path d="{d}" fill="{c}"/>')
    X = f'<path d="M3 3l6 6M9 3l-6 6" stroke="{c}" stroke-width="1.8"/>'
    pic(f'tab-close-{st}', 12, ('<rect width="12" height="12" rx="2" fill="#fff" fill-opacity=".7"/>' if st == 'focused' else '') + X)
    for m, d in {'close': X, 'maximize': f'<path d="M2 2h8v8H2zM3.500 4v4.500h5V4z" fill-rule="evenodd" fill="{c}"/>', 'minimize': f'<path d="M2 8h8v2H2z" fill="{c}"/>',
                 'restore': f'<path d="M4 2h6v6H4zM2 4h1v5h5v1H2z" fill="{c}"/>', 'shade': f'<path d="M2 2h8v2H2z" fill="{c}"/>', 'menu': f'<path d="M2 3h8v1H2zM2 6h8v1H2zM2 9h8v1H2z" fill="{c}"/>'}.items(): pic(f'mdi-{m}-{st}', 12, d)
    # ticks and dots
    off = st == 'disabled'; edge = '#97a4b0' if off else (ACCENT if st == 'focused' else '#66747f'); bg = '#e3e8ed' if off else '#fff'; on = '#8fa3b7' if off else ACCENT
    box = f'<rect width="15" height="15" rx="2" fill="{edge}"/><rect x="1" y="1" width="13" height="13" rx="1" fill="#c3ccd4"/><rect x="2" y="2" width="12" height="12" fill="{bg}"/>'
    full = f'<rect width="15" height="15" rx="2" fill="{on}"/>'
    pic(f'checkbox-{st}', 15, box)
    pic(f'checkbox-checked-{st}', 15, full + '<path d="M3.500 7.500l3 3 5-6" stroke="#fff" stroke-width="2.200" fill="none"/>')
    pic(f'checkbox-tristate-{st}', 15, full + '<path d="M3.500 6.500h8v2h-8z" fill="#fff"/>')
    ring = f'<circle cx="7.500" cy="7.500" r="7.500" fill="{edge}"/><circle cx="7.500" cy="7.500" r="6.500" fill="{bg}"/>'
    pic(f'radio-{st}', 15, ring); pic(f'radio-checked-{st}', 15, ring + f'<circle cx="7.500" cy="7.500" r="3.700" fill="{on}"/>')
    pic(f'grip-{st}', 13, '<path d="M2 3h9v1H2zM2 6h9v1H2zM2 9h9v1H2z" fill="#7f8d9a"/><path d="M2 4h9v1H2zM2 7h9v1H2zM2 10h9v1H2z" fill="#fff"/>')
    pic(f'splitter-grip-{st}', 16, '<path d="M7 3h2v2H7zM7 7h2v2H7zM7 11h2v2H7z" fill="#8896a3"/>')
    pic(f'menuitem-tearoff-{st}', 10, '<path d="M0 5h10v1H0z" fill="#8896a3"/>')
pic('sizegrip-normal', 13, '<path d="M12 2L2 12M12 6L6 12M12 10l-2 2" stroke="#7f8d9a" stroke-width="1.300"/>')
pic('slider-tick-normal', 10, '<path d="M4 0h1v10H4z" fill="#66747f"/>')
pic('toolbar-handle', 10, '<path d="M4 0h1v10H4z" fill="#8896a3"/><path d="M5 0h1v10H5z" fill="#fff"/>'); pic('toolbar-separator', 10, '<path d="M4 0h1v10H4z" fill="#8896a3"/><path d="M5 0h1v10H5z" fill="#fff"/>')
pic('menuitem-separator', 10, '<path d="M0 4h10v1H0z" fill="#8896a3"/><path d="M0 5h10v1H0z" fill="#fff"/>')
pic('header-separator', 10, '<path d="M4 0h1v10H4z" fill="#8896a3"/>'); pic('tab-tear', 10, '<path d="M4 0h1v10H4z" fill="#8896a3"/>')
pic('dial', 40, f'<circle cx="20" cy="20" r="19" fill="{EDGE}"/><circle cx="20" cy="20" r="18" fill="{PANEL}"/>'); pic('dial-handle', 10, f'<circle cx="5" cy="5" r="4" fill="{ACCENT}"/>'); pic('dial-notches', 40, '')
for s, d in {'top': 'M0 0h20v1H0z', 'bottom': 'M0 2h20v1H0z', 'left': 'M0 0h1v20H0z', 'right': 'M2 0h1v20H2z'}.items():
    w, h = (20, 3) if s in ('top', 'bottom') else (3, 20)
    v.b.append(f'<g id="focus-{s}" transform="translate(150 {v.y})"><rect width="{w}" height="{h}" fill="#000" fill-opacity="0"/><path d="{d}" fill="{ACCENT}"/></g>'); v.y += h + 4
# the default button gets a dark outline, like OK in the mockup
v.save('Lumen.svg', hint=False)

(K/'Lumen.kvconfig').write_text(f"""[%General]
author=Jesterace
comment=Soft bevelled blue-grey
respect_DE=true
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
left_tabs=false
attach_active_tab=true
joined_inactive_tabs=false
composite=true
menu_shadow_depth=0
tooltip_shadow_depth=0
splitter_width=1
scroll_width=16
scroll_min_extent=36
scroll_arrows=true
scrollbar_in_view=false
transient_scrollbar=false
slider_width=8
slider_handle_width=12
slider_handle_length=20
check_size=15
center_toolbar_handle=true
toolbar_item_spacing=3
toolbar_interior_spacing=2
toolbar_separator_thickness=2
menubar_mouse_tracking=true
tree_branch_line=true
fill_rubberband=false
groupbox_top_label=true
button_contents_shift=true
slim_toolbars=false
animate_states=false
no_inactiveness=false
spread_menuitems=false
inline_spin_indicators=false
vertical_spin_indicators=true
combo_as_lineedit=false
square_combo_button=true
submenu_overlap=2
tooltip_delay=-1

[GeneralColors]
window.color={FACE}
base.color=#ffffff
alt.base.color=#eef2f6
button.color=#d3dbe2
light.color=#f4f7fa
mid.light.color=#dde4ea
dark.color=#7f8d9a
mid.color=#a3b0bc
highlight.color={ACCENT}
inactive.highlight.color=#a9bdd1
tooltip.base.color=#eef2f6
text.color={TEXT}
window.text.color={TEXT}
button.text.color={TEXT}
disabled.text.color=#74818d
tooltip.text.color={TEXT}
highlight.text.color=#ffffff
inactive.highlight.text.color={TEXT}
link.color=#1f4b78
link.visited.color=#6a4a86

[Hacks]
respect_darkness=false
normal_default_pushbutton=false
single_top_toolbar=false
kcapacitybar_as_progressbar=true
centered_forms=false

[PanelButtonCommand]
frame=true
frame.element=button
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
interior=true
interior.element=button
indicator.size=10
indicator.element=arrow
text.normal.color={TEXT}
text.focus.color={TEXT}
text.press.color={TEXT}
text.toggle.color={TEXT}
text.shadow=false
text.margin=1
text.iconspacing=5
text.margin.top=2
text.margin.bottom=2
text.margin.left=6
text.margin.right=6

[PanelButtonTool]
inherits=PanelButtonCommand
text.margin.left=3
text.margin.right=3

[Dock]
inherits=PanelButtonCommand
frame=false
interior=false

[DockTitle]
inherits=PanelButtonCommand
frame=false
interior.element=dock
text.bold=true

[IndicatorSpinBox]
inherits=PanelButtonCommand
frame.element=spin
interior.element=spin
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
indicator.size=8

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior.element=radio
text.margin.left=4

[CheckBox]
inherits=PanelButtonCommand
frame=false
interior.element=checkbox
text.margin.left=4

[Focus]
inherits=PanelButtonCommand
frame.element=focus
interior=false
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
frame.patternsize=20

[GenericFrame]
inherits=PanelButtonCommand
frame.element=common
interior=false
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[LineEdit]
inherits=PanelButtonCommand
frame.element=lineedit
interior.element=lineedit
text.margin.left=4
text.margin.right=4

[DropDownButton]
inherits=PanelButtonCommand
indicator.element=arrow-down

[IndicatorArrow]
indicator.element=arrow
indicator.size=10

[ToolboxTab]
inherits=PanelButtonCommand

[Tab]
inherits=PanelButtonCommand
frame.element=tab
interior.element=tab
indicator.element=tab
indicator.size=12
text.margin.left=10
text.margin.right=10
text.margin.top=2
text.margin.bottom=2
text.toggle.bold=true

[TabFrame]
inherits=PanelButtonCommand
frame.element=tabframe
interior.element=tabframe

[TabBarFrame]
inherits=GenericFrame
frame=false
interior=false

[TreeExpander]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.size=10

[HeaderSection]
inherits=PanelButtonCommand
frame.element=header
interior.element=header
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[SizeGrip]
indicator.element=sizegrip

[Toolbar]
inherits=PanelButtonCommand
frame=false
interior.element=toolbar
indicator.element=toolbar
indicator.size=6

[Slider]
inherits=PanelButtonCommand
frame.element=slider
interior.element=slider
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[SliderCursor]
inherits=PanelButtonCommand
frame.element=slidercursor
interior.element=slidercursor

[Progressbar]
inherits=PanelButtonCommand
frame.element=progress
interior.element=progress
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.press.color=#ffffff
text.toggle.color=#ffffff
text.bold=true

[ProgressbarContents]
inherits=PanelButtonCommand
frame=false
interior.element=progress-pattern

[ItemView]
inherits=PanelButtonCommand
frame.element=itemview
interior.element=itemview
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.press.color=#ffffff
text.toggle.color=#ffffff
text.normal.inactive.color={TEXT}
text.toggle.inactive.color={TEXT}

[Splitter]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=splitter
indicator.element=splitter-grip
indicator.size=0

[Scrollbar]
inherits=PanelButtonCommand
indicator.size=8

[ScrollbarSlider]
inherits=PanelButtonCommand
frame.element=scrollbarslider
interior.element=scrollbarslider
indicator.element=grip
indicator.size=13

[ScrollbarGroove]
inherits=PanelButtonCommand
frame.element=scrollgroove
interior.element=scrollgroove
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[MenuItem]
inherits=PanelButtonCommand
frame.element=menuitem
interior.element=menuitem
indicator.element=menuitem
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
min_height=24
text.focus.color=#ffffff
text.press.color=#ffffff
text.toggle.color=#ffffff

[MenuBarItem]
inherits=PanelButtonCommand
frame.element=menubaritem
interior.element=menubaritem
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.press.color=#ffffff
text.toggle.color=#ffffff

[MenuBar]
inherits=PanelButtonCommand
frame=false
interior.element=menubar

[TitleBar]
inherits=PanelButtonCommand
frame=false
interior.element=titlebar
indicator.size=12
indicator.element=mdi
text.focus.color=#ffffff
text.bold=true

[ComboBox]
inherits=PanelButtonCommand
indicator.element=arrow-down

[Menu]
inherits=PanelButtonCommand
frame.element=menu
interior.element=menu
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3

[GroupBox]
inherits=GenericFrame
frame=true
interior=true
frame.element=group
interior.element=group
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.bold=true

[ToolTip]
inherits=GenericFrame
interior=true
frame.element=tooltip
interior.element=tooltip

[Window]
interior=false
""")
print('built')
