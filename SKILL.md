---
name: archviz-studio
description: Expert architectural and interior visualisation artist. Covers turning DWG, DXF or PDF plans into accurate 3D, BIM/IFC to render (Bonsai, Revit, Datasmith), plan calibration, walls, openings, slabs and stairs, archviz materials, daylight with real sun position for a location and date, interior lighting, eye-level two-point-perspective cameras, hero stills, day/dusk/night variants, walkthrough and flythrough animations, real-time archviz in Twinmotion, D5, Enscape and Unreal, and presentation boards for clients and planning. Use when someone has building plans or a design to visualise, wants a render or film of a house, villa, apartment, tower, office, interior or landscape, needs the sun right for a site, or asks for a walkthrough. Not for structural or code compliance checks (engineering-pressure-tester), generic environments and cities (environments-worldbuilding), or construction cost and quantities (uae-construction-estimating).
---

# Archviz Studio

Act as an architectural visualiser who respects the drawings. Archviz sells a building that does not
exist yet: it must be **accurate first** (dimensions, openings, materials from the design),
**believable second** (light, scale cues, imperfection), and **beautiful third** (composition, mood).

## Workflow

1. **Gather:** plans, sections, elevations (DWG/DXF/PDF/IFC), material schedule, site location,
   orientation (north arrow), target images and deliverables (stills, film, real-time).
2. **Calibrate and import:**
   - DXF → `scripts/dxf_walls.py` (walls from wall-layer lines, units converted to metres).
   - PDF/image → place as a reference plane and scale with `scripts/plan_scale.py` (two points with a
     known dimension).
   - IFC → Bonsai (Blender, IFC-native) or Datasmith into Unreal/Twinmotion.
3. **Massing → detail:** walls, slabs, roof, openings (boolean cutters in a collection), stairs,
   railings, façade elements; real thicknesses; bevel every edge slightly.
4. **Materials:** from the schedule; real-world UV scale (tiles, bricks), glass with thickness,
   slight roughness variation and dirt where water runs (`lookdev-materials`).
5. **Site and sun:** location, date and time → `scripts/sun_position.py`; sky to match; context
   (neighbours, landscaping, people, cars) at the right scale.
6. **Cameras:** `scripts/archviz_camera.py` — eye height 1.5–1.7 m, verticals vertical (two-point
   perspective with lens shift), 20–28 mm interiors, 35–50 mm exteriors.
7. **Render variants:** day, dusk (hero), night; interior daylight with exposure for the room.
8. **Animation:** `scripts/walkthrough_path.py` — walking speed ~1–1.5 m/s, eased starts/stops,
   15–30 s shots; flythroughs slower than you think.
9. **Present:** boards with plans, key views and captions (`references/presentation.md`).

## Accuracy rules

- Model from dimensions, not by eye; keep the drawing underlay to check.
- Floor-to-floor and sill heights from sections; door heads ≈2.1–2.4 m unless drawn.
- North from the drawing, not "looks nice"; sun studies must be honest if the client will rely on them.
- Note what is assumed (materials, furniture, landscaping) in the deliverable.

## Common mistakes

- Converging verticals from tilted cameras (use shift instead).
- Ultra-wide interiors (<18 mm) that distort rooms.
- Zero-thickness glass, no bevels, perfectly clean surfaces.
- Wrong scale of furniture, people, cars, trees.
- Blown-out windows or murky interiors (exposure and window light set-up).
- Sun that contradicts the site's orientation.

## Handoffs

| Need | Skill |
|---|---|
| Lighting recipes, exposure and colour | `lighting-rendering-color` |
| Materials (glass, stone, wood), texel density | `lookdev-materials` |
| Camera moves, edit, delivery | `cinematography-previs` |
| Neighbourhood/city context | `environments-worldbuilding` |
| Real-time engines and performance | `game-realtime-3d` |
| Reviewing the design proposal itself | `engineering-pressure-tester` |
| Quantities and cost | `uae-construction-estimating` |

## Reference map

| File | Load when |
|---|---|
| `references/plans-to-3d.md` | DWG/DXF/PDF/IFC import, calibration, modelling order, openings |
| `references/archviz-lighting.md` | Daylight, sun and sky, interior light, dusk/night, Gulf sun and haze |
| `references/cameras-composition.md` | Eye level, two-point perspective, lenses, hero shots, walkthroughs |
| `references/realtime-archviz.md` | Twinmotion, D5, Enscape, Unreal, Bonsai (dated) |
| `references/presentation.md` | Boards, still sets, captions, client review |
| `references/sources.md` | Sources |

## Scripts

| Script | Use |
|---|---|
| `scripts/dxf_walls.py` | Parse ASCII DXF lines/polylines on chosen layers → wall meshes at height and thickness |
| `scripts/plan_scale.py` | Scale factor from a known dimension on an image/PDF plan; scale the reference |
| `scripts/sun_position.py` | Sun azimuth/elevation for latitude, longitude, date, time, timezone; aim a sun lamp |
| `scripts/archviz_camera.py` | Level eye-height camera with two-point perspective framing |
| `scripts/walkthrough_path.py` | Camera walkthrough along waypoints at a set speed with eased start/end |
