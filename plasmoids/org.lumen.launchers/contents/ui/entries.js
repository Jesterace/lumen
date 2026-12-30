.pragma library
// One item per line on the Shelf:
//   { type: "app", url, name, icon }   name and icon are only set when changed by the user
//   { type: "header", name }           a titled bar, or a plain line when name is empty

function read(json, title, launchers) {
    if (json) {
        try {
            const list = JSON.parse(json)
            if (Array.isArray(list)) return list.filter(e => e && (e.type === "header" || (e.type === "app" && e.url))).map(clean)
        } catch (e) { console.warn("Lumen Launchers: could not read the saved list, using the original one") }
    }
    const list = title ? [{ type: "header", name: title }] : []
    for (const url of launchers || []) list.push({ type: "app", url: String(url).split("\n").pop() })
    return list.map(clean)
}

function clean(e) {
    return { type: e.type, url: String(e.url || ""), name: String(e.name || ""), icon: String(e.icon || "") }
}

function write(list) {
    return JSON.stringify(list.map(e => {
        const out = { type: e.type }
        for (const key of ["url", "name", "icon"]) if (e[key]) out[key] = e[key]
        return out
    }))
}

function urls(list) {
    return list.filter(e => e.type === "app").map(e => e.url).filter((u, i, all) => all.indexOf(u) === i)
}
