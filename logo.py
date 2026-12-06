"""acta.lab lockup as FreeCAD engraving tools (shared helper, geometry 1:1 from the CI master SVG)."""
import re

import FreeCAD as App
import Part

V = App.Vector


def svg_path_wires(d, tx, ty, xf):
    toks = re.findall(r"[MLHVQZmlhvqz]|-?\d*\.?\d+(?:[eE]-?\d+)?", d)
    i, cmd = 0, None
    cur = start = (0.0, 0.0)
    wires, edges = [], []

    def P(p):
        return xf(p[0] + tx, p[1] + ty)

    def seg(a, b):
        if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 > 1e-12:
            edges.append(Part.LineSegment(P(a), P(b)).toShape())

    def close():
        nonlocal edges
        if edges:
            seg(cur, start)
            wires.append(Part.Wire(Part.__sortEdges__(edges)))
        edges = []

    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t
            i += 1
            if cmd in "Zz":
                close()
                cur = start
                continue
        rel, c = cmd.islower(), cmd.upper()
        if c == "M":
            p = (float(toks[i]), float(toks[i + 1])); i += 2
            if rel:
                p = (cur[0] + p[0], cur[1] + p[1])
            close()
            cur = start = p
            cmd = "l" if rel else "L"
        elif c == "L":
            p = (float(toks[i]), float(toks[i + 1])); i += 2
            if rel:
                p = (cur[0] + p[0], cur[1] + p[1])
            seg(cur, p); cur = p
        elif c == "H":
            x = float(toks[i]); i += 1
            p = (cur[0] + x if rel else x, cur[1])
            seg(cur, p); cur = p
        elif c == "V":
            y = float(toks[i]); i += 1
            p = (cur[0], cur[1] + y if rel else y)
            seg(cur, p); cur = p
        elif c == "Q":
            c1 = (float(toks[i]), float(toks[i + 1])); p = (float(toks[i + 2]), float(toks[i + 3])); i += 4
            if rel:
                c1 = (cur[0] + c1[0], cur[1] + c1[1]); p = (cur[0] + p[0], cur[1] + p[1])
            if (cur[0] - p[0]) ** 2 + (cur[1] - p[1]) ** 2 > 1e-12:
                bz = Part.BezierCurve()
                bz.setPoles([P(cur), P(c1), P(p)])
                edges.append(bz.toShape())
            cur = p
    close()
    return wires


def lockup_tools(svg_path, width, depth):
    """Engraving tool solids in a local frame: text reads along +x, letters point +y, readable from +z.
    Solids span z = -depth .. +0.01, centred on the origin."""
    svg = open(svg_path).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    u0, u1, v0, v1 = 24.0, vb[2] - 24.0, 24.0, vb[3] - 24.0
    s = width / (u1 - u0)
    uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
    z0, z1 = -depth, 0.01

    def xf(u, v):
        return V((u - uc) * s, -(v - vc) * s, z0)

    h = z1 - z0
    ic = xf(24 + 46, 24 + 46)
    sq = Part.makeBox(92 * s, 92 * s, h, V(ic.x - 46 * s, ic.y - 46 * s, z0))
    sq = sq.makeFillet(20.2 * s, [e for e in sq.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1e-6])
    a_d = re.search(r'translate\(21\.20,62\.70\)"><path fill="#ffffff" d="([^"]+)"', svg).group(1)
    a_face = Part.makeFace(svg_path_wires(a_d, 24 + 21.2, 24 + 62.7, xf), "Part::FaceMakerBullseye")
    dot = re.search(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', svg)
    dc = xf(24 + float(dot.group(1)), 24 + float(dot.group(2)))
    icon = sq.cut(a_face.translated(V(0, 0, -0.5)).extrude(V(0, 0, h + 1)))
    icon = icon.cut(Part.makeCylinder(float(dot.group(3)) * s, h + 1, V(dc.x, dc.y, z0 - 0.5)))
    m = re.search(r'translate\(140\.10,97\.50\)">(.*?)</g>', svg, re.S).group(1)
    tools = [icon]
    for d in re.findall(r' d="([^"]+)"', m):
        f = Part.makeFace(svg_path_wires(d, 140.1, 97.5, xf), "Part::FaceMakerBullseye")
        tools.append(f.extrude(V(0, 0, h)))
    return tools


def place(shapes, origin, x_dir, y_dir):
    """Map local (x, y, z) to world: x -> x_dir, y -> y_dir, z -> x_dir x y_dir, origin -> origin."""
    z_dir = x_dir.cross(y_dir)
    m = App.Matrix(x_dir.x, y_dir.x, z_dir.x, origin.x,
                   x_dir.y, y_dir.y, z_dir.y, origin.y,
                   x_dir.z, y_dir.z, z_dir.z, origin.z,
                   0, 0, 0, 1)
    out = []
    for s in shapes:
        c = s.copy()
        c.transformShape(m)
        out.append(c)
    return out
