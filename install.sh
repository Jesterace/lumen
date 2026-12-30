#!/usr/bin/env bash
# Copies Lumen into your home folder. It does not switch your theme.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
mkdir -p "$DATA/color-schemes" "$DATA/aurorae/themes/Lumen" "$DATA/plasma/plasmoids" "$DATA/plasma/layout-templates" "$DATA/lumen" "$DATA/plasma/desktoptheme" "$DATA/wallpapers"
cp color-schemes/Lumen.colors "$DATA/color-schemes/"
cp aurorae/Lumen/* "$DATA/aurorae/themes/Lumen/"
cp -r plasmoids/org.lumen.* "$DATA/plasma/plasmoids/"
cp -r layout-templates/org.lumen.* "$DATA/plasma/layout-templates/"
cp images/launch.svg "$DATA/lumen/"
cp -r desktoptheme/Lumen "$DATA/plasma/desktoptheme/"
cp -r wallpapers/Lumen "$DATA/wallpapers/"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
mkdir -p "$CONF/Kvantum"
cp -r kvantum/Lumen "$CONF/Kvantum/"
mkdir -p "$DATA/icons"
rm -rf "$DATA/icons/Lumen"
cp -a icons/Lumen "$DATA/icons/"
# Lets Breeze's own icons (speaker, network, settings...) be found by their exact names.
IFS=: read -ra DIRS <<< "${XDG_DATA_DIRS:-/usr/local/share:/usr/share}:/usr/share"
for d in "${DIRS[@]}"; do
    if [ -d "$d/icons/breeze" ]; then ln -s "$d/icons/breeze" "$DATA/icons/Lumen/breeze"; break; fi
done
echo "Lumen files are in place."
