// Only ever sets up the panel it creates. Existing panels are left alone.
var panel = new Panel
var used = {}
for (var i = 0; i < panelIds.length; ++i) {
    var other = panelById(panelIds[i])
    if (other && other.id != panel.id && other.screen == panel.screen) used[other.location] = true
}
panel.location = used["right"] && !used["left"] ? "left" : "right"
panel.height = 176
panel.lengthMode = "fill"
panel.floating = false
panel.opacity = "opaque"

panel.addWidget("org.lumen.launchers")
panel.addWidget("org.kde.plasma.panelspacer")
panel.addWidget("org.lumen.media")
panel.addWidget("org.lumen.load")
panel.addWidget("org.lumen.workspaces")
