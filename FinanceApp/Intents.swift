import AppIntents

/// 3.16: собствено действие на „Финанси“ в „Бързи команди“.
///
/// В командата от „Споделяне“ на картите то стои на мястото на „Отвори URL“:
/// получава линка (или текст с линк), отваря „Финанси“ и показва „Цени наблизо“ около мястото.
/// Така не се минава през Safari и не зависи от друго приложение със същия адрес finansi://.
/// Линкът се разчита от страницата, както при finansi://ceni. Нищо не се пази.
struct PricesAroundLinkIntent: AppIntent {
    static let title: LocalizedStringResource = "Цени около линк"
    static let description = IntentDescription("Отваря „Финанси“ и показва цените на горивата около мястото от линк от Google Maps или Apple Карти.")
    static let openAppWhenRun: Bool = true

    @Parameter(title: "Линк")
    var link: String

    static var parameterSummary: some ParameterSummary {
        Summary("Цени около \(\.$link)")
    }

    @MainActor
    func perform() async throws -> some IntentResult {
        AppModel.shared.openShared(link)
        return .result()
    }
}
