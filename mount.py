"""potcam-mount v2.0 - fully 3D-printed clamp mount for the Babysense MaxView PRO camera.

No purchased parts: joint bolts, clamp screw, pad and lock pin are printed. PLA, no supports.
Parametric FreeCAD (Part workbench) script. Build / check:
    PCM_MODE=all freecad.cmd run.py
Set RUN_BUILD = False before exec() to load the definitions only (check.py).

World frame (assembled, joints at 0 deg): Z up, pot wall along X, -Y = into the pot, rim top z = 0.
The camera faces -Y; USB-C and the pairing switch point +Y (open side of the rim).

Camera data (ref/camera.md, from the vendor 3D model): base Ø 80.4, rubber feet r 25.4-31.1 (0.78 proud),
keyhole: entry Ø 7.7 at r 14.6, slot 4.25 wide to r 23.4, 2.06 lip. The plate hooks into it with a
printed pin + spring detent.

Chain: clamp --J1-- arm --J2-- stem --dovetail + lock pin-- plate --keyhole-- camera.
J1/J2: serrated faces (24 teeth = 15 deg), parallel axes (X). A printed M12 thumb bolt passes the arm and
threads into the clamp / stem half - no nut. J1 leans the arm over the pot, J2 levels the plate.
Clamp: printed M16 thumb screw in the outer jaw, snap-on pad.

Printability rules applied (checked in check.py where possible):
- every part has one flat face on the bed, overhangs <= 45 deg, bridges <= 18 mm
- teeth always print facing up; threads print vertically except the clamp jaw thread
  (horizontal, teardrop roof)
- horizontal holes are teardrops
- threads: 45 deg flanks (custom 90 deg profile, coarse pitch) -> no overhang beyond 45 deg
- loaded pins print lying (layers along the load path)
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
exec(open(os.path.join(HERE, "logo.py")).read())
exec(open(os.path.join(HERE, "threads.py")).read())

VERSION = "2.0"
OUT = os.path.join(HERE, "out")
LOGO_SVG = os.path.join(HERE, "assets", "acta-lab-lockup-hell.svg")
V = App.Vector
S2 = math.sqrt(2)

# ---------------------------------------------------------------- parameters (mm)
# clamp
GAP = 34.0                 # jaw opening
DEPTH_J = 30.0
BAR_T = 8.0
LEG_IN, LEG_OUT = 6.0, 13.0
CW = 24.0                  # clamp width along the wall (= print height)
SPINDLE_Z = -16.0
CL_D, CL_P, CL_LEN = 16.0, 2.5, 36.0
# joints
N_TEETH, TOOTH_H = 24, 1.2
R_TOOTH_IN, R_DISC = 8.0, 16.0
DISC_T = 8.0
MESH_GAP = TOOTH_H + 0.15
JB_D, JB_P = 12.0, 2.5         # printed joint bolt (coarse pitch: 1 mm thread depth)
THREAD_CLR = 0.4           # diametral play printed bolt/nut
TOWER_H = 20.0
ARM_L = 80.0
ARM_W = 22.0
# stem / dovetail
FL_T = 5.0                 # stem flange under the plate
LUG_DROP = 4.0             # J2 disc top -> flange bottom
DT_W0, DT_W1, DT_H = 9.0, 13.0, 2.0       # dovetail, 45 deg flanks; groove ceiling = 13.5 mm bridge
DT_CLR = 0.25
DT_Y0, DT_Y1 = -40.0, 8.0                 # tongue y range (open end of the groove at -Y)
LP_D, LP_HEAD, LP_Y = 4.0, 7.5, -16.0     # lock pin
LP_FLAT = 1.7                             # half thickness across the print flats
# plate / camera
PLATE_R, PLATE_T = 42.0, 6.5
RIM_RI, RIM_W, RIM_H, RIM_ARC = 37.0, 2.5, 3.5, 85.0
CAM_R = 40.2
FOOT_H = 0.78
LIP_T = 2.06
KEY_ENTRY_R, KEY_LOCK_R = 14.6, 21.3
PIN_SHANK, PIN_HEAD, PIN_CLEAR = 3.8, 7.2, 0.25
NUB_D, NUB_ENGAGE, NUB_RAMP = 5.0, 2.0, 60.0
TONGUE_W, TONGUE_T, TONGUE_L, TONGUE_SLOT = 6.0, 2.2, 30.0, 0.6
# branding
LOGO_ENGRAVE = True
ARM_LOGO_L, LOGO_DEPTH = 42.0, 0.6     # on the arm face that prints on top

# ---------------------------------------------------------------- derived
X_C0, X_C1 = 0.0, DISC_T                                   # clamp + stem joint halves, teeth on +X
X_A0, X_A1 = X_C1 + MESH_GAP, X_C1 + MESH_GAP + DISC_T     # arm, teeth on -X (both joints)
Z_J1 = BAR_T + TOWER_H
Z_J2 = Z_J1 + ARM_L
Z_FB = Z_J2 + R_DISC + LUG_DROP                            # flange bottom
Z_PB = Z_FB + FL_T                                         # plate bottom
Z_PT = Z_PB + PLATE_T
XC, YC = X_A1 / 2, 0.0
DT_X = DT_W1 / 2 + DT_CLR                                  # dovetail centre (stem prints from x = 0)
Z_US = Z_PT + FOOT_H
PIN_Y = YC + KEY_LOCK_R
NUB_Y = YC + KEY_ENTRY_R


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, p, d, h):
    return Part.makeCylinder(r, h, p, d)


def fuse_all(shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s


def prism(pts, d):
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(d)


def yz_prism(pts_yz, x0, x1):
    return prism([V(x0, y, z) for y, z in pts_yz], V(x1 - x0, 0, 0))


def xz_prism(pts_xz, y0, y1):
    return prism([V(x, y0, z) for x, z in pts_xz], V(0, y1 - y0, 0))


def teardrop_roof(c, axis, up, r, length):
    """45 deg roof for a horizontal hole: c = start centre, axis = hole direction, up = print-up."""
    side = axis.cross(up)
    side.normalize()
    pts = [c + side * (r / S2) + up * (r / S2), c + up * (r * S2), c - side * (r / S2) + up * (r / S2), c]
    return prism(pts, axis * length)


# ---------------------------------------------------------------- serrated joint faces (axis X)
def teeth(x_base, z_axis, facing=+1, half_pitch=False):
    p = 2 * math.pi / N_TEETH
    sol = []
    for k in range(N_TEETH):
        th = k * p + (p / 2 if half_pitch else 0.0)
        ws = []
        for r in (R_TOOTH_IN, R_DISC):
            a = (r * math.cos(th - p / 2), r * math.sin(th - p / 2))
            b = (r * math.cos(th + p / 2), r * math.sin(th + p / 2))
            c = (r * math.cos(th), r * math.sin(th))
            pts = [V(x_base - 0.01 * facing, a[0], z_axis + a[1]), V(x_base - 0.01 * facing, b[0], z_axis + b[1]),
                   V(x_base + TOOTH_H * facing, c[0], z_axis + c[1])]
            ws.append(Part.makePolygon(pts + [pts[0]]))
        sol.append(Part.makeLoft(ws, True, True))
    return fuse_all(sol).removeSplitter()


def joint_disc(x0, x1, z):
    return cyl(R_DISC, V(x0, 0, z), V(1, 0, 0), x1 - x0)


def tap_x(d, p, x0, length, z):
    return oriented(thread_tap(d, p, length, 0.0, THREAD_CLR), V(x0, 0, z), V(1, 0, 0))


# ---------------------------------------------------------------- clamp (prints on its x = 0 face)
def clamp():
    y_in0, y_in1 = -GAP / 2 - LEG_IN, -GAP / 2
    y_out0, y_out1 = GAP / 2, GAP / 2 + LEG_OUT
    s = fuse_all([
        box(0, CW, y_in0, y_out1, 0, BAR_T),
        box(0, CW, y_in0, y_in1, -DEPTH_J, 0.01),
        box(0, CW, y_out0, y_out1, -DEPTH_J, 0.01),
        yz_prism([(-18, BAR_T - 0.01), (18, BAR_T - 0.01), (10, Z_J1), (-10, Z_J1)], X_C0, X_C1),
        joint_disc(X_C0, X_C1, Z_J1),
    ]).removeSplitter()
    s = s.fuse(teeth(X_C1, Z_J1, +1))
    for z in (-6.0, -13.0, -20.0, -27.0):
        s = s.fuse(yz_prism([(y_in1 - 0.01, z - 1.2), (y_in1 + 0.8, z), (y_in1 - 0.01, z + 1.2)], 0, CW))
    s = s.cut(tap_x(JB_D, JB_P, X_C0, X_C1 - X_C0 + TOOTH_H, Z_J1))          # vertical in print
    # M16 jaw thread, horizontal in print -> teardrop roof towards +X (print up)
    c = V(CW / 2, y_out1, SPINDLE_Z)
    s = s.cut(oriented(thread_tap(CL_D, CL_P, LEG_OUT, 0.0, THREAD_CLR), c, V(0, -1, 0)))
    s = s.cut(teardrop_roof(V(CW / 2, y_out0 - 0.5, SPINDLE_Z), V(0, 1, 0), V(1, 0, 0), CL_D / 2 + 0.2, LEG_OUT + 1))
    return s.removeSplitter()


def mushroom(z0, r_neck, r_head, h_cyl, chamfer):
    """Snap head on a +Z axis: 45 deg cone from the neck, cylinder, chamfered top (all <= 45 deg)."""
    cone_h = r_head - r_neck
    s = Part.makeCone(r_neck, r_head, cone_h, V(0, 0, z0))
    s = s.fuse(cyl(r_head, V(0, 0, z0 + cone_h - 0.01), V(0, 0, 1), h_cyl + 0.01))
    s = s.fuse(Part.makeCone(r_head, r_head - chamfer, chamfer, V(0, 0, z0 + cone_h + h_cyl - 0.01)))
    return s


def lobed_knob(r, h, lobes=6, lobe_r=4.0):
    s = cyl(r - lobe_r, V(0, 0, 0), V(0, 0, 1), h)
    for k in range(lobes):
        a = 2 * math.pi * k / lobes
        s = s.fuse(cyl(lobe_r, V((r - lobe_r) * math.cos(a), (r - lobe_r) * math.sin(a), 0), V(0, 0, 1), h))
    return s.removeSplitter()


def clamp_screw():
    """Printed M16 thumb screw, prints head down; flat T-head at the tip slides into the pad."""
    head_h = 9.0
    s = lobed_knob(16.0, head_h)
    s = s.fuse(thread_rod(CL_D, CL_P, CL_LEN, head_h - 0.01, chamfer_bottom=False))
    tip = head_h + CL_LEN
    s = s.fuse(cyl(3.0, V(0, 0, tip - 0.5), V(0, 0, 1), 3.8))
    s = s.fuse(mushroom(tip + 3.2, 3.0, 4.5, 1.4, 0.4))
    return s.removeSplitter()


def pad():
    """Swivel pad, prints grip face down. The screw's T-head slides in sideways (no snap strain);
    a 0.1 mm pinch at the slot mouth keeps it from falling off."""
    s = cyl(10.0, V(0, 0, 0), V(0, 0, 1), 4.0).fuse(cyl(8.0, V(0, 0, 3.99), V(0, 0, 1), 7.0)).removeSplitter()
    head = cyl(4.8, V(0, 0, 4.6), V(0, 0, 1), 3.4).fuse(box(0, 11, -4.8, 4.8, 4.6, 8.0))
    neck = cyl(3.15, V(0, 0, 7.99), V(0, 0, 1), 3.1).fuse(box(0, 11, -3.15, 3.15, 7.99, 11.1))
    s = s.cut(head).cut(neck)
    for y0, y1 in ((2.9, 3.2), (-3.2, -2.9)):   # pinch bumps at the mouth (neck Ø 6.0 vs 5.8 gap)
        s = s.fuse(box(6.5, 8.0, y0, y1, 7.99, 11.0))
    for x in (-5.0, 0.0, 5.0):
        s = s.cut(box(x - 0.6, x + 0.6, -11, 11, -0.01, 0.6))
    return s.removeSplitter()


# ---------------------------------------------------------------- joint bolt (printed M12)
def joint_bolt():
    head_h = 10.0
    s = cyl(9.0, V(0, 0, 0), V(0, 0, 1), head_h)
    s = s.fuse(box(-13.0, 13.0, -4.0, 4.0, 0, head_h))
    s = s.fuse(cyl(4.0, V(-13.0, 0, 0), V(0, 0, 1), head_h)).fuse(cyl(4.0, V(13.0, 0, 0), V(0, 0, 1), head_h))
    plain = DISC_T + MESH_GAP - 0.5
    s = s.fuse(cyl(JB_D / 2 - 0.6, V(0, 0, head_h - 0.01), V(0, 0, 1), plain + 0.02))
    s = s.fuse(thread_rod(JB_D, JB_P, DISC_T + 0.5, head_h + plain, chamfer_bottom=False))
    return s.removeSplitter()


# ---------------------------------------------------------------- arm (prints on its logo face)
def arm():
    s = fuse_all([joint_disc(X_A0, X_A1, Z_J1), box(X_A0, X_A1, -ARM_W / 2, ARM_W / 2, Z_J1, Z_J2),
                  joint_disc(X_A0, X_A1, Z_J2)]).removeSplitter()
    s = s.fuse(teeth(X_A0, Z_J1, -1, half_pitch=True)).fuse(teeth(X_A0, Z_J2, -1, half_pitch=True))
    for z in (Z_J1, Z_J2):
        s = s.cut(cyl(JB_D / 2 + 0.3, V(X_A0 - 2, 0, z), V(1, 0, 0), DISC_T + 4))
    if LOGO_ENGRAVE:   # tooth-side face (prints on top -> engraving floors face up, no bridges), read from -X
        zc = (Z_J1 + Z_J2) / 2
        for t in place(lockup_tools(LOGO_SVG, ARM_LOGO_L, LOGO_DEPTH), V(X_A0, 0, zc), V(0, 0, 1), V(0, 1, 0)):
            s = s.cut(t)
    return s.removeSplitter()


# ---------------------------------------------------------------- stem (prints on its x = 0 face)
def dovetail(clr=0.0, y0=DT_Y0, y1=DT_Y1, z0=None):
    z0 = Z_PB if z0 is None else z0
    w0, w1 = DT_W0 + 2 * clr, DT_W1 + 2 * clr
    return xz_prism([(DT_X - w0 / 2, z0 - 0.01), (DT_X + w0 / 2, z0 - 0.01),
                     (DT_X + w1 / 2, z0 + DT_H + clr), (DT_X - w1 / 2, z0 + DT_H + clr)], y0, y1)


def stem():
    fx1 = DT_X + DT_W1 / 2 + 2.0
    web = yz_prism([(-14, Z_J2), (14, Z_J2), (14, Z_FB + 0.01), (-14, Z_FB + 0.01)], X_C0, X_C1)
    flange = box(0, fx1, DT_Y0, DT_Y1, Z_FB, Z_PB)
    s = fuse_all([joint_disc(X_C0, X_C1, Z_J2), web, flange]).removeSplitter()
    s = s.fuse(dovetail())
    s = s.fuse(teeth(X_C1, Z_J2, +1))
    s = s.cut(tap_x(JB_D, JB_P, X_C0, X_C1 - X_C0 + TOOTH_H, Z_J2))
    # lock pin hole (Z axis, horizontal in print -> teardrop towards +X)
    lp = cyl(LP_D / 2 + 0.15, V(DT_X, LP_Y, Z_FB + 1.0), V(0, 0, 1), FL_T + DT_H + 2)
    lp = lp.fuse(teardrop_roof(V(DT_X, LP_Y, Z_FB + 1.0), V(0, 0, 1), V(1, 0, 0), LP_D / 2 + 0.15, FL_T + DT_H + 2))
    return s.cut(lp)


# ---------------------------------------------------------------- camera plate (prints on its bottom face)
def plate():
    s = cyl(PLATE_R, V(XC, YC, Z_PB), V(0, 0, 1), PLATE_T)
    ring = cyl(RIM_RI + RIM_W, V(XC, YC, Z_PT - 0.01), V(0, 0, 1), RIM_H).cut(
        cyl(RIM_RI, V(XC, YC, Z_PT - 1), V(0, 0, 1), RIM_H + 2))
    ring = ring.common(Part.makeCone(RIM_RI + RIM_W + RIM_H, RIM_RI, RIM_H + RIM_W, V(XC, YC, Z_PT - 0.01)))
    a = math.radians(RIM_ARC)
    wedge = Part.Face(Part.makePolygon([V(XC, YC, 0), V(XC - 80 * math.sin(a), YC - 80 * math.cos(a), 0),
                                        V(XC, YC - 150, 0), V(XC + 80 * math.sin(a), YC - 80 * math.cos(a), 0),
                                        V(XC, YC, 0)])).extrude(V(0, 0, 400))
    s = s.fuse(ring.common(wedge))
    z_head = Z_US + LIP_T + PIN_CLEAR
    pin = cyl(PIN_SHANK / 2, V(XC, PIN_Y, Z_PT - 0.01), V(0, 0, 1), z_head - Z_PT + 0.01)
    s = s.fuse(pin.fuse(oriented(mushroom(0, PIN_SHANK / 2, PIN_HEAD / 2, 0.6, 0.3), V(XC, PIN_Y, z_head), V(0, 0, 1))))
    # dovetail groove from below, open at -Y, stop at DT_Y1 + 0.5
    s = s.cut(dovetail(DT_CLR, -PLATE_R - 5, DT_Y1 + 0.5, Z_PB))
    # lock pin: through hole + counterbore flush with the camera face
    s = s.cut(cyl(LP_D / 2 + 0.15, V(DT_X, LP_Y, Z_PB - 1), V(0, 0, 1), PLATE_T + 2))
    s = s.cut(cyl(LP_HEAD / 2 + 0.2, V(DT_X, LP_Y, Z_PT - 1.6), V(0, 0, 1), 2.0))
    # spring detent: tongue on the bed (bottom of the plate), nub up through the slot
    x_end, x_root = XC + NUB_D / 2 + 1.0, XC + NUB_D / 2 + 1.0 - TONGUE_L
    y0, y1 = NUB_Y - TONGUE_W / 2, NUB_Y + TONGUE_W / 2
    s = s.cut(box(x_root, x_end + TONGUE_SLOT, y0 - TONGUE_SLOT, y1 + TONGUE_SLOT, Z_PB - 1, Z_PT + 1))
    s = s.fuse(box(x_root - 0.5, x_end, y0, y1, Z_PB, Z_PB + TONGUE_T))
    nub_top = Z_US + NUB_ENGAGE
    nub = cyl(NUB_D / 2, V(XC, NUB_Y, Z_PB + TONGUE_T - 0.01), V(0, 0, 1), nub_top - Z_PB - TONGUE_T + 0.01)
    t = math.tan(math.radians(NUB_RAMP))
    ya, yb = NUB_Y - NUB_D / 2, NUB_Y + NUB_D / 2
    nub = nub.cut(yz_prism([(ya - 3, Z_US - 3 * t), (ya + NUB_ENGAGE / t, nub_top), (ya - 3, nub_top + 3)], XC - 5, XC + 5))
    nub = nub.cut(yz_prism([(yb + 1, nub_top - 1.8), (yb - 1.0, nub_top + 0.01), (yb + 1, nub_top + 2)], XC - 5, XC + 5))
    return s.fuse(nub).removeSplitter()


def lock_pin():
    """Prints lying on a flat (layers along the pin -> strong in shear). Two flats at +-LP_FLAT in X on
    shaft and head; the round holes take it. Length: plate + dovetail + 2 mm into the flange."""
    L = (Z_PT - 1.6) - (Z_FB + 2.0)
    s = cyl(LP_HEAD / 2, V(0, 0, 0), V(0, 0, 1), 1.6)
    s = s.fuse(cyl(LP_D / 2, V(0, 0, 1.59), V(0, 0, 1), L))
    s = s.fuse(Part.makeCone(LP_D / 2, LP_D / 2 - 0.5, 0.5, V(0, 0, 1.6 + L - 0.01)))
    return s.common(box(-LP_FLAT, LP_FLAT, -10, 10, -1, 30)).removeSplitter()


# ---------------------------------------------------------------- kinematics / proxies
def rot_x(shape, a, z_axis):
    s = shape.copy()
    s.rotate(V(0, 0, z_axis), V(1, 0, 0), a)
    return s


def pose(parts, a1, a2):
    arm_s = rot_x(parts["arm"], a1, Z_J1)
    up = {k: rot_x(rot_x(parts[k], a2, Z_J2), a1, Z_J1) for k in ("stem", "plate", "camera")}
    return parts["clamp"], arm_s, up["stem"], up["plate"], up["camera"]


def camera_proxy(slide=0.0):
    x, y, z = XC, YC + slide, Z_PT
    s = cyl(31.1, V(x, y, z), V(0, 0, 1), FOOT_H + 0.5)
    s = s.fuse(Part.makeCone(31.1, 36.4, 3.5, V(x, y, z + FOOT_H + 0.5)))
    s = s.fuse(Part.makeCone(36.4, CAM_R, 7.0, V(x, y, z + FOOT_H + 4.0)))
    s = s.fuse(cyl(CAM_R, V(x, y, z + FOOT_H + 11.0), V(0, 0, 1), 98.0))
    return s.removeSplitter()


def placed_bolt(bolt, z_axis):
    b = bolt.copy()
    b.rotate(V(0, 0, 0), V(0, 1, 0), -90)            # +Z -> -X
    b.translate(V(X_A1 + 10.0, 0, z_axis))
    return b


def placed_pin(pin):
    p = pin.copy()
    p.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    p.translate(V(DT_X, LP_Y, Z_PT))
    return p


def placed_screw(screw, turned_in):
    """Clamp screw from outside (+Y) into the jaw; turned_in = mm the head is from the jaw face."""
    s = screw.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), 90)            # +Z -> -Y
    s.translate(V(CW / 2, GAP / 2 + LEG_OUT + turned_in + 9.0, SPINDLE_Z))
    return s


# ---------------------------------------------------------------- export
PRINT_ROT = {
    "clamp": (V(0, 1, 0), -90),      # x = 0 face down (print up = +X)
    "arm": (V(0, 1, 0), 90),         # logo face down (print up = -X)
    "stem": (V(0, 1, 0), -90),       # x = 0 face down (print up = +X)
    "plate": None,                   # bottom down
    "joint_bolt": None, "clamp_screw": None, "pad": None,
    "lock_pin": (V(0, 1, 0), -90),   # lying on its -X flat
}
QTY = {"clamp": 1, "arm": 1, "stem": 1, "plate": 1, "joint_bolt": 2, "clamp_screw": 1, "pad": 1, "lock_pin": 1}


def print_oriented(name, shape):
    sh = shape.copy()
    rot = PRINT_ROT[name]
    if rot is not None:
        sh.rotate(V(0, 0, 0), rot[0], rot[1])
    bb = sh.optimalBoundingBox(True, False)   # BoundBox uses B-spline poles and floats threaded parts
    sh.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    return sh


def export(name, shape):
    sh = print_oriented(name, shape)
    bb = sh.optimalBoundingBox(True, False)
    mesh = MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(OUT, name + ".stl"))
    print(f"{name:12s} x{QTY[name]} {bb.XLength:6.1f} x {bb.YLength:5.1f} x {bb.ZLength:5.1f} mm  "
          f"vol {shape.Volume / 1000:5.1f} cm3  valid={shape.isValid()}")


def make_parts():
    return {"clamp": clamp(), "arm": arm(), "stem": stem(), "plate": plate(), "joint_bolt": joint_bolt(),
            "clamp_screw": clamp_screw(), "pad": pad(), "lock_pin": lock_pin()}


def build(parts=None):
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".stl"):
            os.remove(os.path.join(OUT, f))
    p = parts or make_parts()
    for n, sh in p.items():
        export(n, sh)
    doc = App.newDocument("potcam_mount")
    for n in ("clamp", "arm", "stem", "plate"):
        doc.addObject("Part::Feature", n).Shape = p[n]
    doc.addObject("Part::Feature", "bolt_j1").Shape = placed_bolt(p["joint_bolt"], Z_J1)
    doc.addObject("Part::Feature", "bolt_j2").Shape = placed_bolt(p["joint_bolt"], Z_J2)
    doc.addObject("Part::Feature", "lock_pin").Shape = placed_pin(p["lock_pin"])
    doc.addObject("Part::Feature", "clamp_screw").Shape = placed_screw(p["clamp_screw"], 8.0)
    doc.addObject("Part::Feature", "camera_proxy").Shape = camera_proxy()
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "potcam_mount.FCStd"))
    Part.export([o for o in doc.Objects if o.Name != "camera_proxy"], os.path.join(OUT, "potcam_mount.step"))
    print(f"v{VERSION}  J1 z {Z_J1}  J2 z {Z_J2}  plate top z {Z_PT}  camera centre ({XC:.2f}, {YC:.1f})")


if globals().get("RUN_BUILD", True):
    build()
