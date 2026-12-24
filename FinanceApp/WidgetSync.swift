import Foundation
import WidgetKit
import WatchConnectivity

/// Записва обобщението за уиджетите и го праща на Apple Watch.
final class WidgetSync: NSObject, WCSessionDelegate {
    static let shared = WidgetSync()
    private var pending: Data?
    private var lastComplicationPush = Date.distantPast

    func start() {
        guard WCSession.isSupported() else { return }
        WCSession.default.delegate = self
        WCSession.default.activate()
    }

    /// Извиква се от таблото при всяка промяна на числата
    static func update(_ dict: [String: Any]) {
        guard let json = try? JSONSerialization.data(withJSONObject: dict),
              var value = try? JSONDecoder().decode(WidgetData.self, from: json) else { return }
        value.updated = Date()
        WidgetData.save(value)
        WidgetCenter.shared.reloadAllTimelines()
        if let payload = try? JSONEncoder().encode(value) {
            shared.send(payload)
        }
    }

    /// 2.81: цветът на темата тръгва веднага, без да чака сумите
    static func accent(_ rgb: String) {
        guard var value = WidgetData.load(), value.accent != rgb else { return }
        value.accent = rgb
        value.updated = Date()
        WidgetData.save(value)
        WidgetCenter.shared.reloadAllTimelines()
        if let payload = try? JSONEncoder().encode(value) { shared.send(payload) }
        if WCSession.isSupported(), WCSession.default.activationState == .activated, WCSession.default.isReachable {
            WCSession.default.sendMessage(["accent": rgb], replyHandler: nil, errorHandler: { _ in })
        }
    }

    private func send(_ payload: Data) {
        pending = payload
        guard WCSession.isSupported() else { return }
        let session = WCSession.default
        guard session.activationState == .activated, session.isPaired, session.isWatchAppInstalled else { return }
        pending = nil
        // Ако complication е на циферблата, това събужда часовника веднага.
        // Apple дава ~50 такива на ден, затова най-много веднъж на 20 минути (цените идват всяка минута).
        if session.isComplicationEnabled && session.remainingComplicationUserInfoTransfers > 0
            && Date().timeIntervalSince(lastComplicationPush) > 20 * 60 {
            lastComplicationPush = Date()
            session.transferCurrentComplicationUserInfo(["data": payload])
        }
        do { try session.updateApplicationContext(["data": payload]) } catch { session.transferUserInfo(["data": payload]) }
    }

    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        DispatchQueue.main.async {
            if let payload = self.pending ?? (WidgetData.load().flatMap { try? JSONEncoder().encode($0) }) {
                self.send(payload)
            }
        }
    }

    /// 2.56: разход, записан на часовника → таблото
    func session(_ session: WCSession, didReceiveUserInfo userInfo: [String: Any] = [:]) {
        guard let json = userInfo["add"] as? String else { return }
        Task { @MainActor in AppModel.shared.watchAdd(json) }
    }

    /// 2.80: бързият път, когато часовникът е наблизо. Същият запис идва и по опашката —
    /// таблото помни номера му и го взима само веднъж.
    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) {
        guard let json = message["add"] as? String else { return }
        Task { @MainActor in AppModel.shared.watchAdd(json) }
    }

    /// 2.81: часовникът се отвори и иска последните суми
    func session(_ session: WCSession, didReceiveMessage message: [String: Any], replyHandler: @escaping ([String: Any]) -> Void) {
        guard message["want"] != nil, let payload = WidgetData.load().flatMap({ try? JSONEncoder().encode($0) }) else { replyHandler([:]); return }
        replyHandler(["data": payload])
    }

    func sessionDidBecomeInactive(_ session: WCSession) {}

    func sessionDidDeactivate(_ session: WCSession) {
        session.activate()
    }

    func sessionWatchStateDidChange(_ session: WCSession) {
        DispatchQueue.main.async {
            if let payload = WidgetData.load().flatMap({ try? JSONEncoder().encode($0) }) {
                self.send(payload)
            }
        }
    }
}
