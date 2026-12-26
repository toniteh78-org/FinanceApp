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
        XCTAssertFalse(app.buttons["padMic"].exists, "микрофонът е махнат в 2.89")
        XCTAssertFalse(app.buttons["padNext"].isEnabled, "0 € не трябва да е натискаемо")
        for k in ["k1", "k2", "k3", "k4", "k5", "k6", "k7", "k8", "k9", "k,", "k0", "kdel"] {
            XCTAssertTrue(app.buttons[k].isHittable, "не се натиска: \(k)")
        }
        // хиксчето изчиства сумата
        app.buttons["k7"].tap()
        XCTAssertTrue(app.buttons["padClose"].waitForExistence(timeout: 10))
        app.buttons["padClose"].tap()
        XCTAssertTrue(app.buttons["padClose"].waitForNonExistence(timeout: 10), "хиксчето не изчиства")
        for k in ["k2", "k2", "k,", "k5"] { app.buttons[k].tap() }
        try shot("2-sum")
        XCTAssertTrue(app.buttons["padNext"].isHittable, "сумата не се натиска")
        app.buttons["padNext"].tap()
        XCTAssertTrue(app.buttons["cat0"].waitForExistence(timeout: 10), "сумата не води към категориите")
        XCTAssertTrue(app.buttons["catNone"].isHittable, "„Без“ не се вижда")
        try shot("3-cats")
        // 2.81: стрелката връща — от категориите и от сметките
        app.buttons["back"].tap()
        XCTAssertTrue(app.buttons["k1"].waitForExistence(timeout: 10), "назад от категориите не работи")
        app.buttons["padNext"].tap()
        XCTAssertTrue(app.buttons["cat0"].waitForExistence(timeout: 10))
        app.buttons["cat0"].tap()
        XCTAssertTrue(app.buttons["wallet0"].waitForExistence(timeout: 10))
        app.buttons["back"].tap()
        XCTAssertTrue(app.buttons["catNone"].waitForExistence(timeout: 10), "назад от сметките не работи")
        app.buttons["cat0"].tap()
        XCTAssertTrue(app.buttons["wallet0"].waitForExistence(timeout: 10), "няма избор на сметка")
        try shot("4-wallets")
        app.buttons["wallet0"].tap()
        XCTAssertTrue(app.buttons["undo"].waitForExistence(timeout: 10), "няма „Отмени“")
        try shot("5-done")
        XCTAssertTrue(app.buttons["k1"].waitForExistence(timeout: 15), "не се връща само")
    }

    func testPortfolio() throws {
        let app = XCUIApplication()
        app.launchArguments = ["-padshot", "YES", "-page", "portfolio", "-accent", "20,184,166"]
        app.launch()
        XCTAssertTrue(app.buttons["assets"].waitForExistence(timeout: 30))
        try shot("6-portfolio")
        app.buttons["assets"].tap()
        XCTAssertTrue(app.buttons["asset0"].waitForExistence(timeout: 10))
        XCTAssertTrue(app.buttons["asset2"].isHittable, "трите реда не се събират")
        try shot("7-grid")
        // 2.89: до последния актив се стига с превъртане
        for _ in 0..<8 where !(app.buttons["asset10"].exists && app.buttons["asset10"].isHittable) { app.swipeUp() }
        XCTAssertTrue(app.buttons["asset10"].isHittable, "последният актив не се вижда")
        try shot("7b-grid-end")
        app.buttons["back"].firstMatch.tap()
        XCTAssertTrue(app.buttons["assets"].waitForExistence(timeout: 10), "назад от превъртения списък не работи")
        app.buttons["assets"].tap()
        XCTAssertTrue(app.buttons["asset0"].waitForExistence(timeout: 10))
        app.buttons["asset0"].tap()
        try shot("8-asset")
        app.buttons["back"].firstMatch.tap()
        XCTAssertTrue(app.buttons["asset0"].waitForExistence(timeout: 10), "назад от актива не работи")
        app.buttons["back"].firstMatch.tap()
        XCTAssertTrue(app.buttons["assets"].waitForExistence(timeout: 10), "„‹ Активи“ не връща")
    }
}
