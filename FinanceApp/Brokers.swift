import Foundation
import WebKit
import LocalAuthentication
import CryptoKit
import Security

/// 🔑 Брокери в телефона (Finance Dev, режим „само телефон“).
///
/// - Ключовете (само за четене) са в Keychain на ТОЗИ iPhone: не се синхронизират, не влизат в бекъпа в iCloud,
///   не се връщат към страницата. Четат се само след Face ID / кода на телефона.
/// - Телефонът пита директно брокера (Trading 212, Bitget, Strike) и връща на страницата само количествата.
enum Brokers {
    static let fields: [String: [String]] = ["t212": ["key", "secret"], "bitget": ["key", "secret", "passphrase"], "strike": ["key"]]
    static let order = ["t212", "bitget", "strike"]
    private static let service = "FinanceApp.brokers"

    struct Fail: Error { let code: String; var detail = "" }

    /// Кодът за страницата: „код|подробности“
    static func code(_ e: Error) -> String {
        guard let f = e as? Fail else { return "net|" }
        return f.code + "|" + f.detail
    }

    // MARK: Keychain

    /// Кои брокери са свързани. Без Face ID: питаме Keychain само „има ли такъв запис“
    /// (записът е зад Face ID, затова отговорът „иска Face ID“ също значи „има“), плюс бележка в UserDefaults.
    private static let onKey = "brokersConnected"
    private static var marked: Set<String> {
        get { Set(UserDefaults.standard.stringArray(forKey: onKey) ?? []) }
        set { UserDefaults.standard.set(Array(newValue).sorted(), forKey: onKey) }
    }

    static func connected() -> [String: Bool] {
        var out: [String: Bool] = [:]
        let m = marked
        for b in order {
            let ctx = LAContext()
            ctx.interactionNotAllowed = true
            let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                    kSecAttrAccount as String: b, kSecReturnAttributes as String: true,
                                    kSecUseAuthenticationContext as String: ctx]
            var res: CFTypeRef?
            let st = SecItemCopyMatching(q as CFDictionary, &res)
            out[b] = m.contains(b) || st == errSecSuccess || st == errSecInteractionNotAllowed || st == errSecAuthFailed
        }
        return out
    }

    static func remove(_ b: String) {
        let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                kSecAttrAccount as String: b]
        SecItemDelete(q as CFDictionary)
        marked.remove(b)
    }

    /// Проверява ключа при брокера и чак тогава го записва (зад Face ID / кода на телефона)
    static func save(_ b: String, _ body: [String: Any]) async throws {
        guard let names = fields[b] else { throw Fail(code: "bad") }
        var k: [String: String] = [:]
        for f in names {
            let v = String(((body[f] as? String) ?? "").trimmingCharacters(in: .whitespacesAndNewlines).prefix(500))
            guard !v.isEmpty else { throw Fail(code: "fields") }
            k[f] = v
        }
        _ = try await fetch(b, k)
        guard let data = try? JSONSerialization.data(withJSONObject: k),
              let ac = SecAccessControlCreateWithFlags(nil, kSecAttrAccessibleWhenPasscodeSetThisDeviceOnly, .userPresence, nil) else {
            throw Fail(code: "keychain")
        }
        remove(b)
        let add: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                  kSecAttrAccount as String: b, kSecAttrAccessControl as String: ac, kSecValueData as String: data]
        let st = SecItemAdd(add as CFDictionary, nil)
        guard st == errSecSuccess else { throw Fail(code: "keychain", detail: "\(st)") }
        marked.insert(b)
    }

    /// Един Face ID за всички брокери → количествата
    static func holdings(_ opts: [String: Any] = [:]) async throws -> [[String: Any]] {
        let conn = connected()
        let ctx = LAContext()
        do {
            _ = try await ctx.evaluatePolicy(.deviceOwnerAuthentication, localizedReason: L10n.t("Достъп до ключовете на брокерите"))
        } catch { throw Fail(code: "cancel") }
        var out: [[String: Any]] = []
        for b in order where conn[b] == true {
            let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service,
                                    kSecAttrAccount as String: b, kSecReturnData as String: true,
                                    kSecUseAuthenticationContext as String: ctx]
            var res: CFTypeRef?
            guard SecItemCopyMatching(q as CFDictionary, &res) == errSecSuccess, let d = res as? Data,
                  let k = (try? JSONSerialization.jsonObject(with: d)) as? [String: String] else {
                out.append(["broker": b, "error": "keychain|"]); continue
            }
            do {
                var row: [String: Any] = ["broker": b, "holdings": try await fetch(b, k)]
                if b == "t212" { row["extra"] = await t212Extra(k, opts) }
                out.append(row)
            }
            catch { out.append(["broker": b, "error": code(error)]) }
        }
        return out
    }

    // MARK: Брокерите

    private static let session = URLSession(configuration: .ephemeral)

    private static func get(_ url: String, _ headers: [String: String]) async throws -> Any {
        guard let u = URL(string: url) else { throw Fail(code: "bad") }
        var r = URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
        headers.forEach { r.setValue($0.value, forHTTPHeaderField: $0.key) }
        r.setValue("application/json", forHTTPHeaderField: "Accept")
        r.setValue("FinanceApp", forHTTPHeaderField: "User-Agent")
        let result: (Data, URLResponse)
        do { result = try await session.data(for: r) } catch { throw Fail(code: "net") }
        let st = (result.1 as? HTTPURLResponse)?.statusCode ?? 0
        if st == 401 || st == 403 { throw Fail(code: "auth", detail: "\(st)") }
        guard (200..<300).contains(st) else { throw Fail(code: "http", detail: "\(st)") }
        return (try? JSONSerialization.jsonObject(with: result.0, options: [.fragmentsAllowed])) ?? NSNull()
    }

    private static func num(_ v: Any?) -> Double {
        if let n = v as? NSNumber { return n.doubleValue }
        if let s = v as? String { return Double(s) ?? 0 }
        return 0
    }

    // MARK: Trading 212 — пайове, свободни пари, сделки, дивиденти, лихви (само четене)

    private static let t212Host = "https://live.trading212.com"

    /// Всяка част е поотделно: липсва ли право или брокерът откаже, другите пак идват.
    private static func t212Extra(_ k: [String: String], _ opts: [String: Any]) async -> [String: Any] {
        let auth = ["Authorization": "Basic " + Data("\(k["key"] ?? ""):\(k["secret"] ?? "")".utf8).base64EncodedString()]
        var out: [String: Any] = [:]
        var missing: [String] = []
        func note(_ e: Error, _ part: String) { if (e as? Fail)?.code == "auth" { missing.append(part) } }

        do {
            let r = try await get(t212Host + "/api/v0/equity/account/summary", auth) as? [String: Any] ?? [:]
            let cash = r["cash"] as? [String: Any] ?? [:]
            if !cash.isEmpty {
                out["sum"] = ["cur": (r["currency"] as? String) ?? "EUR", "free": num(cash["availableToTrade"]) + num(cash["reservedForOrders"]), "inPies": num(cash["inPies"]), "total": num(r["totalValue"])]
            }
        } catch { note(error, "account") }

        do {
            let list = try await get(t212Host + "/api/v0/equity/pies", auth) as? [[String: Any]] ?? []
            var pies: [[String: Any]] = []
            var complete = true
            for (i, p) in list.prefix(12).enumerated() {
                let id = Int(num(p["id"]))
                // брокерът позволява по един пай на 5 секунди
                if i > 0 { try? await Task.sleep(nanoseconds: 5_200_000_000) }
                guard let d = try? await get(t212Host + "/api/v0/equity/pies/\(id)", auth) as? [String: Any] else { complete = false; continue }
                let set = d["settings"] as? [String: Any] ?? [:]
                let res = p["result"] as? [String: Any] ?? [:]
                let inst = (d["instruments"] as? [[String: Any]] ?? []).map { x -> [String: Any] in
                    let xr = x["result"] as? [String: Any] ?? [:]
                    return ["t": (x["ticker"] as? String) ?? "", "q": num(x["ownedQuantity"]), "share": num(x["currentShare"]),
                            "value": num(xr["priceAvgValue"]), "invested": num(xr["priceAvgInvestedValue"])]
                }
                pies.append(["id": id, "name": (set["name"] as? String) ?? "Pie \(id)", "value": num(res["priceAvgValue"]),
                             "invested": num(res["priceAvgInvestedValue"]), "cash": num(p["cash"]), "inst": inst])
            }
            if complete && list.count <= 12 { out["pies"] = pies }
        } catch { note(error, "pies") }

        let known = Set((opts["known"] as? [String]) ?? [])
        func history(_ part: String, _ path: String, _ row: ([String: Any]) -> [String: Any]?) async {
            var items: [[String: Any]] = []
            let saved = (opts[part] as? String) ?? ""
            var backfill = saved.hasPrefix(path + "?") ? saved : ""
            var next = path + "?limit=50"
            var newest = true
            do {
                for _ in 0..<6 {
                    let r = try await get(t212Host + next, auth) as? [String: Any] ?? [:]
                    let page = (r["items"] as? [[String: Any]] ?? []).compactMap(row)
                    items += page
                    var follow = (r["nextPagePath"] as? String) ?? ""
                    if !follow.isEmpty && !follow.hasPrefix("/") { follow = path + "?" + follow }
                    if !follow.hasPrefix(path + "?") { follow = "" }
                    if newest && !backfill.isEmpty { next = backfill; newest = false; continue }
                    if newest && page.contains(where: { known.contains(($0["id"] as? String) ?? "") }) { follow = "" }
                    if !newest { backfill = follow }
                    if follow.isEmpty { if newest { backfill = "" }; break }
                    if newest { backfill = follow; newest = false }
                    next = follow
                }
            } catch { note(error, part) }
            out[part] = items
            out[part + "Next"] = backfill
        }

        await history("orders", "/api/v0/equity/history/orders") { x in
            let o = x["order"] as? [String: Any] ?? [:], f = x["fill"] as? [String: Any] ?? [:]
            guard num(f["quantity"]) != 0 else { return nil }
            let inst = o["instrument"] as? [String: Any] ?? [:], w = f["walletImpact"] as? [String: Any] ?? [:]
            return ["id": "o\(Int(num(f["id"])))", "side": (o["side"] as? String) ?? (num(f["quantity"]) < 0 ? "SELL" : "BUY"),
                    "t": (o["ticker"] as? String) ?? (inst["ticker"] as? String) ?? "", "name": (inst["name"] as? String) ?? "",
                    "q": abs(num(f["quantity"])), "price": num(f["price"]), "cur": (inst["currency"] as? String) ?? "",
                    "net": abs(num(w["netValue"])), "netCur": (w["currency"] as? String) ?? "",
                    "date": String(((f["filledAt"] as? String) ?? "").prefix(10))]
        }
        await history("divs", "/api/v0/equity/history/dividends") { x in
            let inst = x["instrument"] as? [String: Any] ?? [:]
            let ref = (x["reference"] as? String) ?? "\((x["ticker"] as? String) ?? "")-\((x["paidOn"] as? String) ?? "")"
            return ["id": "d\(ref)", "t": (x["ticker"] as? String) ?? (inst["ticker"] as? String) ?? "", "name": (inst["name"] as? String) ?? "",
                    "amt": num(x["amount"]), "cur": (x["currency"] as? String) ?? "", "date": String(((x["paidOn"] as? String) ?? "").prefix(10))]
        }
        await history("tx", "/api/v0/equity/history/transactions") { x in
            let type = (x["type"] as? String) ?? ""
            let ref = (x["reference"] as? String) ?? "\(type)-\((x["dateTime"] as? String) ?? "")"
            return ["id": "i\(ref)", "type": type, "amt": num(x["amount"]), "cur": (x["currency"] as? String) ?? "",
                    "date": String(((x["dateTime"] as? String) ?? "").prefix(10))]
        }
        if !missing.isEmpty { out["missing"] = missing }
        return out
    }

    static func fetch(_ b: String, _ k: [String: String]) async throws -> [[String: Any]] {
        switch b {
        case "t212":
            // Новият адрес (/equity/positions: с име и ISIN); ако го няма — старият (/equity/portfolio)
            let auth = ["Authorization": "Basic " + Data("\(k["key"] ?? ""):\(k["secret"] ?? "")".utf8).base64EncodedString()]
            var rows: [[String: Any]]
            do {
                rows = try await get("https://live.trading212.com/api/v0/equity/positions", auth) as? [[String: Any]] ?? []
            } catch let f as Fail where f.code == "http" && f.detail == "404" {
                rows = try await get("https://live.trading212.com/api/v0/equity/portfolio", auth) as? [[String: Any]] ?? []
            }
            return rows.compactMap { r in
                let q = num(r["quantity"])
                guard q != 0 else { return nil }
                let inst = r["instrument"] as? [String: Any] ?? [:]
                var h: [String: Any] = ["kind": "stock", "ticker": (inst["ticker"] as? String) ?? (r["ticker"] as? String) ?? "", "qty": q,
                                        "avg": num(r["averagePricePaid"]) != 0 ? num(r["averagePricePaid"]) : num(r["averagePrice"]),
                                        "price": num(r["currentPrice"])]
                if let n = inst["name"] as? String { h["name"] = n }
                if let i = (inst["isin"] ?? inst["ISIN"]) as? String { h["isin"] = i }
                if let c = (inst["currency"] ?? inst["currencyCode"]) as? String { h["currency"] = c.uppercased() }
                // Колко си платил във валутата на сметката (напр. евро) → средна цена в евро и за доларовите акции
                if let wi = r["walletImpact"] as? [String: Any], let c = wi["currency"] as? String, num(wi["totalCost"]) > 0 {
                    h["accountCurrency"] = c.uppercased()
                    h["avgAccount"] = num(wi["totalCost"]) / q
                    if num(wi["currentValue"]) > 0 { h["valueAccount"] = num(wi["currentValue"]) }
                }
                return h
            }
        case "bitget":
            let path = "/api/v2/spot/account/assets", ts = String(Int(Date().timeIntervalSince1970 * 1000))
            let mac = HMAC<SHA256>.authenticationCode(for: Data((ts + "GET" + path).utf8), using: SymmetricKey(data: Data((k["secret"] ?? "").utf8)))
            let r = try await get("https://api.bitget.com" + path, [
                "ACCESS-KEY": k["key"] ?? "", "ACCESS-SIGN": Data(mac).base64EncodedString(), "ACCESS-TIMESTAMP": ts,
                "ACCESS-PASSPHRASE": k["passphrase"] ?? "", "locale": "en-US"]) as? [String: Any] ?? [:]
            let c = "\(r["code"] ?? "00000")"
            guard c == "00000" else { throw Fail(code: "broker", detail: (r["msg"] as? String) ?? c) }
            return ((r["data"] as? [[String: Any]]) ?? []).compactMap { a in
                let q = num(a["available"]) + num(a["frozen"]) + num(a["locked"])
                guard q > 0 else { return nil }
                return ["kind": "crypto", "ticker": ((a["coin"] as? String) ?? "").uppercased(), "qty": q]
            }
        case "strike":
            let rows = try await get("https://api.strike.me/v1/balances", ["Authorization": "Bearer " + (k["key"] ?? "")]) as? [[String: Any]] ?? []
            return rows.compactMap { x in
                let q = num(x["total"]) != 0 ? num(x["total"]) : num(x["current"])
                guard q != 0 else { return nil }
                let cur = ((x["currency"] as? String) ?? "").uppercased()
                return ["kind": ["BTC", "USDT"].contains(cur) ? "crypto" : "cash", "ticker": cur, "qty": q]
            }
        default:
            throw Fail(code: "bad")
        }
    }
}

/// Мостът от страницата: window.webkit.messageHandlers.brokers.postMessage({action, …}) → Promise
@MainActor
final class BrokerBridge: NSObject, WKScriptMessageHandlerWithReply {
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage,
                               replyHandler: @escaping (Any?, String?) -> Void) {
        guard message.frameInfo.isMainFrame, let body = message.body as? [String: Any],
              let action = body["action"] as? String else { replyHandler(nil, "bad|"); return }
        let broker = (body["broker"] as? String) ?? ""
        Task { @MainActor in
            do {
                switch action {
                case "list":
                    replyHandler(["brokers": Brokers.connected()], nil)
                case "save":
                    try await Brokers.save(broker, body)
                    replyHandler(["ok": true], nil)
                case "remove":
                    Brokers.remove(broker)
                    replyHandler(["ok": true], nil)
                case "holdings":
                    replyHandler(["results": try await Brokers.holdings(body["t212"] as? [String: Any] ?? [:])], nil)
                default:
                    replyHandler(nil, "bad|")
                }
            } catch {
                replyHandler(nil, Brokers.code(error))
            }
        }
    }
}
