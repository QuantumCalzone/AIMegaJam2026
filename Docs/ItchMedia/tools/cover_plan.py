"""Places a cover candidate before rendering it: projects each robot of cover_shots.json into the 1.26 : 1 frame.

    python Docs/ItchMedia/tools/cover_plan.py A B C

For each robot it prints x (0 is the left edge, 1 the right), the top of a 160 cm robot and its feet (0 is the top
edge, 1 the bottom), its distance from the camera, and its head's height as a share of the frame's (the brief wants
the box's head at 30% or more, two AI heads at 20% or more). The name takes the top third (to about 0.33), so heads
should start below that, and feet above 1 are cut off. A pinhole model with a 36 mm wide sensor, as cover_shots.py
sets the camera; it ignores the robots' widths and gestures, so leave a margin.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASPECT = 1.26
# Each head's height above the floor, in cm (component bounds of the PIE robots, 2026-12-15): the box's cardboard
# head, and the AIs' round heads (Meta's is close to theirs).
HEADS = {"human": (106, 151)}
AI_HEAD = (80, 162)


def plan(c):
    C = c["camera"]
    cam = C["loc"]
    look = C["look"]
    if isinstance(look, str):
        l = c["robots"][look]["loc"]
        look = [l[0], l[1], C.get("look_z", 120)]
    fx = [look[i] - cam[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in fx))
    fwd = [v / n for v in fx]
    rn = math.hypot(fwd[0], fwd[1])
    right = [-fwd[1] / rn, fwd[0] / rn, 0.0]        # the level's +y is to the right of +x
    up = [fwd[1] * right[2] - fwd[2] * right[1], fwd[2] * right[0] - fwd[0] * right[2],
          fwd[0] * right[1] - fwd[1] * right[0]]
    if up[2] < 0:
        up = [-v for v in up]
    hf = math.atan(18.0 / C.get("focal", 35))
    vf = math.atan(math.tan(hf) / ASPECT)
    out = {}
    for pid, r in c["robots"].items():
        p = r["loc"]
        pts = []
        for z in (0, 160) + HEADS.get(pid, AI_HEAD):
            v = [p[0] - cam[0], p[1] - cam[1], z - cam[2]]
            dz = sum(v[i] * fwd[i] for i in range(3))
            sx = sum(v[i] * right[i] for i in range(3)) / dz
            sy = sum(v[i] * up[i] for i in range(3)) / dz
            pts.append((0.5 + 0.5 * sx / math.tan(hf), 0.5 - 0.5 * sy / math.tan(vf), dz))
        out[pid] = {"x": pts[1][0], "top": pts[1][1], "feet": pts[0][1], "dist": pts[0][2],
                    "head": pts[2][1] - pts[3][1], "head_top": pts[3][1], "head_bottom": pts[2][1]}
    return math.degrees(2 * hf), out


def main():
    with open(os.path.join(HERE, "cover_shots.json"), encoding="utf-8") as f:
        d = json.load(f)
    for name in sys.argv[1:] or list(d):
        fov, rows = plan(d[name])
        print(f"{name}: horizontal field of view {fov:.1f} degrees")
        for pid, r in rows.items():
            print(f"  {pid:12s} x {r['x']:.2f}  top {r['top']:.2f}  feet {r['feet']:.2f}  {r['dist']:.0f} cm away  "
                  f"head {r['head']:.0%} of the height ({r['head_top']:.2f} to {r['head_bottom']:.2f})")


if __name__ == "__main__":
    main()
