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

    var body: some View {
        if let d = store.data {
            TabView(selection: $page) {
                TodayPage(d: d, add: { withAnimation { page = 1 } }).tag(0)
                QuickAddPage(d: d).tag(1)
                OneTapPage(d: d).tag(2)
                BudgetPage(d: d).tag(3)
            }
            .tabViewStyle(.verticalPage)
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
        VStack(spacing: 8) {
            ZStack {
                Ring(ratio: 1 - d.todayRatio, color: d.todayRatio < 0.8 ? .green : d.todayRatio < 1 ? .yellow : .red, width: 14)
                VStack(spacing: 0) {
                    Text(L10n.t("днес")).font(.system(size: 13, weight: .semibold)).foregroundStyle(.green)
                    Text(Fmt.eur(d.todayLeft ?? 0)).font(.system(size: 30, weight: .heavy)).minimumScaleFactor(0.5).lineLimit(1).privacySensitive()
                }
            }
            .frame(width: 128, height: 128)
            Button(action: add) {
                Label(L10n.t("Разход"), systemImage: "plus").font(.system(size: 18, weight: .heavy)).frame(maxWidth: .infinity)
            }
            .tint(Color(red: 0.96, green: 0.25, blue: 0.37))
            .buttonStyle(.borderedProminent)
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

/// 3. Бърз разход: сума (корона) → категория → сметка → готово, с 5 секунди за отмяна. Или с глас, или с един клик.
struct QuickAddPage: View {
    let d: WidgetData
    @EnvironmentObject private var store: WatchStore
    @State private var amount: Double = 10
    @State private var step = 0            // 0 сума, 1 категория, 2 сметка, 3 готово
    @State private var cat: QuickCat?
    @State private var wallet: WalletItem?
    @State private var voice = ""
    @State private var left = 5
    @State private var timer: Timer?

    private var cats: [QuickCat] { (d.quick ?? []).isEmpty ? [QuickCat(key: "other", name: L10n.t("Други"), color: "#64748B")] : Array((d.quick ?? []).prefix(6)) }
    private var wallets: [WalletItem] { d.wallets ?? [] }
    private let rose = Color(red: 0.98, green: 0.44, blue: 0.52)

    var body: some View {
        Group {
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
        ScrollView {
            VStack(spacing: 6) {
                Text(String(format: "%.2f", amount).replacingOccurrences(of: ".", with: ","))
                    .font(.system(size: 44, weight: .heavy)).foregroundStyle(.white).minimumScaleFactor(0.6).lineLimit(1)
                    .focusable(true)
                    .digitalCrownRotation($amount, from: 0.5, through: 1000, by: 0.1, sensitivity: .medium, isContinuous: false, isHapticFeedbackEnabled: true)
                Button { step = 1 } label: { Text(L10n.t("Напред")).font(.system(size: 18, weight: .heavy)).frame(maxWidth: .infinity) }
                    .tint(rose).buttonStyle(.borderedProminent)
                TextField(L10n.t("🎙 Кажи: 23,40 Лидл с картата"), text: $voice)
                    .onSubmit { store.addText(voice); voice = ""; WKInterfaceDeviceHaptic.success(); step = 3; startUndo(sendNow: true) }
                    .font(.footnote)
            }
        }
    }

    private var catStep: some View {
        ScrollView {
            VStack(spacing: 6) {
                Text("−" + String(format: "%.2f €", amount).replacingOccurrences(of: ".", with: ",")).font(.headline).foregroundStyle(.secondary)
                LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 8) {
                    ForEach(Array(cats.prefix(4)), id: \.self) { c in
                        Button { cat = c; step = wallets.count > 1 ? 2 : 3; if step == 3 { wallet = wallets.first; startUndo(sendNow: false) } } label: {
                            Text(c.name).font(.system(size: 15, weight: .heavy)).lineLimit(2).minimumScaleFactor(0.6).multilineTextAlignment(.center)
                                .frame(maxWidth: .infinity, minHeight: 62)
                        }
                        .buttonStyle(.plain)
                        .background(RoundedRectangle(cornerRadius: 18).fill(Color(hex: c.color) ?? .purple))
                    }
                }
                Button(L10n.t("Назад")) { step = 0 }.font(.footnote)
            }
        }
    }

    private var walletStep: some View {
        ScrollView {
            VStack(spacing: 6) {
                Text(L10n.t("От коя сметка")).font(.headline).foregroundStyle(Color(red: 0.65, green: 0.58, blue: 1))
                ForEach(wallets, id: \.self) { w in
                    Button { wallet = w; step = 3; startUndo(sendNow: false) } label: {
                        HStack {
                            RoundedRectangle(cornerRadius: 8).fill(Color(hex: w.color) ?? .purple).frame(width: 30, height: 30)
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
        VStack(spacing: 6) {
            ZStack {
                Circle().stroke(Color.green.opacity(0.3), lineWidth: 6)
                Image(systemName: "checkmark").font(.system(size: 30, weight: .bold)).foregroundStyle(.green)
            }.frame(width: 64, height: 64)
            Text("−" + String(format: "%.2f €", amount).replacingOccurrences(of: ".", with: ",")).font(.title3.weight(.heavy))
            Text([cat?.name, wallet?.name].compactMap { $0 }.joined(separator: " · ")).font(.footnote).foregroundStyle(.green).lineLimit(1)
            if left > 0 && timer != nil {
                Button(L10n.t("Отмени") + " · \(left)") { timer?.invalidate(); timer = nil; step = 0 }.font(.footnote)
            } else {
                Button(L10n.t("Нов разход")) { step = 0; cat = nil; wallet = nil }.font(.footnote)
            }
        }
    }

    /// Записва се след 5 секунди (дотогава „Отмени“). Гласовите и „един клик“ вече са пратени.
    private func startUndo(sendNow: Bool) {
        timer?.invalidate(); left = 5
        if sendNow { timer = nil; return }
        timer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { t in
            left -= 1
            if left <= 0 {
                t.invalidate(); timer = nil
                store.addExpense(amount, cat: cat?.key ?? "other", wallet: wallet?.id)
                WKInterfaceDeviceHaptic.success()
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
