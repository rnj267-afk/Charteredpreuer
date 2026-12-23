# Charteredpreneur Reels
- `content/NAME.json` script (copy `what-is-charteredpreneur.json` for the format)
- `python3 tools/script_text.py NAME`, commit and push: GitHub writes `voice/NAME.mp3` and `voice/NAME.times.json`
- `python3 tools/make_reel.py NAME --stills`, then without `--stills`: writes `reels/NAME.mp4`
- `python3 tools/make_cover.py NAME` writes `covers/NAME.jpg` from "cover" in the script
- `content/published.json` lists what has been posted, so people and topics are not repeated
