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
        "Адресът не е твоят сървър": ("Die Adresse ist nicht dein Server", "That address isn't your server"),
        "Версия": ("Version", "Version"),
        "Въведи кода, който показа install.sh на Umbrel.": ("Gib den Code ein, den install.sh auf dem Umbrel angezeigt hat.", "Enter the code install.sh showed on the Umbrel."),
        "Доверени устройства": ("Vertrauenswürdige Geräte", "Trusted devices"),
        "Довери се на": ("Vertrauen für", "Trust"),
        "Загубен телефон: на Umbrel пусни sudo docker exec finance python /app/server.py web-reset и регистрирай новия с кода.": ("Telefon verloren: auf dem Umbrel sudo docker exec finance python /app/server.py web-reset ausführen und das neue mit dem Code registrieren.", "Lost phone: on the Umbrel run sudo docker exec finance python /app/server.py web-reset and register the new one with the code."),
        "Затвори": ("Schließen", "Close"),
        "Заявката е пратена. Одобри я от доверено устройство.": ("Anfrage gesendet. Bestätige sie auf einem vertrauenswürdigen Gerät.", "Request sent. Approve it from a trusted device."),
        "Какво е новото": ("Was ist neu", "What's new"),
        "Маркер": ("Kennung", "Build"),
        "На Umbrel още няма одобрено табло — ползва се вграденото": ("Auf dem Umbrel gibt es noch kein freigegebenes Dashboard – das eingebaute wird verwendet", "There's no approved dashboard on the Umbrel yet – the built-in one is used"),
        "Не е одобрено": ("Nicht freigegeben", "Not approved"),
        "Не сега": ("Nicht jetzt", "Not now"),
        "Не": ("Nein", "No"),
        "Нов адрес на сървър": ("Neue Serveradresse", "New server address"),
        "Новата версия споменава адреси, които досега ги нямаше. Ако не знаеш защо — не одобрявай и питай.": ("Die neue Version nennt Adressen, die es bisher nicht gab. Wenn du nicht weißt warum – nicht freigeben und nachfragen.", "The new version mentions addresses that weren't there before. If you don't know why – don't approve, ask first."),
        "Нови адреси в кода": ("Neue Adressen im Code", "New addresses in the code"),
        "Ново табло от GitHub": ("Neues Dashboard von GitHub", "New dashboard from GitHub"),
        "Ново табло чака": ("Neues Dashboard wartet", "New dashboard waiting"),
        "Одобрено от": ("Freigegeben von", "Approved by"),
        "Одобри с Face ID": ("Mit Face ID freigeben", "Approve with Face ID"),
        "Достъп до ключовете на брокерите": ("Zugriff auf die Broker-Schlüssel", "Access to the broker keys"),
        "Код за други устройства": ("Code für andere Geräte", "Code for other devices"),
        "Одобри само ако отпечатъкът е същият като на другото устройство.": ("Nur freigeben, wenn der Fingerabdruck mit dem anderen Gerät übereinstimmt.", "Approve only if the fingerprint matches the other device."),
        "Одобри табло": ("Dashboard freigeben", "Approve dashboard"),
        "Одобри": ("Freigeben", "Approve"),
        "Отвори извън Финанси?": ("Außerhalb von Finanzen öffnen?", "Open outside Finances?"),
        "Отвори": ("Öffnen", "Open"),
        "Поискай достъп за това устройство": ("Zugang für dieses Gerät anfragen", "Request access for this device"),
        "Прегледай и одобри": ("Prüfen und freigeben", "Review and approve"),
        "Приеми новите ключове": ("Neue Schlüssel akzeptieren", "Accept the new keys"),
        "Размер": ("Größe", "Size"),
        "Разреши само ако това е твоят Umbrel (напр. през Tailscale).": ("Nur erlauben, wenn das dein Umbrel ist (z. B. über Tailscale).", "Allow only if this is your Umbrel (e.g. via Tailscale)."),
        "Разреши": ("Erlauben", "Allow"),
        "Регистрирай този iPhone": ("Dieses iPhone registrieren", "Register this iPhone"),
        "Само доверено устройство може да одобрява ново табло. Поискай достъп и го одобри от доверено.": ("Nur ein vertrauenswürdiges Gerät kann ein neues Dashboard freigeben. Frage Zugang an und bestätige ihn auf einem vertrauenswürdigen Gerät.", "Only a trusted device can approve a new dashboard. Request access and approve it from a trusted one."),
        "Само след одобрение таблото стига до телефоните на семейството.": ("Erst nach der Freigabe kommt das Dashboard auf die Telefone der Familie.", "Only after approval does the dashboard reach the family's phones."),
        "Статус": ("Status", "Status"),
        "Таблото е подписано": ("Dashboard ist signiert", "Dashboard is signed"),
        "Таблото иска да говори с:": ("Das Dashboard möchte sich verbinden mit:", "The dashboard wants to connect to:"),
        "Това устройство не може да пази ключ (няма Secure Enclave)": ("Dieses Gerät kann keinen Schlüssel speichern (kein Secure Enclave)", "This device can't hold a key (no Secure Enclave)"),
        "Това устройство одобрява таблото": ("Dieses Gerät gibt das Dashboard frei", "This device approves the dashboard"),
        "Това устройство": ("Dieses Gerät", "This device"),
        "Устройства искат достъп": ("Geräte möchten Zugang", "Devices requesting access"),
        "Чакащото табло се смени. Опитай пак.": ("Das wartende Dashboard hat sich geändert. Versuch es nochmal.", "The waiting dashboard changed. Try again."),
        "⚠️ Ключовете на Umbrel са сменени. Ако ти си ги нулирал през SSH, приеми ги. Ако не — не приемай и провери Umbrel.": ("⚠️ Die Schlüssel auf dem Umbrel wurden geändert. Wenn du sie per SSH zurückgesetzt hast, akzeptiere sie. Wenn nicht – nicht akzeptieren und den Umbrel prüfen.", "⚠️ The keys on the Umbrel have changed. If you reset them via SSH, accept them. If not – don't accept, check the Umbrel."),
        "⚠️ Таблото на Umbrel не е одобрено от доверено устройство": ("⚠️ Das Dashboard auf dem Umbrel ist nicht von einem vertrauenswürdigen Gerät freigegeben", "⚠️ The dashboard on the Umbrel isn't approved by a trusted device"),
        "✅ Този iPhone вече одобрява таблото": ("✅ Dieses iPhone gibt jetzt das Dashboard frei", "✅ This iPhone now approves the dashboard"),
        "🔐 Защита на таблото": ("🔐 Dashboard-Schutz", "🔐 Dashboard protection"),
    ]
}
