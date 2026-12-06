"""Height map of the camera underside (first 12 mm) from the GLB -> PNG + keyhole candidates."""
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

scene = trimesh.load("ref/MaxView_camera.glb")
meshes = []
for node in scene.graph.nodes_geometry:
    T, gname = scene.graph[node]
    if gname in ("BOTTOM_COVER", "RUBBER_FOOT", "SCREW_NUT", "HOLDER", "NIGHT_LIGHT_COVER", "SWITCH_COVER"):
        g = scene.geometry[gname].copy()
        g.apply_transform(T)
        g.apply_scale(1000.0)
        meshes.append(g)
m = trimesh.util.concatenate(meshes)

# ray cast upward from below on a grid: first hit height = underside surface
step = 0.25
xs = np.arange(-41, 41, step)
X, Z = np.meshgrid(xs, xs)
orig = np.c_[X.ravel(), np.full(X.size, -5.0), Z.ravel()]
dirs = np.tile([0, 1.0, 0], (len(orig), 1))
loc, idx, _ = m.ray.intersects_location(orig, dirs, multiple_hits=False)
H = np.full(X.size, np.nan)
H[idx] = loc[:, 1]
H = H.reshape(X.shape)
np.save("ref/underside_height.npy", np.stack([X, Z, H]))

fig, ax = plt.subplots(figsize=(9, 8), dpi=110)
im = ax.imshow(np.clip(H, 0, 12), origin="lower", extent=[xs[0], xs[-1], xs[0], xs[-1]], cmap="viridis")
ax.set_xlabel("x [mm]")
ax.set_ylabel("z [mm] (USB side = -z)")
ax.set_title("Camera underside: height of first surface above the foot [mm]")
plt.colorbar(im, ax=ax)
ax.grid(True, alpha=0.3)
fig.savefig("ref/underside_height.png")

# profiles through the centre
for name, prof, coord in (("x-axis (z=0)", H[len(xs) // 2, :], xs), ("z-axis (x=0)", H[:, len(xs) // 2], xs)):
    print(name)
    for c, h in zip(coord[::8], prof[::8]):
        print(f"  {c:6.1f}: {h:5.2f}" if not np.isnan(h) else f"  {c:6.1f}:   -")
