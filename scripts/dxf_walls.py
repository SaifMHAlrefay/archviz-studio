#!/usr/bin/env python3
"""Parse an ASCII DXF (LINE and LWPOLYLINE entities on chosen layers), convert units to metres,
and build wall meshes (thickness x height) along each segment in Blender.

    python dxf_walls.py plan.dxf --layers A-WALL,WALLS          # list segments and units
    In Blender: ns = {}; exec(open(PATH).read(), ns)
                ns["build_walls"](r"C:/proj/plan.dxf", layers=["A-WALL"], height=3.0, thickness=0.2)
    python dxf_walls.py --selftest
Binary DXF and DWG are not supported: save as ASCII DXF from the CAD tool first.
"""
import argparse
import math
import sys

try:
    import bpy
    import bmesh
    from mathutils import Matrix
except ImportError:
    bpy = None

UNITS = {0: 1.0, 1: 0.0254, 2: 0.3048, 4: 0.001, 5: 0.01, 6: 1.0}   # $INSUNITS -> metres


def pairs(text):
    lines = text.splitlines()
    for i in range(0, len(lines) - 1, 2):
        yield lines[i].strip(), lines[i + 1].strip()


def parse_dxf(text, layers=None):
    """Return (segments_in_drawing_units, metres_per_unit). Segment = ((x1,y1),(x2,y2), layer)."""
    insunits, segs = 0, []
    it = list(pairs(text))
    for i, (c, v) in enumerate(it):
        if c == "9" and v == "$INSUNITS":
            insunits = int(it[i + 1][1])
            break
    in_entities, ent, data = False, None, []

    def flush():
        if not ent:
            return
        lay = next((v for c, v in data if c == "8"), "0")
        if layers and lay not in layers:
            return
        if ent == "LINE":
            d = {c: float(v) for c, v in data if c in ("10", "20", "11", "21")}
            segs.append(((d["10"], d["20"]), (d["11"], d["21"]), lay))
        elif ent == "LWPOLYLINE":
            xs = [float(v) for c, v in data if c == "10"]
            ys = [float(v) for c, v in data if c == "20"]
            closed = any(c == "70" and int(v) & 1 for c, v in data)
            pts = list(zip(xs, ys))
            for a, b in zip(pts, pts[1:] + (pts[:1] if closed else [])):
                segs.append((a, b, lay))

    for c, v in it:
        if c == "2" and v == "ENTITIES":
            in_entities = True
            continue
        if not in_entities:
            continue
        if c == "0":
            flush()
            if v == "ENDSEC":
                break
            ent, data = v, []
        else:
            data.append((c, v))
    return segs, UNITS.get(insunits, 1.0)


def build_walls(path_or_text, layers=None, height=3.0, thickness=0.2, name="Walls"):
    if bpy is None:
        raise RuntimeError("run inside Blender")
    text = path_or_text if "\n" in path_or_text else open(path_or_text, encoding="utf-8", errors="ignore").read()
    segs, mpu = parse_dxf(text, layers)
    bm = bmesh.new()
    total = 0.0
    for (x1, y1), (x2, y2), _ in segs:
        x1, y1, x2, y2 = x1 * mpu, y1 * mpu, x2 * mpu, y2 * mpu
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 1e-4:
            continue
        total += L
        v = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=(L + thickness, thickness, height), verts=v)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.atan2(y2 - y1, x2 - x1), 3, "Z"), verts=v)
        bmesh.ops.translate(bm, vec=((x1 + x2) / 2, (y1 + y2) / 2, height / 2), verts=v)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return {"object": ob.name, "segments": len(segs), "total_wall_length_m": round(total, 3), "unit_m": mpu}


def _sample():
    rows = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC",
            "0", "SECTION", "2", "ENTITIES",
            "0", "LWPOLYLINE", "8", "A-WALL", "90", "4", "70", "1",
            "10", "0", "20", "0", "10", "10000", "20", "0", "10", "10000", "20", "6000", "10", "0", "20", "6000",
            "0", "LINE", "8", "A-FURN", "10", "0", "20", "0", "11", "500", "21", "500",
            "0", "ENDSEC", "0", "E" + "OF"]
    return "\n".join(rows) + "\n"


def selftest():
    sample = _sample()
    segs, mpu = parse_dxf(sample, layers={"A-WALL"})
    assert mpu == 0.001 and len(segs) == 4, (segs, mpu)
    perim = sum(math.dist(a, b) for a, b, _ in segs) * mpu
    assert abs(perim - 32.0) < 1e-9, perim
    if bpy is None:
        print("selftest ok: closed 10 x 6 m room in mm parsed, furniture layer ignored (pure; Blender checks skipped)")
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    r = build_walls(sample, layers={"A-WALL"}, height=3.0, thickness=0.2)
    ob = bpy.data.objects[r["object"]]
    xs = [v.co.x for v in ob.data.vertices]
    assert r["segments"] == 4 and abs(max(xs) - 10.1) < 1e-4 and abs(min(xs) + 0.1) < 1e-4, (r, min(xs), max(xs))
    print("selftest ok: 4 walls, 32 m perimeter, mm converted to m, 0.2 m thick — blender ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dxf", nargs="?")
    ap.add_argument("--layers")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
    if a.selftest:
        return selftest()
    if a.dxf:
        segs, mpu = parse_dxf(open(a.dxf, encoding="utf-8", errors="ignore").read(),
                              set(a.layers.split(",")) if a.layers else None)
        L = sum(math.dist(p, q) for p, q, _ in segs) * mpu
        print(f"{len(segs)} segments, {L:.2f} m total, units {mpu} m per drawing unit")


if __name__ == "__main__":
    main()
