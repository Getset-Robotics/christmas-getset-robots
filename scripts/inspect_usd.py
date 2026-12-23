"""Print metersPerUnit, upAxis, dependencies, prim/mesh counts and the bounding box of USD files."""
import sys
from pxr import Usd, UsdGeom, Sdf
for f in sys.argv[1:]:
    l = Sdf.Layer.FindOrOpen(f)
    s = Usd.Stage.Open(f)
    print(f, "mpu", UsdGeom.GetStageMetersPerUnit(s), "up", UsdGeom.GetStageUpAxis(s), "default", s.GetDefaultPrim().GetPath() if s.GetDefaultPrim() else None)
    print("  deps", sorted(set(l.GetCompositionAssetDependencies()))[:8])
    n = meshes = pts = 0
    for p in s.Traverse():
        n += 1
        if p.IsA(UsdGeom.Mesh):
            meshes += 1
            a = UsdGeom.Mesh(p).GetPointsAttr().Get()
            pts += len(a) if a else 0
    bb = UsdGeom.BBoxCache(0, ["default", "render"]).ComputeWorldBound(s.GetPseudoRoot()).ComputeAlignedRange()
    print("  prims", n, "meshes", meshes, "points", pts, "bbox", bb.GetMin(), bb.GetMax())
