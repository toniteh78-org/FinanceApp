import Foundation
import WebKit
import Security

/// Синхрон с Umbrel: пази кода от QR в Keychain (само на този телефон) и прави заявките до /api/data.
/// Шифроването и сливането са в страницата. Страницата не избира адрес — ползва се само записаният.
@MainActor
final class UmbrelBridge: NSObject, WKScriptMessageHandlerWithReply {
    private static let base: [String: Any] = [kSecClass as String: kSecClassGenericPassword,
                                              kSecAttrService as String: "FinanceApp",
                                              kSecAttrAccount as String: "financeapp.umbrel"]

    private static func storedCode() -> String {
        var q = base
        q[kSecReturnData as String] = true
        var out: CFTypeRef?
        guard SecItemCopyMatching(q as CFDictionary, &out) == errSecSuccess, let d = out as? Data else { return "" }
        return String(data: d, encoding: .utf8) ?? ""
    }

    private static func storeCode(_ code: String) -> Bool {
        SecItemDelete(base as CFDictionary)
        var add = base
        add[kSecValueData as String] = Data(code.utf8)
        add[kSecAttrAccessible as String] = kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly
        return SecItemAdd(add as CFDictionary, nil) == errSecSuccess
    }

    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage,
                               replyHandler: @escaping (Any?, String?) -> Void) {
        guard message.frameInfo.isMainFrame, let body = message.body as? [String: Any],
              let action = body["action"] as? String else { replyHandler(nil, "bad"); return }
        switch action {
        case "load":
            replyHandler(["code": Self.storedCode()], nil)
        case "save":
            if Self.storeCode((body["code"] as? String) ?? "") { replyHandler(["ok": true], nil) } else { replyHandler(nil, "keychain") }
        case "forget":
            SecItemDelete(Self.base as CFDictionary)
            replyHandler(["ok": true], nil)
        case "request":
            // FINUMB1|адрес|ключ|жетон
            let p = Self.storedCode().components(separatedBy: "|")
            let method = (body["method"] as? String) ?? ""
            let query = (body["query"] as? String) ?? ""
            guard p.count == 4, p[0] == "FINUMB1", method == "GET" || method == "PUT",
                  query.isEmpty || query.range(of: "^\\?have=[0-9]+$", options: .regularExpression) != nil,
                  let url = URL(string: p[1] + "/api/data" + query),
                  url.scheme == "http" || url.scheme == "https" else { replyHandler(nil, "net"); return }
            var req = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
            req.httpMethod = method
            req.setValue(p[3], forHTTPHeaderField: "X-Token")
            if method == "PUT" {
                req.setValue("application/json", forHTTPHeaderField: "Content-Type")
                req.httpBody = Data(((body["body"] as? String) ?? "").utf8)
            }
            URLSession.shared.dataTask(with: req) { data, response, _ in
                let status = (response as? HTTPURLResponse)?.statusCode ?? 0
                let text = data.flatMap { String(data: $0, encoding: .utf8) } ?? ""
                Task { @MainActor in
                    if status == 0 { replyHandler(nil, "net") } else { replyHandler(["status": status, "text": text], nil) }
                }
            }.resume()
        default:
            replyHandler(nil, "bad")
        }
    }
}
