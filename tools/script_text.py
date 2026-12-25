"""Write voice/NAME.txt from content/NAME.json: python3 tools/script_text.py NAME"""
import json, sys
def says(c):
    if "scenes" in c: return [x["say"] for x in c["scenes"]]
    e = c["end"]
    return [h["say"] for h in c["hook"]] + [c["title_say"]] + [r["say"] for r in c["rows"]] + [e["say"], e["cta_say"]]
if __name__ == "__main__":
    n = sys.argv[1]
    open(f"voice/{n}.txt", "w").write(" ".join(says(json.load(open(f"content/{n}.json")))) + "\n")
