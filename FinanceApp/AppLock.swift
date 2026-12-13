import SwiftUI
import LocalAuthentication

/// Face ID / код на телефона при отваряне и след повече от минута във фонов режим.
@MainActor
final class AppLock: ObservableObject {
    @Published var locked = true
    private var backgroundAt: Date?
    private var authenticating = false
    // Питаме сами само при отваряне / връщане от фона; при отказ остава бутонът „Отключи“
    private var autoPrompt = true
    private let relockAfter: TimeInterval = 60

    func handle(_ phase: ScenePhase) {
        switch phase {
        case .background:
            backgroundAt = Date()
            autoPrompt = true
        case .active:
            if let t = backgroundAt, Date().timeIntervalSince(t) > relockAfter { locked = true }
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
        context.evaluatePolicy(.deviceOwnerAuthentication, localizedReason: "Отключи финансите") { ok, _ in
            DispatchQueue.main.async {
                self.authenticating = false
                if ok { withAnimation(.easeOut(duration: 0.2)) { self.locked = false } }
            }
        }
    }
}

struct LockView: View {
    @ObservedObject var lock: AppLock
    var showButton: Bool

    var body: some View {
        ZStack {
            appBackground.ignoresSafeArea()
            VStack(spacing: 18) {
                Text("💸").font(.system(size: 64))
                Text("Финанси").font(.title2.bold()).foregroundStyle(.white)
                if showButton {
                    Button {
                        lock.unlock()
                    } label: {
                        Label("Отключи", systemImage: "faceid")
                            .font(.headline)
                            .padding(.horizontal, 28).padding(.vertical, 12)
                            .background(Color(red: 139 / 255, green: 92 / 255, blue: 246 / 255), in: Capsule())
                            .foregroundStyle(.white)
                    }
                    .padding(.top, 8)
                }
            }
        }
    }
}
