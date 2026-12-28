#!/usr/bin/env bash
# Switches this desktop to the Lumen look. Run install.sh first.
# Changes: accent colour, colours, Kvantum app theme, icons, Plasma style, wallpaper, number of workspaces (up to 6)
# and the size and clock of the Lumen taskbar. Other panels are not touched.
set -uo pipefail
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
[ -d "$DATA/plasma/desktoptheme/Lumen" ] || { echo "Run install.sh first."; exit 1; }
get() { kreadconfig6 --file "$1" --group "$2" --key "$3"; }
SAVE="$DATA/lumen/before.txt"
if [ ! -f "$SAVE" ]; then
    { echo "Colours: $(get kdeglobals General ColorScheme)"
      echo "Plasma style: $(get plasmarc Theme name)"
      echo "Title bars: $(get kwinrc org.kde.kdecoration2 theme)"
      echo "Accent colour: $(get kdeglobals General AccentColor)"; } > "$SAVE"
fi
KV="${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum/kvantum.kvconfig"
if ! grep -q '^App style' "$SAVE"; then
    { echo "App style: $(get kdeglobals KDE widgetStyle)"; echo "Kvantum theme: $(get "$KV" General theme)"; } >> "$SAVE"
fi
if ! grep -q '^Icons' "$SAVE"; then echo "Icons: $(get kdeglobals Icons Theme)" >> "$SAVE"; fi
echo "Settings before Lumen:"; cat "$SAVE"; echo
kwriteconfig6 --file kdeglobals --group General --key AccentColor --delete
kwriteconfig6 --file kdeglobals --group General --key accentColorFromWallpaper --type bool false
plasma-apply-colorscheme BreezeLight >/dev/null 2>&1   # forces a refresh if Lumen is already selected
plasma-apply-colorscheme Lumen
plasma-apply-desktoptheme Lumen
if [ -n "$(find /usr/lib -name libkvantum.so -path '*styles*' 2>/dev/null | head -1)" ]; then
    mkdir -p "$(dirname "$KV")"
    kwriteconfig6 --file "$KV" --group General --key theme Lumen
    kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle kvantum
    dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:2 int32:0
else
    echo "Kvantum is not installed, so app buttons were left alone."
fi
CHANGE="$(find /usr/lib -name plasma-changeicons -type f 2>/dev/null | head -1)"
if [ -n "$CHANGE" ]; then
    "$CHANGE" Lumen
else
    kwriteconfig6 --file kdeglobals --group Icons --key Theme Lumen
    for i in 0 1 2 3 4 5; do dbus-send --session --type=signal /KIconLoader org.kde.KIconLoader.iconChanged int32:$i; done
fi
plasma-apply-wallpaperimage "$DATA/wallpapers/Lumen"
call() { dbus-send --session --print-reply "$@" >/dev/null 2>&1; }
VD=(--dest=org.kde.KWin /VirtualDesktopManager)
have=$(dbus-send --session --print-reply=literal "${VD[@]}" org.freedesktop.DBus.Properties.Get string:org.kde.KWin.VirtualDesktopManager string:count | grep -o '[0-9]*$')
if [ -n "$have" ]; then
    for ((i = have; i < 6; i++)); do call "${VD[@]}" org.kde.KWin.VirtualDesktopManager.createDesktop uint32:$i string:"Workspace $((i + 1))"; done
    call "${VD[@]}" org.freedesktop.DBus.Properties.Set string:org.kde.KWin.VirtualDesktopManager string:rows variant:uint32:2
fi
call --dest=org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript string:'
var all = panels()
for (var i = 0; i < all.length; ++i) {
    var ours = false, w = all[i].widgets()
    for (var j = 0; j < w.length; ++j) {
        w[j].currentConfigGroup = ["General"]
        if (w[j].type == "org.kde.plasma.kicker" && String(w[j].readConfig("customButtonImage")).indexOf("/lumen/launch.svg") >= 0) ours = true
    }
    if (!ours) continue
    all[i].height = 38
    for (var j = 0; j < w.length; ++j) {
        if (w[j].type == "org.kde.plasma.taskmanager") {
            w[j].currentConfigGroup = ["General"]
            w[j].writeConfig("maxTextLines", 1); w[j].writeConfig("taskMaxWidth", 0)
        }
        w[j].reloadConfig()
    }
    // swap the standard clock for the Lumen one
    for (var j = 0; j < w.length; ++j) {
        if (w[j].type == "org.kde.plasma.digitalclock") { w[j].remove(); all[i].addWidget("org.lumen.clock") }
    }
}'
echo; echo "App style in use: $(get kdeglobals KDE widgetStyle)"
echo "Kvantum theme: $(get "$KV" General theme)"
echo "Icons: $(get kdeglobals Icons Theme)"
echo "Lumen is on. Close and reopen apps to see the new look inside them."
