"""Inspect the Babysense MaxView camera GLB: units, size, base geometry."""
import numpy as np
import trimesh

scene = trimesh.load("ref/MaxView_camera.glb")
print("geometries:", len(scene.geometry))
for name, g in scene.geometry.items():
    print(f"  {name:30s} verts {len(g.vertices):6d} extents {np.round(g.extents, 4)}")
m = scene.dump(concatenate=True) if hasattr(scene, "dump") else scene
b = m.bounds
print("bounds", np.round(b, 4), "extents", np.round(m.extents, 4))
# guess up axis = Y (glTF), base at min Y
v = m.vertices
up = 1
ymin = b[0][up]
h = m.extents[up]
for frac in (0.0, 0.01, 0.02, 0.04, 0.06, 0.1, 0.15, 0.2, 0.3, 0.5, 0.7, 0.9):
    y = ymin + frac * h + 1e-6
    sec = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if sec is None:
        print(f"y+{frac:.2f}: none")
        continue
    p2, _ = sec.to_planar()
    polys = sorted(((round(pp.bounds[2] - pp.bounds[0], 4), round(pp.bounds[3] - pp.bounds[1], 4)) for pp in p2.polygons_full), reverse=True)
    print(f"y+{frac:.2f} ({(y - ymin):.4f}): {polys[:6]}")
