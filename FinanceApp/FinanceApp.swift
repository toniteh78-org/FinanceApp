import SwiftUI
import UserNotifications

let appBackground = Color(red: 10 / 255, green: 14 / 255, blue: 20 / 255)

@main
struct FinanceApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
    @Environment(\.scenePhase) private var phase
    @StateObject private var lock = AppLock()
    @StateObject private var model = AppModel.shared
    @StateObject private var webGuard = WebGuard.shared

    var body: some Scene {
        WindowGroup {
            ZStack(alignment: .bottom) {
                model.background.ignoresSafeArea()
                FinanceWebView()
                    .ignoresSafeArea(edges: .bottom)
                BottomBar(model: model)
                    .padding(.horizontal, 14)
                    .padding(.bottom, 2)
                // Скрива сумите в превключвателя на приложения и при заключване
                if lock.locked || phase != .active {
                    LockView(lock: lock, showButton: lock.locked && phase == .active)
                        .transition(.opacity)
                }
            }
            .preferredColorScheme(model.scheme)
            .tint(model.accent)
            .animation(.easeInOut(duration: 0.25), value: model.background)
            // 🔐 Защита на таблото (не и докато приложението е заключено)
            .sheet(item: Binding(get: { lock.locked ? nil : webGuard.sheet }, set: { webGuard.sheet = $0 })) { s in
                WebGuardSheet(guardian: webGuard, sheet: s)
            }
            .onChange(of: phase) { _, newPhase in lock.handle(newPhase) }
            .task { lock.handle(.active) }
        }
    }
}

/// Показва известията и докато приложението е отворено.
final class AppDelegate: NSObject, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        UNUserNotificationCenter.current().delegate = self
        WidgetSync.shared.start()
        return true
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([.banner, .sound, .list])
    }
}
