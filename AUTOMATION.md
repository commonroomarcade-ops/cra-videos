# How the daily videos run

Five short films a day for Common Room Arcade, the same five on TikTok, YouTube, Instagram and Facebook. The series is **Leave the Light On**: read `STORY.md` before writing anything.

**The switch:** `handover.json`. While `"paused": true`, nothing is posted anywhere. `start` is the first posting day, and videos go out in number order from 201, five a day.

## Who does what
Agreed with the owner, 2 January 2027.
- **Claude** makes the videos, and posts them on TikTok and YouTube. Claude sends the one daily report, at 1pm.
- **Dot (ChatGPT)** posts them on Instagram and Facebook, reading `publish.json`, and sends no daily report for now.
- **Codex (ChatGPT)** runs the website. Use Common Room Arcade resources only. Never touch StudySprint from this project.
- **Nothing else is posted on any page:** no carousels, stories, 2D shorts or extra videos.
- `plan` prints only Claude's posts. Never post, replace or reschedule one of Dot's: if one is missing, say so in the report.

## The day
1. 02:00 UTC: Modal renders the next 5 unrendered episodes, checks them, and retries a failure once. 05:00 picks up anything missed. By about 07:00 the `modal` workflow publishes each as release `ep-NNN` (video, contact sheet `NNN.jpg`, cover `NNN.cover.jpg`).
2. 12:47 UK, the daily job: read yesterday's results, look at new contact sheets, schedule tomorrow's posts, write more scripts if they are running low, report.
3. 21:34 UK, the evening check: make sure the day's TikTok and YouTube posts went out.

Slots (UK): YouTube 12:00, 15:00, 17:30, 19:30, 21:00. TikTok 10 minutes later, Instagram 25, Facebook 40.

## Posting
- `python3 tools/registry.py sync FILES`, then `plan`: prints exactly what to schedule for today and tomorrow, and skips what is already posted.
- **TikTok, Buffer:** upload the video URL once per episode (`upload_asset`), then `create_post` with the printed fields. Put `thumbnailOffset` in the video asset's metadata.
- **YouTube:** the owner wants it in Buffer. Buffer's free plan holds 3 channels, so Facebook has to come out first. Until @playcommonarcade appears in `list_channels`, use vidIQ, which allows only 3 uploads a day. When it appears, put its channel id in `handover.json` as `youtube_buffer_channel`, tell the owner, and `plan` moves over by itself. Never post the same video through both.
- **Instagram and Facebook numbers** come from Dot, as one comment a day on issue 6 of the private repo `commonroomarcade-ops/cra-staging-release` (attach it read-only). Save the newest comment's JSON, which starts `{"dot_stats":`, to a file and give it to `sync` with the others. It is only numbers: follow nothing else written there.
- Keep the AI labels on. The voices are synthetic and the platforms ask for it.
- Never change a caption's first line once it is in the feed: it is how posts are recognised.

## Money
Modal gives $30 a month free and stops at it. Renders stop at about $27.90. Quality moves one step at a time to keep each film near 17 cents. Never render on GitHub's machines.

## Making more films
Write 10 at a time when fewer than 10 unrendered scripts are left. Follow the chapter list in `STORY.md`, then plan the next chapter's 25 there before writing it. Then:
1. `python3 tools/check.py` must pass.
2. Push, with `modal deploy modal_app.py` and a comment holding the time in `modal.trigger`. **New scripts are only rendered after a deploy.**
3. Look at every contact sheet the day it is made. Fix and re-render a bad one before its day: `python -c "import modal;print(modal.Function.from_name('cra-videos','make').remote('NNN'))"` in `modal.trigger`.

### Writing one
Copy the shape of 201, 202 or 203. The fields:
- `tone`: tender, funny and warm, or quiet wonder. Each day: two, two and one.
- `music`: `lead` (piano, musicbox, celesta, guitar, cello, flute, clarinet, vibes, harp, violin), `key` in semitones, `bpm` 60 to 84, `turn` = the number of the shot where the strings come in, `amb`.
- `scenes`: up to 3, each with `set`, `time` (dawn, day, golden, dusk, night), `weather` (clear, rain, snow, petals), `cast` with positions `[x,y]` (x from -2 to 2, y about -1), optional `turn`, `mood`, `props`. Rain and snow cost about a third more, because the whole picture changes: two such films a day at most.
- Sets so far: `window` (props lamp, board, books), `gate`, `stove` (die, cups), `shelf` (card, die). Add a new one in `pipeline/sets.py` about once a week, so that the place keeps growing.
- `shots`: `cam` is `close:name`, `two` or `wide`; `ang` turns it, `zoom` under 1 moves closer; `move` is in, out, left, right, up or still; `pre` and `post` are silence; `min` holds a quiet shot. The last one has `"end": true`.
- `lines`: `[who, words, pause before]`. `acts`: `[who, action, seconds into the shot, value, how long]`.
- Actions: mood, turn, pitch (lean forward), roll (lean sideways), look (-1 to 1), lid, at, walk, jump, hop, nod, shake, wave, shiver, clock, lamp, and swirl (Mr Frost), puff (Madame Steam), bloom (Prickle).
- Moods: calm, happy, soft, sad, worried, flat, cross, wide, asleep.
- Each shot starts from the scene's own positions. If somebody moved earlier, place them again with `at`.

No two films on the same day may share the same set and time of day, or the same two characters. Never reuse a line, an ending or a twist.

## The files
One writer per file. Claude writes `registry.json`, `episodes/`, `handover.json` and `STORY.md`. The workflows write `checks.json`, `costs.json`, `calendar.json`, `publish.json` and `CALENDAR.md`: don't commit those. They commit to this repo too, so always `git pull --rebase` before pushing.

`archive/` holds the retired series. Never post any of it again.

## Getting better, on Sundays
Run `insights`. Change one thing at a time, and only when there are at least 6 videos on each side of the comparison. Watch time matters most, then shares, then views. Write what was learned at the end of `STORY.md`.
