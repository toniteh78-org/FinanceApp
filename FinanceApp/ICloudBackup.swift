import Foundation
import CryptoKit
import Security
import UIKit

/// ☁️ Шифрован бекъп в iCloud Drive (Finance Dev, режим „само телефон“).
///
/// - Файловете са в скритата папка на приложението в iCloud Drive (не се виждат във „Файлове“).
/// - Всеки файл е шифрован с AES-256-GCM. Ключът е в iCloud Keychain (синхронизиран, шифрован от Apple
///   от край до край), затова нов iPhone със същия Apple ID може да го отвори, а Apple — не.
/// - latest.fbk = последното състояние; ГГГГ-ММ-ДД.fbk = по едно копие на ден, пазят се 30 дни.
enum ICloudBackup {
    static var containerID: String? { Bundle.main.object(forInfoDictionaryKey: "ICloudContainer") as? String }
    static var supported: Bool { LocalStore.enabled && containerID != nil }

    private static let offKey = "icloudBackupOff", lastKey = "icloudBackupLast", errKey = "icloudBackupError"
    static var isOn: Bool { !UserDefaults.standard.bool(forKey: offKey) }

    private static let queue = DispatchQueue(label: "finance.icloud", qos: .utility)
    private static var pendingWork: DispatchWorkItem?
    private static var observer: NSObjectProtocol?
    private static let magic = Data("FBK1".utf8)
    private static let keepDays = 30

    // MARK: Начало

    @MainActor
    static func start() {
        guard supported, observer == nil else { return }
        // при излизане от приложението — веднага, ако има чакащ бекъп
        observer = NotificationCenter.default.addObserver(forName: UIApplication.didEnterBackgroundNotification,
                                                          object: nil, queue: .main) { _ in
            MainActor.assumeIsolated { flushNow() }
        }
    }

    /// LocalStore току-що записа данните → бекъп след 15 сек (поредица от промени = един бекъп)
    static func changed() {
        guard supported, isOn else { return }
        queue.async {
            pendingWork?.cancel()
            let w = DispatchWorkItem { run() }
            pendingWork = w
            queue.asyncAfter(deadline: .now() + 15, execute: w)
        }
    }

    private final class BgTask: @unchecked Sendable { var id = UIBackgroundTaskIdentifier.invalid }

    @MainActor
    private static func flushNow() {
        guard supported, isOn else { return }
        let bg = BgTask()
        bg.id = UIApplication.shared.beginBackgroundTask {
            UIApplication.shared.endBackgroundTask(bg.id); bg.id = .invalid
        }
        queue.async {
            if let w = pendingWork, !w.isCancelled { w.cancel(); pendingWork = nil; run() }
            Task { @MainActor in
                if bg.id != .invalid { UIApplication.shared.endBackgroundTask(bg.id); bg.id = .invalid }
            }
        }
    }

    // MARK: Папка в iCloud

    /// Само извън главната нишка (Apple: може да отнеме време)
    private static func folder() -> URL? {
        guard let base = FileManager.default.url(forUbiquityContainerIdentifier: containerID) else { return nil }
        let d = base.appendingPathComponent("Backups", isDirectory: true)
        try? FileManager.default.createDirectory(at: d, withIntermediateDirectories: true)
        return d
    }

    /// Имената на бекъпите (и тези, които още не са свалени на този телефон)
    private static func entries(in dir: URL) -> [(name: String, url: URL)] {
        let names = (try? FileManager.default.contentsOfDirectory(atPath: dir.path)) ?? []
        var seen = Set<String>(), out: [(name: String, url: URL)] = []
        for raw in names {
            var n = raw
            if n.hasPrefix("."), n.hasSuffix(".icloud") { n = String(n.dropFirst().dropLast(7)) }
            guard n.hasSuffix(".fbk"), !seen.contains(n) else { continue }
            seen.insert(n)
            out.append((name: n, url: dir.appendingPathComponent(n)))
        }
        return out.sorted { $0.name > $1.name }
    }

    // MARK: Ключ (iCloud Keychain)

    private static let service = "FinanceApp", account = "financeapp.backup.key"

    private static func loadKey() -> SymmetricKey? {
        let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                kSecAttrAccount as String: account, kSecAttrSynchronizable as String: kCFBooleanTrue!,
                                kSecReturnData as String: true]
        var out: CFTypeRef?
        guard SecItemCopyMatching(q as CFDictionary, &out) == errSecSuccess, let d = out as? Data, d.count == 32 else { return nil }
        return SymmetricKey(data: d)
    }

    private static func createKey() -> SymmetricKey? {
        let k = SymmetricKey(size: .bits256)
        let raw = k.withUnsafeBytes { Data($0) }
        let add: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                  kSecAttrAccount as String: account, kSecAttrSynchronizable as String: kCFBooleanTrue!,
                                  kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlock,
                                  kSecValueData as String: raw]
        let st = SecItemAdd(add as CFDictionary, nil)
        if st == errSecDuplicateItem { return loadKey() }
        return st == errSecSuccess ? k : nil
    }

    private static func keyId(_ k: SymmetricKey) -> Data {
        Data(SHA256.hash(data: k.withUnsafeBytes { Data($0) }).prefix(8))
    }

    // MARK: Запис

    private static func run() {
        pendingWork = nil
        guard isOn else { return }
        guard let dir = folder() else { return fail("noicloud") }
        guard let plain = LocalStore.currentData() else { return }
        var key = loadKey()
        if key == nil {
            // На нов телефон ключът може още да не е дошъл от iCloud Keychain.
            // Ако вече има бекъпи — не правим нов ключ (иначе старите стават нечетими).
            // Започване наново с нов ключ: само ръчно („startOver“).
            if !entries(in: dir).isEmpty { return fail("waitkey") }
            key = createKey()
        }
        guard let k = key else { return fail("keychain") }
        guard let packed = try? (plain as NSData).compressed(using: .zlib) as Data,
              let sealed = try? AES.GCM.seal(packed, using: k).combined else { return fail("crypto") }
        let blob = magic + keyId(k) + sealed

        let day = DateFormatter()
        day.calendar = Calendar(identifier: .gregorian); day.locale = Locale(identifier: "en_US_POSIX"); day.dateFormat = "yyyy-MM-dd"
        let today = day.string(from: Date())
        for name in ["latest.fbk", "\(today).fbk"] {
            guard write(blob, to: dir.appendingPathComponent(name)) else { return fail("write") }
        }
        prune(dir, today: today, fmt: day)
        UserDefaults.standard.set(Date().timeIntervalSince1970, forKey: lastKey)
        UserDefaults.standard.removeObject(forKey: errKey)
    }

    private static func write(_ data: Data, to url: URL) -> Bool {
        var ok = false, err: NSError?
        NSFileCoordinator().coordinate(writingItemAt: url, options: .forReplacing, error: &err) { u in
            ok = (try? data.write(to: u, options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])) != nil
        }
        return ok && err == nil
    }

    private static func prune(_ dir: URL, today: String, fmt: DateFormatter) {
        guard let limit = Calendar(identifier: .gregorian).date(byAdding: .day, value: -keepDays, to: Date()) else { return }
        let cut = fmt.string(from: limit)
        for e in entries(in: dir) where e.name != "latest.fbk" && String(e.name.dropLast(4)) < cut {
            var err: NSError?
            NSFileCoordinator().coordinate(writingItemAt: e.url, options: .forDeleting, error: &err) { u in
                try? FileManager.default.removeItem(at: u)
            }
        }
    }

    private static func fail(_ code: String) { UserDefaults.standard.set(code, forKey: errKey) }

    // MARK: Връзка със страницата

    /// Състояние за страницата (JSON обект като текст)
    static func status(_ done: @escaping (String) -> Void) {
        queue.async {
            var o: [String: Any] = ["supported": supported, "on": isOn]
            let dir = supported ? folder() : nil
            o["icloud"] = dir != nil
            o["key"] = loadKey() != nil
            if let t = UserDefaults.standard.object(forKey: lastKey) as? Double { o["last"] = t * 1000 }
            if let e = UserDefaults.standard.string(forKey: errKey) { o["error"] = e }
            if let dir {
                o["files"] = entries(in: dir).map { e -> [String: Any] in
                    var f: [String: Any] = ["name": e.name, "local": FileManager.default.fileExists(atPath: e.url.path)]
                    if let v = try? e.url.resourceValues(forKeys: [.fileSizeKey, .contentModificationDateKey]) {
                        if let s = v.fileSize { f["size"] = s }
                        if let d = v.contentModificationDate { f["date"] = d.timeIntervalSince1970 * 1000 }
                    }
                    return f
                }
            }
            let data = (try? JSONSerialization.data(withJSONObject: o)) ?? Data("{}".utf8)
            let text = String(data: data, encoding: .utf8) ?? "{}"
            DispatchQueue.main.async { done(text) }
        }
    }

    static func setOn(_ on: Bool) {
        UserDefaults.standard.set(!on, forKey: offKey)
        if on { backupNow { _ in } }
    }

    static func backupNow(_ done: @escaping (Bool) -> Void) {
        guard supported else { return done(false) }
        queue.async {
            pendingWork?.cancel()
            UserDefaults.standard.removeObject(forKey: errKey)
            run()
            let ok = UserDefaults.standard.string(forKey: errKey) == nil
            DispatchQueue.main.async { done(ok) }
        }
    }

    /// Чете и разшифрова бекъп. Връща текста {"saved":…,"state":{…}} или код на грешка.
    struct Fail: Error { let code: String }

    static func restore(_ name: String, _ finish: @escaping (Result<String, Error>) -> Void) {
        let done: (Result<String, Error>) -> Void = { r in DispatchQueue.main.async { finish(r) } }
        queue.async {
            guard name.range(of: #"^[0-9a-z-]+\.fbk$"#, options: .regularExpression) != nil, let dir = folder() else {
                return done(.failure(Fail(code: "noicloud")))
            }
            let url = dir.appendingPathComponent(name)
            // на нов телефон файлът може още да е само в iCloud → сваляме го (до 60 сек)
            if !FileManager.default.fileExists(atPath: url.path) || isCloudOnly(url) {
                try? FileManager.default.startDownloadingUbiquitousItem(at: url)
                for _ in 0..<120 where !FileManager.default.fileExists(atPath: url.path) || isCloudOnly(url) {
                    Thread.sleep(forTimeInterval: 0.5)
                }
            }
            var raw: Data?, err: NSError?
            NSFileCoordinator().coordinate(readingItemAt: url, options: [], error: &err) { u in raw = try? Data(contentsOf: u) }
            guard let blob = raw, blob.count > 12, blob.prefix(4) == magic else { return done(.failure(Fail(code: "download"))) }
            guard let key = loadKey() else { return done(.failure(Fail(code: "waitkey"))) }
            guard blob.subdata(in: 4..<12) == keyId(key) else { return done(.failure(Fail(code: "otherkey"))) }
            guard let box = try? AES.GCM.SealedBox(combined: blob.subdata(in: 12..<blob.count)),
                  let packed = try? AES.GCM.open(box, using: key),
                  let plain = try? (packed as NSData).decompressed(using: .zlib) as Data,
                  let obj = try? JSONSerialization.jsonObject(with: plain) as? [String: Any], obj["state"] is [String: Any],
                  let text = String(data: plain, encoding: .utf8) else { return done(.failure(Fail(code: "crypto"))) }
            done(.success(text))
        }
    }

    private static func isCloudOnly(_ url: URL) -> Bool {
        let v = try? url.resourceValues(forKeys: [.ubiquitousItemDownloadingStatusKey])
        return v?.ubiquitousItemDownloadingStatus == .notDownloaded
    }

    // MARK: Бележки (снимки и PDF) в iCloud — същият ключ, отделна папка

    private static let rcMagic = Data("FBR1".utf8)

    private static func receiptsFolder() -> URL? {
        guard let base = FileManager.default.url(forUbiquityContainerIdentifier: containerID) else { return nil }
        let d = base.appendingPathComponent("Receipts", isDirectory: true)
        try? FileManager.default.createDirectory(at: d, withIntermediateDirectories: true)
        return d
    }

    /// Ключът за запис: съществуващият, или нов — само ако още няма никакви бекъпи
    private static func writeKey() -> SymmetricKey? {
        if let k = loadKey() { return k }
        guard let b = folder(), entries(in: b).isEmpty else { return nil }
        return createKey()
    }

    /// Шифрова и качва (на фон). kind: "jpg" или "pdf"
    static func putReceipt(_ tx: String, _ data: Data, kind: String) {
        guard supported, isOn else { return }
        queue.async {
            guard let dir = receiptsFolder(), let key = writeKey() else { return }
            let payload = Data([kind == "pdf" ? 1 : 0]) + data
            guard let sealed = try? AES.GCM.seal(payload, using: key).combined else { return }
            _ = write(rcMagic + keyId(key) + sealed, to: dir.appendingPathComponent(tx + ".fbr"))
        }
    }

    /// Сваля и разшифрова (на нов телефон, ако я няма тук)
    static func getReceipt(_ tx: String) -> (Data, String)? {
        guard supported, let dir = receiptsFolder(), let key = loadKey() else { return nil }
        let url = dir.appendingPathComponent(tx + ".fbr")
        if !FileManager.default.fileExists(atPath: url.path) || isCloudOnly(url) {
            try? FileManager.default.startDownloadingUbiquitousItem(at: url)
            for _ in 0..<40 where !FileManager.default.fileExists(atPath: url.path) || isCloudOnly(url) {
                Thread.sleep(forTimeInterval: 0.5)
            }
        }
        var raw: Data?, err: NSError?
        NSFileCoordinator().coordinate(readingItemAt: url, options: [], error: &err) { u in raw = try? Data(contentsOf: u) }
        guard let blob = raw, blob.count > 12, blob.prefix(4) == rcMagic, blob.subdata(in: 4..<12) == keyId(key),
              let box = try? AES.GCM.SealedBox(combined: blob.subdata(in: 12..<blob.count)),
              let payload = try? AES.GCM.open(box, using: key), payload.count > 1 else { return nil }
        return (payload.subdata(in: 1..<payload.count), payload[payload.startIndex] == 1 ? "pdf" : "jpg")
    }

    static func deleteReceipt(_ tx: String) {
        guard supported else { return }
        queue.async {
            guard let dir = receiptsFolder() else { return }
            let url = dir.appendingPathComponent(tx + ".fbr")
            var err: NSError?
            NSFileCoordinator().coordinate(writingItemAt: url, options: .forDeleting, error: &err) { u in
                try? FileManager.default.removeItem(at: u)
            }
        }
    }

    /// Кодът на грешка за страницата
    static func code(_ e: Error) -> String { (e as? Fail)?.code ?? "crypto" }

    /// Ключът е изгубен завинаги (напр. iCloud Keychain е бил изключен на стария телефон):
    /// изтрива старите бекъпи, прави нов ключ и нов бекъп. Само по изричен избор.
    static func startOver(_ done: @escaping (Bool) -> Void) {
        guard supported else { return done(false) }
        queue.async {
            guard let dir = folder() else { return DispatchQueue.main.async { done(false) } }
            for e in entries(in: dir) {
                var err: NSError?
                NSFileCoordinator().coordinate(writingItemAt: e.url, options: .forDeleting, error: &err) { u in
                    try? FileManager.default.removeItem(at: u)
                }
            }
            UserDefaults.standard.removeObject(forKey: errKey)
            run()
            let ok = UserDefaults.standard.string(forKey: errKey) == nil
            DispatchQueue.main.async { done(ok) }
        }
    }
}
