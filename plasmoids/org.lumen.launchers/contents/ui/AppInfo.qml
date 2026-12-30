import QtQuick
import org.kde.taskmanager as TaskManager

// Looks up one app's real name and icon, and starts it. Each app gets its own, because
// Plasma replaces addresses such as preferred://browser with the actual app's.
TaskManager.TasksModel {
    id: tasks
    property string url
    property int revision: 0   // goes up whenever the app's details may have changed
    readonly property string name: (revision, info(TaskManager.AbstractTasksModel.AppName) || "")
    readonly property bool found: name.length > 0 && !name.endsWith(".desktop")   // Plasma only knows the file name of apps that are gone
    readonly property var icon: (revision, info(Qt.DecorationRole))

    launcherList: url ? [url] : []
    hideActivatedLaunchers: false
    separateLaunchers: true
    sortMode: TaskManager.TasksModel.SortManual
    groupMode: TaskManager.TasksModel.GroupDisabled

    onRowsInserted: revision++
    onRowsRemoved: revision++
    onRowsMoved: revision++
    onModelReset: revision++
    onLayoutChanged: revision++
    onDataChanged: from => { if (tasks.data(from, TaskManager.AbstractTasksModel.IsLauncher)) revision++ }

    function launcher() {
        for (let i = 0; i < count; ++i) {
            const at = makeModelIndex(i)
            if (data(at, TaskManager.AbstractTasksModel.IsLauncher) === true) return at
        }
        return null
    }
    function info(role) {
        const at = launcher()
        return at ? data(at, role) : undefined
    }
    function start() {
        const at = launcher()
        if (at) requestNewInstance(at)
    }
}
