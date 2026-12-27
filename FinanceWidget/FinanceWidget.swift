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

    /// Тегли цените сам, ако са по-стари от 5 минути. Следващото обновяване: след ~15 мин (решава iOS).
    func getTimeline(in context: Context, completion: @escaping (Timeline<FinanceEntry>) -> Void) {
        Task {
            var data = WidgetData.load()
            if let current = data, Date().timeIntervalSince(current.lastRefresh) > 5 * 60 {
                let fresh = await current.withFreshPrices()
                if fresh != current {
                    WidgetData.save(fresh)
                    data = fresh
                }
            }
            let next = Date().addingTimeInterval(15 * 60)
            completion(Timeline(entries: [FinanceEntry(date: Date(), data: data)], policy: .after(next)))
        }
    }
}

struct FinanceWidgetView: View {
    @Environment(\.widgetFamily) private var family
    @Environment(\.widgetRenderingMode) private var renderingMode
    let entry: FinanceEntry

    var body: some View {
        Group {
            if let data = entry.data {
                content(data)
            } else {
                Text(L10n.t("Отвори Финанси"))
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
        case .systemLarge: large(d)
        case .accessoryCircular: circular(d)
        case .accessoryInline: inline(d)
        default: rectangular(d)
        }
        #else
        // 2.61: на часовника — „+ Добави“ и портфолиото, ярко и без емоджи
        switch family {
        case .accessoryCircular: wAdd().widgetURL(URL(string: "finance://add"))
        case .accessoryInline: wInline(d).widgetURL(URL(string: "finance://portfolio"))
        case .accessoryCorner: wCorner().widgetURL(URL(string: "finance://add"))
        default: wPortfolio(d).widgetURL(URL(string: "finance://portfolio"))
        }
        #endif
    }

    /// Пълен цвят: градиент в акцентния цвят. Оцветен/прозрачен режим (iOS 26): системата рисува фона.
    @ViewBuilder
    private var background: some View {
        #if os(iOS)
        if renderingMode == .fullColor && (family == .systemSmall || family == .systemMedium || family == .systemLarge) {
            ZStack {   // 2.62: черно стъкло
                Color(red: 0.035, green: 0.035, blue: 0.045)
                LinearGradient(colors: [Color.white.opacity(0.13), Color.white.opacity(0.03), accent.opacity(0.10)],
                               startPoint: .topLeading, endPoint: .bottomTrailing)
                Circle().fill(Color.white.opacity(0.06)).frame(width: 120, height: 120)
                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topTrailing).offset(x: 40, y: -40)
            }
        } else {
            Color.clear
        }
        #else
        Color.clear
        #endif
    }

    private var accent: Color { entry.data?.accentColor ?? .purple }

    // MARK: Заключен екран и часовник (2.56: днес можеш, следващо плащане, сатоши)

    private func circular(_ d: WidgetData) -> some View {
        Gauge(value: 1 - d.todayRatio, in: 0...1) {
            Text(L10n.t("днес"))
        } currentValueLabel: {
            Text(Fmt.short(d.todayLeft ?? 0).replacingOccurrences(of: " €", with: "€")).privacySensitive()
        }
        .gaugeStyle(.accessoryCircular)
        .tint(d.todayRatio < 0.8 ? .green : d.todayRatio < 1 ? .yellow : .red)
        .widgetAccentable()
    }

    private func rectangular(_ d: WidgetData) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            if let w = d.shortWallet, let a = d.shortAmount {
                (Text(Image(systemName: "exclamationmark.triangle.fill")) + Text(" " + w)).font(.headline).lineLimit(1).widgetAccentable()
                Text(L10n.t("липсват") + " " + Fmt.eur(a)).font(.caption).privacySensitive()
                if let f = d.shortFor { Text(f).font(.caption2).lineLimit(1) }
            } else if let line = d.nextLine {
                (Text(Image(systemName: "calendar")) + Text(" " + L10n.t("СЛЕДВАЩО"))).font(.caption2.bold()).widgetAccentable()
                Text(line).font(.caption).lineLimit(2).minimumScaleFactor(0.7).privacySensitive()
            } else {
                (Text(Image(systemName: "eurosign.circle.fill")) + Text(" \(Fmt.eur(d.netWorth))")).font(.headline).lineLimit(1).minimumScaleFactor(0.6).privacySensitive().widgetAccentable()
                (Text(Image(systemName: "hourglass")) + Text(" " + Fmt.months(d.months) + " " + L10n.t("мес"))).font(.caption).privacySensitive()
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func inline(_ d: WidgetData) -> some View {
        (Text(Image(systemName: "bitcoinsign.circle")) + Text(" " + WidgetData.satsText(d.sats) + " · " + L10n.t("днес") + " " + Fmt.short(d.todayLeft ?? 0))).privacySensitive()
    }

    #if os(watchOS)
    private static let wPink = Color(red: 1, green: 0.22, blue: 0.37)
    private static let wGreen = Color(red: 0.19, green: 0.82, blue: 0.35)
    private static let wOrange = Color(red: 1, green: 0.62, blue: 0.04)
    private static let wViolet = Color(red: 0.72, green: 0.61, blue: 1)
    /// 2.93: оригиналната иконка на приложението (2.95: 84 × 84 — по-голяма картинка часовникът отказва и остава старият знак); на едноцветен циферблат — същата, в неговия цвят
    @ViewBuilder
    private func wIcon<S: Shape>(_ shape: S) -> some View {
        if renderingMode == .fullColor {
            Image("wicon").resizable().scaledToFit().clipShape(shape)
        } else {
            Image("wicon-mono").resizable().scaledToFit().background(shape.fill(Color.white.opacity(0.16))).clipShape(shape)
        }
    }
    private func wAdd() -> some View {
        wIcon(Circle()).widgetAccentable().accessibilityLabel(L10n.t("Добави"))
    }
    private func wCorner() -> some View {
        wIcon(Circle()).widgetAccentable().accessibilityLabel(L10n.t("Добави"))
            .widgetLabel { Text(L10n.t("Добави")).foregroundStyle(Self.wViolet) }
    }
    private func wInline(_ d: WidgetData) -> some View {
        Text(L10n.t("Портфолио") + " " + Fmt.short(d.invest)).privacySensitive()
    }
    private func wPortfolio(_ d: WidgetData) -> some View {
        let ch = d.investDay ?? d.investPnl ?? 0
        return VStack(alignment: .leading, spacing: 1) {
            HStack(spacing: 5) {
                wIcon(RoundedRectangle(cornerRadius: 5, style: .continuous)).frame(width: 18, height: 18)
                Text(L10n.t("Портфолио")).font(.system(size: 13, weight: .heavy)).foregroundStyle(Self.wOrange).lineLimit(1)
            }
            .widgetAccentable()
            Text(Fmt.eur(d.invest)).font(.system(size: 22, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.5).privacySensitive()
            if d.investDay != nil || d.investPnl != nil {
                Text((ch >= 0 ? "▲ +" : "▼ −") + Fmt.eur(abs(ch)) + (d.investDay != nil ? " " + L10n.t("днес") : ""))
                    .font(.system(size: 13, weight: .bold)).foregroundStyle(ch >= 0 ? Self.wGreen : Self.wPink).privacySensitive()
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
    private func corner(_ d: WidgetData) -> some View {
        Text(Fmt.short(d.todayLeft ?? 0).replacingOccurrences(of: " €", with: "€"))
            .font(.title3.bold())
            .privacySensitive()
            .widgetLabel {
                Gauge(value: 1 - d.todayRatio, in: 0...1) { Text(L10n.t("днес")) }
                    .tint(d.todayRatio < 0.8 ? .green : .orange)
            }
    }
    #endif

    // MARK: Начален екран (iPhone)

    #if os(iOS)
    private var fg: Color { renderingMode == .fullColor ? .white : .primary }

    /// 2.95: същите рисунки като в приложението; при оцветен/прозрачен екран остават едноцветните знаци
    @ViewBuilder
    private func pic(_ art: String, _ sf: String, _ size: CGFloat, _ sfSize: CGFloat) -> some View {
        if renderingMode == .fullColor {
            Image("art-" + art).resizable().interpolation(.high).scaledToFit().frame(width: size, height: size)
        } else {
            Image(systemName: sf).font(.system(size: sfSize, weight: .bold))
        }
    }

    private func ring(_ ratio: Double, _ color: Color, _ size: CGFloat, _ w: CGFloat) -> some View {
        ZStack {
            Circle().stroke(Color.white.opacity(0.14), lineWidth: w)
            Circle().trim(from: 0, to: max(0.02, ratio)).stroke(color, style: StrokeStyle(lineWidth: w, lineCap: .round)).rotationEffect(.degrees(-90))
        }
        .frame(width: size, height: size)
    }

    private func small(_ d: WidgetData) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(L10n.t("Днес можеш")).font(.system(size: 11, weight: .bold)).foregroundStyle(fg.opacity(0.8))
            HStack(spacing: 10) {
                ZStack {
                    ring(1 - d.todayRatio, d.todayRatio < 0.8 ? .green : d.todayRatio < 1 ? .yellow : .red, 54, 7)
                    Text("\(Int(((1 - d.todayRatio) * 100).rounded()))%").font(.system(size: 11, weight: .heavy))
                }
                VStack(alignment: .leading, spacing: 0) {
                    Text(Fmt.eur(d.todayLeft ?? 0)).font(.title3.weight(.heavy)).lineLimit(1).minimumScaleFactor(0.5).privacySensitive()
                    Text(L10n.t("до утре")).font(.system(size: 10)).foregroundStyle(fg.opacity(0.7))
                }
            }
            Spacer(minLength: 0)
            if let line = d.nextLine {
                HStack(spacing: 4) { pic("cal", "calendar", 14, 10); Text(line).lineLimit(2).minimumScaleFactor(0.7) }.font(.system(size: 10, weight: .semibold)).privacySensitive()
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
        .foregroundStyle(fg)
    }

    private func medium(_ d: WidgetData) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                pic("pie", "chart.pie.fill", 15, 10).foregroundStyle(.white)
                    .frame(width: 20, height: 20).finGlass(Color(red: 0.93, green: 0.28, blue: 0.6), 7, shadow: false)
                Text(L10n.t("Месец")).font(.system(size: 13, weight: .heavy))
                Text("−" + Fmt.eur(d.monthSpend ?? 0)).font(.system(size: 13, weight: .heavy)).foregroundStyle(Color(red: 0.97, green: 0.44, blue: 0.44)).privacySensitive()
                Spacer()
            }
            HStack(spacing: 8) {
                quickButton("out", "minus", L10n.t("Разход"), Color(red: 0.96, green: 0.25, blue: 0.37), "add?type=expense")
                quickButton("in", "plus", L10n.t("Приход"), Color(red: 0.06, green: 0.73, blue: 0.51), "add?type=income")
                ForEach((d.quick ?? []).prefix(2), id: \.self) { q in
                    quickButton(q.art ?? "other", CatSym.of(q), CatSym.short(q.name), Color(hex: q.color) ?? .purple, "add?type=expense&cat=" + (q.key.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? ""))
                }
            }
            if let b = d.budgets, !b.isEmpty {
                HStack(spacing: 6) {
                    ForEach(b.prefix(3), id: \.self) { x in
                        VStack(alignment: .leading, spacing: 2) {
                            Text(x.name + " \(Int(x.pct))%").font(.system(size: 9, weight: .bold)).lineLimit(1)
                            GeometryReader { g in
                                ZStack(alignment: .leading) {
                                    Capsule().fill(Color.white.opacity(0.12))
                                    let bc = x.pct >= 100 ? Color.red : x.pct >= 80 ? Color.yellow : (Color(hex: x.color) ?? .green)
                                    Capsule().fill(LinearGradient(colors: [bc.opacity(0.75), bc], startPoint: .top, endPoint: .bottom))
                                        .frame(width: max(5, g.size.width * min(1, x.pct / 100))).shadow(color: bc.opacity(0.7), radius: 3)
                                }
                            }.frame(height: 5)
                        }
                    }
                }
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .foregroundStyle(fg)
    }

    private func quickButton(_ art: String, _ sf: String, _ title: String, _ color: Color, _ path: String) -> some View {
        Link(destination: URL(string: "finansi://" + path) ?? URL(string: "finansi://add")!) {
            VStack(spacing: 4) {
                pic(art, sf, 33, 17).foregroundStyle(.white)
                    .shadow(color: .black.opacity(0.3), radius: 1, x: 0, y: 1)
                    .frame(width: 42, height: 42).finGlass(color, 13)
                Text(title).font(.system(size: 10, weight: .bold)).lineLimit(1).minimumScaleFactor(0.8)
            }
            .frame(maxWidth: .infinity)
        }
    }

    private func large(_ d: WidgetData) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(alignment: .top) {
                VStack(alignment: .leading, spacing: 0) {
                    Text(L10n.t("ФИНАНСИ")).font(.system(size: 11, weight: .heavy)).foregroundStyle(fg.opacity(0.7))
                    Text(Fmt.eur(d.netWorth)).font(.system(size: 28, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.5).privacySensitive()
                    HStack(spacing: 3) { pic("hour", "hourglass", 14, 10); Text(Fmt.months(d.months) + " " + L10n.t("мес") + " ·"); pic("btc", "bitcoinsign.circle", 14, 10); Text(WidgetData.satsText(d.sats)) }.font(.caption2).lineLimit(1).minimumScaleFactor(0.7).privacySensitive()
                }
                Spacer()
                ZStack { ring(1 - d.todayRatio, .green, 50, 7); Text(Fmt.short(d.todayLeft ?? 0).replacingOccurrences(of: " €", with: "€")).font(.system(size: 10, weight: .heavy)).privacySensitive() }
            }
            if let wk = d.week, wk.count == 7 {
                HStack(alignment: .firstTextBaseline) {
                    Text(L10n.t("Тази седмица")).font(.system(size: 11, weight: .heavy)).foregroundStyle(fg.opacity(0.7))
                    Text("−" + Fmt.eur(wk.reduce(0, +))).font(.system(size: 15, weight: .heavy)).privacySensitive()
                }
                weekBars(wk)
            } else {
                heatGrid(d)
            }
            if let w = d.shortWallet, let a = d.shortAmount {
                (Text(Image(systemName: "exclamationmark.triangle.fill")) + Text(" " + w + ": " + L10n.t("липсват") + " " + Fmt.eur(a))).font(.caption.bold()).foregroundStyle(Color(red: 1, green: 0.65, blue: 0.7)).lineLimit(1).privacySensitive()
            }
            if let line = d.nextLine { HStack(spacing: 5) { pic("cal", "calendar", 16, 11); Text(line).lineLimit(1) }.font(.caption.bold()).privacySensitive() }
            Spacer(minLength: 0)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .foregroundStyle(fg)
    }

    private func weekBars(_ wk: [Double]) -> some View {
        let mx = max(1, wk.max() ?? 1)
        let names = L10n.current == "de" ? ["M", "D", "M", "D", "F", "S", "S"] : L10n.current == "en" ? ["M", "T", "W", "T", "F", "S", "S"] : ["П", "В", "С", "Ч", "П", "С", "Н"]
        return HStack(alignment: .bottom, spacing: 6) {
            ForEach(0..<7, id: \.self) { i in
                VStack(spacing: 3) {
                    GeometryReader { g in
                        VStack { Spacer(minLength: 0)
                            RoundedRectangle(cornerRadius: 6)
                                .fill(wk[i] == mx && wk[i] > 0
                                      ? LinearGradient(colors: [Color(red: 0.98, green: 0.44, blue: 0.52), Color(red: 0.75, green: 0.07, blue: 0.24)], startPoint: .top, endPoint: .bottom)
                                      : LinearGradient(colors: [Color(red: 0.65, green: 0.58, blue: 1), Color(red: 0.36, green: 0.25, blue: 0.85)], startPoint: .top, endPoint: .bottom))
                                .frame(height: max(3, g.size.height * wk[i] / mx))
                        }
                    }
                    Text(names[i]).font(.system(size: 9, weight: .bold)).foregroundStyle(fg.opacity(0.7))
                }
            }
        }
        .frame(height: 96)
    }

    private func heatGrid(_ d: WidgetData) -> some View {
        let heat = d.heat ?? [], lead = d.heatStart ?? 0
        let cells: [Int] = Array(repeating: -1, count: lead) + heat
        let rows = Int((Double(cells.count) / 7).rounded(.up))
        let shades: [Color] = [Color.white.opacity(0.07), Color(red: 0.77, green: 0.71, blue: 0.99).opacity(0.45), Color(red: 0.65, green: 0.55, blue: 0.98).opacity(0.7), Color(red: 0.49, green: 0.23, blue: 0.93), Color(red: 0.88, green: 0.11, blue: 0.28)]
        return VStack(spacing: 3) {
            ForEach(0..<max(rows, 1), id: \.self) { r in
                HStack(spacing: 3) {
                    ForEach(0..<7, id: \.self) { c in
                        let i = r * 7 + c
                        let v = i < cells.count ? cells[i] : -1
                        RoundedRectangle(cornerRadius: 4).fill(v < 0 ? Color.clear : shades[min(4, max(0, v))]).frame(height: 16)
                    }
                }
            }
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
        .configurationDisplayName(L10n.t("Финанси", WidgetData.load()?.lang))
        .description(L10n.t("Днес можеш, бърз запис, бюджети, следващо плащане и сатоши.", WidgetData.load()?.lang))
        .supportedFamilies(Self.families)
    }

    static var families: [WidgetFamily] {
        #if os(iOS)
        return [.systemSmall, .systemMedium, .systemLarge, .accessoryCircular, .accessoryRectangular, .accessoryInline]
        #else
        return [.accessoryCircular, .accessoryRectangular, .accessoryInline, .accessoryCorner]
        #endif
    }
}

#if os(iOS)
/// 2.57: малка оранжева джаджа „Сатоши“ — колко сатоши имаш и цената на 1 ₿
struct SatsWidget: Widget {
    let kind = "FinanceSats"
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: kind, provider: FinanceProvider()) { entry in
            SatsView(entry: entry)
        }
        .configurationDisplayName(L10n.t("Сатоши", WidgetData.load()?.lang))
        .description(L10n.t("Днес можеш, бърз запис, бюджети, следващо плащане и сатоши.", WidgetData.load()?.lang))
        .supportedFamilies([.systemSmall])
    }
}

struct SatsView: View {
    @Environment(\.widgetRenderingMode) private var renderingMode
    let entry: FinanceEntry
    var body: some View {
        let d = entry.data
        VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 6) {
                Group { if renderingMode == .fullColor { Image("art-btc").resizable().interpolation(.high).scaledToFit().frame(width: 21, height: 21) } else { Image(systemName: "bitcoinsign").font(.system(size: 14, weight: .heavy)) } }.foregroundStyle(.white)
                    .frame(width: 26, height: 26).finGlass(Color(red: 0.96, green: 0.62, blue: 0.04), 9, shadow: false)
                Text(L10n.t("Сатоши")).font(.system(size: 13, weight: .heavy))
            }
            Spacer(minLength: 0)
            Text(WidgetData.satsText(d?.sats)).font(.system(size: 28, weight: .heavy)).lineLimit(1).minimumScaleFactor(0.5).privacySensitive()
            if let p = d?.btcEur, p > 0 {
                Text("1 BTC = " + Fmt.eur(p)).font(.system(size: 11, weight: .semibold)).opacity(0.9).lineLimit(1).minimumScaleFactor(0.6)
            }
        }
        .foregroundStyle(.white)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .containerBackground(for: .widget) {
            LinearGradient(colors: [Color(red: 0.96, green: 0.62, blue: 0.04), Color(red: 0.71, green: 0.33, blue: 0.04), Color(red: 0.27, green: 0.10, blue: 0.01)], startPoint: .topLeading, endPoint: .bottomTrailing)
        }
        .widgetURL(URL(string: "finansi://tab?v=bitcoin"))
    }
}
#endif

@main
struct FinanceWidgetBundle: WidgetBundle {
    var body: some Widget {
        FinanceWidget()
        #if os(iOS)
        SatsWidget()
        #endif
    }
}
