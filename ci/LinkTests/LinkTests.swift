import XCTest
@testable import FinanceApp

/// 3.18: истинските линкове на Google, през истинския код на телефона, в симулатор. Не участва в билда за TestFlight.
@MainActor
final class LinkTests: XCTestCase {
    let maps = ["https://maps.app.goo.gl/aNVxDwb7vr1imC9z8?g_st=ic", "https://maps.app.goo.gl/LrGKRtmVj2qzSQ8E9?g_st=ic"]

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
