import WidgetKit
import SwiftUI

// Един и същ код за уиджетите на iPhone и за complications на Apple Watch.

struct FinanceEntry: TimelineEntry {
    let date: Date
    let data: WidgetData?
}

struct FinanceProvider: TimelineProvider {
    func placeholder(in context: Context) -> FinanceEntry {
        FinanceEntry(date: Date(), data: .sample)
    }

    func getSnapshot(in context: Context, completion: @escaping (FinanceEntry) -> Void) {
        let data = WidgetData.load() ?? (context.isPreview ? .sample : nil)
        completion(FinanceEntry(date: Date(), data: data))
    }

    /// Данните са същите, но „след N дни“ се сменя всеки ден в полунощ
    func getTimeline(in context: Context, completion: @escaping (Timeline<FinanceEntry>) -> Void) {
        let data = WidgetData.load()
        let cal = Calendar.current
        let today = cal.startOfDay(for: Date())
        var entries = [FinanceEntry(date: Date(), data: data)]
        for day in 1...7 {
            if let date = cal.date(byAdding: .day, value: day, to: today) {
                entries.append(FinanceEntry(date: date, data: data))
            }
        }
        completion(Timeline(entries: entries, policy: .atEnd))
    }
}

struct FinanceWidgetView: View {
    @Environment(\.widgetFamily) private var family
    let entry: FinanceEntry

    var body: some View {
        Group {
            if let data = entry.data {
                content(data)
            } else {
                Text("Отвори Финанси")
                    .font(.caption)
                    .multilineTextAlignment(.center)
            }
        }
        .containerBackground(for: .widget) { background }
    }

    @ViewBuilder
    private func content(_ d: WidgetData) -> some View {
        #if os(iOS)
        switch family {
        case .systemSmall: small(d)
        case .systemMedium: medium(d)
        case .accessoryCircular: circular(d)
        case .accessoryInline: inline(d)
        default: rectangular(d)
        }
        #else
        switch family {
        case .accessoryCircular: circular(d)
        case .accessoryInline: inline(d)
        case .accessoryCorner: corner(d)
        default: rectangular(d)
        }
        #endif
    }

    @ViewBuilder
    private var background: some View {
        #if os(iOS)
        if family == .systemSmall || family == .systemMedium {
            LinearGradient(
                colors: [Color(red: 0.07, green: 0.09, blue: 0.14), Color(red: 0.17, green: 0.11, blue: 0.33)],
                startPoint: .topLeading, endPoint: .bottomTrailing
            )
        } else {
            Color.clear
        }
        #else
        Color.clear
        #endif
    }

    // MARK: Заключен екран и часовник

    private func circular(_ d: WidgetData) -> some View {
        Gauge(value: gaugeMonths(d.months), in: 0...12) {
            Text("мес")
        } currentValueLabel: {
            Text(Fmt.months(d.months)).privacySensitive()
        }
        .gaugeStyle(.accessoryCircular)
        .tint(levelColor(d.months))
    }

    private func rectangular(_ d: WidgetData) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            Text("💸 \(Fmt.eur(d.netWorth))")
                .font(.headline)
                .lineLimit(1)
                .minimumScaleFactor(0.6)
                .privacySensitive()
                .widgetAccentable()
            Text("⏳ \(Fmt.months(d.months)) мес · 💵 \(Fmt.months(d.cashMonths))")
                .font(.caption)
                .lineLimit(1)
                .privacySensitive()
            if let line = d.taxLine(at: entry.date) {
                Text(line).font(.caption2).lineLimit(1).minimumScaleFactor(0.7)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func inline(_ d: WidgetData) -> some View {
        Text("💸 \(Fmt.short(d.netWorth)) · \(Fmt.months(d.months)) мес").privacySensitive()
    }

    #if os(watchOS)
    private func corner(_ d: WidgetData) -> some View {
        Text(Fmt.months(d.months))
            .font(.title3.bold())
            .privacySensitive()
            .widgetLabel {
                Gauge(value: gaugeMonths(d.months), in: 0...12) {
                    Text("мес")
                } currentValueLabel: {
                    Text(Fmt.months(d.months))
                } minimumValueLabel: {
                    Text("0")
                } maximumValueLabel: {
                    Text("12")
                }
                .tint(levelColor(d.months))
            }
    }
    #endif

    // MARK: Начален екран (iPhone)

    #if os(iOS)
    private func small(_ d: WidgetData) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text("НЕТНО БОГАТСТВО")
                .font(.system(size: 10, weight: .semibold))
                .foregroundStyle(.secondary)
            Text(Fmt.eur(d.netWorth))
                .font(.title3.bold())
                .lineLimit(1)
                .minimumScaleFactor(0.5)
                .privacySensitive()
            Spacer(minLength: 0)
            stat("⏳", Fmt.months(d.months) + " мес", levelColor(d.months))
            stat("💵", Fmt.months(d.cashMonths) + " мес", levelColor(d.cashMonths, good: 3, ok: 1))
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
        .foregroundStyle(.white)
    }

    private func medium(_ d: WidgetData) -> some View {
        HStack(alignment: .top, spacing: 16) {
            small(d)
            VStack(alignment: .leading, spacing: 6) {
                row("💳 Сметки", Fmt.eur(d.cash))
                row("📈 Инвестиции", Fmt.eur(d.invest))
                row("🧾 Без данък", Fmt.eur(d.taxFreeValue))
                Spacer(minLength: 0)
                if let line = d.taxLine(at: entry.date) {
                    Text(line)
                        .font(.caption2.weight(.semibold))
                        .foregroundStyle(.yellow)
                        .lineLimit(2)
                        .minimumScaleFactor(0.7)
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
            .foregroundStyle(.white)
        }
    }

    private func stat(_ icon: String, _ text: String, _ color: Color) -> some View {
        HStack(spacing: 4) {
            Text(icon)
            Text(text).bold().foregroundStyle(color).privacySensitive()
        }
        .font(.caption)
    }

    private func row(_ label: String, _ value: String) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            Text(label).font(.system(size: 10)).foregroundStyle(.secondary)
            Text(value).font(.caption.bold()).lineLimit(1).minimumScaleFactor(0.6).privacySensitive()
        }
    }
    #endif
}

struct FinanceWidget: Widget {
    let kind = "FinanceWidget"

    var body: some WidgetConfiguration {
        StaticConfiguration(kind: kind, provider: FinanceProvider()) { entry in
            FinanceWidgetView(entry: entry)
        }
        .configurationDisplayName("Финанси")
        .description("Нетно богатство, месеци живот и данъчен срок.")
        .supportedFamilies(Self.families)
    }

    static var families: [WidgetFamily] {
        #if os(iOS)
        return [.systemSmall, .systemMedium, .accessoryCircular, .accessoryRectangular, .accessoryInline]
        #else
        return [.accessoryCircular, .accessoryRectangular, .accessoryInline, .accessoryCorner]
        #endif
    }
}

@main
struct FinanceWidgetBundle: WidgetBundle {
    var body: some Widget {
        FinanceWidget()
    }
}
