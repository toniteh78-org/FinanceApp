import Foundation
import CoreLocation
import MapKit

/// 3.15: линк от карти в „Друго място“ и от „Споделяне“.
///
/// Какво пише в линка го разчита страницата. Телефонът прави само две неща:
/// - отваря КЪС линк (само на Google и Apple, само https) и връща накъде води, без да зарежда самата карта;
/// - намира адреса на точка или мястото по име, през Apple Карти.
/// Нищо не се пази и към Google не отива нищо освен самия линк.
@MainActor
enum Links {
    typealias Fail = Brokers.Fail

    /// Късите линкове: само те се отварят
    nonisolated static func short(_ u: URL) -> Bool {
        guard u.scheme == "https", u.user == nil, u.port == nil, let h = u.host?.lowercased() else { return false }
        if ["maps.app.goo.gl", "share.google", "g.co", "maps.apple"].contains(h) { return true }
        if h == "goo.gl" { return u.path.hasPrefix("/maps") }
        return ["google.com", "www.google.com"].contains(h) && u.path == "/share.google"
    }

    /// Пази всеки адрес по пътя; продължава само през късите линкове
    private final class Trail: NSObject, URLSessionTaskDelegate, @unchecked Sendable {
        private let lock = NSLock()
        private var list: [String] = []
        var urls: [String] { lock.lock(); defer { lock.unlock() }; return list }
        func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse,
                        newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
            guard let u = request.url else { completionHandler(nil); return }
            lock.lock(); list.append(u.absoluteString); let n = list.count; lock.unlock()
            completionHandler(n < 8 && Links.short(u) ? request : nil)
        }
    }

    static func hop(_ body: [String: Any]) async throws -> [String: Any] {
        guard let s = body["u"] as? String, s.count <= 2000, let u = URL(string: s), short(u) else { throw Fail(code: "link") }
        let conf = URLSessionConfiguration.ephemeral
        conf.httpCookieStorage = nil
        let session = URLSession(configuration: conf)
        defer { session.finishTasksAndInvalidate() }
        var r = URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 15)
        // като компютър: на телефон Google показва страница „Отвори в приложението“ вместо самия адрес
        r.setValue("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15", forHTTPHeaderField: "User-Agent")
        let trail = Trail()
        let res: (Data, URLResponse)
        do { res = try await session.data(for: r, delegate: trail) } catch {
            if !trail.urls.isEmpty { return ["urls": trail.urls] }
            throw Fail(code: "net")
        }
        var urls = trail.urls
        // няма пренасочване: адресът може да е в самата страница
        if (res.1 as? HTTPURLResponse)?.statusCode == 200, res.0.count < 3_000_000, let t = String(data: res.0, encoding: .utf8) {
            let plain = t.replacingOccurrences(of: "\\u003d", with: "=").replacingOccurrences(of: "\\u0026", with: "&").replacingOccurrences(of: "&amp;", with: "&").replacingOccurrences(of: "\\/", with: "/")
            if let re = try? NSRegularExpression(pattern: "https://(?:(?:www|maps)\\.google\\.[a-z.]{2,6}/(?:maps|search|\\?)|maps\\.google\\.[a-z.]{2,6}\\?|maps\\.apple\\.com/)[^\"'<>\\s\\\\]{1,1500}") {
                for m in re.matches(in: plain, range: NSRange(plain.startIndex..., in: plain)).prefix(12) {
                    if let g = Range(m.range, in: plain) { urls.append(String(plain[g])) }
                }
            }
        }
        return ["urls": urls]
    }

    private static func row(_ m: CLPlacemark, _ name: String?) -> [String: Any]? {
        guard let l = m.location else { return nil }
        var street = m.thoroughfare ?? ""
        if !street.isEmpty, let no = m.subThoroughfare { street += " " + no }
        var o: [String: Any] = ["lat": l.coordinate.latitude, "lng": l.coordinate.longitude]
        o["n"] = name ?? ""
        o["st"] = street
        o["ct"] = m.locality ?? m.subAdministrativeArea ?? ""
        o["zip"] = m.postalCode ?? ""
        o["cc"] = m.isoCountryCode ?? ""
        return o
    }

    private static func lang(_ body: [String: Any]) -> Locale { Locale(identifier: (body["lang"] as? String) ?? "de") }

    /// Точка → адрес
    static func spot(_ body: [String: Any]) async throws -> [String: Any] {
        guard let lat = (body["lat"] as? NSNumber)?.doubleValue, let lng = (body["lng"] as? NSNumber)?.doubleValue, abs(lat) <= 90, abs(lng) <= 180 else { throw Fail(code: "link") }
        let found: [CLPlacemark]
        do { found = try await CLGeocoder().reverseGeocodeLocation(CLLocation(latitude: lat, longitude: lng), preferredLocale: lang(body)) } catch {
            if (error as? CLError)?.code == .network { throw Fail(code: "net") }
            return [:]
        }
        return found.first.flatMap { row($0, nil) } ?? [:]
    }

    /// Текст от линка → какво намира Apple: адреси (geo) и места по име (poi). Кое е вярното, решава страницата
    static func spots(_ body: [String: Any]) async throws -> [String: Any] {
        let q = String(((body["q"] as? String) ?? "").prefix(200))
        guard !q.isEmpty else { throw Fail(code: "link") }
        let europe = CLLocationCoordinate2D(latitude: 47, longitude: 18)
        var geo: [[String: Any]] = [], poi: [[String: Any]] = [], net = false, said = false
        for a in (body["alts"] as? [String] ?? []).prefix(3) {
            do {
                geo += try await CLGeocoder().geocodeAddressString(String(a.prefix(200)), in: CLCircularRegion(center: europe, radius: 3_000_000, identifier: "eu"), preferredLocale: lang(body)).compactMap { row($0, nil) }
                said = true
            } catch { if (error as? CLError)?.code == .network { net = true } else { said = true } }
        }
        let r = MKLocalSearch.Request()
        r.naturalLanguageQuery = q
        r.resultTypes = [.pointOfInterest, .address]
        r.region = MKCoordinateRegion(center: europe, latitudinalMeters: 5_000_000, longitudinalMeters: 5_000_000)
        do {
            poi = try await MKLocalSearch(request: r).start().mapItems.prefix(8).compactMap { row($0.placemark, $0.name) }
            said = true
        } catch { if (error as NSError).domain == NSURLErrorDomain { net = true } else { said = true } }
        if net && !said { throw Fail(code: "net") }
        return ["geo": geo, "poi": poi]
    }
}
