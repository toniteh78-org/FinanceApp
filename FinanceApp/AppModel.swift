import SwiftUI
import WebKit

enum AppTab: String, CaseIterable, Identifiable {
    case home, money, stats, invest, journal

    var id: String { rawValue }

    var title: String {
        switch self {
        case .home: return L10n.t("Начало")
        case .money: return L10n.t("Пари")
        case .stats: return L10n.t("Анализ")
        case .invest: return L10n.t("Портфолио")
        case .journal: return L10n.t("Дневник")
        }
    }

    var icon: String {
        switch self {
        case .home: return "house.fill"
        case .money: return "creditcard.fill"
        case .stats: return "chart.pie.fill"
        case .invest: return "chart.line.uptrend.xyaxis"
        case .journal: return "list.bullet.rectangle.portrait.fill"
        }
    }
}

/// Общо състояние между родния интерфейс и таблото (раздел, тема, иконка).
@MainActor
final class AppModel: ObservableObject {
    static let shared = AppModel()

    @Published var tab: AppTab = AppTab(rawValue: UserDefaults.standard.string(forKey: "tab") ?? "") ?? .home {
        didSet {
            UserDefaults.standard.set(tab.rawValue, forKey: "tab")
            pushTab()
        }
    }
    @Published var accent = Color(red: 139 / 255, green: 92 / 255, blue: 246 / 255)
    @Published var background = appBackground
    @Published var scheme: ColorScheme = .dark
    /// Роля „само преглед“: без бутона ＋
    @Published var readonly = false
    /// Език от таблото: "bg" / "de" / "en"
    @Published var lang = L10n.current

    func setLang(_ value: String?) {
        guard let value, ["bg", "de", "en"].contains(value), value != lang else { return }
        L10n.current = value
        UserDefaults.standard.set(value, forKey: L10n.key)
        lang = value
    }

    weak var webView: WKWebView?
    private var pageReady = false

    func pageLoaded() {
        pageReady = true
        pushTab()
    }

    func pushTab() {
        run("window.appShowTab && appShowTab('\(tab.rawValue)')")
    }

    /// Таблото сменя раздела само (напр. карта в „Накратко“)
    func tabFromPage(_ name: String?) {
        guard let name, let t = AppTab(rawValue: name), t != tab else { return }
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
        if let rgb = body["accent"] as? String, let color = Color(rgbString: rgb) { accent = color }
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
