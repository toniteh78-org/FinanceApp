import SwiftUI
import WatchConnectivity
import WidgetKit
import WatchKit

@main
struct FinanceWatchApp: App {
    @StateObject private var store = WatchStore()

    var body: some Scene {
        WindowGroup {
            WatchHome().environmentObject(store)
        }
    }
}

/// Получава обобщението от iPhone и го дава на complications. 2.56: праща разходи от часовника към iPhone.
final class WatchStore: NSObject, ObservableObject, WCSessionDelegate {
    @Published var data: WidgetData? = WidgetData.load()
    /// 2.69: пратени записи, които телефонът още не е потвърдил
    @Published var waiting: [String] = UserDefaults.standard.stringArray(forKey: "waiting") ?? [] {
        didSet { UserDefaults.standard.set(waiting, forKey: "waiting") }
    }

    override init() {
        super.init()
        #if DEBUG
        if UserDefaults.standard.bool(forKey: "padshot") { data = WidgetData(); return }
        #endif
        if WCSession.isSupported() {
            WCSession.default.delegate = self
            WCSession.default.activate()
        }
    }

    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        apply(session.receivedApplicationContext)
    }

    func session(_ session: WCSession, didReceiveApplicationContext applicationContext: [String: Any]) {
        apply(applicationContext)
    }

    func session(_ session: WCSession, didReceiveUserInfo userInfo: [String: Any] = [:]) {
        if let wid = (userInfo["ack"] ?? userInfo["nak"]) as? String {
            let ok = userInfo["ack"] != nil
            DispatchQueue.main.async {
                guard self.waiting.contains(wid) else { return }
                self.waiting.removeAll { $0 == wid }
                if ok { WKInterfaceDeviceHaptic.success() } else { WKInterfaceDevice.current().play(.failure) }
            }
            return
        }
        apply(userInfo)
    }

    private func apply(_ payload: [String: Any]) {
        guard let raw = payload["data"] as? Data,
              let value = try? JSONDecoder().decode(WidgetData.self, from: raw) else { return }
        if let current = WidgetData.load(), let a = current.updated, let b = value.updated, a > b { return }
        WidgetData.save(value)
        if let l = value.lang { L10n.current = l }
        Fmt.hidden = value.hideFlag   // 2.65: собствената настройка на часовника
        WidgetCenter.shared.reloadAllTimelines()
        DispatchQueue.main.async { self.data = value }
    }

    /// Разход от часовника: стига до iPhone, дори ако сега не е наблизо (опашка на WatchConnectivity)
    @discardableResult
    func addExpense(_ amount: Double, cat: String, wallet: String? = nil, name: String? = nil) -> String {
        var dict: [String: Any] = ["amount": (amount * 100).rounded() / 100, "cat": cat, "type": "expense"]
        if let wallet { dict["wallet"] = wallet }
        if let name, !name.isEmpty { dict["name"] = name }
        return send(dict)
    }
    /// 2.57: казано с глас — „23,40 Лидл с картата“; телефонът разпознава сумата, мястото и сметката
    func addText(_ text: String) {
        let t = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !t.isEmpty else { return }
        send(["text": t, "type": "expense"])
    }
    @discardableResult
    private func send(_ d: [String: Any]) -> String {
        var dict = d
        let wid = UUID().uuidString
        dict["wid"] = wid
        waiting = Array((waiting + [wid]).suffix(50))   // винаги се вика от главната нишка
        guard let json = try? JSONSerialization.data(withJSONObject: dict), let text = String(data: json, encoding: .utf8) else { return wid }
        WCSession.default.transferUserInfo(["add": text])
        return wid
    }
}

private let ringBg = Color.white.opacity(0.14)

/// ярките цветове на часовника
enum WC {
    static let green = Color(red: 0.19, green: 0.82, blue: 0.35)
    static let orange = Color(red: 1, green: 0.62, blue: 0.04)
    static let pink = Color(red: 1, green: 0.22, blue: 0.37)
    static let purple = Color(red: 0.75, green: 0.35, blue: 0.95)
    static let blue = Color(red: 0.04, green: 0.52, blue: 1)
    static let teal = Color(red: 0.08, green: 0.72, blue: 0.65)
    static let yellow = Color(red: 1, green: 0.84, blue: 0.04)
    static let red = Color(red: 1, green: 0.27, blue: 0.23)
    static let indigo = Color(red: 0.37, green: 0.36, blue: 0.9)
    static let gray = Color(white: 0.17)
    static let card = Color(white: 0.11)
    static func icon(_ key: String) -> String {
        let k = key.lowercased()
        if k.contains("food") || k.contains("groc") || k.contains("храна") { return "cart.fill" }
        if k.contains("fuel") || k.contains("gas") { return "fuelpump.fill" }
        if k.contains("car") || k.contains("transport") { return "car.fill" }
        if k.contains("cafe") || k.contains("coffee") || k.contains("eat") || k.contains("restaur") || k.contains("leisure") { return "cup.and.saucer.fill" }
        if k.contains("pet") { return "pawprint.fill" }
        if k.contains("rent") || k.contains("home") || k.contains("house") { return "house.fill" }
        if k.contains("gift") { return "gift.fill" }
        if k.contains("health") || k.contains("pharm") || k.contains("med") { return "cross.case.fill" }
        if k.contains("sub") || k.contains("phone") || k.contains("bill") { return "bolt.fill" }
        if k.contains("kid") || k.contains("child") { return "figure.and.child.holdinghands" }
        return "tag.fill"
    }
    static func eur(_ v: Double) -> String { Fmt.eur(v) }
}

/// 2.61: само две неща — Добави и Портфолио
struct WatchHome: View {
    @EnvironmentObject private var store: WatchStore
    @State private var page = 0
    @State private var adding: AddStart?

    var body: some View {
        Group {
            if let d = store.data {
                TabView(selection: $page) {
                    AddPage(d: d, start: { adding = $0 }).tag(0)
                    PortfolioPage(d: d).tag(1)
                }
                .tabViewStyle(.verticalPage)
                .fullScreenCover(item: $adding) { st in AddFlow(d: d, start: st, close: { adding = nil }) }
            } else {
                VStack(spacing: 8) {
                    Image(systemName: "iphone").font(.largeTitle)
                    Text(L10n.t("Отвори Финанси на iPhone, за да дойдат данните."))
                        .font(.footnote)
                        .multilineTextAlignment(.center)
                }
            }
        }
        #if DEBUG
        .onAppear { if UserDefaults.standard.bool(forKey: "padshot") { adding = AddStart(kind: .pad) } }
        #endif
        .onOpenURL { url in
            if url.host == "add" { page = 0; adding = AddStart(kind: .pad) }
            if url.host == "portfolio" { page = 1 }
        }
    }
}

/// как започва записът: с цифрите или с готов чест разход
struct AddStart: Identifiable {
    enum Kind { case pad, preset }
    var kind: Kind
    var preset: FreqItem? = nil
    let id = UUID()
}

/// 1. Добави: Сума, Кажи, бързо с един клик, Пак
struct AddPage: View {
    let d: WidgetData
    var start: (AddStart) -> Void
    @EnvironmentObject private var store: WatchStore
    @State private var voice = ""
    @State private var sent = false
    private let tiles: [Color] = [WC.green, WC.orange, WC.purple]

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                Text(L10n.t("Добави")).font(.system(size: 17, weight: .heavy)).foregroundStyle(WC.pink)
                if !store.waiting.isEmpty {
                    Label(L10n.t("Чака телефона") + ": \(store.waiting.count)", systemImage: "clock")
                        .font(.system(size: 13, weight: .heavy)).foregroundStyle(WC.orange)
                }
                HStack(spacing: 8) {
                    Button { start(AddStart(kind: .pad)) } label: {
                        VStack(spacing: 2) {
                            Text("123").font(.system(size: 22, weight: .heavy)).tracking(1)
                            Text(L10n.t("Сума")).font(.system(size: 15, weight: .bold))
                        }
                        .foregroundStyle(.white).frame(maxWidth: .infinity, minHeight: 78)
                        .finGlass(WC.pink, 24)
                    }
                    .buttonStyle(.plain)
                    ZStack {
                        Color.clear
                        VStack(spacing: 2) {
                            Image(systemName: "mic.fill").font(.system(size: 24, weight: .bold))
                            Text(sent ? L10n.t("Пратено") : L10n.t("Кажи")).font(.system(size: 15, weight: .bold))
                        }
                        .foregroundStyle(.white).allowsHitTesting(false)
                        TextField("", text: $voice)
                            .opacity(0.02)
                            .onSubmit {
                                guard !voice.isEmpty else { return }
                                store.addText(voice); voice = ""; WKInterfaceDeviceHaptic.success(); sent = true
                                DispatchQueue.main.asyncAfter(deadline: .now() + 3) { sent = false }
                            }
                    }
                    .frame(maxWidth: .infinity, minHeight: 78)
                    .finGlass(WC.blue, 24)
                }
                let fr = Array((d.frequent ?? []).prefix(3))
                if !fr.isEmpty {
                    Text(L10n.t("Бързо · един клик")).font(.system(size: 12, weight: .heavy)).foregroundStyle(.secondary).padding(.top, 2)
                    HStack(spacing: 6) {
                        ForEach(Array(fr.enumerated()), id: \.offset) { i, f in
                            Button { start(AddStart(kind: .preset, preset: f)) } label: {
                                VStack(spacing: 0) {
                                    Text(Fmt.eur(f.amount).replacingOccurrences(of: " €", with: "")).font(.system(size: 16, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6).privacySensitive()
                                    Text(f.name).font(.system(size: 11, weight: .semibold)).lineLimit(1).opacity(0.9)
                                }
                                .foregroundStyle(.white).frame(maxWidth: .infinity, minHeight: 52)
                                .finGlass(Color(hex: f.color) ?? tiles[i % 3], 16)
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    if let f = fr.first {
                        Button { start(AddStart(kind: .preset, preset: f)) } label: {
                            HStack(spacing: 8) {
                                Image(systemName: "arrow.clockwise").font(.system(size: 13, weight: .bold)).foregroundStyle(.white)
                                    .frame(width: 30, height: 30).finGlass(WC.green, 9, shadow: false)
                                Text(L10n.t("Пак") + ": " + f.name).font(.system(size: 15, weight: .bold)).lineLimit(1)
                                Spacer()
                                Text(Fmt.eur(f.amount)).font(.system(size: 14, weight: .semibold)).foregroundStyle(.secondary).privacySensitive()
                            }
                            .padding(8).finGlass(Color(white: 0.22), 16, shadow: false)
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
        }
    }
}

/// Записът: цифри → за какво → сметка → готово (5 секунди за отмяна)
struct AddFlow: View {
    let d: WidgetData
    let start: AddStart
    var close: () -> Void
    @EnvironmentObject private var store: WatchStore
    @State private var text = ""
    @State private var step = 0            // 0 цифри, 1 категория, 2 сметка, 3 готово
    @State private var cat: QuickCat?
    @State private var wallet: WalletItem?
    @State private var left = 5
    @State private var sent: String? = nil
    @State private var timer: Timer?
    @State private var more = false
    @State private var amountFixed: Double? = nil

    private var cats: [QuickCat] { (d.quick ?? []).isEmpty ? [QuickCat(key: "other", name: L10n.t("Други"), color: "#64748B")] : Array((d.quick ?? []).prefix(8)) }
    private var wallets: [WalletItem] { d.wallets ?? [] }
    private var amount: Double { amountFixed ?? (Double(text.replacingOccurrences(of: ",", with: ".")) ?? 0) }
    private var shown: String { text.isEmpty ? "0" : text }

    var body: some View {
        ZStack {
            Color.black.ignoresSafeArea()
            switch step {
            case 1: catStep
            case 2: walletStep
            case 3: doneStep
            default: padStep
            }
        }
        .animation(.easeInOut(duration: 0.18), value: step)
        .onAppear {
            #if DEBUG
            if let t = UserDefaults.standard.string(forKey: "padtext") { text = t }   // само за снимките в симулатор
            #endif
            if start.kind == .preset, let f = start.preset {
                amountFixed = f.amount
                cat = cats.first { $0.key == f.cat } ?? QuickCat(key: f.cat, name: f.name, color: f.color)
                wallet = wallets.first { $0.id == f.wallet } ?? wallets.first
                step = 3; startUndo(name: f.name)
            }
        }
    }

    // 2.66: квадратни стъклени цифри; радиусът и шрифтът идват от padStep (части от екрана)
    private func key(_ k: String, _ r: CGFloat = 12, _ fs: CGFloat = 26) -> some View {
        Button { press(k) } label: {
            Group {
                if k == "del" { Image(systemName: "delete.left").font(.system(size: fs * 0.8, weight: .bold)) }
                else if k == "," { Text(",").font(.system(size: fs, weight: .bold)).offset(y: -fs * 0.22) }
                else { Text(k).font(.system(size: fs, weight: .bold)) }
            }
            .foregroundStyle(Color.white)
            .shadow(color: .black.opacity(0.45), radius: 1, x: 0, y: 1)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .finClearGlass(nil, r)
        }
        .buttonStyle(.plain)
    }
    private func press(_ k: String) {
        if k == "del" { if !text.isEmpty { text.removeLast() }; return }
        if k == "," { if text.contains(",") { return }; text = (text.isEmpty ? "0" : text) + ","; return }
        if let c = text.firstIndex(of: ",") { if text.distance(from: c, to: text.endIndex) > 2 { return } }
        else if text.count >= 6 { return }
        if text == "0" { text = k } else { text += k }
        WKInterfaceDevice.current().play(.click)
    }

    // 2.68: сумата е най-горе, между системния хикс и часа, и тя е бутонът „Напред“
    // (розова, щом има сума; сива и неактивна при 0). Цифрите взимат целия останал екран.
    // Всичко е в части от екрана → еднакво на малък и голям часовник.
    private var padStep: some View {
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
                let on = amount > 0.004
                VStack(spacing: 0) {
                    ZStack {
                        Button { if on { step = 1 } } label: {
                            HStack(alignment: .firstTextBaseline, spacing: 3) {
                                Text(shown).font(.system(size: barH * 0.6, weight: .heavy))
                                    .foregroundStyle(on ? Color.white : Color(white: 0.75))
                                Text("€").font(.system(size: barH * 0.44, weight: .bold))
                                    .foregroundStyle(on ? Color.white : Color(white: 0.6))
                            }
                            .lineLimit(1).minimumScaleFactor(0.45)
                            .padding(.horizontal, 4)
                            .frame(width: w * 0.39, height: barH)
                            .modifier(PadBar(on: on, r: barH * 0.4))
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .disabled(!on)
                        .accessibilityIdentifier("padNext")
                        .offset(x: -w * 0.035)   // часът е вдясно
                        // системната лента е скрита (иначе покрива сумата и тя не се натиска) → хиксчето е наше
                        Button { close() } label: {
                            Image(systemName: "xmark").font(.system(size: barH * 0.45, weight: .heavy)).foregroundStyle(.white)
                                .frame(width: barH, height: barH)
                                .finClearGlassCircle(WC.pink)
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("padClose")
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
        .background(PadGlow().ignoresSafeArea())
        .toolbar(.hidden, for: .navigationBar)
    }

    private var catStep: some View {
        let list = more ? cats : Array(cats.prefix(cats.count > 4 ? 3 : 4))
        return ScrollView {
            VStack(spacing: 6) {
                Text(Fmt.eur(amount) + " · " + L10n.t("за какво")).font(.system(size: 14, weight: .heavy)).foregroundStyle(WC.green).frame(maxWidth: .infinity, alignment: .leading)
                LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 8) {
                    ForEach(list, id: \.self) { c in
                        Button { pick(c) } label: { tile((c.ico?.isEmpty == false ? c.ico! : WC.icon(c.key)), CatSym.short(c.name), Color(hex: c.color) ?? WC.purple) }.buttonStyle(.plain)
                    }
                    if cats.count > 4 && !more {
                        Button { more = true } label: { tile("chevron.right", L10n.t("Още"), WC.purple) }.buttonStyle(.plain)
                    }
                }
                if d.quickNoCat != false {   // 2.63: записва веднага, категорията се допълва в телефона
                    Button { pick(QuickCat(key: "_none", name: L10n.t("Без категория"), color: "#64748B")) } label: {
                        Text(L10n.t("Без категория")).font(.system(size: 15, weight: .heavy)).foregroundStyle(.white)
                            .frame(maxWidth: .infinity, minHeight: 44).finClearGlass(nil, 16)
                    }.buttonStyle(.plain)
                }
                Button(L10n.t("Назад")) { step = 0 }.font(.footnote)
            }
        }
    }
    private func tile(_ sym: String, _ name: String, _ col: Color) -> some View {
        VStack(spacing: 4) {
            Image(systemName: sym).font(.system(size: 24, weight: .bold))
            Text(name).font(.system(size: 14, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6)
        }
        .foregroundStyle(.white)
        .frame(maxWidth: .infinity, minHeight: 72)
        .finGlass(col, 22)
    }
    private func pick(_ c: QuickCat) {
        cat = c
        if wallets.count > 1 { step = 2 } else { wallet = wallets.first; step = 3; startUndo(name: nil) }
    }

    private var walletStep: some View {
        ScrollView {
            VStack(spacing: 6) {
                Text(L10n.t("От коя сметка")).font(.system(size: 14, weight: .heavy)).foregroundStyle(WC.purple).frame(maxWidth: .infinity, alignment: .leading)
                ForEach(wallets, id: \.self) { w in
                    Button { wallet = w; step = 3; startUndo(name: nil) } label: {
                        HStack {
                            Color.clear.frame(width: 32, height: 32).finGlass(Color(hex: w.color) ?? WC.purple, 9, shadow: false)
                                .overlay(Image(systemName: "creditcard.fill").font(.system(size: 13, weight: .bold)).foregroundStyle(.white))
                            VStack(alignment: .leading, spacing: 0) {
                                Text(w.name).font(.system(size: 17, weight: .bold)).lineLimit(1)
                                Text(Fmt.eur(w.bal)).font(.caption2).foregroundStyle(.secondary).privacySensitive()
                            }
                            Spacer()
                        }
                    }
                }
                Button(L10n.t("Назад")) { step = 1 }.font(.footnote)
            }
        }
    }

    private var doneStep: some View {
        let counting = left > 0 && timer != nil
        let wait = sent.map { store.waiting.contains($0) } ?? false
        let tint: Color = counting || wait ? WC.orange : WC.green
        return ZStack {
            RadialGradient(colors: [tint.opacity(0.4), .black], center: .top, startRadius: 4, endRadius: 170).ignoresSafeArea()
            VStack(spacing: 6) {
                ZStack {
                    Circle().stroke(tint, lineWidth: 7)
                    Image(systemName: counting || wait ? "clock" : "checkmark").font(.system(size: 32, weight: .heavy)).foregroundStyle(tint)
                }.frame(width: 62, height: 62)
                if sent != nil { Text(wait ? L10n.t("Чака телефона") : L10n.t("Записано")).font(.system(size: 15, weight: .heavy)).foregroundStyle(tint) }
                Text("−" + Fmt.eur(amount)).font(.system(size: 26, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6)
                Text([cat?.name, wallet?.name].compactMap { $0 }.joined(separator: " · ")).font(.system(size: 14, weight: .bold)).foregroundStyle(WC.green).lineLimit(1)
                if counting {
                    Button { timer?.invalidate(); timer = nil; if start.kind == .preset { close() } else { step = 0 } } label: {
                        Text(L10n.t("Отмени") + " · \(left)").font(.system(size: 16, weight: .heavy)).foregroundStyle(.white)
                            .frame(maxWidth: .infinity, minHeight: 36).finGlassCapsule(Color(white: 0.32))
                    }.buttonStyle(.plain)
                } else {
                    Button { close() } label: {
                        Text(L10n.t("Готово")).font(.system(size: 16, weight: .heavy)).foregroundStyle(.white)
                            .frame(maxWidth: .infinity, minHeight: 36).finGlassCapsule(WC.green)
                    }.buttonStyle(.plain)
                }
            }
        }
    }

    /// Записва се след 5 секунди (дотогава „Отмени“)
    private func startUndo(name: String?) {
        timer?.invalidate(); left = 5
        timer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { t in
            left -= 1
            if left <= 0 {
                t.invalidate(); timer = nil
                sent = store.addExpense(amount, cat: cat?.key ?? "other", wallet: wallet?.id, name: name)
                WKInterfaceDevice.current().play(.click)
                DispatchQueue.main.asyncAfter(deadline: .now() + 4) { close() }
            }
        }
    }
}

/// 2. Портфолио: стойност, промяна днес, графика, активите
struct PortfolioPage: View {
    let d: WidgetData
    @State private var open: PfAsset?
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 6) {
                Text(L10n.t("Портфолио")).font(.system(size: 17, weight: .heavy)).foregroundStyle(WC.orange)
                Text(Fmt.eur2(d.invest)).font(.system(size: 30, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.5).privacySensitive()
                HStack(spacing: 6) {
                    if let day = d.investDay {
                        chip((day >= 0 ? "+" : "−") + Fmt.eur(abs(day)) + " " + L10n.t("днес"), day >= 0 ? WC.green : WC.pink)
                    }
                    if let p = d.investPnlP {
                        chip((p >= 0 ? "+" : "−") + String(format: "%.1f%%", abs(p)).replacingOccurrences(of: ".", with: ","), p >= 0 ? WC.green : WC.pink)
                    }
                }
                Spark(values: d.pfSpark ?? [], up: (d.investDay ?? d.investPnl ?? 0) >= 0).frame(height: 44)
                ForEach(d.pfAssets ?? []) { a in
                    Button { open = a } label: {
                        HStack(spacing: 8) {
                            Color.clear.frame(width: 30, height: 30).finGlassCircle(Color(hex: a.color) ?? WC.orange)
                                .overlay(Text(String((a.sym.isEmpty ? a.name : a.sym).prefix(1))).font(.system(size: 14, weight: .heavy)).foregroundStyle(.white))
                            Text(a.name).font(.system(size: 15, weight: .bold)).lineLimit(1)
                            Spacer(minLength: 4)
                            VStack(alignment: .trailing, spacing: 0) {
                                Text(Fmt.eur2(a.value)).font(.system(size: 14, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.6).privacySensitive()
                                if let p = a.pnl {
                                    Text((p >= 0 ? "+" : "−") + String(format: "%.1f%%", abs(p)).replacingOccurrences(of: ".", with: ",")).font(.system(size: 11, weight: .heavy)).foregroundStyle(p >= 0 ? WC.green : WC.pink)
                                }
                            }
                        }
                        .padding(8).finGlass(Color(white: 0.22), 16, shadow: false)
                    }
                    .buttonStyle(.plain)
                }
                if (d.pfAssets ?? []).isEmpty {
                    Text(L10n.t("Добави активи в приложението на iPhone.")).font(.footnote).foregroundStyle(.secondary)
                }
            }
        }
        .sheet(item: $open) { a in AssetView(a: a, d: d) }
    }
    private func chip(_ t: String, _ c: Color) -> some View {
        Text(t).font(.system(size: 12, weight: .heavy)).foregroundStyle(c).lineLimit(1).minimumScaleFactor(0.7)
            .padding(.horizontal, 8).padding(.vertical, 3).background(Capsule().fill(c.opacity(0.2)))
    }
}

struct Spark: View {
    let values: [Double]
    let up: Bool
    var body: some View {
        GeometryReader { g in
            let v = values.count > 1 ? values : [0, 0]
            let mn = v.min() ?? 0, mx = v.max() ?? 1, rg = max(mx - mn, 0.0001)
            let pts = v.enumerated().map { i, x in CGPoint(x: g.size.width * CGFloat(i) / CGFloat(v.count - 1), y: g.size.height * (1 - CGFloat((x - mn) / rg)) * 0.9 + 2) }
            let col = up ? WC.green : WC.pink
            ZStack {
                Path { p in p.move(to: CGPoint(x: 0, y: g.size.height)); pts.forEach { p.addLine(to: $0) }; p.addLine(to: CGPoint(x: g.size.width, y: g.size.height)); p.closeSubpath() }
                    .fill(LinearGradient(colors: [col.opacity(0.45), col.opacity(0)], startPoint: .top, endPoint: .bottom))
                Path { p in p.move(to: pts[0]); pts.dropFirst().forEach { p.addLine(to: $0) } }
                    .stroke(col, style: StrokeStyle(lineWidth: 3, lineCap: .round, lineJoin: .round))
            }
        }
    }
}

/// актив отблизо
struct AssetView: View {
    let a: PfAsset
    let d: WidgetData
    private var isBtc: Bool { a.sym.uppercased() == "BTC" || a.name.lowercased().contains("bitcoin") }
    var body: some View {
        ScrollView {
            VStack(spacing: 6) {
                Color.clear.frame(width: 48, height: 48).finGlassCircle(Color(hex: a.color) ?? WC.orange)
                    .overlay(Group { if isBtc { Image(systemName: "bitcoinsign").font(.system(size: 24, weight: .heavy)) } else { Text(String((a.sym.isEmpty ? a.name : a.sym).prefix(1))).font(.system(size: 22, weight: .heavy)) } }.foregroundStyle(.white))
                Text(a.name).font(.system(size: 15, weight: .bold)).foregroundStyle(Color(hex: a.color) ?? WC.orange)
                Text(Fmt.eur2(a.price)).font(.system(size: 28, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.5).privacySensitive()
                if let p = a.pnl {
                    Text((p >= 0 ? "▲ +" : "▼ −") + String(format: "%.1f%%", abs(p)).replacingOccurrences(of: ".", with: ",") + " " + L10n.t("печалба")).font(.system(size: 13, weight: .heavy)).foregroundStyle(p >= 0 ? WC.green : WC.pink)
                }
                row(L10n.t("Имаш"), Fmt.qty(a.qty) + " · " + Fmt.eur2(a.value), .white)
                if let f = a.freeDate, let days = WidgetData.days(to: f) {
                    row(L10n.t("Без данък"), days <= 0 ? L10n.t("сега") : L10n.inDays(days, nil), WC.orange)
                }
            }
        }
    }
    private func row(_ k: String, _ v: String, _ c: Color) -> some View {
        HStack { Text(k).font(.system(size: 13)).foregroundStyle(.secondary); Spacer(); Text(v).font(.system(size: 13, weight: .bold)).foregroundStyle(c).lineLimit(1).minimumScaleFactor(0.6).privacySensitive() }
            .padding(10).finGlass(Color(white: 0.2), 14, shadow: false)
    }
}

enum WKInterfaceDeviceHaptic {
    static func success() {
        #if os(watchOS)
        WKInterfaceDevice.current().play(.success)
        #endif
    }
}

/// 2.62: цветни петна зад стъклените цифри, за да се вижда стъклото
struct PadGlow: View {
    var body: some View {
        ZStack {
            Color.black
            Circle().fill(WC.pink.opacity(0.55)).frame(width: 120).blur(radius: 36).offset(x: -50, y: -30)
            Circle().fill(WC.blue.opacity(0.55)).frame(width: 120).blur(radius: 36).offset(x: 55, y: 10)
            Circle().fill(WC.green.opacity(0.45)).frame(width: 110).blur(radius: 36).offset(x: -20, y: 80)
            Circle().fill(WC.purple.opacity(0.5)).frame(width: 100).blur(radius: 36).offset(x: 60, y: 90)
        }
    }
}

/// 2.66: лентата със сумата — розово стъкло, когато има сума; прозрачно стъкло, докато е 0
struct PadBar: ViewModifier {
    let on: Bool
    let r: CGFloat
    @ViewBuilder func body(content: Content) -> some View {
        if on { content.finGlass(WC.pink, r) } else { content.finClearGlass(nil, r) }
    }
}
