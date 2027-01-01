import Foundation
import CoreLocation
import MapKit
import WebKit
import UIKit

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
        // 3.18: с името на приложението. Когато телефонът се представя за браузър на компютър, Google праща страница без адрес (видяно в симулатор)
        r.setValue("Finansi/3.18", forHTTPHeaderField: "User-Agent")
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

    /// 3.18: същият къс линк, но отворен скрито като в браузър. Само когато hop не е дал адрес. Връща докъде е стигнал
    static func open(_ body: [String: Any]) async throws -> [String: Any] {
        guard let s = body["u"] as? String, s.count <= 2000, let u = URL(string: s), short(u) else { throw Fail(code: "link") }
        var last = ""
        let got = await HiddenPage.run(u, seconds: 20) { web in
            guard let now = web.url, !short(now) else { return nil }
            last = now.absoluteString
            return ["ftid=", "?q=", "&q=", "/maps/place/", "!3d", "continue="].contains { last.contains($0) } ? last : nil
        }
        let end = got ?? last
        return ["urls": end.isEmpty ? [] : [end]]
    }

    /// 3.18: линк от търсенето на Google носи само име и номер. Адресът е на самата страница с резултата: взимат се номерът за картите (f) и адресът (t)
    static func place(_ body: [String: Any]) async throws -> [String: Any] {
        let q = String(((body["q"] as? String) ?? "").prefix(200)), k = (body["k"] as? String) ?? ""
        guard !q.isEmpty, k.range(of: "^/[gm]/[A-Za-z0-9_]{1,40}$", options: .regularExpression) != nil else { throw Fail(code: "link") }
        var c = URLComponents(string: "https://www.google.com/search")
        c?.queryItems = [URLQueryItem(name: "q", value: q), URLQueryItem(name: "kgmid", value: k), URLQueryItem(name: "hl", value: "de")]
        guard let u = c?.url else { throw Fail(code: "link") }
        let js = """
        (()=>{const h=document.documentElement.innerHTML,m=h.match(/place\\/fid\\/(0x[0-9a-f]{14,16}:0x[0-9a-f]{8,16})/i)||h.match(/data-fid="(0x[0-9a-f]{14,16}:0x[0-9a-f]{8,16})"/i);
        if(!m)return '';const e=document.querySelector('[data-attrid="kc:/location/location:address"]')||document.querySelector('[data-attrid*="address"]')||document.querySelector('.LrzXr');
        return m[1]+'|'+(e?e.innerText.replace(/^[^:]{2,12}:\\s*/,'').replace(/\\s+/g,' ').trim().slice(0,160):'')})()
        """
        var late = 0   // номерът идва преди адреса: чака се още малко
        let got = await HiddenPage.run(u, seconds: 14) { web in
            guard let r = try? await web.evaluateJavaScript(js) as? String, !r.isEmpty else { return nil }
            late += 1
            return r.hasSuffix("|") && late < 8 ? nil : r
        }
        guard let p = got?.split(separator: "|", maxSplits: 1, omittingEmptySubsequences: false), p.count == 2 else { return [:] }
        return ["f": String(p[0]), "t": String(p[1])]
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

/// 3.18: страница, която се отваря скрито за няколко секунди и изчезва. Нищо не остава на телефона: няма вход, няма запазени бисквитки.
@MainActor
final class HiddenPage: NSObject, WKNavigationDelegate {
    static func run(_ url: URL, seconds: Double, take: @MainActor (WKWebView) async -> String?) async -> String? {
        let conf = WKWebViewConfiguration()
        conf.websiteDataStore = .nonPersistent()
        // страницата за съгласие на Google: отказ на всичко незадължително
        if let c = HTTPCookie(properties: [.domain: ".google.com", .path: "/", .name: "SOCS", .value: "CAI", .secure: "TRUE"]) { await conf.websiteDataStore.httpCookieStore.setCookie(c) }
        let web = WKWebView(frame: CGRect(x: 0, y: 0, width: 1100, height: 900), configuration: conf)
        let guardian = HiddenPage()
        web.navigationDelegate = guardian
        web.customUserAgent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15"
        web.isUserInteractionEnabled = false
        web.accessibilityElementsHidden = true
        web.alpha = 0.011
        let window = UIApplication.shared.connectedScenes.compactMap { ($0 as? UIWindowScene)?.keyWindow }.first
        window?.insertSubview(web, at: 0)
        defer { web.stopLoading(); web.navigationDelegate = nil; web.removeFromSuperview() }
        web.load(URLRequest(url: url, timeoutInterval: seconds))
        let end = Date().addingTimeInterval(seconds)
        while Date() < end {
            try? await Task.sleep(nanoseconds: 250_000_000)
            if let got = await take(web) { return got }
        }
        return nil
    }

    /// Само https: страницата не може да отвори друго приложение
    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction, decisionHandler: @escaping @MainActor (WKNavigationActionPolicy) -> Void) {
        let scheme = navigationAction.request.url?.scheme ?? ""
        decisionHandler(scheme == "https" || scheme == "about" ? .allow : .cancel)
    }
}
