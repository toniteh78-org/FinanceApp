import SwiftUI
import WatchConnectivity
import WidgetKit

@main
struct FinanceWatchApp: App {
    @StateObject private var store = WatchStore()

    var body: some Scene {
        WindowGroup {
            WatchHome().environmentObject(store)
        }
    }
}

/// Получава обобщението от iPhone и го дава на complications.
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
}

struct WatchHome: View {
    @EnvironmentObject private var store: WatchStore

    var body: some View {
        if let d = store.data {
            ScrollView {
                VStack(alignment: .leading, spacing: 10) {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(L10n.t("Нетно богатство")).font(.caption2).foregroundStyle(.secondary)
                        Text(Fmt.eur(d.netWorth))
                            .font(.title3.bold())
                            .lineLimit(1)
                            .minimumScaleFactor(0.5)
                            .privacySensitive()
                    }

                    gauge(L10n.t("⏳ Месеци живот"), d.months, levelColor(d.months))
                    gauge(L10n.t("💵 Само с кеш"), d.cashMonths, levelColor(d.cashMonths, good: 3, ok: 1))

                    HStack {
                        stat("💳", Fmt.short(d.cash))
                        Spacer()
                        stat("📈", Fmt.short(d.invest))
                    }

                    if let line = d.taxLine() {
                        Text(line)
                            .font(.footnote.weight(.semibold))
                            .foregroundStyle(.yellow)
                    }
                    if d.taxFreeValue > 0 {
                        Text(L10n.t("✅ Без данък") + ": " + Fmt.eur(d.taxFreeValue))
                            .font(.footnote)
                            .foregroundStyle(.green)
                    }

                    if let updated = d.updated {
                        (Text(L10n.t("Обновено") + " ") + Text(updated, style: .relative))
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
        } else {
            VStack(spacing: 8) {
                Text("💸").font(.largeTitle)
                Text(L10n.t("Отвори Финанси на iPhone, за да дойдат данните."))
                    .font(.footnote)
                    .multilineTextAlignment(.center)
            }
        }
    }

    private func gauge(_ title: String, _ months: Double, _ color: Color) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            HStack {
                Text(title).font(.caption2)
                Spacer()
                Text(Fmt.months(months) + " " + L10n.t("мес")).font(.caption2.bold()).foregroundStyle(color)
            }
            Gauge(value: gaugeMonths(months), in: 0...12) { EmptyView() }
                .gaugeStyle(.accessoryLinearCapacity)
                .tint(color)
        }
    }

    private func stat(_ icon: String, _ value: String) -> some View {
        HStack(spacing: 3) {
            Text(icon)
            Text(value).font(.footnote.bold()).privacySensitive()
        }
    }
}
