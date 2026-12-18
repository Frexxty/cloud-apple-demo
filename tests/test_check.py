"""Offline behavior checks. No cloud account, Xcode or external request is used."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/apple-check"
DEMO = ROOT / "cloud-apple/scripts/apple"
FREE = dict(plan="Free", included_left=42, minutes_left=42, credit_usd=0, mini_online=True, purging=False)


class TestCheck(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.app = self.root / "Test App"
        self.app.mkdir()
        self.log = self.root / "calls"
        self.env = dict(os.environ, PATH=f"{self.root}:/usr/bin:/bin", EVENTS=str(self.log),
                        PLAN=json.dumps(FREE), APPLE_CHECK_MACBOX_FREE="1")
        subprocess.run(["git", "init", "-q"], cwd=self.app, check=True)
        self.tool("xcodebuild", 'exit 1')
        self.tool("macbox", '''
if [ "$1" = status ]; then echo "$PLAN"; exit 0; fi
echo "$@" >> "$EVENTS"
git ls-files >> "$EVENTS"
cat View.swift >> "$EVENTS"
exit 43''')
        (self.app / "View.swift").write_text("current changes")

    def tool(self, name, body):
        file = self.root / name
        file.write_text("#!/bin/sh\n" + body + "\n")
        file.chmod(0o755)

    def invoke(self, *args, code=0, script=SCRIPT):
        result = subprocess.run([script, *args], env=self.env, cwd=self.app,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout

    def test_installer_preserves_text_and_repeats_cleanly(self):
        doc = self.app / "CLAUDE.md"
        doc.write_bytes(b"Keep this\r\n")
        self.invoke("install", ".")
        first = doc.read_bytes()
        self.invoke("install", ".")
        self.assertTrue(first.startswith(b"Keep this\r\n"))
        self.assertEqual(first, doc.read_bytes())
        self.assertTrue((self.app / "AGENTS.md").exists())
        self.assertEqual((self.app / "scripts/apple-check").read_bytes(), SCRIPT.read_bytes())

    def test_installer_refuses_collisions(self):
        (self.app / "scripts").mkdir()
        (self.app / "scripts/apple-check").write_text("user content")
        self.invoke("install", ".", code=2)
        self.assertFalse((self.app / "AGENTS.md").exists())

    def test_local_failure_is_final(self):
        self.tool("xcrun", """
if [ "$1" = simctl ]; then touch "$EVENTS.ready"; fi
echo /SDK""")
        self.tool("xcodebuild", '''
case "$*" in
   -version) echo "Xcode 16.4" ;;
   *-showdestinations) test -f "$EVENTS.ready" || exit 1; echo "{ platform:iOS Simulator, id:ABCDEFAB-9999-8888-7777-234565432100, OS:18.5, name:iPhone 16 }" ;;
   *) echo "$@" > "$EVENTS"; exit 65 ;;
esac''')
        self.invoke("test", "ios", "--scheme", "My App", code=65)
        self.assertIn("id=ABCDEFAB", self.log.read_text())
        self.invoke("build", "macos", "--scheme", "Desk", code=65)
        self.assertIn("-destination platform=macOS build", self.log.read_text())

    def test_fallback_is_bounded_to_current_folder(self):
        folder = self.app / "nested"
        folder.mkdir()
        (folder / "View.swift").write_text("old")
        subprocess.run(["git", "add", "."], cwd=self.app, check=True)
        (folder / "View.swift").write_text("modified but uncommitted")
        (folder / "New.swift").touch()
        (folder / ".gitignore").write_text("Ignored.xcconfig\n")
        for name in ("Ignored.xcconfig", ".env.prod", "sign.p12", "id_ed25519"):
            (folder / name).write_text("sensitive")
        listing = self.invoke("preview", "--dir", "nested")
        self.assertIn("New.swift", listing)
        self.assertFalse(self.log.exists())
        self.invoke("test", "macos", "--dir", "nested", "--scheme", "Desk", code=43)
        lines = self.log.read_text().splitlines()
        self.assertEqual(lines, ["test --scheme Desk", ".gitignore", "New.swift", "View.swift",
                                 "modified but uncommitted"])

    def test_billing_blocks(self):
        for change in ({"plan": "Pro"}, {"credit_usd": 1}, {"billing_unavailable": True},
                       {"included_left": None}, {"mini_online": False}, {"auto_top_up": True},
                       {"minutes_left": 0, "included_left": 0}, {"minutes_left": 0}):
            self.env["PLAN"] = json.dumps({**FREE, **change})
            self.invoke("build", "ios", "--scheme", "App", code=2)
            self.assertFalse(self.log.exists())
        # The real Macbox 0.6.2 status has no included_left field.
        real = {k: v for k, v in FREE.items() if k != "included_left"}
        self.env["PLAN"] = json.dumps({**real, "price_per_minute_usd": 0.1, "billing_unavailable": False})
        self.invoke("build", "ios", "--scheme", "App", code=43)

    def test_no_opt_in_or_unsafe_paths(self):
        del self.env["APPLE_CHECK_MACBOX_FREE"]
        self.invoke("test", "macos", "--scheme", "Desk", code=2)
        (self.app / "Link").symlink_to(self.root)
        self.invoke("preview", code=2)
        self.assertFalse(self.log.exists())

    def local_xcode(self, devices):
        self.tool("xcrun", """
if [ "$1" = simctl ]; then exit 0; fi
echo /SDK""")
        self.tool("xcodebuild", """
case "$*" in
   -version) echo "Xcode 27.1" ;;
   *-showdestinations) printf '%s\\n' """ + " ".join(f"'{d}'" for d in devices) + """ ;;
   *) echo "$@" > "$EVENTS"; exit 0 ;;
esac""")

    def test_device_choice_and_setup_hook(self):
        self.local_xcode([
            "{ platform:iOS Simulator, id:AAAAAAAA-0000-0000-0000-000000000001, OS:27.2, name:iPhone 18 Pro }",
            "{ platform:iOS Simulator, id:DDDDDDDD-0000-0000-0000-000000000002, OS:27.1, name:iPhone Duo }"])
        self.invoke("test", "ios", "--scheme", "App", "--device", "iPhone Duo")
        self.assertIn("id=DDDDDDDD", self.log.read_text())
        self.invoke("test", "ios", "--scheme", "App")
        self.assertIn("id=AAAAAAAA", self.log.read_text())
        self.invoke("test", "ios", "--scheme", "App", "--device", "iPhone Fold", "--backend", "local", code=2)
        setup = self.app / ".apple-check/setup"
        setup.parent.mkdir()
        setup.write_text("#!/bin/sh\necho \"$APPLE_CHECK_PLATFORM $APPLE_CHECK_ACTION\" > setup-ran\nexit 7\n")
        setup.chmod(0o755)
        self.log.unlink()
        self.invoke("build", "macos", "--scheme", "Desk", code=7)
        self.assertEqual((self.app / "setup-ran").read_text(), "macos build\n")
        self.assertFalse(self.log.exists())

    def test_doctor_names_what_is_missing(self):
        del self.env["APPLE_CHECK_MACBOX_FREE"]
        self.tool("gh", "exit 1")
        out = self.invoke("doctor", code=1)
        self.assertIn("missing  local: Xcode is not installed here", out)
        self.assertIn("missing  macbox: this checkout has no Macbox opt-in", out)
        self.assertIn("gh is not signed in", out)
        self.assertIn("Ready backends: none", out)

    def test_github_backend_refuses_unpushed_or_private_work(self):
        self.tool("gh", """echo "$@" >> "$EVENTS"
case "$*" in
  "auth token"*) echo token ;;
  *"repos/me/app") echo '{"private":true}' ;;
esac""")
        subprocess.run(["git", "remote", "add", "origin", "https://github.com/me/app.git"], cwd=self.app, check=True)
        out = subprocess.run([SCRIPT, "test", "ios", "--scheme", "App", "--backend", "github"], env=self.env,
                             cwd=self.app, text=True, capture_output=True)
        self.assertEqual(out.returncode, 2)
        self.assertIn("is private", out.stderr)
        self.assertNotIn("dispatches", self.log.read_text())

    def test_installer_adds_github_workflow(self):
        self.invoke("install", ".", "--github")
        workflow = (self.app / ".github/workflows/apple-check.yml").read_text()
        self.assertIn("runs-on: ${{ inputs.runner }}", workflow)
        self.assertIn("github.event.repository.private == false", workflow)
        self.assertIn("doctor", (self.app / "AGENTS.md").read_text())

    def test_demo_cannot_dispatch_to_private_repo(self):
        self.tool("gh", """echo "$@" >> "$EVENTS"
echo '{"private":true,"visibility":"private","default_branch":"main"}'""")
        self.invoke("test", "ios", "--repo", "me/private", script=DEMO, code=1)
        self.assertNotIn("POST", self.log.read_text())
        self.invoke("test", "both", "--steps", "arbitrary", script=DEMO, code=2)


if __name__ == "__main__":
    unittest.main()
