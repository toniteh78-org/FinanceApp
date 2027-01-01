import Foundation
import CoreLocation
import MapKit
import UserNotifications

/// 3.12: маршрут в „Пътувания“.
///
/// - Пътят: Apple Карти (MKDirections), отсечка по отсечка между градовете. Сметките ги прави страницата.
/// - Станциите по пътя: Германия Tankerkönig (с ключ), Австрия E-Control (без ключ), другаде Google (с ключ, брои се от 30-те на ден).
/// - „Тръгвам“: докато пътуваш, местоположението се ползва и на заден план (iPhone го показва горе),
///   за да се провери цената на избраната станция. „Пристигнах“ или 24 часа го спират. Нищо не се пази и не се праща никъде.
@MainActor
enum Route {
    typealias Fail = Brokers.Fail

    /// Google polyline, 5 знака: къс текст вместо хиляди числа
    static func encode(_ pts: [CLLocationCoordinate2D]) -> String {
        var out: [UInt8] = []
        var a = 0, b = 0
        func put(_ v: Int) {
            var x = v < 0 ? ~(v << 1) : v << 1
            while x >= 32 { out.append(UInt8((32 | (x & 31)) + 63)); x >>= 5 }
            out.append(UInt8(x + 63))
        }
        for p in pts {
            let x = Int((p.latitude * 100_000).rounded()), y = Int((p.longitude * 100_000).rounded())
            put(x - a); put(y - b); a = x; b = y
        }
        return String(decoding: out, as: UTF8.self)
    }

    private static func place(_ q: String, _ lang: Locale) async throws -> (CLPlacemark, CLLocationCoordinate2D) {
        let found: [CLPlacemark]
        do { found = try await CLGeocoder().geocodeAddressString(q, in: nil, preferredLocale: lang) } catch {
            throw Fail(code: (error as? CLError)?.code == .network ? "net" : "city", detail: q)
        }
        guard let m = found.first, let l = m.location else { throw Fail(code: "city", detail: q) }
        return (m, l.coordinate)
    }

    /// 3.14: търсачката на Apple връща най-близкото по име („Калафат“ → Калама, Чили). Написаната държава е задължителна,
    /// а без държава първо се гледа Европа. Ако на кирилица го няма, се пробва с латиница.
    static func seek(_ q: String, cc: String, _ lang: Locale) async throws -> (CLPlacemark, CLLocationCoordinate2D)? {
        var words = [q]
        if let t = q.applyingTransform(.toLatin, reverse: false)?.applyingTransform(.stripDiacritics, reverse: false), t != q {
            words += [t, t.replacingOccurrences(of: "K", with: "C").replacingOccurrences(of: "k", with: "c")]
        }
        words = words.reduce(into: []) { if !$0.contains($1) { $0.append($1) } }
        let land = cc.isEmpty ? "" : (Locale(identifier: "en").localizedString(forRegionCode: cc) ?? cc)
        let europe = CLLocationCoordinate2D(latitude: 47, longitude: 18), near = CLCircularRegion(center: europe, radius: 3_000_000, identifier: "eu")
        func good(_ m: CLPlacemark) -> Bool {
            guard let l = m.location, m.locality != nil || m.subLocality != nil || m.thoroughfare != nil || m.subAdministrativeArea != nil || (cc.isEmpty && m.name != nil) else { return false }
            return cc.isEmpty ? l.distance(from: CLLocation(latitude: europe.latitude, longitude: europe.longitude)) < 3_300_000 : m.isoCountryCode == cc
        }
        var far: CLPlacemark?, net = false, said = false
        for w in words {
            do {
                let found = try await CLGeocoder().geocodeAddressString(land.isEmpty ? w : "\(w), \(land)", in: near, preferredLocale: lang)
                said = true
                if let m = found.first(where: good), let l = m.location { return (m, l.coordinate) }
                if far == nil { far = found.first }
            } catch { if (error as? CLError)?.code == .network { net = true } else { said = true } }
            let r = MKLocalSearch.Request()
            r.naturalLanguageQuery = land.isEmpty ? w : "\(w), \(land)"
            r.resultTypes = .address
            r.region = MKCoordinateRegion(center: europe, latitudinalMeters: 5_000_000, longitudinalMeters: 5_000_000)
            if let items = try? await MKLocalSearch(request: r).start().mapItems {
                said = true
                if let m = items.map({ $0.placemark as CLPlacemark }).first(where: good), let l = m.location { return (m, l.coordinate) }
            }
        }
        if net && !said { throw Fail(code: "net") }
        if cc.isEmpty, let m = far, let l = m.location { return (m, l.coordinate) }   // наистина далече и без държава: показва се коя е
        return nil
    }

    /// „Няма връзка“ само когато наистина няма; иначе няма път или Apple Карти не отговаря
    private static func why(_ error: Error) -> String {
        if (error as NSError).domain == NSURLErrorDomain { return "net" }
        switch (error as? MKError)?.code {
        case .serverFailure?, .loadingThrottled?: return "maps"
        default: return "noroute"
        }
    }

    /// 3.13: един град, щом е написан (зелената отметка)
    static func find(_ body: [String: Any]) async throws -> [String: Any] {
        let q = String(((body["n"] as? String) ?? "").prefix(80))
        guard !q.isEmpty else { throw Fail(code: "bad") }
        let lang = Locale(identifier: (body["lang"] as? String) ?? "bg")
        let cc = (body["cc"] as? String) ?? ""
        guard let (m, l) = try await seek(q, cc: cc.count == 2 ? cc : "", lang) else { throw Fail(code: "city", detail: q) }
        return ["n": m.locality ?? m.name ?? q, "lat": l.latitude, "lng": l.longitude, "sub": m.country ?? "", "cc": m.isoCountryCode ?? ""]
    }

    /// Градовете → координати, разстояния и линии
    static func plan(_ body: [String: Any]) async throws -> [String: Any] {
        let list = body["cities"] as? [[String: Any]] ?? []
        guard list.count >= 2, list.count <= 12 else { throw Fail(code: "bad") }
        let lang = Locale(identifier: (body["lang"] as? String) ?? "bg")
        var cities: [[String: Any]] = [], at: [CLLocationCoordinate2D] = []
        for c in list {
            let q = String(((c["n"] as? String) ?? "").prefix(80))
            if let lat = (c["lat"] as? NSNumber)?.doubleValue, let lng = (c["lng"] as? NSNumber)?.doubleValue, abs(lat) <= 90, abs(lng) <= 180 {
                at.append(CLLocationCoordinate2D(latitude: lat, longitude: lng))
                cities.append(["n": q, "lat": lat, "lng": lng, "sub": (c["sub"] as? String) ?? ""])
                continue
            }
            let (m, l) = try await place(q, lang)
            at.append(l)
            cities.append(["n": m.locality ?? m.name ?? q, "lat": l.latitude, "lng": l.longitude, "sub": m.country ?? ""])
        }
        var legs: [Double] = [], lines: [String] = [], mins: [Double] = []
        for i in 1..<at.count {
            let r = MKDirections.Request()
            r.source = MKMapItem(placemark: MKPlacemark(coordinate: at[i - 1]))
            r.destination = MKMapItem(placemark: MKPlacemark(coordinate: at[i]))
            r.transportType = .automobile
            let route: MKRoute
            do {
                guard let best = try await MKDirections(request: r).calculate().routes.first else { throw Fail(code: "noroute", detail: "\(i)") }
                route = best
            } catch let f as Fail { throw f } catch {
                throw Fail(code: why(error), detail: "\(i)")
            }
            legs.append(route.distance / 1000)
            mins.append(route.expectedTravelTime / 60)
            lines.append(line(route))
        }
        return ["cities": cities, "legs": legs, "lines": lines, "mins": mins]
    }

    private static func line(_ route: MKRoute) -> String {
        let n = route.polyline.pointCount
        let raw = route.polyline.points()
        var pts: [CLLocationCoordinate2D] = []
        pts.reserveCapacity(n)
        for k in 0..<n { pts.append(raw[k].coordinate) }
        return encode(pts)
    }

    static func point(_ v: Any?) -> CLLocationCoordinate2D? {
        guard let p = v as? [NSNumber], p.count == 2, abs(p[0].doubleValue) <= 90, abs(p[1].doubleValue) <= 180 else { return nil }
        return CLLocationCoordinate2D(latitude: p[0].doubleValue, longitude: p[1].doubleValue)
    }

    /// 3.13: от А до Б, до три пътя от Apple Карти. Другите пътища идват само когато Apple ги има.
    static func ways(_ body: [String: Any]) async throws -> [String: Any] {
        guard let a = point(body["a"]), let b = point(body["b"]) else { throw Fail(code: "bad") }
        let r = MKDirections.Request()
        r.source = MKMapItem(placemark: MKPlacemark(coordinate: a))
        r.destination = MKMapItem(placemark: MKPlacemark(coordinate: b))
        r.transportType = .automobile
        r.requestsAlternateRoutes = true
        let routes: [MKRoute]
        do { routes = try await MKDirections(request: r).calculate().routes } catch {
            throw Fail(code: why(error), detail: "1")
        }
        guard !routes.isEmpty else { throw Fail(code: "noroute", detail: "1") }
        var out: [[String: Any]] = []
        for w in routes.prefix(3) { out.append(["km": w.distance / 1000, "min": w.expectedTravelTime / 60, "name": w.name, "line": line(w)]) }
        return ["ways": out]
    }

    /// Имената на местата, където се зарежда
    static func names(_ body: [String: Any]) async -> [String: Any] {
        let lang = Locale(identifier: (body["lang"] as? String) ?? "bg")
        var out: [String] = []
        for p in (body["pts"] as? [[Double]] ?? []).prefix(10) where p.count == 2 {
            let m = try? await CLGeocoder().reverseGeocodeLocation(CLLocation(latitude: p[0], longitude: p[1]), preferredLocale: lang).first
            out.append(m?.locality ?? m?.subAdministrativeArea ?? "")
        }
        return ["names": out]
    }

    static func here(_ body: [String: Any]) async throws -> [String: Any] {
        let l = try await FuelLocator.shared.locate(), c = l.coordinate
        var out: [String: Any] = ["lat": c.latitude, "lng": c.longitude]
        if (body["name"] as? Bool) == true {   // 3.13: „Моето място“ с името на града
            let m = try? await CLGeocoder().reverseGeocodeLocation(l, preferredLocale: Locale(identifier: (body["lang"] as? String) ?? "bg")).first
            out["n"] = m?.locality ?? m?.subAdministrativeArea ?? m?.name ?? ""; out["sub"] = m?.country ?? ""; out["cc"] = m?.isoCountryCode ?? ""
        }
        return out
    }

    // MARK: Станции по пътя

    /// pts: точки по пътя, r: радиус около всяка. src: g, at, tk
    static func along(_ body: [String: Any]) async throws -> [String: Any] {
        let src = (body["src"] as? String) ?? ""
        let r = min(50, max(1, (body["r"] as? NSNumber)?.doubleValue ?? 10))
        let fuel = (body["fuel"] as? String) ?? "diesel"
        var all: [String: [String: Any]] = [:], part = false
        for (i, p) in (body["pts"] as? [[Double]] ?? []).prefix(5).enumerated() where p.count == 2 {
            do {
                for row in try await Fuel.around(CLLocationCoordinate2D(latitude: p[0], longitude: p[1]), src: src, radius: r, fuel: fuel) {
                    if let id = row["id"] as? String { all[id] = row }
                }
            } catch {
                if i == 0 { throw error }
                part = true
                break
            }
        }
        return ["list": Array(all.values), "at": Date().timeIntervalSince1970 * 1000, "part": part, "gLeft": Fuel.googleLeft()]
    }

    /// Файлът с винетките и таксите от репото: нови цени без нова версия
    static func tolls() async throws -> [String: Any] {
        guard let u = URL(string: "https://raw.githubusercontent.com/toniteh78-org/FinanceApp/main/data/tolls.json") else { throw Fail(code: "bad") }
        let r = URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
        let res: (Data, URLResponse)
        do { res = try await URLSession.shared.data(for: r) } catch { throw Fail(code: "net") }
        guard (res.1 as? HTTPURLResponse)?.statusCode == 200, res.0.count < 200_000, let s = String(data: res.0, encoding: .utf8) else { throw Fail(code: "http") }
        return ["json": s]
    }
}

/// Докато пътуваш: на всеки 20 минути проверява цената на избраната станция и казва, ако се е сменила
@MainActor
final class RoadWatch: NSObject, CLLocationManagerDelegate {
    static let shared = RoadWatch()

    struct Stop { let id: String; let name: String; let src: String; let fuel: String; let at: CLLocation; let rate: Double; var price: Double }
    private var stops: [Stop] = []
    private var end: CLLocation?
    private var texts: [String: String] = [:]
    private var began = Date.distantPast
    private var checked = Date.distantPast
    private var busy = false
    private lazy var manager: CLLocationManager = {
        let m = CLLocationManager()
        m.delegate = self
        m.desiredAccuracy = kCLLocationAccuracyKilometer
        m.distanceFilter = 2000
        m.activityType = .automotiveNavigation
        m.pausesLocationUpdatesAutomatically = false
        return m
    }()
    private(set) var on = false

    // 3.14: паузата. Ако колата тръгне, а тя още върви, идва известие; часът на тръгването се пази тук, докато страницата го вземе.
    private var paused = false
    private var spot: CLLocation?
    private var said = false
    private var last: CLLocation?
    private static let leftKey = "roadPauseLeft", actKey = "roadPauseAct"

    private func pace() {   // в пауза се гледа по-често дали си се преместил, по пътя стига веднъж на 2 km
        manager.desiredAccuracy = paused ? kCLLocationAccuracyHundredMeters : kCLLocationAccuracyKilometer
        manager.distanceFilter = paused ? 400 : 2000
    }

    private func forget() {
        UserDefaults.standard.removeObject(forKey: Self.leftKey)
        UserDefaults.standard.removeObject(forKey: Self.actKey)
        UNUserNotificationCenter.current().removeDeliveredNotifications(withIdentifiers: ["road-pause"])
    }

    /// keep: приложението е отворено наново по време на същата пауза
    func pause(_ body: [String: Any]) {
        if let t = body["texts"] as? [String: String] { texts.merge(t) { $1 } }
        if (body["keep"] as? Bool) != true { forget(); said = false; spot = nil }
        if let p = Route.point(body["at"]) { spot = CLLocation(latitude: p.latitude, longitude: p.longitude) }
        paused = true
        pace()
        if !on { on = true; began = Date(); listen() }
    }

    func resume() {
        paused = false
        spot = nil
        said = false
        forget()
        pace()
    }

    func pauseInfo() -> [String: Any] {
        let d = UserDefaults.standard
        return ["left": d.double(forKey: Self.leftKey), "act": d.string(forKey: Self.actKey) ?? ""]
    }

    /// Бутоните в известието
    func answer(stop: Bool) {
        if stop {
            UserDefaults.standard.set("stop", forKey: Self.actKey)
            paused = false
            pace()
        } else {
            forget()
            spot = last
            said = false
        }
    }

    private func drove(_ l: CLLocation) {
        guard l.horizontalAccuracy >= 0, l.horizontalAccuracy < 600 else { return }
        last = l
        guard let s = spot else { spot = l; return }
        let d = l.distance(from: s)
        guard !said, d > max(1500, l.horizontalAccuracy * 3) else { return }
        said = true
        // кога е тръгнал: разстоянието назад със сегашната скорост, но между 30 и 110 km/h; затова е „около“
        let v = min(110, max(30, l.speed > 0 ? l.speed * 3.6 : 50))
        let left = l.timestamp.addingTimeInterval(-d / 1000 / v * 3600)
        UserDefaults.standard.set(left.timeIntervalSince1970 * 1000, forKey: Self.leftKey)
        let f = DateFormatter()
        f.dateFormat = "HH:mm"
        let c = UNMutableNotificationContent()
        c.title = texts["ptitle"] ?? ""
        c.body = (texts["pbody"] ?? "%t").replacingOccurrences(of: "%t", with: f.string(from: left))
        c.sound = .default
        c.categoryIdentifier = "ROAD"
        c.userInfo = ["go": texts["go"] ?? "", "nid": "road-pause"]
        UNUserNotificationCenter.current().add(UNNotificationRequest(identifier: "road-pause", content: c, trigger: nil)) { _ in }
    }

    func start(_ body: [String: Any]) {
        stops = (body["stops"] as? [[String: Any]] ?? []).prefix(8).compactMap { d in
            guard let id = d["id"] as? String, let lat = (d["lat"] as? NSNumber)?.doubleValue, let lng = (d["lng"] as? NSNumber)?.doubleValue,
                  let price = (d["price"] as? NSNumber)?.doubleValue, price > 0 else { return nil }
            return Stop(id: id, name: (d["name"] as? String) ?? "", src: (d["src"] as? String) ?? "", fuel: (d["fuel"] as? String) ?? "diesel",
                        at: CLLocation(latitude: lat, longitude: lng), rate: (d["rate"] as? NSNumber)?.doubleValue ?? 1, price: price)
        }
        if let e = body["end"] as? [Double], e.count == 2 { end = CLLocation(latitude: e[0], longitude: e[1]) } else { end = nil }
        texts = body["texts"] as? [String: String] ?? [:]
        began = Date()
        checked = Date()   // цените току-що са гледани
        if (body["paused"] as? Bool) != true { paused = false }
        pace()
        listen()
    }

    private func listen() {
        UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound]) { _, _ in }
        // на заден план само ако приложението има това право, иначе системата го спира
        if (Bundle.main.object(forInfoDictionaryKey: "UIBackgroundModes") as? [String])?.contains("location") == true {
            manager.allowsBackgroundLocationUpdates = true
            manager.showsBackgroundLocationIndicator = true
        }
        if manager.authorizationStatus == .notDetermined { manager.requestWhenInUseAuthorization() }
        on = true
        manager.startUpdatingLocation()
    }

    func stop() {
        on = false
        stops = []
        paused = false
        manager.stopUpdatingLocation()
        manager.allowsBackgroundLocationUpdates = false
    }

    private func moved(_ l: CLLocation) {
        guard on else { return }
        if Date().timeIntervalSince(began) > 86_400 { stop(); return }
        if paused { drove(l); return }
        if let e = end, e.distance(from: l) < 3000 { stop(); return }
        if let s = stops.first, s.at.distance(from: l) < 2500 { stops.removeFirst(); checked = .distantPast }   // стигна я, гледа се следващата
        guard !busy, !stops.isEmpty, Date().timeIntervalSince(checked) >= 1200 else { return }
        busy = true
        checked = Date()
        Task { @MainActor in
            defer { busy = false }
            await check()
        }
    }

    private func check() async {
        guard let s = stops.first, let rows = try? await Fuel.around(s.at.coordinate, src: s.src, radius: 5, fuel: s.fuel), on, stops.first?.id == s.id else { return }
        func price(_ r: [String: Any]) -> Double? { (r[s.fuel] as? NSNumber)?.doubleValue }
        guard let now = rows.first(where: { ($0["id"] as? String) == s.id }).flatMap(price), abs(now - s.price) * s.rate >= 0.005 else { return }
        let was = s.price
        stops[0].price = now
        let euro: (Double) -> String = { String(format: "%.3f €", $0 * s.rate).replacingOccurrences(of: ".", with: ",") }
        let c = UNMutableNotificationContent()
        c.title = (texts["title"] ?? "%n: %p").replacingOccurrences(of: "%n", with: s.name).replacingOccurrences(of: "%p", with: euro(now))
        var text = (texts["body"] ?? "%o").replacingOccurrences(of: "%o", with: euro(was))
        // по-евтина наблизо, но само с цена от последното денонощие
        func fresh(_ r: [String: Any]) -> Bool { s.src != "g" || ((r["upd"] as? [String: Double])?[s.fuel] ?? 0) > (Date().timeIntervalSince1970 - 86_400) * 1000 }
        let other = rows.filter { ($0["id"] as? String) != s.id && ($0["open"] as? Bool) != false && price($0) != nil && fresh($0) }.min { (price($0) ?? 99_999) < (price($1) ?? 99_999) }
        if let o = other, let p = price(o), (now - p) * s.rate >= 0.005 {
            text += " " + (texts["alt"] ?? "%n %p").replacingOccurrences(of: "%n", with: (o["name"] as? String) ?? "").replacingOccurrences(of: "%p", with: euro(p))
        }
        c.body = text
        c.sound = .default
        c.userInfo = ["go": texts["go"] ?? "", "nid": "road-price"]
        try? await UNUserNotificationCenter.current().add(UNNotificationRequest(identifier: "road-price", content: c, trigger: nil))
    }

    nonisolated func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        guard let l = locations.last else { return }
        Task { @MainActor in self.moved(l) }
    }

    nonisolated func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) {}

    nonisolated func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        Task { @MainActor in
            if self.on, self.manager.authorizationStatus == .authorizedWhenInUse || self.manager.authorizationStatus == .authorizedAlways { self.manager.startUpdatingLocation() }
        }
    }
}
