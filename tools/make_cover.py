"""Build covers/NAME.jpg from "cover" in content/NAME.json: {"kicker": "...", "lines": ["...", ...], "accent": index of the highlighted line}
Usage: python3 tools/make_cover.py NAME. Text stays inside the middle 1080x1350 that the profile grid shows."""
import json, os, sys
from html import escape
from playwright.sync_api import sync_playwright
n = sys.argv[1]; c = json.load(open(f"content/{n}.json"))["cover"]
L = "".join(f'<div class="l {"y" if i == c.get("accent") else ""}"><span>{escape(x)}</span></div>' for i, x in enumerate(c["lines"]))
html = f'''<!DOCTYPE html><meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1920px;background:#10231d;color:#f4efe2;font-family:Poppins;position:relative;overflow:hidden}}
#k{{position:absolute;left:90px;top:400px;font-size:50px;font-weight:500}}
#t{{position:absolute;left:90px;width:900px;top:500px;height:760px;display:flex;flex-direction:column;justify-content:center}}
.l{{font-weight:700;line-height:1.3;white-space:nowrap}}.y{{color:#10231d}}.y span{{background:#f5b52e;padding:0 24px;margin-left:-24px}}
#b{{position:absolute;left:90px;right:90px;top:1330px;border-top:6px solid #f5b52e;padding-top:34px;font-size:56px;font-weight:700;letter-spacing:-2px;display:flex;justify-content:space-between;align-items:center}}
svg{{width:84px;height:84px}}path{{fill:none;stroke:#f5b52e;stroke-width:9;stroke-linecap:round;stroke-linejoin:round}}</style>
<div id="k">{escape(c["kicker"])}</div><div id="t">{L}</div><div id="b">Charteredpreneur<svg viewBox="0 0 64 64"><path d="M10 34 L26 50 L56 14"/></svg></div>
<script>document.fonts.ready.then(()=>{{const l=[...document.querySelectorAll('.l')];let s=190;
const f=()=>l.forEach(x=>x.style.fontSize=s+'px');f();while(s>60&&(l.some(x=>x.firstChild.getBoundingClientRect().width>890)||l.reduce((a,x)=>a+x.offsetHeight,0)>750)){{s-=2;f()}}document.title='ok'+s}})</script>'''
os.makedirs("covers", exist_ok=True); p = os.path.abspath(f"/tmp/cover-{n}.html"); open(p, "w").write(html)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
    g = b.new_page(viewport={"width": 1080, "height": 1920}); g.goto("file://" + p); g.wait_for_function("document.title.startsWith('ok')")
    g.screenshot(path=f"covers/{n}.jpg", type="jpeg", quality=93); print("made", f"covers/{n}.jpg", g.title()); b.close()
