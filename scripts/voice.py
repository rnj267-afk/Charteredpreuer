"""Turn each voice/NAME.txt without a voice/NAME.mp3 into speech in the owner's cloned voice."""
import base64, json, os, pathlib, urllib.request, urllib.error
KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
WANT = "rahul myself"
API = "https://api.elevenlabs.io"
D = pathlib.Path("voice")

def call(path, body=None):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                               headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    return urllib.request.urlopen(r, timeout=180).read()

def main():
    if not KEY:
        return "NO_SECRET: ELEVENLABS_API_KEY is not set in repository secrets"
    step = "list voices"
    try:
        voices = json.loads(call("/v1/voices"))["voices"]
        mine = [v for v in voices if v.get("category") in ("cloned", "professional")]
        exact = [v for v in mine if v["name"].strip().lower() == WANT]
        near = [v for v in mine if "rahul" in v["name"].lower()]
        pick = exact or near
        if len(pick) != 1:
            return f"VOICE_NOT_CLEAR: {len(mine)} cloned voices, {len(pick)} match the name"
        step = "list models"
        try:
            ids = [m["model_id"] for m in json.loads(call("/v1/models")) if m.get("can_do_text_to_speech")]
        except urllib.error.HTTPError:
            ids = []
        v4 = [m for m in ids if "v4" in m and "flash" not in m and "turbo" not in m]
        model = v4[0] if v4 else "eleven_multilingual_v2"
        step = "text to speech with " + model
        made = []
        for t in sorted(D.glob("*.txt")):
            out = t.with_suffix(".mp3")
            if t.name == "status.txt" or out.exists():
                continue
            r = json.loads(call(f"/v1/text-to-speech/{pick[0]['voice_id']}/with-timestamps?output_format=mp3_44100_128",
                                {"text": t.read_text().strip(), "model_id": model,
                                 "voice_settings": {"stability": 0.5, "similarity_boost": 1.0}}))
            out.write_bytes(base64.b64decode(r["audio_base64"]))
            t.with_suffix(".times.json").write_text(json.dumps(r.get("alignment"), ensure_ascii=False))
            made.append(out.name)
        return f"OK: model {model}; made {', '.join(made) or 'nothing new'}"
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read()).get("detail", {})
            why = f"{d.get('status') or d.get('code')}: {str(d.get('message', '')).replace(KEY, '***')[:200]}" if isinstance(d, dict) else ""
        except Exception:
            why = ""
        return f"ERROR: {step}: HTTP {e.code} {why}"

s = main()
print(s)
(D / "status.md").write_text(f"{s}\nrun {os.environ.get('GITHUB_RUN_ID')} attempt {os.environ.get('GITHUB_RUN_ATTEMPT')}\n")
