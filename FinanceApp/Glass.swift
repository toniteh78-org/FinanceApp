import SwiftUI

// Liquid Glass на iOS 26 (Xcode 26), иначе матово стъкло.

extension View {
    @ViewBuilder
    func glassCapsule() -> some View {
        #if compiler(>=6.2)
        if #available(iOS 26.0, *) {
            self.glassEffect(.regular.interactive(), in: Capsule())
        } else {
            fallbackGlass(Capsule())
        }
        #else
        fallbackGlass(Capsule())
        #endif
    }

    @ViewBuilder
    func glassCircle(tint: Color) -> some View {
        #if compiler(>=6.2)
        if #available(iOS 26.0, *) {
            self.glassEffect(.regular.tint(tint).interactive(), in: Circle())
        } else {
            self.background(Circle().fill(tint))
                .shadow(color: tint.opacity(0.45), radius: 14, y: 6)
        }
        #else
        self.background(Circle().fill(tint))
            .shadow(color: tint.opacity(0.45), radius: 14, y: 6)
        #endif
    }

    @ViewBuilder
    func glassCard(cornerRadius: CGFloat = 28) -> some View {
        #if compiler(>=6.2)
        if #available(iOS 26.0, *) {
            self.glassEffect(.regular, in: RoundedRectangle(cornerRadius: cornerRadius, style: .continuous))
        } else {
            fallbackGlass(RoundedRectangle(cornerRadius: cornerRadius, style: .continuous))
        }
        #else
        fallbackGlass(RoundedRectangle(cornerRadius: cornerRadius, style: .continuous))
        #endif
    }

    func fallbackGlass<S: Shape>(_ shape: S) -> some View {
        self.background(.ultraThinMaterial, in: shape)
            .overlay(shape.stroke(Color.white.opacity(0.14), lineWidth: 0.6))
            .shadow(color: .black.opacity(0.25), radius: 14, y: 6)
    }
}

/// Копче на стъкло в цвета на темата (Начало и ＋). Рисувано е, не е живо стъкло — не товари телефона.
private struct GlassBall: View {
    let color: Color
    var body: some View {
        Circle().fill(color)
            .overlay(Circle().fill(LinearGradient(stops: [
                .init(color: .white.opacity(0.30), location: 0),
                .init(color: .clear, location: 0.5),
                .init(color: .black.opacity(0.34), location: 1)
            ], startPoint: .topLeading, endPoint: .bottomTrailing)))
            .overlay(alignment: .top) {
                GeometryReader { g in
                    Ellipse()
                        .fill(LinearGradient(colors: [.white.opacity(0.5), .white.opacity(0.04)], startPoint: .top, endPoint: .bottom))
                        .frame(width: g.size.width * 0.86, height: g.size.height * 0.66)
                        .position(x: g.size.width / 2, y: g.size.height * 0.03)
                }
            }
            .clipShape(Circle())
            .overlay(Circle().strokeBorder(Color.white.opacity(0.4), lineWidth: 1.2))
    }
}

/// Долната лента: стъкло с цветните рисунки; избраният раздел свети, другите са приглушени; голямото „Начало“ стърчи отгоре и отдолу; ＋ е над лентата
struct BottomBar: View {
    @ObservedObject var model: AppModel
    private let homeSize: CGFloat = 72
    private var dark: Bool { model.scheme == .dark }

    var body: some View {
        let tabs = model.barTabs.filter { $0.id != "home" }
        let left = Array(tabs.prefix(2)), right = Array(tabs.dropFirst(2))
        VStack(spacing: 0) {
            if !model.readonly && model.showPlus {
                HStack {
                    Spacer()
                    Button { model.quickAdd("plus") } label: {
                        Image(systemName: "plus")
                            .font(.system(size: 20, weight: .heavy))
                            .foregroundStyle(.white)
                            .frame(width: 44, height: 44)
                            .background(GlassBall(color: model.accent))
                            .shadow(color: model.accent.opacity(0.5), radius: 9, y: 6)
                            .contentShape(Circle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel(L10n.t("Нов запис"))
                }
                .padding(.trailing, 20)
                .padding(.bottom, 11)
            }

            ZStack(alignment: .center) {
                HStack(spacing: 0) {
                    ForEach(left) { tabButton($0) }
                    Color.clear.frame(width: homeSize + 4, height: 1)
                    ForEach(right) { tabButton($0) }
                }
                .padding(.horizontal, 5)
                .frame(height: 58)
                .background(barGlass)

                homeButton
            }
            .padding(.horizontal, 12)
            // по-близо до чертичката на iPhone (Начало пак не я застъпва)
            .padding(.bottom, -19)
        }
    }

    private var barGlass: some View {
        Capsule()
            .fill(dark ? Color(red: 17 / 255, green: 20 / 255, blue: 31 / 255) : Color.white)
            .overlay(Capsule().fill(LinearGradient(stops: [
                .init(color: dark ? .white.opacity(0.16) : .white, location: 0),
                .init(color: dark ? .white.opacity(0.03) : .black.opacity(0.06), location: 0.6)
            ], startPoint: .top, endPoint: .bottom)))
            .overlay(Capsule().strokeBorder(LinearGradient(colors: dark
                ? [.white.opacity(0.36), .white.opacity(0.13)]
                : [.black.opacity(0.08), .black.opacity(0.14)], startPoint: .top, endPoint: .bottom), lineWidth: 1))
            .shadow(color: .black.opacity(dark ? 0.45 : 0.18), radius: 15, y: 10)
    }

    private var homeButton: some View {
        let selected = model.tab == .home
        return Button {
            withAnimation(.snappy) { model.tab = .home }
        } label: {
            VStack(spacing: 0) {
                AppTab.home.art(40)
                Text(AppTab.home.title)
                    .font(.system(size: 10.5, weight: .heavy))
                    .lineLimit(1)
                    .minimumScaleFactor(0.7)
                    .shadow(color: .black.opacity(0.4), radius: 1, y: 1)
                    .padding(.horizontal, 5)
            }
            .foregroundStyle(.white)
            .frame(width: homeSize, height: homeSize)
            .background(GlassBall(color: model.accent))
            // тъмен пръстен около копчето: отделя го от лентата
            .background(Circle().fill(model.background).padding(-4))
            .shadow(color: model.accent.opacity(selected ? 0.5 : 0.25), radius: 10, y: 6)
            .contentShape(Circle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(AppTab.home.title)
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    private func tabButton(_ tab: AppTab) -> some View {
        let selected = model.tab == tab
        return Button {
            // и ако е отворено ☰: тапването затваря менюто и води към избрания раздел (таблото го прави)
            withAnimation(.snappy) { model.tab = tab }
        } label: {
            VStack(spacing: 0) {
                tab.art(33)
                    .saturation(selected ? 1 : 0.75)
                    .opacity(selected ? 1 : 0.62)
                Text(tab.title)
                    .font(.system(size: 11, weight: .bold))
                    .lineLimit(1)
                    .minimumScaleFactor(0.7)
                    .padding(.horizontal, 3)
            }
            .frame(maxWidth: .infinity)
            .frame(height: 50)
            .foregroundStyle(selected ? Color.white : dark ? Color.white.opacity(0.72) : Color.black.opacity(0.66))
            .background {
                if selected {
                    Capsule()
                        .fill(LinearGradient(colors: [model.accent.opacity(dark ? 0.55 : 0.82), model.accent.opacity(dark ? 0.3 : 0.95)], startPoint: .topLeading, endPoint: .bottomTrailing))
                        .overlay(Capsule().strokeBorder(Color.white.opacity(0.32), lineWidth: 1))
                }
            }
            .contentShape(Capsule())
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(selected ? .isSelected : [])
    }
}

extension AppTab {
    /// Цветната рисунка на раздела; ако липсва — старият знак
    @ViewBuilder
    func art(_ size: CGFloat) -> some View {
        if UIImage(named: "tab-" + id) != nil {
            Image("tab-" + id).resizable().interpolation(.high).scaledToFit().frame(width: size, height: size).accessibilityHidden(true)
        } else {
            Image(systemName: icon).font(.system(size: size * 0.7, weight: .semibold)).frame(width: size, height: size)
        }
    }
}
