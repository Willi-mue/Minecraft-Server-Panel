"""Draws a building of tools/places/ as a PNG with the real block textures, seen from above at an angle.

Run from the repo root (needs Pillow and data/map/ with blocks.json + atlas.png from the live map):
  python -I datapacks/tools/preview_place.py <place> <out.png> [--variant 1] [--turns 0,2] [--cut y=6] [--report blocks.json]
--turns  camera: 0 = from the south-east, 1 = north-east, 2 = north-west, 3 = south-west (several: side by side)
--cut    hides everything above y, or in front: "y=6", "x=9" / "z=9" keep the cells up to there; ">": "z>9" keeps the rest
--report checks every block state too (block report of the server jar)
Not drawn like in the game: fronts of cube blocks (barrel, furnace, pumpkin), banners' patterns; animals are pink boxes.
"""
import argparse
import gzip
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import gen_places as gp  # noqa: E402

A, H = 16, 19  # half width and height of a block in pixels
SKY = (150, 190, 226)
MAP = Path("data/map")
FACES = ("up", "down", "north", "south", "west", "east")
STEP = {"up": (0, 1, 0), "down": (0, -1, 0), "north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}
LIT = {"up": 1.0, "x": 0.62, "z": 0.8}


def rotate(x, z, turn, w, d):
    return ((x, z), (z, w - x), (w - x, d - z), (d - z, x))[turn]


def seen(face, turn):
    """'up', 'x' (right side) or 'z' (left side) if the camera sees this face."""
    if face in ("up", "down"):
        return "up" if face == "up" else None
    dx, _, dz = STEP[face]
    x, z = rotate(dx, dz, turn, 0, 0)
    return "x" if x > 0 else "z" if z > 0 else None


class Blocks:
    def __init__(self, biome):
        raw = (MAP / "blocks.json").read_bytes()
        data = json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)
        self.atlas = Image.open(MAP / "atlas.png").convert("RGBA")
        self.shapes = data["shapes"]
        self.biome = next(b for b in data["biomes"] if b["name"] == f"minecraft:{biome}")
        self.by_name = {}
        for b in data["blocks"]:
            m = re.fullmatch(r"minecraft:([a-z_0-9]+)(?:\[(.*)\])?", b["name"])
            if m:
                props = dict(p.split("=") for p in m[2].split(",")) if m[2] else {}
                self.by_name.setdefault(m[1], []).append((props, b))
        self.sprites = {}

    def find(self, name, props):
        return max(self.by_name.get(name, [({}, None)]),
                   key=lambda e: sum(1 if props.get(k) == v else -1 if k in props else -0.1 for k, v in e[0].items()))[1]

    def solid(self, name, props):
        b = self.find(name, props)
        return bool(b) and b["kind"] == "cube" and not b.get("transparent") and "box" not in b and "shape" not in b

    def texture(self, i, tint):
        per = self.atlas.width // 16
        t = self.atlas.crop((i % per * 16, i // per * 16, i % per * 16 + 16, i // per * 16 + 16))
        if tint:
            t = Image.merge("RGBA", [c.point(lambda v, k=k: v * k // 255) for c, k in zip(t.split()[:3], tint)] + [t.split()[3]])
        return t

    def quads(self, name, props, hidden):
        """(face, three corners for uv (u0,v0) (u1,v0) (u0,v1) in 1/16 block, uv, texture)."""
        b = self.find(name, props)
        out = []
        if name in ("campfire", "soul_campfire"):
            log, fire = self.find("spruce_log", {}), props.get("lit", "true") == "true"
            b = dict(log, box=[1, 0, 1, 15, 6, 15], top=self.find("magma_block" if fire else "coal_block", {})["top"])
        elif b is None or b["kind"] == "none" and not b.get("shape"):
            b = {"kind": "cube", "top": 0, "side": 0, "bottom": 0, "box": [5, 0, 5, 11, 6, 11]}
        tint = tuple(self.biome[b["tint"]]) if isinstance(b.get("tint"), str) and b["tint"] in self.biome else None
        if isinstance(b.get("tint"), dict):
            tint = tuple(b["tint"]["fixed"])
        bits = b.get("tinted", 0)
        tex = [b["top"], b["side"], b["bottom"], *b.get("extra", [])]
        plane = lambda c, i, t: out.append(
            ("up" if c[0][1] == c[1][1] == c[2][1] else "z", c, (0, 0, 16, 16), self.texture(i, t)))
        if name in ("ladder", "vine", "glow_lichen"):
            on = [gp.gs.OPP[props["facing"]]] if name == "ladder" else [k for k in gp.gs.DIRS if props.get(k) == "true"]
            for k in on:
                c = {"north": ((0, 16, 1), (16, 16, 1), (0, 0, 1)), "south": ((0, 16, 15), (16, 16, 15), (0, 0, 15)),
                     "west": ((1, 16, 0), (1, 16, 16), (1, 0, 0)), "east": ((15, 16, 0), (15, 16, 16), (15, 0, 0))}[k]
                plane(c, b["top"], tint)
            return out
        if b["kind"] == "cross":
            for c in (((1, 16, 1), (15, 16, 15), (1, 0, 1)), ((1, 16, 15), (15, 16, 1), (1, 0, 15))):
                plane(c, b["top"], tint)
            return out
        if b["kind"] == "flat":
            plane(((0, 1, 0), (16, 1, 0), (0, 1, 16)), b["top"], tint)
            return out
        if b.get("shape"):
            parts = [(p[:6], [p[6 + f * 5:11 + f * 5] for f in range(6)]) for p in self.shapes[b["shape"]]]
        else:
            x0, y0, z0, x1, y1, z1 = box = b.get("box", [0, 0, 0, 16, 16, 16])
            if name == "water":
                box = [0, 0, 0, 16, 16 if hidden.get("water") else 14, 16]
                x0, y0, z0, x1, y1, z1 = box
            if name == "snow":
                y1 = 2 * int(props.get("layers", 1))
                box = [0, 0, 0, 16, y1, 16]
            v = (16 - y1, 16 - y0)
            parts = [(box, [(x0, z0, x1, z1, 0), (x0, z0, x1, z1, 2), (16 - x1, v[0], 16 - x0, v[1], 1), (x0, v[0], x1, v[1], 1),
                            (z0, v[0], z1, v[1], 1), (16 - z1, v[0], 16 - z0, v[1], 1)])]
        axis = props.get("axis", "y")
        for (x0, y0, z0, x1, y1, z1), faces in parts:
            corners = {
                "up": ((x0, y1, z0), (x1, y1, z0), (x0, y1, z1)), "down": ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0)),
                "north": ((x1, y1, z0), (x0, y1, z0), (x1, y0, z0)), "south": ((x0, y1, z1), (x1, y1, z1), (x0, y0, z1)),
                "west": ((x0, y1, z0), (x0, y1, z1), (x0, y0, z0)), "east": ((x1, y1, z1), (x1, y1, z0), (x1, y0, z1))}
            for i, face in enumerate(FACES):
                u0, v0, u1, v1, slot = faces[i]
                edge = {"up": y1 == 16, "down": y0 == 0, "north": z0 == 0, "south": z1 == 16,
                        "west": x0 == 0, "east": x1 == 16}[face]
                if u0 == 255 or edge and hidden.get(face):
                    continue
                turned = False
                if axis != "y" and not b.get("shape"):
                    end = {"x": ("west", "east"), "z": ("north", "south")}[axis]
                    slot = 0 if face in end else 1
                    turned = slot == 1 and not (axis == "z" and face in ("up", "down"))
                bit = {"up": 1, "down": 4}.get(face, 2)
                use = tint if bits & bit else None
                t = self.texture(tex[slot] if slot < len(tex) else b["side"], use)
                if b.get("overlay") and face not in ("up", "down"):
                    t = Image.alpha_composite(t, self.texture(b["overlay"], tint))
                if name in ("water", "bubble_column"):
                    t.putalpha(170)
                out.append((face, corners[face], (u0, v0, u1, v1), t.transpose(Image.ROTATE_90) if turned else t))
        return out

    def sprite(self, name, props, hidden, turn, dark):
        key = (name, tuple(sorted(props.items())), tuple(sorted(hidden.items())), turn, dark)
        if key in self.sprites:
            return self.sprites[key]
        M = A  # margin: models may stick out of their cell
        img = Image.new("RGBA", (2 * A + 2 * M, 2 * A + H + 2 * M))

        def screen(p):
            x, z = rotate(p[0], p[2], turn, 16, 16)
            return M + A + (x - z) * A / 16, M + H + (x + z) * A / 32 - p[1] * H / 16

        faces = []
        for face, c, uv, t in self.quads(name, props, hidden):
            side = "z" if face == "z" else seen(face, turn)
            if side:
                mid = [(c[1][i] + c[2][i]) / 2 for i in range(3)]
                x, z = rotate(mid[0], mid[2], turn, 16, 16)
                faces.append((x + z + mid[1], side, c, uv, t))
        for _, side, c, (u0, v0, u1, v1), t in sorted(faces, key=lambda f: f[0]):
            (ax, ay), (bx, by), (cx, cy) = map(screen, c)
            det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(det) < 1e-6 or u0 == u1 or v0 == v1:
                continue
            iu = ((cy - ay) / det, -(cx - ax) / det)
            iv = (-(by - ay) / det, (bx - ax) / det)
            du, dv = u1 - u0, v1 - v0
            co = (iu[0] * du, iu[1] * du, u0 - (iu[0] * ax + iu[1] * ay) * du,
                  iv[0] * dv, iv[1] * dv, v0 - (iv[0] * ax + iv[1] * ay) * dv)
            f = LIT[side] * (0.68 if dark else 1)
            t = Image.merge("RGBA", [ch.point(lambda v: int(v * f)) for ch in t.split()[:3]] + [t.split()[3]])
            wide = t.resize((18, 18), Image.NEAREST, (0, 0, 16, 16))  # one pixel of edge around, else gaps between blocks
            wide.paste(t.crop((0, 0, 16, 1)), (1, 0)), wide.paste(t.crop((0, 15, 16, 16)), (1, 17))
            wide.paste(t.crop((0, 0, 1, 16)), (0, 1)), wide.paste(t.crop((15, 0, 16, 16)), (17, 1))
            wide.paste(t, (1, 1))
            co = (*co[:2], co[2] + 1, *co[3:5], co[5] + 1)
            layer = wide.transform(img.size, Image.AFFINE, co, Image.NEAREST)
            mask = Image.new("L", img.size)
            ImageDraw.Draw(mask).polygon([(ax, ay), (bx, by), (bx + cx - ax, by + cy - ay), (cx, cy)], fill=255)
            clear = Image.new("RGBA", img.size)
            img.alpha_composite(Image.composite(layer, clear, mask))
        self.sprites[key] = img
        return img


def draw(t, place, blocks, turn, cut):
    w, h, d = t.size
    g, margin = place["ground"], 4
    cells = {p: (n, pr) for p, (n, pr, _) in t.b.items()}
    for x in range(-margin, w + margin):
        for z in range(-margin, d + margin):
            for y in range(max(0, g - 2), g + 1):  # the terrain around
                cells.setdefault((x, y, z), gp.gs.parse(place["soil"]))
    if cut:
        axis, op, n = re.fullmatch(r"([xyz])([=>])(\d+)", cut).groups()
        i, n = "xyz".index(axis), int(n)
        cells = {p: c for p, c in cells.items() if (p[i] <= n if op == "=" else p[i] > n)}
    top = {}
    for (x, y, z), (n, pr) in cells.items():
        if blocks.solid(n, pr) or n.endswith(("_leaves", "_stairs", "_slab")):
            top[x, z] = max(top.get((x, z), -1), y)
    W, D = w + 2 * margin, d + 2 * margin
    img = Image.new("RGBA", ((W + D) * A + 4 * A, (W + D) * A // 2 + (h + 3) * H + 4 * A), (*SKY, 255))
    oy = (h + 2) * H + A

    def at(x, y, z):
        x, z = rotate(x + margin, z + margin, turn, W - 1, D - 1)
        return x, z, D * A + (x - z) * A, oy + (x + z) * A // 2 - y * H

    jobs = []
    solid = {p for p, (n, pr) in cells.items() if blocks.solid(n, pr)}
    for (x, y, z), (n, pr) in cells.items():
        if n in ("air", "jigsaw"):
            continue
        hidden = {f: True for f, (dx, dy, dz) in STEP.items() if (x + dx, y + dy, z + dz) in solid
                  or n in ("water", "bubble_column")
                  and cells.get((x + dx, y + dy, z + dz), ("",))[0] in ("water", "bubble_column")}
        if n == "water" and cells.get((x, y + 1, z), ("",))[0] == "water":
            hidden["water"] = True
        if all(hidden.get(f) for f in FACES if seen(f, turn)):
            continue
        rx, rz, sx, sy = at(x, y, z)
        jobs.append((rx + rz + y, y, sx, sy, blocks.sprite(n, pr, hidden, turn, top.get((x, z), -1) > y)))
    pink = Image.new("RGBA", (A, A), (240, 80, 200, 220))
    for e in t.entities:
        x, y, z = e["blockPos"]
        if (x, y, z) in cells or not cut:
            rx, rz, sx, sy = at(x, y, z)
            jobs.append((rx + rz + y + 0.5, y, sx + A, sy + A, pink))
    side = turn in (1, 3)
    shift = (W if side else D) - D  # turned by a quarter, width and depth change places
    for _, _, sx, sy, sprite in sorted(jobs, key=lambda j: j[:2]):
        img.alpha_composite(sprite, (max(0, sx + shift * A), max(0, sy - H)))
    return img.crop(ImageChops.difference(img.convert("RGB"), Image.new("RGB", img.size, SKY)).getbbox())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("place")
    ap.add_argument("out")
    ap.add_argument("--variant", type=int, default=1)
    ap.add_argument("--turns", default="0,2")
    ap.add_argument("--cut")
    ap.add_argument("--report")
    a = ap.parse_args()
    place, t = gp.load(a.place).PLACE, gp.template(a.place, a.variant)
    t.finish()
    if a.report:
        gp.check_states(t, json.loads(Path(a.report).read_text(encoding="utf-8")))
    blocks = Blocks(place["look"])
    views = [draw(t, place, blocks, int(k), a.cut) for k in a.turns.split(",")]
    img = Image.new("RGB", (sum(v.width for v in views), max(v.height for v in views)), SKY)
    x = 0
    for v in views:
        img.paste(v.convert("RGB"), (x, img.height - v.height))
        x += v.width
    if img.width > 2000:
        img = img.resize((2000, img.height * 2000 // img.width), Image.LANCZOS)
    img.save(a.out)
    print(a.out, img.size, "template", t.size, len(t.b), "blocks,", len(t.entities), "entities")


if __name__ == "__main__":
    main()
