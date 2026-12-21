import XCTest

/// Клавиатурата на часовника: всички клавиши се виждат и натискат, а сумата горе води напред.
final class PadTests: XCTestCase {
    func shot(_ name: String) throws {
        let dev = ProcessInfo.processInfo.environment["SHOT_DEVICE"] ?? "watch"
        let dir = URL(fileURLWithPath: "/tmp/shots")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        Thread.sleep(forTimeInterval: 1.5)
        try XCUIScreen.main.screenshot().pngRepresentation.write(to: dir.appendingPathComponent("\(dev)-\(name).png"))
    }

    func testPad() throws {
        let app = XCUIApplication()
        app.launchArguments = ["-padshot", "YES"]
        app.launch()
        XCTAssertTrue(app.buttons["k1"].waitForExistence(timeout: 30))
        try shot("1-zero")
        XCTAssertFalse(app.buttons["padNext"].isEnabled, "0 € не трябва да е натискаемо")
        for k in ["k1", "k2", "k3", "k4", "k5", "k6", "k7", "k8", "k9", "k,", "k0", "kdel"] {
            XCTAssertTrue(app.buttons[k].isHittable, "не се натиска: \(k)")
        }
        for k in ["k2", "k2", "k,", "k5"] { app.buttons[k].tap() }
        try shot("2-sum")
        XCTAssertTrue(app.buttons["padNext"].isHittable, "сумата не се натиска")
        app.buttons["padNext"].tap()
        XCTAssertTrue(app.buttons["k1"].waitForNonExistence(timeout: 10), "сумата не води напред")
        try shot("3-next")
        // хиксчето затваря
        app.terminate(); app.launch()
        XCTAssertTrue(app.buttons["padClose"].waitForExistence(timeout: 30))
        app.buttons["padClose"].tap()
        XCTAssertTrue(app.buttons["k1"].waitForNonExistence(timeout: 10), "хиксчето не затваря")
    }
}
