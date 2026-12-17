import XCTest

final class CounterUITests: XCTestCase {
    @MainActor
    func testCounter() {
        continueAfterFailure = false
        let app = XCUIApplication()
        app.launch()
        XCTAssertTrue(app.staticTexts["count_0"].waitForExistence(timeout: 10))
        capture(app, "Before")
        let button = app.buttons["increment"]
        XCTAssertTrue(button.waitForExistence(timeout: 5))
        #if os(macOS)
        button.click()
        #else
        button.tap()
        #endif
        XCTAssertTrue(app.staticTexts["count_1"].waitForExistence(timeout: 5))
        capture(app, "After")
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
