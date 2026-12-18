import XCTest

final class CounterUITests: XCTestCase {
    @MainActor
    func testCounter() {
        continueAfterFailure = false
        let app = XCUIApplication()
        app.launch()
        var expected = 0
        XCTAssertTrue(app.staticTexts["count_0"].waitForExistence(timeout: 10))
        capture(app, "Step 0 - Launch")
        for (index, action) in actionsToTest.enumerated() {
            let increment = action == "add"
            let button = app.buttons[increment ? "increment" : "reset"]
            XCTAssertTrue(button.waitForExistence(timeout: 5))
            #if os(macOS)
            button.click()
            #else
            button.tap()
            #endif
            expected = increment ? expected + 1 : 0
            XCTAssertTrue(app.staticTexts["count_\(expected)"].waitForExistence(timeout: 5))
            let title = increment ? "Add one" : "Reset"
            capture(app, "Step \(index + 1) - \(title)")
        }
    }

    @MainActor
    private func capture(_ app: XCUIApplication, _ name: String) {
        #if os(macOS)
        let image = app.windows.firstMatch.screenshot()
        #else
        let image = app.screenshot()
        #endif
        let evidence = XCTAttachment(screenshot: image)
        evidence.name = name
        evidence.lifetime = .keepAlways
        add(evidence)
        #if os(iOS)
        hostScreenshot(name)
        #endif
    }

    /// Ask Apple Check on the Mac to screenshot every simulator display, and wait for it.
    /// XCTest images of a folded or unfolded iPhone Duo can come out black.
    private func hostScreenshot(_ name: String) {
        guard let folder = ProcessInfo.processInfo.environment["APPLE_CHECK_SNAP_DIR"] else { return }
        let safe = String(name.map { $0.isLetter || $0.isNumber ? $0 : "-" })
        let base = URL(fileURLWithPath: folder).appendingPathComponent(safe)
        FileManager.default.createFile(atPath: base.path + ".request", contents: nil)
        let deadline = Date().addingTimeInterval(20)
        while !FileManager.default.fileExists(atPath: base.path + ".done") && Date() < deadline {
            Thread.sleep(forTimeInterval: 0.2)
        }
    }
}
