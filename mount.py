"""potcam-mount v1.0 - clamp mount for the Babysense MaxView PRO camera (flower-pot rim, shelf edge, ...).

Parametric FreeCAD (Part workbench) script, all parts printable in PLA without supports.
Run headless:
    freecad.cmd -c "import os; os.chdir('<dir>'); __file__='mount.py'; exec(open('mount.py').read())"
Set RUN_BUILD = False before exec() to load the definitions only (check.py).

World frame (assembled, both joints at 0 deg): Z up, the pot wall runs along X, -Y = into the pot.
Pot rim top at z = 0. The camera faces -Y, its USB port and pairing switch point +Y (open side of the rim).

Camera data (ref/camera.md, measured from the vendor 3D model): round base Ø 80.4 mm, rubber feet
r 25.4-31.1 mm (0.78 mm proud), keyhole in the base: entry Ø 7.7 at r 14.6, slot 4.25 mm wide to r 23.4,
2.06 mm lip, cavity Ø ~10.6 x 6 mm above it. Built to hang on a screw head - here on a printed pin.

Chain: clamp --J1-- arm --J2-- stem --2x M3-- plate --keyhole pin + spring detent-- camera.
J1 and J2 have parallel axes (X): serrated faces (24 teeth = 15 deg steps), M5 bolt + printed knob.
Both joints tilt in the YZ plane: lean the arm over the pot with J1, level the plate with J2.
The camera's own motor does pan/tilt for the fine aim.
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
exec(open(os.path.join(HERE, "logo.py")).read())

VERSION = "1.0"
OUT = os.path.join(HERE, "out")
LOGO_SVG = os.path.join(HERE, "assets", "acta-lab-lockup-hell.svg")
V = App.Vector

# ---------------------------------------------------------------- parameters (mm)
# clamp
GAP = 34.0                 # jaw opening; rim/wall thickness 3-28 mm with the pad
DEPTH_J = 30.0             # leg length below the rim
BAR_T = 7.0
LEG_IN, LEG_OUT = 6.0, 10.0
CW = 22.0                  # clamp width along the wall
SPINDLE_Z = -17.0
M6_D, M6_NUT_AF, M6_NUT_T = 6.5, 10.2, 5.4
# joints
N_TEETH, TOOTH_H = 24, 1.0
R_TOOTH_IN, R_DISC = 5.5, 13.0
DISC_T = 6.0
MESH_GAP = TOOTH_H + 0.1
M5_D, M5_NUT_AF, M5_NUT_T = 5.5, 8.2, 4.4
TOWER_H = 17.0             # bar top -> J1 axis
ARM_L = 80.0               # J1 -> J2
ARM_W = 20.0
# plate / camera
PLATE_R, PLATE_T = 42.0, 4.5
FLANGE_T = 6.0
RIM_RI, RIM_W, RIM_H, RIM_ARC = 37.0, 2.5, 3.5, 85.0   # rim arc +-85 deg around the camera front
CAM_R = 40.2
FOOT_H = 0.78
LIP_T = 2.06
KEY_ENTRY_R, KEY_LOCK_R = 14.6, 21.3                    # keyhole entry / locked pin position (camera r)
PIN_SHANK, PIN_HEAD, PIN_CLEAR = 3.8, 7.2, 0.25
NUB_D, NUB_ENGAGE, NUB_RAMP = 5.0, 2.0, 60.0
TONGUE_W, TONGUE_T, TONGUE_L, TONGUE_SLOT = 6.0, 2.2, 30.0, 0.6
M3_PILOT, M3_CLEAR, M3_HEAD = 2.5, 3.4, 6.4
# branding
LOGO_ENGRAVE = True
ARM_LOGO_L, LOGO_DEPTH = 48.0, 0.6

# ---------------------------------------------------------------- derived
X_T = 6.0                          # tower / stem disc x 0..6, teeth on their +X face
X_A0, X_A1 = X_T + MESH_GAP, X_T + MESH_GAP + DISC_T   # arm x 7.1 .. 13.1
Z_J1 = BAR_T + TOWER_H
Z_J2 = Z_J1 + ARM_L
Z_PB = Z_J2 + R_DISC + 1.0 + FLANGE_T
Z_PT = Z_PB + PLATE_T
XC, YC = X_A1 / 2, 0.0             # camera centre straight above J2 (no lever on the joint)
Z_US = Z_PT + FOOT_H               # camera underside
PIN_Y = YC + KEY_LOCK_R
NUB_Y = YC + KEY_ENTRY_R
SCREWS = [(XC - 6.0, YC - 8.0), (XC + 8.0, YC - 8.0), (XC + 8.0, YC + 4.0)]


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, p, d, h):
    return Part.makeCylinder(r, h, p, d)


def hex_prism(af, p, d, h):
    r = af / math.sqrt(3)
    n = V(d).normalize()
    a = n.cross(V(0, 0, 1)) if abs(n.z) < 0.9 else V(1, 0, 0)
    a.normalize()
    b = n.cross(a)
    pts = [p + a * (r * math.cos(math.radians(60 * k))) + b * (r * math.sin(math.radians(60 * k))) for k in range(6)]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(n * h)


def fuse_all(shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s.removeSplitter()


def yz_prism(pts_yz, x0, x1):
    pts = [V(x0, y, z) for y, z in pts_yz]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(x1 - x0, 0, 0))


# ---------------------------------------------------------------- serrated joint faces (axis X)
def teeth(x_base, z_axis, facing=+1, half_pitch=False):
    """24 radial V-teeth on the plane x = x_base, rising towards +X (facing=+1) or -X (facing=-1)."""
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
    return fuse_all(sol)


def joint_disc(x0, x1, z):
    return cyl(R_DISC, V(x0, 0, z), V(1, 0, 0), x1 - x0)


# ---------------------------------------------------------------- clamp
def clamp():
    y_in0, y_in1 = -GAP / 2 - LEG_IN, -GAP / 2
    y_out0, y_out1 = GAP / 2, GAP / 2 + LEG_OUT
    s = fuse_all([
        box(0, CW, y_in0, y_out1, 0, BAR_T),
        box(0, CW, y_in0, y_in1, -DEPTH_J, 0.01),
        box(0, CW, y_out0, y_out1, -DEPTH_J, 0.01),
        yz_prism([(-15, BAR_T - 0.01), (15, BAR_T - 0.01), (8, Z_J1), (-8, Z_J1)], 0, X_T),   # tower web
        joint_disc(0, X_T, Z_J1),
    ])
    s = s.fuse(teeth(X_T, Z_J1, +1))
    for z in (-6.0, -13.0, -20.0, -27.0):      # grip ribs on the inner leg
        s = s.fuse(yz_prism([(y_in1 - 0.01, z - 1.2), (y_in1 + 0.8, z), (y_in1 - 0.01, z + 1.2)], 0, CW))
    s = s.cut(cyl(M5_D / 2, V(-1, 0, Z_J1), V(1, 0, 0), X_T + 3))
    s = s.cut(hex_prism(M5_NUT_AF, V(-1, 0, Z_J1), V(1, 0, 0), M5_NUT_T + 1))
    # spindle M6 through the outer leg; nut slot open to the x = 0 face
    s = s.cut(cyl(M6_D / 2, V(CW / 2, y_out0 - 1, SPINDLE_Z), V(0, 1, 0), LEG_OUT + 2))
    yn = (y_out0 + y_out1) / 2 - M6_NUT_T / 2
    s = s.cut(hex_prism(M6_NUT_AF, V(CW / 2, yn, SPINDLE_Z), V(0, 1, 0), M6_NUT_T))
    s = s.cut(box(-1, CW / 2, yn, yn + M6_NUT_T, SPINDLE_Z - M6_NUT_AF / 2, SPINDLE_Z + M6_NUT_AF / 2))
    return s.removeSplitter()


def pad():
    """Pressure pad on the M6 tip (screw it on: 6.35 bore taps itself into PLA)."""
    s = cyl(9.0, V(0, 0, 0), V(0, 0, 1), 5.0)
    for x in (-4.5, 0, 4.5):
        s = s.cut(box(x - 0.6, x + 0.6, -10, 10, -0.01, 0.6))
    return s.cut(cyl(M6_D / 2 - 0.15, V(0, 0, 1.0), V(0, 0, 1), 4.1)).removeSplitter()


def knob(head_af, bolt_d, r=14.0, h=10.0, pocket=4.0):
    """Six-lobe knob; hex bolt head pressed into the top pocket."""
    s = cyl(r - 4.0, V(0, 0, 0), V(0, 0, 1), h)
    for k in range(6):
        a = math.radians(60 * k)
        s = s.fuse(cyl(4.0, V((r - 4.0) * math.cos(a), (r - 4.0) * math.sin(a), 0), V(0, 0, 1), h))
    s = s.removeSplitter().cut(cyl(bolt_d / 2, V(0, 0, -1), V(0, 0, 1), h + 2))
    return s.cut(hex_prism(head_af, V(0, 0, h - pocket), V(0, 0, 1), pocket + 1)).removeSplitter()


# ---------------------------------------------------------------- arm
def arm():
    s = fuse_all([joint_disc(X_A0, X_A1, Z_J1), box(X_A0, X_A1, -ARM_W / 2, ARM_W / 2, Z_J1, Z_J2),
                  joint_disc(X_A0, X_A1, Z_J2)])
    s = s.fuse(teeth(X_A0, Z_J1, -1, half_pitch=True)).fuse(teeth(X_A0, Z_J2, -1, half_pitch=True))
    for z in (Z_J1, Z_J2):
        s = s.cut(cyl(M5_D / 2, V(X_A0 - 2, 0, z), V(1, 0, 0), DISC_T + 4))
    if LOGO_ENGRAVE:   # outer face x = X_A1, reading bottom -> top
        zc = (Z_J1 + Z_J2) / 2
        for t in place(lockup_tools(LOGO_SVG, ARM_LOGO_L, LOGO_DEPTH), V(X_A1, 0, zc), V(0, 0, 1), V(0, -1, 0)):
            s = s.cut(t)
    return s.removeSplitter()


# ---------------------------------------------------------------- stem (J2 disc + column + flange)
def stem():
    col = box(0, X_T, -10.0, 9.0, Z_J2, Z_PB)
    flange = box(0, XC + 12.0, YC - 13.0, YC + 9.5, Z_PB - FLANGE_T, Z_PB)
    s = fuse_all([joint_disc(0, X_T, Z_J2), col, flange])
    s = s.fuse(teeth(X_T, Z_J2, +1))
    s = s.cut(cyl(M5_D / 2, V(-1, 0, Z_J2), V(1, 0, 0), X_T + 3))
    s = s.cut(hex_prism(M5_NUT_AF, V(-1, 0, Z_J2), V(1, 0, 0), M5_NUT_T + 1))
    for x, y in SCREWS:
        s = s.cut(cyl(M3_PILOT / 2, V(x, y, Z_PB - FLANGE_T + 1.2), V(0, 0, 1), FLANGE_T))
    return s   # removeSplitter() breaks this solid (OCCT) - leave the coplanar faces split


# ---------------------------------------------------------------- camera plate
def plate():
    s = cyl(PLATE_R, V(XC, YC, Z_PB), V(0, 0, 1), PLATE_T)
    # rim around the camera front, open at the back (USB-C plug + pairing switch)
    ring = cyl(RIM_RI + RIM_W, V(XC, YC, Z_PT - 0.01), V(0, 0, 1), RIM_H).cut(
        cyl(RIM_RI, V(XC, YC, Z_PT - 1), V(0, 0, 1), RIM_H + 2))
    ring = ring.common(Part.makeCone(RIM_RI + RIM_W + RIM_H, RIM_RI, RIM_H + RIM_W, V(XC, YC, Z_PT - 0.01)))
    a = math.radians(RIM_ARC)
    wedge = Part.Face(Part.makePolygon([V(XC, YC, 0), V(XC - 80 * math.sin(a), YC - 80 * math.cos(a), 0),
                                        V(XC, YC - 150, 0), V(XC + 80 * math.sin(a), YC - 80 * math.cos(a), 0),
                                        V(XC, YC, 0)])).extrude(V(0, 0, 400))
    s = s.fuse(ring.common(wedge))
    # keyhole pin: shank through the lip, 45 deg cone, short cap
    z_head = Z_US + LIP_T + PIN_CLEAR
    cone_h = (PIN_HEAD - PIN_SHANK) / 2
    pin = cyl(PIN_SHANK / 2, V(XC, PIN_Y, Z_PT - 0.01), V(0, 0, 1), z_head - Z_PT + 0.01)
    pin = pin.fuse(Part.makeCone(PIN_SHANK / 2, PIN_HEAD / 2, cone_h, V(XC, PIN_Y, z_head)))
    s = s.fuse(pin.fuse(cyl(PIN_HEAD / 2, V(XC, PIN_Y, z_head + cone_h - 0.01), V(0, 0, 1), 0.6)))
    # spring detent: tongue along -X from the nub, nub snaps into the keyhole entry when locked
    x_end, x_root = XC + NUB_D / 2 + 1.0, XC + NUB_D / 2 + 1.0 - TONGUE_L
    y0, y1 = NUB_Y - TONGUE_W / 2, NUB_Y + TONGUE_W / 2
    s = s.cut(box(x_root, x_end + TONGUE_SLOT, y0 - TONGUE_SLOT, y1 + TONGUE_SLOT, Z_PB - 1, Z_PT + 1))
    s = s.fuse(box(x_root - 0.5, x_end, y0, y1, Z_PB, Z_PB + TONGUE_T))
    nub_top = Z_US + NUB_ENGAGE
    nub = cyl(NUB_D / 2, V(XC, NUB_Y, Z_PB + TONGUE_T - 0.01), V(0, 0, 1), nub_top - Z_PB - TONGUE_T + 0.01)
    # release ramp on the -Y side (camera pushed back rides the nub down), entry chamfer on +Y
    t = math.tan(math.radians(NUB_RAMP))
    ya, yb = NUB_Y - NUB_D / 2, NUB_Y + NUB_D / 2
    nub = nub.cut(yz_prism([(ya - 3, Z_US - 3 * t), (ya + NUB_ENGAGE / t, nub_top), (ya - 3, nub_top + 3)], XC - 5, XC + 5))
    nub = nub.cut(yz_prism([(yb + 1, nub_top - 1.8), (yb - 1.0, nub_top + 0.01), (yb + 1, nub_top + 2)], XC - 5, XC + 5))
    s = s.fuse(nub)
    for x, y in SCREWS:   # countersunk M3 into the stem flange
        s = s.cut(cyl(M3_CLEAR / 2, V(x, y, Z_PB - 1), V(0, 0, 1), PLATE_T + 2))
        s = s.cut(Part.makeCone(M3_CLEAR / 2, M3_HEAD / 2, (M3_HEAD - M3_CLEAR) / 2,
                                V(x, y, Z_PT - (M3_HEAD - M3_CLEAR) / 2 + 0.001)))
    return s.removeSplitter()


# ---------------------------------------------------------------- kinematics / proxies
def rot_x(shape, a, z_axis):
    s = shape.copy()
    s.rotate(V(0, 0, z_axis), V(1, 0, 0), a)
    return s


def pose(parts, a1, a2):
    """a1: J1 angle (arm vs clamp), a2: J2 angle (stem vs arm); positive tilts towards +Y."""
    arm_s = rot_x(parts["arm"], a1, Z_J1)
    up = {k: rot_x(rot_x(parts[k], a2, Z_J2), a1, Z_J1) for k in ("stem", "plate", "camera")}
    return parts["clamp"], arm_s, up["stem"], up["plate"], up["camera"]


def camera_proxy(slide=0.0):
    """Camera body (no keyhole), slide = offset towards +Y while hooking on."""
    x, y, z = XC, YC + slide, Z_PT
    s = cyl(31.1, V(x, y, z), V(0, 0, 1), FOOT_H + 0.5)
    s = s.fuse(Part.makeCone(31.1, 36.4, 3.5, V(x, y, z + FOOT_H + 0.5)))
    s = s.fuse(Part.makeCone(36.4, CAM_R, 7.0, V(x, y, z + FOOT_H + 4.0)))
    s = s.fuse(cyl(CAM_R, V(x, y, z + FOOT_H + 11.0), V(0, 0, 1), 98.0))
    return s.removeSplitter()


# ---------------------------------------------------------------- export
def export(shape, name, rot=None):
    sh = shape.copy()
    if rot is not None:
        sh.rotate(V(0, 0, 0), rot[0], rot[1])
    bb = sh.BoundBox
    sh.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    mesh = MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(OUT, name + ".stl"))
    print(f"{name:10s} {bb.XLength:6.1f} x {bb.YLength:5.1f} x {bb.ZLength:5.1f} mm  vol {shape.Volume / 1000:5.1f} cm3  valid={shape.isValid()}")


def make_parts():
    return {"clamp": clamp(), "arm": arm(), "stem": stem(), "plate": plate(), "pad": pad(),
            "knob_m5": knob(M5_NUT_AF, M5_D), "knob_m6": knob(M6_NUT_AF, M6_D, r=16.0, h=11.0, pocket=4.5)}


def build():
    os.makedirs(OUT, exist_ok=True)
    p = make_parts()
    export(p["clamp"], "clamp", (V(0, 1, 0), -90))     # x = 0 face on the bed, teeth up
    export(p["arm"], "arm", (V(0, 1, 0), 90))          # logo face on the bed, both tooth faces up
    export(p["stem"], "stem", (V(0, 1, 0), -90))       # x = 0 face on the bed, teeth up
    export(p["plate"], "plate")                        # underside on the bed
    for n in ("pad", "knob_m5", "knob_m6"):
        export(p[n], n)
    doc = App.newDocument("potcam_mount")
    for n in ("clamp", "arm", "stem", "plate"):
        doc.addObject("Part::Feature", n).Shape = p[n]
    cam = doc.addObject("Part::Feature", "camera_proxy")
    cam.Shape = camera_proxy()
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "potcam_mount.FCStd"))
    Part.export([doc.getObject(n) for n in ("clamp", "arm", "stem", "plate")], os.path.join(OUT, "potcam_mount.step"))
    print(f"v{VERSION}  J1 z {Z_J1}  J2 z {Z_J2}  plate top z {Z_PT}  camera centre ({XC:.2f}, {YC:.1f})")


if globals().get("RUN_BUILD", True):
    build()
