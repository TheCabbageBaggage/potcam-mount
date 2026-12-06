"""Vertical section through the keyhole (x = 0 plane) of BOTTOM_COVER + HOLDER -> PNG, and widths vs height."""
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

scene = trimesh.load("ref/MaxView_camera.glb")
ms = []
for node in scene.graph.nodes_geometry:
    T, g = scene.graph[node]
    if g in ("BOTTOM_COVER", "HOLDER", "SCREW_NUT", "RUBBER_FOOT"):
        m = scene.geometry[g].copy(); m.apply_transform(T); m.apply_scale(1000.0); ms.append((g, m))

fig, axs = plt.subplots(1, 2, figsize=(14, 6), dpi=110)
for ax, (normal, label, idx) in zip(axs, (([1, 0, 0], "section x=0 (z horizontal)", 2), ([0, 0, 1], "section z=-15 (x horizontal)", 0))):
    origin = [0, 0, 0] if normal[0] else [0, 0, -15.0]
    for g, m in ms:
        sec = m.section(plane_origin=origin, plane_normal=normal)
        if sec is None:
            continue
        for e in sec.discrete:
            p = np.asarray(e)
            ax.plot(p[:, idx], p[:, 1], lw=0.8, label=g)
    ax.set_title(label)
    ax.set_xlim(-30, 5) if idx == 2 else ax.set_xlim(-15, 15)
    ax.set_ylim(-1, 15)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
h, l = axs[0].get_legend_handles_labels()
axs[0].legend(dict(zip(l, h)).values(), dict(zip(l, h)).keys(), fontsize=7)
fig.savefig("ref/keyhole_section.png")
print("ok")
