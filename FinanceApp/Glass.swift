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

/// Долната лента: ниска плаваща стъклена капсула, кръгло „Начало“ стърчи отгоре, малко ＋ над лентата
struct BottomBar: View {
    @ObservedObject var model: AppModel
    private let homeSize: CGFloat = 54

    var body: some View {
        let tabs = model.barTabs.filter { $0.id != "home" }
        let left = Array(tabs.prefix(2)), right = Array(tabs.dropFirst(2))
        VStack(spacing: 0) {
            if !model.readonly {
                HStack {
                    Spacer()
                    Menu {
                        Button { model.quickAdd("expense") } label: { Label(L10n.t("Разход"), systemImage: "minus.circle") }
                        Button { model.quickAdd("income") } label: { Label(L10n.t("Приход"), systemImage: "plus.circle") }
                        Button { model.quickAdd("transfer") } label: { Label(L10n.t("Трансфер"), systemImage: "arrow.left.arrow.right") }
                        Button { model.quickAdd("pocket") } label: { Label(L10n.t("В джоб"), systemImage: "briefcase") }
                    } label: {
                        Image(systemName: "plus")
                            .font(.system(size: 16, weight: .semibold))
                            .foregroundStyle(.white)
                            .frame(width: 38, height: 38)
                            .contentShape(Circle())
                            .glassCircle(tint: model.accent)
                    }
                    .accessibilityLabel(L10n.t("Нов запис"))
                }
                .padding(.trailing, 20)
                .padding(.bottom, 8)
            }

            ZStack(alignment: .top) {
                HStack(spacing: 0) {
                    ForEach(left) { tabButton($0) }
                    Color.clear.frame(width: homeSize + 10, height: 1)
                    ForEach(right) { tabButton($0) }
                }
                .padding(.horizontal, 6)
                .padding(.vertical, 4)
                .glassCapsule()

                homeButton
                    .offset(y: -18)
            }
            .padding(.horizontal, 16)
            .padding(.bottom, 2)
        }
    }

    private var homeButton: some View {
        let selected = model.tab == .home
        return Button {
            withAnimation(.snappy) { model.tab = .home }
        } label: {
            VStack(spacing: 0) {
                Image(systemName: AppTab.home.icon)
                    .font(.system(size: 20, weight: .semibold))
                Text(AppTab.home.title)
                    .font(.system(size: 9, weight: .semibold))
                    .lineLimit(1)
                    .minimumScaleFactor(0.7)
            }
            .foregroundStyle(.white)
            .frame(width: homeSize, height: homeSize)
            .contentShape(Circle())
            .glassCircle(tint: model.accent.opacity(selected ? 1 : 0.6))
            .overlay(Circle().stroke(Color.white.opacity(selected ? 0.55 : 0.25), lineWidth: 1))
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
            VStack(spacing: 1) {
                Image(systemName: tab.icon)
                    .font(.system(size: 16, weight: .semibold))
                Text(tab.title)
                    .font(.system(size: 9.5, weight: .semibold))
                    .lineLimit(1)
                    .minimumScaleFactor(0.75)
            }
            .frame(maxWidth: .infinity, minHeight: 36)
            .padding(.vertical, 2)
            .foregroundStyle(selected ? model.accent : Color.primary.opacity(0.7))
            .background {
                if selected {
                    Capsule().fill(model.accent.opacity(0.16))
                }
            }
            .contentShape(Capsule())
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(selected ? .isSelected : [])
    }
}
