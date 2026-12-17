# Cloud Apple demo

Run a small SwiftUI counter on a hosted Mac from any computer or coding agent with the GitHub CLI. The same source builds for iPhone Simulator and macOS. No local Mac, Apple Developer account or signing certificate is required.

## Try it

In the [Actions tab](../../actions/workflows/apple.yml), choose **Run workflow**. Select **both** and **full** for the complete check, or **unit** for the logic tests alone. You need write access to dispatch a run.

```sh
gh workflow run apple.yml --ref main -f platform=both -f mode=full
```

The UI test launches the app, checks the initial value, presses **Add one** and verifies the value changed to 1. Open the artifact on the completed run to see the before and after images, test summaries, build logs and Xcode result bundles. Artifacts expire after three days.

## Scope

The workflow runs only on manual dispatch in a public repository and uses the standard GitHub-hosted macOS runner. [GitHub lists standard runners as free for public repositories](https://docs.github.com/en/actions/concepts/billing-and-usage). Treat all source, logs and screenshots here as public. Keep personal apps, tokens and signing files out of this demo.

The runner executes automated tests. [GitHub's Actions terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#actions) prohibit using Actions for remote desktop access.
