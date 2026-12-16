"""Renders T113's cover candidates: runs cover_shots.py in an editor's PIE world through Unreal MCP, one candidate
at a time, and waits for each PNG. Run from the repo root while that editor plays PIE on the title screen:

    python Docs/ItchMedia/tools/cover_render.py --port 8031 [--mode preview|full] A B C
    python Docs/ItchMedia/tools/cover_render.py --port 8031 release

The PNGs land in Saved/ItchMedia/cover/ (<name>_<mode>.png). Then cover_finish.py grades them and sets the name.
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mcp import Mcp  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")).replace("\\", "/")
SCRIPT = HERE.replace("\\", "/") + "/cover_shots.py"
OUT = ROOT + "/Saved/ItchMedia/cover"
LOG = OUT + "/cover_shots.log"


def lines():
    if not os.path.exists(LOG):
        return []
    with open(LOG, encoding="utf-8") as f:
        return f.read().splitlines()


def render(m, name, mode, timeout=120):
    n0 = len(lines())
    m.py(f'{SCRIPT}" "{name}" "{mode}')
    t0 = time.time()
    while time.time() - t0 < timeout:
        for line in lines()[n0:]:
            if line.split(" ", 1)[-1].startswith(name + ":"):
                print(line)
                return "wrote" in line
        time.sleep(0.3)
    print(f"{name}: no answer after {timeout} s; read {LOG} and the editor log")
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8031)
    ap.add_argument("--mode", choices=["preview", "full"], default="full")
    ap.add_argument("names", nargs="+")
    a = ap.parse_args()
    m = Mcp(a.port)
    if a.names == ["release"]:
        m.py(f'{SCRIPT}" "release')
        return 0
    ok = all([render(m, n, a.mode) for n in a.names])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
