#!/usr/bin/env python3
"""Calibrate a plan image/PDF raster: two points with a known real distance -> scale factor.
In Blender, scales a reference image plane so its dimensions are true metres.

    python plan_scale.py --p1 120,340 --p2 1620,340 --real 12.0            # pixels -> metres per pixel
    In Blender: ns = {}; exec(open(PATH).read(), ns)
                ns["scale_reference"]("PlanImage", p1=(x1, y1), p2=(x2, y2), real_m=12.0)
                (p1/p2 measured in the object's local units, e.g. read from vertex positions)
    python plan_scale.py --selftest
"""
import argparse
import math
import sys

try:
    import bpy
except ImportError:
    bpy = None


def metres_per_unit(p1, p2, real_m):
    d = math.dist(p1, p2)
    if d <= 0 or real_m <= 0:
        raise ValueError("points must differ and the real distance must be positive")
    return real_m / d


def drawing_scale(dpi, metres_per_px):
    """Return N for a 1:N drawing (paper metres per pixel = 0.0254/dpi)."""
    return metres_per_px / (0.0254 / dpi)


def scale_reference(obj_name, p1, p2, real_m):
    if bpy is None:
        raise RuntimeError("run inside Blender")
    ob = bpy.data.objects[obj_name]
    f = metres_per_unit(p1, p2, real_m)
    ob.scale = tuple(s * f for s in ob.scale)
    return {"object": ob.name, "factor": f, "new_scale": tuple(round(s, 6) for s in ob.scale)}


def selftest():
    f = metres_per_unit((120, 340), (1620, 340), 12.0)
    assert abs(f - 0.008) < 1e-12
    assert abs(drawing_scale(300, f) - 0.008 / (0.0254 / 300)) < 1e-9
    if bpy is None:
        print(f"selftest ok: 1500 px = 12 m -> {f} m/px (pure; Blender checks skipped)")
        return
    bpy.ops.wm.read_factory_settings(use_empty=False)
    r = scale_reference("Cube", (0, 0), (2, 0), 10.0)          # cube edge 2 units represents 10 m
    assert abs(bpy.data.objects["Cube"].scale.x - 5.0) < 1e-6, r
    print("selftest ok: 1500 px = 12 m -> 0.008 m/px; reference scaled x5 — blender ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--p1")
    ap.add_argument("--p2")
    ap.add_argument("--real", type=float)
    ap.add_argument("--dpi", type=float)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    p1 = tuple(float(v) for v in a.p1.split(","))
    p2 = tuple(float(v) for v in a.p2.split(","))
    f = metres_per_unit(p1, p2, a.real)
    print(f"{f:.6f} m per pixel/unit (multiply the reference size by this)")
    if a.dpi:
        print(f"Drawing scale ≈ 1:{drawing_scale(a.dpi, f):.0f} at {a.dpi:g} dpi")


if __name__ == "__main__":
    sys.exit(main())
