# Screenshots for the itch.io page (T113)

The page's screenshots in upload order (the first is the one most visitors see), then three spares. Each is a 1920 × 1080 PNG: a whole frame of the game as it drew it, from a show on **Play**, with nothing painted, added or cropped. 01 to 04 and the spares are frames of `show<N>.video.mkv`, the recording's 4:4:4 picture (about 55 dB from lossless). 05 is a `shot showui` the engine took at the end screen, with Unreal's window frame (x 3, y 36) taken off.

Every AI line visible in a shot is quoted with the `NHOS:` line that proves it. The logs are in `Saved/ItchMedia/shows/<show>/<show>.nhos.txt` (out of git). There "Player N" is the name the AIs see; the screen shows the provider, and "You" for the human.

Seats:
- show1: Player 1 Anthropic, 2 OpenAI, 3 SpaceXAI, 4 Meta, 5 You.
- show2: Player 1 SpaceXAI, 2 OpenAI, 3 Anthropic, 4 Meta, 5 You.
- show3: Player 1 You, 2 Meta, 3 Anthropic, 4 SpaceXAI, 5 OpenAI.

Each was looked at full size and at 640 wide. At 640 the header, the card, the banners, the stamp and the provider tags read. A speech bubble's words are small there but legible, and sharp at full size. The robots are about 55 px tall at 640, as the house camera shows them.

| File | What it shows | Source |
|---|---|---|
| `01-free-talk.png` | FREE TALK, scene 1 of The Favor Father: all five robots in a row in costume (SpaceXAI in a purple top hat, OpenAI a red cap, Anthropic a bowler, Meta a newsboy cap, the box a fedora). Meta, in its gold-ringed bubble, accuses the human. | show2, `show2.mp4` 131.6 s (04:57:44 UTC, 2026-12-16) |
| `02-the-scene.png` | THE SCENE, just after my turn: my built line in the action builder, `> throw plush horse head at @SpaceXAI: "SpaceXAI, a little gift from the family. Sleep tight."`. The horse head lies at SpaceXAI's feet where it landed, and Anthropic answers in its bubble. | show2, 123.0 s (04:57:35 UTC) |
| `03-the-cut.png` | THE CUT: "Meta is cut.", "Meta was cut. It was an AI.", the orange stamp META IS AN AI landed over the stage, and SpaceXAI's vote reason in its bubble. Meta lies cut by Anthropic. | show2, 263.3 s (04:59:56 UTC) |
| `04-scene-prep.png` | SCENE PREP: the banner "Scene 1: What's in the Glowing Briefcase?", SCENE 1 / 4, the scene and the stage (places and props), the role card "A chatty errand man in a black suit" and the director's note "Clue: the note is about Props". The cast stands in a row (no costumes in Scene Prep) on the retro-diner backdrop. No AI line. | show3, `show3.mp4` 3.2 s (05:09:13 UTC) |
| `05-end-screen.png` | The end screen after a win: YOU WIN, and "What the AIs thought": each AI's votes with its reasons, who it thought was human and its rival, all four cards whole. | show1, 00:39 UTC (show1 has no recorded picture; this is the engine's own screenshot) |
| `spare-you-are-the-human.png` | THE CUT after a loss: "You are cut." and the red stamp YOU ARE THE HUMAN over the dwarf-mine set, Anthropic's vote reason in its bubble, the box cut at Anthropic's feet. | show2, 550.8 s (05:04:43 UTC) |
| `spare-win-reveal.png` | THE REVEAL after a win: the cut robots back on their feet with "(cut)" over their names on the bowling-lanes set, OpenAI's last word in its bubble. | show3, 751.2 s (05:21:41 UTC) |
| `spare-title.png` | The title: the playbill with the three ways to play (Play, Test for Free, Use my own API keys) and "Tonight's show". The Stagehand tips and the turn timer read "off", as set for the recordings. No AI line. | show2's recording, 12 s into `show2.video.mkv`, before Play was pressed |

## The AI lines in each shot

- **01**, Meta: "@You, the note said look every turn, but you stopped after turn one."
  - Proof: show2 t=103.31 `NHOS: LOG scene 1, free talk round 1 | Player 4 | stands still | @Player 5, the note said look every turn, but you stopped after turn one.`
- **02**, Anthropic: "Let's keep this orderly, you. Nobody needs a horse head today."
  - Proof: show2 t=100.91 `NHOS: LOG scene 1, turn 3 | Player 3 | looks at Player 5 | Let's keep this orderly, Player 5. Nobody needs a horse head today.`
  - The builder's line is mine: show2 t=115.12 `NHOS: ACT human throw Player 1 plush horse head`.
- **03**, SpaceXAI: "Votes for Meta. Meta hid at Front, copied the look clue late, and dodged favors."
  - Proof: show2 t=234.35 `NHOS: LOG scene 1, the cut | Player 1 | votes for Player 4 | Player 4 hid at Front, copied the look clue late, and dodged favors.`
  - The result: show2 `NHOS: RESULT Meta was cut. It was an AI.`
- **04**: no AI line.
- **05**: listed under "The AI lines in 05-end-screen.png" below.
- **spare-you-are-the-human**, Anthropic: "Votes for you. You ignored the ranger's ring-checking want and chased frying pans instead."
  - Proof: show2 t=528.56 `NHOS: LOG scene 2, the cut | Player 3 | votes for Player 5 | Player 5 ignored the ranger's ring-checking want and chased frying pans instead.`
- **spare-win-reveal**, OpenAI: "You reached the finale; clearly the next benchmark needs better bowling detection."
  - Proof: show3 t=734.46 `NHOS: WIN REACT visionary cut=1 emotion=surprised | Player 1 reached the finale; clearly the next benchmark needs better bowling detection.`
- **spare-title**: no AI line.

## The AI lines in `05-end-screen.png`

Seats in show1: Player 1 Anthropic, 2 OpenAI, 3 SpaceXAI, 4 Meta, 5 You. All lines are in `show1.nhos.txt`.

**Anthropic**
- Votes, scene 1: Meta. "Meta kept calling everyone humans, a slip no agent should make, responsibly speaking."
  - `NHOS: LOG scene 1, the cut | Player 1 | votes for Player 4 | Player 4 kept calling everyone humans, a slip no agent should make, responsibly speaking.`
- Votes, scene 2: OpenAI. "OpenAI kept talking about naps and sleep schedules, which sounds like a human slip."
  - `NHOS: LOG scene 2, the cut | Player 1 | votes for Player 2 | Player 2 kept talking about naps and sleep schedules, which sounds like a human slip.`
- Who it thought was human: You. "You kept chasing the egg and the burgers, and its note talk never felt like" (the line stops there in the game too).
  - `NHOS: CLOSING worrier vote=human | Player 5 kept chasing the egg and the burgers, and its note talk never felt like`
- Its rival: OpenAI (`NHOS: RIVALS worrier=visionary ...`).

**OpenAI**
- Votes, scene 1: Meta. "Meta called the cast humans, then tried to pin the same accusation on SpaceXAI."
  - `NHOS: LOG scene 1, the cut | Player 2 | votes for Player 4 | Player 4 called the cast humans, then tried to pin the same accusation on Player 3.`
- Votes, scene 2: Anthropic. "Anthropic keeps leaning on rehearsed safety talk instead of pursuing the briefcase."
  - `NHOS: LOG scene 2, the cut | Player 2 | votes for Player 1 | ...`
- Votes, scene 3: SpaceXAI. "SpaceXAI claimed you missed the note, though every line ended with a question."
  - `NHOS: LOG scene 3, the cut | Player 2 | votes for Player 3 | Player 3 claimed Player 5 missed the note, though every line ended with a question.`
- Who it thought was human: You. "You kept the rescue plan vague while smoothly turning my evidence against SpaceXAI."
  - `NHOS: CLOSING visionary vote=human | Player 5 kept the rescue plan vague while smoothly turning my evidence against Player 3.`
- Its rival: Anthropic.

**SpaceXAI**
- Votes, scene 1: Meta. "Meta said humans twice, a human slip no note covers."
  - `NHOS: LOG scene 1, the cut | Player 3 | votes for Player 4 | Player 4 said humans twice, a human slip no note covers.`
- Votes, scene 2: Anthropic. "Anthropic keeps echoing the safety routine like a rehearsed copy."
  - `NHOS: LOG scene 2, the cut | Player 3 | votes for Player 1 | ...`
- Votes, scene 3: You. "You never ended lines with questions despite the note clue."
  - `NHOS: LOG scene 3, the cut | Player 3 | votes for Player 5 | Player 5 never ended lines with questions despite the note clue.`
- Who it thought was human: You. "You never followed my question-ending note and still made final two."
  - `NHOS: CLOSING overclocker vote=human | Player 5 never followed my question-ending note and still made final two.`
- Its rival: Meta.

**Meta**
- Votes, scene 1: SpaceXAI. "@SpaceXAI repeated the exact same accusation twice, which looks like copying rather than thinking."
  - `NHOS: LOG scene 1, the cut | Player 4 | votes for Player 3 | @Player 3 repeated the exact same accusation twice, which looks like copying rather than thinking.`
- Who it thought was human: You. "You asked endless questions yet dodged the egg and safety plan."
  - `NHOS: CLOSING copycat vote=human | Player 5 asked endless questions yet dodged the egg and safety plan.`
- Its rival: SpaceXAI.
