"""Checks for mount.py v2 (exec after mount.py with RUN_BUILD=False). Sets PARTS for build(PARTS).

1. every part is a valid single solid
2. assembly fit: bolts in the joints, lock pin, clamp screw - no interference with the parts they pass
3. camera proxy vs plate when locked and while hooking on
4. joint range: no collisions over a grid of J1/J2 angles (incl. the joint bolts)
5. printability: down-facing area (overhang steeper than 45 deg) per part in print orientation,
   excluding the bed face; thread flanks and short bridges are expected and listed separately
"""
import math

import Part
from FreeCAD import Vector as V

PARTS = make_parts()
ok = True
for n, s in PARTS.items():
    good = s.isValid() and len(s.Solids) == 1
    ok &= good
    print(f"{n:12s} valid={s.isValid()} solids={len(s.Solids)}")

# --- 2. assembly fit
def phased(b, part, centre, axis, steps=16):
    """A real bolt finds its thread phase when screwed in. Rotating a helical thread about its axis is
    the same as shifting it axially - rotate, so the head does not move into the next part."""
    best = None
    for k in range(steps):
        bb = b.copy()
        bb.rotate(centre, axis, 360.0 * k / steps)
        v = bb.common(PARTS[part]).Volume
        if best is None or v < best[0]:
            best = (v, bb)
    return best[1]


b1 = phased(placed_bolt(PARTS["joint_bolt"], Z_J1), "clamp", V(0, 0, Z_J1), V(1, 0, 0))
b2 = phased(placed_bolt(PARTS["joint_bolt"], Z_J2), "stem", V(0, 0, Z_J2), V(1, 0, 0))
pin = placed_pin(PARTS["lock_pin"])
scr = phased(placed_screw(PARTS["clamp_screw"], 8.0), "clamp", V(CW / 2, 0, SPINDLE_Z), V(0, 1, 0))
fits = [("bolt J1", b1, "clamp"), ("bolt J1", b1, "arm"), ("bolt J2", b2, "stem"), ("bolt J2", b2, "arm"),
        ("lock pin", pin, "plate"), ("lock pin", pin, "stem"), ("clamp screw", scr, "clamp")]
for a, sa, b in fits:
    v = sa.common(PARTS[b]).Volume
    print(f"fit {a:11s} x {b:6s}: {v:7.3f} mm3")
    ok &= v < 0.5
v = PARTS["stem"].common(PARTS["plate"]).Volume
print(f"fit dovetail stem x plate: {v:.3f} mm3")
ok &= v < 0.5

# --- 3. camera vs plate
pin_zone = cyl(PIN_HEAD / 2 + 0.1, V(XC, PIN_Y, Z_PT), V(0, 0, 1), 10)
nub_zone = cyl(NUB_D / 2 + 0.1, V(XC, NUB_Y, Z_PT), V(0, 0, 1), 10)
plate_nopin = PARTS["plate"].cut(pin_zone).cut(nub_zone)
for slide in (0.0, KEY_LOCK_R - KEY_ENTRY_R):
    v = plate_nopin.common(camera_proxy(slide)).Volume
    print(f"camera vs plate (slide {slide:.1f}): {v:.2f} mm3")
    ok &= v < 0.01
v = pin.common(camera_proxy()).Volume
print(f"lock pin head vs camera: {v:.2f} mm3 (pin head flush in counterbore)")
ok &= v < 0.01

# --- 4. joint range
cam = camera_proxy()
work = dict(PARTS, camera=cam)
pairs = [("clamp", "arm"), ("clamp", "stem"), ("clamp", "plate"), ("clamp", "camera"), ("clamp", "bolt2"),
         ("screw", "arm"), ("screw", "stem"), ("screw", "plate"), ("screw", "camera"),
         ("arm", "plate"), ("arm", "camera"), ("bolt1", "stem"), ("bolt1", "plate"), ("bolt2", "plate"),
         ("pin", "clamp"), ("pin", "arm")]
free = 0
grid = [(a1, a2) for a1 in (-60, -45, -30, -15, 0, 15, 30) for a2 in (-a1 - 30, -a1, -a1 + 30)]
for a1, a2 in grid:
    c, a, st, pl, ca = pose(work, a1, a2)
    sh = {"clamp": c, "screw": scr, "arm": a, "stem": st, "plate": pl, "camera": ca,
          "pin": rot_x(rot_x(pin, a2, Z_J2), a1, Z_J1),
          "bolt1": rot_x(b1, a1, Z_J1), "bolt2": rot_x(rot_x(b2, a2, Z_J2), a1, Z_J1)}
    bad = [f"{p}x{q}" for p, q in pairs if sh[p].common(sh[q]).Volume > 0.5]
    if bad:
        print(f"  J1 {a1:4d}  J2 {a2:4d}: {', '.join(bad)}")
    else:
        free += 1
print(f"joint poses free: {free}/{len(grid)}")
for a1 in (-60, -30, 0, 30):
    c, a, st, pl, ca = pose(work, a1, -a1)
    bb = ca.BoundBox
    print(f"  J1 {a1:4d} levelled: camera centre y {(bb.YMin + bb.YMax) / 2:6.1f} (neg = over the pot)  base z {bb.ZMin:6.1f}")

# --- 5. printability (exact B-rep faces in print orientation)
# overhang = angle of a down-facing face from vertical (90 = flat ceiling).
# problem: overhang > 45.5 deg, except flat bridges <= BRIDGE_MAX and helical thread flanks (B-spline faces
# of the threaded parts, 45 deg profile + helix lead -> up to THREAD_OVH_MAX locally).
BRIDGE_MAX, OVH_MAX, THREAD_OVH_MAX = 15.0, 45.5, 52.0
print(f"printability (overhang > {OVH_MAX} deg, bridges > {BRIDGE_MAX} mm, thread flanks > {THREAD_OVH_MAX} deg)")
for n, s in PARTS.items():
    sh = print_oriented(n, s)
    bridges, threads_ovh, problems = [], [], []
    for f in sh.Faces:
        u0, u1, v0, v1 = f.ParameterRange
        nrm = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        c = f.CenterOfMass
        if nrm.z >= 0 or c.z < 0.25 or f.Area < 0.5:
            continue
        ovh = 90.0 - math.degrees(math.acos(min(1.0, -nrm.z)))
        if ovh <= OVH_MAX:
            continue
        bb = f.optimalBoundingBox(True, False)
        span = min(bb.XLength, bb.YLength)
        if ovh > 89.0:
            (bridges if span <= BRIDGE_MAX else problems).append(("bridge", round(span, 1), round(c.z, 1)))
        elif f.Surface.__class__.__name__ == "BSplineSurface" and n in ("joint_bolt", "clamp_screw", "clamp", "stem"):
            (threads_ovh if ovh <= THREAD_OVH_MAX else problems).append(round(ovh, 1))
        else:
            problems.append((round(ovh, 1), round(f.Area, 1), round(c.z, 1)))
    ok &= not problems
    print(f"  {n:12s} bridges {len(bridges):2d} (max {max([b[1] for b in bridges], default=0):4.1f} mm)"
          f"  thread flanks max {max(threads_ovh, default=0):4.1f} deg  problems {problems[:4]}")

print("keyhole: shank", PIN_SHANK, "in 4.25 slot | head", PIN_HEAD, "through 7.7 entry | lip play", PIN_CLEAR)
print("detent: engage", NUB_ENGAGE, f"mm, strain {3 * TONGUE_T * NUB_ENGAGE / (2 * TONGUE_L ** 2) * 100:.2f} %")
print(f"threads: M{JB_D:g}x{JB_P} joints, M{CL_D:g}x{CL_P} clamp, 45 deg flanks, depth {THREAD_DEPTH} P, play {THREAD_CLR} mm")
print("ALL CLEAR" if ok else "PROBLEMS FOUND")
