import SwiftUI
import WebKit
import UserNotifications

/// Показва таблото (Web/index.html от приложението) и му дава достъп до:
/// - "net": HTTP заявки към Umbrel през приложението (без ограниченията на браузъра)
/// - "finance": експорт през менюто за споделяне и известия за данъчния срок
struct FinanceWebView: UIViewRepresentable {
    func makeCoordinator() -> Coordinator { Coordinator() }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()
        let ucc = config.userContentController
        ucc.add(context.coordinator, name: "finance")
        ucc.addScriptMessageHandler(NetBridge(), contentWorld: .page, name: "net")
        ucc.addUserScript(WKUserScript(source: "window.FINANCE_APP = true;",
                                       injectionTime: .atDocumentStart, forMainFrameOnly: true))

        let webView = WKWebView(frame: .zero, configuration: config)
        // Прозрачен: отзад е цветът на темата (SwiftUI)
        webView.isOpaque = false
        webView.backgroundColor = .clear
        webView.scrollView.backgroundColor = .clear
        webView.allowsBackForwardNavigationGestures = false
        webView.uiDelegate = context.coordinator
        webView.navigationDelegate = context.coordinator
        context.coordinator.webView = webView
        AppModel.shared.webView = webView

        context.coordinator.loadPage()
        return webView
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}

    @MainActor
    final class Coordinator: NSObject, WKScriptMessageHandler, WKUIDelegate, WKNavigationDelegate {
        weak var webView: WKWebView?
        /// Страницата от Umbrel ли е заредена (а не вградената)
        private var fromRemote = false
        private var pageReady = false
        private var watchdog: Task<Void, Never>?

        /// Зарежда по-новото табло (Umbrel или вграденото). Ако страницата от Umbrel
        /// не каже „готово“ до 12 сек, се връщаме към вграденото.
        func loadPage(forceBundled: Bool = false) {
            guard let webView else { return }
            if forceBundled { WebSource.drop() }
            guard let page = WebSource.page() else { return }
            let file = page.0, dir = page.1, remote = page.2
            fromRemote = remote
            pageReady = false
            webView.loadFileURL(file, allowingReadAccessTo: dir)
            watchdog?.cancel()
            guard remote else { return }
            watchdog = Task { @MainActor [weak self] in
                try? await Task.sleep(nanoseconds: 12_000_000_000)
                guard let self, !Task.isCancelled, !self.pageReady, self.fromRemote else { return }
                self.loadPage(forceBundled: true)
            }
        }

        // MARK: Съобщения от страницата

        func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
            guard let body = message.body as? [String: Any], let type = body["type"] as? String else { return }
            switch type {
            case "export":
                guard let name = body["name"] as? String, let json = body["json"] as? String else { return }
                share(name: name, text: json)
            case "notify":
                TaxNotifications.schedule(body["items"] as? [[String: Any]] ?? [], group: (body["group"] as? String) ?? "tax")
            case "shareText":
                if let text = body["text"] as? String { shareText(text) }
            case "open":
                // напр. shortcuts://… за „Включи Tailscale“
                if let s = body["url"] as? String, let url = URL(string: s) { UIApplication.shared.open(url) }
            case "widget":
                if let data = body["data"] as? [String: Any] { WidgetSync.update(data) }
            case "theme":
                AppModel.shared.applyTheme(body)
            case "ready":
                pageReady = true
                watchdog?.cancel()
                // Страницата от Umbrel не вижда данните на вградената → изключваме Umbrel-режима
                if fromRemote, (body["storageEmpty"] as? Bool) == true {
                    WebSource.drop(disable: true)
                    loadPage()
                }
            case "servers":
                WebSource.setServers(body["list"] as? [String] ?? [])
                Task { @MainActor [weak self] in
                    if await WebSource.refresh() {
                        self?.webView?.evaluateJavaScript("window.appUpdateReady && appUpdateReady()", completionHandler: nil)
                    }
                }
            case "reloadPage":
                loadPage()
            case "checkUpdate":
                Task { @MainActor [weak self] in
                    let fresh = await WebSource.refresh(force: true)
                    let why = WebSource.lastStatus.replacingOccurrences(of: "\\", with: "").replacingOccurrences(of: "'", with: "’")
                    self?.webView?.evaluateJavaScript(fresh ? "window.appUpdateReady && appUpdateReady(true)" : "window.appNoUpdate && appNoUpdate('\(why)')", completionHandler: nil)
                }
            case "lang":
                AppModel.shared.setLang(body["value"] as? String)
            case "readonly":
                AppModel.shared.readonly = (body["value"] as? Bool) ?? false
            case "tabs":
                AppModel.shared.setSlots(body["slots"] as? [String])
            case "tab":
                AppModel.shared.tabFromPage(body["tab"] as? String)
            case "icon":
                AppModel.shared.setIcon(body["name"] as? String)
            default:
                break
            }
        }

        private func shareText(_ text: String) {
            let sheet = UIActivityViewController(activityItems: [text], applicationActivities: nil)
            if let pop = sheet.popoverPresentationController, let v = webView {
                pop.sourceView = v
                pop.sourceRect = CGRect(x: v.bounds.midX, y: 80, width: 1, height: 1)
            }
            Self.present(sheet)
        }

        private func share(name: String, text: String) {
            let url = FileManager.default.temporaryDirectory.appendingPathComponent(name)
            do { try text.write(to: url, atomically: true, encoding: .utf8) } catch { return }
            let sheet = UIActivityViewController(activityItems: [url], applicationActivities: nil)
            if let pop = sheet.popoverPresentationController, let v = webView {
                pop.sourceView = v
                pop.sourceRect = CGRect(x: v.bounds.midX, y: 80, width: 1, height: 1)
            }
            Self.present(sheet)
        }

        // MARK: alert / confirm / prompt (без тях confirm() винаги връща „не“)

        func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                     initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
            let alert = UIAlertController(title: nil, message: message, preferredStyle: .alert)
            alert.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler() })
            if !Self.present(alert) { completionHandler() }
        }

        func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                     initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
            let alert = UIAlertController(title: nil, message: message, preferredStyle: .alert)
            alert.addAction(UIAlertAction(title: L10n.t("Отказ"), style: .cancel) { _ in completionHandler(false) })
            alert.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(true) })
            if !Self.present(alert) { completionHandler(false) }
        }

        func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?,
                     initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) {
            let alert = UIAlertController(title: nil, message: prompt, preferredStyle: .alert)
            alert.addTextField { field in
                field.text = defaultText
                field.keyboardType = .URL
                field.autocapitalizationType = .none
                field.autocorrectionType = .no
                field.clearButtonMode = .whileEditing
            }
            alert.addAction(UIAlertAction(title: L10n.t("Отказ"), style: .cancel) { _ in completionHandler(nil) })
            alert.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(alert.textFields?.first?.text ?? "") })
            if !Self.present(alert) { completionHandler(nil) }
        }

        // MARK: Външни връзки се отварят в Safari

        func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            guard let url = navigationAction.request.url else { return decisionHandler(.cancel) }
            if url.isFileURL || url.scheme == "about" || url.scheme == "blob" || url.scheme == "data" {
                return decisionHandler(.allow)
            }
            if navigationAction.navigationType == .linkActivated || navigationAction.targetFrame == nil {
                UIApplication.shared.open(url)
                return decisionHandler(.cancel)
            }
            decisionHandler(.allow)
        }

        func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                     for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
            if let url = navigationAction.request.url { UIApplication.shared.open(url) }
            return nil
        }

        func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
            AppModel.shared.pageLoaded()
        }

        func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
            webView.reload()
        }

        @discardableResult
        static func present(_ vc: UIViewController) -> Bool {
            guard let root = UIApplication.shared.connectedScenes
                .compactMap({ ($0 as? UIWindowScene)?.keyWindow })
                .first?.rootViewController else { return false }
            var top = root
            while let next = top.presentedViewController { top = next }
            top.present(vc, animated: true)
            return true
        }
    }
}

/// HTTP заявки от страницата към сървъра (Umbrel) през URLSession.
@MainActor
final class NetBridge: NSObject, WKScriptMessageHandlerWithReply {
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage,
                               replyHandler: @escaping (Any?, String?) -> Void) {
        guard let body = message.body as? [String: Any],
              let urlString = body["url"] as? String,
              let url = URL(string: urlString),
              let scheme = url.scheme?.lowercased(), scheme == "http" || scheme == "https" else {
            replyHandler(nil, L10n.t("Невалиден адрес"))
            return
        }
        var request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
        request.httpMethod = (body["method"] as? String) ?? "GET"
        (body["headers"] as? [String: String])?.forEach { request.setValue($0.value, forHTTPHeaderField: $0.key) }
        if let text = body["body"] as? String { request.httpBody = Data(text.utf8) }

        URLSession.shared.dataTask(with: request) { data, response, error in
            DispatchQueue.main.async {
                if let error {
                    replyHandler(nil, error.localizedDescription)
                    return
                }
                let http = response as? HTTPURLResponse
                var headers: [String: String] = [:]
                http?.allHeaderFields.forEach { key, value in
                    if let k = key as? String { headers[k.lowercased()] = "\(value)" }
                }
                replyHandler([
                    "status": http?.statusCode ?? 0,
                    "headers": headers,
                    "body": String(data: data ?? Data(), encoding: .utf8) ?? ""
                ], nil)
            }
        }.resume()
    }
}

/// Местни известия по групи: tax (данък), pay (плащания), debt (стари дългове), nudge (подсещане).
/// Всяка група подменя само своите. Елемент: id, date (ГГГГ-ММ-ДД), title, body, по желание hour и now.
enum TaxNotifications {
    private static let limits = ["tax": 20, "pay": 15, "debt": 5, "nudge": 5, "cancel": 10, "remind": 7]

    static func schedule(_ items: [[String: Any]], group: String = "tax") {
        let prefix = "\(group)-"
        let limit = limits[group] ?? 5
        let center = UNUserNotificationCenter.current()
        center.getPendingNotificationRequests { pending in
            let old = pending.map(\.identifier).filter { $0.hasPrefix(prefix) }
            center.removePendingNotificationRequests(withIdentifiers: old)
            guard !items.isEmpty else { return }

            center.requestAuthorization(options: [.alert, .sound]) { granted, _ in
                guard granted else { return }
                for item in items.prefix(limit) {
                    guard let id = item["id"] as? String,
                          let date = item["date"] as? String,
                          let title = item["title"] as? String,
                          let text = item["body"] as? String else { continue }
                    let parts = date.split(separator: "-").compactMap { Int($0) }
                    guard parts.count == 3 else { continue }
                    var when = DateComponents()
                    when.year = parts[0]; when.month = parts[1]; when.day = parts[2]
                    when.hour = (item["hour"] as? Int) ?? 9
                    when.minute = (item["minute"] as? Int) ?? 0

                    let content = UNMutableNotificationContent()
                    content.title = title
                    content.body = text
                    content.sound = .default
                    let trigger: UNNotificationTrigger = (item["now"] as? Bool) == true
                        ? UNTimeIntervalNotificationTrigger(timeInterval: 2, repeats: false)
                        : UNCalendarNotificationTrigger(dateMatching: when, repeats: false)
                    center.add(UNNotificationRequest(identifier: prefix + id, content: content, trigger: trigger))
                }
            }
        }
    }
}
