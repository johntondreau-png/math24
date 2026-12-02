"""Draw half-section views (cut through the axis) of the printed parts."""
import os, sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

HERE = os.path.dirname(os.path.abspath(__file__))
parts = ["nose", "body", "fincan"]
fig, axes = plt.subplots(1, 3, figsize=(14, 7), gridspec_kw={"width_ratios": [1, 1, 1.6]})
for ax, name in zip(axes, parts):
    m = trimesh.load(os.path.join(HERE, f"{name}.stl"))
    for normal, col in (([0, 1, 0], "k"),):
        sec = m.section(plane_origin=[0, 0, 0], plane_normal=normal)
        segs = [[(a[0], a[2]), (b[0], b[2])] for a, b in sec.vertices[np.vstack([e.discrete(sec.vertices) for e in []] or [[0, 0]]).astype(int)]] if False else None
        lines = [sec.vertices[e.points][:, [0, 2]] for e in sec.entities]
        ax.add_collection(LineCollection(lines, colors=col, linewidths=0.8))
    ax.set_aspect("equal"); ax.autoscale(); ax.grid(alpha=0.3)
    ax.set_title(f"{name}.stl - section through axis (mm)")
plt.tight_layout()
plt.savefig(os.path.join(HERE, "sections.png"), dpi=110)
print("wrote sections.png")
