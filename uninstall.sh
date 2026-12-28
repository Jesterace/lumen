#!/usr/bin/env bash
# Removes only Lumen's own files. Switch to another theme and remove the Lumen panels first.
set -euo pipefail
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
rm -f "$DATA/color-schemes/Lumen.colors"
rm -rf "$DATA/aurorae/themes/Lumen"
rm -rf "$DATA/plasma/plasmoids/"org.lumen.{launchers,load,workspaces,clock,media}
rm -rf "$DATA/plasma/layout-templates/"org.lumen.{shelf,taskbar}
rm -rf "$DATA/lumen"
rm -rf "$DATA/plasma/desktoptheme/Lumen" "$DATA/wallpapers/Lumen"
rm -rf "${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum/Lumen"
rm -rf "$DATA/icons/Lumen"
echo "Lumen removed."
