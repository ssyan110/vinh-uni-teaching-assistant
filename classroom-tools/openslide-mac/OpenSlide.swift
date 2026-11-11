import Cocoa

final class AppDelegate: NSObject, NSApplicationDelegate {
    let project = "/Users/ssyan110/Development/vinh-uni-teaching-assistant/lessons/boya-elementary-i/lesson-04-05-06/10-design/open-slide-draft/w02-lessons-04-06"
    var port = ProcessInfo.processInfo.environment["OPENSLIDE_TEST_PORT"] ?? "5173"
    var address: URL { URL(string: "http://127.0.0.1:\(port)/")! }
    var server: Process?
    var logHandle: FileHandle?

    func run(_ path: String, _ args: [String]) -> String {
        let p = Process(); p.executableURL = URL(fileURLWithPath: path); p.arguments = args
        let pipe = Pipe(); p.standardOutput = pipe; p.standardError = FileHandle.nullDevice
        do { try p.run(); let data = pipe.fileHandleForReading.readDataToEndOfFile(); p.waitUntilExit(); return String(data: data, encoding: .utf8) ?? "" } catch { return "" }
    }
    func fail(_ message: String) {
        let alert = NSAlert(); alert.messageText = "无法启动 OpenSlide"; alert.informativeText = message; alert.runModal()
        NSApp.terminate(nil)
    }
    func hasRequiredServices() -> Bool {
        let editor = run("/usr/bin/curl", ["-fsS", "--max-time", "1", "http://127.0.0.1:\(port)/__vinh_html/health"])
        let dual = run("/usr/bin/curl", ["-fsS", "--max-time", "1", "http://127.0.0.1:\(port)/__openslide_dual_health"])
        let duplicate = run("/usr/bin/curl", ["-fsS", "--max-time", "1", "http://127.0.0.1:\(port)/__independent_duplicate_health"])
        let boundary = run("/usr/bin/curl", ["-fsS", "--max-time", "1", "http://127.0.0.1:\(port)/__openslide_edit_boundary_health"])
        return editor.contains("vinh-html-editor-v1") && dual.trimmingCharacters(in: .whitespacesAndNewlines) == "vinh-openslide-dual-v2" && duplicate.trimmingCharacters(in: .whitespacesAndNewlines) == "vinh-independent-duplicate-v1" && boundary.trimmingCharacters(in: .whitespacesAndNewlines) == "vinh-edit-boundary-config-v1"
    }
    func applicationDidFinishLaunching(_ notification: Notification) {
        let binary = project + "/dual-server.mjs"
        guard FileManager.default.fileExists(atPath: binary), FileManager.default.fileExists(atPath: project + "/slides/.folders.json") else {
            fail("找不到课件工作区或 OpenSlide 依赖。请检查项目文件是否仍在原位置。") ; return
        }
        // Never stop an existing service: it may have an active editing session.
        // Prefer an already running complete workspace, then an available port.
        let testPort = ProcessInfo.processInfo.environment["OPENSLIDE_TEST_PORT"]
        let candidates = testPort.map { [$0] } ?? (5173...5193).map(String.init)
        var freePort: String?
        var foundService = false
        for candidate in candidates {
            port = candidate
            let pids = run("/usr/sbin/lsof", ["-nP", "-t", "-iTCP:\(port)", "-sTCP:LISTEN"]).split(whereSeparator: \.isNewline)
            if pids.isEmpty { if freePort == nil { freePort = candidate }; continue }
            let sameWorkspace = pids.allSatisfy { pid in
                let cwd = run("/usr/sbin/lsof", ["-a", "-p", String(pid), "-d", "cwd", "-Fn"]).split(whereSeparator: \.isNewline).first(where: { $0.hasPrefix("n/") }).map { String($0.dropFirst()) }
                return cwd == project
            }
            if sameWorkspace && hasRequiredServices() { foundService = true; break }
        }
        if !foundService {
            guard let available = freePort else { fail("找不到可用的本机端口（5173–5193）。请关闭不需要的本地服务后重试。") ; return }
            port = available
            let p = Process(); p.executableURL = URL(fileURLWithPath: "/usr/local/bin/node")
            p.arguments = [binary]
            var environment = ProcessInfo.processInfo.environment
            environment["OPENSLIDE_PORT"] = port
            p.environment = environment
            p.currentDirectoryURL = URL(fileURLWithPath: project, isDirectory: true)
            let log = URL(fileURLWithPath: NSTemporaryDirectory()).appendingPathComponent("vinh-openslide-app.log")
            FileManager.default.createFile(atPath: log.path, contents: nil)
            logHandle = try? FileHandle(forWritingTo: log); p.standardOutput = logHandle; p.standardError = logHandle
            do { try p.run(); server = p } catch { fail("无法启动本地服务：\(error.localizedDescription)"); return }
        }
        waitForServer(0)
    }
    func waitForServer(_ attempt: Int) {
        var request = URLRequest(url: address); request.timeoutInterval = 1
        URLSession.shared.dataTask(with: request) { _, response, _ in
            DispatchQueue.main.async {
                if let http = response as? HTTPURLResponse, http.statusCode == 200 {
                    guard self.hasRequiredServices() else { self.fail("本地服务缺少编辑或双屏功能，请查看启动日志。") ; return }
                    guard let chrome = NSWorkspace.shared.urlForApplication(withBundleIdentifier: "com.google.Chrome") else { self.fail("找不到 Google Chrome。请安装或恢复 Chrome 后重试。"); return }
                    NSWorkspace.shared.open([self.address], withApplicationAt: chrome, configuration: NSWorkspace.OpenConfiguration()) { _, error in
                        DispatchQueue.main.async { if let error = error { self.fail("无法打开 Chrome：\(error.localizedDescription)") } else { NSApp.terminate(nil) } }
                    }
                    return
                }
                if attempt >= 30 || (self.server != nil && self.server?.isRunning == false) { self.fail("本地服务未能启动。日志位于 \(NSTemporaryDirectory())vinh-openslide-app.log") ; return }
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { self.waitForServer(attempt + 1) }
            }
        }.resume()
    }
}
let app = NSApplication.shared
let delegate = AppDelegate(); app.delegate = delegate; app.setActivationPolicy(.accessory); app.run()
