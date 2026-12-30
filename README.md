# Lumen

A soft, bevelled blue-grey desktop for KDE Plasma 6, inspired by late-90s workstations. It covers the whole desktop: window frames, panels, widgets, app styling, icons and wallpaper.

![Lumen on KDE Plasma](docs/desktop.png)

## What's in it

- **The Shelf:** a side panel with app launchers, media controls, a system load graph and workspace buttons
- **Taskbar:** a Launch menu, raised window buttons, and a recessed box around the tray and clock
- **Window frames:** title bars and buttons
- **App theme:** buttons, tabs, scrollbars and menus inside Qt and KDE apps, through Kvantum
- **Icons:** yellow folders, file types and common KDE apps. Anything else comes from Breeze.
- **Colours, Plasma style and wallpaper**

GTK apps, browsers and Electron apps keep their own look inside the window.

## What you need

- KDE Plasma 6. Lumen was built and tested on 6.7, and older versions may not work fully.
- [Kvantum](https://github.com/tsujan/Kvantum) for the app theme. Without it, everything else still works.
- Support for Aurorae window decorations. Some distributions package this separately.

On Arch and EndeavourOS:

```bash
sudo pacman -S --needed kvantum aurorae
```

## Install

**1. Copy the files.** This changes nothing on your desktop yet. Run it from the Lumen folder:

```bash
bash install.sh
```

**2. Add the panels.** Right-click the desktop, open **Add Panel**, and pick **Lumen Shelf** and **Lumen Taskbar**. Your existing panels stay where they are. If the Lumen ones aren't listed yet, wait half a minute and look again.

**3. Switch the look on.** This changes your colours, accent colour, app style, icons and wallpaper, and adds workspaces until you have six:

```bash
bash apply.sh
```

**4. Set the title bars.** In System Settings, open **Window Decorations** and choose **Lumen**.

Then log out and back in, so every app picks up the new look.

## Using the Shelf

- Right-click the app list and choose **Edit Shelf Apps…** to rename apps, change their icons, reorder them, and add headers or lines between them.
- You can also drag an app onto the list to add it, or right-click one to remove it.
- Click the track to bring its player forward, or click the progress bar to skip.
- If your Shelf is from before the media controls existed, run `bash update-shelf.sh` once.

## Going back

`apply.sh` saves the names of your previous themes in `~/.local/share/lumen/before.txt`. It doesn't save your wallpaper.

Remove the Lumen panels, pick your old themes in System Settings, then run:

```bash
bash uninstall.sh
```

## Known limits

- The box around the tray depends on how Plasma arranges its panels internally. If a Plasma update changes that, the clock should go back to a box of its own.
- The tray box needs the Lumen clock directly to the right of the tray, on a horizontal panel.

## Changing it

See [docs/DEVELOPING.md](docs/DEVELOPING.md).

## Credits and licence

Made by [Jesterace](https://github.com/Jesterace), with the code and artwork made using AI (Claude). All the artwork is original to this project.

Lumen is free software under the [GNU GPL, version 3](LICENSE) or later.
