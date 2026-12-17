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
    }
}
