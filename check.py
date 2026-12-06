"""Checks for mount.py (exec after mount.py with RUN_BUILD=False).

1. every part is a valid solid
2. camera proxy vs plate (rim) when locked and while hooking on (slide back) - pin/nub excluded
3. joint range: no collisions between clamp / arm / stem / plate / camera over a grid of J1/J2 angles
4. keyhole fit numbers
"""
import Part
from FreeCAD import Vector as V

parts = make_parts()
for n, s in parts.items():
    print(f"{n:8s} valid={s.isValid()} solids={len(s.Solids)}")

# plate without pin and nub for the rim test
pin_zone = cyl(PIN_HEAD / 2 + 0.1, V(XC, PIN_Y, Z_PT), V(0, 0, 1), 10)
nub_zone = cyl(NUB_D / 2 + 0.1, V(XC, NUB_Y, Z_PT), V(0, 0, 1), 10)
plate_nopin = parts["plate"].cut(pin_zone).cut(nub_zone)
ok = True
for slide in (0.0, KEY_LOCK_R - KEY_ENTRY_R):
    v = plate_nopin.common(camera_proxy(slide)).Volume
    print(f"camera vs plate (slide {slide:.1f}): {v:.2f} mm3")
    ok &= v < 0.01

parts["camera"] = camera_proxy()
pairs = [("clamp", "arm"), ("clamp", "stem"), ("clamp", "plate"), ("clamp", "camera"),
         ("arm", "plate"), ("arm", "camera")]
results = {}
for a1 in (-60, -45, -30, -15, 0, 15, 30):
    for a2 in (-a1 - 30, -a1, -a1 + 30):
        c, a, st, pl, cam = pose(parts, a1, a2)
        shapes = {"clamp": c, "arm": a, "stem": st, "plate": pl, "camera": cam}
        bad = []
        for p, q in pairs:
            if shapes[p].common(shapes[q]).Volume > 0.5:
                bad.append(f"{p}x{q}")
        results[(a1, a2)] = bad
        if bad:
            print(f"  J1 {a1:4d}  J2 {a2:4d}: {', '.join(bad)}")
free = [k for k, v in results.items() if not v]
print(f"joint poses free: {len(free)}/{len(results)}")
# camera height / reach at the levelled poses
for a1 in (-60, -30, 0, 30):
    c, a, st, pl, cam = pose(parts, a1, -a1)
    bb = cam.BoundBox
    print(f"  J1 {a1:4d} levelled: camera centre y {(bb.YMin + bb.YMax) / 2:6.1f} (neg = over the pot)  base z {bb.ZMin:6.1f}")

print("keyhole: shank", PIN_SHANK, "in slot 4.25 | head", PIN_HEAD, "in entry 7.7 | lip clearance", PIN_CLEAR,
      "| head top above underside", round(LIP_T + PIN_CLEAR + (PIN_HEAD - PIN_SHANK) / 2 + 0.6, 2), "of 5.15 cavity")
print("detent: nub engage", NUB_ENGAGE, "mm, tongue", TONGUE_L, "x", TONGUE_W, "x", TONGUE_T,
      f"-> strain {3 * TONGUE_T * NUB_ENGAGE / (2 * TONGUE_L ** 2) * 100:.2f} %  force ~{3 * 3500 * TONGUE_W * TONGUE_T ** 3 / 12 * NUB_ENGAGE / TONGUE_L ** 3:.1f} N")
print("ALL CLEAR" if ok else "RIM COLLISION")
