import SwiftUI

/// 🔐 Родните екрани за защитата на таблото: статус, регистрация, одобрение на ново табло и устройства.
/// Всичко е в приложението, не в таблото — така подменено табло не може да подпише само себе си.
@MainActor
final class WebGuard: ObservableObject {
    static let shared = WebGuard()

    struct PendingReview: Identifiable {
        let id: String           // sha256
        let version: String
        let build: String
        let size: Int
        let sizeDelta: Int
        let news: [String]
        let newHosts: [String]
    }

    enum Sheet: Identifiable {
        case security, review(PendingReview)
        var id: String { if case .review(let p) = self { return "r" + p.id }; return "s" }
    }

    @Published var sheet: Sheet?
    @Published var state: WebTrust.State?
    @Published var busy = false
    @Published var message = ""
    @Published var myKey: String? = WebTrust.devicePublicKey(create: false)

    private let dismissedKey = "webDismissedPending"

    var deviceTrusted: Bool {
        guard let s = state, let k = myKey else { return false }
        return s.keys.contains { $0.key == k } && WebTrust.trusted(in: s).contains(k)
    }

    func load() async {
        state = await WebTrust.state()
        if let s = state { WebTrust.pinIfFirst(s) }
        myKey = WebTrust.devicePublicKey(create: false)
    }

    func openSecurity() {
        message = ""
        sheet = .security
        Task { await load() }
    }

    /// След всяко отваряне: ако това устройство е доверено и има чакащо табло — пита веднъж
    func autoCheck() async {
        await load()
        guard deviceTrusted, let p = state?.pending,
              UserDefaults.standard.string(forKey: dismissedKey) != p.sha256, sheet == nil else { return }
        await review()
    }

    /// Сваля чакащото табло, смята сам отпечатъка и разликите
    func review() async {
        guard let p = state?.pending else { return }
        busy = true
        defer { busy = false }
        guard let data = await WebTrust.get("/api/web/pending.html") else { message = L10n.t("Umbrel не отговаря"); return }
        let sha = WebTrust.sha256Hex(data)
        guard sha == p.sha256 else { message = L10n.t("Чакащото табло се смени. Опитай пак."); return }
        let current = await WebTrust.get("/") ?? (WebSource.bundleDir.flatMap { try? Data(contentsOf: $0.appendingPathComponent("index.html")) } ?? Data())
        let fresh = WebTrust.hosts(in: data).subtracting(WebTrust.hosts(in: current)).subtracting(WebSource.serverHosts)
        sheet = .review(PendingReview(id: sha, version: p.version, build: p.build, size: data.count,
                                      sizeDelta: data.count - current.count, news: WebTrust.news(in: data),
                                      newHosts: fresh.sorted()))
    }

    func later(_ p: PendingReview) {
        UserDefaults.standard.set(p.id, forKey: dismissedKey)
        sheet = nil
    }

    func approve(_ p: PendingReview) async {
        busy = true
        defer { busy = false }
        do {
            let sig = try await WebTrust.sign(WebTrust.webPrefix + p.id, reason: L10n.t("Одобри табло") + " " + (p.version.isEmpty ? p.build : p.version))
            let (ok, err) = await WebTrust.post("/api/web/approve", ["sha256": p.id, "sig": sig])
            guard ok else { message = err; return }
            sheet = nil
            if await WebSource.refresh(force: true) { AppModel.shared.reloadPage?() }
        } catch {
            message = L10n.t("Не е одобрено")
        }
    }

    func register(code: String) async {
        busy = true
        defer { busy = false }
        guard let key = WebTrust.devicePublicKey(create: true) else { message = L10n.t("Това устройство не може да пази ключ (няма Secure Enclave)"); return }
        let (ok, err) = await WebTrust.post("/api/web/register", ["code": code, "key": key, "name": UIDevice.current.name])
        guard ok else { message = err; return }
        WebTrust.pinned = WebTrust.pinned + [key]
        myKey = key
        message = L10n.t("✅ Този iPhone вече одобрява таблото")
        await load()
    }

    func requestTrust() async {
        busy = true
        defer { busy = false }
        guard let key = WebTrust.devicePublicKey(create: true) else { message = L10n.t("Това устройство не може да пази ключ (няма Secure Enclave)"); return }
        let (ok, err) = await WebTrust.post("/api/web/key-request", ["key": key, "name": UIDevice.current.name])
        myKey = key
        message = ok ? L10n.t("Заявката е пратена. Одобри я от доверено устройство.") + "\n" + WebTrust.fp(key) : err
        await load()
    }

    func approveDevice(_ r: WebTrust.State.Request) async {
        guard let raw = Data(base64Encoded: r.key) else { return }
        busy = true
        defer { busy = false }
        do {
            let sig = try await WebTrust.sign(WebTrust.keyPrefix + WebTrust.sha256Hex(raw), reason: L10n.t("Довери се на") + " " + r.name)
            let (ok, err) = await WebTrust.post("/api/web/key-approve", ["key": r.key, "sig": sig])
            message = ok ? "✅ " + r.name : err
            await load()
        } catch {
            message = L10n.t("Не е одобрено")
        }
    }

    func acceptNewKeys() {
        guard let s = state else { return }
        WebTrust.acceptKeys(s)
        objectWillChange.send()
    }
}

struct WebGuardSheet: View {
    @ObservedObject var guardian: WebGuard
    let sheet: WebGuard.Sheet

    var body: some View {
        NavigationStack {
            Group {
                switch sheet {
                case .security: SecurityForm(g: guardian)
                case .review(let p): ReviewForm(g: guardian, p: p)
                }
            }
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button(L10n.t("Затвори")) { guardian.sheet = nil }
                }
            }
        }
    }
}

private struct SecurityForm: View {
    @ObservedObject var g: WebGuard
    @State private var code = ""

    var body: some View {
        Form {
            Section {
                if let s = g.state {
                    if let a = s.approved {
                        Label(L10n.t("Таблото е подписано") + " · " + (a.version.isEmpty ? a.build : a.version), systemImage: "checkmark.seal.fill")
                            .foregroundStyle(.green)
                        if let n = a.keyName { Text(L10n.t("Одобрено от") + " " + n).font(.footnote).foregroundStyle(.secondary) }
                    } else {
                        Label(L10n.t("На Umbrel още няма одобрено табло — ползва се вграденото"), systemImage: "exclamationmark.shield")
                            .foregroundStyle(.orange)
                    }
                    if WebTrust.mismatch(s) {
                        Text(L10n.t("⚠️ Ключовете на Umbrel са сменени. Ако ти си ги нулирал през SSH, приеми ги. Ако не — не приемай и провери Umbrel."))
                            .foregroundStyle(.red)
                        Button(L10n.t("Приеми новите ключове"), role: .destructive) { g.acceptNewKeys() }
                    }
                } else if g.busy {
                    ProgressView()
                } else {
                    Text(L10n.t("Umbrel не отговаря")).foregroundStyle(.secondary)
                }
            } header: { Text(L10n.t("Статус")) }

            if let s = g.state {
                Section {
                    if g.deviceTrusted {
                        Label(L10n.t("Това устройство одобрява таблото"), systemImage: "faceid")
                        if let k = g.myKey, let fp = s.keys.first(where: { $0.key == k })?.fp {
                            Text(fp).font(.footnote.monospaced()).foregroundStyle(.secondary)
                        }
                    } else if s.setupOpen {
                        Text(L10n.t("Въведи кода, който показа install.sh на Umbrel."))
                            .font(.footnote).foregroundStyle(.secondary)
                        TextField("XXXX-XXXX", text: $code)
                            .textInputAutocapitalization(.characters)
                            .autocorrectionDisabled()
                            .font(.body.monospaced())
                        Button(L10n.t("Регистрирай този iPhone")) { Task { await g.register(code: code) } }
                            .disabled(code.filter { $0.isLetter || $0.isNumber }.count < 8 || g.busy)
                    } else {
                        Text(L10n.t("Само доверено устройство може да одобрява ново табло. Поискай достъп и го одобри от доверено."))
                            .font(.footnote).foregroundStyle(.secondary)
                        Button(L10n.t("Поискай достъп за това устройство")) { Task { await g.requestTrust() } }
                            .disabled(g.busy)
                    }
                } header: { Text(L10n.t("Това устройство")) }

                if g.deviceTrusted, let p = s.pending {
                    Section {
                        Button(L10n.t("Прегледай и одобри") + " " + (p.version.isEmpty ? p.build : p.version)) { Task { await g.review() } }
                            .disabled(g.busy)
                    } header: { Text(L10n.t("Ново табло чака")) }
                }

                if g.deviceTrusted, !s.requests.isEmpty {
                    Section {
                        ForEach(s.requests) { r in
                            HStack {
                                VStack(alignment: .leading) {
                                    Text(r.name)
                                    Text(r.fp).font(.footnote.monospaced()).foregroundStyle(.secondary)
                                }
                                Spacer()
                                Button(L10n.t("Одобри")) { Task { await g.approveDevice(r) } }.disabled(g.busy)
                            }
                        }
                    } header: { Text(L10n.t("Устройства искат достъп")) } footer: {
                        Text(L10n.t("Одобри само ако отпечатъкът е същият като на другото устройство."))
                    }
                }

                Section {
                    ForEach(s.keys) { k in
                        VStack(alignment: .leading) {
                            Text(k.name)
                            Text(k.fp).font(.footnote.monospaced()).foregroundStyle(.secondary)
                        }
                    }
                } header: { Text(L10n.t("Доверени устройства")) } footer: {
                    Text(L10n.t("Загубен телефон: на Umbrel пусни sudo docker exec finance python /app/server.py web-reset и регистрирай новия с кода."))
                }
            }

            if !g.message.isEmpty {
                Section { Text(g.message) }
            }
        }
        .navigationTitle(L10n.t("🔐 Защита на таблото"))
        .navigationBarTitleDisplayMode(.inline)
    }
}

private struct ReviewForm: View {
    @ObservedObject var g: WebGuard
    let p: WebGuard.PendingReview

    var body: some View {
        Form {
            Section {
                LabeledContent(L10n.t("Версия"), value: p.version.isEmpty ? "—" : p.version)
                LabeledContent(L10n.t("Маркер"), value: p.build)
                LabeledContent(L10n.t("Размер"), value: "\(p.size / 1024) KB (\(p.sizeDelta >= 0 ? "+" : "")\(p.sizeDelta / 1024) KB)")
            } header: { Text(L10n.t("Ново табло от GitHub")) }

            if !p.newHosts.isEmpty {
                Section {
                    ForEach(p.newHosts, id: \.self) { Text($0).font(.body.monospaced()).foregroundStyle(.red) }
                } header: { Label(L10n.t("Нови адреси в кода"), systemImage: "exclamationmark.triangle.fill").foregroundStyle(.red) } footer: {
                    Text(L10n.t("Новата версия споменава адреси, които досега ги нямаше. Ако не знаеш защо — не одобрявай и питай."))
                }
            }

            if !p.news.isEmpty {
                Section {
                    ForEach(p.news, id: \.self) { Text($0) }
                } header: { Text(L10n.t("Какво е новото")) }
            }

            Section {
                Button {
                    Task { await g.approve(p) }
                } label: {
                    Label(L10n.t("Одобри с Face ID"), systemImage: "faceid")
                }
                .disabled(g.busy)
                Button(L10n.t("Не сега"), role: .cancel) { g.later(p) }
            } footer: {
                Text(L10n.t("Само след одобрение таблото стига до телефоните на семейството."))
            }

            if !g.message.isEmpty {
                Section { Text(g.message).foregroundStyle(.red) }
            }
        }
        .navigationTitle(L10n.t("Одобри табло"))
        .navigationBarTitleDisplayMode(.inline)
    }
}
