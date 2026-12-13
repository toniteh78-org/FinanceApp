import Foundation
import SwiftUI

/// Обобщението, което таблото праща към уиджетите и часовника.
/// Пази се в общата App Group (на iPhone и отделно на часовника).
struct WidgetData: Codable, Equatable {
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

    private static let key = "widgetData"

    /// group.com.<TEAMID>.finance — записва се в Info.plist на всеки таргет
    static var appGroup: String {
        Bundle.main.object(forInfoDictionaryKey: "AppGroup") as? String ?? ""
    }

    static var store: UserDefaults? { UserDefaults(suiteName: appGroup) }

    static func load() -> WidgetData? {
        guard let raw = store?.data(forKey: key) else { return nil }
        return try? JSONDecoder().decode(WidgetData.self, from: raw)
    }

    static func save(_ value: WidgetData) {
        guard let raw = try? JSONEncoder().encode(value) else { return }
        store?.set(raw, forKey: key)
    }

    static let sample = WidgetData(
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
        let when: String
        switch days {
        case ...0: when = "свободни днес"
        case 1: when = "след 1 ден"
        default: when = "след \(days) дни"
        }
        return "⏳ \(Fmt.qty(qty)) \(sym) \(when)"
    }
}

enum Fmt {
    static func eur(_ value: Double) -> String {
        let f = NumberFormatter()
        f.numberStyle = .currency
        f.currencyCode = "EUR"
        f.locale = Locale(identifier: "de_DE")
        f.maximumFractionDigits = 0
        return f.string(from: NSNumber(value: value)) ?? "\(Int(value)) €"
    }

    /// Кратко: 950 €, 1,2k €, 12k €, 1,3M €
    static func short(_ value: Double) -> String {
        let a = abs(value), sign = value < 0 ? "−" : ""
        func comma(_ s: String) -> String { s.replacingOccurrences(of: ".", with: ",") }
        if a >= 1_000_000 { return sign + comma(String(format: "%.1fM €", a / 1_000_000)) }
        if a >= 10_000 { return sign + String(format: "%.0fk €", a / 1_000) }
        if a >= 1_000 { return sign + comma(String(format: "%.1fk €", a / 1_000)) }
        return sign + String(format: "%.0f €", a)
    }

    static func months(_ value: Double) -> String {
        String(format: "%.1f", value).replacingOccurrences(of: ".", with: ",")
    }

    static func qty(_ value: Double) -> String {
        let f = NumberFormatter()
        f.locale = Locale(identifier: "de_DE")
        f.maximumFractionDigits = 4
        return f.string(from: NSNumber(value: value)) ?? "\(value)"
    }
}

/// Зелено / жълто / червено според месеците (както в таблото)
func levelColor(_ months: Double, good: Double = 6, ok: Double = 3) -> Color {
    months >= good ? .green : months >= ok ? .yellow : .red
}

/// Стрелката на скалата стига до 12 месеца
func gaugeMonths(_ months: Double) -> Double { min(max(months, 0), 12) }
