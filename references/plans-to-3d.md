# From drawings to 3D

## Inputs
| Input | Route |
|---|---|
| DWG | Save as DXF (ASCII) from the CAD tool or a converter, then `scripts/dxf_walls.py`, or import via a DXF add-on/extension |
| DXF | `scripts/dxf_walls.py` (LINE/LWPOLYLINE on wall layers; $INSUNITS → metres) |
| PDF/scan | Raster to image → reference plane → `scripts/plan_scale.py` with a known dimension |
| IFC (BIM) | Bonsai (formerly BlenderBIM) 0.9 needs Blender 5.1+ and is much faster than 0.8; or Datasmith → Unreal/Twinmotion |
| Revit | Datasmith/Twinmotion direct link, or IFC export |

## Modelling order
1. Grid/levels from sections (floor levels, floor-to-floor).
2. Walls (external then internal), real thicknesses (e.g. 200–300 mm block + finishes).
3. Slabs and roof; parapets.
4. Openings: boolean cutter objects in an "Openings" collection (non-destructive), sills and heads
   from sections/elevations.
5. Doors, windows, frames, glass (with thickness), mullions.
6. Stairs (riser ≈150–180 mm, going ≈250–300 mm — check the local code), railings ≈1.0–1.1 m.
7. Facade details, MEP visible elements, furniture, landscape.

## Checks
- Overlay the plan at 50% opacity; measure key dimensions in Blender.
- Section cut (clipping) to verify levels.
- Keep a "Model notes" list of assumptions for the client.
