"""Draw a GLB model as flat-shaded clay with Pillow only (T122): a thumbnail and a four-view turntable.

  python Docs/Art/Costumes/render.py <model.glb> [--out DIR] [--size 512]

Saves DIR/thumbnail.png (three-quarter front view, a little from above) and DIR/turntable.png (front, its
right, back, its left), and prints the triangle count and the size. glTF is +Y up and faces +Z. A painter's
algorithm sorts the triangles by depth, which is enough to judge a shape against its view.
"""
import argparse
import json
import math
import struct
from pathlib import Path

from PIL import Image, ImageDraw

COMP = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load_glb(path):
    data = Path(path).read_bytes()
    _, _, _ = struct.unpack_from("<III", data, 0)
    off, gltf, binc = 12, None, b""
    while off < len(data):
        n, kind = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + n]
        if kind == 0x4E4F534A:
            gltf = json.loads(chunk)
        elif kind == 0x004E4942:
            binc = chunk
        off += 8 + n
    return gltf, binc


def accessor(gltf, binc, i):
    a = gltf["accessors"][i]
    bv = gltf["bufferViews"][a["bufferView"]]
    fmt, nc = COMP[a["componentType"]], NCOMP[a["type"]]
    size = struct.calcsize(fmt)
    stride = bv.get("byteStride") or size * nc
    base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    out = []
    for k in range(a["count"]):
        vals = struct.unpack_from(f"<{nc}{fmt}", binc, base + k * stride)
        out.append(vals if nc > 1 else vals[0])
    return out


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def node_matrix(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    tx, ty, tz = n.get("translation", [0, 0, 0])
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    sx, sy, sz = n.get("scale", [1, 1, 1])
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[0][0] * sx, r[0][1] * sy, r[0][2] * sz, tx], [r[1][0] * sx, r[1][1] * sy, r[1][2] * sz, ty],
            [r[2][0] * sx, r[2][1] * sy, r[2][2] * sz, tz], [0, 0, 0, 1]]


def triangles(path):
    gltf, binc = load_glb(path)
    tris = []
    ident = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]

    def walk(ni, parent):
        n = gltf["nodes"][ni]
        m = mat_mul(parent, node_matrix(n))
        if "mesh" in n:
            for prim in gltf["meshes"][n["mesh"]]["primitives"]:
                pos = accessor(gltf, binc, prim["attributes"]["POSITION"])
                pos = [tuple(m[r][0] * p[0] + m[r][1] * p[1] + m[r][2] * p[2] + m[r][3] for r in range(3)) for p in pos]
                idx = accessor(gltf, binc, prim["indices"]) if "indices" in prim else list(range(len(pos)))
                tris.extend([(pos[idx[i]], pos[idx[i + 1]], pos[idx[i + 2]]) for i in range(0, len(idx) - 2, 3)])
        for c in n.get("children", []):
            walk(c, m)

    scene = gltf["scenes"][gltf.get("scene", 0)]
    for ni in scene["nodes"]:
        walk(ni, ident)
    return tris


def draw(tris, size, yaw, pitch, box):
    (x0, y0, z0), (x1, y1, z1) = box
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    ext = max(x1 - x0, y1 - y0, z1 - z0) or 1
    cyw, syw, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    light = (-0.45, 0.65, 0.62)
    img = Image.new("RGB", (size, size), (200, 200, 196))
    d = ImageDraw.Draw(img)
    proj = []
    for t in tris:
        pts = []
        for (x, y, z) in t:
            x, y, z = x - cx, y - cy, z - cz
            x, z = x * cyw + z * syw, -x * syw + z * cyw          # turn about +Y
            y, z = y * cp - z * sp, y * sp + z * cp                # tilt to look down
            pts.append((x, y, z))
        (ax, ay, az), (bx, by, bz), (qx, qy, qz) = pts
        ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, qx - ax, qy - ay, qz - az
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz)
        if ln < 1e-12:
            continue                                               # a cut (degenerate) triangle
        nx, ny, nz = nx / ln, ny / ln, nz / ln
        if nz < 0:
            nx, ny, nz = -nx, -ny, -nz                             # two-sided: shells show their inside
        shade = 0.28 + 0.72 * max(0.0, nx * light[0] + ny * light[1] + nz * light[2])
        proj.append(((az + bz + qz) / 3, pts, shade))
    proj.sort(key=lambda p: p[0])
    s = size * 0.86 / ext
    for _, pts, shade in proj:
        c = int(205 * shade)
        d.polygon([(size / 2 + p[0] * s, size / 2 - p[1] * s) for p in pts], fill=(c, int(c * 0.93), int(c * 0.86)))
    return img


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("glb")
    p.add_argument("--out")
    p.add_argument("--size", type=int, default=512)
    a = p.parse_args()
    out = Path(a.out or Path(a.glb).parent)
    tris = triangles(a.glb)
    xs = [v[0] for t in tris for v in t]
    ys = [v[1] for t in tris for v in t]
    zs = [v[2] for t in tris for v in t]
    box = ((min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)))
    draw(tris, a.size, math.radians(-30), math.radians(18), box).save(out / "thumbnail.png")
    strip = Image.new("RGB", (a.size * 2, a.size // 2))
    for i, yaw in enumerate((0, -90, 180, 90)):
        strip.paste(draw(tris, a.size // 2, math.radians(yaw), math.radians(10), box), (i * a.size // 2, 0))
    strip.save(out / "turntable.png")
    size = [round(box[1][k] - box[0][k], 4) for k in range(3)]
    print(f"{a.glb}: {len(tris)} triangles, size {size} (x, y up, z front)")


if __name__ == "__main__":
    main()
