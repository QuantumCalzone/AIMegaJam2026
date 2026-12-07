"""T122: starting fits for the 8 new costumes, derived from T104's fits of the closest costume.

  python Docs/Art/Costumes/fits_t122.py > fits.json

Each new version's half-extents (cm, mesh axes: across, front, up) come from its model.glb. A fit takes the
reference costume's fit for the same persona and matches the width across (or the size in plan), then lines up
the bottom (hats), the top (pieces that wrap the head) or the centre (glasses). top = z + scale_up x half-up,
as in costumes.json. The tie hangs from each robot's neck, on its chest. The fits were then fixed by eye
(costume_test); the numbers in costumes.json are the final ones.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Docs/Art/Costumes"))
from render import triangles  # noqa: E402


def half(path):
    t = [tr for tr in triangles(path) if len(set(tr)) == 3]
    vs = [v for tr in t for v in tr]
    lo = [min(v[k] for v in vs) for k in range(3)]
    hi = [max(v[k] for v in vs) for k in range(3)]
    return {"across": (hi[0] - lo[0]) * 50, "front": (hi[2] - lo[2]) * 50, "up": (hi[1] - lo[1]) * 50}


COST = json.load(open(ROOT / "Content/NHOS/Data/costumes.json", encoding="utf-8"))["costumes"]
PERS = ["visionary", "worrier", "overclocker", "copycat", "human"]
G = "/Game/NHOS/Stage/Costumes"
# new costume: ({version: mesh name}, test_color, {version: (reference costume, align, match)})
NEW = {
    "aviator_cap": ({"round": "SM_AviatorCap_Round", "cube": "SM_AviatorCap_Cube"}, "#8E4A2C",
                    {"round": ("bob_wig", "top", "across"), "cube": ("bob_wig", "top", "across")}),
    "hard_hat": ({"round": "SM_HardHat_Round"}, "#DDE3E6", {"round": ("fedora", "bottom", "plan")}),
    "newsboy_cap": ({"round": "SM_NewsboyCap_Round"}, "#6B6B30", {"round": ("ball_cap", "bottom", "across")}),
    "bowler_hat": ({"round": "SM_BowlerHat_Round"}, "#55565C", {"round": ("fedora", "bottom", "plan")}),
    "pompadour_wig": ({"round": "SM_PompadourWig_Round", "cube": "SM_PompadourWig_Cube"}, "#121216",
                      {"round": ("bob_wig", "top", "across"), "cube": ("bob_wig", "top", "across")}),
    "boxing_headgear": ({"round": "SM_BoxingHeadgear_Round", "cube": "SM_BoxingHeadgear_Cube"}, "#B8262A",
                        {"round": ("hood", "top", "across"), "cube": ("hood", "top", "across")}),
    "headscarf": ({"round": "SM_Headscarf_Round", "cube": "SM_Headscarf_Cube"}, "#B9A3DE",
                  {"round": ("hood", "top", "across"), "cube": ("hood", "top", "across")}),
}
# the robot's neck (rig z), chest front (rig x), tie length (cm) and HeadSocket (x, z, scale), from BP_Robot
NECK = {"visionary": (78, 22, 32, (0, 158, 1.0)), "worrier": (89, 34, 36, (0, 158, 1.0)),
        "overclocker": (95, 28, 38, (0, 158, 1.0)), "copycat": (77, 16, 30, (0, 151, 0.9)),
        "human": (104, 28, 40, (-2, 162, 1.1))}


def refbox(c, ver):
    return half(ROOT / f"Docs/Art/Costumes/{c}/{ver}/model.glb")


def derive(ref_fit, rb, nb, align, match):
    s3 = ref_fit.get("scale3") or [ref_fit["scale"]] * 3
    if match == "across":
        s = s3[0] * rb["across"] / nb["across"]
    else:
        s = ((s3[0] * rb["across"] + s3[1] * rb["front"]) / 2) / ((nb["across"] + nb["front"]) / 2)
    zr = ref_fit["z"]
    if align == "bottom":
        z = (zr - s3[2] * rb["up"]) + s * nb["up"]
    elif align == "top":
        z = (zr + s3[2] * rb["up"]) - s * nb["up"]
    else:
        z = zr
    return {"scale": round(s, 4), "x": ref_fit["x"], "y": 0.0, "z": round(z, 1), "yaw": 270,
            "top": round(z + s * nb["up"], 1)}


def main():
    out = {}
    for cid, (meshes, color, refs) in NEW.items():
        boxes = {ver: half(ROOT / f"Docs/Art/Costumes/{cid}/{ver}/model.glb") for ver in meshes}
        fit = {}
        for p in PERS:
            ver = "cube" if (p == "human" and "cube" in meshes) else "round"
            rc, align, match = refs[ver]
            rf = COST[rc]["fit"][p]
            fit[p] = {"mesh": ver, **derive(rf, refbox(rc, rf["mesh"]), boxes[ver], align, match)}
        out[cid] = {"meshes": {v: f"{G}/{cid}/{m}.{m}" for v, m in sorted(meshes.items())},
                    "test_color": color, "fit": fit}
    # the tie is the main part, in the seat's color; the glasses are the extra, in a fixed dark brown
    tb = half(ROOT / "Docs/Art/Costumes/round_glasses_tie/tie/model.glb")
    gb = half(ROOT / "Docs/Art/Costumes/round_glasses_tie/glasses/model.glb")
    tie, glasses = {}, {}
    for p, (neck, front, length, (sx, sz, ss)) in NECK.items():
        s = length / (2 * tb["up"]) / ss
        tie[p] = {"mesh": "round", "scale": round(s, 4), "scale3": [round(s, 4), round(s * 0.3, 4), round(s, 4)],
                  "x": round(((front + 2) - sx) / ss, 1), "y": 0.0, "z": round(((neck - length / 2) - sz) / ss, 1),
                  "yaw": 270, "top": 0}
        g = derive(COST["dark_shades"]["fit"][p], refbox("dark_shades", "round"), gb, "centre", "across")
        glasses[p] = {k: g[k] for k in ("scale", "x", "y", "z", "yaw")}
    out["round_glasses_tie"] = {"meshes": {"round": f"{G}/round_glasses_tie/SM_Tie.SM_Tie"}, "test_color": "#6E1E2A",
                                "fit": tie, "extra": {"mesh": f"{G}/round_glasses_tie/SM_RoundGlasses.SM_RoundGlasses",
                                                      "color": "#3B302A", "fit": glasses}}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
