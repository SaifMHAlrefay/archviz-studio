# Archviz Studio

**Architectural and interior visualisation from drawings: DXF walls, plan calibration, real sun position, eye-level two-point cameras, walkthroughs and boards.**

A [Claude Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)
(Architectural visualisation). Built from current primary sources — standards bodies, official documentation,
peer-reviewed research and recognised practitioners — and checked in December 2026.
Time-sensitive facts are dated inside the files; re-verify anything you rely on.

Scripts tested against Blender 5.2 LTS. Sun position uses NOAA equations (sub-degree accuracy).

## What's inside

```
archviz-studio/
├── SKILL.md        # when to use it, method, rules (loaded first)
├── scripts/        # small standard-library Python calculators (run with --help)
└── references/     # detailed reference files, loaded only when needed
```

| File | Contents |
|---|---|
| `references/archviz-lighting.md` | Archviz lighting |
| `references/cameras-composition.md` | Cameras and composition for architecture |
| `references/plans-to-3d.md` | From drawings to 3D |
| `references/presentation.md` | Presentation |
| `references/realtime-archviz.md` | Real-time archviz tools (checked December 2026 — versions change) |
| `references/sources.md` | Sources |

| Script | What it does |
|---|---|
| `scripts/archviz_camera.py` | Archviz camera: level (no pitch) at eye height, aimed at a target point in plan, with vertical |
| `scripts/dxf_walls.py` | Parse an ASCII DXF (LINE and LWPOLYLINE entities on chosen layers), convert units to metres, |
| `scripts/plan_scale.py` | Calibrate a plan image/PDF raster: two points with a known real distance -> scale factor. |
| `scripts/sun_position.py` | Sun position (azimuth from north, clockwise; elevation) for a place and local time, using the |
| `scripts/walkthrough_path.py` | Walkthrough camera along plan waypoints at a set cruise speed (m/s), eye height, eased start and |

Every script uses only the Python standard library, makes no network calls and has a `--selftest` flag.

## Install

**Claude Code (all projects)**
```bash
git clone https://github.com/SaifMHAlrefay/archviz-studio ~/.claude/skills/archviz-studio
```

**Claude Code (one project)**
```bash
git clone https://github.com/SaifMHAlrefay/archviz-studio .claude/skills/archviz-studio
```

**Claude.ai / Claude desktop app**: download [`dist/archviz-studio.skill`](dist/archviz-studio.skill) (a ready-made
skill package) and upload it under Settings → Capabilities → Skills (the exact menu may change).

## Example prompts

> Build walls from this DXF plan.

> Where is the sun at 4:30 pm on 21 December at this site?

> Set up an eye-level interior camera with straight verticals.

> Make a 1.2 m/s walkthrough through these rooms.

## Sources

Every claim traces to `references/sources.md`. Corrections and updates are welcome via issues
or pull requests.

## License

MIT © 2026 SaifMHAlrefay
