<!-- apple-check:begin -->
## Apple builds and tests

Run `./scripts/apple-check doctor` first. It lists which backends work on this
machine and what is missing for the others.

From the checkout root run `./scripts/apple-check test ios --scheme YourScheme`
or `./scripts/apple-check test macos --scheme YourScheme`. Substitute the actual
shared scheme. Use `build` for compilation only. For a nested app, add
`--dir relative/app`. Pass `--workspace App.xcworkspace` or `--project App.xcodeproj`
relative to that folder when needed. Pick a simulator with `--device "iPhone Duo"`.

Backends, in the order `--backend auto` tries them:

- Local Xcode. A local compile or test failure is a real result. Fix it without
  retrying elsewhere.
- Macbox, only when the owner opted this checkout in. It uploads the selected
  folder's Git-visible files. Review `./scripts/apple-check preview` first.
- GitHub Actions, only with `--backend github` or the owner's opt-in. It runs the
  pushed commit in this public repository, so commit and push first, with the
  owner's approval. Results land in `.git/apple-check/`.

Work that must happen before Xcode (generated code, native libraries, stub
packages) belongs in an executable `.apple-check/setup` in the app folder.

Never enable a backend on the owner's behalf, publish code, sign in to a
service, buy minutes or change billing to run a test. If blocked, report the
`doctor` output. Include the backend, scheme, device and outcome in reports.
<!-- apple-check:end -->

## Counter demo

For the unmodified public sample on GitHub, run `./cloud-apple/scripts/apple test both`.
Use `--steps add,add,reset` to check a sequence and inspect the resulting screen report.
This command tests the committed default branch only. To check a working copy, use
`--dir cloud-apple/assets/Counter` with Apple Check and the `CounterIOS` or
`CounterMac` scheme. The sample uses XcodeGen.
