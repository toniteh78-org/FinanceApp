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
    }

    // 2.85: връзката е написана наново, само два пътя, както в Trio:
    //   1. телефонът оставя последните суми (applicationContext), а ако часовникът е отворен — праща ги и веднага;
    //   2. часовникът пита при отваряне и получава отговор.
    // Сумите минават като прост речник, не като опакован пакет. Преди тях минава „hi“ — така се вижда докъде стига връзката.
    private static let gotKey = "watchGot", sentKey = "watchSent", whyKey = "watchWhy", codeKey = "watchCode"
    private var defaults: UserDefaults { .standard }
    private static var asks = 0, notes = 0   // колко пъти часовникът е питал и колко бележки е пратил, откакто е пуснато

    private static func plain(_ payload: Data) -> [String: Any]? {
        guard let sums = try? JSONSerialization.jsonObject(with: payload) as? [String: Any] else { return nil }
        return ["sums": sums, "at": Date().timeIntervalSince1970]
    }

    private func send(_ payload: Data) {
        pending = payload
        guard WCSession.isSupported() else { return }
        let session = WCSession.default
        guard session.activationState == .activated else { session.activate(); return }
        guard session.isPaired, let body = Self.plain(payload) else { return }
        pending = nil
        defaults.set(Date().timeIntervalSince1970, forKey: Self.sentKey)
        var code = 0
        do { try session.updateApplicationContext(body) } catch { code = (error as NSError).code }
        defaults.set(code, forKey: Self.codeKey)
        if session.isReachable { say(body) }
        // 2.87, върнато от 2.84: има ли поле „Финанси“ на циферблата, това буди часовника и числата там се сменят.
        // Apple дава ~50 такива на ден, затова най-много веднъж на 20 минути (цените идват всяка минута).
        if session.isComplicationEnabled && session.remainingComplicationUserInfoTransfers > 0
            && Date().timeIntervalSince(lastComplicationPush) > 20 * 60 {
            lastComplicationPush = Date()
            session.transferCurrentComplicationUserInfo(body)
        }
    }
    private func say(_ body: [String: Any]) {
        WCSession.default.sendMessage(body, replyHandler: nil, errorHandler: { UserDefaults.standard.set(($0 as NSError).code, forKey: Self.codeKey) })
    }

    /// Старите пратки от версиите преди 2.85 (бяха се натрупали 67). Записите от часовника вървят в другата посока и не се пипат.
    private func clear(_ session: WCSession) {
        session.outstandingUserInfoTransfers.forEach { $0.cancel() }
        session.outstandingFileTransfers.forEach { $0.cancel() }
    }

    /// „Финанси“ дойде отпред, а часовникът още не е потвърдил последните суми → пак
    func resend() {
        guard let value = WidgetData.load(), let at = value.updated?.timeIntervalSince1970,
              at > defaults.double(forKey: Self.gotKey) + 0.5, let payload = try? JSONEncoder().encode(value) else { return }
        send(payload)
    }

    /// Часовникът казва до кога има данни: ако са стари, получава новите; ако са същите — помним, че са взети
    private func watchHas(_ at: Double) {
        if at > defaults.double(forKey: Self.gotKey) { defaults.set(at, forKey: Self.gotKey) }
        guard let value = WidgetData.load(), let mine = value.updated?.timeIntervalSince1970, mine > at + 0.5,
              let payload = try? JSONEncoder().encode(value) else { return }
        send(payload)
    }

    /// За Настройки › Часовник
    static func status() -> String {
        let d = UserDefaults.standard, s = WCSession.default
        let on = WCSession.isSupported() && s.activationState == .activated
        let v: [String: Any] = ["paired": on && s.isPaired, "app": on && s.isWatchAppInstalled, "near": on && s.isReachable,
                                "sent": d.double(forKey: sentKey), "got": d.double(forKey: gotKey), "why": d.string(forKey: whyKey) ?? "",
                                "tel": "t\(d.integer(forKey: codeKey)) q\(on ? s.outstandingUserInfoTransfers.count : -1) r\(on && s.isReachable ? 1 : 0) m\(asks) u\(notes)",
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
        Self.notes += 1
        if let why = userInfo["why"] as? String { defaults.set(why, forKey: Self.whyKey) }
        if let at = userInfo["have"] as? Double { DispatchQueue.main.async { self.watchHas(at) } }
        guard let json = userInfo["add"] as? String else { return }
        Task { @MainActor in AppModel.shared.watchAdd(json) }
    }

    /// 2.80: бързият път, когато часовникът е наблизо. Същият запис идва и по опашката —
    /// таблото помни номера му и го взима само веднъж.
    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) {
        Self.asks += 1
        if let at = message["have"] as? Double { DispatchQueue.main.async { self.watchHas(at) } }
        if message["hi"] != nil { say(["hi": 2]) }   // въпрос без чакане на отговор → отговорът е отделно съобщение
        guard let json = message["add"] as? String else { return }
        Task { @MainActor in AppModel.shared.watchAdd(json) }
    }

    /// Часовникът пита и чака отговор
    func session(_ session: WCSession, didReceiveMessage message: [String: Any], replyHandler: @escaping ([String: Any]) -> Void) {
        Self.asks += 1
        if let json = message["add"] as? String { Task { @MainActor in AppModel.shared.watchAdd(json) } }
        if message["hi"] != nil { replyHandler(["hi": 1]); return }
        guard message["want"] != nil, let body = WidgetData.load().flatMap({ try? JSONEncoder().encode($0) }).flatMap({ Self.plain($0) }) else { replyHandler(["none": 1]); return }
        replyHandler(body)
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
