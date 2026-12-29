import SwiftUI
import WatchConnectivity
import WidgetKit
import WatchKit

@main
struct FinanceWatchApp: App {
    @WKApplicationDelegateAdaptor private var delegate: WatchDelegate
    @ObservedObject private var store = WatchStore.shared

    // 2.83, както в Trio: връзката тръгва при самото пускане, и на заден план — не чак когато екранът се нарисува
    init() { _ = WatchStore.shared }

    var body: some Scene {
        WindowGroup {
            WatchHome().environmentObject(store)
        }
    }
}

/// 2.83, както в Trio: когато телефонът прати нещо, watchOS буди приложението на заден план.
/// То трябва да остане будно, докато данните дойдат, и чак тогава да каже „готово“. Без това данните се губеха.
final class WatchDelegate: NSObject, WKApplicationDelegate {
    func handle(_ backgroundTasks: Set<WKRefreshBackgroundTask>) {
        for task in backgroundTasks {
            guard task is WKWatchConnectivityRefreshBackgroundTask else { task.setTaskCompletedWithSnapshot(false); continue }
            Task { @MainActor in
                WatchStore.shared.wakes += 1
                await WatchStore.shared.settle()
                task.setTaskCompletedWithSnapshot(false)
            }
        }
    }
}

/// Получава обобщението от iPhone и праща записите към него.
/// 2.80: „Записано“ и край — изпращането е невидимо. Записът се пази тук, докато системата го поеме,
/// а телефонът помни кои е приел, затова нищо не се губи и нищо не се записва два пъти.
final class WatchStore: NSObject, ObservableObject, WCSessionDelegate {
    static let shared = WatchStore()
    @Published var data: WidgetData? = WidgetData.load()
    private static let heldKey = "held", outKey = "outbox"
    private var defaults: UserDefaults { .standard }

    override init() {
        super.init()
        defaults.removeObject(forKey: "waiting")   // старият брояч „Чака телефона“
        #if DEBUG
        if defaults.bool(forKey: "padshot") { data = Self.demo(); return }   // само за снимките в симулатор
        #endif
        if WCSession.isSupported() {
            WCSession.default.delegate = self
            WCSession.default.activate()
        }
        commit()
    }

    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        take(session.receivedApplicationContext)
        DispatchQueue.main.async { if let error { self.why = "act\((error as NSError).code)" }; self.flush(); self.ask() }
    }

    func sessionReachabilityDidChange(_ session: WCSession) {
        guard session.isReachable else { return }
        DispatchQueue.main.async { self.asked = .distantPast; self.flush(); self.ask() }   // току-що се свързаха → пита веднага
    }

    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) {
        take(message)
    }

    /// 2.81: при всяко отваряне часовникът сам иска последните суми, цвета и активите от телефона
    private var asked = Date.distantPast
    func ask() {
        guard WCSession.isSupported(), WCSession.default.activationState == .activated, Date().timeIntervalSince(asked) > 3 else { return }
        asked = Date()
        tell()
        round += 1
        want(60, round)
    }
    /// 2.85: първо „hi“ (стига ли връзката), после сумите. Веднъж с чакане на отговор, веднъж без — който път мине.
    /// Пита пак на 4 секунди, докато сумите дойдат.
    private var round = 0
    private func want(_ left: Int, _ r: Int) {
        guard r == round else { return }   // сумите дойдоха или има по-нов въпрос
        if left < 1 { tell(); return }
        let s = WCSession.default
        if s.isReachable {
            let body: [String: Any] = hello == 0 ? ["hi": 1] : ["want": 1, "have": have]
            if left % 2 == 0 {
                s.sendMessage(body, replyHandler: { [weak self] in self?.take($0) }, errorHandler: { [weak self] e in self?.fail(e) })
            } else {
                s.sendMessage(body, replyHandler: nil, errorHandler: { [weak self] e in self?.fail(e) })
            }
            asksSent += 1
        }
        note()
        DispatchQueue.main.asyncAfter(deadline: .now() + (s.isReachable ? 4 : 2)) { [weak self] in self?.want(left - 1, r) }
    }
    private func fail(_ e: Error) { DispatchQueue.main.async { self.why = "\((e as NSError).code)"; self.note() } }
    private var hello = 0, asksSent = 0

    /// Всичко, което идва от телефона, минава оттук
    private func take(_ payload: [String: Any]) {
        guard !payload.isEmpty else { return }
        DispatchQueue.main.async {
            self.got += 1
            if let h = payload["hi"] as? Int, self.hello == 0 { self.hello = h; self.asked = .distantPast; self.ask() }   // чуват се → веднага сумите
            if payload["none"] != nil { self.why = "none" }
            self.note()
        }
        apply(payload)
    }

    /// Буден на заден план: чака, докато има нещо за получаване (най-много 5 секунди), и го взима
    @MainActor func settle() async {
        guard WCSession.isSupported() else { return }
        let session = WCSession.default, end = Date().addingTimeInterval(5)
        repeat { try? await Task.sleep(nanoseconds: 250_000_000) }
        while (session.activationState != .activated || session.hasContentPending) && Date() < end
        take(session.receivedApplicationContext)
        flush()
    }
    /// Само на празния екран и в Настройки › Часовник: как стои връзката, видяна от часовника
    @Published var link = ""
    var wakes = 0
    private var got = 0
    private func note() {
        let s = WCSession.default
        let t = "e\(why.isEmpty ? "0" : why) a\(s.activationState.rawValue) r\(s.isReachable ? 1 : 0) c\(s.isCompanionAppInstalled ? 1 : 0) p\(s.hasContentPending ? 1 : 0) w\(wakes) s\(asksSent) h\(hello) g\(got)"
        if link != t { link = t }
    }
    private var why = ""   // защо последният въпрос не е минал — вижда се в Настройки › Часовник

    /// 2.82: по пътя на записите (той работи винаги) казва до кога има данни; ако са стари, телефонът праща новите
    private var have: Double { WidgetData.load()?.updated?.timeIntervalSince1970 ?? 0 }
    private func tell() {
        let session = WCSession.default
        guard session.activationState == .activated else { return }
        session.outstandingUserInfoTransfers.filter { $0.userInfo["add"] == nil && $0.userInfo["have"] != nil }.forEach { $0.cancel() }
        note()
        session.transferUserInfo(["have": have, "why": link])
    }

    func session(_ session: WCSession, didReceiveApplicationContext applicationContext: [String: Any]) {
        take(applicationContext)
    }

    func session(_ session: WCSession, didReceiveUserInfo userInfo: [String: Any] = [:]) {
        take(userInfo)
    }

    private func apply(_ payload: [String: Any]) {
        guard let sums = payload["sums"] as? [String: Any] else { return }
        guard JSONSerialization.isValidJSONObject(sums), let raw = try? JSONSerialization.data(withJSONObject: sums),
              let value = try? JSONDecoder().decode(WidgetData.self, from: raw) else {
            DispatchQueue.main.async { self.why = "bad"; self.note() }
            return
        }
        DispatchQueue.main.async { self.round += 1; self.why = "" }   // сумите са тук → спира да пита
        if let current = WidgetData.load(), let a = current.updated, let b = value.updated, a > b, a < Date().addingTimeInterval(120) { return }
        let fresh = WidgetData.load()?.updated != value.updated
        WidgetData.save(value)
        if fresh { DispatchQueue.main.async { self.tell() } }   // „взех ги“
        if let l = value.lang { L10n.current = l }
        Fmt.hidden = value.hideFlag   // 2.65: собствената настройка на часовника
        WidgetCenter.shared.reloadAllTimelines()
        DispatchQueue.main.async { self.data = value }
    }

    // MARK: записи

    /// Записът чака 5 секунди за „Отмени“; пази се и ако приложението бъде затворено дотогава.
    func hold(amount: Double, cat: String, wallet: String?, name: String?) {
        commit()
        var dict: [String: Any] = ["amount": (amount * 100).rounded() / 100, "cat": cat, "type": "expense", "wid": UUID().uuidString]
        if let wallet { dict["wallet"] = wallet }
        if let name, !name.isEmpty { dict["name"] = name }
        guard let json = try? JSONSerialization.data(withJSONObject: dict), let text = String(data: json, encoding: .utf8) else { return }
        defaults.set(text, forKey: Self.heldKey)
    }
    func drop() { defaults.removeObject(forKey: Self.heldKey) }
    func commit() {
        guard let text = defaults.string(forKey: Self.heldKey) else { return }
        defaults.set((defaults.stringArray(forKey: Self.outKey) ?? []) + [text], forKey: Self.outKey)
        defaults.removeObject(forKey: Self.heldKey)
        flush()
    }
    /// Наблизо: веднага. Иначе системата го доставя, щом се свържат.
    private func flush() {
        guard WCSession.isSupported(), WCSession.default.activationState == .activated else { return }
        let session = WCSession.default, list = defaults.stringArray(forKey: Self.outKey) ?? []
        guard !list.isEmpty else { return }
        defaults.removeObject(forKey: Self.outKey)
        for text in list {
            session.transferUserInfo(["add": text, "have": have])
            if session.isReachable { session.sendMessage(["add": text, "want": 1], replyHandler: { [weak self] in self?.take($0) }, errorHandler: { _ in }) }
        }
    }

    #if DEBUG
    static func demo() -> WidgetData {
        var d = WidgetData()
        d.accent = UserDefaults.standard.string(forKey: "accent")
        d.invest = 8145.32; d.investDay = 42.18; d.pfSpark = [70, 68, 72, 78, 77, 86, 84, 83, 92, 94, 99]
        d.quick = [QuickCat(key: "food", name: "Хранителни", color: "#5fb0e0", ico: "cart.fill", art: "groc"), QuickCat(key: "fun", name: "Забавления", color: "#ec4899", ico: "cup.and.saucer.fill", art: "beer"), QuickCat(key: "car", name: "Автомобил", color: "#d4a72c", ico: "car.fill", art: "car")]
        let w: [(String, String, Double)] = [("Виза златна", "#f5a524", 765.43), ("Таргобанк", "#f4603a", 4321.09), ("Спестявания", "#2dd4bf", 12345.67), ("Револют", "#5b9dff", 310.2), ("В брой", "#2fc07f", 150)]
        d.wallets = w.map { WalletItem(id: $0.0, name: $0.0, color: $0.1, bal: $0.2) }
        let a: [(String, String, String, Double, Double)] = [("Bitcoin", "BTC", "#f7931a", 4310, 18.2), ("ETF Свят", "ETF", "#3b82f6", 1790, 9.1), ("Ethereum", "ETH", "#627eea", 1145, -3.4), ("Злато", "GOLD", "#d9a514", 420, 6), ("ICP", "ICP", "#a855f7", 210, -12.1), ("USDC", "USDC", "#2775ca", 150, 0), ("LUNC", "LUNC", "#0f9d8a", 120, -8.5), ("Apple", "AAPL", "#64748b", 96, 4.1), ("Solana", "SOL", "#14b8a6", 88, 2.2), ("XRP", "XRP", "#475569", 61, -1.8), ("Cardano", "ADA", "#3b82f6", 40, 0.9)]
        let coins: [String: String] = ["ETF": "#10B981", "GOLD": "gold"]
        d.pfAssets = a.map { PfAsset(name: $0.0, sym: $0.1, value: $0.3, price: 60000, qty: 0.0718, pnl: $0.4, color: $0.2, freeDate: "2027-01-05", coin: coins[$0.1]) }
        return d
    }
    #endif
}

// MARK: - Цветове

/// 2.89: плътен ярък цвят вместо матовото стъкло. От един цвят прави преливане и избира четлив текст:
/// върху жълто, оранжево и тюркоаз — тъмен, върху останалите — бял.
struct Tone {
    let from: Color, to: Color, edge: Color, glow: Color, text: Color
    let dark: Bool   // текстът е тъмен

    init(_ rgb: (Double, Double, Double)) {
        let (h, l, s) = Self.hls(rgb), deg = h * 360
        if deg >= 22, deg <= 70, s > 0.4 {
            from = Self.color(h, max(l, 0.6), 1); to = Self.color(h - 0.02, 0.5, 0.98); text = Color(red: 0.10, green: 0.06, blue: 0); dark = true
        } else if deg >= 140, deg <= 185, s > 0.4 {
            from = Self.color(h, 0.6, 0.82); to = Self.color(h, 0.42, 0.95); text = Color(red: 0, green: 0.125, blue: 0.10); dark = true
        } else {
            from = Self.fit(h, l, s, 3.6); to = Self.fit(h, l, s, 6.4); text = .white; dark = false
        }
        glow = Color(red: rgb.0, green: rgb.1, blue: rgb.2)
        edge = Color(red: rgb.0 * 0.55 + 0.45, green: rgb.1 * 0.55 + 0.45, blue: rgb.2 * 0.55 + 0.45)
    }
    init(hex: String, or other: Tone) { if let c = Self.rgb(hex) { self.init(c) } else { self = other } }

    static let green = Tone((0.063, 0.725, 0.506)), blue = Tone((0.231, 0.510, 0.965)), violet = Tone((0.545, 0.361, 0.965)), gold = Tone((0.961, 0.710, 0.165))

    static func rgb(_ hex: String) -> (Double, Double, Double)? {
        let t = hex.trimmingCharacters(in: CharacterSet(charactersIn: "#"))
        guard t.count == 6, let v = UInt32(t, radix: 16) else { return nil }
        return (Double((v >> 16) & 0xFF) / 255, Double((v >> 8) & 0xFF) / 255, Double(v & 0xFF) / 255)
    }
    /// същият цвят, потъмнен точно толкова, че белият текст да се чете
    private static func fit(_ h: Double, _ l: Double, _ s: Double, _ contrast: Double) -> Color {
        let sat = min(0.92, s * 1.08)
        var light = l
        while light > 0.05 {
            let c = rgbOf(h, light, sat)
            if 1.05 / (lum(c) + 0.05) >= contrast { break }
            light -= 0.005
        }
        return color(h, light, sat)
    }
    private static func lum(_ c: (Double, Double, Double)) -> Double {
        func f(_ x: Double) -> Double { x <= 0.04045 ? x / 12.92 : pow((x + 0.055) / 1.055, 2.4) }
        return 0.2126 * f(c.0) + 0.7152 * f(c.1) + 0.0722 * f(c.2)
    }
    private static func hls(_ c: (Double, Double, Double)) -> (Double, Double, Double) {
        let mx = max(c.0, c.1, c.2), mn = min(c.0, c.1, c.2), l = (mx + mn) / 2, d = mx - mn
        guard d > 0.0001 else { return (0, l, 0) }
        let s = l <= 0.5 ? d / (mx + mn) : d / (2 - mx - mn)
        var h: Double
        if mx == c.0 { h = (c.1 - c.2) / d } else if mx == c.1 { h = 2 + (c.2 - c.0) / d } else { h = 4 + (c.0 - c.1) / d }
        h /= 6
        if h < 0 { h += 1 }
        return (h, l, s)
    }
    private static func rgbOf(_ h: Double, _ l: Double, _ s: Double) -> (Double, Double, Double) {
        let m2 = l <= 0.5 ? l * (1 + s) : l + s - l * s, m1 = 2 * l - m2
        func v(_ x: Double) -> Double {
            var t = x.truncatingRemainder(dividingBy: 1)
            if t < 0 { t += 1 }
            if t < 1 / 6 { return m1 + (m2 - m1) * t * 6 }
            if t < 0.5 { return m2 }
            if t < 2 / 3 { return m1 + (m2 - m1) * (2 / 3 - t) * 6 }
            return m1
        }
        return (v(h + 1 / 3), v(h), v(h - 1 / 3))
    }
    private static func color(_ h: Double, _ l: Double, _ s: Double) -> Color {
        let c = rgbOf(h, l, s)
        return Color(red: c.0, green: c.1, blue: c.2)
    }
}
extension WidgetData {
    /// цветът на темата от телефона, готов за бутон
    var tone: Tone {
        let p = (accent ?? "").split(separator: ",").compactMap { Double($0.trimmingCharacters(in: .whitespaces)) }
        return p.count == 3 ? Tone((p[0] / 255, p[1] / 255, p[2] / 255)) : .violet
    }
}

struct Vivid<S: InsettableShape>: ViewModifier {
    let shape: S
    let tone: Tone

    func body(content: Content) -> some View {
        content
            .foregroundStyle(tone.text)
            .background(
                ZStack {
                    shape.fill(LinearGradient(colors: [tone.from, tone.to], startPoint: .topLeading, endPoint: .bottomTrailing))
                    shape.fill(LinearGradient(stops: [.init(color: .white.opacity(0.24), location: 0), .init(color: .white.opacity(0), location: 0.4)], startPoint: .top, endPoint: .bottom))
                    shape.strokeBorder(tone.edge, lineWidth: 1.2)
                }
                .shadow(color: tone.glow.opacity(0.45), radius: 3.5, x: 0, y: 2)
            )
    }
}
/// 2.91: рисунките от телефона (същите 64); без рисунка — старият знак
struct Art: View {
    let key: String?
    let sym: String
    let s: CGFloat
    var body: some View {
        if let k = key, UIImage(named: "art-" + k) != nil {
            Image("art-" + k).resizable().interpolation(.high).scaledToFit().frame(width: s, height: s)
                .shadow(color: Color(red: 0.02, green: 0.04, blue: 0.1).opacity(0.45), radius: 1.5, x: 0, y: 1.5)
        } else {
            Image(systemName: sym).font(.system(size: s * 0.6, weight: .semibold)).frame(width: s, height: s)
        }
    }
}
/// отблясък като на телефона: дъга светлина в горната част
struct Gloss: View {
    var body: some View {
        GeometryReader { g in
            Ellipse()
                .fill(LinearGradient(colors: [.white.opacity(0.5), .white.opacity(0.05)], startPoint: .top, endPoint: .bottom))
                .frame(width: g.size.width * 1.24, height: g.size.height * 0.76)
                .offset(x: -g.size.width * 0.12, y: -g.size.height * 0.36)
        }
        .allowsHitTesting(false)
    }
}
extension View {
    func vivid(_ tone: Tone, _ radius: CGFloat) -> some View { modifier(Vivid(shape: RoundedRectangle(cornerRadius: radius, style: .continuous), tone: tone)) }
    func vividCircle(_ tone: Tone) -> some View { modifier(Vivid(shape: Circle(), tone: tone)) }
    func vividCapsule(_ tone: Tone) -> some View { modifier(Vivid(shape: Capsule(), tone: tone)) }
    /// чистият тъмен клавиш
    func padKey(_ radius: CGFloat) -> some View {
        background(RoundedRectangle(cornerRadius: radius, style: .continuous).fill(Color(red: 0.149, green: 0.153, blue: 0.176)))
    }
}

/// Фонът: черно с една светлина в цвета на темата от телефона
struct Glow: View {
    let accent: Color
    var body: some View {
        GeometryReader { g in
            ZStack {
                Color.black
                RadialGradient(colors: [accent.opacity(0.78), accent.opacity(0)], center: UnitPoint(x: 0.92, y: 0), startRadius: 0, endRadius: g.size.width * 0.85)
                RadialGradient(colors: [accent.opacity(0.38), accent.opacity(0)], center: UnitPoint(x: 0, y: 1), startRadius: 0, endRadius: g.size.width * 0.7)
            }
        }
        .ignoresSafeArea()
    }
}

enum WC {
    static let up = Color(red: 0.365, green: 0.949, blue: 0.627)
    static let down = Color(red: 1, green: 0.545, blue: 0.584)
    /// току-що въведеното се вижда и когато сумите са скрити
    static func typed(_ v: Double) -> String { String(format: "%.2f €", v).replacingOccurrences(of: ".", with: ",") }
    static func pct(_ p: Double) -> String {
        (p > 0.049 ? "+" : p < -0.049 ? "−" : "") + String(format: "%.1f%%", abs(p)).replacingOccurrences(of: ".", with: ",")
    }
    static func col(_ p: Double) -> Color { p > 0.049 ? up : p < -0.049 ? down : Color(white: 0.9) }
}

// MARK: - Начало

/// Какво е отворено над двата екрана
enum WatchStep: Equatable { case cat, wallet, done, grid }

struct WatchHome: View {
    @EnvironmentObject private var store: WatchStore
    @Environment(\.scenePhase) private var phase
    @State private var page = 0
    @State private var step: WatchStep?
    @State private var text = ""
    @State private var cat: QuickCat?

    private var amount: Double { Double(text.replacingOccurrences(of: ",", with: ".")) ?? 0 }

    var body: some View {
        Group {
            if let d = store.data {
                ZStack {
                    TabView(selection: $page) {
                        PadPage(text: $text, next: { step = .cat }).tag(0)
                        PortfolioPage(d: d, open: { step = .grid }).tag(1)
                    }
                    .tabViewStyle(.verticalPage)
                    .opacity(step == nil ? 1 : 0)
                    .allowsHitTesting(step == nil)
                    switch step {
                    case .cat: CatStep(d: d, amount: amount, back: { step = nil }, pick: { cat = $0; toWallet(d) })
                    case .wallet: WalletStep(d: d, back: { step = .cat }, pick: { save($0) })
                    case .done: DoneStep(accent: d.accentColor, tone: d.tone, amount: amount, undo: { store.drop(); step = nil }, close: { store.commit(); reset() })
                    case .grid: GridStep(d: d, back: { step = nil })
                    case nil: EmptyView()
                    }
                }
                .animation(.easeInOut(duration: 0.16), value: step)
            } else {
                VStack(spacing: 8) {
                    Image(systemName: "iphone").font(.largeTitle)
                    Text(L10n.t("Отвори Финанси на iPhone, за да дойдат данните."))
                        .font(.footnote)
                        .multilineTextAlignment(.center)
                    Text(store.link).font(.system(size: 9)).foregroundStyle(.secondary)
                }
            }
        }
        #if DEBUG
        .onAppear { if UserDefaults.standard.string(forKey: "page") == "portfolio" { page = 1 } }
        #endif
        .onChange(of: phase) { _, now in   // китката надолу → записът тръгва веднага, не се губи
            if now != .active, step == .done { store.commit(); reset() }
            if now == .active { store.ask() }
        }
        .onOpenURL { url in
            if step == .done { store.commit(); reset() }
            if url.host == "add" { step = nil; page = 0 }
            if url.host == "portfolio" { step = nil; page = 1 }
        }
    }

    private func toWallet(_ d: WidgetData) {
        let w = d.wallets ?? []
        if w.isEmpty { save(nil) } else { step = .wallet }   // 3.02: сметката я избираш ти, дори да е само една
    }
    private func save(_ w: WalletItem?) {
        store.hold(amount: amount, cat: cat?.key ?? "_none", wallet: w?.id, name: nil)
        WKInterfaceDevice.current().play(.success)
        step = .done
    }
    private func reset() { text = ""; cat = nil; step = nil }
}

// MARK: - 1. Въвеждане

/// бутон, който не посивява, докато още няма сума
struct Steady: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View { configuration.label.opacity(configuration.isPressed ? 0.7 : 1) }
}

/// Клавишите и сумата са на същите места и със същата големина като досега (части от екрана); сменен е само видът.
/// 2.89: чиста тъмна клавиатура; цветна е само сумата, когато води напред.
struct PadPage: View {
    @Binding var text: String
    var next: () -> Void

    private var on: Bool { (Double(text.replacingOccurrences(of: ",", with: ".")) ?? 0) > 0.004 }

    private func press(_ k: String) {
        if k == "del" { if !text.isEmpty { text.removeLast() }; return }
        if k == "," { if text.contains(",") { return }; text = (text.isEmpty ? "0" : text) + ","; return }
        if let c = text.firstIndex(of: ",") { if text.distance(from: c, to: text.endIndex) > 2 { return } }
        else if text.count >= 6 { return }
        if text == "0" { text = k } else { text += k }
        WKInterfaceDevice.current().play(.click)
    }

    private func key(_ k: String, _ r: CGFloat, _ fs: CGFloat) -> some View {
        Button { press(k) } label: {
            Group {
                if k == "del" { Image(systemName: "delete.left").font(.system(size: fs * 0.8, weight: .bold)) }
                else if k == "," { Text(",").font(.system(size: fs, weight: .bold)).offset(y: -fs * 0.22) }
                else { Text(k).font(.system(size: fs, weight: .bold)) }
            }
            .foregroundStyle(Color.white)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .padKey(r)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    var body: some View {
        GeometryReader { outer in
            let inset = outer.safeAreaInsets.top
            GeometryReader { g in
                let w = g.size.width, h = g.size.height
                let top = max(inset, h * 0.17)
                let gap = max(3, h * 0.016)
                let barH = min(top * 0.82, h * 0.17)
                let bottom = h * 0.035
                let rowH = (h - top - bottom - gap * 3) / 4
                let fs = min(rowH * 0.62, w * 0.15)
                VStack(spacing: 0) {
                    ZStack {
                        Button { if on { next() } } label: { sum(w, barH) }
                            .buttonStyle(Steady())
                            .disabled(!on)
                            .accessibilityIdentifier("padNext")
                            .offset(x: text.isEmpty ? 0 : -w * 0.035)   // часът е вдясно
                        if !text.isEmpty {
                            Button { text = "" } label: {
                                Image(systemName: "xmark").font(.system(size: barH * 0.42, weight: .heavy)).foregroundStyle(.white)
                                    .frame(width: barH, height: barH).padKey(barH / 2).contentShape(Circle())
                            }
                            .buttonStyle(.plain)
                            .accessibilityIdentifier("padClose")
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.leading, w * 0.055)
                        }
                    }
                    .frame(width: w, height: top)
                    VStack(spacing: gap) {
                        ForEach([["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], [",", "0", "del"]], id: \.self) { row in
                            HStack(spacing: gap) {
                                ForEach(row, id: \.self) { k in
                                    key(k, rowH * 0.3, fs).accessibilityIdentifier("k" + k)
                                }
                            }
                            .frame(height: rowH)
                        }
                    }
                    .padding(.horizontal, w * 0.045)
                    Spacer(minLength: 0)
                }
            }
            .ignoresSafeArea()
        }
        .background(Color.black.ignoresSafeArea())
        .toolbar(.hidden, for: .navigationBar)
    }

    /// Празно: едра сума отляво. Пишеш ли — зелен бутон, който води напред
    @ViewBuilder private func sum(_ w: CGFloat, _ barH: CGFloat) -> some View {
        let label = HStack(alignment: .firstTextBaseline, spacing: 3) {
            Text(text.isEmpty ? "0" : text).font(.system(size: barH * (text.isEmpty ? 0.76 : 0.6), weight: .heavy))
            Text("€").font(.system(size: barH * (text.isEmpty ? 0.56 : 0.44), weight: .bold))
        }
        .lineLimit(1).minimumScaleFactor(0.45)
        if text.isEmpty {
            label.foregroundStyle(Color.white).padding(.leading, w * 0.075).frame(width: w, height: barH, alignment: .leading)
        } else if on {
            label.padding(.horizontal, 4).frame(width: w * 0.39, height: barH).vivid(.green, barH * 0.4).contentShape(Rectangle())
        } else {
            label.foregroundStyle(Color.white).padding(.horizontal, 4).frame(width: w * 0.39, height: barH).padKey(barH * 0.4)
        }
    }
}

// MARK: - обща рамка: заглавие горе вляво (и назад), часът е вдясно

struct StepFrame<Content: View>: View {
    let accent: Color
    let title: String
    var back: (() -> Void)?
    @ViewBuilder var content: (CGSize) -> Content

    var body: some View {
        GeometryReader { outer in
            let inset = outer.safeAreaInsets.top
            GeometryReader { g in
                let h = g.size.height, w = g.size.width, top = max(inset, h * 0.17)
                VStack(spacing: 0) {
                    HStack(spacing: 0) {
                        Button { back?() } label: {
                            HStack(spacing: 4) {
                                if back != nil { Image(systemName: "chevron.left").font(.system(size: w * 0.07, weight: .heavy)).foregroundStyle(.white.opacity(0.75)) }
                                Text(title).font(.system(size: w * 0.088, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6).foregroundStyle(.white)
                            }
                            .frame(maxHeight: .infinity)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain).allowsHitTesting(back != nil)
                        .accessibilityIdentifier("back")
                        Spacer(minLength: 0)
                    }
                    .frame(width: w * 0.6, height: top)
                    .padding(.leading, w * 0.075)
                    .frame(width: w, alignment: .leading)
                    .zIndex(1)   // 2.81: списъкът отдолу се простира и под заглавието и взимаше натискането на стрелката
                    content(CGSize(width: w, height: h - top))
                        .frame(width: w, height: h - top, alignment: .top)
                        .clipped()   // 2.89: редовете не минават под заглавието и часа
                        .contentShape(Rectangle())
                }
            }
            .ignoresSafeArea()
        }
        .background(Glow(accent: accent))
        // плъзване надясно = назад
        .simultaneousGesture(DragGesture(minimumDistance: 24).onEnded { v in
            if v.translation.width > 45, abs(v.translation.height) < 34 { back?() }
        }, including: back == nil ? .subviews : .all)
    }
}

/// 2. За какво: твоите три и „Без“
struct CatStep: View {
    let d: WidgetData
    let amount: Double
    var back: () -> Void
    var pick: (QuickCat?) -> Void

    var body: some View {
        let list = Array((d.quick ?? []).prefix(3))
        let cells: [QuickCat?] = list.map { Optional($0) } + [nil]
        StepFrame(accent: d.accentColor, title: WC.typed(amount), back: back) { s in
            let gap = s.width * 0.035, side = s.width * 0.045
            let rows = CGFloat((cells.count + 1) / 2), hh = (s.height - gap * (rows - 1) - s.width * 0.06) / rows
            LazyVGrid(columns: [GridItem(.flexible(), spacing: gap), GridItem(.flexible())], spacing: gap) {
                ForEach(Array(cells.enumerated()), id: \.offset) { i, c in
                    Button { pick(c) } label: {
                        VStack(spacing: hh * 0.02) {
                            Art(key: c == nil ? "notag" : c?.art, sym: c.map { CatSym.of($0) } ?? "tag", s: hh * 0.55)
                            Text(c.map { CatSym.short($0.name) } ?? L10n.t("Без")).font(.system(size: s.width * 0.069, weight: .bold))
                                .lineLimit(1).minimumScaleFactor(0.6).padding(.horizontal, 5)
                        }
                        .frame(maxWidth: .infinity).frame(height: hh)
                        .background(Gloss().clipShape(RoundedRectangle(cornerRadius: hh * 0.27, style: .continuous)))
                        .vivid(c.map { Tone(hex: $0.color, or: d.tone) } ?? d.tone, hh * 0.27)
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityIdentifier(c == nil ? "catNone" : "cat\(i)")
                }
            }
            .padding(.horizontal, side)
        }
    }
}

/// 3. Откъде: сметките в реда от телефона; още — с коронка или слайд
struct WalletStep: View {
    let d: WidgetData
    var back: () -> Void
    var pick: (WalletItem) -> Void

    var body: some View {
        StepFrame(accent: d.accentColor, title: L10n.t("Откъде"), back: back) { s in
            let gap = s.width * 0.03, hh = s.height * 0.264
            ScrollView {
                VStack(spacing: gap) {
                    ForEach(Array((d.wallets ?? []).enumerated()), id: \.element.id) { i, w in
                        Button { pick(w) } label: {
                            VStack(alignment: .leading, spacing: 1) {
                                Text(w.name).font(.system(size: s.width * 0.083, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.65)
                                Text(Fmt.eur2(w.bal)).font(.system(size: s.width * 0.073, weight: .bold)).lineLimit(1).minimumScaleFactor(0.65).privacySensitive()
                            }
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.leading, s.width * 0.068).padding(.trailing, 8)
                            .frame(height: hh)
                            .vivid(Tone(hex: w.color, or: d.tone), hh * 0.31)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("wallet\(i)")
                    }
                }
                .padding(.horizontal, s.width * 0.045)
                .padding(.bottom, s.width * 0.09)
            }
        }
    }
}

/// 4. Записано: 5 секунди за „Отмени“, после се затваря само
struct DoneStep: View {
    let accent: Color
    let tone: Tone
    let amount: Double
    var undo: () -> Void
    var close: () -> Void
    @State private var left = 5

    var body: some View {
        StepFrame(accent: accent, title: "", back: nil) { s in
            VStack(spacing: s.height * 0.04) {
                Image(systemName: "checkmark").font(.system(size: s.height * 0.17, weight: .heavy))
                    .frame(width: s.height * 0.35, height: s.height * 0.35).vividCircle(.green)
                VStack(spacing: 2) {
                    Text(WC.typed(amount)).font(.system(size: s.width * 0.18, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.5).foregroundStyle(.white)
                    Text(L10n.t("Записано")).font(.system(size: s.width * 0.088, weight: .heavy)).foregroundStyle(WC.up)
                }
                Button { undo() } label: {
                    Text(L10n.t("Отмени") + " · \(left)").font(.system(size: s.width * 0.074, weight: .bold)).monospacedDigit()
                        .frame(width: s.width * 0.6, height: s.height * 0.185).vividCapsule(tone).contentShape(Capsule())
                }
                .buttonStyle(.plain)
                .accessibilityIdentifier("undo")
            }
            .padding(.horizontal, 6)
        }
        .task {
            while left > 0 {
                try? await Task.sleep(nanoseconds: 1_000_000_000)
                if Task.isCancelled { return }
                left -= 1
            }
            close()
        }
    }
}

// MARK: - Портфолио

struct Coin: View {
    let a: PfAsset
    let s: CGFloat
    var body: some View {
        let sym = a.sym.isEmpty ? a.name : a.sym
        let gold = a.coin == "gold"
        let col = gold ? Color(red: 0.706, green: 0.475, blue: 0.059) : Color(hex: a.coin ?? a.color) ?? .orange
        ZStack {
            // 2.91: стъкло като на телефона
            Circle().fill(col)
            Circle().fill(LinearGradient(stops: [.init(color: .white.opacity(0.28), location: 0), .init(color: .white.opacity(0), location: 0.38), .init(color: .black.opacity(0.32), location: 1)], startPoint: .topLeading, endPoint: .bottomTrailing))
            Circle().fill(RadialGradient(colors: [.white.opacity(0.5), .white.opacity(0)], center: UnitPoint(x: 0.5, y: 1.05), startRadius: 0, endRadius: s * 0.45))
            Gloss().clipShape(Circle())
            Circle().strokeBorder(LinearGradient(colors: [.white.opacity(0.95), .white.opacity(0.25), .white.opacity(0.75)], startPoint: .topLeading, endPoint: .bottomTrailing), lineWidth: max(1, s * 0.035))
            if gold { Art(key: "gold", sym: "circle.hexagongrid.fill", s: s * 0.74) }
            else if sym.uppercased() == "BTC" { Image(systemName: "bitcoinsign").font(.system(size: s * 0.56, weight: .heavy)) }
            else { Text(String(sym.prefix(sym.count > 4 ? 2 : 4))).font(.system(size: s * (sym.count > 2 && sym.count < 5 ? 0.31 : 0.42), weight: .heavy)).lineLimit(1).minimumScaleFactor(0.5).padding(1) }
        }
        .foregroundStyle(.white)
        .frame(width: s, height: s)
    }
}

/// Общо, днес, линията и вход към всички активи
struct PortfolioPage: View {
    let d: WidgetData
    var open: () -> Void

    var body: some View {
        let list = d.pfAssets ?? []
        StepFrame(accent: d.accentColor, title: L10n.t("Портфолио"), back: nil) { s in
            VStack(alignment: .leading, spacing: 0) {
                Text(Fmt.eur2(d.invest)).font(.system(size: s.width * 0.21, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.45).foregroundStyle(.white).privacySensitive()
                    .padding(.horizontal, s.width * 0.08)
                if let day = d.investDay {
                    HStack(spacing: 4) {
                        Text((day >= 0 ? "+" : "−") + Fmt.eur2(abs(day))).foregroundStyle(day >= 0 ? WC.up : WC.down).privacySensitive()
                        Text(L10n.t("днес")).foregroundStyle(.white)
                    }
                    .font(.system(size: s.width * 0.08, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6)
                    .padding(.horizontal, s.width * 0.085)
                }
                Spark(values: d.pfSpark ?? []).frame(maxHeight: .infinity).padding(.vertical, 5).padding(.trailing, s.width * 0.1)
                if list.isEmpty {
                    Text(L10n.t("Добави активи в приложението на iPhone.")).font(.footnote).foregroundStyle(.secondary).padding(.horizontal, 12).padding(.bottom, 12)
                } else {
                    Button { open() } label: {
                        HStack(spacing: 8) {
                            HStack(spacing: -s.width * 0.04) { ForEach(list.prefix(3)) { Coin(a: $0, s: s.width * 0.135) } }
                            Text("\(list.count) " + L10n.t(list.count == 1 ? "актив" : "актива")).font(.system(size: s.width * 0.078, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6).layoutPriority(1)
                            Spacer(minLength: 0)
                            Image(systemName: "chevron.right").font(.system(size: s.width * 0.07, weight: .bold))
                        }
                        .padding(.leading, s.width * 0.04).padding(.trailing, s.width * 0.07)
                        .frame(height: s.height * 0.25)
                        .vividCapsule(d.tone).contentShape(Capsule())
                    }
                    .buttonStyle(.plain)
                    .accessibilityIdentifier("assets")
                    .padding(.horizontal, s.width * 0.055).padding(.bottom, s.width * 0.055)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}

struct Spark: View {
    let values: [Double]
    var body: some View {
        GeometryReader { g in
            let v = values.count > 1 ? values : [0, 0]
            let mn = v.min() ?? 0, mx = v.max() ?? 1, rg = max(mx - mn, 0.0001)
            let pts = v.enumerated().map { i, x in CGPoint(x: g.size.width * CGFloat(i) / CGFloat(v.count - 1), y: 4 + (g.size.height - 8) * (1 - CGFloat((x - mn) / rg))) }
            let line = Path { p in p.move(to: pts[0]); pts.dropFirst().forEach { p.addLine(to: $0) } }
            let up = (v.last ?? 0) >= (v.first ?? 0)
            let a = up ? Color(red: 0.133, green: 0.827, blue: 0.933) : Color(red: 0.984, green: 0.573, blue: 0.235), b = up ? Color(red: 0.29, green: 0.87, blue: 0.502) : Color(red: 0.984, green: 0.443, blue: 0.522)
            ZStack {
                Path { p in p.addPath(line); p.addLine(to: CGPoint(x: g.size.width, y: g.size.height)); p.addLine(to: CGPoint(x: 0, y: g.size.height)); p.closeSubpath() }
                    .fill(LinearGradient(colors: [b.opacity(0.5), b.opacity(0)], startPoint: .top, endPoint: .bottom))
                line.stroke(LinearGradient(colors: [a, b], startPoint: .leading, endPoint: .trailing), style: StrokeStyle(lineWidth: 3.4, lineCap: .round, lineJoin: .round))
                Circle().fill(.white).overlay(Circle().strokeBorder(b, lineWidth: 2)).frame(width: 10, height: 10).position(pts[pts.count - 1])
            }
        }
    }
}

/// 2.89: всеки актив е на свой ред, цял в своя цвят; още — с коронка или слайд; натискаш и го виждаш отблизо
struct GridStep: View {
    let d: WidgetData
    var back: () -> Void
    @State private var one: PfAsset?

    var body: some View {
        ZStack {
            StepFrame(accent: d.accentColor, title: L10n.t("Активи"), back: back) { s in
                ScrollView {
                    VStack(spacing: s.width * 0.03) {
                        ForEach(Array((d.pfAssets ?? []).enumerated()), id: \.offset) { i, a in
                            Button { one = a } label: { row(a, s) }
                                .buttonStyle(.plain)
                                .accessibilityIdentifier("asset\(i)")
                        }
                    }
                    .padding(.horizontal, s.width * 0.045).padding(.bottom, s.width * 0.09)
                }
            }
            .opacity(one == nil ? 1 : 0).allowsHitTesting(one == nil)
            if let a = one { AssetStep(a: a, accent: Color(hex: a.color) ?? d.accentColor, back: { one = nil }) }
        }
        .animation(.easeInOut(duration: 0.16), value: one)
    }

    private func row(_ a: PfAsset, _ s: CGSize) -> some View {
        HStack(spacing: s.width * 0.039) {
            Coin(a: a, s: s.width * 0.17)
            VStack(alignment: .leading, spacing: 1) {
                HStack(spacing: 4) {
                    Text(a.name).font(.system(size: s.width * 0.066, weight: .bold)).lineLimit(1).minimumScaleFactor(0.75)
                    Spacer(minLength: 0)
                    Text(a.pnl.map { WC.pct($0) } ?? "—").font(.system(size: s.width * 0.06, weight: .heavy)).foregroundStyle(WC.col(a.pnl ?? 0)).lineLimit(1).fixedSize()
                        .padding(.horizontal, s.width * 0.029).padding(.vertical, s.width * 0.012)
                        .background(RoundedRectangle(cornerRadius: s.width * 0.044, style: .continuous).fill(Color.black.opacity(0.72)))
                }
                Text(a.price > 0 ? Fmt.eur2(a.value) : L10n.t("няма цена")).font(.system(size: s.width * 0.092, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6).privacySensitive()
            }
        }
        .padding(.horizontal, s.width * 0.039)
        .frame(maxWidth: .infinity).frame(height: s.height * 0.264)
        .vivid(Tone(hex: a.color, or: d.tone), s.width * 0.083)
        .contentShape(Rectangle())
    }
}

/// Един актив: стойност, печалба, колко имаш, цена, кога е без данък
struct AssetStep: View {
    let a: PfAsset
    let accent: Color
    var back: () -> Void

    var body: some View {
        StepFrame(accent: accent, title: a.name, back: back) { s in
            VStack(alignment: .leading, spacing: 0) {
                Text(a.price > 0 ? Fmt.eur2(a.value) : L10n.t("няма цена")).font(.system(size: s.width * 0.2, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.45).foregroundStyle(.white).privacySensitive().padding(.horizontal, s.width * 0.03)
                if let p = a.pnl {
                    HStack(spacing: 4) { Text(WC.pct(p)).foregroundStyle(WC.col(p)); Text(L10n.t("печалба")).foregroundStyle(.white) }
                        .font(.system(size: s.width * 0.08, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6).padding(.horizontal, s.width * 0.035)
                }
                Spacer(minLength: 3)
                VStack(spacing: s.width * 0.024) {
                    row(L10n.t("Имаш"), Fmt.qty(a.qty) + " " + a.sym, .blue, s)
                    row(L10n.t("Цена"), a.price > 0 ? Fmt.eur2(a.price) : L10n.t("няма цена"), .violet, s)
                    if let f = a.freeDate, let days = WidgetData.days(to: f) {
                        row(L10n.t("Без данък"), days <= 0 ? L10n.t("сега") : L10n.inDays(days, nil), .gold, s)
                    }
                }
            }
            .padding(.horizontal, s.width * 0.045).padding(.bottom, s.width * 0.07)
        }
    }
    private func row(_ k: String, _ v: String, _ c: Tone, _ s: CGSize) -> some View {
        HStack(spacing: 6) {
            Text(k); Spacer(minLength: 2)
            Text(v).fontWeight(.heavy).privacySensitive()
        }
        .font(.system(size: s.width * 0.068, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.55)
        .padding(.horizontal, s.width * 0.05).frame(height: s.height * 0.17).vivid(c, s.height * 0.065)
    }
}
