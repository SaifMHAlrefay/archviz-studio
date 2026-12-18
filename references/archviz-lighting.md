# Archviz lighting

## Daylight exterior
- Sun position from site, date and time (`scripts/sun_position.py`); sky texture or matching HDRI.
- Hero exteriors: morning or late afternoon (long shadows, warm light); dusk with interior lights on
  is the classic hero.
- Gulf conditions: very high midday sun in summer (elevation ~85–88° around June at ~25° N), hazy
  sky, bright ground bounce; use haze/volumetrics for depth; shading devices and their shadows
  sell the climate.

## Interior daylight
- Window light dominates: sun + sky through openings; enlarge sky portals for faster convergence.
- Exposure for the interior; recover window detail by grading, not by darkening.
- Add soft bounce and practical lights only where real fittings exist.

## Night and dusk
- Warm interior practicals (2700–3000 K look), cool exterior sky, facade lighting from the lighting
  design if available, cars' light trails optional.

## Real values (Cycles)
- Sun strength from the sky model (Nishita/physical sky) — keep exposure, not sun, as the creative
  control.
- Interior lamps in watts close to real fittings, IES profiles for spots.
- AgX view transform; Khronos PBR Neutral if exact material colours matter.
