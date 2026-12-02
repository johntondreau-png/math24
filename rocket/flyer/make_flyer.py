"""Flyable 3D-printed model rocket for 24 mm motors (Estes D12 / E12 class).

Three printed parts, each printed upright with no supports (every overhang is
<= 45 deg and every bridge is under 20 mm):

  nose.stl    hollow tangent-ogive nose cone with shoulder and shock-cord bar
  body.stl    body tube / parachute bay
  fincan.stl  fin can: 3 through-the-wall fins, 24 mm motor mount with thrust
              ring, conical bulkhead, shock-cord anchor, launch lug, and a
              coupler that glues into the body tube

All dimensions are in mm. Everything fits the 256 mm build volume of a Bambu
Lab P2S (and most 220 mm+ printers).

Usage:  python3 make_flyer.py            # writes the STLs + preview_flyer.png
Needs:  pip install numpy trimesh manifold3d scipy shapely matplotlib
"""
import os
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- design parameters ----------------
BODY_OD = 42.0          # outer diameter of every tube (close to a BT-60)
WALL = 1.2              # tube wall: 3 perimeters at 0.4 mm line width
FIT = 0.20              # radial clearance for slip fits (nose shoulder)
GLUE_FIT = 0.15         # radial clearance for the glued coupler

NOSE_LEN = 150.0        # ogive length (about 3.6 calibers)
NOSE_SHOULDER = 30.0    # length of the shoulder that slides into the body

BODY_LEN = 240.0        # body tube length (parachute bay)

FIN_COUNT = 3
FIN_THICK = 2.4
FIN_ROOT = 100.0        # root chord (= visible fin-can length)
FIN_TIP = 40.0          # tip chord
FIN_SPAN = 70.0         # from body surface to fin tip
FIN_SWEEP = 70.0        # axial distance, root leading edge -> tip leading edge

MOTOR_D = 24.0          # 24 mm motor class
MOTOR_CLEAR = 0.4       # diametral clearance; adjust after a test print
MOTOR_TUBE_WALL = 1.6
MOTOR_TUBE_LEN = 70.0   # D12 sits flush; a 95 mm E12 sticks out 25 mm
THRUST_HOLE_D = 18.0    # hole in the thrust ring for the ejection charge

COUPLER_LEN = 25.0
LUG_ROD_D = 6.35        # 1/4" launch rod (also works on 3/16")
LUG_LEN = 80.0

SEG = 160
# ---------------------------------------------------

R = BODY_OD / 2
R_IN = R - WALL
MT_IN = (MOTOR_D + MOTOR_CLEAR) / 2
MT_OUT = MT_IN + MOTOR_TUBE_WALL


def _union(parts):
    return trimesh.boolean.union(parts, engine="manifold")


def _diff(a, b):
    return trimesh.boolean.difference([a, b], engine="manifold")


def revolve_loop(loop, n=SEG):
    """Revolve a closed (r, z) polygon (all r > 0) about the Z axis."""
    loop = np.asarray(loop, float)
    m = len(loop)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    verts = np.concatenate([np.c_[r * np.cos(a), r * np.sin(a), np.full(n, z)] for r, z in loop])
    faces = []
    for p in range(m):
        q = (p + 1) % m
        for i in range(n):
            j = (i + 1) % n
            faces += [(p * n + i, q * n + i, q * n + j), (p * n + i, q * n + j, p * n + j)]
    mesh = trimesh.Trimesh(verts, np.array(faces), process=True)
    if mesh.volume < 0:
        mesh.invert()
    return mesh


def revolve_solid(profile, n=SEG):
    """Revolve an open (r, z) profile whose ends lie on the axis (r = 0)."""
    rings, verts, faces = [], [], []
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for r, z in profile:
        if r == 0:
            rings.append([len(verts)])
            verts.append((0, 0, z))
        else:
            s = len(verts)
            verts += list(zip(r * np.cos(a), r * np.sin(a), np.full(n, z)))
            rings.append(list(range(s, s + n)))
    for lo, hi in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(lo) == 1:
                faces.append((lo[0], hi[j], hi[i]))
            elif len(hi) == 1:
                faces.append((lo[i], lo[j], hi[0]))
            else:
                faces += [(lo[i], lo[j], hi[j]), (lo[i], hi[j], hi[i])]
    mesh = trimesh.Trimesh(np.array(verts), np.array(faces), process=True)
    if mesh.volume < 0:
        mesh.invert()
    return mesh


def ogive_r(x, length=NOSE_LEN, radius=R):
    """Radius of a tangent ogive at distance x above its base."""
    rho = (radius ** 2 + length ** 2) / (2 * radius)
    return np.sqrt(np.maximum(rho ** 2 - x ** 2, 0)) + radius - rho


def box(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0])
    b.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    return b


def plate(outline_rz, thick, angle):
    """Extrude an (r, z) outline to a vertical plate along the radial direction `angle`."""
    poly = trimesh.path.polygons.Polygon(outline_rz)
    p = trimesh.creation.extrude_polygon(poly, thick)
    p.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, -thick / 2], [0, 1, 0, 0], [0, 0, 0, 1]]))
    p.apply_transform(trimesh.transformations.rotation_matrix(angle, [0, 0, 1]))
    return p


# ---------------- parts ----------------
def nose():
    r_sh = R_IN - FIT                    # shoulder outer radius
    ch = R - r_sh                        # 45 deg chamfer up to full diameter
    z_base = NOSE_SHOULDER + ch
    xs = np.linspace(0, NOSE_LEN, 60)
    outer = [(0.0, 0.0), (r_sh, 0.0), (r_sh, NOSE_SHOULDER)]
    outer += [(max(float(ogive_r(x)), 0.8), z_base + x) for x in xs[:-1]]
    outer += [(0.8, z_base + NOSE_LEN - 0.5), (0.0, z_base + NOSE_LEN)]
    solid = revolve_solid(outer)

    # hollow interior, wall ~WALL thick, open at the bottom
    inner = [(0.0, -1.0), (r_sh - WALL, -1.0), (r_sh - WALL, NOSE_SHOULDER)]
    for x in xs:
        r = float(ogive_r(x)) - WALL
        if r < 1.0:
            break
        inner.append((r, z_base + x))
    inner.append((0.0, inner[-1][1] + 1.0))
    shell = _diff(solid, revolve_solid(inner))

    # shock-cord bar across the shoulder opening (prints on the bed)
    bar = box(-(r_sh - 0.5), r_sh - 0.5, -2.5, 2.5, 0, 5)
    return _union([shell, bar])


def body():
    return revolve_loop([(R_IN, 0), (R, 0), (R, BODY_LEN), (R_IN, BODY_LEN)])


def fincan():
    H = FIN_ROOT
    rc = R_IN - GLUE_FIT                  # coupler outer radius
    rci = rc - MOTOR_TUBE_WALL            # coupler inner radius
    outer_wall = revolve_loop([
        (R_IN, 0), (R, 0), (R, H), (rc, H), (rc, H + COUPLER_LEN),
        (rci, H + COUPLER_LEN), (rci, H), (R_IN, H - (R_IN - rci)),
    ])
    hole_r = THRUST_HOLE_D / 2
    motor_tube = revolve_loop([
        (MT_IN, 0), (MT_OUT, 0), (MT_OUT, MOTOR_TUBE_LEN + 3), (hole_r, MOTOR_TUBE_LEN + 3),
        (hole_r, MOTOR_TUBE_LEN), (MT_IN, MOTOR_TUBE_LEN - (MT_IN - hole_r)),
    ])
    # 45 deg conical bulkhead sealing the space between the motor tube and the wall
    rw = R_IN + 0.3
    z0 = MOTOR_TUBE_LEN - (rw - MT_OUT)
    bulkhead = revolve_loop([(MT_OUT - 0.3, MOTOR_TUBE_LEN), (rw, z0), (rw, z0 + 2.5), (MT_OUT - 0.3, MOTOR_TUBE_LEN + 2.5)])

    parts = [outer_wall, motor_tube, bulkhead]
    tip_r = R + FIN_SPAN
    root_le = H
    tip_le = H - FIN_SWEEP
    fin_outline = [
        (MT_OUT - 0.5, 0), (tip_r, 0), (tip_r, tip_le),
        (R, root_le), (R - WALL / 2, root_le), (R - WALL / 2, z0 - 4), (MT_OUT - 0.5, z0 - 4),
    ]
    for k in range(FIN_COUNT):
        parts.append(plate(fin_outline, FIN_THICK, 2 * np.pi * k / FIN_COUNT))

    # shock-cord anchor: a plate across the coupler with two cord holes
    zt = MOTOR_TUBE_LEN + 3
    anchor = box(-(R_IN + 0.3), R_IN + 0.3, -1.6, 1.6, zt, zt + 14)
    for x in (-14.0, 14.0):
        h = trimesh.creation.cylinder(radius=2.6, height=10, sections=32)
        h.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        h.apply_translation([x, 0, zt + 7])
        anchor = _diff(anchor, h)
    parts.append(anchor)

    # launch lug between two fins
    lug_in = LUG_ROD_D / 2 + 0.3
    lug_out = lug_in + 1.2
    ang = np.pi / FIN_COUNT
    c = R + lug_out - 0.8
    lug = revolve_loop([(lug_in, 0), (lug_out, 0), (lug_out, LUG_LEN), (lug_in, LUG_LEN)], n=48)
    lug.apply_translation([c * np.cos(ang), c * np.sin(ang), 0])
    parts.append(lug)

    can = _union(parts)
    # keep the rod channel clear where it touches the wall
    bore = trimesh.creation.cylinder(radius=lug_in, height=2 * LUG_LEN, sections=48)
    bore.apply_translation([c * np.cos(ang), c * np.sin(ang), LUG_LEN / 2])
    return _diff(can, bore)


def fit_test():
    """Short rings to check slip/glue/motor fits before printing full parts.

    Left to right: body-tube ring, nose-shoulder ring (should slide in snugly),
    coupler ring (should push in firmly), motor-tube ring (a motor should slide
    in with light friction). Adjust FIT / GLUE_FIT / MOTOR_CLEAR to taste.
    """
    rc = R_IN - GLUE_FIT
    r_sh = R_IN - FIT
    rings = [
        revolve_loop([(R_IN, 0), (R, 0), (R, 15), (R_IN, 15)]),
        revolve_loop([(r_sh - WALL, 0), (r_sh, 0), (r_sh, 10), (r_sh - WALL, 10)]),
        revolve_loop([(rc - MOTOR_TUBE_WALL, 0), (rc, 0), (rc, 10), (rc - MOTOR_TUBE_WALL, 10)]),
        revolve_loop([(MT_IN, 0), (MT_OUT, 0), (MT_OUT, 15), (MT_IN, 15)]),
    ]
    for k, ring in enumerate(rings):
        ring.apply_translation([k * (BODY_OD + 6), 0, 0])
    return _union(rings)


def build_all():
    return {"nose": nose(), "body": body(), "fincan": fincan(), "fit_test": fit_test()}


def assembled(parts):
    """Place parts in flight position, z = 0 at the aft end of the fin can."""
    fc = parts["fincan"].copy()  # fit_test is not part of the assembly
    bd = parts["body"].copy()
    bd.apply_translation([0, 0, FIN_ROOT])
    ns = parts["nose"].copy()
    ns.apply_translation([0, 0, FIN_ROOT + BODY_LEN - NOSE_SHOULDER])
    return {"fincan": fc, "body": bd, "nose": ns}


def render_preview(parts, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    asm = assembled(parts)
    colors = {"nose": (0.95, 0.95, 0.95), "body": (0.85, 0.30, 0.20), "fincan": (0.20, 0.25, 0.30)}
    fig = plt.figure(figsize=(12, 9))
    light = np.array([0.5, -0.6, 0.6])
    light /= np.linalg.norm(light)

    ax = fig.add_subplot(1, 2, 1, projection="3d")
    for name, m in asm.items():
        shade = np.clip(m.face_normals @ light, 0, 1) * 0.65 + 0.35
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=np.outer(shade, colors[name]), edgecolor="none"))
    top = FIN_ROOT + BODY_LEN + NOSE_LEN + 10
    ax.set_xlim(-top / 2 / 2.2, top / 2 / 2.2)
    ax.set_ylim(-top / 2 / 2.2, top / 2 / 2.2)
    ax.set_zlim(0, top)
    ax.set_box_aspect((1, 1, 2.2))
    ax.view_init(10, -60)
    ax.axis("off")
    ax.set_title("Assembled (≈" + f"{top - 10:.0f}" + " mm)")

    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    m = parts["fincan"]
    shade = np.clip(m.face_normals @ light, 0, 1) * 0.65 + 0.35
    ax2.add_collection3d(Poly3DCollection(m.triangles, facecolors=np.outer(shade, colors["fincan"]), edgecolor="none"))
    s = R + FIN_SPAN + 5
    ax2.set_xlim(-s, s)
    ax2.set_ylim(-s, s)
    ax2.set_zlim(-20, 2 * s - 20)
    ax2.set_box_aspect((1, 1, 1))
    ax2.view_init(-35, -60)
    ax2.axis("off")
    ax2.set_title("Fin can from below (motor mount)")
    plt.savefig(path, dpi=100, bbox_inches="tight")


if __name__ == "__main__":
    parts = build_all()
    for name, m in parts.items():
        out = os.path.join(HERE, f"{name}.stl")
        m.export(out)
        e = m.extents
        print(f"{name:7s} {e[0]:6.1f} x {e[1]:6.1f} x {e[2]:6.1f} mm  "
              f"watertight={m.is_watertight}  volume={m.volume / 1000:6.2f} cm^3")
    render_preview(parts, os.path.join(HERE, "preview_flyer.png"))
    print("wrote preview_flyer.png")
