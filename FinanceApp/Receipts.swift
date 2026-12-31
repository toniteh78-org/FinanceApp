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

    /// 3.07: една страница (на PDF) или снимката, смалена до width; count = колко страници има
    static func page(_ data: Data, kind: String, n: Int, width: CGFloat) -> (jpg: Data, count: Int)? {
        if kind == "pdf" {
            guard let doc = PDFDocument(data: data), n >= 0, n < doc.pageCount, let p = doc.page(at: n) else { return nil }
            let b = p.bounds(for: .mediaBox)
            guard b.width > 0, let jpg = p.thumbnail(of: CGSize(width: width, height: width * b.height / b.width), for: .mediaBox)
                .jpegData(compressionQuality: 0.8) else { return nil }
            return (jpg, doc.pageCount)
        }
        guard n == 0, let img = UIImage(data: data), img.size.width > 0 else { return nil }
        if img.size.width <= width { return (data, 1) }
        let size = CGSize(width: width, height: width * img.size.height / img.size.width)
        let fmt = UIGraphicsImageRendererFormat()
        fmt.scale = 1
        let small = UIGraphicsImageRenderer(size: size, format: fmt).image { _ in img.draw(in: CGRect(origin: .zero, size: size)) }
        guard let jpg = small.jpegData(compressionQuality: 0.8) else { return nil }
        return (jpg, 1)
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

    // MARK: 2.98: отчет с фактури и копие с всичко

    /// Страниците на отчета + всяка фактура цяла (всички страници на PDF), с надпис отгоре
    static func report(_ first: Data, files: [(id: String, cap: String, title: String)]) -> Data {
        let page = CGRect(x: 0, y: 0, width: 595.2, height: 841.8)
        let out = NSMutableData()
        UIGraphicsBeginPDFContextToData(out, page, nil)
        func draw(_ p: PDFPage, in box: CGRect) {
            guard let ctx = UIGraphicsGetCurrentContext(), let ref = p.pageRef else { return }
            ctx.saveGState()
            ctx.translateBy(x: 0, y: page.height)
            ctx.scaleBy(x: 1, y: -1)
            let r = CGRect(x: box.minX, y: page.height - box.maxY, width: box.width, height: box.height)
            // getDrawingTransform не увеличава по-малки страници; за A4 стига
            ctx.concatenate(ref.getDrawingTransform(.mediaBox, rect: r, rotate: 0, preserveAspectRatio: true))
            ctx.drawPDFPage(ref)
            ctx.restoreGState()
        }
        func caption(_ cap: String, _ title: String) {
            (cap as NSString).draw(in: CGRect(x: 28, y: 22, width: page.width - 56, height: 14),
                                   withAttributes: [.font: UIFont.systemFont(ofSize: 9), .foregroundColor: UIColor.darkGray])
            (title as NSString).draw(in: CGRect(x: 28, y: 35, width: page.width - 56, height: 18),
                                     withAttributes: [.font: UIFont.boldSystemFont(ofSize: 12), .foregroundColor: UIColor.black])
        }
        if let doc = PDFDocument(data: first) {
            for i in 0..<doc.pageCount { if let p = doc.page(at: i) { UIGraphicsBeginPDFPage(); draw(p, in: page) } }
        }
        let box = CGRect(x: 28, y: 60, width: page.width - 56, height: page.height - 88)
        for f in files {
            autoreleasepool {
                guard let (data, kind) = load(f.id) else {
                    UIGraphicsBeginPDFPage(); caption(f.cap, f.title + " · —"); return
                }
                if kind == "pdf", let doc = PDFDocument(data: data) {
                    for i in 0..<doc.pageCount {
                        guard let p = doc.page(at: i) else { continue }
                        UIGraphicsBeginPDFPage()
                        caption(f.cap + (doc.pageCount > 1 ? " · \(i + 1)/\(doc.pageCount)" : ""), f.title)
                        draw(p, in: box)
                    }
                } else if let img = UIImage(data: data), img.size.width > 0, img.size.height > 0 {
                    UIGraphicsBeginPDFPage()
                    caption(f.cap, f.title)
                    let k = min(box.width / img.size.width, box.height / img.size.height)
                    let w = img.size.width * k, h = img.size.height * k
                    img.draw(in: CGRect(x: box.midX - w / 2, y: box.minY, width: w, height: h))
                }
            }
        }
        UIGraphicsEndPDFContext()
        return out as Data
    }

    /// Колко фактури има и колко тежат
    static func stat(_ ids: [String]) -> (Int, Int) {
        var n = 0, bytes = 0
        for id in ids where validId(id) { if let r = load(id) { n += 1; bytes += r.0.count } }
        return (n, bytes)
    }

    /// {"state":{…},"receipts":{"id":{"k":"jpg","d":"base64"}}}; пише се на части, за да не пълни паметта
    static func backupFile(name: String, json: String, ids: [String]) -> URL? {
        let safe = name.filter { $0.isLetter || $0.isNumber || $0 == "." || $0 == "-" || $0 == "_" }
        let url = FileManager.default.temporaryDirectory.appendingPathComponent(safe.isEmpty ? "finance.json" : safe)
        guard FileManager.default.createFile(atPath: url.path, contents: nil),
              let h = try? FileHandle(forWritingTo: url) else { return nil }
        defer { try? h.close() }
        do {
            try h.write(contentsOf: Data("{\"state\":".utf8))
            try h.write(contentsOf: Data(json.utf8))
            try h.write(contentsOf: Data(",\"receipts\":{".utf8))
            var comma = ""
            for id in ids where validId(id) {
                try autoreleasepool {
                    guard let r = load(id) else { return }
                    try h.write(contentsOf: Data("\(comma)\"\(id)\":{\"k\":\"\(r.1)\",\"d\":\"".utf8))
                    try h.write(contentsOf: r.0.base64EncodedData())
                    try h.write(contentsOf: Data("\"}".utf8))
                    comma = ","
                }
            }
            try h.write(contentsOf: Data("}}".utf8))
        } catch { return nil }
        return url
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
        let ids = (body["ids"] as? [String]) ?? []
        let num = (body["n"] as? Int) ?? 0, width = min(1600, max(60, (body["w"] as? Double) ?? 1200))   // 3.07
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
            case "page":   // 3.07: страница по страница
                if Receipts.validId(tx), let r = Receipts.load(tx),
                   let p = Receipts.page(r.0, kind: r.1, n: num, width: CGFloat(width)) {
                    result = ["kind": r.1, "count": p.count, "image": p.jpg.base64EncodedString()]
                } else { fail = "missing" }
            case "stat":   // 2.98
                let r = Receipts.stat(ids)
                result = ["n": r.0, "bytes": r.1]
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
