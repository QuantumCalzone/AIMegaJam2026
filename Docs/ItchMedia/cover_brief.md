# Cover brief: what makes a stranger click (T113)

**Summary.** On itch.io our cover shows at about 250 × 200 px on a white page (172 × 137 on a phone), beside tiles that mostly lead with one big face, while candidates A, B and C lead with the name and a row of five small robots that nobody reacts to. The new cover must make a stranger ask "why are those robots staring at the cardboard one?" in one second: the box big, lit and scared, the AIs turned on it, and the name smaller, at the bottom.

Research on 2026-12-15, signed out, in the built-in browser at 1:1: about 230 different tiles in 11 grids (popular, top rated, new & popular, free; tags comedy, social-deduction, robots, ai, llm, party-game; the jam's entries). Faces and name placement were judged by eye by one viewer. "15 of 30" means 15 of the 30 tiles I looked at in that grid.

## What the grids show

1. **The tile is small and the page is white.** Every grid sits on white (#fff). Measured tiles: 255 × 202 in a 1366 px window, 249 × 198 at 1600, 259 × 206 at 1920, 172 × 137 on a 375 px phone. Never 315 × 250. Dark is no difference: 17 of the 31 neighbour tiles in our four captures average under 90 of 255 in brightness (ours: 74 to 106).
2. **One big face wins the big grids.** The tiles my eye went to first lead with one face whose head is a quarter of the tile's height or more, mostly looking straight out: about 15 of 30 in popular, 13 of 24 in top rated, 25 of 36 in comedy. Small-headed groups and plain logos are the tiles that fade.
3. **Comedy shows a reaction, not a pose.** At least 4 of 36 comedy tiles show a face mid-reaction (a sweating grimace, a worried blush, a scream, a sulk); three carry a caption joke (labels on the suitors, twice; "it's a rejection sim"). The one full-figure group shot in the 36 is among the tiles that fade.
4. **Social deduction sells suspicion by singling one out.** Its strongest tiles light or enlarge one member of a crowd or lineup (4 of 36: one crewmate in front, one lit face among dark ones, the one green figure of five, the one lit card of three) or show one watching eye (1). Flat lineups facing out (our jam cover; six robots in a row in the robots tag) read as group photos.
5. **The name is on almost every tile; a hook line is rare.** Name shown: 29 of 30 in popular, 20 of 24 in top rated, 31 of 36 in comedy. On face-led tiles it mostly sits in the bottom third, over the body (about 15 of 25 in comedy); a band across the top is mostly on logo and scene tiles. A line besides the name and status stamps ("DEMO", "EARLY ACCESS"): about 11 of ~230, 2 to 6 words each. Three in social deduction name the suspicion: "Find the traitor", "Trust no one", "The killer is among them."
6. **Our niche tags are weak; the big grids are not.** social-deduction (310 games), llm (95) and ai (1,258) are full of dark scenes, logos and UI screenshots (6 of 24 in llm). Our live jam tile is 16th in social deduction and out-contrasts most of its neighbours. Popular and comedy (22,532 games) are where strangers come from, and there the face-led tiles beat us. In the jam, 35 of 90 sampled titles are about films, takes or cuts, so a stage look is the norm there.
7. **GIF covers don't move in the grid.** 50 of 360 tiles (14%) in 10 grids are GIFs (comedy 4 of 36, social deduction 1, llm 0). A GIF shows its first frame and plays only while hovered (two stayed still for 1.5 and 3 s; one played on hover). Popular has 4 GIFs in its top 9, each pulling with its still frame (a big face or bold flat lettering).

## Why A, B and C fail

- **A:** the gold name is the biggest bright thing; under it five robots stand in a row, heads 14 to 18% of the tile's height, all facing us. The AIs' side-eye is in eyes about 5 px wide at grid size, so nobody seems to look at anybody.
- **B:** the same row, smaller (heads 12 to 14%), behind the stage edge and the hats; in the squint it is a violet block with a gold band.
- **C:** the box is finally big (head about 24%), but the AIs stand in a row facing the camera and the box's worried glance is a few pixels; the name sits on a busy red-and-gold set.
- **Jam cover:** the warmest, but five across, all facing us: a group photo.
- **In the grid test** (A, B, C and the jam cover in popular, comedy, social deduction and the jam): my eye went first to the big faces (popular's top row; comedy's three labelled suitors on pink; the jam's giant face with yellow lettering), and to ours after them. In social deduction, ours and the three-card tile pull first. Ours is not dull: A, B and C rank 1st or 2nd of 9 for big-shape contrast in popular and social deduction (C 2nd, A and B 4th in comedy), 3rd or 4th for colour everywhere; the jam cover ranks 4th to 7th for contrast. But the light shape is the lit floor and spotlight pool, not a face: in the squint, ours is a dark block, a gold band and a pale smear. **It is a subject problem, not a colour problem.**

## The brief

- **In one second** a stranger must ask "why are those robots staring at the cardboard one?" and get the answer from the box's eyes: a scared human is in there.
- **Composition.** One focal subject: the box's head, at least 30% of the tile's height (57 px of 189; 41 px on a phone), lit hardest, its eyes wide and readable. At most four faces, two of them big (at least one AI head 20% of the height or more). No row of five. Show suspicion with heads and bodies turned to the box (three-quarter), not with pupils. The AIs look at the box; the box looks at us or, wide-eyed, at them. Keep the top 40% for faces.
- **Colour and light.** The box's teal (#3FD0C9) is the largest light, saturated shape, on a dark ground (the plain flat with a crimson or violet gel). Nothing on the floor or behind is brighter than the box's face.
- **Text.** The name in `cover_title.py`'s style, in the bottom third, over bodies, never over a face, no more than a quarter of the tile's height; each line's capitals at least 9% of the height (12 px on a phone). At most one hook line of four words or fewer, capitals at least 7% of the height, as a stamp or in the game's speech-bubble style. The grid shows only the first ~35 characters of the short description ("A 15-minute social-deduction game: …"), so the hook should lead there too.
- **Check.** Run `grid_test.py` in `comedy` and `popular`. In the `_squint` file, hide the name with a thumb: a face and someone staring at it must still be the first thing you see.

## Hook lines, ranked

1. "You're the only human." The game's own opening line, true in every mode, and it names what the picture shows.
2. "Fool four real AIs." The draw no comedy tile I saw claims; true on Play and with your own keys (Test for Free uses pre-written lines).
3. "Act robotic. They're watching." Tension and comedy in the imperative, like "Trust no one".
4. "Real AIs. One fake robot."
5. "One of these robots is human." Six words: the trailer's line; better on the page than at phone size.

## Cover concepts, ranked

What the engine can stage is in [T113's findings](../tasks/T113.md), "Look and cover candidates".

1. **Caught in the spotlight** (a and c merged). The box in the centre under its own hard spot, head 35 to 40% of the tile, `scared`, eyes to the lens. Two AIs close to the camera at the frame's edges, cropped by it, heads 20% or more: the left one `suspicious` (its eyes slide to the box), the right one turned three-quarter to the box with `angry` (SpaceXAI's red LED eyes). The other two soft behind. Leans on: a long lens and depth of field, re-aimed spots, Emote and pause, the turn ("mix"), and moving robots close, where name tags stack. First because it is the only one with a big human-eyed face, two readable accusers and the costume joke at once.
2. **The eyes** (c, kept). The box's head fills 60 to 70% of the tile's height, eyes wide at us; behind it, out of focus, the AIs' LED eyes glow (one red), all aimed at it. Leans on: depth of field, `scared`, the emissive eyes, and the box's texture holding up this close. Second: the boldest at 172 px, but the AIs become lights, so "AI" rests on the name and the hook.
3. **Over the box's shoulder** (a, changed). The box's cardboard corner and antenna large and soft in the foreground; four AI faces crowd the lens, glaring. Changed from a view from inside the head, which would hide the costume, the joke. Third: four big faces with eye contact pull, but the human is a blurred edge.
4. **Caught mid-act** (b, demoted). Better as screenshot 1 and in the trailer. As a cover only framed tight (box, one AI, one prop in the air) with a real line of five words or fewer. Last: too many parts for 250 px, most real lines are longer, and HighResShot leaves out the game's UI, so the bubble may need a 1920 × 1080 window capture.

## A GIF cover?

Not now. The grid shows a GIF's first frame and plays it only on hover, so a GIF cannot rescue a weak still, and 256 colours band the Lumen gradients and the depth-of-field blur. If made later, frame 1 is the approved still, and the three seconds are: 0 to 1 s hold; 1 to 2 s the two AIs turn fully to the box; 2 to 3 s the box trembles (its wave) and its eyes dart from one to the other; then back to frame 1. It needs the `.gitattributes` rule from T113 step 5.

## What I could not find out

- Click rates: itch.io doesn't publish them, and grid rank reflects a game's popularity, not its tile.
- Signed-in views, the front page, recommendations and collections: not checked.
- Whether GIFs play on phones (no hover), and itch.io's GIF size limit (behind sign-in).
- Whether HighResShot keeps the speech bubble and the name tags, whether `scared` lets the box look into the lens, and whether the box head renders from inside (concept 3's original form).
- Skewed samples: popular, free and new & popular share most of their games, two-thirds of them visual novels; the jam grid is in random order (12 tiles seen); social deduction has 310 games and llm 95.

## Files

- `Docs/ItchMedia/tools/grid_test.py`: how to run it and how to take new captures are in its header.
- `Saved/ItchMedia/grid/`: the captures (`popular`, `comedy`, `social_deduction`, `jam_entries`) with their slot files, and the test results in `out/`. Out of git: they show other people's covers and are for our own comparison only.
