import Foundation

/// Откъде идва таблото: вграденото в приложението или по-новото от Umbrel.
///
/// Приложението сваля index.html от твоите сървъри (адресите ги дава самата страница)
/// и го пази локално. При следващо отваряне ползва по-новото от двете — по маркера
/// <meta name="finance-build" content="ГГГГММДДЧЧММ">. Ако нещо се обърка, връща вграденото.
enum WebSource {
    private static let serversKey = "webServers"
    private static let disabledKey = "webRemoteDisabled2"
    private static let checkedKey = "webLastCheck"

    static var bundleDir: URL? {
        Bundle.main.url(forResource: "index", withExtension: "html", subdirectory: "Web")?.deletingLastPathComponent()
    }

    static var cacheDir: URL {
        FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("WebCache", isDirectory: true)
    }

    private static var cachedIndex: URL { cacheDir.appendingPathComponent("index.html") }

    /// Маркерът на версията в страницата
    static func build(of html: String) -> String? {
        guard let r = html.range(of: #"name="finance-build" content="(\d{8,14})""#, options: .regularExpression) else { return nil }
        let digits = html[r].filter(\.isNumber)
        return digits.isEmpty ? nil : String(digits)
    }

    private static func build(at url: URL?) -> String? {
        guard let url, let html = try? String(contentsOf: url, encoding: .utf8) else { return nil }
        return build(of: html)
    }

    static var remoteDisabled: Bool { UserDefaults.standard.bool(forKey: disabledKey) }

    /// Какво стана при последната проверка (показва се при „провери“)
    static var lastStatus = ""

    /// „Провери“ на ръка: пускаме Umbrel-режима отново, ако е бил спрян
    static func enable() { UserDefaults.standard.set(false, forKey: disabledKey) }

    /// Коя страница да се зареди сега: (файл, папка с достъп, от Umbrel ли е)
    static func page() -> (URL, URL, Bool)? {
        guard let dir = bundleDir else { return nil }
        let bundled = dir.appendingPathComponent("index.html")
        if !remoteDisabled,
           let cached = build(at: cachedIndex), let own = build(at: bundled), cached > own {
            return (cachedIndex, cacheDir, true)
        }
        return (bundled, dir, false)
    }

    /// Страницата казва кои са твоите сървъри (вкъщи / Tailscale)
    static func setServers(_ list: [String]) {
        let clean = list.compactMap { s -> String? in
            let t = s.trimmingCharacters(in: .whitespaces)
            guard let u = URL(string: t), let scheme = u.scheme?.lowercased(), scheme == "http" || scheme == "https", u.host != nil else { return nil }
            return t.hasSuffix("/") ? String(t.dropLast()) : t
        }
        UserDefaults.standard.set(clean, forKey: serversKey)
    }

    /// Нещо се счупи с изтеглената страница → махаме я
    static func drop(disable: Bool = false) {
        try? FileManager.default.removeItem(at: cacheDir)
        if disable { UserDefaults.standard.set(true, forKey: disabledKey) }
    }

    /// Проверява Umbrel за по-ново табло. Връща true, ако е изтеглено ново.
    static func refresh(force: Bool = false) async -> Bool {
        if force { enable() }
        guard !remoteDisabled else { lastStatus = L10n.t("Таблото от Umbrel е спряно"); return false }
        let now = Date().timeIntervalSince1970
        // при всяко отваряне, но не по-често от веднъж на 30 сек
        if !force, now - UserDefaults.standard.double(forKey: checkedKey) < 30 { return false }
        UserDefaults.standard.set(now, forKey: checkedKey)

        let servers = UserDefaults.standard.stringArray(forKey: serversKey) ?? []
        if servers.isEmpty { lastStatus = L10n.t("Няма зададен адрес на Umbrel"); return false }
        let current = max(build(at: bundleDir?.appendingPathComponent("index.html")) ?? "", build(at: cachedIndex) ?? "")
        var answered = false
        for base in servers {
            guard let url = URL(string: base + "/") else { continue }
            var req = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 6)
            req.httpMethod = "GET"
            guard let result = try? await URLSession.shared.data(for: req) else { continue }
            let data = result.0, resp = result.1
            answered = true
            guard (resp as? HTTPURLResponse)?.statusCode == 200,
                  data.count < 8_000_000,
                  let html = String(data: data, encoding: .utf8),
                  html.contains("FINANCE_APP"),
                  let b = build(of: html) else { continue }
            if b <= current { lastStatus = ""; return false }
            if save(html) { lastStatus = ""; return true }
            lastStatus = L10n.t("Не можах да запиша новото табло")
            return false
        }
        lastStatus = answered ? L10n.t("Umbrel не върна таблото") : L10n.t("Umbrel не отговаря")
        return false
    }

    /// Записва страницата до копие на вградените файлове (Chart.js и др.)
    private static func save(_ html: String) -> Bool {
        guard let dir = bundleDir else { return false }
        let fm = FileManager.default
        let tmp = cacheDir.deletingLastPathComponent().appendingPathComponent("WebCache.tmp", isDirectory: true)
        try? fm.removeItem(at: tmp)
        do {
            try fm.createDirectory(at: tmp, withIntermediateDirectories: true)
            for name in try fm.contentsOfDirectory(atPath: dir.path) where name != "index.html" {
                try fm.copyItem(at: dir.appendingPathComponent(name), to: tmp.appendingPathComponent(name))
            }
            var page = html
            if fm.fileExists(atPath: tmp.appendingPathComponent("chart.umd.js").path) {
                page = page.replacingOccurrences(of: "src=\"https://cdn.jsdelivr.net/npm/chart.js\"", with: "src=\"chart.umd.js\"")
            }
            try page.write(to: tmp.appendingPathComponent("index.html"), atomically: true, encoding: .utf8)
            try? fm.removeItem(at: cacheDir)
            try fm.moveItem(at: tmp, to: cacheDir)
            return true
        } catch {
            try? fm.removeItem(at: tmp)
            return false
        }
    }
}
