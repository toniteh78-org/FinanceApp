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
                NSLog("LINK watch WAKE pending=%d", WCSession.default.hasContentPending ? 1 : 0)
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
        apply(session.receivedApplicationContext)
        DispatchQueue.main.async { if let error { self.why = "act\((error as NSError).code)" }; self.flush(); self.ask() }
    }

    func sessionReachabilityDidChange(_ session: WCSession) {
        guard session.isReachable else { return }
        DispatchQueue.main.async { self.asked = .distantPast; self.flush(); self.ask() }   // току-що се свързаха → пита веднага
    }

    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) {
        apply(message)
        guard let rgb = message["accent"] as? String else { return }
        DispatchQueue.main.async {   // темата в телефона е сменена → същият цвят и тук
            guard var value = self.data ?? WidgetData.load(), value.accent != rgb else { return }
            value.accent = rgb
            WidgetData.save(value)
            self.data = value
            WidgetCenter.shared.reloadAllTimelines()
        }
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
    /// Както в Trio: часовникът пита, телефонът отговаря. Отговорът минава и когато iOS не дава на телефона да праща сам.
    /// Не чака отказ (iOS понякога мълчи с минути) — пита пак на 6 секунди, докато сумите дойдат.
    private var round = 0
    private func want(_ left: Int, _ r: Int) {
        guard r == round else { return }   // вече е отговорено или има по-нов въпрос
        NSLog("LINK watch want left=%d reach=%d have=%f", left, WCSession.default.isReachable ? 1 : 0, have)
        if left < 1 { tell(); return }
        if WCSession.default.isReachable {
            WCSession.default.sendMessage(["want": 1, "have": have], replyHandler: { [weak self] answer in
                DispatchQueue.main.async {
                    guard let self else { return }
                    if answer["data"] == nil { self.why = "empty"; return }
                    self.why = ""
                    if r == self.round { self.round += 1 }
                    self.apply(answer)
                }
            }, errorHandler: { [weak self] e in DispatchQueue.main.async { self?.why = "\((e as NSError).code)" } })
        } else { why = "far" }
        note()
        DispatchQueue.main.asyncAfter(deadline: .now() + (WCSession.default.isReachable ? 6 : 2)) { [weak self] in self?.want(left - 1, r) }
    }
    /// Буден на заден план: чака, докато има нещо за получаване (най-много 5 секунди), и го взима
    @MainActor func settle() async {
        guard WCSession.isSupported() else { return }
        let session = WCSession.default, end = Date().addingTimeInterval(5)
        repeat { try? await Task.sleep(nanoseconds: 250_000_000) }
        while (session.activationState != .activated || session.hasContentPending) && Date() < end
        apply(session.receivedApplicationContext)
        flush()
    }
    /// Само на празния екран и в Настройки › Часовник: как стои връзката, видяна от часовника
    @Published var link = ""
    var wakes = 0
    private var got = 0
    private func note() {
        let s = WCSession.default
        let t = "\(why.isEmpty ? "-" : why) a\(s.activationState.rawValue) r\(s.isReachable ? 1 : 0) c\(s.isCompanionAppInstalled ? 1 : 0) p\(s.hasContentPending ? 1 : 0) w\(wakes) g\(got)"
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
        apply(applicationContext)
    }

    func session(_ session: WCSession, didReceiveUserInfo userInfo: [String: Any] = [:]) {
        apply(userInfo)
    }

    private func apply(_ payload: [String: Any]) {
        NSLog("LINK watch apply keys=%@ bytes=%d", payload.keys.sorted().joined(separator: ","), (payload["data"] as? Data)?.count ?? 0)
        if payload["data"] != nil { DispatchQueue.main.async { self.got += 1 } }
        guard let raw = payload["data"] as? Data,
              let value = try? JSONDecoder().decode(WidgetData.self, from: raw) else {
            if payload["data"] != nil { DispatchQueue.main.async { self.why = "bad"; self.note() } }
            return
        }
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
            if session.isReachable { session.sendMessage(["add": text, "want": 1], replyHandler: { [weak self] in self?.apply($0) }, errorHandler: { _ in }) }
        }
    }

    #if DEBUG
    static func demo() -> WidgetData {
        var d = WidgetData()
        d.accent = UserDefaults.standard.string(forKey: "accent")
        d.invest = 8145.32; d.investDay = 42.18; d.pfSpark = [70, 68, 72, 78, 77, 86, 84, 83, 92, 94, 99]
        d.quick = [QuickCat(key: "food", name: "Хранителни", color: "#5fb0e0", ico: "cart.fill"), QuickCat(key: "fun", name: "Забавления", color: "#ec4899", ico: "cup.and.saucer.fill"), QuickCat(key: "car", name: "Автомобил", color: "#d4a72c", ico: "car.fill")]
        let w: [(String, String, Double)] = [("Виза златна", "#f5a524", 765.43), ("Таргобанк", "#f4603a", 4321.09), ("Спестявания", "#2dd4bf", 12345.67), ("Револют", "#5b9dff", 310.2), ("В брой", "#2fc07f", 150)]
        d.wallets = w.map { WalletItem(id: $0.0, name: $0.0, color: $0.1, bal: $0.2) }
        let a: [(String, String, String, Double, Double)] = [("Bitcoin", "BTC", "#f7931a", 4310, 18.2), ("ETF Свят", "ETF", "#3b82f6", 1790, 9.1), ("Ethereum", "ETH", "#627eea", 1145, -3.4), ("Злато", "GOLD", "#d9a514", 420, 6), ("ICP", "ICP", "#a855f7", 210, -12.1), ("USDC", "USDC", "#2775ca", 150, 0), ("LUNC", "LUNC", "#0f9d8a", 120, -8.5), ("Apple", "AAPL", "#64748b", 96, 4.1), ("Solana", "SOL", "#14b8a6", 88, 2.2), ("XRP", "XRP", "#475569", 61, -1.8), ("Cardano", "ADA", "#3b82f6", 40, 0.9)]
        d.pfAssets = a.map { PfAsset(name: $0.0, sym: $0.1, value: $0.3, price: 60000, qty: 0.0718, pnl: $0.4, color: $0.2, freeDate: "2027-01-05") }
        return d
    }
    #endif
}

// MARK: - Кристал

/// 2.80: прозрачен кристал — тъмно стъкло с отблясък и светъл кант; tint го оцветява (сумата)
struct Crystal<S: InsettableShape>: ViewModifier {
    let shape: S
    var tint: Color? = nil

    func body(content: Content) -> some View {
        content.background(
            ZStack {
                shape.fill(Color.black.opacity(0.35))
                if let tint {
                    shape.fill(LinearGradient(colors: [tint.opacity(0.85), tint.opacity(0.45)], startPoint: .top, endPoint: .bottom))
                }
                shape.fill(LinearGradient(colors: [Color.white.opacity(0.22), Color.white.opacity(0.05), Color.white.opacity(0.09)], startPoint: .topLeading, endPoint: .bottomTrailing))
                shape.strokeBorder(LinearGradient(colors: [Color.white.opacity(0.62), Color.white.opacity(0.14), Color.white.opacity(0.28)], startPoint: .topLeading, endPoint: .bottomTrailing), lineWidth: 1)
            }
        )
    }
}
extension View {
    func crystal(_ radius: CGFloat, tint: Color? = nil) -> some View {
        modifier(Crystal(shape: RoundedRectangle(cornerRadius: radius, style: .continuous), tint: tint))
    }
    func crystalCircle() -> some View { modifier(Crystal(shape: Circle())) }
    func crystalCapsule() -> some View { modifier(Crystal(shape: Capsule())) }
}

/// Фонът: черно с една светлина в цвета на темата от телефона
struct Glow: View {
    let accent: Color
    var body: some View {
        GeometryReader { g in
            ZStack {
                Color.black
                RadialGradient(colors: [accent.opacity(0.62), accent.opacity(0)], center: UnitPoint(x: 0.9, y: 0.02), startRadius: 0, endRadius: g.size.width * 0.95)
                RadialGradient(colors: [accent.opacity(0.24), accent.opacity(0)], center: UnitPoint(x: 0.05, y: 1), startRadius: 0, endRadius: g.size.width * 0.8)
            }
        }
        .ignoresSafeArea()
    }
}

enum WC {
    static let up = Color(red: 0.43, green: 0.91, blue: 0.60)
    static let down = Color(red: 1, green: 0.47, blue: 0.53)
    static let gold = Color(red: 0.99, green: 0.77, blue: 0.36)
    /// току-що въведеното се вижда и когато сумите са скрити
    static func typed(_ v: Double) -> String { String(format: "%.2f €", v).replacingOccurrences(of: ".", with: ",") }
    static func pct(_ p: Double) -> String {
        (p > 0.049 ? "+" : p < -0.049 ? "−" : "") + String(format: "%.1f%%", abs(p)).replacingOccurrences(of: ".", with: ",")
    }
    static func col(_ p: Double) -> Color { p > 0.049 ? up : p < -0.049 ? down : Color.white.opacity(0.65) }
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
    @State private var said: String?          // казано с глас: за какво е
    @State private var cat: QuickCat?

    private var amount: Double { Double(text.replacingOccurrences(of: ",", with: ".")) ?? 0 }

    var body: some View {
        Group {
            if let d = store.data {
                ZStack {
                    TabView(selection: $page) {
                        PadPage(accent: d.accentColor, text: $text, next: { said = nil; step = .cat }, spoken: { spoken($0, d) }).tag(0)
                        PortfolioPage(d: d, open: { step = .grid }).tag(1)
                    }
                    .tabViewStyle(.verticalPage)
                    .opacity(step == nil ? 1 : 0)
                    .allowsHitTesting(step == nil)
                    switch step {
                    case .cat: CatStep(d: d, amount: amount, back: { step = nil }, pick: { cat = $0; toWallet(d) })
                    case .wallet: WalletStep(d: d, back: { step = said == nil ? .cat : nil }, pick: { save($0) })
                    case .done: DoneStep(accent: d.accentColor, amount: amount, undo: { store.drop(); step = nil }, close: { store.commit(); reset() })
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
        if w.count > 1 { step = .wallet } else { save(w.first) }
    }
    private func save(_ w: WalletItem?) {
        store.hold(amount: amount, cat: cat?.key ?? "_none", wallet: w?.id, name: said)
        WKInterfaceDevice.current().play(.success)
        step = .done
    }
    private func reset() { text = ""; said = nil; cat = nil; step = nil }

    /// „25 Лидл“ → сума 25, за какво: Лидл; остава само сметката
    private func spoken(_ raw: String, _ d: WidgetData) {
        guard let r = raw.range(of: #"\d+([.,]\d{1,2})?"#, options: .regularExpression),
              let v = Double(raw[r].replacingOccurrences(of: ",", with: ".")), v > 0, v < 1_000_000 else {
            WKInterfaceDevice.current().play(.failure); return
        }
        var name = raw.replacingCharacters(in: r, with: " ")
        for x in ["€", "евро", "euro", "eur"] { name = name.replacingOccurrences(of: x, with: " ", options: .caseInsensitive) }
        name = name.split(separator: " ").joined(separator: " ").trimmingCharacters(in: CharacterSet(charactersIn: " .,"))
        text = v == v.rounded() ? String(Int(v)) : String(format: "%.2f", v).replacingOccurrences(of: ".", with: ",")
        said = name
        let key = name.lowercased().prefix(5)
        cat = key.isEmpty ? nil : (d.quick ?? []).first { $0.name.lowercased().hasPrefix(key) } ?? QuickCat(key: "_auto", name: name, color: "#64748B")
        if name.isEmpty { step = .cat } else { toWallet(d) }
    }
}

// MARK: - 1. Въвеждане

/// Клавишите и сумата са на същите места и със същата големина като досега (части от екрана); сменен е само видът.
struct PadPage: View {
    let accent: Color
    @Binding var text: String
    var next: () -> Void
    var spoken: (String) -> Void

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
            .crystal(r)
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
                        Button { if on { next() } } label: {
                            HStack(alignment: .firstTextBaseline, spacing: 3) {
                                Text(text.isEmpty ? "0" : text).font(.system(size: barH * 0.6, weight: .heavy))
                                Text("€").font(.system(size: barH * 0.44, weight: .bold))
                            }
                            .foregroundStyle(on ? Color.white : Color(white: 0.7))
                            .lineLimit(1).minimumScaleFactor(0.45)
                            .padding(.horizontal, 4)
                            .frame(width: w * 0.39, height: barH)
                            .crystal(barH * 0.4, tint: on ? accent : nil)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .disabled(!on)
                        .accessibilityIdentifier("padNext")
                        .offset(x: -w * 0.035)   // часът е вдясно
                        corner(barH)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.leading, w * 0.055)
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
        .background(Glow(accent: accent))
        .toolbar(.hidden, for: .navigationBar)
    }

    /// Докато няма сума — микрофон; почнеш ли да пишеш — хиксът, който изчиства
    @ViewBuilder private func corner(_ s: CGFloat) -> some View {
        if text.isEmpty {
            TextFieldLink(prompt: Text(L10n.t("Кажи сума и за какво"))) {
                Image(systemName: "mic.fill").font(.system(size: s * 0.46, weight: .bold)).foregroundStyle(.white)
                    .frame(width: s, height: s).crystalCircle()
            } onSubmit: { spoken($0) }
            .buttonStyle(.plain)
            .accessibilityIdentifier("padMic")
        } else {
            Button { text = "" } label: {
                Image(systemName: "xmark").font(.system(size: s * 0.42, weight: .heavy)).foregroundStyle(.white)
                    .frame(width: s, height: s).crystalCircle()
            }
            .buttonStyle(.plain)
            .accessibilityIdentifier("padClose")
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
                        VStack(spacing: hh * 0.07) {
                            Image(systemName: c.map { CatSym.of($0) } ?? "tag").font(.system(size: hh * 0.34, weight: .semibold))
                                .foregroundStyle(c.flatMap { Color(hex: $0.color) } ?? Color(white: 0.88))
                                .brightness(c == nil ? 0 : 0.12)
                            Text(c.map { CatSym.short($0.name) } ?? L10n.t("Без")).font(.system(size: s.width * 0.069, weight: .bold))
                                .lineLimit(1).minimumScaleFactor(0.6).foregroundStyle(.white).padding(.horizontal, 3)
                        }
                        .frame(maxWidth: .infinity).frame(height: hh)
                        .crystal(hh * 0.27)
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
            let gap = s.width * 0.035, hh = (s.height - gap * 2 - s.width * 0.05) / 3
            ScrollView {
                VStack(spacing: gap) {
                    ForEach(Array((d.wallets ?? []).enumerated()), id: \.element.id) { i, w in
                        Button { pick(w) } label: {
                            HStack(spacing: 10) {
                                Capsule().fill(Color(hex: w.color) ?? d.accentColor).frame(width: 5, height: hh * 0.62)
                                VStack(alignment: .leading, spacing: 1) {
                                    Text(w.name).font(.system(size: s.width * 0.08, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.65).foregroundStyle(.white)
                                    Text(Fmt.eur2(w.bal)).font(.system(size: s.width * 0.069, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.65).foregroundStyle(.white.opacity(0.72)).privacySensitive()
                                }
                                Spacer(minLength: 0)
                            }
                            .padding(.leading, 9).padding(.trailing, 8)
                            .frame(height: hh)
                            .crystal(hh * 0.33)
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
    let amount: Double
    var undo: () -> Void
    var close: () -> Void
    @State private var left = 5

    var body: some View {
        StepFrame(accent: accent, title: "", back: nil) { s in
            VStack(spacing: s.height * 0.04) {
                Image(systemName: "checkmark").font(.system(size: s.height * 0.17, weight: .bold)).foregroundStyle(WC.up)
                    .frame(width: s.height * 0.37, height: s.height * 0.37).crystalCircle()
                VStack(spacing: 2) {
                    Text(WC.typed(amount)).font(.system(size: s.width * 0.18, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.5).foregroundStyle(.white)
                    Text(L10n.t("Записано")).font(.system(size: s.width * 0.088, weight: .heavy)).foregroundStyle(WC.up)
                }
                Button { undo() } label: {
                    Text(L10n.t("Отмени") + " · \(left)").font(.system(size: s.width * 0.074, weight: .bold)).monospacedDigit().foregroundStyle(.white)
                        .frame(width: s.width * 0.58, height: s.height * 0.19).crystalCapsule().contentShape(Capsule())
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
        ZStack {
            Circle().fill(LinearGradient(colors: [(Color(hex: a.color) ?? .orange).opacity(1), (Color(hex: a.color) ?? .orange).opacity(0.72)], startPoint: .top, endPoint: .bottom))
            Circle().strokeBorder(Color.white.opacity(0.35), lineWidth: 0.8)
            if sym.uppercased() == "BTC" { Image(systemName: "bitcoinsign").font(.system(size: s * 0.56, weight: .heavy)) }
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
                        Text(L10n.t("днес")).foregroundStyle(.white.opacity(0.65))
                    }
                    .font(.system(size: s.width * 0.08, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6)
                    .padding(.horizontal, s.width * 0.085)
                }
                Spark(values: d.pfSpark ?? [], accent: d.accentColor).frame(maxHeight: .infinity).padding(.vertical, 5).padding(.trailing, s.width * 0.1)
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
                        .foregroundStyle(.white)
                        .padding(.leading, s.width * 0.04).padding(.trailing, s.width * 0.07)
                        .frame(height: s.height * 0.25)
                        .crystalCapsule().contentShape(Capsule())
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
    let accent: Color
    var body: some View {
        GeometryReader { g in
            let v = values.count > 1 ? values : [0, 0]
            let mn = v.min() ?? 0, mx = v.max() ?? 1, rg = max(mx - mn, 0.0001)
            let pts = v.enumerated().map { i, x in CGPoint(x: g.size.width * CGFloat(i) / CGFloat(v.count - 1), y: 4 + (g.size.height - 8) * (1 - CGFloat((x - mn) / rg))) }
            let line = Path { p in p.move(to: pts[0]); pts.dropFirst().forEach { p.addLine(to: $0) } }
            ZStack {
                line.stroke(accent.opacity(0.4), style: StrokeStyle(lineWidth: 8, lineCap: .round, lineJoin: .round))
                line.stroke(LinearGradient(colors: [.white.opacity(0.15), .white], startPoint: .leading, endPoint: .trailing), style: StrokeStyle(lineWidth: 2.6, lineCap: .round, lineJoin: .round))
                Circle().fill(.white).frame(width: 8, height: 8).position(pts[pts.count - 1])
            }
        }
    }
}

/// Решетката: девет наведнъж, за още — коронка или слайд; натискаш актив и го виждаш отблизо
struct GridStep: View {
    let d: WidgetData
    var back: () -> Void
    @State private var one: PfAsset?

    var body: some View {
        ZStack {
            StepFrame(accent: d.accentColor, title: L10n.t("Активи"), back: back) { s in
                let gap = s.width * 0.026, hh = (s.height - gap * 2 - s.width * 0.03) / 3
                ScrollView {
                    LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: gap), count: 3), spacing: gap) {
                        ForEach(Array((d.pfAssets ?? []).enumerated()), id: \.offset) { i, a in
                            Button { one = a } label: {
                                VStack(spacing: hh * 0.045) {
                                    Coin(a: a, s: hh * 0.33)
                                    Text(a.sym.isEmpty ? a.name : a.sym).font(.system(size: hh * 0.19, weight: .bold)).foregroundStyle(.white)
                                    Text(a.pnl.map { WC.pct($0) } ?? "—").font(.system(size: hh * 0.17, weight: .heavy)).foregroundStyle(WC.col(a.pnl ?? 0))
                                }
                                .lineLimit(1).minimumScaleFactor(0.55).padding(.horizontal, 2)
                                .frame(maxWidth: .infinity).frame(height: hh)
                                .crystal(hh * 0.29).contentShape(Rectangle())
                            }
                            .buttonStyle(.plain)
                            .accessibilityIdentifier("asset\(i)")
                        }
                    }
                    .padding(.horizontal, s.width * 0.04).padding(.bottom, s.width * 0.09)
                }
            }
            .opacity(one == nil ? 1 : 0).allowsHitTesting(one == nil)
            if let a = one { AssetStep(a: a, accent: d.accentColor, back: { one = nil }) }
        }
        .animation(.easeInOut(duration: 0.16), value: one)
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
                Text(Fmt.eur2(a.value)).font(.system(size: s.width * 0.2, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.45).foregroundStyle(.white).privacySensitive().padding(.horizontal, s.width * 0.03)
                if let p = a.pnl {
                    HStack(spacing: 4) { Text(WC.pct(p)).foregroundStyle(WC.col(p)); Text(L10n.t("печалба")).foregroundStyle(.white.opacity(0.65)) }
                        .font(.system(size: s.width * 0.08, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6).padding(.horizontal, s.width * 0.035)
                }
                Spacer(minLength: 3)
                VStack(spacing: s.width * 0.024) {
                    row(L10n.t("Имаш"), Fmt.qty(a.qty) + " " + a.sym, .white, s)
                    row(L10n.t("Цена"), Fmt.eur2(a.price), .white, s)
                    if let f = a.freeDate, let days = WidgetData.days(to: f) {
                        row(L10n.t("Без данък"), days <= 0 ? L10n.t("сега") : L10n.inDays(days, nil), WC.gold, s)
                    }
                }
            }
            .padding(.horizontal, s.width * 0.045).padding(.bottom, s.width * 0.07)
        }
    }
    private func row(_ k: String, _ v: String, _ c: Color, _ s: CGSize) -> some View {
        HStack(spacing: 6) {
            Text(k).foregroundStyle(.white.opacity(0.65)); Spacer(minLength: 2)
            Text(v).fontWeight(.bold).foregroundStyle(c).privacySensitive()
        }
        .font(.system(size: s.width * 0.068, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.55)
        .padding(.horizontal, s.width * 0.05).frame(height: s.height * 0.17).crystal(s.height * 0.065)
    }
}
