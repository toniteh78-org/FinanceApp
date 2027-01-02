import Foundation
import WebKit
import CoreLocation
import MapKit
import Security
import UIKit

/// 3.10: цени на горивата наблизо.
///
/// - Цените: Tankerkönig (данни от MTS-K, CC BY 4.0) с личен безплатен ключ. Ключът е в Keychain на ТОЗИ iPhone,
///   не се синхронизира, не влиза в копията и не се връща към страницата.
/// - Резерва: Google Places API (New) със собствен ключ, най-много 30 търсения на ден (безплатните са 1000 на месец).
///   Цените от Google не се пазят след затваряне на приложението (условия на Google).
/// - Без ключ (или без данни за мястото): само станциите от Apple Карти, без цени.
/// - Местоположението се взима веднъж при заявка, закръгля се до около 100 м и не се пази.
@MainActor
enum Fuel {
    typealias Fail = Brokers.Fail

    // MARK: Ключът

    private static let service = "FinanceApp.fuel"
    static let sources = ["tk", "g"]   // Tankerkönig, Google
    private static func base(_ src: String) -> [String: Any] {
        [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: service, kSecAttrAccount as String: src]
    }

    static func key(_ src: String) -> String? {
        var q = base(src)
        q[kSecReturnData as String] = true
        var res: CFTypeRef?
        guard SecItemCopyMatching(q as CFDictionary, &res) == errSecSuccess, let d = res as? Data else { return nil }
        return String(data: d, encoding: .utf8)
    }

    static func keys() -> [String: Bool] {
        var out: [String: Bool] = [:]
        for s in sources { out[s] = key(s) != nil }
        return out
    }

    static func removeKey(_ src: String) {
        guard sources.contains(src) else { return }
        SecItemDelete(base(src) as CFDictionary)
        cache = [:]
    }

    private static func store(_ k: String, _ src: String) throws {
        SecItemDelete(base(src) as CFDictionary)
        var add = base(src)
        add[kSecAttrAccessible as String] = kSecAttrAccessibleWhenUnlockedThisDeviceOnly
        add[kSecValueData as String] = Data(k.utf8)
        let st = SecItemAdd(add as CFDictionary, nil)
        guard st == errSecSuccess else { throw Fail(code: "keychain", detail: "\(st)") }
    }

    // MARK: Къде

    struct Place { let at: CLLocationCoordinate2D; let name: String; let query: String; var cc = ""; var exact = false }

    private static var zips: [String: Place] = [:]

    static func place(_ body: [String: Any]) async throws -> Place {
        guard (body["where"] as? String) == "zip" else {
            let c = try await FuelLocator.shared.locate().coordinate
            return Place(at: c, name: "", query: "here")
        }
        // 3.13: друга държава, град, точен адрес или пощенски код
        let cc = (body["cc"] as? String) ?? "DE"
        let q = String(((body["zip"] as? String) ?? "").trimmingCharacters(in: .whitespacesAndNewlines).prefix(80))
        guard !q.isEmpty, cc.count == 2, cc.allSatisfy({ $0.isASCII && $0.isUppercase }) else { throw Fail(code: "zip") }
        // 3.15: мястото вече се знае от линка
        if let lat = (body["lat"] as? NSNumber)?.doubleValue, let lng = (body["lng"] as? NSNumber)?.doubleValue, abs(lat) <= 90, abs(lng) <= 180 {
            return Place(at: CLLocationCoordinate2D(latitude: lat, longitude: lng), name: q, query: String(format: "%@ @%.5f,%.5f", cc, lat, lng), cc: cc, exact: true)
        }
        let plz = cc == "DE" && q.count == 5 && q.allSatisfy({ $0.isASCII && $0.isNumber })
        let id = cc + " " + q
        if let p = zips[id] { return p }
        let land = cc == "DE" ? "Deutschland" : (Locale(identifier: "en").localizedString(forRegionCode: cc) ?? cc)
        let found: [CLPlacemark]
        do { found = try await CLGeocoder().geocodeAddressString("\(q), \(land)") } catch {
            if (error as? CLError)?.code == .network { throw Fail(code: "net") }
            if plz { throw Fail(code: "zip") }
            found = []
        }
        // само държавата, без град или адрес, не е намерено място
        guard let m = found.first(where: { $0.isoCountryCode == cc && (!plz || $0.postalCode == nil || $0.postalCode == q) && ($0.locality != nil || $0.thoroughfare != nil || $0.postalCode != nil || $0.subAdministrativeArea != nil) }),
              let l = m.location else {
            // 3.14: същото търсене като при градовете, и с латиница
            guard !plz, let (m, at) = try await Route.seek(q, cc: cc, Locale(identifier: "en")) else { throw Fail(code: "zip") }
            let p = Place(at: at, name: m.locality ?? m.subAdministrativeArea ?? m.name ?? "", query: id, cc: cc, exact: m.thoroughfare != nil)
            zips[id] = p
            return p
        }
        let p = Place(at: l.coordinate, name: m.locality ?? m.subAdministrativeArea ?? m.name ?? "", query: id, cc: cc, exact: m.thoroughfare != nil)
        zips[id] = p
        return p
    }

    // MARK: Tankerkönig (най-много една заявка в минута)

    private static let api = "https://creativecommons.tankerkoenig.de/json/"
    private static let session = URLSession(configuration: .ephemeral)
    private static var lastCall = Date.distantPast
    private struct Saved { let at: Date; let center: CLLocation; let rows: [[String: Any]] }
    private static var cache: [String: Saved] = [:]

    /// 3.14: интернет има, но самият сървър не отговаря: тогава се пита следващият
    private static func silent(_ error: Error) -> Bool {
        switch (error as? URLError)?.code {
        case .timedOut?, .cannotConnectToHost?, .cannotFindHost?, .badServerResponse?, .secureConnectionFailed?, .serverCertificateUntrusted?, .serverCertificateHasBadDate?: return true
        default: return false
        }
    }

    private static func get(_ path: String, _ items: [String: String], key: String) async throws -> [String: Any] {
        guard var c = URLComponents(string: api + path) else { throw Fail(code: "bad") }
        var q: [URLQueryItem] = []
        for n in items.keys.sorted() { q.append(URLQueryItem(name: n, value: items[n])) }
        q.append(URLQueryItem(name: "apikey", value: key))
        c.queryItems = q
        guard let u = c.url else { throw Fail(code: "bad") }
        var r = URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
        r.setValue("application/json", forHTTPHeaderField: "Accept")
        let result: (Data, URLResponse)
        do { result = try await session.data(for: r) } catch { throw Fail(code: silent(error) ? "http" : "net") }
        let st = (result.1 as? HTTPURLResponse)?.statusCode ?? 0
        let j = (try? JSONSerialization.jsonObject(with: result.0)) as? [String: Any] ?? [:]
        if (j["ok"] as? Bool) == true { return j }
        let msg = ((j["message"] as? String) ?? "").lowercased()
        if st == 401 || st == 403 || msg.contains("apikey") || msg.contains("api-key") { throw Fail(code: "auth") }
        throw Fail(code: "http", detail: "\(st)")
    }

    private static func price(_ v: Any?) -> Any {
        if let n = v as? NSNumber, n.doubleValue > 0.2 { return n.doubleValue }
        return NSNull()
    }

    private static func text(_ v: Any?) -> String { ((v as? String) ?? "").trimmingCharacters(in: .whitespacesAndNewlines) }

    private static func prices(_ p: Place, key: String, checking: Bool) async throws -> (at: Date, rows: [[String: Any]]) {
        let here = CLLocation(latitude: p.at.latitude, longitude: p.at.longitude)
        if !checking, let c = cache["tk " + p.query], Date().timeIntervalSince(c.at) < 60, c.center.distance(from: here) < 700 { return (at: c.at, rows: c.rows) }
        let left = 60 - Date().timeIntervalSince(lastCall)
        if left > 0 && !checking { throw Fail(code: "wait", detail: "\(Int(left.rounded(.up)))") }
        lastCall = Date()
        let ask: [String: String] = ["lat": String(format: "%.3f", p.at.latitude), "lng": String(format: "%.3f", p.at.longitude), "rad": "25", "sort": "dist", "type": "all"]
        let j = try await get("list.php", ask, key: key)
        var rows: [[String: Any]] = []
        for s in j["stations"] as? [[String: Any]] ?? [] {
            guard let id = s["id"] as? String, let lat = (s["lat"] as? NSNumber)?.doubleValue, let lng = (s["lng"] as? NSNumber)?.doubleValue else { continue }
            let brand = text(s["brand"]), name = text(s["name"])
            let street = text(s["street"]), no = text(s["houseNumber"])
            var row: [String: Any] = ["id": id, "lat": lat, "lng": lng]
            row["name"] = brand.isEmpty ? name : brand
            row["addr"] = no.isEmpty ? street : street + " " + no
            row["city"] = text(s["place"])
            row["dist"] = CLLocation(latitude: lat, longitude: lng).distance(from: here) / 1000
            row["open"] = (s["isOpen"] as? Bool) ?? true
            for f in ["diesel", "e10", "e5"] { row[f] = price(s[f]) }
            rows.append(row)
        }
        let now = Date()
        cache["tk " + p.query] = Saved(at: now, center: here, rows: rows)
        return (at: now, rows: rows)
    }

    // MARK: Google Places API (New), резерва

    private static let dayMax = 30
    private static func countGoogle() throws {
        let c = Calendar.current.dateComponents([.year, .month, .day], from: Date())
        let day = "\(c.year ?? 0)-\(c.month ?? 0)-\(c.day ?? 0)"
        let d = UserDefaults.standard
        let n = d.string(forKey: "fuelGoogleDay") == day ? d.integer(forKey: "fuelGoogleCount") : 0
        guard n < dayMax else { throw Fail(code: "limit") }
        d.set(day, forKey: "fuelGoogleDay")
        d.set(n + 1, forKey: "fuelGoogleCount")
    }

    /// Колко търсения в Google остават днес
    static func googleLeft() -> Int {
        let c = Calendar.current.dateComponents([.year, .month, .day], from: Date())
        let d = UserDefaults.standard
        return d.string(forKey: "fuelGoogleDay") == "\(c.year ?? 0)-\(c.month ?? 0)-\(c.day ?? 0)" ? max(0, dayMax - d.integer(forKey: "fuelGoogleCount")) : dayMax
    }

    /// 3.17: адрес от линк на Google → същото място в Google, със същия ключ. Отделен брояч: 30-те търсения за цените не се пипат
    /// (това е „Text Search Pro“, безплатните са 5000 на месец; 100 на ден не могат да ги стигнат).
    private static let findMax = 100
    private static func countFind() throws {
        let c = Calendar.current.dateComponents([.year, .month, .day], from: Date())
        let day = "\(c.year ?? 0)-\(c.month ?? 0)-\(c.day ?? 0)"
        let d = UserDefaults.standard
        let n = d.string(forKey: "fuelFindDay") == day ? d.integer(forKey: "fuelFindCount") : 0
        guard n < findMax else { throw Fail(code: "limit") }
        d.set(day, forKey: "fuelFindDay")
        d.set(n + 1, forKey: "fuelFindCount")
    }

    static func gfind(_ body: [String: Any]) async throws -> [String: Any] {
        guard let k = key("g") else { return [:] }
        let q = String(text(body["q"]).prefix(200))
        guard !q.isEmpty, let u = URL(string: "https://places.googleapis.com/v1/places:searchText") else { throw Fail(code: "link") }
        try countFind()
        var r = URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 15)
        r.httpMethod = "POST"
        r.setValue("application/json", forHTTPHeaderField: "Content-Type")
        r.setValue(k, forHTTPHeaderField: "X-Goog-Api-Key")
        r.setValue(Bundle.main.bundleIdentifier ?? "", forHTTPHeaderField: "X-Ios-Bundle-Identifier")
        r.setValue("places.displayName,places.location,places.addressComponents", forHTTPHeaderField: "X-Goog-FieldMask")
        let lang = text(body["lang"])
        var ask: [String: Any] = ["textQuery": q, "pageSize": 8, "languageCode": ["bg", "de", "en"].contains(lang) ? lang : "de"]
        // 3.18: знае се къде е горе-долу, търси се там
        if let la = (body["lat"] as? NSNumber)?.doubleValue, let ln = (body["lng"] as? NSNumber)?.doubleValue, abs(la) <= 85, abs(ln) <= 180 {
            let center: [String: Any] = ["latitude": la, "longitude": ln]
            ask["locationBias"] = ["circle": ["center": center, "radius": 8000] as [String: Any]]
        }
        r.httpBody = try? JSONSerialization.data(withJSONObject: ask)
        let result: (Data, URLResponse)
        do { result = try await session.data(for: r) } catch { throw Fail(code: "net") }
        let st = (result.1 as? HTTPURLResponse)?.statusCode ?? 0
        let j = (try? JSONSerialization.jsonObject(with: result.0)) as? [String: Any] ?? [:]
        guard st == 200 else {
            let msg = text((j["error"] as? [String: Any])?["message"]).lowercased()
            if msg.contains("api key") && msg.contains("valid") { throw Fail(code: "auth") }
            if st == 403 { throw Fail(code: "gset", detail: msg.contains("billing") ? "billing" : "api") }
            if st == 429 { throw Fail(code: "limit") }
            throw Fail(code: "http", detail: "\(st)")
        }
        var rows: [[String: Any]] = []
        for s in j["places"] as? [[String: Any]] ?? [] {
            let loc = s["location"] as? [String: Any] ?? [:]
            guard let lat = (loc["latitude"] as? NSNumber)?.doubleValue, let lng = (loc["longitude"] as? NSNumber)?.doubleValue else { continue }
            let parts = s["addressComponents"] as? [[String: Any]] ?? []
            func part(_ kinds: [String], short: Bool = false) -> String {
                for kind in kinds {
                    if let c = parts.first(where: { ($0["types"] as? [String] ?? []).contains(kind) }) { return text(c[short ? "shortText" : "longText"]) }
                }
                return ""
            }
            var street = part(["route"], short: true)
            let no = part(["street_number"])
            if !street.isEmpty && !no.isEmpty { street += " " + no }
            var row: [String: Any] = ["lat": lat, "lng": lng, "st": street]
            row["n"] = text((s["displayName"] as? [String: Any])?["text"])
            row["ct"] = part(["locality", "postal_town", "administrative_area_level_3", "administrative_area_level_2"])
            row["zip"] = part(["postal_code"])
            row["cc"] = part(["country"], short: true).uppercased()
            rows.append(row)
        }
        return ["list": rows]
    }

    private static func when(_ v: Any?) -> Double? {
        guard let s = v as? String else { return nil }
        let f = ISO8601DateFormatter()
        if let d = f.date(from: s) { return d.timeIntervalSince1970 * 1000 }
        f.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        return f.date(from: s).map { $0.timeIntervalSince1970 * 1000 }
    }

    /// from: откъде се мери разстоянието, когато търсенето е около друга точка (голям радиус)
    private static func google(_ p: Place, key: String, radius: Double, checking: Bool, from: CLLocation? = nil, foreign: Bool = false) async throws -> (at: Date, rows: [[String: Any]]) {
        let here = CLLocation(latitude: p.at.latitude, longitude: p.at.longitude)
        let origin = from ?? here
        let id = "g \(Int(radius)) " + (foreign ? "f " : "") + p.query
        if !checking, let c = cache[id], Date().timeIntervalSince(c.at) < 60, c.center.distance(from: here) < 700 { return (at: c.at, rows: c.rows) }
        try countGoogle()
        guard let u = URL(string: "https://places.googleapis.com/v1/places:searchNearby") else { throw Fail(code: "bad") }
        var r = URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
        r.httpMethod = "POST"
        r.setValue("application/json", forHTTPHeaderField: "Content-Type")
        r.setValue(key, forHTTPHeaderField: "X-Goog-Api-Key")
        r.setValue(Bundle.main.bundleIdentifier ?? "", forHTTPHeaderField: "X-Ios-Bundle-Identifier")
        r.setValue("places.id,places.displayName,places.shortFormattedAddress,places.location,places.fuelOptions,places.currentOpeningHours.openNow,places.currentOpeningHours.nextCloseTime", forHTTPHeaderField: "X-Goog-FieldMask")
        let center: [String: Any] = ["latitude": (p.at.latitude * 1000).rounded() / 1000, "longitude": (p.at.longitude * 1000).rounded() / 1000]
        let circle: [String: Any] = ["center": center, "radius": radius * 1000]
        let ask: [String: Any] = ["includedTypes": ["gas_station"], "maxResultCount": 20, "rankPreference": "DISTANCE", "languageCode": "de", "locationRestriction": ["circle": circle]]
        r.httpBody = try? JSONSerialization.data(withJSONObject: ask)
        let result: (Data, URLResponse)
        do { result = try await session.data(for: r) } catch { throw Fail(code: "net") }
        let st = (result.1 as? HTTPURLResponse)?.statusCode ?? 0
        let j = (try? JSONSerialization.jsonObject(with: result.0)) as? [String: Any] ?? [:]
        guard st == 200 else {
            let e = j["error"] as? [String: Any] ?? [:]
            let msg = text(e["message"]).lowercased()
            if msg.contains("api key") && msg.contains("valid") { throw Fail(code: "auth") }
            if st == 403 { throw Fail(code: "gset", detail: msg.contains("billing") ? "billing" : "api") }
            if st == 429 { throw Fail(code: "limit") }
            throw Fail(code: "http", detail: "\(st)")
        }
        var rows: [[String: Any]] = []
        for s in j["places"] as? [[String: Any]] ?? [] {
            let loc = s["location"] as? [String: Any] ?? [:]
            guard let pid = s["id"] as? String, let lat = (loc["latitude"] as? NSNumber)?.doubleValue, let lng = (loc["longitude"] as? NSNumber)?.doubleValue else { continue }
            var row: [String: Any] = ["id": "g" + pid, "lat": lat, "lng": lng, "city": ""]
            row["name"] = text((s["displayName"] as? [String: Any])?["text"])
            row["addr"] = text(s["shortFormattedAddress"])
            row["dist"] = CLLocation(latitude: lat, longitude: lng).distance(from: origin) / 1000
            let hours = s["currentOpeningHours"] as? [String: Any] ?? [:]
            if let o = hours["openNow"] as? Bool { row["open"] = o }
            if let t = when(hours["nextCloseTime"]) { row["till"] = t }
            var upd: [String: Double] = [:]
            let names = ["DIESEL": "diesel", "SP95_E10": "e10", "SP95": "e5"]
            for f in (s["fuelOptions"] as? [String: Any])?["fuelPrices"] as? [[String: Any]] ?? [] {
                guard let n = names[text(f["type"])], let m = f["price"] as? [String: Any], foreign || text(m["currencyCode"]) == "EUR" else { continue }
                if foreign { row["cur"] = text(m["currencyCode"]) }
                let units = Double(text(m["units"])) ?? 0
                let nanos = (m["nanos"] as? NSNumber)?.doubleValue ?? 0
                let v = ((units + nanos / 1_000_000_000) * 1000).rounded() / 1000
                guard v > 0.2 else { continue }
                row[n] = v
                if let t = when(f["updateTime"]) { upd[n] = t }
            }
            row["upd"] = upd
            rows.append(row)
        }
        let now = Date()
        cache[id] = Saved(at: now, center: here, rows: rows)
        return (at: now, rows: rows)
    }

    /// 3.11: голям радиус. Google дава най-много 20 станции на търсене, затова се търси около няколко точки и се събира.
    /// Всяко търсене се брои от 30-те на ден. part: не стигнаха търсенията или връзката прекъсна по средата.
    private static func googleWide(_ p: Place, key: String, radius: Double) async throws -> (at: Date, rows: [[String: Any]], part: Bool) {
        let here = CLLocation(latitude: p.at.latitude, longitude: p.at.longitude)
        let first = try await google(p, key: key, radius: min(50, radius), checking: false, foreign: true)
        var all: [String: [String: Any]] = [:]
        for r in first.rows { if let id = r["id"] as? String { all[id] = r } }
        // едно кръгче от 6 точки, при повече от 50 km още едно
        let rings: [Double] = radius > 50 ? [0.4, 0.8] : [0.6]
        let around = min(50, radius * (radius > 50 ? 0.4 : 0.6))
        var part = false
        search: for (n, ring) in rings.enumerated() {
            for i in 0..<6 {
                let a = (Double(i) + Double(n) * 0.5) * .pi / 3, d = radius * ring
                let lat = p.at.latitude + d * cos(a) / 111.2
                let lng = p.at.longitude + d * sin(a) / (111.2 * max(0.2, cos(p.at.latitude * .pi / 180)))
                let spot = Place(at: CLLocationCoordinate2D(latitude: lat, longitude: lng), name: "", query: "\(p.query) \(n).\(i)")
                do {
                    let more = try await google(spot, key: key, radius: around, checking: false, from: here, foreign: true)
                    for r in more.rows { if let id = r["id"] as? String { all[id] = r } }
                } catch { part = true; break search }
            }
        }
        let rows = all.values.filter { (($0["dist"] as? Double) ?? .infinity) <= radius }
            .sorted { (($0["dist"] as? Double) ?? 0) < (($1["dist"] as? Double) ?? 0) }
        return (at: Date(), rows: rows, part: part)
    }

    // MARK: 3.12: станциите около точка по маршрута

    /// at: Австрия, E-Control (официалните цени, без ключ). Връща до 10 станции, цена имат петте най-евтини.
    private static func austria(_ at: CLLocationCoordinate2D, fuel: String) async throws -> [[String: Any]] {
        guard var c = URLComponents(string: "https://api.e-control.at/sprit/1.0/search/gas-stations/by-address") else { throw Fail(code: "bad") }
        c.queryItems = [URLQueryItem(name: "latitude", value: String(format: "%.3f", at.latitude)), URLQueryItem(name: "longitude", value: String(format: "%.3f", at.longitude)),
                        URLQueryItem(name: "fuelType", value: fuel == "diesel" ? "DIE" : "SUP"), URLQueryItem(name: "includeClosed", value: "true")]
        guard let u = c.url else { throw Fail(code: "bad") }
        let result: (Data, URLResponse)
        do { result = try await session.data(for: URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)) } catch { throw Fail(code: silent(error) ? "http" : "net") }
        guard (result.1 as? HTTPURLResponse)?.statusCode == 200, let list = (try? JSONSerialization.jsonObject(with: result.0)) as? [[String: Any]] else { throw Fail(code: "http") }
        return list.compactMap { s -> [String: Any]? in
            let loc = s["location"] as? [String: Any] ?? [:]
            guard let id = s["id"] as? NSNumber, let lat = (loc["latitude"] as? NSNumber)?.doubleValue, let lng = (loc["longitude"] as? NSNumber)?.doubleValue else { return nil }
            var row: [String: Any] = ["id": "at\(id)", "lat": lat, "lng": lng, "cur": "EUR"]
            row["name"] = text(s["name"]); row["addr"] = text(loc["address"]); row["city"] = text(loc["city"])
            if let o = s["open"] as? Bool { row["open"] = o }
            for p in s["prices"] as? [[String: Any]] ?? [] {
                guard let v = (p["amount"] as? NSNumber)?.doubleValue, v > 0.2 else { continue }
                if text(p["fuelType"]) == "DIE" { row["diesel"] = v } else if text(p["fuelType"]) == "SUP" { row["e5"] = v; row["e10"] = v }
            }
            return row
        }
    }

    /// 3.13: около написано място, дизел и бензин заедно
    private static func austriaNear(_ p: Place, radius: Double) async throws -> [[String: Any]] {
        let here = CLLocation(latitude: p.at.latitude, longitude: p.at.longitude)
        var all: [String: [String: Any]] = [:]
        for fuel in ["diesel", "e5"] {
            for row in try await austria(p.at, fuel: fuel) {
                guard let id = row["id"] as? String, let lat = row["lat"] as? Double, let lng = row["lng"] as? Double else { continue }
                var one = all[id] ?? row
                for f in ["diesel", "e5", "e10"] { if let v = row[f] { one[f] = v } }
                one["dist"] = CLLocation(latitude: lat, longitude: lng).distance(from: here) / 1000
                all[id] = one
            }
        }
        return all.values.filter { (($0["dist"] as? Double) ?? .infinity) <= radius }
            .sorted { (($0["dist"] as? Double) ?? 0) < (($1["dist"] as? Double) ?? 0) }
    }

    static func around(_ at: CLLocationCoordinate2D, src: String, radius: Double, fuel: String) async throws -> [[String: Any]] {
        let p = Place(at: at, name: "", query: String(format: "r%.3f,%.3f", at.latitude, at.longitude))
        switch src {
        case "at": return try await austria(at, fuel: fuel)
        case "tk":
            guard let k = key("tk") else { throw Fail(code: "auth") }
            return try await prices(p, key: k, checking: false).rows
        case "g":
            guard let k = key("g") else { throw Fail(code: "auth") }
            return try await google(p, key: k, radius: radius, checking: false, foreign: true).rows
        default: throw Fail(code: "bad")
        }
    }

    /// Станциите от Apple Карти, без цени
    private static func apple(_ p: Place, radius: Double) async throws -> [[String: Any]] {
        let req = MKLocalPointsOfInterestRequest(center: p.at, radius: radius * 1000)
        req.pointOfInterestFilter = MKPointOfInterestFilter(including: [.gasStation])
        let here = CLLocation(latitude: p.at.latitude, longitude: p.at.longitude)
        let items: [MKMapItem]
        do { items = try await MKLocalSearch(request: req).start().mapItems } catch {
            if (error as? MKError)?.code == .placemarkNotFound { return [] }
            throw Fail(code: "net")
        }
        return items.map { m -> [String: Any] in
            let c = m.placemark.coordinate
            let street = [m.placemark.thoroughfare, m.placemark.subThoroughfare].compactMap { $0 }.joined(separator: " ")
            var row: [String: Any] = ["lat": c.latitude, "lng": c.longitude, "addr": street]
            row["id"] = String(format: "a%.5f,%.5f", c.latitude, c.longitude)
            row["name"] = m.name ?? ""
            row["city"] = m.placemark.locality ?? ""
            row["dist"] = CLLocation(latitude: c.latitude, longitude: c.longitude).distance(from: here) / 1000
            return row
        }
    }

    // MARK: За страницата

    /// 3.14: редът е твърд. Германия: Tankerkönig, Австрия: E-Control, и чак ако не отговорят, Google; накрая станциите от Apple без цени.
    /// Чакането на минутата („wait“) не е „не отговаря“: тогава се чака и Google не се харчи.
    static func near(_ body: [String: Any]) async throws -> [String: Any] {
        let rad = min(200, max(1, (body["rad"] as? NSNumber)?.doubleValue ?? 5))
        let wide = (body["wide"] as? Bool) ?? false
        let p = try await place(body)
        var out: [String: Any] = ["place": p.name, "exact": p.exact], cc = p.cc
        func done(_ src: String, _ at: Date, _ rows: [[String: Any]]) -> [String: Any] {
            out["src"] = src; out["at"] = at.timeIntervalSince1970 * 1000; out["list"] = rows; out["gLeft"] = googleLeft()
            return out
        }
        if cc == "" || cc == "DE", let k = key("tk") {
            do {
                let t = try await prices(p, key: k, checking: false)
                if !t.rows.isEmpty || cc == "DE" { return done("tk", t.at, t.rows) }
                // около мен, но извън Германия
                let here = CLLocation(latitude: p.at.latitude, longitude: p.at.longitude)
                cc = (try? await CLGeocoder().reverseGeocodeLocation(here).first?.isoCountryCode) ?? ""
            } catch let f as Fail where f.code == "auth" || f.code == "http" {
                out["tkErr"] = f.code
            }
        }
        if cc == "AT" {
            do { return done("at", Date(), try await austriaNear(p, radius: rad)) } catch let f as Fail where f.code == "http" { out["tkErr"] = "at" }
        }
        if let k = key("g") {
            do {
                if wide && rad > 5 {
                    let w = try await googleWide(p, key: k, radius: rad)
                    out["wide"] = true; out["part"] = w.part
                    return done("g", w.at, w.rows)
                }
                let t = try await google(p, key: k, radius: min(50, rad), checking: false, foreign: true)
                return done("g", t.at, t.rows)
            } catch let f as Fail where f.code == "limit" { out["gErr"] = "limit" }
        }
        return done("", Date(), try await apple(p, radius: min(50, rad)))
    }

    /// Ключът се проверява с истинска заявка и чак тогава се записва
    static func save(_ body: [String: Any]) async throws {
        let src = (body["src"] as? String) ?? ""
        let raw = ((body["key"] as? String) ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        let berlin = Place(at: CLLocationCoordinate2D(latitude: 52.52, longitude: 13.405), name: "", query: "check")
        switch src {
        case "tk":
            let k = raw.lowercased()
            guard UUID(uuidString: k) != nil else { throw Fail(code: "form") }
            _ = try await prices(berlin, key: k, checking: true)
            lastCall = .distantPast   // проверката е еднократна, списъкът да дойде веднага
            try store(k, src)
        case "g":
            guard raw.count >= 30, raw.count <= 200, raw.allSatisfy({ $0.isASCII && !$0.isWhitespace }) else { throw Fail(code: "form") }
            _ = try await google(berlin, key: raw, radius: 2, checking: true)
            try store(raw, src)
        default:
            throw Fail(code: "bad")
        }
    }

    static func detail(_ id: String) async throws -> [String: Any] {
        guard UUID(uuidString: id) != nil, let k = key("tk") else { throw Fail(code: "bad") }
        let j = try await get("detail.php", ["id": id], key: k)
        let s = j["station"] as? [String: Any] ?? [:]
        var hours: [[String: String]] = []
        for o in s["openingTimes"] as? [[String: Any]] ?? [] {
            hours.append(["t": text(o["text"]), "a": String(text(o["start"]).prefix(5)), "b": String(text(o["end"]).prefix(5))])
        }
        return ["whole": (s["wholeDay"] as? Bool) ?? false, "hours": hours]
    }

    /// 3.21: целият маршрут в избраната навигация. go и fr: TomTom (само краят, `copy` отива в клипборда); a и g: всички точки наведнъж.
    /// copy: само копира. Връща дали приложението се е отворило.
    static func nav(_ body: [String: Any]) async -> Bool {
        let app = (body["app"] as? String) ?? ""
        if let t = body["copy"] as? String, !t.isEmpty, t.count <= 40 { UIPasteboard.general.string = t }
        if app == "copy" { return true }
        func at(_ c: CLLocationCoordinate2D) -> String { String(format: "%.6f,%.6f", c.latitude, c.longitude) }
        guard let to = Route.point(body["to"]) else {   // без цел: TomTom GO само излиза отпред, пътят му остава
            guard app == "go", let u = URL(string: "tomtomgo://") else { return false }
            return await UIApplication.shared.open(u)
        }
        let via = (body["via"] as? [Any] ?? []).compactMap { Route.point($0) }
        var from = Route.point(body["from"])
        // вече си в началото: тръгва се от мястото ти, иначе Карти само показва пътя
        if let a = from, let me = CLLocationManager().location, me.distance(from: CLLocation(latitude: a.latitude, longitude: a.longitude)) < 2_000 { from = nil }
        var c: URLComponents?
        switch app {
        case "go":
            c = URLComponents(string: "tomtomgo://x-callback-url/navigate"); c?.queryItems = [URLQueryItem(name: "destination", value: at(to))]
        case "fr":
            c = URLComponents(string: "geo-navigation:///directions"); c?.queryItems = [URLQueryItem(name: "destination", value: at(to))]
        case "g":
            c = URLComponents(string: "https://www.google.com/maps/dir/")
            var q = [URLQueryItem(name: "api", value: "1"), URLQueryItem(name: "destination", value: at(to)), URLQueryItem(name: "travelmode", value: "driving")]
            if let a = from { q.append(URLQueryItem(name: "origin", value: at(a))) }
            if !via.isEmpty { q.append(URLQueryItem(name: "waypoints", value: via.map { at($0) }.joined(separator: "|"))) }
            if let ids = body["pids"] as? [String], !ids.isEmpty, ids.count == via.count { q.append(URLQueryItem(name: "waypoint_place_ids", value: ids.joined(separator: "|"))) }
            c?.queryItems = q
        case "a":
            guard #available(iOS 18.4, *) else {   // по-старият iOS приема само начало и край
                let items = [from, to].compactMap { $0 }.map { MKMapItem(placemark: MKPlacemark(coordinate: $0)) }
                return MKMapItem.openMaps(with: items, launchOptions: [MKLaunchOptionsDirectionsModeKey: MKLaunchOptionsDirectionsModeDriving])
            }
            c = URLComponents(string: "https://maps.apple.com/directions")
            var q = [URLQueryItem(name: "destination", value: at(to))]
            if let a = from { q.append(URLQueryItem(name: "source", value: at(a))) }
            for p in via { q.append(URLQueryItem(name: "waypoint", value: at(p))) }
            q.append(URLQueryItem(name: "mode", value: "driving"))
            c?.queryItems = q
        default:
            return false
        }
        guard let u = c?.url else { return false }
        return await UIApplication.shared.open(u)
    }

    static func route(_ body: [String: Any]) {
        guard let lat = (body["lat"] as? NSNumber)?.doubleValue, let lng = (body["lng"] as? NSNumber)?.doubleValue, abs(lat) <= 90, abs(lng) <= 180 else { return }
        let m = MKMapItem(placemark: MKPlacemark(coordinate: CLLocationCoordinate2D(latitude: lat, longitude: lng)))
        if let n = body["name"] as? String, !n.isEmpty { m.name = n }
        let show = (body["show"] as? Bool) == true
        if (body["app"] as? String) == "g" {   // 3.14: Google Maps, ако е на телефона, иначе в браузъра
            let at = String(format: "%.6f,%.6f", lat, lng)
            var c = URLComponents(string: show ? "https://www.google.com/maps/search/" : "https://www.google.com/maps/dir/")
            c?.queryItems = [URLQueryItem(name: "api", value: "1"), URLQueryItem(name: show ? "query" : "destination", value: at)] + (show ? [] : [URLQueryItem(name: "travelmode", value: "driving")])
            if let id = body["pid"] as? String, !id.isEmpty { c?.queryItems?.append(URLQueryItem(name: show ? "query_place_id" : "destination_place_id", value: id)) }
            if let u = c?.url { UIApplication.shared.open(u) }
            return
        }
        if show { m.openInMaps(launchOptions: [MKLaunchOptionsMapCenterKey: NSValue(mkCoordinate: m.placemark.coordinate)]); return }
        let how = [MKLaunchOptionsDirectionsModeKey: MKLaunchOptionsDirectionsModeDriving]
        if let a = Route.point(body["from"]) {   // 3.13: целият маршрут, от А до Б
            MKMapItem.openMaps(with: [MKMapItem(placemark: MKPlacemark(coordinate: a)), m], launchOptions: how)
        } else {
            m.openInMaps(launchOptions: how)
        }
    }
}

/// Едно местоположение при поискване; разрешението се иска чак тогава
@MainActor
final class FuelLocator: NSObject, CLLocationManagerDelegate {
    static let shared = FuelLocator()
    private lazy var manager: CLLocationManager = {
        let m = CLLocationManager()
        m.desiredAccuracy = kCLLocationAccuracyHundredMeters
        m.delegate = self
        return m
    }()
    private var waiting: [CheckedContinuation<CLLocation, Error>] = []
    private var round = 0

    /// ask: още не е питано, ok, no
    var status: String {
        switch manager.authorizationStatus {
        case .authorizedAlways, .authorizedWhenInUse: return "ok"
        case .notDetermined: return "ask"
        default: return "no"
        }
    }

    func locate() async throws -> CLLocation {
        if status == "no" { throw Brokers.Fail(code: "noloc") }
        if let l = manager.location, status == "ok", abs(l.timestamp.timeIntervalSinceNow) < 60, l.horizontalAccuracy >= 0, l.horizontalAccuracy < 500 { return l }
        return try await withCheckedThrowingContinuation { c in
            waiting.append(c)
            if status == "ok" { request() } else { manager.requestWhenInUseAuthorization() }
        }
    }

    private func request() {
        round += 1
        let mine = round
        manager.requestLocation()
        Task { @MainActor [weak self] in
            try? await Task.sleep(nanoseconds: 20_000_000_000)
            guard let self, self.round == mine else { return }
            self.finish(.failure(Brokers.Fail(code: "loc")))
        }
    }

    private func finish(_ r: Result<CLLocation, Error>) {
        let w = waiting
        waiting = []
        w.forEach { $0.resume(with: r) }
    }

    nonisolated func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        Task { @MainActor in
            guard !self.waiting.isEmpty else { return }
            switch self.status {
            case "ok": self.request()
            case "no": self.finish(.failure(Brokers.Fail(code: "noloc")))
            default: break
            }
        }
    }

    nonisolated func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        guard let l = locations.last else { return }
        Task { @MainActor in self.finish(.success(l)) }
    }

    nonisolated func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) {
        let denied = (error as? CLError)?.code == .denied
        Task { @MainActor in self.finish(.failure(Brokers.Fail(code: denied ? "noloc" : "loc"))) }
    }
}

/// Мостът от страницата: window.webkit.messageHandlers.fuel.postMessage({action, …}) → Promise
@MainActor
final class FuelBridge: NSObject, WKScriptMessageHandlerWithReply {
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage,
                               replyHandler: @escaping (Any?, String?) -> Void) {
        guard message.frameInfo.isMainFrame, let body = message.body as? [String: Any],
              let action = body["action"] as? String else { replyHandler(nil, "bad|"); return }
        Task { @MainActor in
            do {
                switch action {
                case "status":
                    let st: [String: Any] = ["keys": Fuel.keys(), "loc": FuelLocator.shared.status]
                    replyHandler(st, nil)
                case "near":
                    replyHandler(try await Fuel.near(body), nil)
                case "save":
                    try await Fuel.save(body)
                    replyHandler(["ok": true], nil)
                case "remove":
                    Fuel.removeKey((body["src"] as? String) ?? "")
                    replyHandler(["ok": true], nil)
                case "detail":
                    replyHandler(try await Fuel.detail((body["id"] as? String) ?? ""), nil)
                case "plan":   // 3.12: маршрутът
                    replyHandler(try await Route.plan(body), nil)
                case "hop":   // 3.15: линк от карти
                    replyHandler(try await Links.hop(body), nil)
                case "spot":
                    replyHandler(try await Links.spot(body), nil)
                case "spots":
                    replyHandler(try await Links.spots(body), nil)
                case "open":   // 3.18: къс линк, отворен скрито
                    replyHandler(try await Links.open(body), nil)
                case "gplace":   // 3.18: място по номера му от търсенето на Google
                    replyHandler(try await Links.place(body), nil)
                case "gfind":   // 3.17: адрес от линк на Google
                    replyHandler(try await Fuel.gfind(body), nil)
                case "find":   // 3.13
                    replyHandler(try await Route.find(body), nil)
                case "ways":   // 3.13: до три пътя за избор
                    replyHandler(try await Route.ways(body), nil)
                case "names":
                    replyHandler(await Route.names(body), nil)
                case "along":
                    replyHandler(try await Route.along(body), nil)
                case "where":
                    replyHandler(try await Route.here(body), nil)
                case "tolls":
                    replyHandler(try await Route.tolls(), nil)
                case "roadStart":
                    RoadWatch.shared.start(body)
                    replyHandler(["ok": true], nil)
                case "roadStop":
                    RoadWatch.shared.stop()
                    replyHandler(["ok": true], nil)
                case "pauseStart":   // 3.14
                    RoadWatch.shared.pause(body)
                    replyHandler(["ok": true], nil)
                case "pauseStop":
                    RoadWatch.shared.resume()
                    replyHandler(["ok": true], nil)
                case "pauseInfo":
                    replyHandler(RoadWatch.shared.pauseInfo(), nil)
                case "nav":   // 3.21: целият маршрут в навигацията
                    replyHandler(["ok": await Fuel.nav(body)], nil)
                case "route":
                    Fuel.route(body)
                    replyHandler(["ok": true], nil)
                default:
                    replyHandler(nil, "bad|")
                }
            } catch {
                replyHandler(nil, Brokers.code(error))
            }
        }
    }
}
