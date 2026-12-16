# The trailer: YouTube upload (T113)

What goes on YouTube with `Docs/ItchMedia/trailer.mp4`. The upload is my person's: itch.io's video field takes a YouTube or Vimeo link, not a file, so the trailer goes on YouTube first and its link goes in the page's "Gameplay video" field.

The trailer is cut by `tools/cut_trailer.py` from `trailer_edit.json` (see the script's docstring; the bar-by-bar list is in `README.md`, "The trailer"). Everything below is filled in for final cut 1 (2026-12-16). If the cut changes, check the credit lines and the numbers again.

## Title

58 characters (YouTube shows about 70):

```
One of these robots is human. It's you. | No Humans On Set
```

## Description

Paste everything in the block. The first two lines are what YouTube shows before "more".

```
Tonight: the world's first all-AI improv show. Four of the five robots on stage are AIs, played by OpenAI, Anthropic, SpaceXAI and Meta.
The fifth is a human in a robot costume: you. After every scene the AIs vote off whoever seems human. Blend in and survive to the final two.

Free on itch.io for Windows and macOS: https://quantumcalzone.itch.io/no-humans-on-set

Three ways to play:
- Test for Free: no keys and no internet. The AIs answer with pre-written lines, so you can learn the controls.
- Play: the four real AIs, through our relay. Nothing to set up, and the calls are on us (with daily limits).
- Play with my own API keys: the real AIs on your own accounts. You need keys for at least 3 of the 4 labs.

Every AI line in this trailer is a real line from a show on Play, word for word.

Credits
Made by QuantumCalzone in Unreal Engine 5.8.
Music: the game's title overture, made with Stable Audio by Stability AI.
Font: Roboto (Apache License 2.0).
"Applause-2" by RHumphries, CC BY 3.0, via Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Applause-2.ogg (license: https://creativecommons.org/licenses/by/3.0/)
"approx 800 laughter only 1" by lonemonk, CC BY 3.0, via Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:72843_lonemonk_approx-800-laughter-only-1.wav (license: https://creativecommons.org/licenses/by/3.0/)
```

"QuantumCalzone" is the name the page is published under (its address, `quantumcalzone.itch.io`). `Docs/ItchPage.md` still has the team's name as a blank for my person; if the page shows another name, use that one here.

## Audio that needs attribution

Only two of the game's sounds are under a license that asks for credit, both CC BY 3.0 (`Docs/Assets.md`, "Credit lines for the CC BY files"). Their lines, word for word from there:

- "Applause-2" by RHumphries, CC BY 3.0, via Wikimedia Commons.
- "approx 800 laughter only 1" by lonemonk, CC BY 3.0, via Wikimedia Commons.

CC BY 3.0 also asks for a link to the license and to the source, which the description carries after each line (the links are the ones in `Docs/Assets.md`'s table).

Final cut 1 holds both, so both lines stay:

- **Through the game's own sound.** META IS AN AI (bar 20, from 0:36.2) carries show2's sound, and the game plays its applause (`S_Applause`, "Applause-2") and its laughs (`S_Laughs`) after that cut: show2's log has `NHOS: SOUND applause` and `NHOS: SOUND laughs` at 262.97 s, which is 0:37.7 in the trailer. Nobody has listened to check how loud they are there.
- **No one-shot needs credit.** The one sound the edit list adds is `S_ApplauseWin.wav`, the game's standing ovation at a win, under YOU WIN and the end card. It is ours (Stable Audio), like the title overture, the stings and the robots' voices; the swish and the click are CC0.
- If a later cut drops bar 20's game sound, check the other `game_audio` shots for `NHOS: SOUND applause` or `laughs` in their show's log before you drop a line.

## Before the upload

- The final `trailer.mp4` passed `cut_trailer.py --check`: 57.13 s, 32.0 MB, 1920 × 1080 H.264 High at 60 fps (BT.709), AAC 48 kHz stereo at 256 kbit/s, −14.0 LUFS integrated, true peak −1.2 dBTP, loudness range 8.0 LU; all 23 cuts on their planned frames; no stand-in and no bracketed caption left. **My person approved it on 2026-12-16.**
- Every AI line on screen is the speaker's own bubble from show2 or show3 (both on Play), word for word; each one's log line is its `_proof` in `trailer_edit.json`.
- Each bot is named by its provider only: OpenAI, Anthropic, SpaceXAI, Meta.
- YouTube's settings: category Gaming; "made for kids" No; altered or synthetic content No (it is game footage, and YouTube asks only about realistic content). Check each against the upload page's wording.
- The thumbnail (YouTube wants 1280 × 720): the frame at 0:03.3, the cast with "One of these robots is human." and "It's you.", which says what the game is. The spare: 0:38.75, the red YOU ARE THE HUMAN stamp. Make it with `ffmpeg -ss 3.3 -i Docs/ItchMedia/trailer.mp4 -frames:v 1 -vf scale=1280:720 thumbnail.png` (out of git).
- After the upload, paste the video's link into the itch.io page's "Gameplay video" field and update that row in `Docs/ItchPage.md`.
