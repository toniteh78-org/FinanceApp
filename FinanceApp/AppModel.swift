import SwiftUI
import WebKit

/// Раздел в долната лента. 🏠 Начало е винаги в средата; другите 4 места всеки си ги избира.
struct AppTab: Identifiable, Equatable {
    let id: String
    let titleKey: String
    let icon: String

    var title: String { L10n.t(titleKey) }

    static let home = AppTab(id: "home", titleKey: "Начало", icon: "house")
    static let catalog: [AppTab] = [
        AppTab(id: "money", titleKey: "Пари", icon: "creditcard"),
        AppTab(id: "wallets", titleKey: "Сметки", icon: "banknote"),
        AppTab(id: "pockets", titleKey: "Джобове", icon: "briefcase"),
        AppTab(id: "stats", titleKey: "Анализ", icon: "chart.pie"),
        AppTab(id: "invest", titleKey: "Портфолио", icon: "chart.line.uptrend.xyaxis"),
        AppTab(id: "journal", titleKey: "Дневник", icon: "list.bullet.rectangle.portrait"),
        AppTab(id: "contracts", titleKey: "Договори", icon: "doc.text"),
        AppTab(id: "budgets", titleKey: "Бюджети", icon: "target"),
        AppTab(id: "debts", titleKey: "Дългове", icon: "person.2"),
        AppTab(id: "bitcoin", titleKey: "Биткойн", icon: "bitcoinsign.circle"),
        AppTab(id: "tax", titleKey: "Данъци", icon: "doc.plaintext")
    ]
    static let defaultSlots = ["money", "stats", "invest", "journal"]

    static func find(_ id: String) -> AppTab? { id == "home" ? .home : catalog.first { $0.id == id } }
}

/// Общо състояние между родния интерфейс и таблото (раздел, тема, иконка).
@MainActor
final class AppModel: ObservableObject {
    static let shared = AppModel()

    /// Приложението винаги започва от 🏠 Начало
    @Published var tab: AppTab = .home {
        didSet { pushTab() }
    }
    /// Четирите избрани места (две вляво и две вдясно от Начало)
    @Published var slots: [String] = AppModel.loadSlots()

    var barTabs: [AppTab] {
        let s = slots.compactMap(AppTab.find)
        return Array(s.prefix(2)) + [.home] + Array(s.dropFirst(2).prefix(2))
    }

    private static func loadSlots() -> [String] {
        let saved = UserDefaults.standard.stringArray(forKey: "tabSlots") ?? []
        return valid(saved) ?? AppTab.defaultSlots
    }

    private static func valid(_ list: [String]) -> [String]? {
        let ok = list.filter { $0 != "home" && AppTab.find($0) != nil }
        return ok.count == 4 && Set(ok).count == 4 ? ok : nil
    }

    /// Съобщение 'tabs' от таблото (Настройки → Долна лента)
    func setSlots(_ list: [String]?) {
        guard let list, let ok = AppModel.valid(list), ok != slots else { return }
        UserDefaults.standard.set(ok, forKey: "tabSlots")
        slots = ok
        if tab.id != "home" && !ok.contains(tab.id) { tab = .home }
    }
    @Published var accent = Color(red: 139 / 255, green: 92 / 255, blue: 246 / 255)
    @Published var background = appBackground
    @Published var scheme: ColorScheme = .dark
    /// Роля „само преглед“: без бутона ＋
    @Published var readonly = false
    /// Режим „подреждане“ на цял екран: долната лента се скрива
    @Published var hideBar = false
    /// 2.80: „+“ над лентата: скрит в Дневник (там е горе), докато подреждаш и под отворен прозорец
    @Published var showPlus = true
    /// Език от таблото: "bg" / "de" / "en"
    @Published var lang = L10n.current

    func setLang(_ value: String?) {
        guard let value, ["bg", "de", "en"].contains(value), value != lang else { return }
        L10n.current = value
        UserDefaults.standard.set(value, forKey: L10n.key)
        AppDelegate.noticeButtons()
        lang = value
    }

    weak var webView: WKWebView?
    private var pageReady = false
    /// 2.78: страницата е готова за гледане → чак тогава картата „Финанси“ се маха
    @Published private(set) var pageShown = false
    func pageDidShow() { if !pageShown { pageShown = true } }
    /// Презарежда таблото (след одобрено ново табло)
    var reloadPage: (() -> Void)?

    func pageLoaded() {
        pageReady = true
        pushTab()
        if let go = pendingGo { pendingGo = nil; openFromNotification(go) }
        if let v = pendingLink { pendingLink = nil; showLink(v) }
        for nid in UserDefaults.standard.stringArray(forKey: "notifOffPending") ?? [] { run("window.appNotifOff && appNotifOff('\(nid)')") }
        UserDefaults.standard.removeObject(forKey: "notifOffPending")
        flushWatch()
    }

    /// 2.56: отваряне от джаджата (finansi://add?type=…&cat=…)
    func openURL(_ url: URL) {
        guard url.scheme == "finansi" else { return }
        if url.host == "ceni" { openLink(url); return }
        let q = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems ?? []
        let clean: (String?) -> String = { ($0 ?? "").replacingOccurrences(of: "\\", with: "").replacingOccurrences(of: "'", with: "") }
        let type = clean(q.first { $0.name == "type" }?.value), cat = clean(q.first { $0.name == "cat" }?.value)
        let v = clean(q.first { $0.name == "v" }?.value)
        let go = url.host == "add" ? "add:\(type == "income" ? "income" : "expense"):\(cat)" : "tab:" + (["home", "money", "journal", "stats", "invest", "bitcoin"].contains(v) ? v : "home")
        openFromNotification(go)
    }

    /// Записите от часовника се пазят тук, докато таблото не ги запише. 2.80: ако сега не може (отворен е прозорец),
    /// опитва пак сам — и след малко, и всеки път, щом приложението дойде отпред.
    private static let watchKey = "watchQueue"
    private var watchBusy: [String: Date] = [:]
    private var watchRetry: Task<Void, Never>?
    func watchAdd(_ json: String) {
        var q = UserDefaults.standard.stringArray(forKey: Self.watchKey) ?? []
        if !q.contains(json) { q.append(json); UserDefaults.standard.set(q, forKey: Self.watchKey) }
        flushWatch()
    }
    func flushWatch() {
        guard pageReady, let web = webView else { return }
        for json in UserDefaults.standard.stringArray(forKey: Self.watchKey) ?? [] where Date().timeIntervalSince(watchBusy[json] ?? .distantPast) > 15 {
            watchBusy[json] = Date()
            web.evaluateJavaScript("window.appWatchTake ? window.appWatchTake(\(json)) : 'wait'") { [weak self] res, _ in
                Task { @MainActor in
                    guard let self else { return }
                    self.watchBusy[json] = nil
                    let r = (res as? String) ?? "wait"
                    guard r != "wait" else { self.watchLater(); return }
                    let q = (UserDefaults.standard.stringArray(forKey: Self.watchKey) ?? []).filter { $0 != json }
                    UserDefaults.standard.set(q, forKey: Self.watchKey)
                }
            }
        }
    }

    private func watchLater() {
        watchRetry?.cancel()
        watchRetry = Task { [weak self] in
            try? await Task.sleep(nanoseconds: 4_000_000_000)
            if !Task.isCancelled { self?.flushWatch() }
        }
    }

    /// 2.55: тап на известие → таблото отваря точно това, за което е (сметка, договор, кола …)
    private var pendingGo: String?
    func openFromNotification(_ go: String) {
        guard !go.isEmpty else { return }
        guard pageReady else { pendingGo = go; return }
        let safe = go.replacingOccurrences(of: "\\", with: "").replacingOccurrences(of: "'", with: "")
        run("window.appNotifGo && appNotifGo('\(safe)')")
    }

    /// 3.15: пряк път от „Споделяне“ на картите: finansi://ceni?<линкът>. Страницата го разчита и показва цените около мястото
    private var pendingLink: String?
    private func openLink(_ url: URL) {
        let all = url.absoluteString
        var v = all.firstIndex(of: "?").map { String(all[all.index(after: $0)...]) } ?? ""
        if !v.contains("://") || v.contains("%20") || v.contains("%0A") { v = v.removingPercentEncoding ?? v }
        showLink(String(v.prefix(4000)))
    }
    /// 3.16: от действието „Цени около линк“ в „Бързи команди“: линкът идва направо, без адрес finansi:// и без Safari
    func openShared(_ text: String) { showLink(String(text.trimmingCharacters(in: .whitespacesAndNewlines).prefix(4000))) }
    private func showLink(_ v: String) {
        guard pageReady else { pendingLink = v; return }
        guard let d = try? JSONEncoder().encode([v]), let js = String(data: d, encoding: .utf8) else { return }
        run("window.appLink115 && appLink115(\(js)[0])")
    }

    /// „Изключи“ от известието: таблото запомня да не напомня повече за това
    func notificationOff(_ nid: String) {
        let safe = nid.replacingOccurrences(of: "\\", with: "").replacingOccurrences(of: "'", with: "")
        if pageReady { run("window.appNotifOff && appNotifOff('\(safe)')") }
        else { var l = UserDefaults.standard.stringArray(forKey: "notifOffPending") ?? []; l.append(safe); UserDefaults.standard.set(l, forKey: "notifOffPending") }
    }

    func pushTab() {
        run("window.appShowTab && appShowTab('\(tab.id)')")
    }

    /// Таблото сменя раздела само (напр. карта в „Накратко“)
    func tabFromPage(_ name: String?) {
        guard let name, let t = AppTab.find(name), t != tab else { return }
        tab = t
    }

    func quickAdd(_ kind: String) {
        run("window.appQuickAdd && appQuickAdd('\(kind)')")
    }

    private func run(_ js: String) {
        guard pageReady, let webView else { return }
        webView.evaluateJavaScript(js, completionHandler: nil)
    }

    /// Съобщение 'theme' от таблото
    func applyTheme(_ body: [String: Any]) {
        if let rgb = body["accent"] as? String, let color = Color(rgbString: rgb) { accent = color; WidgetSync.accent(rgb) }
        if let hex = body["bg"] as? String, let color = Color(hex: hex) { background = color }
        scheme = (body["scheme"] as? String) == "light" ? .light : .dark
    }

    func setIcon(_ name: String?) {
        guard UIApplication.shared.supportsAlternateIcons else { return }
        let target = (name?.isEmpty ?? true) ? nil : name
        guard UIApplication.shared.alternateIconName != target else { return }
        UIApplication.shared.setAlternateIconName(target) { _ in }
    }
}
