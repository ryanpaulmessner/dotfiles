# dot-vi4.2: View surfaces

Versions read: herdr-app 0.1.21, Omarchy 4.0.0.alpha, quickshell 0.3.2, qt6-declarative 6.12.1. Claims are marked **[V]** (read in a primary source on this machine) or **[I]** (inferred, not exercised).

## (a) Herdr app mod

Sources: `/home/rpmessner/.config/herdr-app/AGENTS.md` (read in full), `/home/rpmessner/.config/herdr-app/herdr.d.ts`, `/home/rpmessner/.config/herdr-app/gpui-kit.d.ts` (searched), `/home/rpmessner/.config/herdr-app/mods/`, `herdr-app --help`, `--skill`, `commands`, `status`.

**What it is.** A folder `~/.config/herdr-app/mods/<name>/` with `main.js` (a class extending `View`) and `mod.json`. The JavaScript describes native GPUI elements. There is no DOM, HTML, CSS, web view, Node API or `setTimeout` [V, AGENTS.md:39-51].

**Drawing a graph**
- **Paths exist.** `PathBuilder.fill()` and `PathBuilder.stroke(width)` offer `move_to`, `line_to`, `curve_to` (quadratic), `cubic_bezier_to`, `arc_to`, `add_polygon`, `close` and `dash_array`. Coordinates are px or a percentage of the painted bounds. `window.paint_path(path, Background | Color)` returns an element and is legal in `render` [V, gpui-kit.d.ts:20423-20438, 20521-20530, 22135].
- **Fills are limited to five kinds:** solid, two-stop linear gradient, slash pattern, checkerboard, opacity [V, gpui-kit.d.ts:20445-20451].
- **Absolute positioning exists:** `.absolute()`, `.left()`, `.top()`, `.right()`, `.bottom()`, `inset` [V, gpui-kit.d.ts:1386-1494].
- **Shipped use is narrow.** Only filled rectangles for gradients (`mods/win98/kit.js:190-199`, `mods/sheet-tabs/main.js:331-333`) and absolutely placed cards with dragging in solitaire (`mods/win98/sol.js:200-224`). No shipped mod calls `PathBuilder.stroke`, `cubic_bezier_to`, `.transition` or `.spring` [V, grep of mods]. Stroked bezier edges are therefore declared but unproven here [I].
- **No canvas, no inline SVG.** `svg(path)` and `image(path)` load files from the app home. `image` accepts SVG and PNG, and saving an asset under `mods/` refreshes the mods showing it [V, gpui-kit.d.ts:20322-20338; AGENTS.md:1157-1160]. A generated SVG file is a possible fallback for a static picture [I].
- **No element transforms.** I found no `scale`, `rotate` or `transform` builder; only `svg(...).spin()` [V, grep]. Zoom means recomputing every coordinate and text size in JS [I]. Arrowheads are filled polygons you compute. Rotated edge labels are not possible [I].
- **Layout is yours.** Flex or absolute; no graph layout helper. Either the mod or the CLI must compute node positions [I].

**Animation**
- Native `.transition(prop, ms | policy)` and `.spring(prop)` work only on `opacity`, `width`, `height`, `left`, `top`. `.loop`, `.frames` and `.spin` also exist [V, gpui-kit.d.ts:1247-1266, 22167-22189].
- Nodes can glide natively; paths cannot. The manual says every mod redraw redraws the whole window and forbids timer-driven animation [V, AGENTS.md:1298-1311]. Edges that follow a moving node would be costly or would jump [I].

**Scroll, pan, zoom**
- `overflow_scroll()` and `overflow_*_scrollbar()` with `ScrollHandle` (`offset`, `content_size`, `viewport_size`, `scroll_to_item`) [V, AGENTS.md:1324-1337].
- `on_scroll_wheel` is documented for "a zoom, a value, a custom viewport"; `on_pinch` reports a scale delta [V, gpui-kit.d.ts:525-547, 821-834].
- `on_window_mouse_move` and `on_window_mouse_up` support drags that leave the element [V, AGENTS.md:1357-1365].

**Long lists.** `list`, `uniform_list`, `v_virtual_list`, `h_virtual_list`; the shipped Changes mod uses `v_virtual_list` [V, gpui-kit.d.ts:20392-20421; mods/changes/main.js:327]. They need a definite height from their container [V, AGENTS.md:1338-1343].

**Keyboard and focus**
- `cx.focus_handle()`, `.track_focus(h).on_key_down(...)` with `keystroke` strings [V, AGENTS.md:1322-1323; gpui-kit.d.ts:462-473].
- `"focusable": true` in `mod.json` lets `pane.go` move onto the mod [V, AGENTS.md:1128-1132].
- `keys.json` has a `mod:<name>` section, and `<mod>.<command>` reaches `nextCommand()` [V, AGENTS.md:727-732].
- `"palette"` entries add commands to the command palette [V, AGENTS.md:1134-1141].

**Running programs and watching**
- `exec(cmd, args, {cwd, on, timeout})` returns `{code, stdout, stderr}`, with 8 MiB output, a 30 s default timeout and the user's real environment [V, herdr.d.ts:10-14].
- `watchFolder(dir)` resolves with changed paths. On Linux it skips git-ignored directories, rejects trees above 4096 directories, and allows 64 pending folders [V, herdr.d.ts:544-558]. A `tickets/` folder fits easily [I].
- `cx.timer.every(ms)` for polling; timers keep running while hidden [V, AGENTS.md:1151-1154]. `readTextFile` reads up to 1 MiB [V, herdr.d.ts:27-29].

**Acting on Herdr**
- `run(name, args)` runs any app command: `tab.new {name, folder, argv, task, focus:false}` starts an agent with a first message; `space.new`, `space.select`, `tab.select`, `pane.focus {terminal}`, `agent.focus`, `terminal.peek`, `pane.split {mod, props}` [V, AGENTS.md:776-890].
- `hc(args)` runs herdr-core [V, herdr.d.ts:16-17].
- Live data re-renders the mod without polling: `spaces()` (folder, branch, status), `agents()` (status, since), `terminals()` (with labels), `focused()` [V, herdr.d.ts:159-302]. A ticket label on a terminal could colour a node by its agent's status [I].

**Notifications.** `notify({title, body, level, timeout, icon, action})`, where a click runs a command; `playSound` [V, herdr.d.ts:484-493, 51-53]. These are in-app toasts, not desktop notifications, unless the toast mod hands them to `notify-send` [V, AGENTS.md:343-349].

**Size and placement** — all inside the Herdr window [V, AGENTS.md:39-41]:

| Placement | Detail | Source |
|---|---|---|
| Layout block | Sidebar or bar; `size` in px or weight, `min`/`max`, resizable; sidebars under 160 px draw a rail | AGENTS.md:261-275, 653 |
| Floating block | Sizes to content, docks to an edge, optional `peek` drawer | AGENTS.md:607-631 |
| Pane beside terminals | `pane.split {mod, props}`; splits, zooms, saved with its tab | AGENTS.md:135-140 |
| Whole tab | `tab.new {mod, props}` | AGENTS.md:790-792 |
| Overlay | `dialog`, `popup` or `window`; width and height in px or a share of the window; a window can be keyed and kept across restarts | herdr.d.ts:445-478 |

- Shipped layouts are read-only and replaced on every start; structural changes need `layout.clone` [V, AGENTS.md:222-252]. A sidebar block therefore means a personal layout. Pane, tab, float-by-overlay and dialog need none [I].
- Whether a new mod's `mod.json` `place` docks into the shipped `main` layout is unclear from the docs.

**Install, theme, reload, check**
- **Install:** drop the folder in; no build [V, AGENTS.md:1118-1126].
- **Hot reload:** every save reloads all copies; a broken save keeps the old version and reports in `herdr-app status` [V, AGENTS.md:1143-1150].
- **Check:** `herdr-app check <folder>` loads the mod and validates the initial description, eager elements, virtual lists and motion. It does not lay out the mod or run deferred rows or later async states. `init()` runs for real, so `exec` executes; guard with `checking()` [V, AGENTS.md:58-62, 1215-1229].
- **Screenshot:** `herdr-app shot` captures the window [V, AGENTS.md:67-76].
- **Theme:** `theme()` returns named colours including `working`, `blocked`, `done`, `idle`, `accent` and `ansi0..15` [V, herdr.d.ts:370-375].
- **Omarchy theme:** Omarchy renders `~/.local/state/omarchy/current/theme/herdr-app.json`, and `omarchy-theme-set` (line 573) calls `omarchy-theme-set-herdr-app`, which publishes `themes/omarchy.json` [V]. On this machine `themes/` holds only `atom-one-dark.json` and `win98.json`, and `settings.json` names no theme. Herdr is not following the Omarchy theme now [V]; `omarchy-theme-set-herdr-app --activate` looks like the switch [I].

**Hard or impossible**
- HTML, CSS, canvas, web view.
- Transforms: zoom by scale, rotated text.
- Natively animated edges.
- Drawing outside the block except through overlays.
- Anything visible when the Herdr window is closed.
- Importing a graph layout library is unverified. The built-in module list is small: buffer, path, url, crypto, zlib, os, fs/promises, net, websocket [V, gpui-kit.d.ts:22228-22321].

## (b) Omarchy shell plugin (Quickshell/QML)

Sources: `/usr/share/omarchy/default/agents/skills/omarchy-make-plugin/SKILL.md` (the skill has no references folder), `/usr/share/omarchy/shell/plugins/README.md`, `/usr/share/omarchy/shell/Ui/{KeyboardPanel,PopupCard,OverlayWindow,PluginBarApi}.qml`, `/usr/share/omarchy/shell/services/PluginRegistry.qml`, `/usr/share/omarchy/shell/shell.qml`, `/usr/share/omarchy/bin/omarchy-agent-look-plugin`, and installed plugins in `~/.config/omarchy/plugins/`. The shell README links `docs/omarchy-shell.md` and `manual/32-shell-plugins.md`, but neither is installed, so manifest details beyond the skill come from source.

**What it is.** A folder of QML under `~/.config/omarchy/plugins/<username>.<name>/` with `manifest.json`, running inside the single long-lived `omarchy-shell` process [V, SKILL.md:9].

**Kinds.** `bar-widget`, `panel`, `overlay`, `menu`, `service`, `bar` [V, shell.qml:433; plugins/README.md table]. The skill documents only the bar widget, `PopupCard` and `KeyboardPanel`, and points to `shell/plugins/panels/clock/` for hotkey panels, settings and IPC [V, SKILL.md:115].

**Drawing a graph**
- Full Qt Quick: `Canvas` with a 2D context, `QtQuick.Shapes`, absolute `x`/`y`, `scale` and `rotation` on any item, `Repeater`.
- Used in first-party plugins: `panels/elsewhen/Globe.qml` (Canvas), `panels/fingerprint/EnrollView.qml`, `Ui/BorderOverlay.qml` [V, grep].
- **Direct precedent on this machine:** `~/.config/omarchy/plugins/omarchy-menu-omni/KonstruktView.qml` draws shapes with `Shape`/`ShapePath` (CurveRenderer) and connectors bound to animated positions, so lines follow moving nodes (lines 478-640) [V].
- `/usr/lib/qt6/qml/QtQuick/Shapes`, `Effects` and `VectorImage` are installed; `qt6-graphs` and `qt6-charts` are not [V].

**Animation.** `Behavior`, `NumberAnimation` and easing on any property. House rules: `Style.duration(ms)`, under 300 ms, no ease-in, no bounce [V, SKILL.md:145-171].

**Scroll, pan, zoom, lists.** `Flickable`, `ListView` and `GridView` are used across first-party plugins (clock, emojis, clipboard, dock) [V, grep]. `PinchHandler` and `WheelHandler` are standard Qt Quick; I did not confirm a use in the shell [I].

**Keyboard and focus.** `KeyboardPanel` is a layer-shell `PanelWindow` that primes exclusive keyboard focus and then goes on-demand, with a `focusTarget` and `PanelKeyCatcher` [V, KeyboardPanel.qml:7-21, 94-100]. Overlays take `WlrKeyboardFocus.Exclusive` on `WlrLayer.Overlay` [V, OverlayWindow.qml:14-17].

**Programs and watching**
- `Quickshell.Io` `Process` with `StdioCollector` or `SplitParser`, `Quickshell.execDetached`, `root.bar.run("…")` [V, plugins/agents/Main.qml:25-30, Panel.qml:2056-2089; SKILL.md:60].
- `FileView { watchChanges: true }` and `Commons/WatchedFile.qml` [V, plugins/agents/Agent.qml:20-23]. `Timer` for polling; an idle widget should start none [V, SKILL.md:59].

**Herdr.** No API. A plugin would run `herdr-app do …` or `hc …` as a process [I]. `herdr-app do` talks to the running window [V, herdr-app --skill].

**Notifications.** `omarchy-notification-send` gives real desktop notifications with `--action <label> <program>` buttons [V, its usage; SKILL.md:60].

**Size and placement**

| Surface | Size | Source |
|---|---|---|
| Bar widget | Bar thickness; a glyph or short text | SKILL.md:29 |
| `PopupCard` | Default 280×200 units, fitted to the screen minus bar and margins; closes on outside click | PopupCard.qml:14-56 |
| `KeyboardPanel` | A card anchored to its bar icon; clock uses 560 wide; closes on outside click | KeyboardPanel.qml:33-37; clock/Panel.qml:254 |
| Overlay | Full-screen layer surface on the focused output; modal | OverlayWindow.qml:8-17 |

- There is no persistent tiled window. Every large surface is transient and takes the keyboard [I from the above].
- Summon with `omarchy-shell shell summon|toggle <id> '<json>'` [V, omarchy-shell --help; shell.qml:1278-1348]. Binding that to a Hyprland key is [I].

**Install, theme, reload, check**
- **Install:** `omarchy plugin validate <dir>`, `omarchy bar put <id> --section right`, `omarchy plugin enable <id>` [V, SKILL.md:119-124; omarchy plugin --help]. Non-bar kinds are enabled through `plugins[]` in `shell.json` [V, PluginRegistry.qml:139-143].
- **Hot reload:** saving any file under the plugin folder reloads it; `omarchy-shell shell reloadPlugins` forces it [V, SKILL.md:9].
- **Theme:** native and live through `Commons.Color.*` and `Style.*`. Translations are expected [V, SKILL.md:29, 99, 173-202].
- **Check:** `omarchy agent look plugin <dir> [--set prop=value]` renders the bar widget only. It requires `entryPoints.barWidget`, and its header says offscreen rendering cannot load widgets with a popup panel [V, omarchy-agent-look-plugin:8-15, 50-54]. Panels and overlays can only be checked live.

**Hard or risky**
- It is unsandboxed and shares a process with the bar, notifications, lock screen and polkit agent [V, SKILL.md:128; plugins/README.md]. A heavy or buggy graph view affects the whole desktop shell [I].
- All external text must be `Text.PlainText` [V, SKILL.md:130-138].
- It has no knowledge of which repo or Herdr space is in focus [I].
- A stay-open graph beside your terminals is against the grain.

## (c) Omarchy desktop app (C++/Qt Quick)

Sources: `/usr/share/omarchy/default/agents/skills/omarchy-make-app/{SKILL.md, patterns.md, templates.md, scaffold}`.

**What it is.** A CMake project scaffolded with `scaffold <name> "<Display Name>"` into `~/Work/<name>`: a C++ `QObject` backend, `Main.qml` with an `ApplicationWindow`, Material style, a single binary [V, SKILL.md:23-56].

**Drawing a graph.** Everything in (b), plus C++ painting. The skill names `QQuickPaintedItem` for text measured and painted by one C++ function [V, SKILL.md:120]. Scale transforms make zoom trivial [I].

**Animation, scroll, lists.** Standard Qt Quick. `patterns.md` shows a two-pane window with a `ListView` [V, patterns.md:27-30, 80-94]. Trap: a `MouseArea` in a `Flickable` needs `preventStealing: true` for drags [V, SKILL.md:103].

**Keyboard.** Every binding is a `Shortcut`. Conventions: `?` for help, `Q` to quit, Space for the main action [V, SKILL.md:53, 67].

**Programs and watching.** Asynchronous `QProcess`, never `waitForFinished` on the GUI thread; `QFileSystemWatcher` as in the template `Theme`. The house rule is "react to events, never poll" [V, SKILL.md:62, 69; templates.md:226-230, 340-341].

**Herdr and notifications.** Not covered by the skill. `QProcess` running `herdr-app do …` or `omarchy-notification-send` would work [I].

**Size and placement.** A normal Wayland toplevel that Hyprland tiles or floats. The pattern window asks for 960×680 with a 640×460 minimum [V, patterns.md:27-30]. It gets an app-launcher entry through its `.desktop` file [V, SKILL.md:96]. It is a separate window from Herdr [I].

**Install, theme, reload, check**
- **Install:** `cmake --install build --prefix ~/.local`. Packaging in `omacom/omarchy-pkgs` is only needed for distribution [V, SKILL.md:96, 125].
- **Theme:** the template `Theme` reads the whole palette from `~/.local/state/omarchy/current/theme/colors.toml` live, covering light and dark and Hyprland rounding [V, SKILL.md:61, 64].
- **Reload:** none. `bin/build` after each change [V, SKILL.md:92].
- **Check:** `bin/test` offscreen, `qmllint`, and `omarchy agent look app [--keys …] [--theme …] [--language …] [--size WxH] -- ./build/<name>` [V, SKILL.md:77-94; omarchy agent --help].

**Hard or costly**
- Highest fixed cost: C++, CMake, a tests-first loop, catalog tests for translations, CI.
- The "one window, one job" shape.
- No live knowledge of Herdr state except by polling `herdr-app ls` or `hc ls --json` [I].

## Comparison

| Capability | Herdr mod | Omarchy shell plugin | Omarchy app |
|---|---|---|---|
| Lines and beziers | Declared; stroke and cubic unused by shipped mods | Yes (Canvas, Shapes); precedent installed | Yes, plus C++ painting |
| Absolute positioning | Yes | Yes | Yes |
| Scale or rotate | No | Yes | Yes |
| Animated nodes | left/top/opacity/size only | Any property | Any property |
| Animated edges | Not natively | Yes, bound to positions | Yes |
| Pan and zoom | Scroll areas, wheel and pinch events; zoom hand-computed | Flickable plus scale | Flickable plus scale |
| Virtual lists | Yes | ListView | ListView |
| Keyboard and focus | Yes; pane navigation, keys.json, palette | Yes, while panel or overlay is open | Yes |
| Run CLI, read JSON | `exec` | `Process` | `QProcess` |
| Watch files | `watchFolder`, timers | `FileView`, timers | `QFileSystemWatcher` |
| Drive Herdr | Native `run()`, live agent data | Shell out to `herdr-app do` [I] | Shell out [I] |
| Notifications | In-app toast with action | Desktop notification with actions | Shell out or D-Bus [I] |
| Placement | Block, float, pane, tab, overlay; inside Herdr only | Bar, popup, transient panel, full-screen modal overlay | Normal tiled window |
| Install | Drop a folder | Folder plus validate and enable | CMake build and install |
| Theme | `theme()`; Omarchy sync exists but is not active here | Native, live | Template reads palette live |
| Hot reload | Yes | Yes | No |
| Check tool | `herdr-app check` (no layout), `herdr-app shot` | `omarchy agent look plugin` (bar widget only) | `omarchy agent look app`, `bin/test` |
| Main risk | Unproven strokes, no transforms, whole-window redraws | Shares the shell process; transient surfaces | Cost; outside Herdr |

## Recommendation

1. **Glanceable progress indicator: Herdr mod.** Use a floating block or a sidebar block in a personal layout. Progress is per repo, and only Herdr knows the focused space's folder. The elements needed are bars and counts, which are certain. Add an Omarchy bar widget with a `PopupCard` later only if the cross-repo rollup (still open in dot-vi4) is wanted; it is the one surface visible outside Herdr.

2. **Full interactive dependency graph: Herdr mod as a tab or pane, gated on a prototype.** It is the only surface where a node can start or focus an agent natively and show live agent status. The prototype must prove three things:
   - stroked cubic edges render well at about 50 nodes;
   - wheel and pinch zoom by recomputed geometry stays smooth, given whole-window redraws;
   - `herdr-app check` and `herdr-app shot` are enough to verify it.

   If it fails, build the graph as an Omarchy app. Do not use a shell overlay: it is modal, cannot be checked offscreen, and puts graph rendering in the process that runs the bar and lock screen. Having the CLI emit node ranks or coordinates would keep either view thin.

3. **Ready-frontier list you act from: Herdr mod.** It needs a virtual list, keyboard focus, `exec` for the CLI, `watchFolder` on `tickets/`, and `run("tab.new", {argv, task, focus})` to start work. All are documented and used by shipped mods (Changes, Files, picker, worktree).

**Open questions**
- Does a new mod's `mod.json` `place` dock into the shipped `main` layout, or is a cloned layout needed for a sidebar block?
- Can mods import a third-party layout library?
- Does `omarchy-theme-set-herdr-app --activate` make Herdr follow the Omarchy theme on this machine?
