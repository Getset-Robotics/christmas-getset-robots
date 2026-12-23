#!/usr/bin/env python3
"""Convert the version-2 robots' URDFs to USD with Isaac Sim 5.1 (as import_lekiwi.py: fixed joints kept,
fixed base, no physics scene). Sources are copied into assets/<robot>/src (see README for where from).

    ./run.sh-style:  env -u PYTHONPATH ~/isaacsim/python.sh scripts/import_urdfs.py
"""
import functools
import sys
from pathlib import Path

from isaacsim import SimulationApp

print = functools.partial(print, flush=True)
app = SimulationApp({"headless": True})

import omni.kit.commands  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
JOBS = [("so101", "so101_new_calib.urdf", "so101_follower.usd"),
        ("so101", "so101_leader_new_calib.urdf", "so101_leader.usd"),
        ("xlerobot", "xlerobot.urdf", "xlerobot.usd"),
        ("lelamp", "lelamp.urdf", "lelamp.usd"),
        ("omx", "omx_f.urdf", "omx_follower.usd"),
        ("omx", "omx_l.urdf", "omx_leader.usd")]
ONLY = set(sys.argv[1:])                    # e.g. "omx": convert only those robots
for robot, urdf, usd in JOBS:
    if ONLY and robot not in ONLY:
        continue
    src = ROOT / "assets" / robot / "src" / urdf
    out = ROOT / "assets" / robot / "usd" / usd
    out.parent.mkdir(parents=True, exist_ok=True)
    _, cfg = omni.kit.commands.execute("URDFCreateImportConfig")
    cfg.merge_fixed_joints = False
    cfg.convex_decomp = False
    cfg.import_inertia_tensor = True
    cfg.fix_base = True
    cfg.make_default_prim = True
    cfg.create_physics_scene = False
    cfg.distance_scale = 1.0
    ok, prim = omni.kit.commands.execute("URDFParseAndImportFile", urdf_path=str(src), import_config=cfg,
                                         dest_path=str(out), get_articulation_root=False)
    print(f"[import_urdfs] {robot}/{usd}: {ok} {prim}")
app.close()
