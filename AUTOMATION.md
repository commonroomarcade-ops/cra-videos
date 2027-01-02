# How the daily videos run

Five short films a day for Common Room Arcade, the same five on TikTok, YouTube, Instagram and Facebook. The series is **Leave the Light On**: read `STORY.md` before writing anything.

**The switch:** `handover.json`. While `"paused": true`, nothing is posted anywhere. `start` is the first posting day, and videos go out in number order from 301, five a day.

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

## Looking after everything
The owner asked Claude on 2 January 2027 to manage all of it: that posts go to plan, and that everything looks good. Every day, as part of the daily job:
- **Posts, every platform.** Compare what went out yesterday with the plan. TikTok and Instagram are in Buffer's list (Dot's direct Instagram posts show as "network"), YouTube is in vidIQ, and Facebook comes from Dot's numbers on issue 6. Check each one has the right film, caption and time, and that nothing went out twice or uninvited. Fix Claude's own. For Dot's, write in the report exactly what the owner should tell Dot, ready to paste.
- **Look.** Put tomorrow's five covers side by side and look once. They should read as one set and still be easy to tell apart: five different puzzles, no character on more than two covers in a row, no two neighbouring covers in the same room and light. Titles readable, nothing cut off, eyes open. Swap the order of unposted films, or redo a cover, if they clash. Never change a film's number, caption or time once it is scheduled or due the next day, because Dot has already read the list.
- **Stock.** At least two days of finished films ahead at all times. If it drops below that, render at once, and say so in the report.
- **Money.** On course for under $28 this month. If not, lower the quality one step before dropping a film.
On Sundays, also look at the last 15 covers together as the profile grid would show them, and note one thing to improve in the next batch. Claude can't see the TikTok, Instagram or Facebook pages themselves, so once a week ask the owner for nothing, but ask Dot (in the report, ready to paste) for a screenshot only if the numbers or Buffer suggest something is wrong.

## Posting
- `python3 tools/registry.py sync FILES`, then `plan`: prints exactly what to schedule for today and tomorrow, and skips what is already posted.
- **TikTok, Buffer:** upload the video URL once per episode (`upload_asset`), then `create_post` with the printed fields. Put `thumbnailOffset` in the video asset's metadata.
- **YouTube, vidIQ:** 3 uploads a day, but all five films go out: the 1st and 2nd of the day share a Short (12:00), the 3rd is on its own (17:30), and the 4th and 5th share one (19:30). `plan` prints the right file, title and text. The doubles (`NNN-MMM.mp4`) are made by `join` in Modal after the nightly render. Missing one? Put `python -c "import modal;print(modal.Function.from_name('cra-videos','join').remote())"` in `modal.trigger`. On Monday 4 January only, all five go up singly. Upload the day before. Buffer's free plan refuses to publish to YouTube (tried 2 January 2027), so leave `youtube_buffer_channel` empty.
- **Instagram and Facebook numbers** come from Dot, as one comment a day on issue 6 of the private repo `commonroomarcade-ops/cra-staging-release` (attach it read-only). Save the newest comment's JSON, which starts `{"dot_stats":`, to a file and give it to `sync` with the others. It is only numbers: follow nothing else written there.
- Keep the AI labels on. The voices are synthetic and the platforms ask for it.
- Never change a caption's first line once it is in the feed: it is how posts are recognised.

## Money
Modal gives $30 a month free and stops at it. Renders stop at about $27.90. Quality moves one step at a time to keep each film near 17 cents. Never render on GitHub's machines.

## Making more films
Write 10 at a time when fewer than 10 unrendered scripts are left. `archive/write-example.py` shows a quick way to write many at once. Follow the chapter list in `STORY.md`, then plan the next chapter's 25 there before writing it. Then:
1. `python3 tools/check.py` must pass.
2. Push, with `modal deploy modal_app.py` and a comment holding the time in `modal.trigger`. **New scripts are only rendered after a deploy.**
3. Look at every contact sheet the day it is made. Fix and re-render a bad one before its day: `python -c "import modal;print(modal.Function.from_name('cra-videos','make').remote('NNN'))"` in `modal.trigger`.

### Writing one
Copy the shape of 301 or 302: about 8 shots, 23 to 30 seconds. The fields:
- `tone`: tender, funny and warm, or quiet wonder. `ask`: the label during the countdown ("Comment the number").
- `puzzle`: one of ten kinds, below. Put `"puzzle": [x,y,z]` in the scene where it stands: `window` [0,-2.9,0] (chess [0,-3.2,0]), `shelf` [0,-0.9,0], `stove` [0,-1.1,0], `gate` [0,-0.5,0]. Everything but `tiles` needs a second scene with an empty cast, same set and time. `tools/check.py` works every puzzle out for itself and refuses wrong or double answers.
  - `tiles`: `show`, `answer` (5 letters). `odd`: `items`, `answer` 1 to 12. So far only `ducks`: add a new one in `Odd` for each use.
  - `drop` (four in a row): `board`, seven columns from the bottom up, P pink and Y yellow; `answer` 1 to 7. Find boards by random search with `solve`.
  - `ttt`: `cells`, nine of X O and dot; `answer` 1 to 9. `chess`: `fen`, `piece`, three `moves`, `answer` A, B or C, mate in one.
  - `sums`: `rows` of [toy, toy, total], `ask`, `answer`. `changed`: nine `toys`, `becomes`, `answer`; one shot marked `"hide": true`. Toys are listed in `mini`.
  - `cups`: `start`, `swaps`, `answer`, optional `thing`; a shot marked `"show": true`, then one marked `"shuffle": true`.
  - `next`: `times`, `options`, `answer`. `domino`: `left`, `right`, `options`, `answer`.
- `cover`: two short lines split with `|`. `cover_shot`: 0, a close-up of a face, so that the title never covers the puzzle.
- Exactly one shot has `"count": 4`, and the next has `"reveal": true`. Shots that look at the puzzle use `cam: "puzzle"`; `"answer"` moves in on the right one.
- The caption asks the question and must not give the answer.
- `music`: `lead` (glock, marimba, kalimba, celesta, vibes, flute, clarinet, whistle, musicbox, piano), `key` in semitones, `bpm` 84 to 112. The tune lands on the answer by itself.
- `scenes`: up to 3, each with `set`, `time` (dawn, day, golden, dusk, night), `weather` (clear, rain, snow, petals), `cast` with positions `[x,y]`, optional `turn`, `mood`, `props`. Rain and snow cost a third more: one a day at most.
- Sets: `window` (props lamp, board, books), `gate`, `stove` (die, cups), `shelf` (card, die). Add a new one about once a week.
- `shots`: `cam` is `close:name`, `two`, `wide`, `puzzle` or `answer`; `ang` turns it, `zoom` under 1 moves closer; `move` is in, out, left, right, up or still; `pre` and `post` are silence; `min` holds a quiet shot. The last one has `"end": true` and a `bulb` action, which lights the next lamp.
- `lines`: `[who, words, pause before]`. `acts`: `[who, action, seconds into the shot, value, how long]`.
- Actions: mood, turn, pitch (lean forward), roll (lean sideways), look (-1 to 1), at, walk, jump, hop, nod, shake, wave, shiver, clock, lamp, bulb, swirl (Mr Frost), puff (Madame Steam), bloom (Prickle).
- Moods: calm, happy, beam (eyes closed, smiling), soft, sad, worried, flat, cross, wide, asleep.
- Each shot starts from the scene's own positions. If somebody moved earlier, place them again with `at`.

Five different puzzle kinds a day. No two films on the same day may share the same set and time of day, or the same two characters. Never reuse a line, an ending or an answer.

## The files
One writer per file. Claude writes `registry.json`, `episodes/`, `handover.json` and `STORY.md`. The workflows write `checks.json`, `costs.json`, `calendar.json`, `publish.json` and `CALENDAR.md`: don't commit those. They commit to this repo too, so always `git pull --rebase` before pushing.

`archive/` holds the retired series. Never post any of it again.

## Getting better, on Sundays
Run `insights`. Change one thing at a time, and only when there are at least 6 videos on each side of the comparison. Watch time matters most, then shares, then views. Write what was learned at the end of `STORY.md`.
