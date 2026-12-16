# itch.io media

What the itch.io page uploads: the cover, the banner, five screenshots and the trailer, and how each was made. The cover, the screenshots and the trailer are from T113 (2026-12-16) and show the game as it is now; the banner is still cut from the jam's key art.

## The cover

![The cover](cover.png)

`cover.png` is the page's cover image at itch.io's size, 630 × 500. `cover_full.png` is the same picture at 2520 × 2000, for a sharper upload (itch.io takes any size at the 1.26 : 1 shape and scales it down).

Since 2026-12-16 it is T113's candidate D, "Caught in the spotlight", with the hook line "You're the only human.": my person's pick that day. The cardboard box stands scared in the middle under a spotlight, with OpenAI and SpaceXAI big at the frame's edges, turned on it. It is a render of the game's own stage and robots, staged at run time, with no generated image and no paint-over; `tools/cover_layout.py` sets the name and the hook line. How it was shot, tested in itch.io's real grids and how to make it again is under "T113" > "The cover" below. Looked at 315 × 250 on 2026-12-16: the box's face, the two accusers, the hook line and the name all read.

### The jam's cover (key art)

`cover_art/cover_full.png` (1129 × 896) is the cover the page had from the jam until T113. It is key art, not a frame from the game: the five robots from the concept art in `Docs/BotArt/` on a red-curtained stage, left to right OpenAI, Meta, You, Anthropic and SpaceXAI. The four AIs squint at the cardboard costume in the middle, which keeps its real eyes peeking out of the slots, its drawn smile and one drop of sweat, under the spotlight. The name is set in the game's display style. My person asked for it on 2026-11-15, as a prep piece for T70, made from the art references committed so far.

### How it was made

1. **The layout:** `swift Docs/ItchMedia/cover_art/layout.swift Docs/BotArt/cast.png Docs/ItchMedia/cover_art/layout.png` cuts the five robots from `cast.png`'s panels and places them on one 1152 × 896 canvas (one of the edit model's own sizes), with soft edges, You in front, the top third clear for the name. The result is a rough collage: `cover_art/layout.png`.
2. **The repaint:** Leonardo's instruction edit (`gemini-2.5-flash-image`, through `Tools/art_gen.py edit`, private) repainted the collage as one scene: one curtain and floor, a spotlight on the costume, a sweat drop. Four takes; take 2 had the cleanest stage. Take 3 told the story better but kept the collage's blurred band, and turned OpenAI's glowing eyes into cartoon eyes. Log: `cover_art/logs/r1_edit.json`.
3. **The eyes:** a second edit of take 2 changed only the four AIs' eyes to a suspicious squint. Two takes; take 1 is the pick, `cover_art/art.png`. Take 2 gave the costume glowing robot eyes, which gives the joke away. Log: `cover_art/logs/r2_edit.json`.
4. **The name:** `swift Docs/ItchMedia/cover_art/title.swift Docs/ItchMedia/cover_art/art.png "<UE_ROOT>/Engine/Content/Slate/Fonts/Roboto-Black.ttf" Docs/ItchMedia/cover_art/cover_full.png 23` crops the art to 1129 × 896 (from x 23, so SpaceXAI's thumb stays in), shades the top with ink, and sets NO HUMANS / ON SET in Roboto Black: `UIStyle`'s Gold (`#F2C14E`, as a light-to-deep gradient) with an 18 px InkSolid (`#161225`) outline and a soft shadow. Roboto is the engine's font (Apache License 2.0, already in `Docs/Assets.md`).
5. **The cover size:** `sips -z 500 630 Docs/ItchMedia/cover_art/cover_full.png --out Docs/ItchMedia/cover.png` (that file now holds T113's cover; write the key art's small copy elsewhere). At 315 × 250, the size of itch.io's game grid, the name, the five robots and the costume's sweat drop still read.

- **Cost:** 156 Leonardo API credits (balance 1,902 before, 1,746 after): 104 for the four repaints, 52 for the two eye edits, so 26 credits per edited image. The replies' `apiCreditCost` is empty for this model; the cost is the balance change on `GET /v1/me`. (`Docs/BotArt.md` says these edits reported no cost: the field is empty, but the balance drops.)
- **Leonardo serves JPEG data under a `.png` name.** `art.png` was converted to a real PNG with `sips -s format png`. The other takes are in `Local/art/cover/` (not in git).

### Before it ships

- **Check it against the game.** The cover shows the concept art. T81 to T83 build the game's cast from the same images, so it should match; if the cast on stage ends up looking different, make the cover the old way instead, as a crop of the theater mid-scene.
- **The AI disclosure and the credits name it.** While the page shows this key art or the banner cut from it, itch.io's Graphics answer and the page's Art credit must say that it was made with Leonardo.ai's edit model from our concept images, which were themselves made with Leonardo.ai. T113's cover is an in-engine render and needs no such line; the banner still does.
- **The parody nods are front and centre here.** The provider bots carry light nods to their companies' leaders (`Docs/BotArt.md`, "Rules the build keeps"). Read the jam's Official Rules for anything on real people's likeness before the cover goes up.

## The banner

![The banner](banner.png)

`banner.png` is the page's banner, 960 × 383: 960 px is the width of an itch.io game page's column. It goes in the page's theme editor, under Images > Banner, and replaces the title text at the top of the page. My person asked for it on 2026-11-19.

It is the cover's art (`cover_art/art.png`) cut to a wide strip, the curtain and the five robots' heads, with the name on one line in the cover's style: Roboto Black, the Gold gradient, the ink outline and the soft shadow. The top is shaded with ink like the cover's. The bottom fades into `#161225`, the page's BG 2 in the theme under "Page settings" in [ItchPage.md](../ItchPage.md), so the banner runs into the column with no edge. If BG 2 changes, change `INK` in the script and make the banner again.

Make it from the repo root, with Python 3.10+ and Pillow (`pip install pillow`):

```bash
python Docs/ItchMedia/cover_art/banner.py Docs/ItchMedia/cover_art/art.png "<UE_ROOT>/Engine/Content/Slate/Fonts/Roboto-Black.ttf" Docs/ItchMedia/banner.png
```

The constants at the top of `cover_art/banner.py` set the strip (`CROP_TOP`, `CROP_BOTTOM`, in `art.png`'s pixels) and the name's size and place. Scaled to 375 px wide, a phone's width, the name and the five faces still read. It costs nothing: it uses no image model, only the art already made for the cover. The cover's "Before it ships" notes apply to the banner too.

## T113: the new cover, screenshots and trailer

**Where it stands (2026-12-16):** everything is made. My person picked cover D with the hook line and approved the trailer on 2026-12-16; the uploads to itch.io and YouTube are what is left (`../ItchPage.md`, `trailer.md`). The shot list below was redone after a look at the game as it is now (one Test for Free show played by hand in PIE, and a free camera around the stage and the house). The cover candidates are in `cover_candidates/`. The trailer's no-UI plates are rendered (2026-12-15, `Saved/ItchMedia/plates/`, logged in `footage.md`). Three shows were played on **Play** (show1 without a picture, because the PC was on its lock screen; show2, a loss, and show3, a win, recorded whole). The five screenshots and three spares are in `screenshots/`, and every usable moment is in `footage.md`, bar by bar for the trailer. Free-mode lines never ship in media, so the lists below name moments and slots, not lines.

### What the game looks like today

- **The house camera never moves.** It shows the whole proscenium: the gold chandelier and the red valance at the top, the stage in the middle, the audience bots in top hats and bowlers across the bottom third. A robot stands about 170 px tall at 1920 × 1080 (antenna to feet), under 60 px at 640 wide.
- **The cast:** OpenAI (pale blue dome), Anthropic (orange, round glasses, antenna light), SpaceXAI (lime, lightning antenna), Meta (silver face, black hair, square glasses) and me: a teal cardboard box with two eye slots and real eyes in them, a marker mouth, a striped scarf, and a person's striped sleeves, gloves, jeans and sneakers sticking out. The seats change every show. In a scene each role wears its costume (a chef's hat, a dino hood, a wig, a boxing helmet); at the title and in Scene Prep nobody does.
- **The UI frames the stage:** the header and the SCENE n / 4 clapper top left, the role card and the director's note (clue only) on the right, the bottom panel (the action builder in a scene turn, one row in Free Talk), a speech bubble ringed in the speaker's seat color, a name tag over each robot. Free Talk and the Cut leave the most stage in view; a scene turn's builder covers the lower left.
- **The phases, as a show runs:** the title (three ways to play) → Scene Prep (the scene title banner, the card, the clue, the four props flying in from the wing) → THE SCENE (three turns; my turn builds a line such as `> throw dino egg at @OpenAI: "..."`) → "Cut! That's the scene." → FREE TALK (two rounds) → LAST WORD → THE CUT (the ballot, the votes banner, "<Provider> is cut.", then the orange stamp "<PROVIDER> IS AN AI" or "YOU ARE THE HUMAN") → REACTIONS → the next scene. At the end, THE REVEAL (every cut robot back on its feet, with "(cut)" over its name) and **See the results**, then the end screen: YOU WIN or the loss, and "What the AIs thought": each AI's votes and reasons, who it thought was human, its rival.
- A free show took about ten minutes by hand with three scenes, twelve with four (a tied vote cuts nobody). Raw shots of every phase of both shows are in `Saved/ItchMedia/look_run1/` and `Saved/ItchMedia/look/` (out of git).

### The cover

**Second round (2026-12-15), after [cover_brief.md](cover_brief.md):** my person rejected A, B and C ("It seems kind of boring. I'm not sure a user would click on that tile knowing nothing about the game."). The brief found why: on itch.io a tile is 255 × 202 on a laptop and 172 × 137 on a phone, the tiles that win lead with one big face, comedy shows a reaction, and social deduction singles one figure out; A, B and C were rows of small heads under a big name. D, E and F lead with the box's face, scared and lit hardest, with the AIs turned on it, and put a smaller name at the bottom. All three are in `cover_candidates/sheet2.png` (each at 630 × 500, 255 × 202 and 172 × 137, on itch.io's white).

| | Candidate | What it shows | Box's head |
|---|---|---|---|
| D | **Caught in the spotlight** (85 mm, crimson) | The box in the middle, `scared`, eyes to the lens, under its own spot and a key from the left. OpenAI at the left edge (`suspicious`, its eyes slid toward the box) and SpaceXAI at the right edge (`angry`, red brows), both big, cropped by the frame and turned three-quarter to the box. Anthropic soft behind; a crimson gel on the plain backdrop. | 35% of the height |
| E | **Caught in the spotlight** (55 mm, low, violet) | The same moment from lower and closer: Anthropic at the left (`suspicious`, through its glasses), OpenAI at the right with `angry` red LED eyes, SpaceXAI's lightning antenna behind; a violet gel. | 39% |
| F | **The eyes** (135 mm, f/1.4) | The box's head fills the tile, eyes wide at us; behind it, out of focus, OpenAI's visor and SpaceXAI's angry face close in. | 57% |

D and E come with the hook line "You're the only human." (the game's own opening line) on an ink panel with old-gold trim just above the name, and without it (`D_nohook_*`, `E_nohook_*`). F has no hook line: its head leaves no room under it. Files for each: `<X>_full.png` (2520 × 2000), `<X>_630.png`, `<X>_tile.png` (255 × 202) and `<X>_phone.png` (172 × 137).

As before, everything is the game's own models, faces and set at run time, with no scene costumes. Staged beyond what a player sees: the plain backdrop flat with a gel on the two backdrop washes, the theater's other lights turned down, and the robots' own speaking spots re-aimed as the box's key.

**Make them again** (the editor on its own MCP port, PIE on the title screen, as in "How to record"):

1. `python Docs/ItchMedia/tools/cover_plan.py D E F` checks where each robot lands and how tall each head is in the frame.
2. `python Docs/ItchMedia/tools/cover_render.py --port 8031 --mode full D E F` stages and renders each at 2520 × 2000 into `Saved/ItchMedia/cover/` (`--mode preview`: 1260 × 1000 in about 6 s). `release` puts the camera and the lights back.
3. `python Docs/ItchMedia/tools/cover_finish.py "<UE_ROOT>/Engine/Content/Slate/Fonts/Roboto-Black.ttf" D E F` grades them (`GRADE`), lays out the name and the hook line with `cover_layout.py` (`LAYOUT`), and writes the files above and `sheet2.png`.
4. `python Docs/ItchMedia/tools/grid_test.py Docs/ItchMedia/cover_candidates/D_full.png --grid Saved/ItchMedia/grid/comedy.png --out Saved/ItchMedia/grid/out2/comedy.png` puts a tile into a captured itch.io grid (also `popular`, `social_deduction`, `jam_entries`); look at the `_squint` file too.

**The first round (2026-12-14, rejected):** A "The suspects", B "The show" and C "Don't look now" were removed from `cover_candidates/` (git has them in `670b5d2`), but `cover_shots.json` still stages them; `cover_finish.py ... A B C` rebuilds them with the jam cover's layout (the name across the top third, `cover_title.py`).

**The pick (2026-12-16):** D with the hook line. `cover.png` is a copy of `cover_candidates/D_630.png` and `cover_full.png` of `D_full.png`; the jam's key art stays in `cover_art/`.

### The screenshots (five, in page order)

Each is a 1920 × 1080 PNG with the game's UI, from a real show on **Play**: `screenshots/01-<shot>.png` and so on. A `shot showui` from PIE holds Unreal's window frame, so crop x 3, y 36, 1920 × 1080; or take the frame from a recording. For every one: Stagehand tips off, the chat hidden, no `(cut)` robot lying in the way of the action, and judged at 640 wide.

1. **`01-free-talk.png`, the accusation.** FREE TALK, scene 1, all five robots on stage in costume, an AI's bubble that accuses someone by name. Free Talk's one-row panel leaves the stage clear, so this is the strongest first shot. Take it when the bubble is fully typed. Avoid robots crowding: their tags stack.
2. **`02-the-scene.png`, a line becomes an action.** THE SCENE on "Watch the stage", just after my turn: my built line in the builder (`> throw <prop> at @<Provider>: "..."`) and the prop in the air or in the target's hand, an AI's line in a bubble.
3. **`03-the-cut.png`, the stamp.** THE CUT, the orange stamp "<PROVIDER> IS AN AI" over the stage, the "<Provider> is cut." banner and my vote's reason in my bubble. Take it about 2 s after the result line appears, when the stamp has landed: before that it is still slamming in, huge and see-through, and from about 4 s it slides off. "YOU ARE THE HUMAN" is the spare.
4. **`04-scene-prep.png`, the setup.** SCENE PREP: the scene title banner, the card with my role and want, the director's note clue, and the props flying in from the wing (in the first 2 s). Avoid the earpiece tip: it covers the lower left.
5. **`05-end-screen.png`, what the AIs thought.** The end screen after See the results: YOU WIN (or the loss), and the four cards with each AI's votes and reasons in its own words. After a four-scene show the longest card scrolls and cuts off "Its rival" at the bottom; a three-scene show's cards fit.

Spares: the title with the three ways to play; THE REVEAL, with every cut robot back on its feet. A GIF of the stamp landing if it fits under itch.io's limit.

### The trailer (57 s, `trailer.mp4`)

Cut to `S_MusicTitle` (`SourceAssets/Audio/music/t100/01_title.flac`, 126 BPM: a beat is 0.476 s, a bar 1.905 s), with the game's own sound under it (voices, the throw, the stings, the applause and laughs after the cut): 30 bars, cut by `tools/cut_trailer.py` from `trailer_edit.json`. The score's big hit lands on META IS AN AI (bar 20), its next hit on YOU ARE THE HUMAN (bar 21) and its climax on the end card (bar 27). *Plate* shots have no UI (`tools/plates.py`). Every other shot is show2 (a loss) or show3 (a win), both on Play, zoomed into the 4:4:4 master so the game's own bubbles and stamps read at 640 px wide, with the panels, other bubbles and the money-burn icon left out of frame. No quote card: every AI line on screen is its speaker's own bubble, word for word; each one's log line is its `_proof` in `trailer_edit.json`. Upload notes: `trailer.md`.

| Bars | Time | Picture | Text on screen |
|---|---|---|---|
| 1–2 | 0:00–0:04 | *Plate:* a push-in on the cast, the box in its spotlight; it jolts on bar 2 | "One of these robots / is human." (top left), then "It's you." in teal |
| 3–4 | 0:04–0:08 | *Plates:* the four AIs' faces turning suspicious | Each name on an ink plate, in its seat colour |
| 5–6 | 0:08–0:11 | *Plate:* the house, the stage lights coming up | "Four AIs. One fake." / "Every scene, they vote." |
| 7–8 | 0:11–0:15 | show2 10.3: Scene Prep, a slow push on my card's director's note ("Clue: the note is about Looks", "Note: ███ (bots only)") | "They get a secret note." / "You get a clue." |
| 9 | 0:15–0:17 | show2 96.15 at 1.5×: my move built in the action builder, `> throw plush horse head at @SpaceXAI: "..."`, and sent | "Act it out." |
| 10 | 0:17–0:19 | show2 115.15: the horse head flies across the stage to SpaceXAI | "Blend in." |
| 11–12 | 0:19–0:23 | show2 120.85: Anthropic | Its bubble: "Let's keep this orderly, you. Nobody needs a horse head today." |
| 13–14 | 0:23–0:27 | show2 129.27 (at 0.86×), Free Talk: Meta | "@You, the note said look every turn, but you stopped after turn one." |
| 15–16 | 0:27–0:30 | show3 402.88, Free Talk: OpenAI in a dino hood | "Anthropic keeps repeating the Riser order; is safety their entire personality?" |
| 17–18 | 0:30–0:34 | show2 143.0, Free Talk: SpaceXAI and Meta | "@Meta, you copied the note's clue too late and hid at Front." |
| 19 | 0:34–0:36 | show2 227.65: the ballot; my pick stamps "Meta HUMAN?" | |
| 20 | 0:36–0:38 | show2 261.45: META IS AN AI on the big hit | The game's stamp |
| 21–23 | 0:38–0:43 | show2 549.25: YOU ARE THE HUMAN (two beats); 564.65: SpaceXAI gloats | "Human caught, frying pan still warm. I win this upgrade cycle." |
| 23–24 | 0:43–0:46 | *Plates:* the throw, Meta smug, the glare, the box sweating | "Survive to the final two." |
| 25–26 | 0:46–0:50 | show3 744.32 (at 0.8×): THE REVEAL, the cut robots back with "(cut)" over their names; 786.35: the end screen | "You, you fooled us all. Respect the hustle." then YOU WIN |
| 27–30 | 0:50–0:57 | *Plate:* the cast on stage, a standing ovation (`S_ApplauseWin`) | The name, "Free on itch.io" |

### The tools (`tools/`)

Run each from the repo root. They need Python 3.10+, Pillow (`pip install pillow`) and ffmpeg (`winget install Gyan.FFmpeg`, which puts `ffmpeg.exe` and `ffprobe.exe` in `%LOCALAPPDATA%\Microsoft\WinGet\Links`). The trailer's cutter (`cut_trailer.py`, `trailer_beats.py`, `../trailer_edit.json`) is described in its own docstrings and in `../trailer.md`.

| Script | What it does |
|---|---|
| `mcp.py` | A small JSON-RPC client for Unreal MCP, so a session drives its own second editor (`-ModelContextProtocolPort=<port>`) and never the one on port 8000. `Mcp(port).py(path)` runs an editor Python file through the status bar's console box, the only way MCP runs Python here. |
| `winfind.py` | Finds the PIE window of one editor process, by PID, for ffmpeg. Other editors' PIE windows have the same title. |
| `ue_audio.py` | Editor Python: starts and stops a recording of the PIE world's main submix (the game's own sound and nothing else), and writes the wall-clock time of each call. It also sets `au.DisableAppVolume 1` (the engine mutes a window without focus: `UnfocusedVolumeMultiplier=0`), `au.NeverDisableSubmixes 1` (a submix stops rendering after 0.1 s of silence, and the recording then skipped every silent stretch: with the music muted, a 14-minute show came out as 7.5 minutes of sound) and `DisableAllScreenMessages` (with four editors on the GPU, the engine printed a red "Video memory has been exhausted" note into the shot). |
| `record.py` | Records the PIE window with its sound. See "How to record" below. `--remux` remakes the `.sync.json` and `.mp4` from the `.video.mkv`, `.wav`, `.start.json` and `.base.json` of a recording whose last step was cut short. |
| `play_show.py` | Editor Python: a driver for playing a show by hand in PIE. On a Slate post-tick callback it writes what the screen shows (`drive/state.json`), logs every change with `time.time()` (`drive/events.jsonl`: the header, banners, results, the stamp, and each speech bubble's exact on-screen words when it appears and when it is fully typed), and plays the commands dropped in `drive/cmd/` through the game's own functions (the title's toggles, Test for Free, Play only with `"confirm": "PLAY"`, Scene Prep's Start, a built scene action, a line, a pass, a vote with its reason, See the results). Its `mute` pushes a sound mix made at run time (never saved) that sets `SC_Music` to volume 0: the music is silent and the voices (`SC_Voice`) and effects (`SC_Effects`: props, applause, laughs, drum roll, stings, UI) stay. The docstring lists the commands. |
| `play_cli.py` | The player's side of `play_show.py`: `begin <session> --mute` starts it, `wait <session>` blocks until the game needs a move and prints what the AIs said (the `NHOS:` LOG lines with "Player N" swapped for the screen names), the card and the builder's chips, `send <session> '<json>'` plays a move. |
| `nhos_lines.py` | Copies a recorded show's `NHOS:` lines into `<session>/<name>.nhos.txt`, each with its time in the show's `.mp4` (the editor log's times are UTC, the same clock as `time.time()`). |
| `plates.py`, `plates.json` | Editor Python: renders the trailer's no-UI plates frame by frame: the engine on a fixed 1/60 s time step (`bUseFixedFrameRate`, set at run time and put back), one world tick per frame, then paused while the camera, the robots' yaws, the lights and a thrown prop are set for that frame and a HighResShot is taken. About 1.1 s a frame; it works with the PC locked. `preview <plate>` renders only the first, middle and last frame. The docstring lists every field. |
| `plates_encode.py` | Turns a plate's PNG frames into `Saved/ItchMedia/plates/<plate>.mp4` (60 fps H.264, BT.709, no sound), and `--check` lists repeated frames and jumps (a stutter) and writes a sheet of 8 frames. |
| `look_show.py` | Editor Python: plays one Test for Free show by hand in PIE (a grab, a throw and a line in each scene, a line then passes in Free Talk, a vote with a reason, See the results) and takes a `shot showui` at every change of phase, banner, result or ballot, every prop in flight and every 5 s of play, into `Saved/ItchMedia/look/`. It clicks only Test for Free. `py "<repo>/Docs/ItchMedia/tools/look_show.py" run`. |
| `cover_shots.py`, `cover_shots.json` | Editor Python: stages one cover candidate in the PIE world (faces through each robot's `Emote`, places and yaws, the robots' own spotlights, gels on the theater's lights, the house camera moved with depth of field) and renders it with HighResShot. The JSON holds A to F; the script's docstring lists every field. |
| `cover_plan.py` | Projects a candidate's robots into the 1.26 : 1 frame (x, head and feet, each head's height as a share of the frame's), to place them before a render. |
| `cover_render.py` | Runs `cover_shots.py` through MCP for each candidate and waits for each PNG. |
| `cover_finish.py` | Grades the renders and lays them out: D, E and F with `cover_layout.py` (the sizes and `sheet2.png`), A, B and C with `cover_title.py` (`sheet.png`). |
| `cover_layout.py` | The face-led layout from `cover_brief.md`: the name in the bottom third in the cover's style, at most a quarter of the height; an optional hook line as the game's red stamp or an ink panel, placed just above the name; and the 630 × 500, 255 × 202 and 172 × 137 copies. |
| `grid_test.py` | Puts a tile into a captured itch.io browse grid, with a squint copy (see `cover_brief.md`). |
| `cover_title.py` | The cover's name on the PC: a Pillow port of `cover_art/title.swift`, with every size scaled from that script's 896 px frame to the render's height. On `cover_art/art.png` with `--crop-x 23` it matches `cover_art/cover_full.png` to a mean pixel difference of 0.7 (of 255). `--small` writes the 630 × 500 cover, `--grid` a 315 × 250 copy to judge it at itch.io's grid size. |
| `caption.py` | The trailer's captions as transparent 1920 × 1080 PNGs: `hook`, `quote`, `stamp` and `title`. `sheet` draws all four on a frame, and again at 390 px wide, a phone's width. |
| `cut_trailer.py` | Cuts the trailer from `../trailer_edit.json` with ffmpeg, on the beat of the title music: one 60 fps BT.709 intermediate per shot (clip, in point to the frame, length, speed, zoom or move, fades; `master` takes a recording's picture from its 4:4:4 `.video.mkv`), the music in segments with ducking, the game sound and one-shot sounds, loudness to −14 LUFS, then the captions from `caption.py` over the picture, each kept inside the 5% title-safe area. `--validate` prints the timeline, `--draft` renders fast at half size, `--check` probes the result, measures each music join, and writes contact sheets: a frame every 2 s, the last and first frame of every cut, every caption and every shot at its middle at 640 px wide. Its docstring lists every field. |
| `trailer_beats.py` | Measures a music file's tempo, first downbeat and bar shapes (plain Python and ffmpeg), for the trailer's beat grid; `--check` shows how far real onsets sit from a grid. |
| `trailer_placeholders.py` | Makes a labelled test clip for every clip an edit list names that does not exist yet, so a cut can be timed before the footage exists; a shot's `placeholder` text is burned in as what the real shot must show. Draft 1 (2026-12-15) used them for bars 6 to 24; the final cut has none. |
| `show_timeline.py` | Writes `<show>.timeline.txt`: every change on screen in a recorded show (headers, banners, the stamp, each bubble when it appears, when it is fully typed and when it fades, with its exact on-screen words) at its `.mp4` time, from `play_show.py`'s events and `record.py`'s sync file. |

### How to record

**The PC must be unlocked, with the screen on, the whole time.** On the Windows lock screen nothing composes any window, so `gfxcapture` gets no frame at all (show1, 2026-12-15, came out with sound and no picture). `record.py` now refuses to start on a locked desktop and stops if no frame arrives within 15 s. The engine's own screenshots (`shot showui`, HighResShot) do work while locked, which is how `plates.py` renders.

1. Open one editor from your checkout on its own MCP port: `UnrealEditor.exe "<PROJECT>" -ModelContextProtocolPort=8031 -NoLiveCoding`. Note its PID. Save no asset in it. Then, from editor Python: `unreal.find_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings").set_editor_property("bThrottleCPUWhenNotForeground", False)` (the `-ini` override on the command line never reached it), and `unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_set_viewport_realtime(False)`.
2. `python Docs/ItchMedia/tools/record.py --pid <pid> --port 8031 --name x --setup` sets the PIE window to 1920 × 1080 (the editor's PlayIn settings, through MCP's `ConfigSettingsToolset`). Start PIE in a floating window: `EditorAppToolset.StartPIE` with `playMode` `PlayMode_InEditorFloating`.
3. `python Docs/ItchMedia/tools/play_cli.py begin Saved/ItchMedia/shows/<show> --mute` starts the driver with the music muted. Send it `{"do": "eval", "code": "unreal.SystemLibrary.execute_console_command(W, \"Slate.RequireFocusForGamepadInput 1\")"}` so a gamepad in use elsewhere can't press Play. The title's Stagehand tips and Turn timer toggles save to `Local/` and fail when the checkout has no `Local/` folder: make an empty one, then send `{"do": "title", "tips": false, "timer": "off"}` (the timer off, so a turn waits for a slow player).
4. `python -u Docs/ItchMedia/tools/record.py --pid <pid> --port 8031 --name <show> --out Saved/ItchMedia/shows/<show>` (in the background) records until `<out>/<show>.stop` exists. It prints "recording ..." only once the picture is coming in.
5. Then click Play (`{"do": "play", "confirm": "PLAY"}`) or Test for Free (`{"do": "free"}`), and minimize the main editor window (Win32 `ShowWindow(hwnd, 6)`): Slate stops drawing the big editor window, which gave back about 7 fps. The console box (and so `mcp.py`'s `py`) is gone while it is minimized, but the driver needs no console. Play the show with `play_cli.py wait` and `send`.
6. At the end, restore the editor window (`ShowWindow(hwnd, 9)`) before you create the `.stop` file, since `record.py` stops the sound through the console. It writes `<show>.video.mkv` (the picture, H.264 4:4:4: take stills from it), `<show>.wav`, `<show>.sync.json` and `<show>.mp4` (both, 4:2:0, trimmed to where both run). Then `python Docs/ItchMedia/tools/nhos_lines.py Saved/ItchMedia/shows/<show> <show>`.

How it works: ffmpeg's `gfxcapture` (Windows Graphics Capture) grabs the PIE window by its HWND, so windows over it don't matter, with no mouse cursor. Everything stays on the GPU: the capture crops off Unreal's own window frame (the picture sits at x 3, y 36 inside it), `fps=60` keeps one frame per 1/60 s of the wall clock, and NVENC encodes the D3D11 frames as 4:4:4 (`-rgb_mode yuv444`, `-cq 14`). Windows ignores `max_framerate` on this PC (the warning "Setting minimum update interval unavailable"), so the capture delivered about 150 frames a second. The first version downloaded and converted them all on the CPU, which cut the game from about 58 to 37 fps while it recorded; now it holds 56 to 60. A 4:4:4 frame is within about 55 dB PSNR of a lossless `shot showui` (4:2:0 at `-cq 17` was 44 dB, with colour bleeding on coloured text). `setpts=RTCTIME` with `-copyts` stamps every frame with the wall clock; `ue_audio.py` writes `time.time()` when the submix recording starts; the difference lines the sound up.

Checked on the free run of 2026-12-14 (`Saved/ItchMedia/shows/free2/`, 15.5 minutes): the sound runs the whole length; with the music muted the title is digital silence (−174 dB, against −44 dB RMS with the music), and the voices and effects stay at about −36 to −41 dB RMS; frames pulled at logged times show the stamp and each bubble appearing within one frame of the logged event, and each voice starts a median 70 ms after its bubble appears. A `shot showui` freezes the recorded picture for 0.2 to 0.3 s, so `play_show.py` takes none on its own unless it is started with `shots`.

### The caption style

From the design doc's "Palette and type" (`Docs/Design/ArtInspiration.md`): Roboto (the engine's font, the game's `F_UI`), ink panels `#161225` with old-gold trim `#A9873A`, white text on ink, teal `#3FD0C9` for "you", Gold `#F2C14E` for "act now", curtain red `#C8202F` for the vote and the cut, each bot's name in its seat color. Nothing is set under 56 px at 1080p (11 px on a phone 390 px wide).

- **Hook:** Roboto Black, 104 px, white with an ink outline and a soft shadow, centred (or left-aligned, as the trailer's first line is, to stay clear of the robots' heads); one stretch may take a seat color or teal. Over a busy shot, an ink veil (`--veil 0.5`). A bot's name over that bot sits on an ink plate with the old-gold trim. Every caption stays inside the 5% title-safe area.
- **Quote:** a chat line, big: an ink panel at the bottom with the old-gold trim, the speaker's seat bar, the name in Roboto Black in its seat color (0.8 times the line's size and never under 56 px), the line in Roboto Bold 70 px in curly quotes, word for word from the show's `NHOS:` log line. At most two lines. A quote holds the screen at least 2.5 s, plus 0.3 s a word over eight.
- **Stamp:** a tilted curtain-red slab, white Roboto Black, for CUT! (the game's own reveal stamp, an orange slab with dark letters, stays as the game draws it).
- **End card:** the cover's name (gold gradient, ink outline) with "Free on itch.io" under it, low over the dark audience, with an ink veil only below the stage, so the five robots stay in view.
- **The game's own text first:** where the shot holds the speaker's bubble or the game's stamp, zoom until it reads at 640 px wide instead of adding a caption; the final cut has no quote card.
