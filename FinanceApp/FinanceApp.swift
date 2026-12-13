import SwiftUI
import UserNotifications

let appBackground = Color(red: 10 / 255, green: 14 / 255, blue: 20 / 255)

@main
struct FinanceApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
    @Environment(\.scenePhase) private var phase
    @StateObject private var lock = AppLock()

    var body: some Scene {
        WindowGroup {
            ZStack {
                appBackground.ignoresSafeArea()
                FinanceWebView()
                    .ignoresSafeArea(edges: .bottom)
                // Скрива сумите в превключвателя на приложения и при заключване
                if lock.locked || phase != .active {
                    LockView(lock: lock, showButton: lock.locked && phase == .active)
                        .transition(.opacity)
                }
            }
            .preferredColorScheme(.dark)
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
