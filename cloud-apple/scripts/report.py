"""Turn XCTest screenshot attachments into a portable, offline screen report."""
from base64 import b64encode
from html import escape
import json
from pathlib import Path
import sys


def read(path, default):
    return json.loads(path.read_text()) if path.is_file() else default


def screenshots(path):
    records = []
    for group in read(path / "manifest.json", []):
        for item in group["attachments"]:
            name = Path(item["exportedFileName"]).name
            source = path / name
            if (source.suffix.lower() == ".png" and source.is_file()
                    and not item.get("isAssociatedWithFailure")):
                records.append((item["timestamp"], source))
    return [s for _, s in sorted(records)]


def generate(root):
    root = Path(root)
    if not (root / "status.txt").exists():
        return
    results = {row.split()[0]: row.endswith("exit 0")
               for row in (root / "status.txt").read_text().splitlines() if row.strip()}
    captions = ["Launch", *["Add one" if action == "add" else "Reset"
                            for action in read(root / "steps.json", ["add"])]]
    cards = []
    count = 0
    for platform, label in (("ios", "iOS Simulator"), ("macos", "macOS")):
        if platform not in results:
            continue
        path = root / platform
        data = read(path / "summary.json", {})
        devices = data.get("devicesAndConfigurations", [])
        device = devices[0]["device"] if devices else {}
        detail = " ".join((device.get("deviceName", ""), device.get("osVersion", ""))).strip()
        good = results[platform]
        status = f"{data.get('passedTests', 0)} passed" if good else "Check failed"
        images = screenshots(path / "attachments")
        count = max(count, len(images))
        frames = []
        for i, image in enumerate(images):
            src = b64encode(image.read_bytes()).decode()
            frames.append(f'<img data-frame="{i}" alt="{label}, step {i}" '
                          f'src="data:image/png;base64,{src}" {"" if i == 0 else "hidden"}>')
        msg = "Logic tests only" if good else "No screenshot captured"
        cards.append(f"""<section><header><div><h2>{label}</h2><small>{escape(detail)}</small></div>
        <b class="{'ok' if good else 'failed'}">{status}</b></header>
        <div class="stage">{''.join(frames)}<span {'' if not images else 'hidden'}>{msg if not images else 'Step unavailable'}</span></div></section>""")
    buttons = "".join(f'<button aria-pressed="{"true" if i==0 else "false"}" data-step="{i}">'
                      f'<small>{i:02}</small> {captions[i] if i < len(captions) else "Capture"}</button>'
                      for i in range(count))
    toolchain = escape((root / "toolchain.txt").read_text().splitlines()[0])
    page = TEMPLATE.replace("{{toolchain}}", toolchain).replace("{{buttons}}", buttons).replace("{{cards}}", "".join(cards))
    (root / "index.html").write_text(page)


TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Counter · Screen report</title>
<style>
*{box-sizing:border-box}body{margin:0;color:var(--foreground,#212628);font:15px/1.45 var(--font-sans,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif)}
main{max-width:980px;margin:auto}h1,h2{margin:0;line-height:1.2;letter-spacing:-.03em}h1{font-size:24px}h2{font-size:16px}
small{font:12px var(--font-mono,monospace);opacity:.74}header{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
nav{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0}button{font:inherit;font-weight:550;font-size:13px;border:1px solid var(--border,#d4d8da);padding:8px 11px;background:transparent;color:inherit;border-radius:8px;cursor:pointer}
button small{margin-right:5px;font-size:11px}button[aria-pressed=true]{background:var(--foreground,#192828);color:var(--background,#fff);border-color:transparent}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,282px),1fr));gap:18px}
section{min-width:0}section header{min-height:55px}b{font-size:12px;white-space:nowrap}b:before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:currentColor;margin-right:6px}
.ok{color:var(--success,#087357)}.failed{color:var(--destructive,#b03036)}
.stage{display:grid;place-items:center;height:460px;padding:14px;background-color:var(--secondary,#edf1f1);border-radius:var(--radius,12px);background-image:radial-gradient(#87949335 1px,transparent 1px);background-size:12px 12px}
img{max-width:100%;max-height:430px;min-width:0;border-radius:7px;box-shadow:0 6px 17px #091c2021}
[hidden]{display:none}span{opacity:.7}footer{margin-top:12px;font-size:12px;opacity:.72}
@media(min-width:1000px){body{padding:28px}}@media(max-width:600px){.stage{height:360px}img{max-height:330px}}
</style></head>
<body><main><header><h1>Counter</h1><small>{{toolchain}}</small></header>
<nav aria-label="Recorded test steps">{{buttons}}</nav>
<div class="grid">{{cards}}</div>
<footer>Recorded by XCTest. Select a step to inspect the app after that action.</footer>
</main><script>
const buttons=[...document.querySelectorAll('button')];
function show(index){
  buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  document.querySelectorAll('.stage').forEach(stage=>{
    const images=stage.querySelectorAll('img');
    images.forEach((img,i)=>img.hidden=i!==index);
    stage.querySelector('span').hidden=index<images.length;
  });
}
buttons.forEach((b,i)=>b.onclick=()=>show(i));
if(!buttons.length)document.querySelector('footer').hidden=true;
</script></body></html>"""

if __name__ == "__main__":
    generate(sys.argv[1])
