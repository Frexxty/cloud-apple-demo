---
name: cloud-apple
description: Build and test a native iOS or macOS app with Apple Check, or run the public SwiftUI counter demo on GitHub Actions and inspect its screenshots.
---

## Existing app

Use the app checkout's own `scripts/apple-check` from its root. Read its agent instructions for project-specific schemes and setup. Run `./scripts/apple-check test ios --scheme App` or `./scripts/apple-check test macos --scheme AppMac`. Use `build` for compilation only. For a nested app, add `--dir relative/app` consistently. Workspace and project paths are relative to that directory.

The command probes Xcode before using a cloud service. A build or test failure should be investigated on the backend that produced it. If cloud fallback is authorized, review `./scripts/apple-check preview` first. Keep credentials and unrelated files out of the selected folder. Never send an app to the public counter demo. An unavailable free plan or missing opt-in is a reason to report a blocked check, not to change billing.

## Public counter demo

The skill's own `scripts/apple` runs the **committed counter sample only**. It uses Python 3 and an authenticated GitHub CLI. It does not sync local edits.

- Run `scripts/apple test both --steps add,add,reset` for both UI flows, or `scripts/apple test ios --unit` for iPhone logic tests.
- Use `--detach` for a long queue. Pass the printed run ID to `scripts/apple status ID` or `scripts/apple fetch ID` on any authorized server. Use the same `--repo OWNER/NAME` for a trusted public fork.
- Inspect the reported tests, saved screenshots and build logs. Describe the actual destination and results. The screen report replays test steps. It is not a live desktop.
