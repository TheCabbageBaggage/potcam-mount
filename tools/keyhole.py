"""Measure the keyhole in the camera base: entry circle, slot, depth profile and undercut."""
import numpy as np
import trimesh

X, Z, H = np.load("ref/underside_height.npy")
step = X[0, 1] - X[0, 0]
# region around the keyhole x -6..6, z -26..-9
sel = (np.abs(X) < 7) & (Z > -27) & (Z < -8)
deep = sel & (H > 3)
zs = np.unique(Z[deep])
print("depth rows (z: x-width, max depth)")
for z in zs[::2]:
    row = deep & (Z == z)
    xs = X[row]
    print(f"  z {z:6.2f}: width {xs.max() - xs.min() + step:5.2f}  x {xs.min():5.2f}..{xs.max():5.2f}  depth {np.nanmax(H[row]):5.2f}")

# undercut: cast rays at several heights horizontally? Instead: section the BOTTOM_COVER at heights
scene = trimesh.load("ref/MaxView_camera.glb")
for node in scene.graph.nodes_geometry:
    T, g = scene.graph[node]
    if g == "BOTTOM_COVER":
        m = scene.geometry[g].copy(); m.apply_transform(T); m.apply_scale(1000.0)
for y in (1.2, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0):
    sec = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if sec is None:
        continue
    out = []
    for e in sec.discrete:
        p = np.asarray(e)
        if (np.abs(p[:, 0]) < 8).all() and (p[:, 2] > -28).all() and (p[:, 2] < -8).all():
            out.append((round(p[:, 0].max() - p[:, 0].min(), 2), round(p[:, 2].min(), 2), round(p[:, 2].max(), 2)))
    print(f"y {y:4.1f}: loops near keyhole (xwidth, zmin, zmax): {sorted(out, reverse=True)[:4]}")
