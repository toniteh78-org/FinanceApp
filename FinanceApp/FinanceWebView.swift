import SwiftUI
import WebKit
import UserNotifications

/// Показва таблото (Web/index.html, вградено в приложението) и му дава достъп до:
/// - "net": цените от Yahoo през приложението (без ограниченията на браузъра)
/// - "finance": експорт през менюто за споделяне и известия за данъчния срок
struct FinanceWebView: UIViewRepresentable {
    func makeCoordinator() -> Coordinator { Coordinator() }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()
        let ucc = config.userContentController
        ucc.add(context.coordinator, name: "finance")
        ucc.addScriptMessageHandler(NetBridge(), contentWorld: .page, name: "net")
        // 2.95: номерът на билда за „Какво ново“
        let buildNo = (Bundle.main.object(forInfoDictionaryKey: "CFBundleVersion") as? String ?? "").filter(\.isNumber)
        ucc.addUserScript(WKUserScript(source: "window.FINANCE_APP = true; window.FINANCE_GUARD = 1; window.FINANCE_BUILD_NO = \"\(buildNo)\";",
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
            // 👨‍👩‍👧 семейство: сканиране на QR кода от другия телефон
            ucc.addScriptMessageHandler(QRScanBridge(), contentWorld: .page, name: "qrscan")
            // Синхрон с Umbrel (свързване с QR)
            ucc.addScriptMessageHandler(UmbrelBridge(), contentWorld: .page, name: "umbrel")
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
        // 2.56: страницата никога не се увеличава/измества; прищипването сменя размера на текста
        webView.scrollView.minimumZoomScale = 1
        webView.scrollView.maximumZoomScale = 1
        webView.scrollView.bouncesZoom = false
        let pinch = UIPinchGestureRecognizer(target: context.coordinator, action: #selector(Coordinator.pinched(_:)))
        pinch.delegate = context.coordinator
        webView.addGestureRecognizer(pinch)

        // Страницата се зарежда чак след като мрежовият филтър е включен
        NetFilter.apply(to: ucc) { [weak coordinator = context.coordinator] in coordinator?.loadPage() }
        AppModel.shared.reloadPage = { [weak coordinator = context.coordinator] in coordinator?.loadPage() }
        return webView
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}

    @MainActor
    final class Coordinator: NSObject, WKScriptMessageHandler, WKUIDelegate, WKNavigationDelegate, UIGestureRecognizerDelegate {
        weak var webView: WKWebView?

        /// 2.56: два пръста → по-голям/по-малък текст в цялото табло (без изместване встрани)
        @objc func pinched(_ g: UIPinchGestureRecognizer) {
            guard let webView else { return }
            webView.scrollView.pinchGestureRecognizer?.isEnabled = false
            let phase = g.state == .ended || g.state == .cancelled ? "end" : g.state == .began ? "start" : "move"
            let js = "window.appPinch && appPinch(\(g.scale), '\(phase)')"
            webView.evaluateJavaScript(js, completionHandler: nil)
        }
        func gestureRecognizer(_ g: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith other: UIGestureRecognizer) -> Bool { true }
        /// Зарежда вграденото табло (само от приложението — без сървър)
        func loadPage() {
            guard let webView,
                  let file = Bundle.main.url(forResource: "index", withExtension: "html", subdirectory: "Web") else { return }
            // старото табло, свалено някога от Umbrel — вече не трябва
            let old = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("WebCache", isDirectory: true)
            try? FileManager.default.removeItem(at: old)
            webView.loadFileURL(file, allowingReadAccessTo: file.deletingLastPathComponent())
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
            case "haptic":
                let style: UIImpactFeedbackGenerator.FeedbackStyle = (body["style"] as? String) == "heavy" ? .heavy : (body["style"] as? String) == "light" ? .light : .medium
                UIImpactFeedbackGenerator(style: style).impactOccurred()
            case "shareText":
                if let text = body["text"] as? String { shareText(text) }
            case "shareImage":
                if let b64 = body["png"] as? String, let data = Data(base64Encoded: b64) { shareImage(data, name: (body["name"] as? String) ?? "finance.png") }
            case "exportB64":   // 2.57: Excel и други двоични файлове
                if let b64 = body["b64"] as? String, let data = Data(base64Encoded: b64), data.count < 30_000_000 { shareImage(data, name: (body["name"] as? String) ?? "finance.xlsx") }
            case "pdf":         // 2.57: отчет като PDF (прави се в телефона)
                if let html = body["html"] as? String, html.count < 8_000_000 { shareImage(Self.pdf(from: html), name: (body["name"] as? String) ?? "finance.pdf") }
            case "carReport":   // 2.98: отчет за колата с фактурите: PDF или печат
                carReport(body)
            case "backupAll":   // 2.98: едно копие с всичко, и с фактурите
                guard let name = body["name"] as? String, let json = body["json"] as? String else { return }
                backupAll(name: name, json: json, ids: body["ids"] as? [String] ?? [])
            case "persist":
                if let s = body["data"] as? String { LocalStore.save(s) }
            case "icloud":
                icloud(body)
            case "widget":
                if let data = body["data"] as? [String: Any] { WidgetSync.update(data) }
            case "watchStatus":   // 2.82: Настройки › Часовник
                webView?.evaluateJavaScript("window.appWatchStatus && appWatchStatus(\(WidgetSync.status()))", completionHandler: nil)
            case "theme":
                AppModel.shared.applyTheme(body)
            case "reloadPage":
                loadPage()
            case "lang":
                AppModel.shared.setLang(body["value"] as? String)
            case "readonly":
                AppModel.shared.readonly = (body["value"] as? Bool) ?? false
            case "shown":     // 2.78: страницата е нарисувана докрай
                AppModel.shared.pageDidShow()
            case "overlay":
                let on = (body["on"] as? Bool) ?? false
                withAnimation(.easeInOut(duration: 0.2)) { AppModel.shared.hideBar = on }
            case "fab":
                AppModel.shared.showPlus = (body["on"] as? Bool) ?? true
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

        private func shareText(_ text: String) {
            let sheet = UIActivityViewController(activityItems: [text], applicationActivities: nil)
            if let pop = sheet.popoverPresentationController, let v = webView {
                pop.sourceView = v
                pop.sourceRect = CGRect(x: v.bounds.midX, y: 80, width: 1, height: 1)
            }
            Self.present(sheet)
        }

        private func shareImage(_ data: Data, name: String) {
            let safe = name.filter { $0.isLetter || $0.isNumber || $0 == "." || $0 == "-" || $0 == "_" }
            let url = FileManager.default.temporaryDirectory.appendingPathComponent(safe.isEmpty ? "finance.png" : safe)
            do { try data.write(to: url, options: .atomic) } catch { return }
            let sheet = UIActivityViewController(activityItems: [url], applicationActivities: nil)
            if let pop = sheet.popoverPresentationController, let v = webView {
                pop.sourceView = v
                pop.sourceRect = CGRect(x: v.bounds.midX, y: 80, width: 1, height: 1)
            }
            Self.present(sheet)
        }

        /// HTML → PDF (A4) с печатния двигател на iOS
        static func pdf(from html: String) -> Data {
            let fmt = UIMarkupTextPrintFormatter(markupText: html)
            let r = UIPrintPageRenderer()
            r.addPrintFormatter(fmt, startingAtPageAt: 0)
            let page = CGRect(x: 0, y: 0, width: 595.2, height: 841.8)
            r.setValue(page, forKey: "paperRect")
            r.setValue(page.insetBy(dx: 28, dy: 34), forKey: "printableRect")
            let data = NSMutableData()
            UIGraphicsBeginPDFContextToData(data, page, nil)
            r.prepare(forDrawingPages: NSRange(location: 0, length: r.numberOfPages))
            for i in 0..<r.numberOfPages {
                UIGraphicsBeginPDFPage()
                r.drawPage(at: i, in: UIGraphicsGetPDFContextBounds())
            }
            UIGraphicsEndPDFContext()
            return data as Data
        }

        /// 2.98: отчетът и след него всяка фактура цяла, на страница A4, в същия ред
        private func carReport(_ body: [String: Any]) {
            guard let html = body["html"] as? String, html.count < 4_000_000 else { return }
            let files: [(id: String, cap: String, title: String)] = (body["files"] as? [[String: Any]] ?? []).compactMap { d -> (id: String, cap: String, title: String)? in
                guard let id = d["id"] as? String, Receipts.validId(id) else { return nil }
                return (id: id, cap: (d["cap"] as? String) ?? "", title: (d["title"] as? String) ?? "")
            }
            let name = (body["name"] as? String) ?? "report.pdf", toPrint = (body["print"] as? Bool) ?? false
            let first = Self.pdf(from: html)
            Task { @MainActor [weak self] in
                let data = await Task.detached(priority: .userInitiated) { Receipts.report(first, files: files) }.value
                if toPrint {
                    let info = UIPrintInfo(dictionary: nil)
                    info.outputType = .general
                    info.jobName = name
                    let c = UIPrintInteractionController.shared
                    c.printInfo = info
                    c.printingItem = data
                    c.present(animated: true, completionHandler: nil)
                } else {
                    self?.shareImage(data, name: name)
                }
            }
        }

        private func backupAll(name: String, json: String, ids: [String]) {
            Task { @MainActor [weak self] in
                let url = await Task.detached(priority: .userInitiated) { Receipts.backupFile(name: name, json: json, ids: ids) }.value
                if let url { self?.shareFile(url) }
            }
        }

        private func shareFile(_ url: URL) {
            let sheet = UIActivityViewController(activityItems: [url], applicationActivities: nil)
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
            webView.scrollView.pinchGestureRecognizer?.isEnabled = false
            webView.scrollView.setZoomScale(1, animated: false)
            AppModel.shared.pageLoaded()
            // ако страницата не се обади — пак се показва
            Task { @MainActor in
                try? await Task.sleep(nanoseconds: 3_000_000_000)
                AppModel.shared.pageDidShow()
            }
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

/// HTTP заявки от страницата (само цените от Yahoo) през URLSession.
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
        // 🧱 Мостът говори само с Yahoo за цените — нищо друго
        guard NetFilter.isPriceAPI(url) else {
            replyHandler(nil, L10n.t("Адресът не е позволен"))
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
                    content.categoryIdentifier = "FIN"
                    content.userInfo = ["go": (item["go"] as? String) ?? "", "nid": prefix + id]
                    // 2.55: днешно известие, чийто час вече е минал, идва веднага — но само веднъж за деня
                    var now = (item["now"] as? Bool) == true
                    if !now, let fire = Calendar.current.date(from: when), fire < Date() {
                        guard Calendar.current.isDateInToday(fire) else { continue }
                        let key = "fired-" + prefix + id
                        if UserDefaults.standard.bool(forKey: key) { continue }
                        UserDefaults.standard.set(true, forKey: key)
                        now = true
                    }
                    let trigger: UNNotificationTrigger = now
                        ? UNTimeIntervalNotificationTrigger(timeInterval: 2, repeats: false)
                        : UNCalendarNotificationTrigger(dateMatching: when, repeats: false)
                    center.add(UNNotificationRequest(identifier: prefix + id, content: content, trigger: trigger))
                }
            }
        }
    }
}

/// 🧱 Мрежов филтър: таблото може да се свързва само с услугите за цени.
/// Всичко останало се блокира от WebKit, каквото и да пише в страницата.
enum NetFilter {
    static let allowed = [
        #"^https://api\.coingecko\.com/"#,
        #"^https://query[12]\.finance\.yahoo\.com/"#,
        #"^https://api\.frankfurter\.dev/"#,
        #"^https://cdn\.jsdelivr\.net/gh/spothq/cryptocurrency-icons@master/"#
    ]

    /// Цените от Yahoo директно от телефона
    static func isPriceAPI(_ url: URL) -> Bool {
        url.scheme == "https" && ["query1.finance.yahoo.com", "query2.finance.yahoo.com"].contains(url.host?.lowercased() ?? "")
    }

    static let noRTC = "(()=>{for(const n of ['RTCPeerConnection','webkitRTCPeerConnection','RTCDataChannel','RTCSessionDescription']){try{Object.defineProperty(window,n,{value:undefined,writable:false,configurable:false})}catch(e){}}})();"

    static func rules() -> String {
        var list: [[String: Any]] = [
            ["trigger": ["url-filter": "^https?://"], "action": ["type": "block"]],
            ["trigger": ["url-filter": "^wss?://"], "action": ["type": "block"]]
        ]
        for f in allowed {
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
