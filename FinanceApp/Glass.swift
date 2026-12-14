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

/// Долната лента с разделите и бутонът ＋
struct BottomBar: View {
    @ObservedObject var model: AppModel

    var body: some View {
        HStack(spacing: 10) {
            HStack(spacing: 2) {
                ForEach(model.barTabs) { tab in
                    tabButton(tab)
                }
            }
            .padding(5)
            .glassCapsule()

            if !model.readonly {
            Menu {
                Button { model.quickAdd("expense") } label: { Label(L10n.t("Разход"), systemImage: "minus.circle") }
                Button { model.quickAdd("income") } label: { Label(L10n.t("Приход"), systemImage: "plus.circle") }
                Button { model.quickAdd("transfer") } label: { Label(L10n.t("Трансфер"), systemImage: "arrow.left.arrow.right") }
                Button { model.quickAdd("pocket") } label: { Label(L10n.t("В джоб"), systemImage: "briefcase") }
            } label: {
                Image(systemName: "plus")
                    .font(.system(size: 22, weight: .semibold))
                    .foregroundStyle(.white)
                    .frame(width: 58, height: 58)
                    .contentShape(Circle())
                    .glassCircle(tint: model.accent)
            }
            .accessibilityLabel(L10n.t("Нов запис"))
            }
        }
    }

    private func tabButton(_ tab: AppTab) -> some View {
        let selected = model.tab == tab
        return Button {
            withAnimation(.snappy) { model.tab = tab }
        } label: {
            VStack(spacing: 2) {
                Image(systemName: tab.icon)
                    .font(.system(size: 17, weight: .semibold))
                Text(tab.title)
                    .font(.system(size: 10, weight: .semibold))
                    .lineLimit(1)
                    .minimumScaleFactor(0.8)
            }
            .frame(maxWidth: .infinity)
            .padding(.vertical, 7)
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
