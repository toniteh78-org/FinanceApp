import SwiftUI
import WatchConnectivity
final class D: NSObject, UIApplicationDelegate, WCSessionDelegate {
    var n = 0
    func application(_ a: UIApplication, didFinishLaunchingWithOptions o: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        WCSession.default.delegate = self; WCSession.default.activate()
        Timer.scheduledTimer(withTimeInterval: 10, repeats: true) { _ in self.push() }
        return true
    }
    func push() {
        let s = WCSession.default; n += 1; var e = 0
        do { try s.updateApplicationContext(["n": n]) } catch { e = (error as NSError).code }
        NSLog("LINK phone %@ paired=%d inst=%d reach=%d err=%d", Bundle.main.bundleIdentifier!, s.isPaired ? 1 : 0, s.isWatchAppInstalled ? 1 : 0, s.isReachable ? 1 : 0, e)
    }
    func session(_ s: WCSession, activationDidCompleteWith a: WCSessionActivationState, error: Error?) { DispatchQueue.main.async { self.push() } }
    func sessionDidBecomeInactive(_ s: WCSession) {}
    func sessionDidDeactivate(_ s: WCSession) { s.activate() }
    func session(_ s: WCSession, didReceiveMessage m: [String: Any], replyHandler: @escaping ([String: Any]) -> Void) {
        NSLog("LINK phone %@ asked", Bundle.main.bundleIdentifier!); replyHandler(["n": 1000]) }
    func session(_ s: WCSession, didReceiveUserInfo u: [String: Any] = [:]) { NSLog("LINK phone %@ gotinfo", Bundle.main.bundleIdentifier!) }
}
@main struct P: App { @UIApplicationDelegateAdaptor private var d: D; var body: some Scene { WindowGroup { Text("P") } } }
