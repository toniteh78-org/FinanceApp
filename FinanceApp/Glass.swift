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

/// Долната лента: на цялата ширина долу (като при телефона), с малък бутон ＋ над нея
struct BottomBar: View {
    @ObservedObject var model: AppModel

    var body: some View {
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
                            .font(.system(size: 18, weight: .semibold))
                            .foregroundStyle(.white)
                            .frame(width: 44, height: 44)
                            .contentShape(Circle())
                            .glassCircle(tint: model.accent)
                    }
                    .accessibilityLabel(L10n.t("Нов запис"))
                }
                .padding(.trailing, 16)
                .padding(.bottom, 8)
            }

            HStack(spacing: 0) {
                ForEach(model.barTabs) { tab in
                    tabButton(tab)
                }
            }
            .padding(.horizontal, 6)
            .padding(.top, 6)
            .padding(.bottom, 4)
            .background(alignment: .bottom) {
                Rectangle()
                    .fill(.ultraThinMaterial)
                    .overlay(alignment: .top) {
                        Rectangle().fill(Color.white.opacity(0.10)).frame(height: 0.5)
                    }
                    .ignoresSafeArea(edges: .bottom)
            }
        }
    }

    private func tabButton(_ tab: AppTab) -> some View {
        let selected = model.tab == tab
        let isHome = tab.id == "home"
        return Button {
            // и ако е отворено ☰: тапването затваря менюто и води към избрания раздел (таблото го прави)
            withAnimation(.snappy) { model.tab = tab }
        } label: {
            VStack(spacing: 2) {
                Image(systemName: tab.icon)
                    .font(.system(size: isHome ? 23 : 17, weight: .semibold))
                Text(tab.title)
                    .font(.system(size: isHome ? 11 : 10, weight: .semibold))
                    .lineLimit(1)
                    .minimumScaleFactor(0.8)
            }
            .frame(maxWidth: .infinity, minHeight: isHome ? 48 : 40)
            .frame(minWidth: isHome ? 92 : 0)
            .padding(.vertical, isHome ? 4 : 3)
            .foregroundStyle(selected ? model.accent : Color.primary.opacity(0.65))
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
