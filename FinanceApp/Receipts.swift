import Foundation
import WebKit
import Vision
import PDFKit
import UIKit

/// 🧾 Бележки в телефона (Finance Dev): снимка или PDF към разход.
/// - Пазят се в приложението (Application Support/Receipts) и шифровано в iCloud (виж ICloudBackup).
/// - Разчитането (OCR) е изцяло в телефона: Vision за снимки, PDFKit за PDF. Нищо не излиза навън.
enum Receipts {
    private static var dir: URL {
        let d = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("Receipts", isDirectory: true)
        try? FileManager.default.createDirectory(at: d, withIntermediateDirectories: true)
        return d
    }
    private static func file(_ tx: String, _ kind: String) -> URL { dir.appendingPathComponent("\(tx).\(kind)") }

    static func validId(_ tx: String) -> Bool { tx.range(of: #"^[A-Za-z0-9_-]{1,64}$"#, options: .regularExpression) != nil }

    static func save(_ tx: String, _ data: Data, kind: String) throws {
        for k in ["jpg", "pdf"] { try? FileManager.default.removeItem(at: file(tx, k)) }
        try data.write(to: file(tx, kind), options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])
        ICloudBackup.putReceipt(tx, data, kind: kind)
    }

    /// Тук, а ако я няма (нов телефон) — от iCloud
    static func load(_ tx: String) -> (Data, String)? {
        for k in ["jpg", "pdf"] {
            if let d = try? Data(contentsOf: file(tx, k)) { return (d, k) }
        }
        guard let r = ICloudBackup.getReceipt(tx) else { return nil }
        try? r.0.write(to: file(tx, r.1), options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])
        return r
    }

    static func delete(_ tx: String) {
        for k in ["jpg", "pdf"] { try? FileManager.default.removeItem(at: file(tx, k)) }
        ICloudBackup.deleteReceipt(tx)
    }

    // MARK: PDF → картинка (до 4 страници една под друга)

    static func pdfPages(_ data: Data, width: CGFloat = 1200, maxPages: Int = 4) -> [UIImage] {
        guard let doc = PDFDocument(data: data) else { return [] }
        return (0..<min(doc.pageCount, maxPages)).compactMap { i in
            guard let page = doc.page(at: i) else { return nil }
            let b = page.bounds(for: .mediaBox)
            guard b.width > 0 else { return nil }
            return page.thumbnail(of: CGSize(width: width, height: width * b.height / b.width), for: .mediaBox)
        }
    }

    static func pdfPreview(_ data: Data) -> Data? {
        let pages = pdfPages(data)
        guard !pages.isEmpty else { return nil }
        let w = pages.map(\.size.width).max() ?? 1200, h = pages.reduce(0) { $0 + $1.size.height }
        let fmt = UIGraphicsImageRendererFormat()
        fmt.scale = 1
        let img = UIGraphicsImageRenderer(size: CGSize(width: w, height: h), format: fmt).image { ctx in
            UIColor.white.setFill(); ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
            var y: CGFloat = 0
            for p in pages { p.draw(at: CGPoint(x: 0, y: y)); y += p.size.height }
        }
        return img.jpegData(compressionQuality: 0.75)
    }

    // MARK: Разчитане

    /// Редовете на бележката, отгоре надолу (думите на един ред — отляво надясно)
    static func ocr(_ cg: CGImage) -> [String] {
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.usesLanguageCorrection = false
        req.recognitionLanguages = ["de-DE", "en-US"]
        try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
        let obs: [(CGRect, String)] = (req.results ?? []).compactMap { o in
            guard let t = o.topCandidates(1).first?.string else { return nil }
            return (o.boundingBox, t)
        }
        var rows: [[(CGRect, String)]] = []
        for o in obs.sorted(by: { $0.0.midY > $1.0.midY }) {
            if let ref = rows.last?.first, abs(ref.0.midY - o.0.midY) < max(ref.0.height, o.0.height) * 0.6 {
                rows[rows.count - 1].append(o)
            } else {
                rows.append([o])
            }
        }
        return rows.map { $0.sorted { $0.0.minX < $1.0.minX }.map { $0.1 }.joined(separator: "  ") }
    }

    static func scan(_ data: Data, kind: String) -> [String] {
        if kind == "pdf" {
            // дигитален бон: текстът е вътре; ако е сканиран — разчитаме страниците
            let text = PDFDocument(data: data)?.string ?? ""
            let lines = text.components(separatedBy: .newlines).map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }
            if lines.joined().count >= 20 { return lines }
            return pdfPages(data, width: 1600).compactMap(\.cgImage).flatMap { ocr($0) }
        }
        guard let cg = UIImage(data: data)?.cgImage else { return [] }
        return ocr(cg)
    }
}

/// Мостът от страницата: window.webkit.messageHandlers.receipts.postMessage({action, …}) → Promise
@MainActor
final class ReceiptBridge: NSObject, WKScriptMessageHandlerWithReply {
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage,
                               replyHandler: @escaping (Any?, String?) -> Void) {
        guard message.frameInfo.isMainFrame, let body = message.body as? [String: Any],
              let action = body["action"] as? String else { replyHandler(nil, "bad"); return }
        let tx = (body["tx"] as? String) ?? ""
        let kind = (body["kind"] as? String) == "pdf" ? "pdf" : "jpg"
        let data = (body["data"] as? String).flatMap { Data(base64Encoded: $0) }
        Task.detached(priority: .userInitiated) {
            var result: Any?, fail: String?
            switch action {
            case "save":
                if Receipts.validId(tx), let data, data.count < 12_000_000 {
                    do { try Receipts.save(tx, data, kind: kind); result = ["ok": true] } catch { fail = "save" }
                } else { fail = "bad" }
            case "get":
                if Receipts.validId(tx), let r = Receipts.load(tx) {
                    let img = r.1 == "pdf" ? Receipts.pdfPreview(r.0) : r.0
                    result = ["kind": r.1, "image": img?.base64EncodedString() ?? ""]
                } else { fail = "missing" }
            case "delete":
                if Receipts.validId(tx) { Receipts.delete(tx); result = ["ok": true] } else { fail = "bad" }
            case "scan":
                if let data, data.count < 12_000_000 { result = ["lines": Receipts.scan(data, kind: kind)] } else { fail = "bad" }
            default:
                fail = "bad"
            }
            let r = result, e = fail
            await MainActor.run { replyHandler(r, e) }
        }
    }
}
