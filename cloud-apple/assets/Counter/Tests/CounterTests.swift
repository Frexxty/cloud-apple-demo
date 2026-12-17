import XCTest

final class CounterTests: XCTestCase {
    func testIncrementAndReset() {
        var counter = Counter()
        XCTAssertEqual(counter.value, 0)
        counter.increment()
        counter.increment()
        XCTAssertEqual(counter.value, 2)
        counter.reset()
        XCTAssertEqual(counter.value, 0)
    }
}
