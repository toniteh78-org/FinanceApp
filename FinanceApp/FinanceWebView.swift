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
        ucc.addUserScript(WKUserScript(source: "window.FINANCE_APP = true; window.FINANCE_GUARD = 1;",
                                       injectionTime: .atDocumentStart, forMainFrameOnly: true))
        // 📱 Само телефон (Finance Dev): режимът и записаното копие на данните
        if LocalStore.enabled {
            ucc.addUserScript(WKUserScript(source: "window.FINANCE_LOCAL = 1;" + (ICloudBackup.supported ? "window.FINANCE_ICLOUD = 1;" : "") + LocalStore.injectScript(),
                                           injectionTime: .atDocumentStart, forMainFrameOnly: true))
            ICloudBackup.start()
            // 🔑 брокерите: ключовете в Keychain на телефона, зад Face ID
            ucc.addScriptMessageHandler(BrokerBridge(), contentWorld: .page, name: "brokers")
            // 🧾 бележки: в телефона + шифровано в iCloud; разчитане в телефона
            ucc.addScriptMessageHandler(ReceiptBridge(), contentWorld: .page, name: "receipts")
            // 🔄 синхронизация през папка по избор (iCloud Drive, Google Drive, OneDrive, Dropbox…)
            ucc.addScriptMessageHandler(FolderSyncBridge(), contentWorld: .page, name: "fsync")
        }
        // 🧱 Без WebRTC: иначе страница може да изпрати данни покрай мрежовия филтър
        ucc.addUserScript(WKUserScript(source: NetFilter.noRTC, injectionTime: .atDocumentStart, forMainFrameOnly: false))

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

        // Страницата се зарежда чак след като мрежовият филтър е включен
        NetFilter.apply(to: ucc) { [weak coordinator = context.coordinator] in coordinator?.loadPage() }
        AppModel.shared.reloadPage = { [weak coordinator = context.coordinator] in coordinator?.loadPage() }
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
                // само командата „Tailscale Connect“ (Команди) — нищо друго
                if let s = body["url"] as? String, let url = URL(string: s), Self.allowedOpen(url) { UIApplication.shared.open(url) }
            case "persist":
                if let s = body["data"] as? String { LocalStore.save(s) }
            case "icloud":
                icloud(body)
            case "webSecurity":
                WebGuard.shared.openSecurity()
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
                let list = body["list"] as? [String] ?? []
                confirmServers(list) { [weak self] denied in
                    let before = WebSource.servers
                    WebSource.setServers(list, denied: denied)
                    if WebSource.servers != before, let ucc = self?.webView?.configuration.userContentController {
                        NetFilter.apply(to: ucc) {}
                    }
                    Task { @MainActor [weak self] in
                        if await WebSource.refresh() {
                            self?.webView?.evaluateJavaScript("window.appUpdateReady && appUpdateReady()", completionHandler: nil)
                        }
                        await WebGuard.shared.autoCheck()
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

        /// ☁️ Бекъп в iCloud: отговорът се връща на страницата като window.icloudReply({...})
        private func icloud(_ body: [String: Any]) {
            guard ICloudBackup.supported else { return }
            let reply: (String, String) -> Void = { [weak self] action, json in
                let js = "window.icloudReply && icloudReply(\(Self.jsString(action)), \(json))"
                Task { @MainActor [weak self] in self?.webView?.evaluateJavaScript(js, completionHandler: nil) }
            }
            let sendStatus = { (action: String) in ICloudBackup.status { reply(action, $0) } }
            switch body["action"] as? String ?? "" {
            case "status":
                sendStatus("status")
            case "now":
                ICloudBackup.backupNow { _ in sendStatus("now") }
            case "set":
                ICloudBackup.setOn((body["on"] as? Bool) ?? true)
                sendStatus("set")
            case "startOver":
                ICloudBackup.startOver { _ in sendStatus("startOver") }
            case "restore":
                guard let name = body["name"] as? String else { return }
                ICloudBackup.restore(name) { result in
                    switch result {
                    case .success(let text): reply("restored", text)
                    case .failure(let e): reply("restoreError", Self.jsString(ICloudBackup.code(e)))
                    }
                }
            default: break
            }
        }

        /// Текст като JavaScript низ (JSON)
        nonisolated static func jsString(_ s: String) -> String {
            let d = (try? JSONSerialization.data(withJSONObject: [s])) ?? Data("[\"\"]".utf8)
            let a = String(data: d, encoding: .utf8) ?? "[\"\"]"
            return String(a.dropFirst().dropLast())
        }

        /// Сървър извън домашната мрежа и Tailscale → питаме веднъж (иначе подменено табло би пратило данни навън)
        private var asking = false
        private func confirmServers(_ list: [String], done: @escaping (Set<String>) -> Void) {
            let hosts = WebSource.needsConsent(list)
            guard !hosts.isEmpty, !asking else { return done(asking ? Set(hosts) : []) }
            asking = true
            let alert = UIAlertController(title: L10n.t("Нов адрес на сървър"),
                                          message: L10n.t("Таблото иска да говори с:") + "\n\n" + hosts.joined(separator: "\n") + "\n\n" + L10n.t("Разреши само ако това е твоят Umbrel (напр. през Tailscale)."),
                                          preferredStyle: .alert)
            alert.addAction(UIAlertAction(title: L10n.t("Не"), style: .cancel) { [weak self] _ in self?.asking = false; done(Set(hosts)) })
            alert.addAction(UIAlertAction(title: L10n.t("Разреши"), style: .default) { [weak self] _ in
                self?.asking = false
                WebSource.allowHosts(hosts)
                done([])
            })
            if !Self.present(alert) { asking = false; done(Set(hosts)) }
        }

        /// Единственото, което таблото може да отвори извън себе си
        static func allowedOpen(_ url: URL) -> Bool {
            guard url.scheme == "shortcuts", url.host == "x-callback-url", url.path == "/run-shortcut",
                  let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems else { return false }
            for item in items {
                switch item.name {
                case "name": if !(item.value ?? "").lowercased().contains("tailscale") { return false }
                case "x-success", "x-error": if item.value != "financeapp://back" { return false }
                default: return false
                }
            }
            return true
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
            // Таблото никога не се сменя с чужда страница; връзките се отварят в Safari след потвърждение
            if navigationAction.navigationType == .linkActivated || navigationAction.targetFrame == nil {
                askOpen(url)
            }
            decisionHandler(.cancel)
        }

        func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                     for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
            if let url = navigationAction.request.url { askOpen(url) }
            return nil
        }

        /// Външна връзка → питаме, показваме адреса
        private func askOpen(_ url: URL) {
            guard let scheme = url.scheme?.lowercased(), ["https", "http", "mailto", "tel"].contains(scheme) else { return }
            let alert = UIAlertController(title: L10n.t("Отвори извън Финанси?"), message: url.host ?? url.absoluteString, preferredStyle: .alert)
            alert.addAction(UIAlertAction(title: L10n.t("Отказ"), style: .cancel))
            alert.addAction(UIAlertAction(title: L10n.t("Отвори"), style: .default) { _ in UIApplication.shared.open(url) })
            Self.present(alert)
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
        // 🧱 Мостът говори само с твоите сървъри (и с Yahoo за цените, без Umbrel)
        guard WebSource.isServerURL(url) || NetFilter.isPriceAPI(url) else {
            replyHandler(nil, L10n.t("Адресът не е твоят сървър"))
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

/// 🧱 Мрежов филтър: таблото може да се свързва само с твоите сървъри и с услугите за цени.
/// Всичко останало се блокира от WebKit, каквото и да пише в страницата.
enum NetFilter {
    static let allowed = [
        #"^https://api\.coingecko\.com/"#,
        #"^https://query[12]\.finance\.yahoo\.com/"#,
        #"^https://api\.frankfurter\.dev/"#,
        #"^https://cdn\.jsdelivr\.net/gh/spothq/cryptocurrency-icons@master/"#
    ]

    /// Цените от Yahoo директно от телефона (режим „само телефон“)
    static func isPriceAPI(_ url: URL) -> Bool {
        url.scheme == "https" && ["query1.finance.yahoo.com", "query2.finance.yahoo.com"].contains(url.host?.lowercased() ?? "")
    }

    static let noRTC = "(()=>{for(const n of ['RTCPeerConnection','webkitRTCPeerConnection','RTCDataChannel','RTCSessionDescription']){try{Object.defineProperty(window,n,{value:undefined,writable:false,configurable:false})}catch(e){}}})();"

    static func rules() -> String {
        var list: [[String: Any]] = [
            ["trigger": ["url-filter": "^https?://"], "action": ["type": "block"]],
            ["trigger": ["url-filter": "^wss?://"], "action": ["type": "block"]]
        ]
        let servers = WebSource.serverHosts.map { "^https?://" + NSRegularExpression.escapedPattern(for: $0) + "[:/]" }
        for f in allowed + servers {
            list.append(["trigger": ["url-filter": f], "action": ["type": "ignore-previous-rules"]])
        }
        let data = (try? JSONSerialization.data(withJSONObject: list)) ?? Data("[]".utf8)
        return String(decoding: data, as: UTF8.self)
    }

    /// Компилира и слага филтъра; `ready` се вика винаги (и при грешка — тогава мостът пак пази)
    @MainActor
    static func apply(to ucc: WKUserContentController, ready: @escaping () -> Void) {
        WKContentRuleListStore.default().compileContentRuleList(forIdentifier: "financeNet", encodedContentRuleList: rules()) { list, error in
            DispatchQueue.main.async {
                ucc.removeAllContentRuleLists()
                if let list { ucc.add(list) } else { print("NetFilter:", error?.localizedDescription ?? "?") }
                ready()
            }
        }
    }
}
