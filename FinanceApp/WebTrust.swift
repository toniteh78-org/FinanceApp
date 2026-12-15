import Foundation
import CryptoKit
import LocalAuthentication
import Security

/// 🔐 Подписано табло.
///
/// Umbrel тегли новото табло от GitHub като „чакащо“ и дава на телефоните само „одобреното“:
/// подписано с ключ от Secure Enclave на доверено устройство (ECDSA P-256, SHA-256).
/// Приложението проверява подписа и само: приема табло от Umbrel, само ако е подписано
/// от ключ, на който вече вярва (запомнен при първата среща или добавен с подпис от доверен).
enum WebTrust {
    static let webPrefix = "FINANCEAPP-WEB-1\n"
    static let keyPrefix = "FINANCEAPP-KEY-1\n"
    private static let pinnedKey = "webTrustedKeys"
    private static let account = "financeapp.web.signing"

    // MARK: Състоянието на Umbrel (/api/web/state)

    struct State: Decodable {
        struct Key: Decodable, Identifiable { let id: String; let name: String; let key: String; let fp: String; let added: Int; let by: String?; let sig: String? }
        struct Approved: Decodable { let build: String; let version: String; let sha256: String; let sig: String; let key: String; let keyName: String?; let at: Int }
        struct Pending: Decodable { let build: String; let version: String; let sha256: String; let size: Int; let fetched: Int }
        struct Request: Decodable, Identifiable { let key: String; let name: String; let fp: String; let at: Int; var id: String { key } }
        struct Current: Decodable { let build: String; let version: String; let signed: Bool }
        let keys: [Key]
        let approved: Approved?
        let pending: Pending?
        let setupOpen: Bool
        let requests: [Request]
        let current: Current?
    }

    // MARK: Ключът на това устройство (Secure Enclave)

    static var canSign: Bool { SecureEnclave.isAvailable }

    private static func keychainQuery() -> [String: Any] {
        [kSecClass as String: kSecClassGenericPassword,
         kSecAttrService as String: "FinanceApp",
         kSecAttrAccount as String: account]
    }

    private static func loadKeyData() -> Data? {
        var q = keychainQuery()
        q[kSecReturnData as String] = true
        q[kSecMatchLimit as String] = kSecMatchLimitOne
        var out: AnyObject?
        guard SecItemCopyMatching(q as CFDictionary, &out) == errSecSuccess else { return nil }
        return out as? Data
    }

    private static func saveKeyData(_ data: Data) -> Bool {
        SecItemDelete(keychainQuery() as CFDictionary)
        var q = keychainQuery()
        q[kSecValueData as String] = data
        q[kSecAttrAccessible as String] = kSecAttrAccessibleWhenUnlockedThisDeviceOnly
        return SecItemAdd(q as CFDictionary, nil) == errSecSuccess
    }

    /// Публичният ключ на това устройство (base64 X9.63) — създава го при нужда
    static func devicePublicKey(create: Bool) -> String? {
        if let data = loadKeyData(), let key = try? SecureEnclave.P256.Signing.PrivateKey(dataRepresentation: data) {
            return key.publicKey.x963Representation.base64EncodedString()
        }
        guard create, canSign else { return nil }
        var err: Unmanaged<CFError>?
        guard let ac = SecAccessControlCreateWithFlags(nil, kSecAttrAccessibleWhenUnlockedThisDeviceOnly,
                                                       [.privateKeyUsage, .userPresence], &err),
              let key = try? SecureEnclave.P256.Signing.PrivateKey(accessControl: ac),
              saveKeyData(key.dataRepresentation) else { return nil }
        return key.publicKey.x963Representation.base64EncodedString()
    }

    enum SignError: Error { case noKey }

    /// Подписва с ключа от Secure Enclave. iOS пита за Face ID с текста `reason`.
    static func sign(_ message: String, reason: String) async throws -> String {
        guard let data = loadKeyData() else { throw SignError.noKey }
        return try await Task.detached(priority: .userInitiated) {
            let ctx = LAContext()
            ctx.localizedReason = reason
            let key = try SecureEnclave.P256.Signing.PrivateKey(dataRepresentation: data, authenticationContext: ctx)
            return try key.signature(for: Data(message.utf8)).derRepresentation.base64EncodedString()
        }.value
    }

    // MARK: Проверка

    static func sha256Hex(_ data: Data) -> String {
        SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }

    /// Отпечатък като на Umbrel: XXXX-XXXX-XXXX (първите 12 знака от SHA-256 на ключа)
    static func fp(_ key: String) -> String {
        guard let raw = Data(base64Encoded: key) else { return "" }
        let h = sha256Hex(raw).uppercased()
        return [0, 4, 8].map { i in String(h.dropFirst(i).prefix(4)) }.joined(separator: "-")
    }

    static func verify(key: String, message: String, sig: String) -> Bool {
        guard let k = Data(base64Encoded: key), let s = Data(base64Encoded: sig),
              let pub = try? P256.Signing.PublicKey(x963Representation: k),
              let signature = try? P256.Signing.ECDSASignature(derRepresentation: s) else { return false }
        return pub.isValidSignature(signature, for: Data(message.utf8))
    }

    /// Ключовете, на които това устройство вярва
    static var pinned: [String] {
        get { UserDefaults.standard.stringArray(forKey: pinnedKey) ?? [] }
        set { UserDefaults.standard.set(Array(Set(newValue)).sorted(), forKey: pinnedKey) }
    }

    /// Доверените ключове спрямо състоянието: запомнените + добавените с подпис от доверен
    static func trusted(in state: State) -> Set<String> {
        var ok = Set(pinned)
        var changed = true
        while changed {
            changed = false
            for k in state.keys where !ok.contains(k.key) {
                guard let by = k.by, let sig = k.sig, ok.contains(by),
                      let raw = Data(base64Encoded: k.key),
                      verify(key: by, message: keyPrefix + sha256Hex(raw), sig: sig) else { continue }
                ok.insert(k.key)
                changed = true
            }
        }
        return ok
    }

    /// Ключовете на Umbrel са сменени (нулиране?) — нищо от тях не е доверено
    static func mismatch(_ state: State) -> Bool {
        !pinned.isEmpty && !state.keys.isEmpty && trusted(in: state).isDisjoint(with: state.keys.map(\.key))
    }

    /// Първа среща: запомняме коренните ключове (без „by“) и тези, подписани от тях
    static func pinIfFirst(_ state: State) {
        guard pinned.isEmpty, !state.keys.isEmpty else { return }
        pinned = state.keys.filter { $0.by == nil }.map(\.key)
        pinned = Array(trusted(in: state))
    }

    /// Изрично приемане на новите ключове (след нулиране през SSH)
    static func acceptKeys(_ state: State) {
        pinned = []
        pinIfFirst(state)
    }

    /// Таблото е подписано от доверен ключ и файлът отговаря на подписа
    static func check(html data: Data, state: State) -> Bool {
        pinIfFirst(state)
        guard let a = state.approved, a.sha256 == sha256Hex(data), trusted(in: state).contains(a.key) else { return false }
        return verify(key: a.key, message: webPrefix + a.sha256, sig: a.sig)
    }

    // MARK: Заявки към Umbrel

    static func get(_ path: String) async -> Data? {
        for base in WebSource.servers {
            guard let url = URL(string: base + path) else { continue }
            let req = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 8)
            if let r = try? await URLSession.shared.data(for: req),
               (r.1 as? HTTPURLResponse)?.statusCode == 200 { return r.0 }
        }
        return nil
    }

    static func state() async -> State? {
        guard let data = await get("/api/web/state") else { return nil }
        return try? JSONDecoder().decode(State.self, from: data)
    }

    /// POST към Umbrel. Връща (успех, съобщение за грешка)
    static func post(_ path: String, _ body: [String: Any]) async -> (Bool, String) {
        guard let payload = try? JSONSerialization.data(withJSONObject: body) else { return (false, "") }
        var lastError = L10n.t("Umbrel не отговаря")
        for base in WebSource.servers {
            guard let url = URL(string: base + path) else { continue }
            var req = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 12)
            req.httpMethod = "POST"
            req.setValue("application/json", forHTTPHeaderField: "Content-Type")
            req.httpBody = payload
            guard let r = try? await URLSession.shared.data(for: req) else { continue }
            let data = r.0, code = (r.1 as? HTTPURLResponse)?.statusCode ?? 0
            if code == 200 { return (true, "") }
            let obj = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any]
            lastError = (obj?["error"] as? String) ?? "HTTP \(code)"
            return (false, lastError)
        }
        return (false, lastError)
    }

    /// Хостовете в страницата (за ⚠️ „нови адреси“ при одобрение)
    static func hosts(in data: Data) -> Set<String> {
        guard let text = String(data: data, encoding: .utf8),
              let re = try? NSRegularExpression(pattern: #"(?:https?|wss?)://([A-Za-z0-9.-]+\.[A-Za-z]{2,})"#) else { return [] }
        let range = NSRange(text.startIndex..., in: text)
        return Set(re.matches(in: text, range: range).compactMap {
            Range($0.range(at: 1), in: text).map { String(text[$0]).lowercased() }
        })
    }

    /// „Какво е новото“: първият запис в NEWS на езика на приложението
    static func news(in data: Data) -> [String] {
        guard let text = String(data: data, encoding: .utf8),
              let start = text.range(of: "const NEWS = [") else { return [] }
        let tail = String(text[start.upperBound...].prefix(6000))
        let lang = ["de", "en"].contains(L10n.current) ? L10n.current : "bg"
        guard let open = tail.range(of: "\(lang): ["),
              let close = tail.range(of: "]", range: open.upperBound..<tail.endIndex),
              let re = try? NSRegularExpression(pattern: #"'((?:[^'\\]|\\.)*)'"#) else { return [] }
        let list = String(tail[open.upperBound..<close.lowerBound])
        let r = NSRange(list.startIndex..., in: list)
        return re.matches(in: list, range: r).compactMap { Range($0.range(at: 1), in: list).map { String(list[$0]) } }
    }
}
