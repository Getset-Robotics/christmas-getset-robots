"""Inspect robot puppets: zero-pose FK error, links, joints, bounding boxes (args: asset USD paths)."""
import functools
import sys
from pathlib import Path

print = functools.partial(print, flush=True)  # app.close() exits without flushing stdout
from isaacsim import SimulationApp

app = SimulationApp({"headless": True})
import numpy as np  # noqa: E402
from pxr import Usd, UsdGeom  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from puppet import Puppet  # noqa: E402

for a in sys.argv[1:]:
    s = Usd.Stage.Open(a)
    p = Puppet(Usd.Stage.CreateInMemory(), "/X", a, {"Physics": "PhysX"})
    print(f"== {Path(a).name}: roots {p.roots} dofs {p.dof_names} links {len(p.bodies)} zero-pose err {p.check_zero_pose():.2e} m")
    print("   bodies", sorted(p.bodies))
    bb = UsdGeom.BBoxCache(0, ["default", "render"]).ComputeWorldBound(s.GetPseudoRoot()).ComputeAlignedRange()
    print("   bbox", np.round(np.array(bb.GetMin()), 3), np.round(np.array(bb.GetMax()), 3))
    W = p.fk({})
    for b in sorted(p.bodies):
        if any(k in b.lower() for k in ("gripper", "jaw", "head", "base", "lamp", "camera")):
            print(f"   {b:40s} at {np.round(W[b][:3, 3], 3)}")
app.close()
