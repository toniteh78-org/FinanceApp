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

    override init() {
        super.init()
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
        apply(userInfo)
    }

    private func apply(_ payload: [String: Any]) {
        guard let raw = payload["data"] as? Data,
              let value = try? JSONDecoder().decode(WidgetData.self, from: raw) else { return }
        if let current = WidgetData.load(), let a = current.updated, let b = value.updated, a > b { return }
        WidgetData.save(value)
        if let l = value.lang { L10n.current = l }
        Fmt.hidden = value.privacy ?? false
        WidgetCenter.shared.reloadAllTimelines()
        DispatchQueue.main.async { self.data = value }
    }

    /// Разход от часовника: стига до iPhone, дори ако сега не е наблизо (опашка на WatchConnectivity)
    func addExpense(_ amount: Double, cat: String, wallet: String? = nil, name: String? = nil) {
        var dict: [String: Any] = ["amount": (amount * 100).rounded() / 100, "cat": cat, "type": "expense"]
        if let wallet { dict["wallet"] = wallet }
        if let name, !name.isEmpty { dict["name"] = name }
        send(dict)
    }
    /// 2.57: казано с глас — „23,40 Лидл с картата“; телефонът разпознава сумата, мястото и сметката
    func addText(_ text: String) {
        let t = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !t.isEmpty else { return }
        send(["text": t, "type": "expense"])
    }
    private func send(_ dict: [String: Any]) {
        guard let json = try? JSONSerialization.data(withJSONObject: dict), let text = String(data: json, encoding: .utf8) else { return }
        WCSession.default.transferUserInfo(["add": text])
    }
}

private let ringBg = Color.white.opacity(0.14)

struct Ring: View {
    var ratio: Double
    var color: Color
    var width: CGFloat = 9
    var body: some View {
        ZStack {
            Circle().stroke(ringBg, lineWidth: width)
            Circle().trim(from: 0, to: max(0.02, min(1, ratio)))
                .stroke(color, style: StrokeStyle(lineWidth: width, lineCap: .round))
                .rotationEffect(.degrees(-90))
        }
    }
}

struct WatchHome: View {
    @EnvironmentObject private var store: WatchStore
    @State private var page = 0
    @State private var adding = false

    var body: some View {
        if let d = store.data {
            // 2.60: страниците се сменят с плъзгане/корона; записът е отделен екран, където короната движи само сумата
            TabView(selection: $page) {
                TodayPage(d: d, add: { adding = true }).tag(0)
                OneTapPage(d: d).tag(1)
                BudgetPage(d: d).tag(2)
            }
            .tabViewStyle(.verticalPage)
            .fullScreenCover(isPresented: $adding) { AddFlow(d: d, close: { adding = false }) }
        } else {
            VStack(spacing: 8) {
                Image(systemName: "iphone").font(.largeTitle)
                Text(L10n.t("Отвори Финанси на iPhone, за да дойдат данните."))
                    .font(.footnote)
                    .multilineTextAlignment(.center)
            }
        }
    }
}

/// ярките цветове на часовника
enum WC {
    static let green = Color(red: 0.19, green: 0.82, blue: 0.35)
    static let orange = Color(red: 1, green: 0.62, blue: 0.04)
    static let pink = Color(red: 1, green: 0.22, blue: 0.37)
    static let purple = Color(red: 0.75, green: 0.35, blue: 0.95)
    static let gray = Color(white: 0.17)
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
}

/// 2.59: един клик — честите разходи, големи редове
struct OneTapPage: View {
    let d: WidgetData
    @EnvironmentObject private var store: WatchStore
    @State private var saved: String?
    var body: some View {
        ScrollView {
            VStack(spacing: 8) {
                Text(L10n.t("Един клик")).font(.headline).foregroundStyle(.green)
                if (d.frequent ?? []).isEmpty {
                    Text(L10n.t("Тук ще се появят честите ти разходи.")).font(.footnote).foregroundStyle(.secondary).multilineTextAlignment(.center)
                }
                ForEach(d.frequent ?? [], id: \.self) { f in
                    Button {
                        store.addExpense(f.amount, cat: f.cat, wallet: f.wallet, name: f.name)
                        WKInterfaceDeviceHaptic.success(); saved = f.name
                    } label: {
                        HStack {
                            RoundedRectangle(cornerRadius: 8).fill(Color(hex: f.color) ?? .purple).frame(width: 26, height: 26)
                            Text(f.name).font(.system(size: 17, weight: .bold)).lineLimit(1)
                            Spacer()
                            Text(Fmt.eur(f.amount)).font(.system(size: 15, weight: .semibold)).privacySensitive()
                        }
                        .padding(.vertical, 6)
                    }
                }
                if let saved { Text("✓ " + saved).font(.footnote.bold()).foregroundStyle(.green) }
            }
        }
    }
}

/// 1. Днес: голям кръг и един бутон
struct TodayPage: View {
    let d: WidgetData
    var add: () -> Void = {}
    var body: some View {
        VStack(spacing: 6) {
            ZStack {
                Ring(ratio: 1 - d.todayRatio, color: d.todayRatio < 0.8 ? WC.green : d.todayRatio < 1 ? WC.orange : WC.pink, width: 15)
                VStack(spacing: 0) {
                    Text(L10n.t("днес")).font(.system(size: 13, weight: .heavy)).foregroundStyle(WC.green)
                    Text(Fmt.eur(d.todayLeft ?? 0)).font(.system(size: 34, weight: .heavy)).minimumScaleFactor(0.5).lineLimit(1).privacySensitive()
                }
            }
            .frame(width: 132, height: 132)
            Button(action: add) {
                Label(L10n.t("Разход"), systemImage: "plus").font(.system(size: 19, weight: .heavy)).frame(maxWidth: .infinity)
            }
            .tint(WC.pink)
            .buttonStyle(.borderedProminent)
            .clipShape(Capsule())
        }
    }
}

/// 2. Пръстени на бюджетите (като Активност)
struct BudgetPage: View {
    let d: WidgetData
    var body: some View {
        let items = Array((d.budgets ?? []).prefix(3))
        VStack(spacing: 6) {
            ZStack {
                ForEach(Array(items.enumerated()), id: \.offset) { i, b in
                    Ring(ratio: b.pct / 100, color: b.pct >= 100 ? .red : (Color(hex: b.color) ?? .green), width: 10)
                        .padding(CGFloat(i) * 13)
                }
                if items.isEmpty {
                    Ring(ratio: (d.monthSpend ?? 0) / max(1, d.monthLimit ?? 1), color: .purple, width: 12)
                }
            }
            .frame(width: 112, height: 112)
            HStack(spacing: 6) {
                ForEach(Array(items.enumerated()), id: \.offset) { _, b in
                    Text("\(b.name.prefix(6)) \(Int(b.pct))%").font(.system(size: 10, weight: .bold)).foregroundStyle(Color(hex: b.color) ?? .green).lineLimit(1)
                }
            }
            .minimumScaleFactor(0.6)
            if items.isEmpty {
                Text(L10n.t("Месец") + " −" + Fmt.eur(d.monthSpend ?? 0)).font(.footnote.bold()).privacySensitive()
            }
        }
    }
}

/// 3. Записът (2.60): отделен екран — сума (само короната) → категория → сметка → готово, 5 секунди за отмяна. Или с глас.
struct AddFlow: View {
    let d: WidgetData
    var close: () -> Void
    @EnvironmentObject private var store: WatchStore
    @State private var amount: Double = 10
    @State private var step = 0            // 0 сума, 1 категория, 2 сметка, 3 готово
    @State private var cat: QuickCat?
    @State private var wallet: WalletItem?
    @State private var voice = ""
    @State private var left = 5
    @State private var timer: Timer?
    @State private var more = false
    @FocusState private var crown: Bool

    private var cats: [QuickCat] { (d.quick ?? []).isEmpty ? [QuickCat(key: "other", name: L10n.t("Други"), color: "#64748B")] : Array((d.quick ?? []).prefix(8)) }
    private var wallets: [WalletItem] { d.wallets ?? [] }
    private var euros: String { String(Int(amount)) }
    private var cents: String { String(format: ",%02d", Int((amount * 100).rounded()) % 100) }

    var body: some View {
        ZStack {
            Color.black.ignoresSafeArea()
            switch step {
            case 1: catStep
            case 2: walletStep
            case 3: doneStep
            default: amountStep
            }
        }
        .animation(.easeInOut(duration: 0.2), value: step)
    }

    private var amountStep: some View {
        VStack(spacing: 4) {
            HStack {
                Text(L10n.t("Сума")).font(.system(size: 15, weight: .heavy)).foregroundStyle(WC.pink)
                Spacer()
                Button { close() } label: { Image(systemName: "xmark").font(.system(size: 13, weight: .bold)) }
                    .buttonStyle(.plain).foregroundStyle(.secondary)
            }
            Spacer(minLength: 0)
            HStack(alignment: .firstTextBaseline, spacing: 0) {
                Text(euros).font(.system(size: 58, weight: .heavy)).foregroundStyle(.white)
                Text(cents).font(.system(size: 30, weight: .heavy)).foregroundStyle(WC.orange)
            }
            .minimumScaleFactor(0.5).lineLimit(1)
            .focusable(true)
            .focused($crown)
            .digitalCrownRotation($amount, from: 0, through: 2000, by: 0.1, sensitivity: .medium, isContinuous: false, isHapticFeedbackEnabled: true)
            Label(L10n.t("корона"), systemImage: "digitalcrown.arrow.clockwise").font(.system(size: 12, weight: .bold)).foregroundStyle(WC.orange)
            Spacer(minLength: 0)
            HStack(spacing: 8) {
                TextField(L10n.t("Кажи"), text: $voice)
                    .onSubmit { guard !voice.isEmpty else { return }; store.addText(voice); voice = ""; WKInterfaceDeviceHaptic.success(); step = 3; startUndo(sendNow: true) }
                    .frame(width: 50)
                    .overlay(Image(systemName: "mic.fill").allowsHitTesting(false))
                Button { if amount > 0.004 { step = 1 } } label: { Text(L10n.t("Напред")).font(.system(size: 17, weight: .heavy)).frame(maxWidth: .infinity) }
                    .tint(WC.pink).buttonStyle(.borderedProminent).clipShape(Capsule())
            }
        }
        .padding(.horizontal, 4)
        .onAppear { crown = true }
    }

    private var catStep: some View {
        let shown = more ? cats : Array(cats.prefix(cats.count > 4 ? 3 : 4))
        return ScrollView {
            VStack(spacing: 6) {
                Text(L10n.t("Категория")).font(.system(size: 15, weight: .heavy)).foregroundStyle(WC.green).frame(maxWidth: .infinity, alignment: .leading)
                LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 8) {
                    ForEach(shown, id: \.self) { c in
                        Button { pick(c) } label: { tile(WC.icon(c.key), c.name, Color(hex: c.color) ?? WC.purple) }.buttonStyle(.plain)
                    }
                    if cats.count > 4 && !more {
                        Button { more = true } label: { tile("ellipsis", L10n.t("Още"), WC.purple) }.buttonStyle(.plain)
                    }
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
        .frame(maxWidth: .infinity, minHeight: 74)
        .background(RoundedRectangle(cornerRadius: 22).fill(col))
    }
    private func pick(_ c: QuickCat) {
        cat = c
        if wallets.count > 1 { step = 2 } else { wallet = wallets.first; step = 3; startUndo(sendNow: false) }
    }

    private var walletStep: some View {
        ScrollView {
            VStack(spacing: 6) {
                Text(L10n.t("От коя сметка")).font(.system(size: 15, weight: .heavy)).foregroundStyle(WC.purple).frame(maxWidth: .infinity, alignment: .leading)
                ForEach(wallets, id: \.self) { w in
                    Button { wallet = w; step = 3; startUndo(sendNow: false) } label: {
                        HStack {
                            RoundedRectangle(cornerRadius: 9).fill(Color(hex: w.color) ?? WC.purple).frame(width: 32, height: 32)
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
        ZStack {
            RadialGradient(colors: [WC.green.opacity(0.35), .black], center: .top, startRadius: 4, endRadius: 170).ignoresSafeArea()
            VStack(spacing: 6) {
                ZStack {
                    Circle().stroke(WC.green, lineWidth: 7)
                    Image(systemName: "checkmark").font(.system(size: 34, weight: .heavy)).foregroundStyle(WC.green)
                }.frame(width: 72, height: 72)
                if cat != nil {
                    Text("−" + String(format: "%.2f €", amount).replacingOccurrences(of: ".", with: ",")).font(.system(size: 26, weight: .heavy))
                    Text([cat?.name, wallet?.name].compactMap { $0 }.joined(separator: " · ")).font(.system(size: 14, weight: .bold)).foregroundStyle(WC.green).lineLimit(1)
                } else {
                    Text(L10n.t("Пратено към iPhone")).font(.system(size: 15, weight: .bold)).foregroundStyle(WC.green)
                }
                if left > 0 && timer != nil {
                    Button(L10n.t("Отмени") + " · \(left)") { timer?.invalidate(); timer = nil; step = 0 }
                        .font(.system(size: 16, weight: .heavy)).tint(WC.gray).buttonStyle(.borderedProminent).clipShape(Capsule())
                } else {
                    Button(L10n.t("Готово")) { close() }
                        .font(.system(size: 16, weight: .heavy)).tint(WC.gray).buttonStyle(.borderedProminent).clipShape(Capsule())
                }
            }
        }
    }

    /// Записва се след 5 секунди (дотогава „Отмени“). Гласовите вече са пратени.
    private func startUndo(sendNow: Bool) {
        timer?.invalidate(); left = 5
        if sendNow { timer = nil; return }
        timer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { t in
            left -= 1
            if left <= 0 {
                t.invalidate(); timer = nil
                store.addExpense(amount, cat: cat?.key ?? "other", wallet: wallet?.id)
                WKInterfaceDeviceHaptic.success()
                DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) { close() }
            }
        }
    }
}

/// 4. Семейство и сатоши
struct MorePage: View {
    let d: WidgetData
    var body: some View {
        VStack(spacing: 8) {
            if let fam = d.family, let owed = d.owed, owed > 0.01 {
                Text("👨‍👩‍👧 " + fam).font(.caption2).foregroundStyle(.secondary)
                Text(L10n.t("Дължат ти")).font(.caption2)
                Text(Fmt.eur(owed)).font(.title2.weight(.heavy)).foregroundStyle(.green).privacySensitive()
            }
            HStack(spacing: 6) {
                Text("₿").font(.title3.bold()).foregroundStyle(.orange)
                Text(WidgetData.satsText(d.sats) + " sats").font(.headline).privacySensitive()
            }
            Text(L10n.t("Нетно") + " " + Fmt.short(d.netWorth)).font(.footnote).privacySensitive()
            if let updated = d.updated {
                (Text(L10n.t("Обновено") + " ") + Text(updated, style: .relative)).font(.caption2).foregroundStyle(.secondary)
            }
        }
    }
}

enum WKInterfaceDeviceHaptic {
    static func success() {
        #if os(watchOS)
        WKInterfaceDevice.current().play(.success)
        #endif
    }
}
