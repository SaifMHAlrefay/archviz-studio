#!/usr/bin/env python3
"""Archviz camera: level (no pitch) at eye height, aimed at a target point in plan, with vertical
lens shift to frame high/low content — verticals stay vertical (two-point perspective).

In Blender:  ns = {}; exec(open(PATH).read(), ns)
             ns["archviz_camera"]((12, -15), (0, 0), eye=1.6, lens=24, frame_top=9.0)
frame_top: height (m) at the target that should sit near the top of the frame; shift is solved.
Check:       python archviz_camera.py --selftest
"""
import math
import sys

try:
    import bpy
except ImportError:
    bpy = None


def yaw_to(cam_xy, target_xy):
    """Blender camera yaw (rotation Z) to look from cam to target with pitch 90 deg (level)."""
    dx, dy = target_xy[0] - cam_xy[0], target_xy[1] - cam_xy[1]
    return math.atan2(dy, dx) - math.pi / 2


def shift_for(eye, top_h, distance, lens, sensor_w=36.0, aspect=16 / 9, margin=0.9):
    """Blender shift_y (fraction of sensor width, horizontal fit, landscape) that places a point at
    height top_h and the given distance at `margin` of the half-frame above centre."""
    sensor_h = sensor_w / aspect
    y_mm = lens * (top_h - eye) / distance
    return max(-1.0, min(1.0, (y_mm - margin * sensor_h / 2) / sensor_w))


def archviz_camera(cam_xy, target_xy, eye=1.6, lens=24.0, frame_top=None, name="CAM_archviz"):
    if bpy is None:
        raise RuntimeError("run inside Blender")
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.sensor_width, cd.sensor_fit = lens, 36.0, "HORIZONTAL"
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = (cam_xy[0], cam_xy[1], eye)
    ob.rotation_euler = (math.pi / 2, 0.0, yaw_to(cam_xy, target_xy))
    if frame_top is not None:
        aspect = sc.render.resolution_x / sc.render.resolution_y
        cd.shift_y = shift_for(eye, frame_top, math.dist(cam_xy, target_xy), lens, 36.0, aspect)
    sc.camera = ob
    return {"camera": ob.name, "pitch": "level", "yaw_deg": round(math.degrees(ob.rotation_euler.z), 2),
            "shift_y": round(cd.shift_y, 3), "lens": lens}


def selftest():
    assert abs(math.degrees(yaw_to((0, -10), (0, 0)))) < 1e-9          # looking +Y -> yaw 0
    assert abs(math.degrees(yaw_to((-10, 0), (0, 0))) + 90) < 1e-9     # looking +X -> yaw -90
    s = shift_for(1.6, 15, 20, 24)
    assert abs(s - (24 * 13.4 / 20 - 0.9 * 10.125) / 36) < 1e-9 and s > 0
    if bpy is None:
        print("selftest ok (pure checks; Blender checks skipped)")
        return
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    r = archviz_camera((0, -20), (0, 0), eye=1.6, lens=24, frame_top=15)
    ob = bpy.data.objects[r["camera"]]
    bpy.context.view_layer.update()
    q = ob.matrix_world.to_quaternion()
    fwd, up = q @ Vector((0, 0, -1)), q @ Vector((0, 1, 0))
    assert abs(fwd.z) < 1e-6 and fwd.y > 0.999 and up.z > 0.999 and r["shift_y"] > 0, (fwd, up, r)
    print(f"selftest ok: level camera looking north, verticals vertical, shift_y {r['shift_y']} — blender ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
