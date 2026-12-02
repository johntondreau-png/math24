"""Estimate mass, stability and flight performance of the printed rocket.

* Mass: printed part volumes x filament density (assumes the thin walls print
  solid, which they do at 3 perimeters). Weigh your real parts and pass them in
  with --nose-g / --body-g / --fincan-g for better numbers.
* Stability: Barrowman center of pressure vs. center of gravity, with each
  motor loaded. You want a margin of at least 1.0 caliber (1.5-2 is better).
* Flight: 1-D vertical simulation with a constant drag coefficient.

These are planning estimates. Before flying, confirm them in OpenRocket
(free) with the official thrust curves from thrustcurve.org, and do a swing
test or a balance-point check on the real rocket.

Usage:
  python3 flight_specs.py                        # PETG, computed masses
  python3 flight_specs.py --material pla
  python3 flight_specs.py --nose-g 22 --body-g 45 --fincan-g 70
"""
import argparse
import math
import os

import numpy as np
import trimesh

import make_flyer as F

HERE = os.path.dirname(os.path.abspath(__file__))

DENSITY = {"pla": 1.24, "petg": 1.27, "pla-cf": 1.29, "petg-cf": 1.30, "pa-cf": 1.15, "asa": 1.07}

# Approximate thrust curves (time s, thrust N), digitized from published
# manufacturer data. Use the official .eng files from thrustcurve.org in
# OpenRocket for anything you rely on.
MOTORS = {
    "Estes D12": dict(
        length=70.0, total_g=44.0, prop_g=21.1, delays=[3, 5, 7],
        curve=[(0, 0), (0.049, 2.6), (0.116, 9.4), (0.184, 17.3), (0.237, 24.3), (0.282, 29.7),
               (0.297, 27.0), (0.311, 22.6), (0.322, 18.0), (0.348, 14.1), (0.386, 12.1),
               (0.442, 10.8), (0.546, 9.9), (0.718, 9.3), (0.879, 9.1), (1.066, 8.9),
               (1.257, 8.7), (1.436, 8.3), (1.59, 8.3), (1.612, 4.6), (1.65, 0)]),
    "Estes E12": dict(
        length=95.0, total_g=57.5, prop_g=35.8, delays=[4, 6, 8],
        curve=[(0, 0), (0.052, 5.0), (0.096, 9.9), (0.196, 24.1), (0.251, 31.4), (0.287, 33.0),
               (0.300, 29.9), (0.344, 17.1), (0.370, 14.4), (0.400, 13.0), (0.500, 11.7),
               (0.600, 11.2), (0.8, 11.1), (1.2, 11.1), (1.6, 11.1), (2.0, 11.0), (2.4, 11.1),
               (2.44, 0)]),
}

RECOVERY_G = {  # packed in the body tube
    "18 in nylon parachute": 18.0,
    "1 m Kevlar cord (to fin can)": 3.0,
    "1 m 1/4 in elastic cord": 8.0,
    "2 x quick links / swivel": 5.0,
    "wadding or Nomex blanket": 6.0,
}
GLUE_PAINT_G = 8.0

CD = 0.60            # whole-rocket drag coefficient (printed finish, 3 fins, lug)
ROD_M = 0.91         # 36 in launch rod
G = 9.81
RHO = 1.225


def part_masses(material, overrides):
    rho = DENSITY[material]
    out = {}
    for name in ("nose", "body", "fincan"):
        m = trimesh.load(os.path.join(HERE, f"{name}.stl"))
        out[name] = dict(mesh=m, g=overrides.get(name) or m.volume / 1000 * rho)
    return out


def stations(parts):
    """Return {component: (mass_g, cg_station_mm_from_nose_tip)}."""
    L = F.NOSE_LEN + F.BODY_LEN + F.FIN_ROOT
    nose = parts["nose"]["mesh"]
    z_tip = nose.bounds[1][2]
    body_top = F.NOSE_LEN
    return L, {
        "nose": (parts["nose"]["g"], z_tip - nose.center_mass[2]),
        "body": (parts["body"]["g"], body_top + F.BODY_LEN / 2),
        "fincan": (parts["fincan"]["g"], L - parts["fincan"]["mesh"].center_mass[2]),
        "recovery": (sum(RECOVERY_G.values()), body_top + 0.55 * F.BODY_LEN),
        "glue/paint": (GLUE_PAINT_G, body_top + 0.6 * F.BODY_LEN),
    }


def barrowman_cp(L):
    d = F.BODY_OD
    r = d / 2
    cn_n, x_n = 2.0, 0.466 * F.NOSE_LEN          # tangent ogive
    n, cr, ct, s, xr = F.FIN_COUNT, F.FIN_ROOT, F.FIN_TIP, F.FIN_SPAN, F.FIN_SWEEP
    lm = math.hypot(s, xr + ct / 2 - cr / 2)
    cn_f = (1 + r / (s + r)) * (4 * n * (s / d) ** 2) / (1 + math.sqrt(1 + (2 * lm / (cr + ct)) ** 2))
    x_root = L - cr
    x_f = x_root + xr * (cr + 2 * ct) / (3 * (cr + ct)) + (cr + ct - cr * ct / (cr + ct)) / 6
    return (cn_n * x_n + cn_f * x_f) / (cn_n + cn_f), cn_n + cn_f


def thrust(curve, t):
    ts, fs = zip(*curve)
    return float(np.interp(t, ts, fs, right=0.0))


def simulate(dry_g, motor, rod_m=ROD_M):
    curve = motor["curve"]
    burn = curve[-1][0]
    ts = np.linspace(0, burn, 2000)
    impulse_total = np.trapezoid([thrust(curve, t) for t in ts], ts)
    area = math.pi * (F.BODY_OD / 2000) ** 2
    dt = 0.001
    t = h = v = 0.0
    imp = 0.0
    rod_v = None
    vmax = amax = 0.0
    while True:
        f = thrust(curve, t)
        imp += f * dt
        m = (dry_g + motor["total_g"] - motor["prop_g"] * min(imp / impulse_total, 1)) / 1000
        drag = 0.5 * RHO * CD * area * v * abs(v)
        a = (f - drag) / m - G
        if t < 0.2 and a < 0 and h == 0:
            a = 0.0  # still sitting on the pad
        v += a * dt
        h += v * dt
        t += dt
        vmax = max(vmax, v)
        amax = max(amax, a)
        if rod_v is None and h >= rod_m:
            rod_v = v
        if t > burn and v <= 0:
            break
    return dict(impulse=impulse_total, burn=burn, apogee=h, t_apogee=t, coast=t - burn,
                vmax=vmax, amax=amax, rod_v=rod_v or 0.0,
                liftoff_g=dry_g + motor["total_g"])


def descent_rate(mass_g, dia_in, cd=0.8):
    a = math.pi * (dia_in * 0.0254 / 2) ** 2
    return math.sqrt(2 * mass_g / 1000 * G / (RHO * cd * a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--material", default="petg", choices=sorted(DENSITY))
    ap.add_argument("--nose-g", type=float)
    ap.add_argument("--body-g", type=float)
    ap.add_argument("--fincan-g", type=float)
    ap.add_argument("--ballast-g", type=float, default=0.0, help="clay packed into the nose tip")
    a = ap.parse_args()

    parts = part_masses(a.material, {"nose": a.nose_g, "body": a.body_g, "fincan": a.fincan_g})
    L, comps = stations(parts)
    if a.ballast_g:
        comps["nose ballast"] = (a.ballast_g, 0.45 * F.NOSE_LEN)
    dry = sum(m for m, _ in comps.values())
    cp, cn = barrowman_cp(L)

    print(f"== Printed rocket specs ({a.material.upper()}) ==")
    print(f"Length {L:.0f} mm, diameter {F.BODY_OD:.0f} mm, {F.FIN_COUNT} fins")
    for k, (m, x) in comps.items():
        print(f"  {k:11s} {m:6.1f} g   CG at {x:6.1f} mm from nose tip")
    print(f"Empty mass (no motor): {dry:.0f} g")
    print(f"Center of pressure (Barrowman): {cp:.0f} mm from nose tip  (CNa = {cn:.2f})")

    for name, mot in MOTORS.items():
        mx = L + (mot["length"] - F.MOTOR_TUBE_LEN) - mot["length"] / 2
        tot = dry + mot["total_g"]
        cg = (sum(m * x for m, x in comps.values()) + mot["total_g"] * mx) / tot
        margin = (cp - cg) / F.BODY_OD
        # clay ballast packed into the nose tip (~45% of the way down the ogive)
        xb = 0.45 * F.NOSE_LEN
        need = {t: max(0.0, (tot * cg - (cp - t * F.BODY_OD) * tot) / ((cp - t * F.BODY_OD) - xb))
                for t in (1.0, 1.5)}
        s = simulate(dry, mot)
        best = min(mot["delays"], key=lambda d: (round(abs(d - s["coast"]), 1), -d))
        print(f"\n-- {name} --")
        print(f"  liftoff mass {s['liftoff_g']:.0f} g, CG {cg:.0f} mm -> stability margin {margin:.2f} cal")
        print(f"  extra nose ballast for 1.0 cal: {need[1.0]:.0f} g, for 1.5 cal: {need[1.5]:.0f} g")
        print(f"  impulse {s['impulse']:.1f} Ns, burn {s['burn']:.2f} s")
        s48 = simulate(dry, mot, 1.22)
        print(f"  speed off 36 in rod: {s['rod_v']:.1f} m/s, off 48 in rod: {s48['rod_v']:.1f} m/s (want >= 13)")
        print(f"  max speed {s['vmax']:.0f} m/s (Mach {s['vmax'] / 343:.2f}), max accel {s['amax'] / G:.1f} g")
        print(f"  apogee {s['apogee']:.0f} m ({s['apogee'] * 3.281:.0f} ft) at {s['t_apogee']:.1f} s")
        print(f"  coast to apogee {s['coast']:.1f} s -> use delay {name.split()[1]}-{best}")
        land = dry + mot["total_g"] - mot["prop_g"]
        rates = ", ".join(f'{d}" {descent_rate(land, d):.1f} m/s' for d in (12, 15, 18, 24))
        print(f"  descent ({land:.0f} g): {rates}")


if __name__ == "__main__":
    main()
