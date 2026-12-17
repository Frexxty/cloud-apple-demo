<!-- apple-check:begin -->
## Apple builds and tests

From the checkout root run `./scripts/apple-check test ios --scheme YourScheme`
or `./scripts/apple-check test macos --scheme YourScheme`. Substitute the actual
shared scheme. Use `build` for compilation only. For a nested app, add
`--dir relative/app`. Pass `--workspace App.xcworkspace` or `--project App.xcodeproj`
relative to that folder when needed.

The command checks Xcode, the SDK and the test destination first. A local
compile or test failure is a real result. Fix it without retrying in the cloud.
If local tooling is unavailable, the command can send the selected folder's
current Git-visible files to Macbox. Review `./scripts/apple-check preview`
with the same `--dir` before first use or when sensitive files might change.
Use remote execution only where the owner has authorized that app and configured
a free account without a payment method or automatic top-ups. Never enable it
on the owner's behalf, publish code, buy minutes or change billing to run a test.
If blocked, report the reason and any checks completed. Include the backend,
scheme and outcome when reporting results.
<!-- apple-check:end -->

## Counter demo

For the unmodified public sample on GitHub, run `./cloud-apple/scripts/apple test both`.
Use `--steps add,add,reset` to check a sequence and inspect the resulting screen report.
This command tests the committed default branch only. To check a working copy, use
`--dir cloud-apple/assets/Counter` with Apple Check and the `CounterIOS` or
`CounterMac` scheme. The sample uses XcodeGen.
