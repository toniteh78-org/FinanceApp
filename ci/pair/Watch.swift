import SwiftUI
import WatchConnectivity
final class S: NSObject, WCSessionDelegate {
    static let shared = S()
    var id: String { Bundle.main.bundleIdentifier! }
    func start() {
        WCSession.default.delegate = self; WCSession.default.activate()
        Timer.scheduledTimer(withTimeInterval: 10, repeats: true) { _ in self.ask() }
    }
    func ask() {
        let s = WCSession.default
        NSLog("LINK watch %@ reach=%d comp=%d ctx=%d", id, s.isReachable ? 1 : 0, s.isCompanionAppInstalled ? 1 : 0, (s.receivedApplicationContext["n"] as? Int) ?? -1)
        s.sendMessage(["want": 1], replyHandler: { NSLog("LINK watch %@ REPLY %d", self.id, ($0["n"] as? Int) ?? -1) }, errorHandler: { NSLog("LINK watch %@ ask error %d", self.id, ($0 as NSError).code) })
    }
    func session(_ s: WCSession, activationDidCompleteWith a: WCSessionActivationState, error: Error?) { s.transferUserInfo(["hi": 1]) }
    func session(_ s: WCSession, didReceiveApplicationContext c: [String: Any]) { NSLog("LINK watch %@ CONTEXT %d", id, (c["n"] as? Int) ?? -1) }
}
@main struct W: App { init() { S.shared.start() }; var body: some Scene { WindowGroup { Text("W") } } }
