#!/usr/bin/env python3
"""Measure the outer envelope of the NVIDIA Vegetation Colorado_Spruce (incl. its PointInstancer branches).

Writes assets/tree_envelope.json: for NZ height bins x NT azimuth bins, the 92nd-percentile radius of
needle/branch points (tree-local units = cm, Z up, trunk at the origin). The scene script uses it to put
baubles and the light string on the branch tips.
Run with Isaac Sim's python.sh (pxr) without SimulationApp.
"""
import json
import sys
from pathlib import Path

import numpy as np
from pxr import Usd, UsdGeom

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "nvidia" / "Vegetation" / "Trees" / "Colorado_Spruce.usd"
NZ, NT = 48, 24

stage = Usd.Stage.Open(str(SRC))
pts_all = []
xf_cache = UsdGeom.XformCache(0)
for prim in stage.Traverse():
    if prim.IsA(UsdGeom.PointInstancer):
        pi = UsdGeom.PointInstancer(prim)
        protos = pi.GetPrototypesRel().GetTargets()
        idx = np.array(pi.GetProtoIndicesAttr().Get())
        xfs = [np.array(m) for m in pi.ComputeInstanceTransformsAtTime(0, 0)]
        world = np.array(xf_cache.GetLocalToWorldTransform(prim))
        for k, pp in enumerate(protos):
            pprim = stage.GetPrimAtPath(pp)
            meshes = [p for p in Usd.PrimRange(pprim) if p.IsA(UsdGeom.Mesh)]
            for m in meshes:
                p = np.array(UsdGeom.Mesh(m).GetPointsAttr().Get(), dtype=np.float64)
                if len(p) > 400:
                    p = p[:: max(1, len(p) // 400)]
                # mesh-to-prototype transform
                rel = np.array(xf_cache.GetLocalToWorldTransform(m)) @ np.linalg.inv(np.array(xf_cache.GetLocalToWorldTransform(pprim)))
                ph = np.c_[p, np.ones(len(p))] @ rel
                sel = np.where(idx == k)[0]
                for i in sel:
                    w = ph @ xfs[int(i)] @ world
                    pts_all.append(w[:, :3])
    elif prim.IsA(UsdGeom.Mesh) and not any(a.IsA(UsdGeom.PointInstancer) for a in [prim.GetParent()]):
        p = np.array(UsdGeom.Mesh(prim).GetPointsAttr().Get(), dtype=np.float64)
        if p.size == 0:
            continue
        w = np.c_[p, np.ones(len(p))] @ np.array(xf_cache.GetLocalToWorldTransform(prim))
        pts_all.append(w[:, :3])

P = np.concatenate(pts_all)
print("points", len(P), "min", P.min(0), "max", P.max(0))
z0, z1 = float(P[:, 2].min()), float(P[:, 2].max())
r = np.hypot(P[:, 0], P[:, 1])
th = np.arctan2(P[:, 1], P[:, 0])
zi = np.clip(((P[:, 2] - z0) / (z1 - z0) * NZ).astype(int), 0, NZ - 1)
ti = np.clip(((th + np.pi) / (2 * np.pi) * NT).astype(int), 0, NT - 1)
env = np.zeros((NZ, NT))
for a in range(NZ):
    for b in range(NT):
        m = (zi == a) & (ti == b)
        env[a, b] = np.percentile(r[m], 92) if m.sum() > 5 else 0.0
# lowest height with needles (skip the bare trunk)
needle_z0 = z0 + (z1 - z0) * (np.argmax(env.max(1) > 0.15 * env.max()) / NZ)
out = {"z0": z0, "z1": z1, "needle_z0": needle_z0, "NZ": NZ, "NT": NT, "env": env.round(2).tolist()}
(ROOT / "assets" / "tree_envelope.json").write_text(json.dumps(out))
print("z range", z0, z1, "needle_z0", needle_z0)
for a in range(0, NZ, 4):
    print(f"z={z0 + (a + 0.5) * (z1 - z0) / NZ:7.1f}  r mean {env[a].mean():6.1f}  min {env[a].min():6.1f}  max {env[a].max():6.1f}")
