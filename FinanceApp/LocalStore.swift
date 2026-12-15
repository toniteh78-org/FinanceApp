import Foundation

/// 📱 Режим „само телефон“ (Finance Dev): данните се пазят и във файл в приложението.
/// localStorage на WebKit може да бъде изчистен от iOS; файлът в Application Support — не.
enum LocalStore {
    static var enabled: Bool { (Bundle.main.object(forInfoDictionaryKey: "FinanceLocal") as? Bool) == true }

    private static var dir: URL {
        let d = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("FinanceData", isDirectory: true)
        try? FileManager.default.createDirectory(at: d, withIntermediateDirectories: true)
        return d
    }
    private static var file: URL { dir.appendingPathComponent("state.json") }
    private static var previous: URL { dir.appendingPathComponent("state.prev.json") }
    private static let queue = DispatchQueue(label: "finance.localstore")

    /// Записва {"saved":…, "state":{…}}. Пази и предишното копие.
    static func save(_ text: String) {
        guard enabled, let data = text.data(using: .utf8),
              let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              obj["state"] is [String: Any] else { return }
        queue.async {
            let fm = FileManager.default
            if fm.fileExists(atPath: file.path) {
                try? fm.removeItem(at: previous)
                try? fm.copyItem(at: file, to: previous)
            }
            try? data.write(to: file, options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])
            ICloudBackup.changed()
        }
    }

    /// Последно записаните данни (за бекъпа в iCloud)
    static func currentData() -> Data? {
        queue.sync {
            for url in [file, previous] {
                if let d = try? Data(contentsOf: url), (try? JSONSerialization.jsonObject(with: d)) != nil { return d }
            }
            return nil
        }
    }

    /// Скрипт за страницата: window.FINANCE_PERSISTED = {...}
    static func injectScript() -> String {
        for url in [file, previous] {
            guard let data = try? Data(contentsOf: url),
                  (try? JSONSerialization.jsonObject(with: data)) != nil,
                  let text = String(data: data, encoding: .utf8) else { continue }
            // JSON е валиден JavaScript; U+2028/2029 се екранират за по-стари двигатели
            let safe = text.replacingOccurrences(of: "\u{2028}", with: "\\u2028").replacingOccurrences(of: "\u{2029}", with: "\\u2029")
            return "window.FINANCE_PERSISTED = " + safe + ";"
        }
        return ""
    }
}
