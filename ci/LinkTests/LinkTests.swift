import XCTest
@testable import FinanceApp

/// 3.18: истинските линкове на Google, през истинския код на телефона, в симулатор. Не участва в билда за TestFlight.
@MainActor
final class LinkTests: XCTestCase {
    let maps = ["https://maps.app.goo.gl/aNVxDwb7vr1imC9z8?g_st=ic", "https://maps.app.goo.gl/LrGKRtmVj2qzSQ8E9?g_st=ic"]

    func testADump() async throws {
        var r = URLRequest(url: URL(string: maps[0])!)
        for ua in ["Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15", "curl/8.4.0"] {
            r.setValue(ua, forHTTPHeaderField: "User-Agent")
            let (d, resp) = try await URLSession(configuration: .ephemeral).data(for: r)
            let t = String(data: d, encoding: .utf8) ?? ""
            print("LINK raw \(ua.prefix(8)) \((resp as? HTTPURLResponse)?.statusCode ?? 0) \(resp.url?.absoluteString.prefix(200) ?? "") len \(d.count) ftid \(t.contains("ftid")) :: \(t.prefix(1500).replacingOccurrences(of: "\n", with: " "))")
            if let g = t.range(of: "ftid") { print("LINK near \(t[t.index(g.lowerBound, offsetBy: -300, limitedBy: t.startIndex)!..<g.upperBound])") }
        }
        for (n, u) in [("A", "https://www.google.com/maps?q=OMV&kgmid=/g/1hhhsgbh8"), ("B", "https://www.google.com/maps/search/OMV/?kgmid=/g/1hhhsgbh8&hl=en")] {
            var step = 0
            _ = await HiddenPage.run(URL(string: u)!, seconds: 30) { web in
                step += 1
                guard step % 16 == 0 else { return nil }
                let x = try? await web.evaluateJavaScript("location.href.slice(0,300)+' | '+document.title+' | a='+document.querySelectorAll('a').length+' p='+document.querySelectorAll('a[href*=\"/maps/place/\"]').length+' | '+(document.body?document.body.innerText.slice(0,300).replace(/\\s+/g,' '):'')+' | '+[...document.querySelectorAll('a[href*=\"/maps/place/\"]')].slice(0,2).map(a=>a.href.slice(0,220)).join(' ; ')+' | html16s='+document.documentElement.innerHTML.includes('1hhhsgbh8')") as? String
                print("LINK page \(n) \(step) \(x ?? "-")")
                return nil
            }
        }
    }

    func testHop() async throws {
        for u in maps + ["https://share.google/zYoh5L7Vmg7N5tEuP"] {
            let r = try await Links.hop(["u": u])
            print("LINK hop \(u) -> \(r)")
            XCTAssertTrue((r["urls"] as? [String] ?? []).contains { $0.contains("ftid=") || $0.contains("kgmid=") }, u)
        }
    }

    func testOpen() async throws {
        for u in maps {
            let r = try await Links.open(["u": u])
            print("LINK open \(u) -> \(r)")
            XCTAssertTrue((r["urls"] as? [String] ?? []).contains { $0.contains("ftid=") || $0.contains("!3d") }, u)
        }
    }

    func testPlace() async throws {
        let r = try await Links.place(["q": "OMV", "k": "/g/1hhhsgbh8"])
        print("LINK place -> \(r)")
        XCTAssertEqual(r["lat"] as? Double ?? 0, 47.8660058, accuracy: 0.001)
        XCTAssertEqual(r["lng"] as? Double ?? 0, 17.2675921, accuracy: 0.001)
    }
}
