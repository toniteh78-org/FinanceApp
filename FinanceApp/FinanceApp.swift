import SwiftUI
import UserNotifications

let appBackground = Color(red: 10 / 255, green: 14 / 255, blue: 20 / 255)

@main
struct FinanceApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
    @Environment(\.scenePhase) private var phase
    @StateObject private var lock = AppLock()
    @StateObject private var model = AppModel.shared

    /// Екранът е скрит: заключено, приложението не е отпред или страницата още се рисува
    private var covered: Bool { lock.locked || lock.mustRelock || phase != .active || !model.pageShown }

    var body: some Scene {
        WindowGroup {
            ZStack(alignment: .bottom) {
                model.background.ignoresSafeArea()
                FinanceWebView()
                    .ignoresSafeArea(edges: .bottom)
                if !model.hideBar {
                    BottomBar(model: model)
                        .transition(.move(edge: .bottom).combined(with: .opacity))
                }
            }
            // Скрива сумите в превключвателя на приложения и при заключване.
            // overlay: картата взема размера на екрана и никога не го променя
            .overlay {
                if covered {
                    LockView(lock: lock, showButton: lock.locked && lock.failed)
                        // покрива веднага, открива с едно плавно избледняване
                        .transition(.asymmetric(insertion: .identity, removal: .opacity))
                }
            }
            .preferredColorScheme(model.scheme)
            .tint(model.accent)
            .animation(.easeInOut(duration: 0.25), value: model.background)
            .animation(.easeOut(duration: 0.25), value: covered)
            .onChange(of: phase) { _, newPhase in
                lock.handle(newPhase)
                if newPhase == .active { model.flushWatch(); WidgetSync.shared.resend() }
            }
            .task { lock.handle(.active) }
            // за всеки случай: картата никога не остава завинаги
            .task {
                try? await Task.sleep(nanoseconds: 10_000_000_000)
                model.pageDidShow()
            }
            // 2.56: джаджа → finansi://add?type=expense&cat=food → бърз запис
            .onOpenURL { url in model.openURL(url) }
        }
    }
}

/// Показва известията и докато приложението е отворено.
final class AppDelegate: NSObject, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    /// Бутони в известията — Отложи 1 / 3 / 7 дни и Изключи; на езика от таблото (вика се пак, когато той се смени)
    static func noticeButtons() {
        let acts = [
            UNNotificationAction(identifier: "snooze1", title: L10n.t("1 ден"), options: []),
            UNNotificationAction(identifier: "snooze3", title: L10n.t("3 дни"), options: []),
            UNNotificationAction(identifier: "snooze7", title: L10n.t("7 дни"), options: []),
            UNNotificationAction(identifier: "off", title: L10n.t("Изключи"), options: [.destructive])
        ]
        UNUserNotificationCenter.current().setNotificationCategories([
            UNNotificationCategory(identifier: "FIN", actions: acts, intentIdentifiers: [], options: []),
            UNNotificationCategory(identifier: "ROAD", actions: [   // 3.14: караш, а паузата още върви
                UNNotificationAction(identifier: "pauseStop", title: L10n.t("Спри паузата"), options: []),
                UNNotificationAction(identifier: "pauseStill", title: L10n.t("Още съм в пауза"), options: [])
            ], intentIdentifiers: [], options: [])
        ])
    }

    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        UNUserNotificationCenter.current().delegate = self
        Self.noticeButtons()
        WidgetSync.shared.start()
        return true
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                didReceive response: UNNotificationResponse,
                                withCompletionHandler completionHandler: @escaping () -> Void) {
        let n = response.notification.request.content
        let go = (n.userInfo["go"] as? String) ?? ""
        let nid = (n.userInfo["nid"] as? String) ?? response.notification.request.identifier
        switch response.actionIdentifier {
        case "snooze1", "snooze3", "snooze7":
            let days = Double(response.actionIdentifier.dropFirst(6)) ?? 1
            let c = UNMutableNotificationContent()
            c.title = n.title; c.body = n.body; c.sound = .default
            c.categoryIdentifier = "FIN"; c.userInfo = n.userInfo
            let t = UNTimeIntervalNotificationTrigger(timeInterval: days * 86400, repeats: false)
            center.add(UNNotificationRequest(identifier: "snz-" + nid + "-" + String(Int(Date().timeIntervalSince1970)), content: c, trigger: t))
        case "pauseStop", "pauseStill":
            let stop = response.actionIdentifier == "pauseStop"
            Task { @MainActor in RoadWatch.shared.answer(stop: stop); completionHandler() }
            return
        case "off":
            Task { @MainActor in AppModel.shared.notificationOff(nid) }
        default:
            Task { @MainActor in AppModel.shared.openFromNotification(go) }
        }
        completionHandler()
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([.banner, .sound, .list])
    }
}
