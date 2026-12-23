import SwiftUI
import LocalAuthentication

/// Face ID / код на телефона при отваряне и след повече от минута във фонов режим.
@MainActor
final class AppLock: ObservableObject {
    @Published var locked = true
    /// Face ID отказа → чак тогава се показва бутонът „Отключи“ (докато чете, картата не се променя)
    @Published var failed = false
    private var backgroundAt: Date?
    private var authenticating = false
    // Питаме сами само при отваряне / връщане от фона; при отказ остава бутонът „Отключи“
    private var autoPrompt = true
    private let relockAfter: TimeInterval = 60

    /// 2.79: върнахме се след повече от минута, а още не е заключено → екранът остава покрит (без миг „отворено“)
    var mustRelock: Bool {
        guard let t = backgroundAt else { return false }
        return Date().timeIntervalSince(t) > relockAfter
    }

    func handle(_ phase: ScenePhase) {
        switch phase {
        case .background:
            backgroundAt = Date()
            autoPrompt = true
        case .active:
            if mustRelock { locked = true }
            backgroundAt = nil
            if locked && autoPrompt {
                autoPrompt = false
                unlock()
            }
        default:
            break
        }
    }

    func unlock() {
        guard locked, !authenticating else { return }
        let context = LAContext()
        var error: NSError?
        // Без Face ID и без код на телефона няма с какво да се заключи
        guard context.canEvaluatePolicy(.deviceOwnerAuthentication, error: &error) else {
            locked = false
            return
        }
        authenticating = true
        failed = false
        context.evaluatePolicy(.deviceOwnerAuthentication, localizedReason: L10n.t("Отключи финансите")) { ok, _ in
            DispatchQueue.main.async {
                self.authenticating = false
                if ok { self.locked = false } else { self.failed = true }
            }
        }
    }
}

struct LockView: View {
    @ObservedObject var lock: AppLock
    @ObservedObject private var model = AppModel.shared
    var showButton: Bool

    var body: some View {
        ZStack {
            // 2.79: петната са overlay → само украса; широки са 420 pt и иначе разтягат целия екран на по-тесен iPhone
            model.background
                .overlay { Circle().fill(model.accent.opacity(0.55)).frame(width: 420).blur(radius: 90).offset(x: -120, y: -260) }
                .overlay { Circle().fill(Color.green.opacity(0.25)).frame(width: 360).blur(radius: 90).offset(x: 140, y: 260) }
                .ignoresSafeArea()

            VStack(spacing: 16) {
                Image(systemName: "creditcard.fill").font(.system(size: 54, weight: .bold)).foregroundStyle(model.accent)
                Text(L10n.t("Финанси")).font(.title2.bold())
                if showButton {
                    Button {
                        lock.unlock()
                    } label: {
                        Label(L10n.t("Отключи"), systemImage: "faceid")
                            .font(.headline)
                            .foregroundStyle(.white)
                            .padding(.horizontal, 28).padding(.vertical, 14)
                            .glassCircleCapsule(tint: model.accent)
                    }
                    .buttonStyle(.plain)
                    .padding(.top, 6)
                }
            }
            .padding(.horizontal, 44).padding(.vertical, 36)
            .glassCard()
        }
    }
}

private extension View {
    @ViewBuilder
    func glassCircleCapsule(tint: Color) -> some View {
        #if compiler(>=6.2)
        if #available(iOS 26.0, *) {
            self.glassEffect(.regular.tint(tint).interactive(), in: Capsule())
        } else {
            self.background(tint, in: Capsule())
        }
        #else
        self.background(tint, in: Capsule())
        #endif
    }
}
