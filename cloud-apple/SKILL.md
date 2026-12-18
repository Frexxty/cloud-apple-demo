---
name: cloud-apple
description: Build and test native iOS and macOS apps from any machine, including Linux, using local Xcode, a free Macbox Mac or GitHub Actions in the app's own public repository. Covers iPhone Duo simulators, folding and per-screen screenshots. Use for Swift/Xcode projects and Apple-platform test runs.
---

## Start with doctor

Apple Check is a single Python script that lives in the app at `scripts/apple-check`. If the app doesn't have it, install it from this skill:

```sh
python3 /path/to/cloud-apple/scripts/apple-check install /path/to/app           # script and agent notes
python3 /path/to/cloud-apple/scripts/apple-check install /path/to/app --github  # also .github/workflows/apple-check.yml
```

Rerunning the installer upgrades an older Apple Check and keeps the app's own notes. Then, from the app root:

```sh
./scripts/apple-check doctor
```

`doctor` prints one line per backend, `ready` or `missing`, with the reason: no Xcode, no Macbox CLI, not signed in, no free minutes, gh not signed in for this Unix user, repository private, commit not pushed, workflow missing. If nothing is ready, report that output to the owner. Don't sign in, opt in or change billing for them.

## Run a build or test

```sh
./scripts/apple-check test ios --scheme App
./scripts/apple-check test ios --scheme App --device "iPhone Duo" --fold open --results out
./scripts/apple-check build macos --scheme AppMac --backend github
```

Common flags: `--dir sub/app` for a nested app, `--workspace`/`--project` relative to that folder, `--only-testing Target/Case`. `--backend auto` (the default) tries local Xcode, then Macbox if the checkout opted in, then GitHub if the checkout opted in. Report the backend, scheme, device and result. A failure on one backend is a real result. Don't retry it on another.

## Backends

**Local Xcode.** Used whenever this machine has Xcode and the SDK.

**GitHub Actions** (`--backend github`). Runs the app's workflow in its own GitHub repository on a standard hosted Mac, the `xcode-27` image by default (`--runner macos-26` for Xcode 26). Requirements, all checked before dispatch:

- the repository is public (standard macOS runners are only free there, and the workflow refuses private repos)
- `gh` is signed in for the Unix user running the agent
- the app folder has no uncommitted changes and HEAD is pushed, because the runner tests the pushed commit
- `.github/workflows/apple-check.yml` is on the branch

Committing, pushing and making a repository public are the owner's decisions. Ask before each. The command waits for the run and downloads logs, `Result.xcresult`, test summary and screenshots to `.git/apple-check/RUN-ATTEMPT/`. `git config --local cloudapple.github true` lets `auto` use GitHub.

**Macbox.** Uploads the selected folder's Git-visible files (uncommitted edits included) to a free Macbox Mac. Needs the Macbox CLI, a sign-in, a verified Free plan and `git config --local cloudapple.macboxFree true`. Review `./scripts/apple-check preview` with the same `--dir` before the first upload. `--device`, `--fold` and `--results` aren't supported there. Macbox runs its own `.macbox/setup`, so point that at `.apple-check/setup` if the app has one.

## Setup before Xcode

If the app needs work before Xcode can build it (generated projects, native libraries, stand-in packages), put it in an executable `.apple-check/setup` in the app folder. Apple Check runs it on local Xcode and in the GitHub workflow, before generating projects or listing destinations. It gets `APPLE_CHECK_PLATFORM`, `APPLE_CHECK_ACTION` and `APPLE_CHECK_TOOLS`, a cached folder already on `PATH` for tools it installs. A nonzero exit stops the run before Xcode starts. The counter sample's [setup](assets/Counter/.apple-check/setup) installs XcodeGen this way.

## iPhone Duo

The iPhone Duo simulator needs Xcode 27.1 or later with the iOS 27.1+ runtime. The GitHub `xcode-27` image has it. `macos-26` (Xcode 26) doesn't, and an app built with an older SDK shows a stretched phone layout on the inner screen.

- `--device "iPhone Duo"` picks that simulator. Without `--device`, iOS tests use the newest iPhone.
- `--fold open|closed|half` sets the hinge before the test. `simctl` has no fold command, so this uses [duoctl](https://github.com/skarol/duoctl). The GitHub workflow installs a pinned v0.2.1. On a local Mac, put `duoctl` on `PATH`. It drives private simulator APIs and may break with a new Xcode.
- XCTest's `app.screenshot()` can return black on the Duo, and `simctl io screenshot` without a display saves the inner screen even when it's off. With `--results`, Apple Check screenshots every display from the Mac and records which one was on in `screens/screens.json`. Read the `active: true` image. The other one is black by design.
- A UI test can request host screenshots mid-test. When `APPLE_CHECK_SNAP_DIR` is set, create `<name>.request` in that folder (letters, digits, `.`, `_`, `-`) and wait up to 20 seconds for `<name>.done`. Copy `hostScreenshot` from [the sample test](assets/Counter/UITests/CounterUITests.swift). Don't signal with `print`, because `xcodebuild` passes test output along too late.

For feature work, build with Xcode 27.1+ and test closed (cover screen), open (inner screen, landscape by default) and half folded. Capture the active screen in each posture. App Store Connect wants Duo screenshots for both screens. Check Apple's current requirements for sizes and dates. Apple has no public API for driving the fold from XCTest yet, so fold before the test with `--fold` and use one test run per posture.

## Public counter demo

`scripts/apple` beside this skill runs a fixed SwiftUI counter in the public `Frexxty/cloud-apple-demo` repository. It never uploads the current project. Use it only to check that the runners work.

```sh
/path/to/cloud-apple/scripts/apple test both --steps add,add,reset
/path/to/cloud-apple/scripts/apple fetch RUN_ID
```

It needs `gh` signed in with write access to that repository (or `--repo` for a public fork you own).
