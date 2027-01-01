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
        "Тук ще се появят честите ти разходи.": ("Hier erscheinen deine häufigen Ausgaben.", "Your frequent expenses will appear here."),
        "Напред": ("Weiter", "Next"), "Назад": ("Zurück", "Back"), "Отмени": ("Rückgängig", "Undo"), "Нов разход": ("Neue Ausgabe", "New expense"),
        "Един клик": ("Ein Tipp", "One tap"), "От коя сметка": ("Von welchem Konto", "From which account"),
        "Добави": ("Hinzufügen", "Add"), "Пратено": ("Gesendet", "Sent"), "Записано": ("Gespeichert", "Saved"), "Бързо · един клик": ("Schnell · ein Tipp", "Quick · one tap"), "Пак": ("Nochmal", "Again"), "Напиши сума": ("Betrag eingeben", "Enter amount"), "Без категория": ("Ohne Kategorie", "No category"), "за какво": ("wofür", "for what"), "Добави активи в приложението на iPhone.": ("Füge Anlagen in der iPhone-App hinzu.", "Add assets in the iPhone app."), "печалба": ("Gewinn", "profit"), "Имаш": ("Du hast", "You hold"), "Без данък": ("Steuerfrei", "Tax-free"), "сега": ("jetzt", "now"),
        "Сума": ("Betrag", "Amount"), "Категория": ("Kategorie", "Category"), "корона": ("Krone", "crown"), "Кажи": ("Sag", "Say"), "Още": ("Mehr", "More"), "Пратено към iPhone": ("An iPhone gesendet", "Sent to iPhone"), "Готово": ("Fertig", "Done"),
        "🎙 Кажи: 23,40 Лидл с картата": ("🎙 Sag: 23,40 Lidl mit Karte", "🎙 Say: 23.40 Lidl by card"),
        "Тази седмица": ("Diese Woche", "This week"), "Сатоши": ("Satoshi", "Satoshi"),
        "Начало": ("Start", "Home"),
        "днес": ("heute", "today"), "утре": ("morgen", "tomorrow"), "Днес можеш": ("Heute frei", "Today left"),
        "до утре": ("bis morgen", "until tomorrow"), "СЛЕДВАЩО": ("NÄCHSTE", "NEXT"), "липсват": ("fehlen", "missing"),
        "Месец": ("Monat", "Month"), "тап = запис": ("tippen = Eintrag", "tap = add"),
        "ФИНАНСИ": ("FINANZEN", "FINANCES"), "Дължат ти": ("Man schuldet dir", "You are owed"),
        "Нетно": ("Netto", "Net"), "Други": ("Andere", "Other"), "Насочи камерата към QR кода на другия телефон": ("Kamera auf den QR-Code des anderen Handys richten", "Point the camera at the other phone's QR code"),
        "Днес можеш, бърз запис, бюджети, следващо плащане и сатоши.": ("Heute frei, schneller Eintrag, Budgets, nächste Zahlung und Sats.", "Today left, quick add, budgets, next payment and sats."),
        "Пари": ("Geld", "Money"),
        "Анализ": ("Analyse", "Analysis"),
        "Портфолио": ("Portfolio", "Portfolio"),
        "1 ден": ("1 Tag", "1 day"), "3 дни": ("3 Tage", "3 days"), "7 дни": ("7 Tage", "7 days"), "Изключи": ("Ausschalten", "Turn off"),
        "Спри паузата": ("Pause beenden", "End the break"), "Още съм в пауза": ("Noch Pause", "Still on a break"),
        "няма цена": ("kein Preis", "no price"), "Откъде": ("Von Konto", "From"), "Без": ("Ohne", "None"), "Активи": ("Anlagen", "Assets"), "актив": ("Anlage", "asset"), "актива": ("Anlagen", "assets"), "Цена": ("Preis", "Price"), "Кажи сума и за какво": ("Sag Betrag und wofür", "Say amount and what for"),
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
        "Не можах да запиша новото табло": ("Neues Dashboard konnte nicht gespeichert werden", "Couldn't save the new dashboard"),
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
        "Адресът не е позволен": ("Die Adresse ist nicht erlaubt", "That address isn't allowed"),
        "Версия": ("Version", "Version"),
        "Доверени устройства": ("Vertrauenswürdige Geräte", "Trusted devices"),
        "Довери се на": ("Vertrauen für", "Trust"),
        "Затвори": ("Schließen", "Close"),
        "Заявката е пратена. Одобри я от доверено устройство.": ("Anfrage gesendet. Bestätige sie auf einem vertrauenswürdigen Gerät.", "Request sent. Approve it from a trusted device."),
        "Какво е новото": ("Was ist neu", "What's new"),
        "Маркер": ("Kennung", "Build"),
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
        "✅ Този iPhone вече одобрява таблото": ("✅ Dieses iPhone gibt jetzt das Dashboard frei", "✅ This iPhone now approves the dashboard"),
        "🔐 Защита на таблото": ("🔐 Dashboard-Schutz", "🔐 Dashboard protection"),
    ]
}
