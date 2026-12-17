#!/bin/bash
# Runs in the macOS CI job. Compatible with macOS Bash 3.
set -euo pipefail
platform=${1:-both}
mode=${2:-full}
output=${3:-cloud-results}
scheme=${4:-}
container=${5:-}
case "$platform" in both|ios|macos) ;; *) echo "Expected both, ios or macos" >&2; exit 2 ;; esac
case "$mode" in full|unit) ;; *) echo "Expected full or unit" >&2; exit 2 ;; esac
if [[ -e "$output" || -L "$output" ]]; then
  echo "Pick an unused result directory: $output" >&2
  exit 2
fi
mkdir -p "$output"
output=$(cd "$output" && pwd)
xcodebuild -version | tee "$output/toolchain.txt"

if [[ -z "$scheme" ]]; then
  # Convert a small set of UI actions to a data fixture. No user-provided shell commands.
  python3 - "${APPLE_STEPS:-add}" "$output/steps.json" <<'PYTHON'
import json, pathlib, sys
steps = [part.strip() for part in sys.argv[1].split(',')]
if len(steps) > 8 or any(step not in ('add', 'reset') for step in steps):
    sys.exit('Use 1 to 8 comma-separated steps, each add or reset.')
data = json.dumps(steps)
pathlib.Path('UITests/Scenario.swift').write_text('let actionsToTest = ' + data + '\n')
pathlib.Path(sys.argv[2]).write_text(data)
PYTHON
  xcodegen generate --spec project.yml | tee "$output/generate.log"
  container=Counter.xcodeproj
fi

# Restrict selection to destinations that Xcode says this scheme supports.
iphone_destination() {
  python3 - "$1" <<'PY'
import re, sys
choices = []
for line in open(sys.argv[1]):
    if 'Ineligible destinations' in line:
        break
    fields = dict(re.findall(r'(?:^|[{,])\s*(\w+):\s*([^,}]+)', line))
    fields = {k:v.strip() for k,v in fields.items()}
    if fields.get('platform') != 'iOS Simulator' or not fields.get('name','').startswith('iPhone'):
        continue
    device = fields.get('id','')
    if not re.fullmatch(r'[0-9A-Fa-f-]{36}', device):
        continue
    version = tuple(map(int, re.findall(r'\d+',fields.get('OS',''))))
    choices.append((version, fields.get('arch') == 'arm64', fields['name'], device))
if not choices:
    sys.exit('No specific iPhone listed yet. Resolving by name.')
print('platform=iOS Simulator,id=' + max(choices)[-1])
PY
}

test_target() (
  set -euo pipefail
  local target=$1 chosen=$scheme destination path="$output/$1" result rc=0
  local -a options
  mkdir "$path"
  result="$path/Tests.xcresult"
  if [[ -z "$chosen" ]]; then
    if [[ "$target" == ios ]]; then chosen=CounterIOS; else chosen=CounterMac; fi
  fi
  options=(-scheme "$chosen")
  case "$container" in
    *.xcworkspace) options+=(-workspace "$container") ;;
    *.xcodeproj) options+=(-project "$container") ;;
    "") ;;
    *) echo "Expected an Xcode workspace or project" >&2; exit 2 ;;
  esac
  if [[ "$target" == ios ]]; then
    # First contact with CoreSimulator can report only the generic placeholder.
    xcrun simctl list devices available | tee "$path/simulators.txt"
    xcodebuild "${options[@]}" -showdestinations > "$path/destinations.txt" 2>&1 || {
      cat "$path/destinations.txt" >&2
      exit 1
    }
    if ! destination=$(iphone_destination "$path/destinations.txt"); then
      cat "$path/destinations.txt"
      # Let Xcode wait for an installed phone from the selected SDK generation.
      case "$(xcrun --sdk iphonesimulator --show-sdk-version)" in
        18.*) destination='platform=iOS Simulator,name=iPhone 16 Pro,OS=18.5' ;;
        *) destination='platform=iOS Simulator,name=iPhone 17 Pro,OS=latest' ;;
      esac
    fi
  else
    destination='platform=macOS'
  fi
  printf '%s\n' "$destination" | tee "$path/destination.txt"
  if [[ "$mode" == unit ]]; then options+=("-only-testing:${chosen}Tests"); fi
  # Disable parallel test clones so the UI seen on the desktop is the one under test.
  xcodebuild "${options[@]}" -destination "$destination" -destination-timeout 180 -parallel-testing-enabled NO \
    -resultBundlePath "$result" test 2>&1 | tee "$path/build.log" || rc=$?
  printf '%s\n' "$rc" > "$path/xcode-exit.txt"
  if [[ -d "$result" ]]; then
    xcrun xcresulttool get test-results summary --path "$result" > "$path/summary.json" || {
      echo "Summary unavailable. Inspect Tests.xcresult." >&2
      rm -f "$path/summary.json"
    }
    if [[ "$mode" != unit ]]; then
      xcrun xcresulttool export attachments --path "$result" --output-path "$path/attachments" || \
        echo "Attachment export failed. Inspect Tests.xcresult." >&2
    fi
  fi
  # A green sample with no actual assertions or images is not a successful demo.
  if [[ "$rc" == 0 && -z "$scheme" ]]; then
    python3 - "$path" "$mode" <<'PY' || exit 1
import json, pathlib, sys
root, full = pathlib.Path(sys.argv[1]), sys.argv[2] == 'full'
summary = json.loads((root / 'summary.json').read_text())
if summary.get('passedTests',0) < (2 if full else 1):
    sys.exit('Sample did not record all expected passing tests.')
if full and len([p for p in (root / 'attachments').rglob('*') if p.suffix.lower() in ('.png','.jpg','.jpeg','.heic') and p.stat().st_size]) < 1 + len(json.loads((root.parent / 'steps.json').read_text())):
    sys.exit('The expected sample screenshots were not exported. See Tests.xcresult.')
PY
  fi
  exit "$rc"
)

# Try both platforms even if the first test fails. Keep the first nonzero status.
rc=0
for target in ios macos; do
  if [[ "$platform" == both || "$target" == "$platform" ]]; then
    set +e
    test_target "$target"
    status=$?
    set -e
    echo "$target exit $status" | tee -a "$output/status.txt"
    if [[ "$rc" == 0 ]]; then rc=$status; fi
  fi
done
exit "$rc"
