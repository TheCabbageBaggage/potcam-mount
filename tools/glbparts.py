"""Per-part world bounds (mm) of the Babysense MaxView camera GLB + render of the base."""
import numpy as np
import trimesh

scene = trimesh.load("ref/MaxView_camera.glb")
parts = {}
for node in scene.graph.nodes_geometry:
    T, gname = scene.graph[node]
    g = scene.geometry[gname].copy()
    g.apply_transform(T)
    g.apply_scale(1000.0)
    parts[gname] = g
for n, g in sorted(parts.items(), key=lambda kv: kv[1].bounds[0][1]):
    b = g.bounds
    c = (b[0] + b[1]) / 2
    print(f"{n:24s} x {b[0][0]:7.2f}..{b[1][0]:7.2f}  y {b[0][1]:7.2f}..{b[1][1]:7.2f}  z {b[0][2]:7.2f}..{b[1][2]:7.2f}  centre ({c[0]:6.2f},{c[2]:6.2f})")

# base outline: lowest 3 mm of BOTTOM_COVER + RUBBER_FOOT, radius stats in XZ
for n in ("BOTTOM_COVER", "RUBBER_FOOT", "HOLDER", "NIGHT_LIGHT_COVER"):
    v = parts[n].vertices
    y0 = v[:, 1].min()
    for dy in (0.3, 1.0, 2.0, 4.0, 8.0):
        sel = v[np.abs(v[:, 1] - (y0 + dy)) < 0.4]
        if len(sel):
            r = np.hypot(sel[:, 0], sel[:, 2])
            print(f"  {n} y0+{dy}: r max {r.max():.2f} min {r.min():.2f}  (n={len(sel)})")
# screw nut axis
v = parts["SCREW_NUT"].vertices
print("nut centre xz", np.round(v[:, [0, 2]].mean(0), 2), "y", round(v[:, 1].min(), 2), round(v[:, 1].max(), 2))
v = parts["TYPE_C_USB.001"].vertices
print("usb centre", np.round(v.mean(0), 2), "dir: extents", np.round(parts["TYPE_C_USB.001"].extents, 2))
