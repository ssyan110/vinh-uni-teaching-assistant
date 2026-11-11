import AppKit
import WebKit

private let appURL = URL(string: "http://127.0.0.1:4179/dashboard/index.html")!
private let healthURL = URL(string: "http://127.0.0.1:4179/api/health")!

final class AppDelegate: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKUIDelegate, WKDownloadDelegate {
    private var window: NSWindow!
    private var webView: WKWebView!
    private var service: Process?
    private var serviceLog: FileHandle?
    private var startTries = 0
    private var quitting = false
    private var hasLoadedDashboard = false
    private var monitor: Timer?

    func applicationDidFinishLaunching(_ notification: Notification) {
        installMenus()
        let config = WKWebViewConfiguration()
        webView = WKWebView(frame: .zero, configuration: config)
        webView.navigationDelegate = self
        webView.uiDelegate = self
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1260, height: 820), styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered, defer: false)
        window.title = "教材进度"
        window.minSize = NSSize(width: 650, height: 500)
        window.contentView = webView
        window.center()
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
        webView.loadHTMLString("<html lang='zh-CN'><meta charset='utf-8'><body style='font:16px -apple-system;color:#264a46;padding:32px'>正在启动本地教材进度…</body></html>", baseURL: nil)
        checkService { [weak self] active in
            guard let self else { return }
            if active { self.openDashboard() } else { self.startService() }
        }
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
    func applicationWillTerminate(_ notification: Notification) {
        quitting = true
        monitor?.invalidate()
        if let process = service, process.isRunning { process.terminate() }
        try? serviceLog?.close()
    }

    private func installMenus() {
        let bar = NSMenu()
        let appItem = NSMenuItem(); bar.addItem(appItem)
        let appMenu = NSMenu(); appItem.submenu = appMenu
        appMenu.addItem(withTitle: "关于教材进度", action: #selector(NSApplication.orderFrontStandardAboutPanel(_:)), keyEquivalent: "")
        appMenu.addItem(.separator())
        appMenu.addItem(withTitle: "退出教材进度", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        let editItem = NSMenuItem(); bar.addItem(editItem)
        let edit = NSMenu(title: "编辑"); editItem.submenu = edit
        edit.addItem(withTitle: "撤销", action: Selector(("undo:")), keyEquivalent: "z")
        let redo = NSMenuItem(title: "重做", action: Selector(("redo:")), keyEquivalent: "Z"); edit.addItem(redo)
        edit.addItem(.separator())
        edit.addItem(withTitle: "剪切", action: #selector(NSText.cut(_:)), keyEquivalent: "x")
        edit.addItem(withTitle: "复制", action: #selector(NSText.copy(_:)), keyEquivalent: "c")
        edit.addItem(withTitle: "粘贴", action: #selector(NSText.paste(_:)), keyEquivalent: "v")
        edit.addItem(withTitle: "全选", action: #selector(NSText.selectAll(_:)), keyEquivalent: "a")
        let viewItem = NSMenuItem(); bar.addItem(viewItem)
        let view = NSMenu(title: "显示"); viewItem.submenu = view
        let reload = NSMenuItem(title: "刷新页面", action: #selector(reloadPage(_:)), keyEquivalent: "r"); reload.target = self; view.addItem(reload)
        NSApp.mainMenu = bar
    }
    @objc private func reloadPage(_ sender: Any?) {
        checkService { [weak self] active in
            guard let self else { return }
            if active { self.webView.reload() } else { self.startTries = 0; self.hasLoadedDashboard = false; self.monitor?.invalidate(); self.monitor = nil; self.startService() }
        }
    }

    private func checkService(_ completion: @escaping (Bool) -> Void) {
        var request = URLRequest(url: healthURL)
        request.timeoutInterval = 1.5
        URLSession.shared.dataTask(with: request) { data, response, _ in
            let text = data.flatMap { String(data: $0, encoding: .utf8) }
            DispatchQueue.main.async { completion((response as? HTTPURLResponse)?.statusCode == 200 && text == "vinh-material-dashboard-v1") }
        }.resume()
    }
    private func startService() {
        guard let configURL = Bundle.main.url(forResource: "dashboard-root", withExtension: "txt"),
              let dashboardRoot = try? String(contentsOf: configURL, encoding: .utf8).trimmingCharacters(in: .whitespacesAndNewlines),
              !dashboardRoot.isEmpty else { showError("找不到教材进度项目路径。请在项目内重新构建应用。 "); return }
        let adjacentRoot = Bundle.main.bundleURL.deletingLastPathComponent().path
        let roots = [dashboardRoot, adjacentRoot]
        guard let activeRoot = roots.first(where: { FileManager.default.fileExists(atPath: URL(fileURLWithPath: $0, isDirectory: true).appendingPathComponent("server.mjs").path) }) else {
            showError("找不到教材进度服务文件。请确认应用与项目 dashboard 文件夹仍在一起，或将项目放回原位置。 "); return
        }
        let server = URL(fileURLWithPath: activeRoot, isDirectory: true).appendingPathComponent("server.mjs")
        let candidates = ["/usr/local/bin/node", "/opt/homebrew/bin/node", "/usr/bin/node"]
        guard let node = candidates.first(where: { FileManager.default.isExecutableFile(atPath: $0) }) else { showError("找不到 Node.js，无法启动教材进度。请确认本机 Node.js 可用。 "); return }
        let process = Process()
        process.executableURL = URL(fileURLWithPath: node)
        process.arguments = [server.path]
        process.currentDirectoryURL = URL(fileURLWithPath: activeRoot, isDirectory: true)
        let logPath = URL(fileURLWithPath: activeRoot, isDirectory: true).appendingPathComponent("dashboard-server.log").path
        if !FileManager.default.fileExists(atPath: logPath) { FileManager.default.createFile(atPath: logPath, contents: nil) }
        if let handle = FileHandle(forWritingAtPath: logPath) {
            handle.seekToEndOfFile(); serviceLog = handle
            process.standardOutput = handle; process.standardError = handle
        }
        do { try process.run(); service = process; waitForService() }
        catch { showError("无法启动本地服务：\(error.localizedDescription)") }
    }
    private func waitForService() {
        guard !quitting else { return }
        startTries += 1
        checkService { [weak self] active in
            guard let self, !self.quitting else { return }
            if active { self.openDashboard(); return }
            if self.startTries >= 30 || (self.service != nil && !self.service!.isRunning) {
                self.showError("无法连接教材进度服务。端口 4179 可能被其他程序占用，或项目文件不可用。请查看项目 dashboard/dashboard-server.log。")
                return
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) { self.waitForService() }
        }
    }
    private func openDashboard() {
        if !hasLoadedDashboard { webView.load(URLRequest(url: appURL, cachePolicy: .reloadIgnoringLocalCacheData)); hasLoadedDashboard = true }
        if monitor == nil {
            monitor = Timer.scheduledTimer(withTimeInterval: 8, repeats: true) { [weak self] _ in
                guard let self, !self.quitting else { return }
                self.checkService { active in
                    guard !self.quitting, !active, self.monitor != nil else { return }
                    self.monitor?.invalidate(); self.monitor = nil; self.startTries = 0; self.startService()
                }
            }
        }
    }
    private func showError(_ message: String) {
        let alert = NSAlert(); alert.messageText = "教材进度无法启动"; alert.informativeText = message; alert.addButton(withTitle: "好"); alert.runModal()
    }

    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        if #available(macOS 11.3, *), navigationAction.shouldPerformDownload { decisionHandler(.download); return }
        guard let url = navigationAction.request.url else { decisionHandler(.cancel); return }
        if url.scheme == "http", ["127.0.0.1", "localhost"].contains(url.host ?? ""), url.port == 4179 { decisionHandler(.allow); return }
        if ["https", "http"].contains(url.scheme ?? ""), navigationAction.navigationType == .linkActivated {
            NSWorkspace.shared.open(url); decisionHandler(.cancel); return
        }
        if ["about", "blob"].contains(url.scheme ?? "") { decisionHandler(.allow); return }
        decisionHandler(.cancel)
    }
    func webView(_ webView: WKWebView, decidePolicyFor navigationResponse: WKNavigationResponse, decisionHandler: @escaping (WKNavigationResponsePolicy) -> Void) {
        if !navigationResponse.canShowMIMEType {
            if #available(macOS 11.3, *) { decisionHandler(.download) } else { decisionHandler(.cancel) }
            return
        }
        decisionHandler(.allow)
    }
    @available(macOS 11.3, *)
    func webView(_ webView: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) { download.delegate = self }
    @available(macOS 11.3, *)
    func webView(_ webView: WKWebView, navigationResponse: WKNavigationResponse, didBecome download: WKDownload) { download.delegate = self }
    @available(macOS 11.3, *)
    func download(_ download: WKDownload, decideDestinationUsing response: URLResponse, suggestedFilename: String, completionHandler: @escaping (URL?) -> Void) {
        let panel = NSSavePanel(); panel.nameFieldStringValue = suggestedFilename; panel.canCreateDirectories = true
        panel.begin { result in completionHandler(result == .OK ? panel.url : nil) }
    }
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = navigationAction.request.url, ["http", "https"].contains(url.scheme ?? "") {
            if ["127.0.0.1", "localhost"].contains(url.host ?? ""), url.port == 4179 { webView.load(navigationAction.request) }
            else { NSWorkspace.shared.open(url) }
        }
        return nil
    }
    func webView(_ webView: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping ([URL]?) -> Void) {
        let panel = NSOpenPanel(); panel.allowsMultipleSelection = parameters.allowsMultipleSelection; panel.canChooseFiles = true; panel.canChooseDirectories = false
        panel.begin { result in completionHandler(result == .OK ? panel.urls : nil) }
    }
    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let alert = NSAlert(); alert.messageText = message; alert.addButton(withTitle: "好"); alert.beginSheetModal(for: window) { _ in completionHandler() }
    }
    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let alert = NSAlert(); alert.messageText = message; alert.addButton(withTitle: "确定"); alert.addButton(withTitle: "取消")
        alert.beginSheetModal(for: window) { result in completionHandler(result == .alertFirstButtonReturn) }
    }
}

let application = NSApplication.shared
let delegate = AppDelegate()
application.delegate = delegate
application.setActivationPolicy(.regular)
application.run()
