#!/usr/bin/env python3
"""Walkthrough camera along plan waypoints at a set cruise speed (m/s), eye height, eased start and
stop, yaw following the path with look-ahead. Keys every few frames; Bezier interpolation smooths it.

In Blender:  ns = {}; exec(open(PATH).read(), ns)
             ns["walkthrough"]([(0, -12), (0, -3), (4, 2), (9, 2)], speed=1.2, eye=1.6, lens=28)
Check:       python walkthrough_path.py --selftest
"""
import math
import sys

try:
    import bpy
except ImportError:
    bpy = None


def polyline_length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def point_at(pts, s):
    """Point at arc length s along the polyline."""
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if s <= L or b == pts[-1]:
            t = 0 if L == 0 else min(1.0, s / L)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        s -= L
    return pts[-1]


def eased(t, e=0.15):
    """Distance fraction vs time fraction: constant acceleration over the first/last e of the time."""
    if e <= 0:
        return t
    v = 1 / (1 - e)
    if t < e:
        return v * t * t / (2 * e)
    if t > 1 - e:
        u = 1 - t
        return 1 - v * u * u / (2 * e)
    return v * (t - e / 2)


def duration_frames(length_m, cruise_speed, fps, e=0.15):
    """Total frames so the cruise (middle) section moves at cruise_speed."""
    return max(2, round(length_m / (cruise_speed * (1 - e)) * fps))


def walkthrough(waypoints, speed=1.2, eye=1.6, lens=28.0, fps=None, start=1, key_every=4, look_ahead=1.5,
                name="CAM_walkthrough"):
    if bpy is None:
        raise RuntimeError("run inside Blender")
    sc = bpy.context.scene
    fps = fps or sc.render.fps / sc.render.fps_base
    L = polyline_length(waypoints)
    n = duration_frames(L, speed, fps)
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    frames = list(range(0, n + 1, key_every))
    if frames[-1] != n:
        frames.append(n)
    yaw_prev = None
    for i in frames:
        s = eased(i / n) * L
        x, y = point_at(waypoints, s)
        if s + 0.05 < L:
            ax, ay = point_at(waypoints, min(L, s + look_ahead))
        else:                                             # at the end: keep the last segment's heading
            (px, py), (qx, qy) = waypoints[-2], waypoints[-1]
            ax, ay = x + (qx - px), y + (qy - py)
        yaw = math.atan2(ay - y, ax - x) - math.pi / 2
        if yaw_prev is not None:                          # unwrap to avoid 360-degree spins
            while yaw - yaw_prev > math.pi:
                yaw -= 2 * math.pi
            while yaw - yaw_prev < -math.pi:
                yaw += 2 * math.pi
        yaw_prev = yaw
        ob.location = (x, y, eye)
        ob.rotation_euler = (math.pi / 2, 0, yaw)
        ob.keyframe_insert("location", frame=start + i)
        ob.keyframe_insert("rotation_euler", frame=start + i)
    sc.frame_start, sc.frame_end = start, start + n
    sc.camera = ob
    return {"camera": ob.name, "length_m": round(L, 2), "frames": n, "seconds": round(n / fps, 2),
            "avg_speed_mps": round(L / (n / fps), 2), "cruise_speed_mps": speed}


def selftest():
    pts = [(0, 0), (10, 0), (10, 5)]
    assert polyline_length(pts) == 15 and point_at(pts, 12) == (10, 2)
    assert abs(eased(0)) < 1e-12 and abs(eased(1) - 1) < 1e-12 and abs(eased(0.5) - 0.5) < 1e-9
    assert eased(0.05) < 0.05
    assert duration_frames(17, 1.2, 24) == round(17 / (1.2 * 0.85) * 24)
    if bpy is None:
        print("selftest ok (pure checks; Blender checks skipped)")
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = 24, 1
    r = walkthrough([(0, -12), (0, 0), (6, 0)], speed=1.2, eye=1.6)
    ob = bpy.data.objects[r["camera"]]
    sc.frame_set(sc.frame_end)
    assert abs(ob.location.x - 6) < 0.05 and abs(ob.location.z - 1.6) < 1e-6, ob.location
    assert 0.95 < r["avg_speed_mps"] < 1.2, r
    print(f"selftest ok: {r['length_m']} m in {r['seconds']} s (cruise 1.2 m/s, eased), ends on the last waypoint — blender ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
