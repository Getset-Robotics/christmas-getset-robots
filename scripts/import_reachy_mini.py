#!/usr/bin/env python3
"""Convert the official Reachy Mini URDF (pollen-robotics/reachy_mini, robot_no_collision.urdf, package:// paths made relative) to USD with Isaac Sim 5.1.

Output: assets/reachy_mini/usd/reachy_mini.usd. Fixed joints are kept (not merged) so every printed part
stays its own prim and can be coloured by name in the scene script.
"""
from pathlib import Path

from isaacsim import SimulationApp

app = SimulationApp({"headless": True})

import omni.kit.commands  # noqa: E402
import omni.usd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
URDF = ROOT / "assets" / "reachy_mini" / "src" / "reachy_mini.urdf"
OUT = ROOT / "assets" / "reachy_mini" / "usd" / "reachy_mini.usd"
OUT.parent.mkdir(parents=True, exist_ok=True)

_, cfg = omni.kit.commands.execute("URDFCreateImportConfig")
cfg.merge_fixed_joints = False
cfg.convex_decomp = False
cfg.import_inertia_tensor = True
cfg.fix_base = True
cfg.make_default_prim = True
cfg.create_physics_scene = False
cfg.distance_scale = 1.0
ok, prim = omni.kit.commands.execute("URDFParseAndImportFile", urdf_path=str(URDF), import_config=cfg,
                                     dest_path=str(OUT), get_articulation_root=False)
print("[import_reachy_mini]", ok, prim, OUT, OUT.exists(), flush=True)
app.close()
