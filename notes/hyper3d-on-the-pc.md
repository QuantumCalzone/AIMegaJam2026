# Making 3D models with Hyper3D on the PC

The PC reaches Hyper3D Rodin through a claude.ai custom connector (URL `https://api.hyper3d.com/api/mcp`), signed in with the user's Business account; there is no key file. A session sees its tools once the user connects it. T122 made 13 costume models this way.

- The flow: `rodin_create_uploads` gives presigned PUT URLs, so PUT each image's bytes with a script. `rodin_generate` returns at once (queued); `rodin_wait` waits 45 s at most; `rodin_get_result` gives signed links, and `base_basic_pbr.glb` is the model. Gen-2.5-Medium costs 0.5 credits. The tools report no cost, so count calls; the wallet on hyper3d.ai has the figure.
- A leftover painted out in gray becomes a hole in the model; painted in the object's own color, a bump. A prompt alone ("no ears") didn't remove one.
- Text only makes good boxy shapes, but can miss: it gave a box with a tuft for a cube wig.
- Rodin fills a ring (glasses) with a thin lens disc. `Docs/Art/Costumes/round_glasses_tie/glasses/log.json` says how it was cut out.
- `Docs/Art/Costumes/render.py` draws a GLB's thumbnail and turntable with Pillow only; this PC has no numpy. The details are under "Findings" in `Docs/tasks/T122.md`.

- Delete if: the PC loses the connector, or a task replaces Rodin.
- Last confirmed useful: 2026-12-07
