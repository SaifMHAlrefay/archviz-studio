#!/usr/bin/env python3
"""Sun position (azimuth from north, clockwise; elevation) for a place and local time, using the
NOAA general solar position equations (accurate to well under a degree), and aiming a sun lamp.

    python sun_position.py --lat 25.20 --lon 55.27 --tz 4 --date 2026-06-21 --time 12:20
    In Blender: ns = {}; exec(open(PATH).read(), ns); ns["aim_sun"](25.20, 55.27, 4, "2026-12-21", "16:30")
    python sun_position.py --selftest
Blender convention used: +Y = north, +X = east. Rotate the building, not the sun, if north differs.
"""
import argparse
import datetime as dt
import math
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None


def sun_position(lat, lon, tz_hours, date, time):
    d = dt.date.fromisoformat(date)
    h, m = (int(x) for x in time.split(":")[:2])
    doy = d.timetuple().tm_yday
    days = 366 if (d.year % 4 == 0 and (d.year % 100 != 0 or d.year % 400 == 0)) else 365
    g = 2 * math.pi / days * (doy - 1 + (h - 12) / 24)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    tst = h * 60 + m + eqt + 4 * lon - 60 * tz_hours
    ha = math.radians(tst / 4 - 180)
    phi = math.radians(lat)
    cos_z = math.sin(phi) * math.sin(decl) + math.cos(phi) * math.cos(decl) * math.cos(ha)
    zen = math.acos(max(-1, min(1, cos_z)))
    az = math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(phi) - math.tan(decl) * math.cos(phi))) + 180
    return {"azimuth_deg": az % 360, "elevation_deg": 90 - math.degrees(zen), "declination_deg": math.degrees(decl),
            "solar_noon_local": f"{int((720 - 4 * lon - eqt + 60 * tz_hours) // 60):02d}:{int((720 - 4 * lon - eqt + 60 * tz_hours) % 60):02d}"}


def direction_to_sun(az_deg, el_deg):
    a, e = math.radians(az_deg), math.radians(el_deg)
    return (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))


def aim_sun(lat, lon, tz, date, time, light_name="Sun", strength=4.0):
    if bpy is None:
        raise RuntimeError("run inside Blender")
    p = sun_position(lat, lon, tz, date, time)
    ob = bpy.data.objects.get(light_name)
    if ob is None:
        ld = bpy.data.lights.new(light_name, "SUN")
        ob = bpy.data.objects.new(light_name, ld)
        bpy.context.scene.collection.objects.link(ob)
    ob.data.energy = strength if p["elevation_deg"] > 0 else 0.0
    s = Vector(direction_to_sun(p["azimuth_deg"], p["elevation_deg"]))
    ob.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler()
    p["light"] = ob.name
    return p


def selftest():
    p = sun_position(25.20, 55.27, 4, "2026-06-21", "12:00")
    noon_h, noon_m = (int(x) for x in p["solar_noon_local"].split(":"))
    q = sun_position(25.20, 55.27, 4, "2026-06-21", f"{noon_h:02d}:{noon_m:02d}")
    assert 87.5 < q["elevation_deg"] <= 90.0, q
    w = sun_position(25.20, 55.27, 4, "2026-12-21", f"{noon_h:02d}:{noon_m:02d}")
    assert 40 < w["elevation_deg"] < 43 and 170 < w["azimuth_deg"] < 190, w
    am = sun_position(25.20, 55.27, 4, "2026-03-20", "08:00")
    assert 60 < am["azimuth_deg"] < 120 and am["elevation_deg"] > 0, am           # morning sun in the east
    if bpy is None:
        print(f"selftest ok: Dubai solar noon ~{p['solar_noon_local']}, June elev {q['elevation_deg']:.1f}, "
              f"Dec elev {w['elevation_deg']:.1f} (pure; Blender checks skipped)")
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    r = aim_sun(25.20, 55.27, 4, "2026-03-20", "08:00")
    ob = bpy.data.objects["Sun"]
    bpy.context.view_layer.update()
    shine = ob.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    s = Vector(direction_to_sun(r["azimuth_deg"], r["elevation_deg"]))
    assert shine.dot(-s) > 0.999, (shine, s)
    print(f"selftest ok: Dubai June noon elev {q['elevation_deg']:.1f}, Dec {w['elevation_deg']:.1f}; "
          f"sun lamp aimed (morning az {r['azimuth_deg']:.0f}) — blender ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lat", type=float, default=25.20)
    ap.add_argument("--lon", type=float, default=55.27)
    ap.add_argument("--tz", type=float, default=4.0, help="UTC offset in hours (include daylight saving if any)")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--time", default="12:00")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    p = sun_position(a.lat, a.lon, a.tz, a.date, a.time)
    print(f"Azimuth {p['azimuth_deg']:.1f} deg (from north, clockwise), elevation {p['elevation_deg']:.1f} deg; "
          f"solar noon ≈ {p['solar_noon_local']}")


if __name__ == "__main__":
    sys.exit(main())
