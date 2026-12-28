// Only ever sets up the panel it creates. Existing panels are left alone.
var panel = new Panel
var used = {}
for (var i = 0; i < panelIds.length; ++i) {
    var other = panelById(panelIds[i])
    if (other && other.id != panel.id && other.screen == panel.screen) used[other.location] = true
}
panel.location = used["bottom"] && !used["top"] ? "top" : "bottom"
panel.height = 38
panel.lengthMode = "fill"
panel.floating = false
panel.opacity = "opaque"

var menu = panel.addWidget("org.kde.plasma.kicker")
menu.currentConfigGroup = ["General"]
var picture = userDataPath("data") + "/lumen/launch.svg"
menu.writeConfig("icon", picture)
menu.writeConfig("customButtonImage", picture)
menu.writeConfig("useCustomButtonImage", true)

var tasks = panel.addWidget("org.kde.plasma.taskmanager")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", "")
tasks.writeConfig("maxTextLines", 1)
tasks.writeConfig("taskMaxWidth", 0)

panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.lumen.clock")
