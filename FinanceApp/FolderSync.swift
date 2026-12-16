import Foundation
import WebKit
import CryptoKit
import Security
import LocalAuthentication
import UIKit
import UniformTypeIdentifiers

/// 🔄 Синхронизация през папка по избор (стъпка 31.1).
///
/// - Папката се избира през системния прозорец „Файлове“: iCloud Drive, Google Drive, OneDrive, Dropbox…
///   Без вход в Google/Microsoft — системата дава достъп само до тази папка (security-scoped bookmark).
/// - В нея: FinanceSync/vault.json (кой ключ) и FinanceSync/data.fsync (данните, шифровани AES-256-GCM).
/// - Ключът е общ за всички устройства на човека: пази се в iCloud Keychain (за другите Apple устройства),
///   а за компютър/Android се пренася с „код за други устройства“ (показва се само след Face ID).
/// - Сливането (запис по запис) прави страницата; тук е само четене/запис/шифроване.
enum FolderSync {
    private static let bookmarkKey = "fsyncBookmark", nameKey = "fsyncFolderName"
    private static let service = "FinanceApp", account = "financeapp.sync.key"
    private static let magic = Data("FSY1".utf8)
    private static let queue = DispatchQueue(label: "finance.fsync", qos: .userInitiated)

    struct Fail: Error { let code: String }
    static func code(_ e: Error) -> String { (e as? Fail)?.code ?? "io" }

    // MARK: Ключ

    private static func loadKey() -> SymmetricKey? {
        let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                kSecAttrAccount as String: account, kSecAttrSynchronizable as String: kSecAttrSynchronizableAny,
                                kSecReturnData as String: true]
        var out: CFTypeRef?
        guard SecItemCopyMatching(q as CFDictionary, &out) == errSecSuccess, let d = out as? Data, d.count == 32 else { return nil }
        return SymmetricKey(data: d)
    }

    private static func storeKey(_ raw: Data) -> Bool {
        let del: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                  kSecAttrAccount as String: account, kSecAttrSynchronizable as String: kSecAttrSynchronizableAny]
        SecItemDelete(del as CFDictionary)
        let add: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                  kSecAttrAccount as String: account, kSecAttrSynchronizable as String: kCFBooleanTrue!,
                                  kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlock, kSecValueData as String: raw]
        return SecItemAdd(add as CFDictionary, nil) == errSecSuccess
    }

    private static func keyId(_ k: SymmetricKey) -> String {
        SHA256.hash(data: k.withUnsafeBytes { Data($0) }).prefix(4).map { String(format: "%02x", $0) }.joined()
    }

    // Код за други устройства: 32 байта в base32 (без объркващи знаци), по 4 знака с тирета
    private static let b32 = Array("ABCDEFGHJKLMNPQRSTUVWXYZ23456789")
    static func encode(_ d: Data) -> String {
        var bits = 0, value = 0, out = ""
        for byte in d { value = (value << 8) | Int(byte); bits += 8
            while bits >= 5 { out.append(b32[(value >> (bits - 5)) & 31]); bits -= 5 } }
        if bits > 0 { out.append(b32[(value << (5 - bits)) & 31]) }
        return stride(from: 0, to: out.count, by: 4).map { i in
            String(out[out.index(out.startIndex, offsetBy: i)..<out.index(out.startIndex, offsetBy: min(i + 4, out.count))])
        }.joined(separator: "-")
    }
    static func decode(_ s: String) -> Data? {
        var bits = 0, value = 0, out = Data()
        for ch in s.uppercased() where ch != "-" && ch != " " {
            guard let i = b32.firstIndex(of: ch) else { return nil }
            value = (value << 5) | i; bits += 5
            if bits >= 8 { out.append(UInt8((value >> (bits - 8)) & 255)); bits -= 8 }
        }
        return out.count == 32 ? out : nil
    }

    // MARK: Папката

    static var hasFolder: Bool { UserDefaults.standard.data(forKey: bookmarkKey) != nil }
    static var folderName: String { UserDefaults.standard.string(forKey: nameKey) ?? "" }

    static func setFolder(_ url: URL) -> Bool {
        guard url.startAccessingSecurityScopedResource() else { return false }
        defer { url.stopAccessingSecurityScopedResource() }
        guard let bm = try? url.bookmarkData(options: [], includingResourceValuesForKeys: nil, relativeTo: nil) else { return false }
        UserDefaults.standard.set(bm, forKey: bookmarkKey)
        UserDefaults.standard.set(url.lastPathComponent, forKey: nameKey)
        return true
    }

    static func forget() {
        UserDefaults.standard.removeObject(forKey: bookmarkKey)
        UserDefaults.standard.removeObject(forKey: nameKey)
    }

    /// Работи вътре в избраната папка (достъпът се отваря и затваря тук)
    private static func withFolder<T>(_ body: (URL) throws -> T) throws -> T {
        guard let bm = UserDefaults.standard.data(forKey: bookmarkKey) else { throw Fail(code: "nofolder") }
        var stale = false
        guard let url = try? URL(resolvingBookmarkData: bm, options: [], relativeTo: nil, bookmarkDataIsStale: &stale) else { throw Fail(code: "folder") }
        guard url.startAccessingSecurityScopedResource() else { throw Fail(code: "folder") }
        defer { url.stopAccessingSecurityScopedResource() }
        if stale, let fresh = try? url.bookmarkData(options: [], includingResourceValuesForKeys: nil, relativeTo: nil) {
            UserDefaults.standard.set(fresh, forKey: bookmarkKey)
        }
        let dir = url.appendingPathComponent("FinanceSync", isDirectory: true)
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return try body(dir)
    }

    private static func readFile(_ url: URL) -> Data? {
        var out: Data?, err: NSError?
        NSFileCoordinator().coordinate(readingItemAt: url, options: [], error: &err) { u in out = try? Data(contentsOf: u) }
        return out
    }
    private static func writeFile(_ data: Data, _ url: URL) throws {
        var ok = false, err: NSError?
        NSFileCoordinator().coordinate(writingItemAt: url, options: .forReplacing, error: &err) { u in
            ok = (try? data.write(to: u, options: .atomic)) != nil
        }
        if !ok || err != nil { throw Fail(code: "write") }
    }

    private static func vaultId(_ dir: URL) -> String? {
        guard let d = readFile(dir.appendingPathComponent("vault.json")),
              let o = try? JSONSerialization.jsonObject(with: d) as? [String: Any] else { return nil }
        return o["keyId"] as? String
    }

    // MARK: Действия (извън главната нишка)

    static func status() -> [String: Any] {
        var o: [String: Any] = ["folder": hasFolder, "name": folderName, "key": loadKey() != nil]
        if hasFolder, let r = try? withFolder({ dir -> [String: Any] in
            var x: [String: Any] = [:]
            if let v = vaultId(dir) { x["vault"] = v }
            if let a = try? FileManager.default.attributesOfItem(atPath: dir.appendingPathComponent("data.fsync").path),
               let m = a[.modificationDate] as? Date { x["remoteAt"] = m.timeIntervalSince1970 * 1000 }
            return x
        }) { o.merge(r) { $1 } }
        if let k = loadKey() { o["keyId"] = keyId(k) }
        if let v = o["vault"] as? String, let k = o["keyId"] as? String, v != k { o["mismatch"] = true }
        return o
    }

    /// Първо свързване: ако в папката няма данни → нов ключ (ако нямаме) и vault.json.
    /// Ако има данни с друг ключ → трябва кодът от другото устройство.
    static func prepare() throws {
        try withFolder { dir in
            let vault = vaultId(dir)
            if let k = loadKey() {
                if let vault, vault != keyId(k) { throw Fail(code: "needkey") }
                if vault == nil { try writeFile(try JSONSerialization.data(withJSONObject: ["v": 1, "keyId": keyId(k)]), dir.appendingPathComponent("vault.json")) }
                return
            }
            if vault != nil { throw Fail(code: "needkey") }
            let raw = SymmetricKey(size: .bits256).withUnsafeBytes { Data($0) }
            guard storeKey(raw) else { throw Fail(code: "keychain") }
            try writeFile(try JSONSerialization.data(withJSONObject: ["v": 1, "keyId": keyId(SymmetricKey(data: raw))]), dir.appendingPathComponent("vault.json"))
        }
    }

    /// Данните в папката (разшифровани) или nil, ако още няма
    static func read() throws -> String? {
        guard let key = loadKey() else { throw Fail(code: "needkey") }
        return try withFolder { dir in
            let url = dir.appendingPathComponent("data.fsync")
            guard FileManager.default.fileExists(atPath: url.path) || vaultId(dir) != nil else { return nil }
            guard let blob = readFile(url) else { return nil }
            guard blob.count > 12, blob.prefix(4) == magic else { throw Fail(code: "format") }
            guard String(data: blob.subdata(in: 4..<12), encoding: .utf8) == keyId(key) else { throw Fail(code: "needkey") }
            guard let box = try? AES.GCM.SealedBox(combined: blob.subdata(in: 12..<blob.count)),
                  let packed = try? AES.GCM.open(box, using: key),
                  let plain = try? (packed as NSData).decompressed(using: .zlib) as Data,
                  let text = String(data: plain, encoding: .utf8) else { throw Fail(code: "crypto") }
            return text
        }
    }

    static func write(_ text: String) throws {
        guard let key = loadKey() else { throw Fail(code: "needkey") }
        try withFolder { dir in
            if let v = vaultId(dir), v != keyId(key) { throw Fail(code: "needkey") }
            guard let packed = try? (Data(text.utf8) as NSData).compressed(using: .zlib) as Data,
                  let sealed = try? AES.GCM.seal(packed, using: key).combined else { throw Fail(code: "crypto") }
            try writeFile(magic + Data(keyId(key).utf8) + sealed, dir.appendingPathComponent("data.fsync"))
        }
    }

    static func exportCode() -> String? {
        guard let k = loadKey() else { return nil }
        return encode(k.withUnsafeBytes { Data($0) })
    }

    static func importCode(_ code: String) throws {
        guard let raw = decode(code) else { throw Fail(code: "badcode") }
        let id = keyId(SymmetricKey(data: raw))
        let existing: String? = hasFolder ? ((try? withFolder { vaultId($0) }) ?? nil) : nil
        if let v = existing, v != id { throw Fail(code: "wrongcode") }
        guard storeKey(raw) else { throw Fail(code: "keychain") }
    }
}

/// Прозорецът „Избери папка“
@MainActor
final class FolderPicker: NSObject, UIDocumentPickerDelegate {
    static let shared = FolderPicker()
    private var done: ((URL?) -> Void)?

    func pick(_ completion: @escaping (URL?) -> Void) {
        guard let top = Self.topController() else { completion(nil); return }
        done = completion
        let p = UIDocumentPickerViewController(forOpeningContentTypes: [.folder])
        p.delegate = self
        p.allowsMultipleSelection = false
        top.present(p, animated: true)
    }
    func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) { done?(urls.first); done = nil }
    func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) { done?(nil); done = nil }

    static func topController() -> UIViewController? {
        let scene = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first { $0.activationState == .foregroundActive }
            ?? UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.first
        var top = scene?.windows.first { $0.isKeyWindow }?.rootViewController ?? scene?.windows.first?.rootViewController
        while let p = top?.presentedViewController { top = p }
        return top
    }
}

/// Мостът от страницата: window.webkit.messageHandlers.fsync.postMessage({action, …}) → Promise
@MainActor
final class FolderSyncBridge: NSObject, WKScriptMessageHandlerWithReply {
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage,
                               replyHandler: @escaping (Any?, String?) -> Void) {
        guard message.frameInfo.isMainFrame, let body = message.body as? [String: Any],
              let action = body["action"] as? String else { replyHandler(nil, "bad"); return }
        switch action {
        case "choose":
            FolderPicker.shared.pick { url in
                guard let url else { replyHandler(nil, "cancel"); return }
                guard FolderSync.setFolder(url) else { replyHandler(nil, "folder"); return }
                Self.background(replyHandler) { try FolderSync.prepare(); return FolderSync.status() }
            }
        case "forget":
            FolderSync.forget(); replyHandler(["ok": true], nil)
        case "showCode":
            // Кодът отваря всичките ти данни → само след Face ID / кода на телефона
            let ctx = LAContext()
            ctx.evaluatePolicy(.deviceOwnerAuthentication, localizedReason: L10n.t("Код за други устройства")) { ok, _ in
                Task { @MainActor in
                    guard ok else { replyHandler(nil, "cancel"); return }
                    if let c = FolderSync.exportCode() { replyHandler(["code": c], nil) } else { replyHandler(nil, "nokey") }
                }
            }
        case "importCode":
            let code = (body["code"] as? String) ?? ""
            Self.background(replyHandler) { try FolderSync.importCode(code); try FolderSync.prepare(); return FolderSync.status() }
        case "status":
            Self.background(replyHandler) { FolderSync.status() }
        case "read":
            Self.background(replyHandler) { () throws -> Any in
                let t = try FolderSync.read()
                return ["text": t ?? "", "empty": t == nil]
            }
        case "write":
            let text = (body["text"] as? String) ?? ""
            Self.background(replyHandler) { try FolderSync.write(text); return ["ok": true] }
        default:
            replyHandler(nil, "bad")
        }
    }

    private static func background(_ reply: @escaping (Any?, String?) -> Void, _ work: @escaping () throws -> Any) {
        Task.detached(priority: .userInitiated) {
            var result: Any?, fail: String?
            do { result = try work() } catch { fail = FolderSync.code(error) }
            let r = result, f = fail
            await MainActor.run { reply(r, f) }
        }
    }
}
