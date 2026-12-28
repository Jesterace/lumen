#!/usr/bin/env bash
# Adds the media controls to an existing Lumen Shelf, above System load. Run install.sh first.
# System load and Workspaces are re-added below it to get the order right. Nothing else is touched.
set -uo pipefail
out=$(dbus-send --session --print-reply=literal --dest=org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript string:'
var all = panels(), result = "No Lumen Shelf found."
for (var i = 0; i < all.length; ++i) {
    var load = all[i].widgets("org.lumen.load")
    if (!load.length) continue
    if (all[i].widgets("org.lumen.media").length) { result = "The Shelf already has media controls."; continue }
    var spaces = all[i].widgets("org.lumen.workspaces")
    var media = all[i].addWidget("org.lumen.media")
    if (!media) { result = "Plasma could not load the media widget yet. Log out and back in, then run this again."; continue }
    load[0].remove()
    all[i].addWidget("org.lumen.load")
    if (spaces.length) { spaces[0].remove(); all[i].addWidget("org.lumen.workspaces") }
    result = "Media controls added to the Shelf."
}
print(result)')
echo "${out:-Could not reach Plasma.}" | sed 's/^ *//'
