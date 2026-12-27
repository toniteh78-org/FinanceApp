import Foundation
import SwiftUI

/// Обобщението, което таблото праща към уиджетите и часовника.
/// Пази се в общата App Group (на iPhone и отделно на часовника).
/// Актив, за да може уиджетът сам да обнови цената му
struct Holding: Codable, Equatable {
    var kind: String          // "crypto" (CoinGecko) или "yahoo" (акции, ETF, злато)
    var symbol: String
    var cg: String? = nil     // CoinGecko id, напр. "bitcoin"
    var qty: Double
    var price: Double
    var free: Double = 0      // крипто, свободни от данък
    var locked: Double = 0    // крипто, още в срок
}

struct BudgetItem: Codable, Equatable, Hashable { var name: String; var color: String; var pct: Double }
struct QuickCat: Codable, Equatable, Hashable { var key: String; var name: String; var color: String; var ico: String? = nil; var art: String? = nil }
/// 2.57: сметките (за избор от часовника) и честите разходи (един клик)
struct WalletItem: Codable, Equatable, Hashable { var id: String; var name: String; var color: String; var bal: Double }
struct FreqItem: Codable, Equatable, Hashable { var name: String; var cat: String; var color: String; var amount: Double; var wallet: String }
/// 2.61: актив за часовника (портфолио)
struct PfAsset: Codable, Equatable, Hashable, Identifiable {
    var name: String; var sym: String; var value: Double; var price: Double; var qty: Double
    var pnl: Double? = nil; var color: String; var freeDate: String? = nil
    var coin: String? = nil           // 2.91: цветът на кръгчето („#10B981“) или „gold“ за рисунката на златото
    var id: String { sym + "|" + name }
}

struct WidgetData: Codable, Equatable {
    var holdings: [Holding]? = nil
    var accent: String? = nil         // "139,92,246"
    var pricesUpdated: Date? = nil
    var netWorth: Double = 0
    var cash: Double = 0
    var invest: Double = 0
    var months: Double = 0
    var cashMonths: Double = 0
    var expense: Double = 0
    var taxFreeValue: Double = 0
    var taxLockedValue: Double = 0
    var nextFreeQty: Double? = nil
    var nextFreeSymbol: String? = nil
    var nextFreeDate: String? = nil   // YYYY-MM-DD
    var updated: Date? = nil
    var lang: String? = nil           // "bg" / "de" / "en" — езикът от таблото
    var privacy: Bool? = nil          // 🙈 скриване на сумите (джаджи, часовник, заключен екран)
    var watchPrivacy: Bool? = nil     // 2.65: скриване само на часовника (отделно от телефона)
    /// какво да се крие тук: на часовника — неговата настройка, на телефона (джаджи) — тази на телефона
    var hideFlag: Bool {
        #if os(watchOS)
        return watchPrivacy ?? false
        #else
        return privacy ?? false
        #endif
    }
    // 2.56: днес, бюджети, следващо плащане, липса, сатоши, семейство, календар, бързи категории
    var monthSpend: Double? = nil
    var monthIncome: Double? = nil
    var monthLimit: Double? = nil
    var todayLeft: Double? = nil
    var budgets: [BudgetItem]? = nil
    var nextName: String? = nil
    var nextAmount: Double? = nil
    var nextDays: Int? = nil
    var nextWallet: String? = nil
    var shortWallet: String? = nil
    var shortAmount: Double? = nil
    var shortFor: String? = nil
    var sats: Double? = nil
    var btcEur: Double? = nil
    var owed: Double? = nil
    var heat: [Int]? = nil
    var heatStart: Int? = nil
    var quick: [QuickCat]? = nil
    /// 2.63: бутон „Без категория“ на часовника (nil = включен)
    var quickNoCat: Bool? = nil
    var family: String? = nil
    var wallets: [WalletItem]? = nil
    var frequent: [FreqItem]? = nil
    var week: [Double]? = nil         // 2.57: разходите по дни тази седмица (пон–нед)
    var pfAssets: [PfAsset]? = nil    // 2.61: портфолио за часовника
    var investDay: Double? = nil
    var investPnl: Double? = nil
    var investPnlP: Double? = nil
    var pfSpark: [Double]? = nil

    private static let key = "widgetData"

    /// group.com.<TEAMID>.finance — записва се в Info.plist на всеки таргет
    static var appGroup: String {
        Bundle.main.object(forInfoDictionaryKey: "AppGroup") as? String ?? ""
    }

    static var store: UserDefaults? { UserDefaults(suiteName: appGroup) }

    static func load() -> WidgetData? {
        guard let raw = store?.data(forKey: key),
              let value = try? JSONDecoder().decode(WidgetData.self, from: raw) else { return nil }
        if let l = value.lang { L10n.current = l }
        Fmt.hidden = value.hideFlag
        return value
    }

    static func save(_ value: WidgetData) {
        guard let raw = try? JSONEncoder().encode(value) else { return }
        store?.set(raw, forKey: key)
    }

    static let sample = WidgetData(
        holdings: nil, accent: nil, pricesUpdated: nil,
        netWorth: 12_345, cash: 4_200, invest: 8_145, months: 5.2, cashMonths: 1.8, expense: 2_385,
        taxFreeValue: 900, taxLockedValue: 5_800, nextFreeQty: 0.001, nextFreeSymbol: "BTC",
        nextFreeDate: nil, updated: Date()
    )

    /// Колко дни остават до освобождаването на следващата крипто партида
    func daysUntilFree(from now: Date = Date()) -> Int? {
        guard let text = nextFreeDate else { return nil }
        let parser = DateFormatter()
        parser.calendar = Calendar(identifier: .gregorian)
        parser.locale = Locale(identifier: "en_US_POSIX")
        parser.dateFormat = "yyyy-MM-dd"
        guard let day = parser.date(from: text) else { return nil }
        let cal = Calendar.current
        return cal.dateComponents([.day], from: cal.startOfDay(for: now), to: cal.startOfDay(for: day)).day
    }

    /// "⏳ 0,001 BTC след 12 дни"
    func taxLine(at now: Date = Date()) -> String? {
        guard let qty = nextFreeQty, let sym = nextFreeSymbol, let days = daysUntilFree(from: now) else { return nil }
        let when = days <= 0 ? L10n.t("свободни днес", lang) : L10n.inDays(days, lang)
        return "\(Fmt.qty(qty)) \(sym) \(when)"
    }
}

// MARK: 2.81: една празна или грешна стойност вече не спира всичко
// Дотук един null в бюджет или актив отхвърляше цялото обобщение и часовникът оставаше със стари суми.
private struct Lax<T: Decodable>: Decodable {
    let value: T?
    init(from decoder: Decoder) throws { value = try? T(from: decoder) }
}
private extension KeyedDecodingContainer {
    func lax<T: Decodable>(_ key: Key) -> T? { try? decode(T.self, forKey: key) }
    /// редовете, които се четат, остават; само счупеният се пропуска
    func list<T: Decodable>(_ key: Key) -> [T]? { (try? decode([Lax<T>].self, forKey: key))?.compactMap(\.value) }
}
extension WidgetData {
    init(from decoder: Decoder) throws {
        self.init()
        let c = try decoder.container(keyedBy: CodingKeys.self)
        holdings = c.list(.holdings)
        accent = c.lax(.accent)
        pricesUpdated = c.lax(.pricesUpdated)
        netWorth = c.lax(.netWorth) ?? 0
        cash = c.lax(.cash) ?? 0
        invest = c.lax(.invest) ?? 0
        months = c.lax(.months) ?? 0
        cashMonths = c.lax(.cashMonths) ?? 0
        expense = c.lax(.expense) ?? 0
        taxFreeValue = c.lax(.taxFreeValue) ?? 0
        taxLockedValue = c.lax(.taxLockedValue) ?? 0
        nextFreeQty = c.lax(.nextFreeQty)
        nextFreeSymbol = c.lax(.nextFreeSymbol)
        nextFreeDate = c.lax(.nextFreeDate)
        updated = c.lax(.updated)
        lang = c.lax(.lang)
        privacy = c.lax(.privacy)
        watchPrivacy = c.lax(.watchPrivacy)
        monthSpend = c.lax(.monthSpend)
        monthIncome = c.lax(.monthIncome)
        monthLimit = c.lax(.monthLimit)
        todayLeft = c.lax(.todayLeft)
        budgets = c.list(.budgets)
        nextName = c.lax(.nextName)
        nextAmount = c.lax(.nextAmount)
        nextDays = c.lax(.nextDays)
        nextWallet = c.lax(.nextWallet)
        shortWallet = c.lax(.shortWallet)
        shortAmount = c.lax(.shortAmount)
        shortFor = c.lax(.shortFor)
        sats = c.lax(.sats)
        btcEur = c.lax(.btcEur)
        owed = c.lax(.owed)
        heat = c.lax(.heat)
        heatStart = c.lax(.heatStart)
        quick = c.list(.quick)
        quickNoCat = c.lax(.quickNoCat)
        family = c.lax(.family)
        wallets = c.list(.wallets)
        frequent = c.list(.frequent)
        week = c.lax(.week)
        pfAssets = c.list(.pfAssets)
        investDay = c.lax(.investDay)
        investPnl = c.lax(.investPnl)
        investPnlP = c.lax(.investPnlP)
        pfSpark = c.lax(.pfSpark)
    }
}

extension WidgetData {
    /// дни до дата „YYYY-MM-DD“
    static func days(to text: String, from now: Date = Date()) -> Int? {
        let f = DateFormatter(); f.dateFormat = "yyyy-MM-dd"; f.locale = Locale(identifier: "en_US_POSIX")
        guard let d = f.date(from: text) else { return nil }
        let c = Calendar.current
        return c.dateComponents([.day], from: c.startOfDay(for: now), to: c.startOfDay(for: d)).day
    }
}

enum Fmt {
    /// 🙈 Скрити суми: всичко става „••••“
    static var hidden = false
    static let mask = "••••"

    static func eur(_ value: Double) -> String {
        if hidden { return mask + " €" }
        let f = NumberFormatter()
        f.numberStyle = .currency
        f.currencyCode = "EUR"
        f.locale = Locale(identifier: "de_DE")
        f.maximumFractionDigits = 0
        return f.string(from: NSNumber(value: value)) ?? "\(Int(value)) €"
    }

    /// 2.65: с центове — 1.234,56 €
    static func eur2(_ value: Double) -> String {
        if hidden { return mask + " €" }
        let f = NumberFormatter()
        f.numberStyle = .currency
        f.currencyCode = "EUR"
        f.locale = Locale(identifier: "de_DE")
        f.minimumFractionDigits = 2
        f.maximumFractionDigits = 2
        return f.string(from: NSNumber(value: value)) ?? String(format: "%.2f €", value)
    }

    /// Кратко: 950 €, 1,2k €, 12k €, 1,3M €
    static func short(_ value: Double) -> String {
        if hidden { return mask + " €" }
        let a = abs(value), sign = value < 0 ? "−" : ""
        func comma(_ s: String) -> String { s.replacingOccurrences(of: ".", with: ",") }
        if a >= 1_000_000 { return sign + comma(String(format: "%.1fM €", a / 1_000_000)) }
        if a >= 10_000 { return sign + String(format: "%.0fk €", a / 1_000) }
        if a >= 1_000 { return sign + comma(String(format: "%.1fk €", a / 1_000)) }
        return sign + String(format: "%.0f €", a)
    }

    static func months(_ value: Double) -> String {
        if hidden { return mask }
        return String(format: "%.1f", value).replacingOccurrences(of: ".", with: ",")
    }

    static func qty(_ value: Double) -> String {
        if hidden { return mask }
        let f = NumberFormatter()
        f.locale = Locale(identifier: "de_DE")
        f.maximumFractionDigits = 4
        return f.string(from: NSNumber(value: value)) ?? "\(value)"
    }
}

// MARK: - Цени (уиджетът ги тегли сам, на ~15 минути)

extension WidgetData {
    /// Последното обновяване на числата (от приложението или от уиджета)
    var lastRefresh: Date { max(updated ?? .distantPast, pricesUpdated ?? .distantPast) }

    var accentColor: Color { accent.flatMap { Color(rgbString: $0) } ?? Color(red: 139 / 255, green: 92 / 255, blue: 246 / 255) }

    func withFreshPrices() async -> WidgetData {
        guard let holdings, !holdings.isEmpty else { return self }
        var prices: [String: Double] = [:]   // по символ

        // Крипто: една заявка към CoinGecko
        let ids = Set(holdings.compactMap { $0.kind == "crypto" ? $0.cg : nil }).sorted()
        if !ids.isEmpty,
           let url = URL(string: "https://api.coingecko.com/api/v3/simple/price?ids=\(ids.joined(separator: ","))&vs_currencies=eur"),
           let json = await PriceFetch.json(url) as? [String: Any] {
            for h in holdings where h.kind == "crypto" {
                if let cg = h.cg, let eur = ((json[cg] as? [String: Any])?["eur"] as? NSNumber)?.doubleValue { prices[h.symbol] = eur }
            }
        }

        // Акции / ETF / злато: Yahoo (без прокси, приложението няма ограниченията на браузъра)
        var fx: [String: Double]?
        for h in holdings where h.kind != "crypto" {
            guard let sym = h.symbol.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed),
                  let url = URL(string: "https://query1.finance.yahoo.com/v8/finance/chart/\(sym)?range=1d&interval=1d"),
                  let json = await PriceFetch.json(url) as? [String: Any],
                  let meta = (((json["chart"] as? [String: Any])?["result"] as? [Any])?.first as? [String: Any])?["meta"] as? [String: Any],
                  var price = (meta["regularMarketPrice"] as? NSNumber)?.doubleValue else { continue }
            var cur = meta["currency"] as? String ?? "EUR"
            if cur == "GBp" || cur == "GBX" { price /= 100; cur = "GBP" }
            if cur != "EUR" {
                if fx == nil, let url = URL(string: "https://api.frankfurter.dev/v1/latest?base=EUR"),
                   let j = await PriceFetch.json(url) as? [String: Any], let rates = j["rates"] as? [String: Any] {
                    fx = rates.compactMapValues { ($0 as? NSNumber)?.doubleValue }
                }
                guard let rate = fx?[cur], rate > 0 else { continue }
                price /= rate
            }
            prices[h.symbol] = price
        }
        guard !prices.isEmpty else { return self }

        var d = self
        d.holdings = holdings.map { h in
            var h = h
            if let p = prices[h.symbol] { h.price = p }
            return h
        }
        let list = d.holdings ?? []
        d.invest = list.reduce(0) { $0 + $1.qty * $1.price }
        d.netWorth = d.cash + d.invest
        d.months = d.expense > 0 ? d.netWorth / d.expense : 0
        d.taxFreeValue = list.reduce(0) { $0 + $1.free * $1.price }
        d.taxLockedValue = list.reduce(0) { $0 + $1.locked * $1.price }
        d.pricesUpdated = Date()
        return d
    }
}

enum PriceFetch {
    static func json(_ url: URL) async -> Any? {
        var request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 8)
        request.setValue("Mozilla/5.0", forHTTPHeaderField: "User-Agent")
        guard let result = try? await URLSession.shared.data(for: request),
              (result.1 as? HTTPURLResponse)?.statusCode == 200 else { return nil }
        return try? JSONSerialization.jsonObject(with: result.0)
    }
}

extension Color {
    /// "139,92,246"
    init?(rgbString: String) {
        let parts = rgbString.split(separator: ",").compactMap { Double($0.trimmingCharacters(in: .whitespaces)) }
        guard parts.count == 3 else { return nil }
        self.init(red: parts[0] / 255, green: parts[1] / 255, blue: parts[2] / 255)
    }

    /// "#0a0e14"
    init?(hex: String) {
        let s = hex.trimmingCharacters(in: CharacterSet(charactersIn: "#"))
        guard s.count == 6, let v = UInt32(s, radix: 16) else { return nil }
        self.init(red: Double((v >> 16) & 0xFF) / 255, green: Double((v >> 8) & 0xFF) / 255, blue: Double(v & 0xFF) / 255)
    }
}

extension WidgetData {
    /// Колко от бюджета за деня е похарчено (0…1) — за пръстена
    var todayRatio: Double {
        guard let left = todayLeft, let limit = monthLimit, limit > 0 else { return 0 }
        let perDay = limit / 30.4
        return perDay > 0 ? min(1, max(0, 1 - left / perDay)) : 0
    }
    var nextLine: String? {
        guard let n = nextName, let a = nextAmount else { return nil }
        let d = nextDays ?? 0
        let when = d == 0 ? L10n.t("днес", lang) : d == 1 ? L10n.t("утре", lang) : L10n.inDays(d, lang)
        return "\(n) · \(when) · −\(Fmt.eur(a))"
    }
    static func satsText(_ v: Double?) -> String {
        guard let v else { return "—" }
        if Fmt.hidden { return Fmt.mask }
        if v >= 1_000_000 { return String(format: "%.2fM", v / 1_000_000).replacingOccurrences(of: ".", with: ",") }
        if v >= 10_000 { return String(format: "%.0fk", v / 1_000) }
        return String(format: "%.0f", v)
    }
}

/// Зелено / жълто / червено според месеците (както в таблото)
func levelColor(_ months: Double, good: Double = 6, ok: Double = 3) -> Color {
    months >= good ? .green : months >= ok ? .yellow : .red
}

/// Стрелката на скалата стига до 12 месеца
func gaugeMonths(_ months: Double) -> Double { min(max(months, 0), 12) }
