import SwiftUI

@main
struct CounterApp: App {
    var body: some Scene {
        WindowGroup("Counter") {
            CounterView()
        }
        #if os(macOS)
        .defaultSize(width: 440, height: 480)
        #endif
    }
}

struct CounterView: View {
    @State private var count = Counter()

    var body: some View {
        VStack(spacing: 24) {
            Label("Counter", systemImage: "plus.forwardslash.minus")
                .font(.headline)
                .foregroundStyle(.secondary)
            Text(String(count.value))
                .font(.system(size: 100, weight: .medium, design: .rounded))
                .monospacedDigit()
                .accessibilityIdentifier("count_\(count.value)")
            HStack(spacing: 12) {
                Button("Reset") { count.reset() }
                    .buttonStyle(.bordered)
                    .accessibilityIdentifier("reset")
                Button("Add one") { count.increment() }
                    .buttonStyle(.borderedProminent)
                    .accessibilityIdentifier("increment")
            }
            .controlSize(.large)
        }
        .padding(32)
        .frame(minWidth: 280, maxWidth: .infinity, minHeight: 320, maxHeight: .infinity)
    }
}
