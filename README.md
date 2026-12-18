# Apple Check

Run the same build or test command from a Mac or Linux checkout. Agents read the instructions in [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md). The [public counter demo](#try-the-public-demo) lets you test the workflow on GitHub without sending your app anywhere.

## Add it to an app

From this repository, run the installer with the path to your app checkout.

```sh
./scripts/apple-check install /path/to/your-app
```

The installer copies one Python script to `scripts/apple-check` and adds a managed section to both instruction files. It preserves existing content, refuses symlinks and conflicting scripts, and can be run again. Review and commit those three files in the app if you want every checkout to carry the command. No service is contacted during installation.

In the app directory, substitute your shared scheme and project names.

```sh
./scripts/apple-check test ios --scheme MyApp
./scripts/apple-check build macos --scheme MyMacApp
./scripts/apple-check test ios --scheme MyApp --workspace MyApp.xcworkspace --only-testing MyAppTests/LoginTests
```

For a nested app, add `--dir apps/mobile`. Workspace and project paths are relative to that directory. Include any shared source or dependencies the app needs within the selected directory. Requires Python 3.9 or later and Git for the cloud path.

### Check what works here

```sh
./scripts/apple-check doctor
```

It prints `ready` or `missing` for local Xcode, Macbox and GitHub, with the reason for each missing one.

### How it chooses a Mac

1. Local Xcode, when this machine has Xcode and the SDK. A compiler error or failing test is the result. Nothing reruns elsewhere.
2. Macbox, if this checkout opted in (below). It uploads the folder, uncommitted edits included.
3. GitHub Actions, if this checkout opted in with `git config --local cloudapple.github true`, or always with `--backend github`. Install the workflow with `install --github`. It runs the **pushed commit** of a **public** repository on the free standard `xcode-27` runner, then downloads results to `.git/apple-check/`. It refuses private repositories, uncommitted changes and unpushed commits.

Add `--device "iPhone Duo"` to pick a simulator, `--fold open|closed|half` to set the Duo hinge with [duoctl](https://github.com/skarol/duoctl), and `--results DIR` on a Mac to keep logs, the result bundle and a screenshot of every simulator display. An executable `.apple-check/setup` in the app folder runs before Xcode for generated code, native libraries or tools.

### Enable remote checks for one app

Use a free-only Macbox account with no card, no extra credit and automatic top-ups disabled. Its free plan includes 100 Mac minutes per month. Its status API does not guarantee visibility into every billing setting. Leave remote checks disabled if the account could auto-reload or you cannot verify that setup.

1. Install the [Macbox CLI](https://macbox.ai/docs/) on each agent host and use `macbox login` or a securely provisioned `MACBOX_API_KEY`. Never commit a key.
2. From your app checkout, inspect `./scripts/apple-check preview` with the same `--dir` you will use for builds. This command works offline.
3. If you authorize that checkout to send code to Macbox, run `git config --local cloudapple.macboxFree true`. To revoke access, use `git config --local --unset cloudapple.macboxFree`. For an ephemeral checkout you can instead scope `APPLE_CHECK_MACBOX_FREE=1` to an approved invocation. Keep it out of global shell profiles.

The snapshot includes current tracked file contents and untracked, non-ignored files. It excludes Git history, other folders, common dependency directories, environment files and common signing files. It stops on symlinks and submodules. **File filters cannot identify every secret.** Check tracked configuration, especially `.xcconfig` and source files. A temporary Git index is created outside the checkout. The command never pushes a branch or writes to the app's Git history. The provider may retain code and build caches under its [project and deletion policy](https://macbox.ai/docs/projects/). Its account-wide purge affects other projects too.

For live iOS inspection, Macbox has a separate [interactive simulator](https://macbox.ai/docs/simulator/). Direct Macbox commands use the provider's own file selection and billing settings, outside Apple Check. Its viewer link grants control to anyone who has it. Macbox's native macOS support covers builds and tests. The demo below captures screenshots on both platforms.

## Try the public demo

Use [Run workflow](https://github.com/Frexxty/cloud-apple-demo/actions/workflows/apple.yml) or the commands below. The demo requires write access to this repository or a trusted public fork and an authenticated GitHub CLI. It runs the **committed SwiftUI counter**, never your local app or uncommitted changes. Pass `--repo OWNER/NAME` to every command for a fork.

```sh
./cloud-apple/scripts/apple test both --steps add,add,reset
./cloud-apple/scripts/apple test ios --unit
./cloud-apple/scripts/apple test macos --detach
./cloud-apple/scripts/apple fetch RUN_ID
```

Use the default Apple silicon runner for UI checks. In the [verified run](https://github.com/Frexxty/cloud-apple-demo/actions/runs/50136696947) both platforms passed their logic and UI tests. If the queue is full, `--unit --intel` runs logic tests in the standard Intel pool. Our [Intel UI run](https://github.com/Frexxty/cloud-apple-demo/actions/runs/50137735381) passed three tests but timed out waiting for the iOS simulator's accessibility service. The CLI never switches pools or retries a failed test on its own.

Use one to eight comma-separated `add` or `reset` actions. After launch and every action, XCTest verifies the counter and saves a screenshot. The CLI follows the exact workflow run and downloads its results, including failures, into `cloud-results/`. Open the reported `index.html` to step through the screens offline. Use the original PNGs, JSON summaries, build logs and Xcode result bundles for further inspection. Artifacts expire on GitHub after three days. An agent on a different server can use the same run ID to fetch them.

The demo uses a [standard GitHub-hosted macOS runner in a public repo](https://docs.github.com/en/actions/concepts/billing-and-usage). It refuses private repositories. Keep private code, signing files and credentials out of the demo. [GitHub's Actions terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#actions) prohibit using Actions as a remote desktop. The screen report replays test evidence and does not provide live control.

## Agent skill and local tests

Copy the complete [cloud-apple skill](cloud-apple/) directory into an agent's supported skills directory. It includes the local-first Apple Check installer and the public demo helper. The installer works independently of the skill.

```sh
python3 -m unittest discover -s tests -v
```

These tests use temporary checkouts and simulated tool responses, without cloud accounts or network requests.
