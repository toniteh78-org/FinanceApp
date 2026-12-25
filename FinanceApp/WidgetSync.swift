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

    // 2.82: сумите стигат сигурно до часовника.
    // Дотук телефонът се отказваше мълчаливо, ако iOS твърдеше, че на часовника няма „Финанси“, и пропускаше грешките.
    // Сега праща винаги, помни до кога е взел часовникът и повтаря, докато не потвърди.
    private static let gotKey = "watchGot", errKey = "watchErr", sentKey = "watchSent", whyKey = "watchWhy", codeKey = "watchCode"
    private var defaults: UserDefaults { .standard }

    private func send(_ payload: Data, queue: Bool = false) {
        pending = payload
        guard WCSession.isSupported() else { return }
        let session = WCSession.default
        guard session.activationState == .activated else { session.activate(); return }
        guard session.isPaired else { defaults.set("paired", forKey: Self.errKey); return }
        pending = nil
        defaults.set(Date().timeIntervalSince1970, forKey: Self.sentKey)
        clear(session)   // чака само най-новото
        // Ако complication е на циферблата, това събужда часовника веднага.
        // Apple дава ~50 такива на ден, затова най-много веднъж на 20 минути (цените идват всяка минута).
        if session.isComplicationEnabled && session.remainingComplicationUserInfoTransfers > 0
            && Date().timeIntervalSince(lastComplicationPush) > 20 * 60 {
            lastComplicationPush = Date()
            session.transferCurrentComplicationUserInfo(["data": payload])
        }
        var failed = false, code = 0
        do {
            try session.updateApplicationContext(["data": payload, "at": Date().timeIntervalSince1970])   // „at“: еднакво съдържание iOS не праща втори път
            defaults.set(session.isWatchAppInstalled ? "" : "app", forKey: Self.errKey)
        } catch {
            failed = true; code = (error as NSError).code
            defaults.set(session.isWatchAppInstalled ? "send" : "app", forKey: Self.errKey)
        }
        defaults.set(code, forKey: Self.codeKey)
        if session.isReachable { session.sendMessage(["data": payload], replyHandler: nil, errorHandler: { UserDefaults.standard.set(($0 as NSError).code, forKey: Self.codeKey) }) }
        // вторият път — опашката, по която идват и записите; в нея стои само най-новото
        if failed || queue || !session.isWatchAppInstalled {
            session.transferUserInfo(["data": payload])
        }
    }

    /// 2.84: дотук при всяко пращане към циферблата се добавяше нова пратка, а старите не се махаха (Trio ги маха),
    /// плюс потвържденията от 2.69–2.79. Натрупаха се десетки и остават в iOS дори след смяна на версията.
    /// Всички са остарели: сумите са в най-новата. Записите от часовника вървят в другата посока и не се пипат.
    private func clear(_ session: WCSession) {
        session.outstandingUserInfoTransfers.forEach { $0.cancel() }
        session.outstandingFileTransfers.forEach { $0.cancel() }
    }

    /// „Финанси“ дойде отпред, а часовникът още не е потвърдил последните суми → пак, и по двата пътя
    func resend() {
        guard let value = WidgetData.load(), let at = value.updated?.timeIntervalSince1970,
              at > defaults.double(forKey: Self.gotKey) + 0.5, let payload = try? JSONEncoder().encode(value) else { return }
        send(payload, queue: true)
    }

    /// Часовникът казва до кога има данни: ако са стари, получава новите; ако са същите — помним, че са взети
    private func watchHas(_ at: Double) {
        if at > defaults.double(forKey: Self.gotKey) { defaults.set(at, forKey: Self.gotKey) }
        guard let value = WidgetData.load(), let mine = value.updated?.timeIntervalSince1970, mine > at + 0.5,
              let payload = try? JSONEncoder().encode(value) else { return }
        send(payload, queue: true)
    }

    /// За Настройки › Часовник
    static func status() -> String {
        let d = UserDefaults.standard, s = WCSession.default
        let on = WCSession.isSupported() && s.activationState == .activated
        let v: [String: Any] = ["paired": on && s.isPaired, "app": on && s.isWatchAppInstalled, "near": on && s.isReachable,
                                "sent": d.double(forKey: sentKey), "got": d.double(forKey: gotKey), "err": d.string(forKey: errKey) ?? "", "why": d.string(forKey: whyKey) ?? "",
                                "tel": "t\(d.integer(forKey: codeKey)) q\(on ? s.outstandingUserInfoTransfers.count : -1) r\(on && s.isReachable ? 1 : 0)",
                                "now": WidgetData.load()?.updated?.timeIntervalSince1970 ?? 0]
        return (try? JSONSerialization.data(withJSONObject: v)).flatMap { String(data: $0, encoding: .utf8) } ?? "{}"
    }

    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        DispatchQueue.main.async {
            if activationState == .activated { self.clear(session) }
            if let payload = self.pending ?? (WidgetData.load().flatMap { try? JSONEncoder().encode($0) }) {
                self.send(payload)
            }
            self.resend()
        }
    }

    /// 2.56: разход, записан на часовника → таблото
    func session(_ session: WCSession, didReceiveUserInfo userInfo: [String: Any] = [:]) {
        if let why = userInfo["why"] as? String { defaults.set(why, forKey: Self.whyKey) }
        if let at = userInfo["have"] as? Double { DispatchQueue.main.async { self.watchHas(at) } }
        guard let json = userInfo["add"] as? String else { return }
        Task { @MainActor in AppModel.shared.watchAdd(json) }
    }

    /// 2.80: бързият път, когато часовникът е наблизо. Същият запис идва и по опашката —
    /// таблото помни номера му и го взима само веднъж.
    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) {
        if let at = message["have"] as? Double { DispatchQueue.main.async { self.watchHas(at) } }
        guard let json = message["add"] as? String else { return }
        Task { @MainActor in AppModel.shared.watchAdd(json) }
    }

    /// 2.81: часовникът се отвори и иска последните суми
    func session(_ session: WCSession, didReceiveMessage message: [String: Any], replyHandler: @escaping ([String: Any]) -> Void) {
        if let json = message["add"] as? String { Task { @MainActor in AppModel.shared.watchAdd(json) } }
        guard message["want"] != nil, let payload = WidgetData.load().flatMap({ try? JSONEncoder().encode($0) }) else { replyHandler([:]); return }
        replyHandler(["data": payload])
        DispatchQueue.main.async { self.send(payload) }
    }

    /// опашката не е минала → помни защо
    func session(_ session: WCSession, didFinish userInfoTransfer: WCSessionUserInfoTransfer, error: Error?) {
        if let error { defaults.set((error as NSError).code, forKey: Self.codeKey) }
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
