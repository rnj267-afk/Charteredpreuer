"""Build reels/NAME.mp4 from content/NAME.json, voice/NAME.mp3 and voice/NAME.times.json.
Usage: python3 tools/make_reel.py NAME [--stills]   (needs playwright, Chrome, ffmpeg, numpy, Poppins)"""
import json, os, re, subprocess, sys, tempfile, wave
from concurrent.futures import ProcessPoolExecutor
from html import escape
import numpy as np
from playwright.sync_api import sync_playwright
FPS = 30

def starts(c, al):
    """Start time of every spoken line, in order, from the character timings (tags are skipped)."""
    lines = [h["say"] for h in c["hook"]] + [c["title_say"]] + [r["say"] for r in c["rows"]] + [c["end"]["say"], c["end"]["cta_say"]]
    full, ts = "".join(al["characters"]), al["character_start_times_seconds"]
    out, pos = [], 0
    for l in lines:
        i = full.index(l, pos); pos = i + len(l)
        m = re.match(r"(\s*\[[^\]]*\]\s*)*", l)
        out.append(ts[i + m.end()])
    return out, al["character_end_times_seconds"][-1]

def page(c, T, end):
    h, r = len(c["hook"]), len(c["rows"])
    th, tt, tr, te, tc = T[:h], T[h], T[h+1:h+1+r], T[-2], T[-1]
    hi = c["lang"] == "hi"
    ls, lh = ("0", "1.32") if hi else ("-3px", "1.1")
    hook = "".join(f'<div class="big {"y" if x.get("accent") else ""}" id="h{i}">{escape(x["text"])}</div>' for i, x in enumerate(c["hook"]))
    rows = "".join(f'<div class="row" id="r{i}"><span class="no">{i+1}</span><span>{escape(x["text"])}</span><svg class="tick" viewBox="0 0 64 64"><path id="t{i}" d="M10 34 L26 50 L56 14"/></svg></div>' for i, x in enumerate(c["rows"]))
    sub = "".join(f'<div class="p" id="p{i}">{escape(x)}</div>' for i, x in enumerate(c["end"]["sub"]))
    return f'''<!DOCTYPE html><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}body{{width:1080px;height:1920px;overflow:hidden;background:#10231d;font-family:Poppins;color:#f4efe2}}
.s{{position:absolute;inset:0;padding:300px 130px 0 90px}}.big{{font-weight:700;font-size:118px;line-height:{lh};letter-spacing:{ls};margin-bottom:80px}}.y{{color:#f5b52e}}
#s1{{padding-top:500px}}#s2{{background:#f4efe2;color:#10231d}}#s2 h1{{font-size:92px;line-height:{lh};letter-spacing:{ls}}}
#rows{{margin-top:56px;border-top:6px solid #10231d}}.row{{position:relative;height:150px;border-bottom:3px solid #c9c1aa;display:flex;align-items:center;font-size:58px;font-weight:500}}
.no{{width:90px;font-size:36px;color:#7a7664}}.tick{{position:absolute;right:0;width:64px;height:64px}}.tick path{{fill:none;stroke:#1d7a55;stroke-width:9;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:70}}
#s3{{background:#f5b52e;color:#10231d;padding-top:400px}}#s3 h1{{font-size:96px;line-height:{lh};letter-spacing:{ls}}}#bar{{height:10px;background:#10231d;margin:40px 0 44px}}
.p{{font-size:60px;line-height:1.35;font-weight:500;margin-bottom:22px}}#cta{{display:inline-block;margin-top:70px;background:#10231d;color:#f4efe2;font-size:52px;font-weight:700;padding:28px 54px;border-radius:14px}}
#brand{{margin-top:56px;font-size:60px;font-weight:700;letter-spacing:-2px}}</style>
<div class="s" id="s1">{hook}</div><div class="s" id="s2"><h1>{"<br>".join(map(escape, c["title"]))}</h1><div id="rows">{rows}</div></div>
<div class="s" id="s3"><h1 id="top">{escape(c["end"]["top"])}</h1><div id="bar"></div>{sub}<div id="cta">{escape(c["end"]["cta"])}</div><div id="brand">Charteredpreneur</div></div>
<script>const H={th},R={tr},TT={tt},TE={te},TC={tc},NP={len(c["end"]["sub"])};
const $=i=>document.getElementById(i),e=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),4),p=(t,a,d)=>e((t-a)/d);
function up(i,k,y=60){{$(i).style.opacity=k;$(i).style.transform=`translateY(${{(1-k)*y}}px)`}}
function slide(i,k){{$(i).style.opacity=k>0?1:0;$(i).style.transform=`translateY(${{(1-k)*1920}}px)`}}
window.seek=t=>{{H.forEach((a,i)=>up('h'+i,p(t,i?a-.1:-.2,.5)));slide('s2',p(t,TT-.35,.6));
R.forEach((a,i)=>{{up('r'+i,p(t,a-.1,.45),40);$('t'+i).style.strokeDashoffset=70*(1-p(t,a+.35,.4));$('t'+i).style.opacity=t>a+.35?1:0}});
slide('s3',p(t,TE-.35,.6));up('top',p(t,TE-.1,.5));$('bar').style.width=p(t,TE+.2,.8)*860+'px';
for(let i=0;i<NP;i++)up('p'+i,p(t,TE+.2+i*Math.min(1.6,(TC-TE)/(NP+.4)),.5));up('cta',p(t,TC-.1,.5));up('brand',p(t,TC+.5,.5))}};seek(0)</script>'''

def music(path, D, ticks):
    sr = 48000; n = int(sr * D); o = np.zeros(n); t = np.arange(n) / sr
    ch = [[220, 261.63, 329.63], [174.61, 220, 261.63], [261.63, 329.63, 392], [196, 246.94, 293.66]]
    def add(s, f, d, a, dec):
        i = int(s * sr); m = min(int(d * sr), n - i)
        if m > 0:
            x = np.arange(m) / sr
            o[i:i+m] += a * np.exp(-x * dec) * np.minimum(1, x / .005) * (np.sin(2*np.pi*f*x) + .3*np.sin(4*np.pi*f*x))
    for k in range(int(D / .475)):
        c = ch[(k // 4) % 4]; s = k * .475; add(s, c[k % 3] * 2, 1.2, .11, 5)
        if k % 4 == 0:
            for f in c: add(s, f, 2.2, .06, 1.2)
            add(s, c[0] / 2, 1.8, .2, 2)
    for s in ticks: add(s, 1318.5, .4, .1, 14)
    o *= np.minimum(1, (D - t) / 1.5); o = np.tanh(o); o *= .75 / np.abs(o).max()
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o * 32767).astype("<i2").tobytes())

def film(a):
    html, times, out = a
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.goto("file://" + html); pg.evaluate("document.fonts.ready")
        if out.endswith(".jpg"):
            bad = pg.evaluate("[...document.querySelectorAll('.big,h1,.p,.row span,#cta,#brand')].filter(x=>x.scrollWidth>x.clientWidth+1&&x.clientWidth||x.offsetLeft+x.offsetWidth>1000).map(x=>x.textContent)")
            print("too wide:", bad)
            for i, t in enumerate(times): pg.evaluate(f"seek({t})"); pg.screenshot(path=out.replace(".jpg", f"{i}.jpg"), type="jpeg", quality=92)
        else:
            f = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-c:v","mjpeg","-framerate",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-crf","18","-preset","veryfast",out], stdin=subprocess.PIPE)
            for t in times: pg.evaluate(f"seek({t})"); f.stdin.write(pg.screenshot(type="jpeg", quality=92))
            f.stdin.close(); assert f.wait() == 0
        b.close()
    return out

def main():
    name = sys.argv[1]; c = json.load(open(f"content/{name}.json"))
    T, end = starts(c, json.load(open(f"voice/{name}.times.json"))); D = round(end + 1.6, 2); d = tempfile.mkdtemp()
    html = d + "/p.html"; open(html, "w").write(page(c, T, end))
    h, r = len(c["hook"]), len(c["rows"])
    if "--stills" in sys.argv:
        film((html, [T[h]-.5, T[-2]-.5, D-.2], f"{d}/s.jpg"))
        os.makedirs("/tmp/stills", exist_ok=True)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",d+"/s0.jpg","-i",d+"/s1.jpg","-i",d+"/s2.jpg","-filter_complex","hstack=3,scale=1620:-1",f"/tmp/stills/{name}.jpg"], check=True); return
    ts = [i / FPS for i in range(int(D * FPS))]; m = len(ts) // 2
    with ProcessPoolExecutor(2) as ex: parts = list(ex.map(film, [(html, ts[:m], d+"/1.mp4"), (html, ts[m:], d+"/2.mp4")]))
    open(d+"/l.txt", "w").write("".join(f"file {p}\n" for p in parts)); music(d+"/m.wav", D, [x+.4 for x in T[h+1:h+1+r]])
    af = f"[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5,aresample=48000,apad=whole_dur={D},asplit[v][k];[2:a]volume=0.32[m];[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=400[d];[v][d]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false[a]"
    os.makedirs("reels", exist_ok=True)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",d+"/l.txt","-i",f"voice/{name}.mp3","-i",d+"/m.wav","-filter_complex",af,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-t",str(D),"-movflags","+faststart",f"reels/{name}.mp4"], check=True)
    print("made", f"reels/{name}.mp4", D, "s")
if __name__ == "__main__": main()
