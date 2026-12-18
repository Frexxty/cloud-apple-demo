---
name: cloud-apple
description: Build and test native iOS and macOS apps from any machine, choosing local Xcode or an authorized cloud Mac; use for Swift/Xcode projects and Apple-platform test runs.
---

## Check an existing app

First read the app's `AGENTS.md`, `CLAUDE.md`, Xcode project or workspace, and schemes. If the app does not have Apple Check yet, install it with the `scripts/apple-check` helper beside this skill's `SKILL.md`:

```sh
python3 /path/to/cloud-apple/scripts/apple-check install /path/to/app
```

The installer adds a local command and managed guidance to the app's agent instructions. Keep existing project instructions and review its changes.

From the app checkout root, run the matching shared scheme:

```sh
./scripts/apple-check test ios --scheme App
./scripts/apple-check test macos --scheme AppMac
./scripts/apple-check build ios --scheme App
```

Use `--dir relative/app` for nested projects and `--workspace App.xcworkspace` or `--project App.xcodeproj` when needed. The command checks for local Xcode, SDKs and an iOS Simulator before selecting a backend. Preserve its exit status and report the machine, scheme and result.

## Cloud builds and simulators

On Linux, Xcode commands require a remote Mac. Apple Check can use Macbox when that app has explicitly opted in. Run its `preview` command with the same `--dir` before the first upload. Confirm the selected files and the owner's intended account. Macbox status must verify a Free plan, unused included minutes, no paid balance and an available Mac. If the account cannot prove these conditions, stop and report what is missing. Do not configure billing or opt in on the owner's behalf.

A cloud run sends current tracked files and untracked, non-ignored files from the chosen Git folder, including uncommitted edits. Git history, ignored files, common secrets, dependencies and generated output are filtered, though the filters cannot find every secret. Review the file preview and project configuration. Never include another app in the selected directory. If a cloud build or test fails, report that failure without rerunning the same failed check locally.

For a live iOS Simulator, use the authorized Macbox account's `macbox run`, `macbox view` and `macbox ui` commands, or its MCP tools. The link allows whoever has it to control the app. Macbox supports native macOS build and test commands, but its live simulator view is for iOS.

## Public counter demo

The `scripts/apple` helper included with this skill runs a fixed SwiftUI counter sample in the public `Frexxty/cloud-apple-demo` repository on GitHub Actions. It never uploads the current project. Use it only to demonstrate or troubleshoot the runner workflow.

```sh
/path/to/cloud-apple/scripts/apple test both --steps add,add,reset
/path/to/cloud-apple/scripts/apple test ios --unit
/path/to/cloud-apple/scripts/apple test both --detach
/path/to/cloud-apple/scripts/apple fetch RUN_ID
```

The CLI needs an authenticated GitHub CLI and Python 3. Use `--repo OWNER/NAME` for a trusted public fork. For a detached run, save the printed run ID for `status` or `fetch`. The report and screenshots show the committed counter sample. They do not represent another app or provide live screen control.
