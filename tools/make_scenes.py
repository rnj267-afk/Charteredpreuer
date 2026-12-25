"""Animated Reel from content/NAME.json with "theme" and "scenes" (see tools/scenes.js for scene types and their fields).
Usage: python3 tools/make_scenes.py NAME [--stills]. Writes reels/NAME.mp4, or /tmp/stills/NAME.jpg"""
import base64, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, wave
from playwright.sync_api import sync_playwright
FPS = 30; HERE = os.path.dirname(os.path.abspath(__file__))
def times(lines, al):
    full, ts = "".join(al["characters"]), al["character_start_times_seconds"]; out, pos = [], 0
    for l in lines:
        i = full.index(l, pos); pos = i + len(l); out.append(ts[i + re.match(r"(\s*\[[^\]]*\]\s*)*", l).end()])
    return out, al["character_end_times_seconds"][-1]
MOODS = {"night": (.5, [[196,233.08,293.66],[155.56,196,233.08],[233.08,293.66,349.23],[174.61,220,261.63]]), "mint": (.4, [[261.63,329.63,392],[220,261.63,329.63],[174.61,220,261.63],[196,246.94,293.66]]),
 "violet": (.3, [[220,261.63,329.63],[196,246.94,293.66],[174.61,220,261.63],[196,246.94,293.66]]), "sky": (.44, [[293.66,369.99,440],[246.94,293.66,369.99],[196,246.94,293.66],[220,277.18,329.63]]),
 "brick": (.55, [[164.81,196,246.94],[130.81,164.81,196],[196,246.94,293.66],[146.83,185,220]]), "news": (.36, [[146.83,174.61,220],[116.54,146.83,174.61],[174.61,220,261.63],[130.81,164.81,196]])}
def music(path, D, theme, hits):
    sr = 48000; n = int(sr*D); o = np.zeros(n); t = np.arange(n)/sr; b, ch = MOODS[theme]; rng = np.random.default_rng(1)
    def add(s, f, d, a, dec, h=.3):
        i = int(s*sr); m = min(int(d*sr), n-i)
        if m > 0: x = np.arange(m)/sr; o[i:i+m] += a*np.exp(-x*dec)*np.minimum(1, x/.005)*(np.sin(2*np.pi*f*x)+h*np.sin(4*np.pi*f*x))
    for k in range(int(D/b)):
        c = ch[(k//8) % 4]; s = k*b; add(s, c[[0,2,1,2][k%4]]*2, 1, .09, 6)
        if k % 8 == 0: [add(s, f, 4, .05, .7) for f in c]
        if k % 2 == 0: add(s, 55, .3, .3, 16, 0)
        i = int((s+b/2)*sr); m = min(1400, n-i)
        if m > 0: o[i:i+m] += .03*rng.standard_normal(m)*np.exp(-np.arange(m)/250)
    for s in hits:
        i = int(max(0, s-.45)*sr); m = min(int(.5*sr), n-i)
        if m > 0: x = np.arange(m)/m; z = rng.standard_normal(m); o[i:i+m] += .1*np.convolve(z, np.ones(24)/24, "same")*np.sin(np.pi*x)**2*2
    o *= np.minimum(1, (D-t)/1.5); o = np.tanh(o); o *= .75/np.abs(o).max()
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o*32767).astype("<i2").tobytes())
def shoot(a):
    html, ts, out = a
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1080, "height": 1920}); er = []; pg.on("pageerror", lambda e: er.append(str(e)))
        pg.goto("file://"+html); pg.wait_for_function("window.ready===true", timeout=20000)
        f = None if out.endswith("/") else subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-c:v","mjpeg","-framerate",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-crf","18","-preset","veryfast",out], stdin=subprocess.PIPE)
        for i, t in enumerate(ts):
            j = base64.b64decode(pg.evaluate(f"shot({t})"))
            f.stdin.write(j) if f else open(f"{out}{i}.jpg", "wb").write(j)
        if f: f.stdin.close(); assert f.wait() == 0
        b.close(); assert not er, er
    return out
def main():
    n = sys.argv[1]; c = json.load(open(f"content/{n}.json")); lines = [s["say"] for s in c["scenes"]]
    T, end = times(lines, json.load(open(f"voice/{n}.times.json"))); D = round(end+1.5, 2); c["T"] = T; d = tempfile.mkdtemp()
    im = {s["image"]: "data:image/jpeg;base64,"+base64.b64encode(open("photos/"+s["image"], "rb").read()).decode() for s in c["scenes"] if s["type"] == "photo"}
    html = d+"/p.html"; open(html, "w").write('<meta charset="utf-8"><body style="margin:0;font-family:Poppins"><b>अA</b><canvas id=c width=1080 height=1920></canvas><script>'+open(HERE+"/scenes.js").read()+f"""
const D={json.dumps(c, ensure_ascii=False)},SRC={json.dumps(im)},g=c.getContext('2d');window.shot=t=>{{g.setTransform(1,0,0,1,0,0);frame(g,D,t);return c.toDataURL('image/jpeg',.92).split(',')[1]}};
(async()=>{{for(const k in SRC){{const m=new Image();m.src=SRC[k];await m.decode();IM[k]=m}}for(const w of [500,700])await document.fonts.load(w+' 40px Poppins','अA');window.ready=true}})()</script>""")
    if "--cover" in sys.argv:  # "cover" is one scene, drawn at its finished moment
        cv = dict(c, scenes=[c["cover"]], T=[0]); h2 = d+"/c.html"; open(h2, "w").write(open(html).read().replace(json.dumps(c, ensure_ascii=False), json.dumps(cv, ensure_ascii=False)))
        shoot((h2, [c["cover"].get("t", 5)], d+"/")); os.makedirs("covers", exist_ok=True); os.replace(d+"/0.jpg", f"covers/{n}.jpg") if os.stat(d).st_dev == os.stat("covers").st_dev else subprocess.run(["cp", d+"/0.jpg", f"covers/{n}.jpg"], check=True); print("cover made"); return
    if "--stills" in sys.argv:
        shoot((html, [min((T+[D])[i+1]-.45, D-.1) for i in range(len(T))], d+"/")); os.makedirs("/tmp/stills", exist_ok=True); k = len(T)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",d+"/%d.jpg","-vf",f"scale=432:-1,tile={min(4,k)}x{-(-k//4)}","-frames:v","1",f"/tmp/stills/{n}.jpg"], check=True); print("scene starts", [round(x,1) for x in T], "length", D); return
    ts = [i/FPS for i in range(int(D*FPS))]; m = len(ts)//2
    with ProcessPoolExecutor(2) as ex: parts = list(ex.map(shoot, [(html, ts[:m], d+"/a.mp4"), (html, ts[m:], d+"/b.mp4")]))
    open(d+"/l.txt","w").write("".join(f"file {p}\n" for p in parts)); music(d+"/m.wav", D, c["theme"], T[1:]); os.makedirs("reels", exist_ok=True)
    af = f"[1:a]aresample=48000,loudnorm=I=-15:TP=-1.5,aresample=48000,apad=whole_dur={D},asplit[v][k];[2:a]volume=0.3[m];[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=400[d];[v][d]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false[a]"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",d+"/l.txt","-i",f"voice/{n}.mp3","-i",d+"/m.wav","-filter_complex",af,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-t",str(D),"-movflags","+faststart",f"reels/{n}.mp4"], check=True); print("made", D, "s")
if __name__ == "__main__": main()
