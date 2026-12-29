# Charteredpreneur Reels
- `content/NAME.json` script (copy `what-is-charteredpreneur.json` for the format)
- `python3 tools/script_text.py NAME`, commit and push: GitHub writes `voice/NAME.mp3` and `voice/NAME.times.json`
- `python3 tools/make_reel.py NAME --stills`, then without `--stills`: writes `reels/NAME.mp4`
- `python3 tools/make_cover.py NAME` writes `covers/NAME.jpg` from "cover" in the script
- `content/published.json` lists what has been posted, so people and topics are not repeated

## English Reels must sound Indian, not American
Rahul's rule. In English scripts, keep the on-screen text in English, but write every "say" line as English words in Devanagari letters
(see `virtual-cfo-en-b.json`). Do not write "say" lines in Latin letters.

## Style (Rahul, 25 December 2026): every Reel must look different
- Do NOT use the old checklist style (`make_reel.py`, `make_cover.py`). Use `tools/make_scenes.py NAME`, with `--stills` to check frames in `/tmp/stills/NAME.jpg` and `--cover` to write `covers/NAME.jpg`.
- A script has `lang`, `theme`, `scenes` (each with `type`, `say` and its own fields) and `cover` (one scene). Example: `birla-story-animated.json`. Scene types and fields are explained in `tools/scenes.js`.
- Look at the last 3 entries in `published.json` and pick a different theme and a different mix and order of scenes each time. Add a new scene type when a topic deserves its own picture.
- Keep only the brand name at the top the same.
- Photos: use the `photo` scene with files in `photos/`. Only photos Rahul supplied; `photos/list.json` says what each shows. Never download photos of people from the web.

## Language (Rahul, 27 December 2026)
- Alternate: one Reel in Hinglish, the next in English. The language of the last entry in `published.json` decides. After the Hindi Reel of 27 December, the next one is English.
- An English Reel is fully English: spoken words, on-screen text, cover and caption, with no Hindi words or sentences. Only the "say" lines are spelled in Devanagari letters, to keep Rahul's Indian accent.
- Every "Hindi" Reel is Hinglish: everyday spoken Hindi mixed freely with common English words (business, loan, profit, balance sheet), never formal or bookish Hindi. This covers voice, on-screen text, cover and caption. Log it as "Hinglish" in `published.json`; older "Hindi" entries count as Hinglish.

## Ending (Rahul, 28 December 2026)
- Every Reel ends by asking viewers to send it to a budding chartered accountant (CA student) or a professional working in a job, along with the takeaway and the follow line. Say it in the voice, show it short on the closing card, and repeat it in the caption.
- English example: "Send this to a budding CA, or a friend in a job." Hinglish example: "इसे किसी CA student या job करने वाले दोस्त को भेजिए।" Vary the words, and pick the group that suits the topic. Keep the whole Reel within about 40 seconds.

## What the numbers say (29 December 2026)
- 61 to 86% of viewers swiped away in the first 3 seconds and average watch time was 3 to 8 seconds. So: the hook must be moving and readable in the first frame, no slow title, and 20 to 30 seconds in total.
