# OpenSlide 本机启动器

双击 `OpenSlide.app`。应用会启动或复用通过功能检查的本机服务，然后在 Google Chrome 中打开工作区。优先使用 5173；若旧服务或其他程序占用该端口，会在 5173–5193 中自动选择可用端口，不会关闭已有程序。可以将此应用拖到 Dock，或者在 Finder 中创建替身。服务只监听本机；重启电脑后再次双击应用即可。请使用图标打开，不要依赖固定端口书签。

The app uses local Node (`/usr/local/bin/node`), Chrome, and the shared OpenSlide workspace. For existing registered HTML decks only, open a deck and choose **Edit slide**: double-click text or drag an element. Changes save to the source HTML, and the editor keeps a backup under `.agent/runs/openslide-editor-history/`. This legacy HTML editor does not satisfy the future in-person requirement for directly editable OpenSlide text and draggable elements; see `docs/open-slide-workspace.md`. Finish editing before presenting. Changes to teaching content or layout still require the applicable review and classroom checks.

The launcher checks the editor, dual-screen, duplicate and edit-boundary services before opening Chrome. It reuses a compatible service from this workspace or selects a free port from 5173–5193 without stopping existing processes. The app is not a backup of the workspace.

源代码为 `OpenSlide.swift`。本机重建：`swiftc OpenSlide.swift -o OpenSlide.app/Contents/MacOS/OpenSlide -framework Cocoa`。启动失败的日志位于系统临时目录的 `vinh-openslide-app.log`。

## 双屏播放

参见 `双屏上课.md`。使用扩展显示和 OpenSlide 的 Presenter 窗口，可将幻灯片与 Mac 操作画面分开。当前需手动移动播放窗口；应用不会自动切换 macOS 显示设置。
