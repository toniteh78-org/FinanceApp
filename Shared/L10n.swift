import Foundation

/// Преводи на родните надписи (лента, заключване, уиджети, часовник).
/// Езикът се избира в таблото: "bg", "de" или "en".
/// В приложението се пази в UserDefaults, а уиджетите и часовникът го получават в WidgetData.lang.
enum L10n {
    static let key = "lang"
    static var current: String = UserDefaults.standard.string(forKey: key) ?? "bg"

    static func t(_ bg: String, _ lang: String? = nil) -> String {
        let l = lang ?? current
        guard l != "bg", let row = table[bg] else { return bg }
        return l == "de" ? row.0 : row.1
    }

    /// „след N дни“
    static func inDays(_ n: Int, _ lang: String? = nil) -> String {
        switch lang ?? current {
        case "de": return n == 1 ? "in 1 Tag" : "in \(n) Tagen"
        case "en": return n == 1 ? "in 1 day" : "in \(n) days"
        default: return n == 1 ? "след 1 ден" : "след \(n) дни"
        }
    }

    private static let table: [String: (String, String)] = [
        "Начало": ("Start", "Home"),
        "Пари": ("Geld", "Money"),
        "Анализ": ("Analyse", "Analysis"),
        "Портфолио": ("Portfolio", "Portfolio"),
        "Дневник": ("Journal", "Journal"),
        "Сметки": ("Konten", "Accounts"),
        "Джобове": ("Töpfe", "Pots"),
        "Договори": ("Verträge", "Contracts"),
        "Бюджети": ("Budgets", "Budgets"),
        "Дългове": ("Schulden", "Debts"),
        "Биткойн": ("Bitcoin", "Bitcoin"),
        "Данъци": ("Steuern", "Taxes"),
        "В джоб": ("In Topf", "To pot"),
        "Отказ": ("Abbrechen", "Cancel"),
        "Невалиден адрес": ("Ungültige Adresse", "Invalid address"),
        "Таблото от Umbrel е спряно": ("Dashboard vom Umbrel ist deaktiviert", "Dashboard from Umbrel is turned off"),
        "Няма зададен адрес на Umbrel": ("Keine Umbrel-Adresse eingestellt", "No Umbrel address set"),
        "Не можах да запиша новото табло": ("Neues Dashboard konnte nicht gespeichert werden", "Couldn't save the new dashboard"),
        "Umbrel не върна таблото": ("Umbrel hat das Dashboard nicht geliefert", "Umbrel didn't return the dashboard"),
        "Umbrel не отговаря": ("Umbrel antwortet nicht", "Umbrel isn't responding"),
        "Разход": ("Ausgabe", "Expense"),
        "Приход": ("Einnahme", "Income"),
        "Трансфер": ("Überweisung", "Transfer"),
        "Нов запис": ("Neuer Eintrag", "New entry"),
        "Отключи финансите": ("Finanzen entsperren", "Unlock your finances"),
        "Финанси": ("Finanzen", "Finances"),
        "Отключи": ("Entsperren", "Unlock"),
        "свободни днес": ("heute frei", "free today"),
        "Нетно богатство": ("Nettovermögen", "Net worth"),
        "НЕТНО БОГАТСТВО": ("NETTOVERMÖGEN", "NET WORTH"),
        "⏳ Месеци живот": ("⏳ Monate Reserve", "⏳ Months of runway"),
        "💵 Само с кеш": ("💵 Nur Bargeld", "💵 Cash only"),
        "✅ Без данък": ("✅ Steuerfrei", "✅ Tax-free"),
        "🧾 Без данък": ("🧾 Steuerfrei", "🧾 Tax-free"),
        "Обновено": ("Aktualisiert", "Updated"),
        "Отвори Финанси на iPhone, за да дойдат данните.": ("Öffne Finanzen auf dem iPhone, damit die Daten ankommen.", "Open Finances on your iPhone to get the data."),
        "Отвори Финанси": ("Finanzen öffnen", "Open Finances"),
        "мес": ("Mon.", "mo"),
        "💳 Сметки": ("💳 Konten", "💳 Accounts"),
        "📈 Инвестиции": ("📈 Investitionen", "📈 Investments"),
        "Нетно богатство, месеци живот и данъчен срок.": ("Nettovermögen, Monate Reserve und Steuerfrist.", "Net worth, months of runway and tax holding period."),
    ]
}
