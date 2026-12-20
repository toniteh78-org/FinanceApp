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
    func addExpense(_ amount: Double, cat: String) {
        let dict: [String: Any] = ["amount": (amount * 100).rounded() / 100, "cat": cat, "type": "expense"]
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

    var body: some View {
        if let d = store.data {
            TabView {
                TodayPage(d: d)
                BudgetPage(d: d)
                QuickAddPage(d: d)
                MorePage(d: d)
            }
            .tabViewStyle(.verticalPage)
        } else {
            VStack(spacing: 8) {
                Text("💸").font(.largeTitle)
                Text(L10n.t("Отвори Финанси на iPhone, за да дойдат данните."))
                    .font(.footnote)
                    .multilineTextAlignment(.center)
            }
        }
    }
}

/// 1. Днес: колко можеш да похарчиш, следващо плащане, липса
struct TodayPage: View {
    let d: WidgetData
    var body: some View {
        VStack(spacing: 6) {
            ZStack {
                Ring(ratio: 1 - d.todayRatio, color: d.todayRatio < 0.8 ? .green : d.todayRatio < 1 ? .yellow : .red, width: 11)
                VStack(spacing: 0) {
                    Text(Fmt.eur(d.todayLeft ?? 0)).font(.title3.weight(.heavy)).minimumScaleFactor(0.5).lineLimit(1).privacySensitive()
                    Text(L10n.t("днес")).font(.caption2).foregroundStyle(.secondary)
                }
            }
            .frame(width: 104, height: 104)
            if let w = d.shortWallet, let a = d.shortAmount {
                Text("⚠️ " + w + ": −" + Fmt.eur(a)).font(.footnote.bold()).foregroundStyle(.red).lineLimit(1).minimumScaleFactor(0.6).privacySensitive()
            } else if let line = d.nextLine {
                Text("📅 " + line).font(.footnote).lineLimit(2).minimumScaleFactor(0.6).multilineTextAlignment(.center).privacySensitive()
            }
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

/// 3. Бърз разход: короната върти сумата, тап на категория записва
struct QuickAddPage: View {
    let d: WidgetData
    @EnvironmentObject private var store: WatchStore
    @State private var amount: Double = 10
    @State private var saved: String?

    var body: some View {
        VStack(spacing: 6) {
            Text(String(format: "%.2f €", amount).replacingOccurrences(of: ".", with: ","))
                .font(.system(size: 30, weight: .heavy))
                .foregroundStyle(Color(red: 0.98, green: 0.44, blue: 0.52))
                .focusable(true)
                .digitalCrownRotation($amount, from: 0.5, through: 500, by: 0.5, sensitivity: .medium, isContinuous: false, isHapticFeedbackEnabled: true)
            let cats = (d.quick ?? []).isEmpty ? [QuickCat(key: "other", name: L10n.t("Други"), color: "#64748B")] : Array((d.quick ?? []).prefix(4))
            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 6) {
                ForEach(cats, id: \.self) { c in
                    Button {
                        store.addExpense(amount, cat: c.key)
                        WKInterfaceDeviceHaptic.success()
                        saved = c.name
                    } label: {
                        Text(c.name).font(.system(size: 12, weight: .bold)).lineLimit(1).minimumScaleFactor(0.6).frame(maxWidth: .infinity)
                    }
                    .tint(Color(hex: c.color) ?? .purple)
                }
            }
            if let saved {
                Text("✓ " + saved).font(.caption2.bold()).foregroundStyle(.green)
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
