"""List physics joints of a robot USD: name, type, axis, body0 -> body1, limits."""
import sys
from pxr import Usd, UsdPhysics
s = Usd.Stage.Open(sys.argv[1])
variant = sys.argv[2] if len(sys.argv) > 2 else None
dp = s.GetDefaultPrim()
print("default", dp.GetPath(), "variants", {k: dp.GetVariantSet(k).GetVariantNames() for k in dp.GetVariantSets().GetNames()},
      {k: dp.GetVariantSet(k).GetVariantSelection() for k in dp.GetVariantSets().GetNames()})
if variant:
    k, v = variant.split("=")
    dp.GetVariantSet(k).SetVariantSelection(v)
n = 0
for p in s.Traverse():
    if p.IsA(UsdPhysics.Joint):
        j = UsdPhysics.Joint(p)
        b0 = j.GetBody0Rel().GetTargets(); b1 = j.GetBody1Rel().GetTargets()
        ax = p.GetAttribute("physics:axis").Get() if p.HasAttribute("physics:axis") else ""
        lo = p.GetAttribute("physics:lowerLimit").Get() if p.HasAttribute("physics:lowerLimit") else None
        hi = p.GetAttribute("physics:upperLimit").Get() if p.HasAttribute("physics:upperLimit") else None
        if p.GetTypeName() != "PhysicsFixedJoint" or "-v" not in p.GetName():
            print(f"{p.GetTypeName():24s} {p.GetName():28s} ax={ax} {b0[0].name if b0 else '-'} -> {b1[0].name if b1 else '-'} [{lo},{hi}]")
        n += 1
print("joints", n)
