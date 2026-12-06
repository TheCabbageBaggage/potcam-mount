"""Keyhole undercut by ray casting: from the slot centre line, cast rays sideways (+-x) at several heights
and from below; reports the opening half-width vs height. Works on non-watertight meshes."""
import numpy as np
import trimesh

scene = trimesh.load("ref/MaxView_camera.glb")
ms = []
for node in scene.graph.nodes_geometry:
    T, g = scene.graph[node]
    if g in ("BOTTOM_COVER", "HOLDER"):
        m = scene.geometry[g].copy(); m.apply_transform(T); m.apply_scale(1000.0); ms.append(m)
m = trimesh.util.concatenate(ms)

print("half-width of the cavity (ray from x=0 towards +x / -x)")
print("  z      y:  " + "  ".join(f"{y:5.1f}" for y in np.arange(1.0, 10.1, 0.5)))
for z in (-22.0, -20.0, -18.5, -16.5, -15.0, -13.5, -12.0):
    row = []
    for y in np.arange(1.0, 10.1, 0.5):
        o = np.array([[0.0, y, z], [0.0, y, z]])
        d = np.array([[1.0, 0, 0], [-1.0, 0, 0]])
        loc, idx, _ = m.ray.intersects_location(o, d, multiple_hits=False)
        w = [np.nan, np.nan]
        for p, i in zip(loc, idx):
            w[i] = abs(p[0])
        row.append(np.nanmin(w) if not np.all(np.isnan(w)) else np.nan)
    print(f"  {z:6.1f}  " + "  ".join(f"{v:5.2f}" if not np.isnan(v) else "   - " for v in row))

print("cavity length along z (rays from z=-17 towards +z / -z)")
for y in np.arange(1.0, 10.1, 0.5):
    o = np.array([[0.0, y, -17.0], [0.0, y, -17.0]])
    d = np.array([[0, 0, 1.0], [0, 0, -1.0]])
    loc, idx, _ = m.ray.intersects_location(o, d, multiple_hits=False)
    r = {int(i): round(p[2], 2) for p, i in zip(loc, idx)}
    print(f"  y {y:4.1f}: z+ hit {r.get(0)}  z- hit {r.get(1)}")
