import XCTest
@testable import FinanceApp

/// 3.18: истинските линкове на Google, през истинския код на телефона, в симулатор. Не участва в билда за TestFlight.
@MainActor
final class LinkTests: XCTestCase {
    let maps = ["https://maps.app.goo.gl/aNVxDwb7vr1imC9z8?g_st=ic", "https://maps.app.goo.gl/LrGKRtmVj2qzSQ8E9?g_st=ic"]

    func testHop() async throws {
        for u in maps + ["https://share.google/zYoh5L7Vmg7N5tEuP"] {
            var r: [String: Any] = [:]
            for n in 1...4 {   // първата връзка в току-що пуснат симулатор изтича
                let t0 = Date()
                do { r = try await Links.hop(["u": u]); print("LINK hop опит \(n): \(Int(Date().timeIntervalSince(t0) * 1000)) ms"); break } catch { print("LINK hop опит \(n): \(error)") }
            }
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

    /// Google може да откаже на машина от център за данни: тогава се вижда докъде е стигнало, без да е грешка в кода
    func testPlace() async throws {
        let r = try await Links.place(["q": "OMV", "k": "/g/1hhhsgbh8"])
        print("LINK place -> \(r)")
        if r.isEmpty {
            _ = await HiddenPage.run(URL(string: "https://www.google.com/search?q=OMV&kgmid=/g/1hhhsgbh8&hl=de")!, seconds: 6) { web in
                let x = try? await web.evaluateJavaScript("location.href.slice(0,160)+' | '+document.title+' | '+(document.body?document.body.innerText.slice(0,250):'')") as? String
                print("LINK search \(x ?? "-")"); return nil
            }
        }
        XCTAssertTrue((r["f"] as? String ?? "").hasPrefix("0x476c77d8c87cb83d:"))
    }
}
