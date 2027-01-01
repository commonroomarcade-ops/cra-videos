# Daily run

## RELAUNCH, January 2027: read this first
- **Publishing is paused** while `handover.json` says `"paused": true`. Until the owner approves the new videos in chat, write, render and post nothing. The daily job just replies in one line that the relaunch is waiting for approval.
- The old videos (002 to 024, "Lights Out") are retired: taken off every page, scripts in `archive/lights-out/`. Never post them again.
- New series: **Save Me a Seat**, episodes from 101, first day 4 January 2027. Follow `STORY.md`. Short format, about 30 seconds, every video stands alone.
- **Every platform gets the same care:** the same three videos, the same cover, the same day. If one platform can't be done, say so, don't quietly skip it.
- Each video has a matching cover picture, `NNN.cover.jpg`, made from the "cover" words in the episode.
- Page artwork (banner, Facebook cover, profile picture, highlight covers) is in `brand/`. Every page uses the same set.
- Dot's 2D shorts and carousels wait for the relaunch too, then go on every platform that takes them. The dates in "Dot's 2D shorts" below are out of date.
- Where anything below still describes the old story, chapters or longer videos, this section wins.


**Which episodes post on a day:** first = 5 + 3 x (days since 2026-12-30), then the next two. 30 Dec: 005 006 007. 31 Dec: 008 009 010. 

**Pipeline:** `episodes/NNN.json` pushed to main and deployed -> Modal renders the next 3 at 02:00 UTC, checks each one, retries a failure once, and tries again at 05:00 -> the `modal` workflow publishes good ones as release `ep-NNN` (video and a contact sheet `NNN.jpg`) by about 07:00.
- Modal stops by itself when the month's estimated spend nears $28, and lowers or raises picture quality to keep each video near 29 cents.
- Fetch now: put `true` plus a comment with the time in `modal.trigger` and push.
- Render now: put `python -c "import modal; print(modal.Function.from_name('cra-videos','daily').spawn(extra=3).object_id)"` there and push. Three videos take about 25 minutes. Then fetch.
- After changing `pipeline/` or `modal_app.py`, or adding episodes, the deployed copy is stale: put `modal deploy modal_app.py` in `modal.trigger` and push. **New episodes are only rendered after a deploy.**
- Try pipeline changes away from the live volume first: `CRA_APP=cra-videos-test modal run modal_app.py::make --name NNN --quality 5`.
- Never render on GitHub's machines.

## The registry
`registry.json` is the record of every video: id, game, solution, render, file, and for each platform the post id, time, state, link and stats. Never edit it by hand. `python3 tools/registry.py` explains the commands; they need no AI:
- `sync FILES` reads saved Buffer and vidIQ results. `plan` prints exactly what to schedule and skips anything already posted. `report`, `missing` and `insights` print finished text.
- States: scripted, rendered, ready, scheduled, published, verified. Published means the service says so. Verified means the public link opened (YouTube, TikTok) or the platform reported views (Instagram, Facebook).
- One writer per file. Claude writes `registry.json` and `episodes/`. The workflows write `checks.json`, `costs.json`, `calendar.json` and `CALENDAR.md`: don't commit those.
- `calendar.json` and `CALENDAR.md` are the public feed that Dot and the website team read.

## Dot's 2D shorts
From 2 to 8 January 2027, ChatGPT Dot also posts one 2D short a day (branch `shorts-2d-1`, times in its `shorts.json`: 15:10 TikTok, 15:25 Instagram, 15:40 Facebook). They are not episodes. Never post, count, move or delete them, and always leave one of Buffer's ten slots per channel free for them.

## No repeats
`plan` never offers a video twice for a platform, but only knows what `sync` has read. So always sync fresh lists straight before planning, make each call in the plan once, and if a result is unknown treat it as posted until a new list proves otherwise. `sync` prints PROBLEM if two posts look like the same video. Each episode number is used once, ever.

## Morning steps
1. Save `list_posts` (first 40, includeMetrics true), vidIQ `vidiq_social_post_list`, and today's YouTube numbers. One paid vidIQ call a day at most (5 credits, 150 a month): Monday, Wednesday, Friday, Saturday `vidiq_get_videos_by_ids` with the newest 12 ids together; Tuesday and Thursday `vidiq_channel_analytics` by video for the last 14 days with views, averageViewDuration, averageViewPercentage, likes, comments, shares, subscribersGained; Sunday none.
2. Buffer `get_post` for yesterday's Buffer posts that have no `url` in the registry, saved to files. `sync` everything, then `plan`.
3. Look once at each new contact sheet (`gh release download ep-NNN -p NNN.jpg`): captions readable, board clear, nothing broken. Never post a broken video.
4. Buffer takes videos by asset id: call `upload_asset` once per episode with the release URL, then use that id for all three channels. Buffer holds up to 9 posts a channel, so `plan` fills three days ahead there. If this job ever fails, those posts still go out. YouTube is done on the day because vidIQ takes 3 uploads a day.
5. `sync` again with the new list, push, and use `report` for the reply.

## Writing in batches
Write only when fewer than 6 episodes after today are scripted, and then write 9 at once. Other days skip it.

## The look (rebuilt 31 December, the owner found the old one awful)
Keep all of this: full 1080x1920 at every setting but the lowest, 24 smooth pictures a second (`smooth.py` draws the in-betweens), mouths driven by the voice, big eyes that blink, brows that react, close shots, toys in the foreground, real grass, marble, sand and snow, strong key and rim light, word-by-word captions. If money is short, lower samples or render fewer videos. Never go back to a smaller picture.

## Getting better
Run `insights` on Sundays. Change nothing on fewer than 6 videos per group. One experiment at a time, in the episode as `"exp": {"name": "opening", "arm": "dare"}`:
- **Now: `opening`**, episodes 016 to 039. Alternate the arm between episodes, so both get every time slot. `line`: the hook opens on a character saying something odd, as before. `dare`: Pinky's first line challenges the viewer about today's puzzle in under 12 words, then the scene starts. Judge by watch time against the platform's usual, then keep the winner.
- What the first days suggest, not proven: "Part 2 of 3" in a caption or title loses people, so every chapter must work for a first-time viewer.

## Keep it tidy
Only files the pipeline uses belong in this repo. No test videos, drafts or notes. Never delete a published post, release or episode file.

## Writing episodes
Read STORY.md first. Every video is the next chapter of that story with a **different game**: the checker refuses a game used in the last five videos, and any set, rival, prize or opening shared by two videos on the same day.

Shape (copy episode 009): nine beats, each with `lines`: `["who","what they say","shot"]`. The shot is optional: `pinky`, `rival`, `wide`, `prize`, `board`. A character who isn't the rival in the scene needs a shot, usually `wide` or `prize`. A fourth value is the pause after the line in seconds.
- `hook` two or three quick lines. Start in the middle of something odd. `stakes` what each of them wants and why this game. `rules` one line. `threat` the rival's line, or the clue. `puzzle` one question. `reveal` answer first. `lesson` how the rival takes it. `gag` the new fact, then the turn. `cta` "Keep the lights on. Play at common room arcade dot com."
- 80 to 122 spoken words, no line over 24. Write it to be heard: contractions, interruptions, people not quite answering. Cut anything that explains a joke.
- Pads as in 009. `memory` needs `rules` 2.6 and `threat` 2.4; `cups` `rules` .9 and `threat` 1.6; `vault` `threat` 1.6.
- Title: under 60 characters, a promise or an oddity, no chapter number. Caption: one line of story, "Lights Out, chapter N.", then the question.

`look`: `theme` parlour, kitchen, night, garden, beach, snow. `foe` toaster crumbs, duck admiral, clock tock, cactus prickle, kettle steam, snowman frost, king king. `stake` cake, trophy, icecream, donut, crown, photo, key, paint, lantern, note (with `"note":"text"`): use it as the chapter's clue. `mirror` true/false, `cam` 0 to 3, `music` 0 to 3. `"blackout": true` turns the lights off before the last line. `"king_known": true` once he is on screen.

Games: `python3 tools/puzzle.py gen KIND SEED N` makes checked puzzles; paste one in with `"kind": KIND`.
- `drop` four in a row, "column N". `cups` follow the ball, "cup N". `spot` odd one out of twelve, "number N". `doors` signs that tell the truth or lie, "door N". `vault` crack the code. `ttt` noughts and crosses with a double threat, "square N". `matches` move one match. `memory` what changed in the dark, "number N". `chess` win in one move, A, B or C (needs `pip install chess`).
- With nine games and three videos a day, add a new game about once a week so it stays fresh: draughts, dominoes, a maze, scales, hangman, reversi, minesweeper and solitaire are all on the website. Add it to pipeline/games.py, tools/puzzle.py and the labels in pipeline/assemble.py, and preview it before using it.

`python3 tools/puzzle.py check` must pass before pushing. Then update "Done" in STORY.md.
Avoid: addictive, elite, genius, unbeatable, revolutionary; claims about prizes, player numbers or features the site doesn't have; real people and brands.

Previewing: bpy 4.2.0 installs with pip under Python 3.11 (`pip download bpy==4.2.0`), then `scene.py -- build/timing.json stills 1` draws eight stills. Only needed for a new set, rival or game.

The workflows also commit to this repo, so always `git pull --rebase` right before pushing.

## Who publishes
Agreed with the owner on 1 January 2027: Claude makes the videos, Dot publishes them, Codex runs the website. `handover.json` is the switch: from `dot_from`, Dot publishes on the `platforms` listed, reading `publish.json`. Claude keeps any platform not listed.
- From 4 January 2027 Dot publishes the videos on Instagram and Facebook. Claude publishes them on TikTok (Buffer) and YouTube (vidIQ). On TikTok Dot only looks after the page itself: hiding old posts, bio, picture, carousels, and account warnings.
- The owner wants YouTube in Buffer too (1 January 2027). Buffer's free plan holds 3 channels and has TikTok, Instagram and Facebook, so the owner has to swap Facebook for YouTube first. Until a YouTube channel (@playcommonarcade) shows in Buffer's `list_channels`, keep using vidIQ. Once it does, tell the owner and move `plan` and the sync over. Never post the same video through both.
- `plan` prints only what Claude should post. Never post, replace or reschedule one of Dot's: if it is missing, tell the owner.
- Dot prepares at 06:30 and checks at 22:00 UK. So each video must be finished and in `publish.json` by the evening before, and a file must not change once its day has begun.
- Dot may post directly in the apps. Buffer still lists those posts, marked "network", and `sync` recognises them by the first line of the caption, so never change a caption after it is published in the feed.

## Working with the others
Use Common Room Arcade resources only. ChatGPT runs the website from the private repo `commonroomarcade-ops/cra-staging-release` (branch `collab/cra-website`, or main once merged). Its `marketing/brief.json` lists checked game links: on Sundays compare it with `links.json` here and copy over names and public links only. Never copy anything it marks as unreleased, and never announce it. Dot makes carousels and stories, and reads `calendar.json` here.
