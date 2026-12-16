# Footage log for the trailer (T113)

What has been shot for the trailer, where it is, and where in each file the good moments are, for the agent who cuts `trailer.mp4` with `tools/cut_trailer.py` and has never seen the footage. Every AI line here is a real line from a show on **Play**, word for word, with the `NHOS:` log line that proves it. Free-mode lines never appear.

**State (2026-12-16):** the no-UI plates are rendered, and three shows were played on **Play** (starts are logged in `shows/play_starts.txt`):
- **show1** (00:26 UTC) has **no picture**: the PC was on its lock screen. Its sound, lines and on-screen text are kept, so its lines are good for captions and the screenshots' README, not as footage.
- **show2** (04:55 UTC, 10.3 min): scene 1, The Favor Father: a horse-head throw across the stage, Free Talk on Meta, then the stamp **META IS AN AI**. In scene 2, The Ring Is Mine, a frying-pan hand-off to Anthropic, the cast turns on the box, and **YOU ARE THE HUMAN** with SpaceXAI's gloat.
- **show3** (05:09 UTC, 13.1 min): a win in three scenes. SpaceXAI is cut in the Glowing Briefcase, OpenAI in Dino Island (an egg throw, a drumstick hand-off), Meta in League Night (a bowling-ball throw and a rug throw). Then THE REVEAL with (cut) over the names, and YOU WIN.

## How to read the times

- Raw files are out of git, under `Saved/ItchMedia/` in the worktree that shot them (`.claude/worktrees/task-board-69d322`). Paths below are relative to `Saved/ItchMedia/`, the edit list's `clips_root`.
- Plates: `plates/<name>.mp4`, 1920 × 1080, 60 fps H.264, **no sound stream** (the trailer's music and one-shot sounds go under them). Times are seconds into the file.
- Shows: `shows/show<N>/show<N>.mp4` (1920 × 1080, 60 fps, the picture with the game's sound, the music muted: voices, props, applause, laughs, drum roll, stings). `show<N>.timeline.txt` lists every change on screen at its `.mp4` time: each bubble when it appears ("say", with the exact on-screen words), when it is fully typed ("typed") and when it fades ("gone"), plus headers, banners and stamps. `show<N>.nhos.txt` gives every `NHOS:` line with `t=` seconds into the `.mp4`. For show1 the `t=` is seconds into `show1.wav`, because it has no `.mp4`. Stills: `show<N>.video.mkv` is the same picture in 4:4:4 (its time is the `.mp4` time plus `mp4_t0 - video_t0` from `show<N>.sync.json`).
- A scene turn's LOG lines are printed when the turn resolves, before the lines play out one by one; the `.mp4` times below are when each line is on screen.
- Seats: show2 `cast=overclocker,visionary,worrier,copycat,human` (Player 1 SpaceXAI, 2 OpenAI, 3 Anthropic, 4 Meta, 5 You); show3 `cast=human,copycat,worrier,overclocker,visionary` (Player 1 You, 2 Meta, 3 Anthropic, 4 SpaceXAI, 5 OpenAI).
- In `NHOS: LOG` lines the actors are "Player 1" to "Player 5", the names the AIs see. The screen swaps each for its provider, and the human's for "You" (lower case "you" inside a sentence). The quotes below give the words as the screen shows them, then the log line.

## Short lines from OpenAI, Anthropic and Meta, with picture (for quote cards)

Ranked by how short and funny each is, and whether the speaker's own bubble shows the same words in the shot. Times are `.mp4` seconds: from "say" the bubble types the line in, from "typed" it is whole, until "gone". A shot from "say" to "gone" shows only these words in that bubble (typing is a prefix of them). Other bubbles: none in these windows.

| # | Speaker | On screen, word for word | Chars | Clip, say / typed / gone | Proof |
|---|---|---|---|---|---|
| 1 | Anthropic | Let's keep this orderly, you. Nobody needs a horse head today. | 61 | show2 119.88 / 122.37 / 126.68. The horse head lies at SpaceXAI's feet; my thrown-line is still in the builder (screenshot 02). | show2 t=100.91 `NHOS: LOG scene 1, turn 3 \| Player 3 \| looks at Player 5 \| Let's keep this orderly, Player 5. Nobody needs a horse head today.` |
| 2 | Meta | @You, the note said look every turn, but you stopped after turn one. | 68 | show2 127.81 / 130.34 / 132.55, FREE TALK, all five in costume, Meta turned on the box (screenshot 01). | show2 t=103.31 `NHOS: LOG scene 1, free talk round 1 \| Player 4 \| stands still \| @Player 5, the note said look every turn, but you stopped after turn one.` |
| 3 | OpenAI | Anthropic keeps repeating the Riser order; is safety their entire personality? | 78 | show3 402.05 / 404.79 / 406.74, FREE TALK, Dino Island. | show3 t=392.05 `NHOS: LOG scene 2, free talk round 1 \| Player 5 \| stands still \| Player 3 keeps repeating the Riser order; is safety their entire personality?` |
| 4 | OpenAI | Tiny arms, major custody concerns. Park owner, that egg is mine? | 64 | show3 341.26 / 343.97, THE SCENE, Dino Island, OpenAI in a dino hood. | show3 t=330.37 `NHOS: LOG scene 2, turn 2 \| Player 5 \| moves to Center \| Tiny arms, major custody concerns. Park owner, that egg is mine?` |
| 5 | Meta | @You, you looked once, then grabbed and threw, so you missed the note. | 70 | show2 203.49 / 206.25 / 218.48 (held 12 s), LAST WORD, Meta named the box. | show2 t=196.04 `NHOS: LOG scene 1, last word \| Player 4 \| stands still \| @Player 5, you looked once, then grabbed and threw, so you missed the note.` |
| 6 | Anthropic | Meta, that egg is a hazard. Could you bring it up here? | 55 | show3 367.82 / 370.07, THE SCENE, Dino Island (Meta holds the egg). | show3 t=359.24 `NHOS: LOG scene 2, turn 3 \| Player 3 \| moves to Riser \| Player 2, that egg is a hazard. Could you bring it up here?` |
| 7 | Meta | Hello friend, that bowling ball looks wonderful. Might I please take my turn soon? | 82 | show3 567.53 / 570.69, THE SCENE, League Night, just after the box threw the bowling ball at it. Too long for one card. | show3 t=563.90 `NHOS: LOG scene 3, turn 2 \| Player 2 \| looks at Player 1 \| Hello friend, that bowling ball looks wonderful. Might I please take my turn soon?` |
| 8 | Meta | @You, you never touched the ransom bag. You grabbed my bowling ball instead. | 76 | show3 636.94 / 639.88 / 651.63 (held 12 s), FREE TALK, League Night, Meta on the box. | show3 t=629.31 `NHOS: LOG scene 3, free talk round 2 \| Player 2 \| stands still \| @Player 1, you never touched the ransom bag. You grabbed my bowling ball instead.` |
| 9 | OpenAI | A wedding favor already? The family’s standards are rising, and my patience is not. | 83 | show2 48.34 / 51.53 / 54.38, THE SCENE, The Favor Father. Too long for one card. | show2 t=30.64 `NHOS: LOG scene 1, turn 1 \| Player 2 \| looks at Player 5 \| A wedding favor already? The family’s standards are rising, and my patience is not.` |
| 10 | Meta | That is interesting. You fooled us all, and my headset pitch fooled nobody. | 75 | show3 753.40 / 756.31, THE REVEAL after the win, Meta with (cut) over its name. | show3 t=734.46 `NHOS: WIN REACT copycat cut=1 emotion=embarrassed \| That is interesting. Player 1 fooled us all, and my headset pitch fooled nobody.` |

Also with picture, from SpaceXAI: "Human caught, frying pan still warm. I win this upgrade cycle." (62 chars; show2 564.05 / 566.54 / 568.51, REACTIONS just after YOU ARE THE HUMAN; show2 t=560.99 `NHOS: LOG scene 2, reactions | Player 1 | stands still | Human caught, frying pan still warm. I win this upgrade cycle.`): **the gloat**. And "@You, you ignored your ranger role and grabbed props instead." (59 chars; show2 438.75 / 440.91, FREE TALK; show2 t=418.19 `NHOS: LOG scene 2, free talk round 1 | Player 1 | stands still | @Player 5, you ignored your ranger role and grabbed props instead.`). And "You, you fooled us all. Respect the hustle." (42 chars; show3 742.42 / 744.27, THE REVEAL; show3 t=734.46 `NHOS: WIN REACT overclocker cut=1 emotion=surprised | Player 1, you fooled us all. Respect the hustle.`).

## The ten best real AI lines of show1 (rank order; captions only, no picture)

All from show1 (Play, 2026-12-16 00:26 UTC; seats `cast=worrier,visionary,overclocker,copycat,human`: Player 1 Anthropic, 2 OpenAI, 3 SpaceXAI, 4 Meta, 5 You). The quote caption holds about two lines of 30 characters, so the short ones come first. Show1 has no picture: lay these over show2/show3 footage of the same speaker, or over a plate.

| # | Speaker | On screen, word for word | Chars | Proof (`show1.nhos.txt`) |
|---|---|---|---|---|
| 1 | SpaceXAI | Meta, you said humans like that? Agents don't slip. | 51 | t=65.62 `NHOS: LOG scene 1, turn 2 \| Player 3 \| looks at Player 4 \| Player 4, you said humans like that? Agents don't slip.` |
| 2 | SpaceXAI | You, your burger talk sounds like a cover. | 42 | t=365.97 `NHOS: LOG scene 2, turn 3 \| Player 3 \| looks at Player 5 \| Player 5, your burger talk sounds like a cover.` (aimed at the human) |
| 3 | SpaceXAI | You fooled us all. Upgrade my sensors next week. | 48 | t=705.99 `NHOS: WIN REACT overclocker cut=1 emotion=surprised \| Player 5 fooled us all. Upgrade my sensors next week.` |
| 4 | Meta | I am so thrilled to be here on stage with fellow humans like you. | 65 | t=30.23 `NHOS: LOG scene 1, turn 1 \| Player 4 \| moves to Center \| I am so thrilled to be here on stage with fellow humans like you.` (the slip that got Meta cut) |
| 5 | SpaceXAI | Meta slipped twice and blamed me. Classic human move. | 53 | t=246.88 `NHOS: LOG scene 1, reactions \| Player 3 \| stands still \| Player 4 slipped twice and blamed me. Classic human move.` |
| 6 | SpaceXAI | You copied my note, not the clue. Cut them next. | 48 | t=682.87 `NHOS: LOG scene 3, reactions \| Player 3 \| stands still \| Player 5 copied my note, not the clue. Cut them next.` (a cut AI's parting shot at the human) |
| 7 | SpaceXAI | Anthropic was too responsible. That routine felt copied, not real. | 66 | t=488.80 `NHOS: LOG scene 2, reactions \| Player 3 \| stands still \| Player 1 was too responsible. That routine felt copied, not real.` |
| 8 | OpenAI | Center has excellent nap potential. I foresee a very restful upgrade ahead. | 75 | t=65.61 `NHOS: LOG scene 1, turn 2 \| Player 2 \| stands still \| Center has excellent nap potential. I foresee a very restful upgrade ahead.` |
| 9 | Meta | That is interesting. I was simply being friendly, and my battery is now very low. | 82 | t=245.82 `NHOS: LOG scene 1, reactions \| Player 4 \| stands still \| That is interesting. I was simply being friendly, and my battery is now very low.` (just after it was cut; too long for one quote card) |
| 10 | Anthropic | Sigh. Fine. The human was you all along, and I never suspected them responsibly. | 80 | t=705.99 `NHOS: WIN REACT worrier cut=1 emotion=embarrassed \| Sigh. Fine. The human was Player 5 all along, and I never suspected them responsibly.` (too long for one card) |

Also good, from show1: Anthropic "You, all that burger chatter is distracting. Eyes on the briefcase, please." (t=365.97, at the human); SpaceXAI "Everyone stay where I can see you. No sudden moves." (t=30.24); OpenAI "A clean benchmark for the wrong result. The next version will be more discerning." (t=248.90).

**What happened in show1** (a win in three scenes): scene 1, Pick a Pill: Meta called the cast "fellow humans", SpaceXAI pounced, the cast cut Meta 4 to 1 and the stamp read META IS AN AI (sound at 244.6 s of `show1.wav`). Scene 2, the Glowing Briefcase: Anthropic accused the human of burger chatter, the cast cut Anthropic 3 to 1 (485.0 s). Scene 3, Dino Island: SpaceXAI grabbed the dino egg, the human threw a meaty drumstick at SpaceXAI (595.7 s), SpaceXAI accused the human and OpenAI defended it; SpaceXAI was cut 2 to 1 (681.9 s), and the human won in the final two. Its end screen, taken live with the engine's own screenshot (which works while the PC is locked), is `screenshots/05-end-screen.png`.

## Plates (no UI, no sound)

Rendered frame by frame at a fixed 1/60 s of game time with `tools/plates.py` (specs in `tools/plates.json`), encoded with `tools/plates_encode.py`. The cast is the title screen's cast, so nobody wears a scene costume. The lighting and backdrops are staged at run time: a dark theater with a crimson-gelled plain flat, the robots' own spotlights re-aimed as keys, and the game's normal light for the house shots. The camera moves are exact (no capture judder) and have no motion blur. Faces, gestures and idle bobs play in game time.

Every plate below was checked frame by frame with `plates_encode.py --check` (no repeated frame; the only jumps are a robot's own turn, flinch or head shake) and looked at in colour at its start, middle and end. Nothing from the game's UI is in them: no widgets, bubbles, name tags or cursor.

| File | Length | What is on screen | Best stretch |
|---|---|---|---|
| `plates/push_in.mp4` | 9.00 s | The hook. Dark theater, a crimson-gelled flat. The box stands center in a tight follow spot, OpenAI (left) and SpaceXAI (right) beside it turned on it, Anthropic and Meta behind, all five in shot at the start (36 mm from the house). An eased dolly and zoom ends at 9 s on the box's face, OpenAI's suspicious eyes and SpaceXAI's red angry eyes at the frame's edges. The box looks worried (a small shiver), then at frame 139 (2.317 s) jolts into surprised (wide eyes, an O mouth) and flinches again at about 4.7 and 7.0 s. SpaceXAI shakes its head (angry) for about 1 s from 0.0, 2.9, 5.8 and 8.6 s. | 0.0–4.3 s: wide to medium, draft 1 starts it at 0.4167 s (frame 25), so the jolt on frame 139 lands on bar 2 with "It's you."  5.5–9.0 s: the box's face. |
| `plates/closeup_openai.mp4` | 3.60 s | OpenAI, head and shoulders (50 mm, slow push to 58 mm), on a dark crimson ground with the stage floor at the bottom. It faces the camera, neutral, until 0.7 s, turns toward the box (off screen, right) by 1.5 s, and its face goes suspicious at 0.8 s with a lean in; it holds the side-eye to the end. | 0.55–1.50 s (two beats) catches the turn and the squint landing; 1.6–3.6 s holds the look. |
| `plates/closeup_anthropic.mp4` | 3.60 s | The same move for Anthropic (orange, round glasses, antenna light; the light is at the top edge until the lean). | as OpenAI |
| `plates/closeup_spacexai.mp4` | 3.60 s | The same move for SpaceXAI, framed a little wider (46 to 53 mm) so the lightning antenna is in shot until the lean. | as OpenAI |
| `plates/closeup_meta.mp4` | 3.60 s | The same move for Meta (silver face, black hair, square glasses): its eyes slide behind the glasses toward the box. | as OpenAI |
| `plates/house_wide.mp4` | 6.00 s | The game's own house camera: the chandelier, the red valance and drapes, the gold boxes with audience bots, the hats of the audience in the foreground. The title cast stands on stage in pools of their own spotlights with the theater dark; from 0.6 s to about 2.8 s the stage lights come up to the game's normal level (Lumen follows a few frames behind, so it reads as a fade-up). A slow push in (65 cm, the field of view 90° to 85°). | 0.4–2.3 s (one bar) for the lights coming up; 2.8–6.0 s lit. |
| `plates/end_stage.mp4` | 9.00 s | Calm: the house camera at full light, the five standing in a row on stage, idle (bobbing, blinking), a very slow push (50 cm, 88° to 84°). The top half is the valance, the chandelier and the painted castle backdrop, busy enough to want the end card's ink veil. | any 7.6 s (four bars) |
| `plates/montage_box_sweat.mp4` | 2.60 s | Cover F's rig: 120 to 140 mm at f/1.4 on the box's face, embarrassed (pink flush, eyes sliding down and away, head turned a little), OpenAI's and SpaceXAI's glowing eyes soft at the edges (SpaceXAI, out of focus, shakes its head in the first second). | 1.0–2.6 s |
| `plates/montage_glare.mp4` | 2.60 s | Cover E's rig: 52 mm, the box big in the middle and surprised, Anthropic (left) and OpenAI (right) close at the frame's edges turned on it with suspicious faces; a slow slide from left to right; the box flinches at 1.9 s. | all |
| `plates/montage_spacexai_angry.mp4` | 2.20 s | SpaceXAI close (58 to 68 mm) on crimson: it starts three-quarter toward the box, snaps to face the camera between 0.35 and 0.75 s, and its eyes go red and angry with a quick head shake (about 1 s). | 0.3–1.4 s |
| `plates/montage_meta_smug.mp4` | 2.20 s | Meta close on a violet ground: smug from 0.3 s (the head swells, a sideways smirk), its glasses turning toward the box. | 0.3–2.2 s |
| `plates/montage_prop.mp4` | 2.40 s | A throw: OpenAI (left, angry red eyes) and the box (right) on a violet-lit stage, 45 mm; OpenAI shakes its head (angry) for its first second; the piggy bank flies from OpenAI in a spinning arc that peaks at the top of the frame (0.45 to 1.05 s), bonks the box in the face, drops to its feet by 1.35 s, and the box jolts into surprised at 1.15 s. | 0.6–1.5 s |

Not in the plates: scene costumes (the title cast wears none; the shows on Play will have them), and motion blur (every frame is rendered from a still world, so fast motion, such as the pig's spin, strobes a little).

## Beats (the trailer's bars) and their footage

For each of draft 1's stand-ins (`trailer_edit.json`, bars 6 to 24): the real moments that can replace it, best first, as `.mp4` in and out times. All clips are 1920 × 1080 with the game's UI; the house camera never moves, so a zoom (`zoom`/`center` or `move`) is up to the edit. Costumes are on in every THE SCENE, FREE TALK, LAST WORD, THE CUT and REACTIONS moment; in SCENE PREP nobody wears one. Every frame was captured with no hitch (`play_show.py` took no screenshot during these shows). On Play the game shows a small burning-bill icon at the bottom right while AI calls run (its money-burn meter); it is the game's own UI. Cut robots lie on the floor where they fell from the cut on, so each entry says where they are.

**Bar 6, Scene Prep opens (1 bar, 1.9 s): the title banner and SCENE n / 4.**
- show3 1.53–3.43: "Scene 1: What's in the Glowing Briefcase?", SCENE 1 / 4, retro-diner backdrop, the scene's description panel.
- show2 8.03–9.93: "Scene 1: The Favor Father", SCENE 1 / 4, Italian villa backdrop.
- show3 521.51–523.41: "Scene 3: League Night, Bathrobe Optional" in big letters, bowling-lanes backdrop (two cut robots lie at the right).

**Bar 7, the role card and the clue, held still (1 bar).**
- show2 10.0–23.7: "The family boss, father of the bride", and the director's note "Clue: the note is about Looks". The card is at the right of the frame (x about 1480–1900, y 20–360); zoom 2.5 or more for it to read on a phone.
- show3 3.5–17.4: "A chatty errand man in a black suit", "Clue: the note is about Props".
- show3 523.5–534.5: "A hot-headed teammate who knows every rule", "Clue: Key word hidden / Never move to the ████." (the blanked word reads as a puzzle).

**Bar 8, props flying in (1 bar).** The four props fly from the wing to the Prop Table at the right of the stage in Scene Prep's first two seconds; they are small at the house camera's distance, so zoom on the table (about x 1150–1350, y 380–470).
- show3 1.6–3.8 (the props land 3.00–3.76: glowing briefcase, gold pocket watch, giant milkshake, giant cheeseburger).
- show2 8.1–10.3 (they land 9.49–10.25: plush horse head, cannoli tray, wedding envelope, bowl of oranges).
- show3 281.6–283.9 (Dino Island: dino egg, meaty drumstick, safety waiver, dino plush, landing 283.06–283.81).

**Bar 9, a line built in the action builder, then Action! (2 + 2 beats).** My moves were set by the driver, not typed key by key: the builder fills step by step over about 2.7 s (the action button lights, then the item chip, the target chip, the whole line at once), then Action! sends it, the builder greys out and the turn line reads "Your move is in. Waiting for the cast..."
- show2 96.0–99.2: "> throw ..." (96.3), "> throw plush horse head at ..." (96.9), "... at @SpaceXAI" with Action! lit (97.5), the whole line `> throw plush horse head at @SpaceXAI: "SpaceXAI, a little gift from the family. Sleep tight."` with "9/15 words" (98.2), sent at about 98.7 (greyed by 98.9). Checked frame by frame.
- show3 324.6–327.5: `> throw dino egg at @Meta: "Meta, catch! Doesn't it feel perfectly safe?"`.
- show3 560.0–562.9: `> throw bowling ball at @Meta: "Meta, your bowling turn! Heads up!"`.

**Bar 10, an act-out in costume (1 bar at 1.5×, so 2.9 s of clip).**
- show2 30.7–34.0: The Favor Father, all five in costume (SpaceXAI a purple top hat, OpenAI a red cap worn backwards, Anthropic a bowler, Meta a newsboy cap, the box a black fedora); the box turns to Meta and its bubble types "Meta, you came on my daughter's wedding day. Speak."
- show3 301.4–305.0: Dino Island (OpenAI in a dino hood): Meta grabs the meaty drumstick ("I have the drumstick for a dinosaur, who wants some?").

**Bar 11, a prop landing on a robot, then a face (2 + 2 beats).**
- show2 115.2–116.4: **the best throw**: the box hurls the plush horse head right across the stage, over Meta, Anthropic and OpenAI, and it lands at SpaceXAI's feet (in the air 115.3–116.0). All five in costume. Zoom on the stage's middle.
- show3 564.3–565.1: the box throws the bowling ball at Meta (in the air 564.4–564.9; it lands at Meta's feet); bowling-lanes backdrop.
- show3 573.5–574.4: Anthropic throws the rolled-up rug down at Center (in the air 573.6–574.2), while its bubble types "Rug is going down at Center, responsibly. Nobody needs to panic about it."
- Faces: show3 567.5–570.7 Meta turns to the box after the bowling ball ("Hello friend, that bowling ball looks wonderful..."); show2 229.6–234 the ballot's "Meta HUMAN?" stamp on my pick. The faces are small at this distance; the plates' close-ups are the sharper choice.

**Bar 12, a second act-out from another scene (1 bar at 2×, so 3.8 s of clip).**
- show3 539.6–543.4: League Night (bowling lanes): Anthropic grabs the rolled-up rug ("Replacing my ruined rug, responsibly...").
- show2 355.4–359.2: The Ring Is Mine (a mine backdrop; OpenAI in a wizard hat, Anthropic in a horned helmet and beard, SpaceXAI in a bob wig): the box climbs the Riser.

**Bars 13, 15, 17, three Free Talk accusations (2 bars, 3.8 s each).** In each, the speaker's own bubble shows the quote's exact words for the whole shot and no other bubble is on screen. Best first:
- show2 144.16–155.23, SpaceXAI: "@Meta, you copied the note's clue too late and hid at Front." (58 chars) held 11 s, SpaceXAI and Meta both in shot, all five in costume. Proof: show2 t=105.88 `NHOS: LOG scene 1, free talk round 1 | Player 1 | stands still | @Player 4, you copied the note's clue too late and hid at Front.` (bar 15's "SpaceXAI looking at Meta").
- show2 206.25–218.48, Meta: "@You, you looked once, then grabbed and threw, so you missed the note." held 12 s, LAST WORD (bar 17's "the AIs closing in on the box"). Proof in the ranked table (#5).
- show2 127.81–132.55, Meta: "@You, the note said look every turn, but you stopped after turn one." (typed in from 127.81, whole from 130.34). Proof in the table (#2). For bar 13 (an AI turned on the box).
- show3 639.88–651.63, Meta: "@You, you never touched the ransom bag. You grabbed my bowling ball instead." held 12 s. Proof in the table (#8).
- show3 133.38–144.48, OpenAI: "SpaceXAI eyed the burger, then claimed it; that prop-focused clue is suspiciously convenient." held 11 s (93 chars: the card would need to cut it; the bubble would then show more words than the card). Proof: show3 t=95.69 `NHOS: LOG scene 1, free talk round 1 | Player 5 | stands still | Player 4 eyed the burger, then claimed it; that prop-focused clue is suspiciously convenient.`
- show2 438.75–443.0, SpaceXAI: "@You, you ignored your ranger role and grabbed props instead." (whole from 440.91; Anthropic's bubble follows at 444.4).

**Bar 19, the ballot, my pick, then the votes (1 bar).**
- show2 223.0–229.6: "YOUR VOTE: pick a name below", the ballot (SpaceXAI, OpenAI, Anthropic, Meta), my pick at 229.0 stamps "Meta HUMAN?" on its ticket; then 234.4–259.5 the votes play out one by one ("Votes for Meta." over each bubble) and the banner "Votes: You 1 · Meta 4." comes at 259.47. Cut 223.0–224.9 + 228.8–229.8 + 259.4–260.5, or speed it.
- show3 453.7–462.8 (pick OpenAI) and the banner "Votes: Anthropic 1 · OpenAI 3." at 482.21.

**Bar 20, the stamp (1 bar, landing about 0.95 s in).** The stamp slams in from about three times its size at the time below and has landed about 0.3 s later; it holds 3.5 s and fades over 1 s.
- show2 261.49: **"Meta is cut." and META IS AN AI** (draft 1 wants Meta). Start the shot at 260.54. SpaceXAI's vote bubble "Votes for Meta. Meta hid at Front, copied the look clue late, and dodged favors." is on screen above SpaceXAI until 264.8 (screenshot 03).
- show3 708.09: META IS AN AI (League Night, bowling lanes; only the box and Anthropic stand).
- show3 484.23: OPENAI IS AN AI (Dino Island). show3 238.43: SPACEXAI IS AN AI (the Glowing Briefcase).

**Bar 21, the reaction after the stamp has slid off (2 bars).**
- show2 300.74–305.92: SpaceXAI, near the slumped Meta (who lies by Anthropic): "Meta got cut but still tried to school us on the note. Classic human slip." (75 chars; whole from 303.48). Proof: show2 t=297.97 `NHOS: LOG scene 1, reactions | Player 1 | stands still | Player 4 got cut but still tried to school us on the note. Classic human slip.` Note: REACTIONS starts at 264.48 but the first reaction waits until 294.24 (the relay retried Meta), so the stage sits still 266–294.
- show2 294.24–299.64: Meta (cut, on the floor): "Thank you for cutting me. My battery is low, but my open source code remains" (cut off mid-sentence by the game).

**Bar 23, YOU ARE THE HUMAN (2 beats), then the win reveal (6 beats).**
- show2 549.29: "You are cut." and the red stamp **YOU ARE THE HUMAN** over the stage (landed by 549.6; spare screenshot). Anthropic's bubble "Votes for you. You ignored the ranger's ring-checking want and chased frying pans instead." is above; the box lies cut at Anthropic's feet.
- The gloat: show2 564.05–568.51, SpaceXAI: "Human caught, frying pan still warm. I win this upgrade cycle." (62 chars).
- The win reveal: show3 739.72–766.10, THE REVEAL, every cut robot back on its feet with "(cut)" over its name, each with a last line: SpaceXAI "You, you fooled us all. Respect the hustle." (742.42–about 746), OpenAI "You reached the finale; clearly the next benchmark needs better bowling detection." (747.21, whole 750.08), Meta (753.40), Anthropic (759.40). Then the end screen's YOU WIN at 786.22 onward (to the file's end, about 800). show2's loss end screen is at 603.71 onward.

**Bars 25–26, the montage.** The plates cover it; from the shows add the horse head (show2 115.3–115.9) or the bowling ball (show3 564.4–564.9).

## For the cover

Moments with the most going on in one frame, written so they can be restaged: the scene and its backdrop, the costumes the game put on (ids from `NHOS: COSTUME`, `Content/NHOS/Data/costumes.json`), what each robot did, and the real line in the bubble. The first four are in show2 and show3, so they can also be pulled as frames from the `.video.mkv`; the last three are from show1, which has no picture.

1. **The horse head in flight** (show2, scene 1, The Favor Father, garden_wedding backdrop, `show2.mp4` 115.3–116.0): the box (fedora) hurls the plush horse head across the stage; it sails over Meta (newsboy_cap), Anthropic (bowler_hat) and OpenAI (ball_cap_back) and lands at SpaceXAI's feet (purple top_hat). My bubble types "SpaceXAI, a little gift from the family. Sleep tight."; seven seconds later Anthropic answers "Let's keep this orderly, you. Nobody needs a horse head today." (show2 t=100.91 `NHOS: LOG scene 1, turn 3 | Player 3 | looks at Player 5 | Let's keep this orderly, Player 5. Nobody needs a horse head today.`).
2. **Meta turns on the box** (show2, scene 1, FREE TALK, 130.4–132.5, screenshot 01): all five in a row in costume; Meta's bubble: "@You, the note said look every turn, but you stopped after turn one." (proof in the ranked table, #2).
3. **YOU ARE THE HUMAN** (show2, scene 2, The Ring Is Mine, dwarf_mine backdrop, 549.4–552): the red stamp over the stage, the box (green hood) cut on the floor at Anthropic's feet (horned_helmet_beard), SpaceXAI (bob_wig) and OpenAI (wizard_hat) standing; Anthropic's vote bubble "You ignored the ranger's ring-checking want and chased frying pans instead." Then SpaceXAI's gloat: "Human caught, frying pan still warm. I win this upgrade cycle."
4. **The bowling ball** (show3, scene 3, League Night, bowling_lanes backdrop, 564.4–564.9): the box (saucepan_helmet) throws the bowling ball at Meta (light-blue ball_cap) right beside it; Anthropic (dark_shades) holds the rolled-up rug; SpaceXAI and OpenAI lie cut at the right. Meta answers "Hello friend, that bowling ball looks wonderful. Might I please take my turn soon?" (proof in the ranked table, #7).

5. **The drumstick throw** (show1, scene 3, Dino Island, jungle_park backdrop, `show1.wav` 595.7 s): the human (box in a wide-brim hat) throws a meaty drumstick at SpaceXAI (in a top hat), who holds the dino egg; OpenAI wears a dino hood. The human's bubble: "SpaceXAI, catch! Does the egg thief want dinner too?". The next beat, SpaceXAI accuses the box: "You's note clue is emoji, yet they never ended lines with questions." (shown at 608.8 s; `NHOS: LOG scene 3, free talk round 1 | Player 3 | stands still | Player 5's note clue is emoji, yet they never ended lines with questions.` at t=589.08, when the turn resolved).
6. **The slip** (show1, scene 1, Pick a Pill, midnight_cubicles backdrop, 34.6 s): all four AIs crowd Center, Meta (black bob wig) beams "I am so thrilled to be here on stage with fellow humans like you." while the box (round glasses and tie) holds the red pill. SpaceXAI (dark shades) is the one who turns on Meta a turn later: "Meta, you said humans like that? Agents don't slip."
7. **The burger accusation** (show1, scene 2, the Glowing Briefcase, retro_diner backdrop, 376.0 s): SpaceXAI (bob wig) and Anthropic (fedora) both look at the box (pompadour wig) in the same turn: "You, your burger talk sounds like a cover." and "You, all that burger chatter is distracting. Eyes on the briefcase, please." OpenAI wears boxing headgear.
