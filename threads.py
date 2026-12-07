"""Printable ISO-like threads for FreeCAD (Part workbench).

thread_rod(d, pitch, length, base):  external thread along +Z from base, 45 deg chamfered ends.
thread_tap(d, pitch, length, base, clearance): tool to cut the matching internal thread.
Profile: 45 deg flanks (90 deg included, FDM-friendly), flat crest 1/8 P, depth THREAD_DEPTH * P.
"""
import math

import FreeCAD as App
import Part

V = App.Vector
THREAD_DEPTH = 0.40     # radial depth / pitch; 45 deg flanks need depth <= 0.43 P


def _helix_ridge(r_root, r_crest, pitch, length, z0):
    """Print-friendly profile: 45 deg flanks (90 deg included), so a vertically printed thread has no
    overhang beyond 45 deg; flat crest 1/8 P."""
    h_crest = pitch / 16               # half width of the flat crest
    h_root = h_crest + (r_crest - r_root)   # 45 deg flank
    r_in = r_root - 0.3                # start the profile inside the core for a clean fuse
    h_in = min(h_root + 0.3, 0.49 * pitch)
    pts = [V(r_in, 0, -h_in), V(r_crest, 0, -h_crest), V(r_crest, 0, h_crest), V(r_in, 0, h_in)]
    prof = Part.makePolygon(pts + [pts[0]])
    turns_len = length + 2 * pitch
    helix = Part.makeLongHelix(pitch, turns_len, r_in)   # makeHelix gives invalid booleans here
    ridge = Part.Wire(helix).makePipeShell([prof], True, True)
    ridge.translate(V(0, 0, z0 - pitch))
    return ridge


def _envelope(r, length, z0, chamfer):
    """Cylinder with 45 deg chamfers (cone) at both ends."""
    c = min(chamfer, length / 3)
    env = Part.makeCylinder(r - c, length, V(0, 0, z0))
    env = env.fuse(Part.makeCone(r - c, r, c, V(0, 0, z0)))
    env = env.fuse(Part.makeCylinder(r, length - 2 * c, V(0, 0, z0 + c)))
    env = env.fuse(Part.makeCone(r, r - c, c, V(0, 0, z0 + length - c)))
    return env.removeSplitter()


def thread_rod(d, pitch, length, z0=0.0, chamfer_bottom=True):
    r_crest = d / 2
    r_root = r_crest - THREAD_DEPTH * pitch
    core = Part.makeCylinder(r_root, length, V(0, 0, z0))
    rod = core.fuse(_helix_ridge(r_root, r_crest, pitch, length, z0))
    env = _envelope(r_crest, length, z0, 0.6 * pitch)
    if not chamfer_bottom:
        env = env.fuse(Part.makeCylinder(r_crest, length / 2, V(0, 0, z0)))
    return rod.common(env)


def thread_tap(d, pitch, length, z0=0.0, clearance=0.35):
    """Cutting tool for the internal thread (nut). Oversized by `clearance` on the diameter, with
    countersink lead-ins at both ends so the first turn does not print as a thin feather edge."""
    r_crest = d / 2 + clearance / 2
    r_root = r_crest - THREAD_DEPTH * pitch
    core = Part.makeCylinder(r_root, length + 2, V(0, 0, z0 - 1))
    # ridge phase must match thread_rod (starts at z0 - pitch): shift by whole pitches only
    tap = core.fuse(_helix_ridge(r_root, r_crest, pitch, length + 2 * pitch, z0 - pitch))
    tap = tap.common(Part.makeCylinder(r_crest + 0.01, length + 2, V(0, 0, z0 - 1)))
    lead = 0.6 * pitch
    tap = tap.fuse(Part.makeCone(r_crest + lead, r_root, r_crest + lead - r_root, V(0, 0, z0 - 0.01)))
    tap = tap.fuse(Part.makeCone(r_root, r_crest + lead, r_crest + lead - r_root, V(0, 0, z0 + length - (r_crest + lead - r_root) + 0.01)))
    return tap


def oriented(shape, origin, axis):
    """Move a +Z-built shape so its z axis runs along `axis` through `origin`."""
    s = shape.copy()
    s.Placement = App.Placement(origin, App.Rotation(V(0, 0, 1), axis)).multiply(s.Placement)
    return s
