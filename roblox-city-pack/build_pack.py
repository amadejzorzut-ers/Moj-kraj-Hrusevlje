"""Low-poly city pack for Roblox. 1 Blender unit = 1 stud. Fronts face -Y.

Run:  python build_pack.py [output_folder]     (needs the `bpy` package)
  or  blender -b -P build_pack.py -- [output_folder]
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(args[0] if args else "CityPack")

COLORS = {
    "white": "D6D3CB",
    "cream": "C4B393",
    "brick": "83453A",
    "darkbrick": "5C302A",
    "blue": "46607A",
    "navy": "222C3A",
    "green": "55705A",
    "darkgreen": "2D4235",
    "yellow": "B99A4C",
    "orange": "A9673C",
    "red": "8E342F",
    "grey": "83868A",
    "lightgrey": "B3B4B3",
    "darkgrey": "45474A",
    "black": "1C1D1F",
    "asphalt": "333436",
    "glass": "4A6072",
    "wood": "77573A",
    "darkwood": "453022",
    "sidewalk": "9D9B95",
    "grass": "566E3C",
    "teal": "3D6B6B",
    "purple": "54465F",
    "sand": "A99574",
    "lamp": "F4E6B8",
}
NAMES = list(COLORS)
GRID = 8


def make_material():
    return None


def color_material(color):
    name = "city_" + color
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    h = COLORS[color]
    rgb = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.08 if color == "glass" else 0.8
    b.inputs["Metallic"].default_value = 0.6 if color == "glass" else 0.0
    return mat


class Model:
    """Parts with the same group name are joined into one mesh."""

    def __init__(self, name):
        self.name = name
        self.groups = {}

    def mesh(self, verts, faces, color, group="Details"):
        g = self.groups.setdefault((group, color), ([], []))
        base = len(g[0])
        g[0].extend(Vector(v) for v in verts)
        g[1].extend([base + k for k in f] for f in faces)

    def box(self, x, y, z, sx, sy, sz, color, group="Details", rz=0):
        """x, y = centre; z = bottom."""
        r = Matrix.Rotation(rz, 3, "Z")
        v = [r @ Vector((dx * sx / 2, dy * sy / 2, 0)) + Vector((x, y, z + dz * sz))
             for dz in (0, 1) for dy in (-1, 1) for dx in (-1, 1)]
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        self.mesh(v, f, color, group)

    def rod(self, a, b, radius, color, group="Details", sides=8, radius2=None):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        side = axis.orthogonal().normalized()
        other = axis.cross(side)
        r2 = radius if radius2 is None else radius2
        v = []
        for p, r in ((a, radius), (b, r2)):
            for k in range(sides):
                t = 2 * math.pi * k / sides
                v.append(p + (side * math.cos(t) + other * math.sin(t)) * r)
        f = [(k, (k + 1) % sides, sides + (k + 1) % sides, sides + k) for k in range(sides)]
        f.append(tuple(reversed(range(sides))))
        f.append(tuple(range(sides, 2 * sides)))
        self.mesh(v, f, color, group)

    def text(self, body, x, y, z, height, color, max_width=None):
        """Flat lettering standing upright, facing -Y."""
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = body, height, "CENTER", "CENTER"
        cu.resolution_u = 2
        cu.extrude = 0.1
        ob = bpy.data.objects.new("t", cu)
        bpy.context.collection.objects.link(ob)
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        xs = [v.co.x for v in me.vertices]
        k = min(1.0, max_width / (max(xs) - min(xs))) if max_width else 1.0
        v = [(x + p.co.x * k, y - p.co.z, z + p.co.y * k) for p in me.vertices]
        self.mesh(v, [tuple(p.vertices) for p in me.polygons], color, "Lettering")
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
        bpy.data.meshes.remove(me)

    def build(self, mat=None):
        col = bpy.data.collections.new(self.name)
        bpy.context.scene.collection.children.link(col)
        for (group, color), (verts, faces) in self.groups.items():
            me = bpy.data.meshes.new(f"{self.name}_{group}_{color}")
            me.from_pydata(verts, [], faces)
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(color_material(color))
            ob = bpy.data.objects.new(f"{group.replace('_', '')}_{color}", me)
            lo = Vector(map(min, zip(*verts)))
            hi = Vector(map(max, zip(*verts)))
            mid = (lo + hi) / 2
            me.transform(Matrix.Translation(-mid))
            ob.location = mid
            col.objects.link(ob)
        return col


# ---------------------------------------------------------------- buildings

def window(m, x, y, z, w, h, face, trim):
    """face: 'f' front, 'b' back, 'l' left, 'r' right. x/y is the wall surface."""
    nx, ny = {"f": (0, -1), "b": (0, 1), "l": (-1, 0), "r": (1, 0)}[face]

    def slab(off, depth, width, bottom, height, color, group="Details"):
        sx, sy = (width, depth) if ny else (depth, width)
        m.box(x + nx * off, y + ny * off, bottom, sx, sy, height, color, group)

    slab(0.1, 0.2, w + 0.6, z - 0.3, h + 0.6, trim)
    slab(0.25, 0.2, w, z, h, "glass", "Windows")
    slab(0.4, 0.15, 0.25, z, h, trim)
    slab(0.45, 0.6, w + 1, z - 0.55, 0.35, trim)
    slab(0.4, 0.15, w, z + h * 0.62, 0.22, trim)
    slab(0.3, 0.45, w + 1, z + h + 0.3, 0.5, trim)


def roof_fixtures(m, w, d, z):
    """Vents, pipes and a hatch, kept inside the roof edge."""
    for fx, fy in ((-0.28, 0.22), (-0.12, 0.3), (0.22, -0.2)):
        x, y = fx * w, fy * d
        m.rod((x, y, z), (x, y, z + 1.4), 0.45, "grey", "RoofDetails", sides=8)
        m.rod((x, y, z + 1.4), (x, y, z + 1.7), 0.75, "darkgrey", "RoofDetails", sides=8)
    m.box(-0.22 * w, -0.2 * d, z, 3, 3, 0.5, "grey", "RoofDetails")
    m.box(-0.22 * w, -0.2 * d, z + 0.5, 2.6, 2.6, 0.2, "darkgrey", "RoofDetails")
    m.rod((0.3 * w, 0.3 * d, z), (0.3 * w, 0.3 * d, z + 5), 0.12, "lightgrey", "RoofDetails", sides=5)
    for k in (3.4, 4.4):
        m.box(0.3 * w, 0.3 * d, z + k, 1.8, 0.12, 0.12, "lightgrey", "RoofDetails")


def wall_lamp(m, x, y, z=7):
    """y is the wall surface of a front wall."""
    m.box(x, y - 0.2, z, 0.5, 0.4, 1.4, "black")
    m.box(x, y - 0.6, z + 0.25, 0.7, 0.6, 0.9, "lamp")
    m.box(x, y - 0.6, z + 1.15, 0.9, 0.8, 0.2, "black")


def drainpipe(m, x, y, h):
    m.rod((x, y, 0), (x, y, h), 0.25, "darkgrey", sides=6)
    m.box(x, y, h - 0.6, 0.8, 0.8, 0.8, "darkgrey")
    for k in range(1, int(h // 5) + 1):
        m.box(x, y, k * 5, 0.65, 0.65, 0.2, "black")


def shell(m, w, d, floors, wall, trim, door_w=6, fh=12, roof=True, front_glass=False):
    """Hollow building with a walk-in doorway. Walls are separate boxes."""
    t, h = 1.0, floors * fh
    m.box(0, 0, 0, w, d, 0.4, "darkgrey", "Floor")
    m.box(0, d / 2 - t / 2, 0, w, t, h, wall, "WallBack")
    m.box(-w / 2 + t / 2, 0, 0, t, d - 2 * t, h, wall, "WallLeft")
    m.box(w / 2 - t / 2, 0, 0, t, d - 2 * t, h, wall, "WallRight")
    fy = -d / 2 + t / 2
    door_h = 9
    side = (w - door_w) / 2
    for s, label in ((-1, "Left"), (1, "Right")):
        cx = s * (door_w / 2 + side / 2)
        if front_glass:
            m.box(cx, fy, 0, side, t, 1.5, wall, f"FrontSill{label}")
            m.box(cx, fy, 1.5, side - 1.2, 0.4, door_h - 1.5, "glass", f"Glass{label}")
            for px in (s * door_w / 2 + s * 0.3, s * w / 2 - s * 0.3):
                m.box(px, fy, 1.5, 0.6, t, door_h - 1.5, trim, f"Post{label}{'In' if abs(px) < w / 2 - 1 else 'Out'}")
        else:
            m.box(cx, fy, 0, side, t, door_h, wall, f"WallFront{label}")
    m.box(0, fy, door_h, w, t, h - door_h, wall, "WallFrontTop")
    front, back = -d / 2, d / 2
    for s in (-1, 1):
        m.box(s * (door_w / 2 + 0.25), front - 0.1, 0, 0.5, 0.4, door_h, trim)
    m.box(0, front - 0.1, door_h, door_w + 1, 0.4, 0.5, trim)
    for s in (-1, 1):
        side_w = (w - door_w) / 2
        m.box(s * (door_w / 2 + side_w / 2), front - 0.12, 0, side_w, 0.25, 1.2, "darkgrey")
        m.box(s * (w / 2 + 0.12), 0, 0, 0.25, d, 1.2, "darkgrey")
        for yy in (front, back):
            m.box(s * (w / 2 - 0.3), yy, 1.2, 1, 0.5, h - 1.2, trim)
        wall_lamp(m, s * (door_w / 2 + 1.3), front - 0.2, 6.5)
        drainpipe(m, s * (w / 2 - 1.6), back + 0.35, h)
    m.box(0, back + 0.12, 0, w, 0.25, 1.2, "darkgrey")
    m.box(0, front - 0.25, h - 0.7, w + 0.8, 0.5, 0.45, trim)
    for i in range(int(w // 3)):
        m.box(-w / 2 + 1.5 + i * 3, front - 0.2, h - 1.3, 0.6, 0.4, 0.6, trim)
    m.box(-w / 4, back + 0.6, 2, 3, 1.2, 2.2, "lightgrey")
    for k in range(4):
        m.box(-w / 4, back + 1.25, 2.3 + k * 0.45, 2.4, 0.1, 0.18, "darkgrey")
    n_front = max(2, int(w // 9))
    n_side = max(1, int(d // 11))
    for fl in range(floors):
        z = fl * fh + 3.5
        for i in range(n_front):
            x = -w / 2 + w * (i + 0.5) / n_front
            if fl > 0:
                window(m, x, front, z, 4, 5, "f", trim)
            elif not front_glass and abs(x) > door_w / 2 + 3:
                window(m, x, front, z, 4, 5, "f", trim)
            window(m, x, back, z, 4, 5, "b", trim)
        for i in range(n_side):
            y = -d / 2 + d * (i + 0.5) / n_side
            window(m, -w / 2, y, z, 4, 5, "l", trim)
            window(m, w / 2, y, z, 4, 5, "r", trim)
        if fl:
            m.box(0, front - 0.15, fl * fh - 0.3, w + 0.6, 0.3, 0.6, trim)
    if roof:
        m.box(0, 0, h, w, d, 0.6, "darkgrey", "Roof")
        for x, y, sx, sy in ((0, front + 0.5, w + 0.4, 1.2), (0, back - 0.5, w + 0.4, 1.2),
                             (-w / 2 + 0.5, 0, 1.2, d - 2), (w / 2 - 0.5, 0, 1.2, d - 2)):
            m.box(x, y, h + 0.6, sx, sy, 1.4, trim)
        m.box(w / 4, d / 4, h + 0.6, 4, 3, 2, "lightgrey")
        m.box(w / 4, d / 4, h + 2.6, 3, 2, 0.3, "darkgrey")
        roof_fixtures(m, w, d, h + 0.6)


def sign(m, label, w, d, z, bg, fg="white"):
    front = -d / 2
    m.box(0, front - 0.35, z, w - 4, 0.5, 3, bg)
    m.text(label, 0, front - 0.75, z + 1.5, 2.2, fg, max_width=w - 6)


def awning(m, w, d, color, z=9.6):
    front = -d / 2
    n = int((w - 4) // 2)
    step = (w - 4) / n
    for i in range(n):
        x = -(w - 4) / 2 + step * (i + 0.5)
        c = color if i % 2 == 0 else "white"
        a, b = x - step / 2, x + step / 2
        v = [(a, front, z + 1), (b, front, z + 1), (b, front - 3, z), (a, front - 3, z),
             (a, front, z + 0.7), (b, front, z + 0.7), (b, front - 3, z - 0.3), (a, front - 3, z - 0.3)]
        f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)]
        m.mesh(v, f, c, "Awning")


def counter(m, x, y, width):
    m.box(x, y, 0.4, width, 2, 3.2, "wood", "Counter")
    m.box(x, y, 3.6, width + 0.4, 2.4, 0.3, "darkwood", "CounterTop")
    m.box(x + width / 4, y, 3.9, 1.6, 1.2, 1, "black", "Register")


def shelf(m, x, y, length, items):
    """Shelf unit running along Y, against a side wall."""
    for i, yy in enumerate((y - length / 2, y + length / 2)):
        m.box(x, yy, 0.4, 2, 0.3, 7, "darkgrey", f"Shelf{x:.0f}")
    for level in range(3):
        z = 1.2 + level * 2.2
        m.box(x, y, z, 2, length, 0.25, "lightgrey", f"Shelf{x:.0f}")
        for i in range(int(length // 2)):
            yy = y - length / 2 + 1.2 + i * 2
            m.box(x, yy, z + 0.25, 1.2, 1.3, 1.2 + 0.3 * ((i + level) % 2), items[(i + level) % len(items)])


def corner_shop():
    m = Model("CornerShop")
    w, d = 32, 24
    shell(m, w, d, 1, "cream", "darkgreen", front_glass=True)
    sign(m, "CORNER SHOP", w, d, 10.2, "darkgreen")
    awning(m, w, d, "green", z=8.6)
    counter(m, -8, 3, 9)
    for x in (-13.8, 13.8):
        shelf(m, x, 1, 14, ["red", "yellow", "blue", "orange"])
    m.box(4, d / 2 - 2.2, 0.4, 5, 2.2, 4, "darkgrey", "Safe")
    m.rod((4, d / 2 - 3.3, 2.4), (4, d / 2 - 3.7, 2.4), 0.8, "lightgrey")
    return m


def gun_store():
    m = Model("GunStore")
    w, d = 30, 24
    shell(m, w, d, 1, "darkbrick", "black")
    sign(m, "IRON OAK ARMS", w, d, 10.2, "black", "yellow")
    for x in (-9, 9):  # window bars
        for dx in (-1.4, 0, 1.4):
            m.box(x + dx, -d / 2 - 0.7, 3, 0.25, 0.25, 6, "black")
    counter(m, 0, 4, 16)
    m.box(0, d / 2 - 1.3, 2, 18, 0.4, 7, "darkwood", "DisplayWall")
    for row in range(3):
        for x in (-5, 1, 7):
            z = 3 + row * 2
            m.box(x - 1, d / 2 - 1.7, z, 3.4, 0.4, 0.6, "black")
            m.box(x - 2.2, d / 2 - 1.7, z - 0.6, 0.8, 0.4, 0.8, "wood")
    for x in (-12.6, 12.6):
        shelf(m, x, -1, 10, ["darkgreen", "sand", "darkgrey"])
    return m


def hardware_store():
    m = Model("HardwareStore")
    w, d = 34, 24
    shell(m, w, d, 1, "orange", "darkgrey", front_glass=True)
    sign(m, "FIX-IT HARDWARE", w, d, 10.2, "darkgrey", "yellow")
    counter(m, 8, 3, 8)
    for x in (-14.8, -7, 14.8):
        shelf(m, x, 1, 12, ["grey", "red", "yellow", "black"])
    return m


def dealership():
    m = Model("CarDealership")
    w, d = 56, 40
    shell(m, w, d, 1, "white", "navy", door_w=14, fh=16, front_glass=True)
    sign(m, "APEX MOTORS", w, d, 11, "navy")
    for x in (-18, 0, 18):
        m.rod((x, 4, 0.4), (x, 4, 1), 7, "lightgrey", "CarStands", sides=16)
    counter(m, 18, d / 2 - 5, 8)
    return m


def chop_shop():
    m = Model("ChopShop")
    w, d = 40, 32
    shell(m, w, d, 1, "grey", "darkgrey", door_w=18, fh=14)
    sign(m, "RUSTY'S GARAGE", w, d, 10.3, "darkgrey", "orange")
    for k in range(4):  # rolled-up door
        m.box(0, -d / 2 + 0.2, 8.9 - k * 0.45, 18, 0.3, 0.35, "lightgrey")
    for x in (-5, 5):
        m.box(x, 4, 0.4, 2, 12, 0.6, "yellow", "CarLift")
    for i in range(4):
        m.rod((-16, 10, 0.4 + i * 1.1), (-16, 10, 1.4 + i * 1.1), 1.8, "black", sides=12)
    m.box(13, d / 2 - 2.5, 0.4, 10, 2.5, 3.5, "red", "Workbench")
    return m


def police_station():
    m = Model("PoliceStation")
    w, d = 48, 34
    shell(m, w, d, 2, "lightgrey", "navy", door_w=8)
    sign(m, "POLICE", w, d, 10, "navy")
    counter(m, 0, 0, 14)
    for i, x in enumerate((-19, -11)):  # holding cell bars
        for k in range(8):
            m.rod((x - 3 + k, 6, 0.4), (x - 3 + k, 6, 11), 0.18, "black", f"CellBars{i + 1}", sides=6)
        m.box(x, 6, 11, 8, 0.6, 0.6, "black", f"CellBars{i + 1}")
    m.box(-23, 11, 0.4, 0.4, 10, 11, "darkgrey", "CellSideA")
    m.box(-7, 11, 0.4, 0.4, 10, 11, "darkgrey", "CellSideB")
    m.box(14, 9, 0.4, 8, 3, 3, "wood", "Desk")
    m.box(14, 9.5, 3.4, 3, 0.4, 2, "black")
    for s, c in ((-1, "blue"), (1, "red")):
        m.box(s * 5, -d / 2 - 0.6, 7.5, 1, 1, 1.5, c)
    return m


def warehouse():
    m = Model("Warehouse")
    w, d = 44, 36
    shell(m, w, d, 1, "teal", "darkgrey", door_w=12, fh=16)
    sign(m, "DOCK 7 STORAGE", w, d, 11, "darkgrey")
    for x, y, z, c in ((-16, 12, 0.4, "wood"), (-11, 12, 0.4, "wood"), (-13.5, 12, 4.9, "darkwood"),
                       (15, 10, 0.4, "wood"), (15, 4, 0.4, "darkwood"), (-16, 5, 0.4, "darkwood")):
        m.box(x, y, z, 4.5, 4.5, 4.5, c, "Crates")
    return m


def apartments():
    m = Model("Apartments")
    w, d = 36, 26
    shell(m, w, d, 4, "brick", "cream")
    awning(m, 14, d, "navy", z=9.6)
    for fl in (1, 2, 3):
        for x in (-9, 9):
            z = fl * 12 + 2
            m.box(x, -d / 2 - 1.5, z, 7, 3, 0.4, "darkgrey")
            m.box(x, -d / 2 - 2.9, z + 3, 7, 0.25, 0.3, "black")
            for k in range(8):
                m.box(x - 3.4 + k * 0.97, -d / 2 - 2.9, z + 0.4, 0.2, 0.2, 2.6, "black")
    return m


def house(name, wall, roofc, trim):
    m = Model(name)
    w, d, h = 28, 24, 12
    shell(m, w, d, 1, wall, trim, roof=False)
    o, rise = 2, 8
    x0, x1, y0, y1 = -w / 2 - o, w / 2 + o, -d / 2 - o, d / 2 + o
    v = [(x0, y0, h), (x1, y0, h), (0, y0, h + rise), (x0, y1, h), (x1, y1, h), (0, y1, h + rise)]
    f = [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (2, 1, 4, 5), (0, 3, 4, 1)]
    m.mesh(v, f, roofc, "Roof")
    m.box(w / 4, 4, h + 2, 3, 3, 8, "darkbrick", "Chimney")
    m.box(0, -d / 2 - 1.5, 0, 8, 3, 0.4, "sidewalk", "Step")
    front = -d / 2
    for x in (-w / 3, w / 3):
        for s in (-1, 1):
            m.box(x + s * 3.1, front - 0.3, 3.5, 1.2, 0.3, 5, roofc)
            for k in range(5):
                m.box(x + s * 3.1, front - 0.5, 4 + k * 0.9, 0.9, 0.15, 0.2, trim)
        m.box(x, front - 0.9, 2.1, 4.6, 1.2, 0.8, "darkwood")
        for k in range(5):
            m.box(x - 1.8 + k * 0.9, front - 0.9, 2.9, 0.6, 0.7, 0.6, ("red", "yellow", "purple")[k % 3])
    m.box(0, front - 1.6, 10.2, 9, 3.4, 0.5, roofc, "Porch")
    for s in (-1, 1):
        m.rod((s * 4, front - 3, 0.4), (s * 4, front - 3, 10.2), 0.3, trim, f"Porch{s}", sides=8)
        m.box(s * (w / 2 + o - 0.2), 0, h - 0.3, 0.5, d + 2 * o, 0.4, "darkgrey")
        drainpipe(m, s * (w / 2 + 0.35), d / 2 - 1, h)
    m.rod((0, front - o - 0.2, h + rise), (0, -front + o + 0.2, h + rise), 0.4, "darkgrey", "Roof", sides=6)
    return m


# ---------------------------------------------------------------- towers (outside only)

def block(m, x, y, z, w, d, h, body, band, style="bands", fh=12, group="WallBody"):
    """Solid building block with cheap window strips. style: bands, glass or grid."""
    if style == "glass":
        m.box(x, y, z, w, d, h, "glass", group)
    else:
        m.box(x, y, z, w, d, h, body, group)
    for fl in range(int(h // fh)):
        zz = z + fl * fh
        if style == "bands":
            m.box(x, y, zz + 3.5, w + 0.3, d + 0.3, 5, "glass", "Windows")
        elif style == "glass":
            m.box(x, y, zz, w + 0.5, d + 0.5, 1.2, band, "Frames")
        else:
            nx, nd = int(w // 7), int(d // 7)
            for i in range(nx):
                xx = x - w / 2 + w * (i + 0.5) / nx
                for s in (-1, 1):
                    m.box(xx, y + s * d / 2, zz + 3.5, 3.6, 0.4, 5.5, "glass", "Windows")
                    m.box(xx, y + s * d / 2, zz + 3, 4.4, 0.7, 0.5, band, "Frames")
                    m.box(xx, y + s * d / 2, zz + 9, 4.4, 0.6, 0.5, band, "Frames")
                    m.box(xx, y + s * (d / 2 + 0.25), zz + 3.5, 0.25, 0.1, 5.5, band, "Frames")
            for i in range(nd):
                yy = y - d / 2 + d * (i + 0.5) / nd
                for s in (-1, 1):
                    m.box(x + s * w / 2, yy, zz + 3.5, 0.4, 3.6, 5.5, "glass", "Windows")
                    m.box(x + s * w / 2, yy, zz + 3, 0.7, 4.4, 0.5, band, "Frames")
                    m.box(x + s * w / 2, yy, zz + 9, 0.6, 4.4, 0.5, band, "Frames")
                    m.box(x + s * (w / 2 + 0.25), yy, zz + 3.5, 0.1, 0.25, 5.5, band, "Frames")
    if style in ("glass", "bands"):
        for i in range(int(w // 8) + 1):
            xx = x - w / 2 + w * i / int(w // 8)
            for s in (-1, 1):
                m.box(xx, y + s * (d / 2 + 0.25), z, 0.6, 0.6, h, band, "Frames")
        for i in range(int(d // 8) + 1):
            yy = y - d / 2 + d * i / int(d // 8)
            for s in (-1, 1):
                m.box(x + s * (w / 2 + 0.25), yy, z, 0.6, 0.6, h, band, "Frames")
    m.box(x, y, z + h, w + 1.2, d + 1.2, 1.2, band, "Roof" + group[8:])
    for fl in range(4, int(h // fh), 4):
        m.box(x, y, z + fl * fh - 0.4, w + 1.4, d + 1.4, 0.8, band, "Frames")
    for s in (-1, 1):
        m.box(x, y + s * (d / 2 + 0.3), z + h + 1.2, w + 1.2, 0.6, 1, band, "RoofDetails")
        m.box(x + s * (w / 2 + 0.3), y, z + h + 1.2, 0.6, d, 1, band, "RoofDetails")
    if z == 0:
        for s in (-1, 1):
            m.box(x, y + s * (d / 2 + 0.3), 0, w + 1.2, 0.6, 1.5, "darkgrey", "Frames")
            m.box(x + s * (w / 2 + 0.3), y, 0, 0.6, d, 1.5, "darkgrey", "Frames")


def entrance(m, d, color, width=10):
    front = -d / 2
    m.box(0, front - 0.6, 0, width + 2, 0.6, 11.5, color, "Entrance")
    for s in (-1, 1):
        m.box(s * width / 4, front - 0.95, 0, width / 2 - 0.6, 0.3, 10, "navy", "Entrance")
        m.box(s * 0.9, front - 1.2, 4, 0.3, 0.3, 2.5, "lightgrey", "Entrance")
    m.box(0, front - 2.5, 11.5, width + 6, 5, 0.6, color, "Entrance")
    m.box(0, front - 5, 11.3, width + 6.4, 0.4, 1, "lightgrey", "Entrance")
    for s in (-1, 1):
        wall_lamp(m, s * (width / 2 + 2.5), front - 0.3, 6)
        m.box(s * (width / 2 + 4.5), front - 1.6, 0, 2.4, 2.4, 2, "darkgrey", f"Planter{s}")
        m.rod((s * (width / 2 + 4.5), front - 1.6, 2), (s * (width / 2 + 4.5), front - 1.6, 5), 1.1,
              "darkgreen", f"Planter{s}", radius2=0.2, sides=8)


def glass_tower():
    m = Model("SkyscraperGlass")
    block(m, 0, 0, 0, 40, 40, 192, "glass", "navy", "glass")
    entrance(m, 40, "navy", 14)
    roof_fixtures(m, 40, 40, 193.2)
    m.box(0, 0, 193, 20, 20, 8, "darkgrey", "Crown")
    m.rod((0, 0, 201), (0, 0, 232), 0.8, "lightgrey", "Antenna", radius2=0.2)
    m.box(0, 0, 232, 1, 1, 1, "red", "Antenna")
    return m


def stepped_tower():
    m = Model("SkyscraperStepped")
    block(m, 0, 0, 0, 44, 44, 72, "sand", "cream", "grid")
    block(m, 0, 0, 73, 34, 34, 60, "sand", "cream", "grid", group="WallBody2")
    block(m, 0, 0, 134, 24, 24, 48, "sand", "cream", "grid", group="WallBody3")
    entrance(m, 44, "darkwood", 12)
    m.rod((0, 0, 183), (0, 0, 205), 6, "teal", "Crown", radius2=0.3, sides=4)
    return m


def office_tower():
    m = Model("SkyscraperOffice")
    block(m, 0, 0, 0, 48, 32, 144, "lightgrey", "darkgrey", "bands")
    entrance(m, 32, "darkgrey")
    roof_fixtures(m, 48, 32, 145.2)
    m.box(0, -17, 145.5, 30, 1, 8, "navy", "Signboard")
    m.text("NOVA TECH", 0, -17.7, 149.5, 5, "white", max_width=28)
    m.rod((10, 0, 145), (10, 0, 146), 9, "darkgrey", "Helipad", sides=16)
    m.text("H", 10, 0, 146, 0.1, "white")
    return m


def twin_tower():
    m = Model("SkyscraperTwin")
    for s, name in ((-1, "WallBody"), (1, "WallBody2")):
        block(m, s * 20, 0, 0, 24, 28, 168, "glass", "darkgreen", "glass", group=name)
    m.box(0, 0, 96, 16, 10, 10, "darkgreen", "Bridge")
    m.box(0, 0, 98, 16.2, 10.2, 6, "glass", "Bridge")
    return m


def brick_tower():
    m = Model("TowerFlats")
    block(m, 0, 0, 0, 36, 30, 120, "darkbrick", "cream", "grid")
    entrance(m, 30, "cream", 8)
    roof_fixtures(m, 36, 30, 121.2)
    drainpipe(m, 17, 15.4, 120)
    m.rod((9, 6, 121), (9, 6, 131), 5, "wood", "WaterTank", sides=12)
    m.rod((9, 6, 131), (9, 6, 135), 5.5, "darkwood", "WaterTank", radius2=0.3, sides=12)
    return m


def hotel():
    m = Model("Hotel")
    block(m, 0, 0, 0, 56, 30, 96, "cream", "brick", "grid")
    entrance(m, 30, "brick", 12)
    roof_fixtures(m, 56, 30, 97.2)
    m.box(0, -15.8, 84, 30, 1, 9, "brick", "Signboard")
    m.text("GRAND HOTEL", 0, -16.5, 88.5, 5, "yellow", max_width=28)
    return m


def hospital():
    m = Model("Hospital")
    block(m, 0, 0, 0, 64, 36, 60, "white", "teal", "grid")
    entrance(m, 36, "teal", 14)
    roof_fixtures(m, 64, 36, 61.2)
    m.box(0, -18.6, 49, 36, 0.8, 8, "white", "Signboard")
    m.text("CITY HOSPITAL", 3, -19.2, 53, 4.5, "teal", max_width=28)
    m.box(-15, -19.2, 50.2, 1.6, 0.4, 5.6, "red", "Signboard")
    m.box(-15, -19.2, 52.2, 5.6, 0.4, 1.6, "red", "Signboard")
    return m


def office_small(name, body, band):
    m = Model(name)
    block(m, 0, 0, 0, 34, 28, 48, body, band, "bands")
    entrance(m, 28, band, 8)
    roof_fixtures(m, 34, 28, 49.2)
    m.box(-8, 6, 49, 6, 5, 3, "lightgrey", "RoofUnit")
    return m


def parking_garage():
    m = Model("ParkingGarage")
    w, d = 56, 40
    for fl in range(4):
        z = fl * 11
        m.box(0, 0, z, w, d, 1, "grey", f"Floor{fl}")
        for x in (-w / 2 + 1, -9, 9, w / 2 - 1):
            for y in (-d / 2 + 1, d / 2 - 1):
                m.box(x, y, z + 1, 2, 2, 10, "lightgrey", f"WallPillar{fl}")
        if fl:
            for y in (-d / 2 + 0.3, d / 2 - 0.3):
                m.box(0, y, z + 1, w, 0.6, 3, "yellow", f"WallRail{fl}{'F' if y < 0 else 'B'}")
    for fl in range(4):
        for x in range(-24, 25, 8):
            m.box(x, 0, fl * 11 + 1, 0.3, 14, 0.05, "white")
    for x in (-w / 2 + 1, w / 2 - 1):
        for fl in range(1, 4):
            m.box(x, 0, fl * 11 + 1, 0.6, d - 4, 3, "yellow", f"WallRail{fl}Side{x:.0f}")
    m.box(0, -d / 2 - 0.4, 34, 8, 0.6, 8, "blue", "Signboard")
    m.text("P", 0, -d / 2 - 0.9, 38, 7, "white")
    return m


def townhouses():
    m = Model("Townhouses")
    for i, (body, roof) in enumerate((("red", "darkgrey"), ("teal", "darkbrick"), ("sand", "darkwood"))):
        x = (i - 1) * 16
        h = 24 + (i % 2) * 4
        m.box(x, 0, 0, 16, 22, h, body, f"WallBody{i}")
        m.box(x, 0, h, 17, 23, 1.5, roof, "Roof")
        m.box(x - 3, -11.3, 0, 5, 0.6, 9, "darkwood", "Doors")
        m.box(x - 3, -12.5, 0, 7, 2.4, 0.5, "sidewalk", "Steps")
        window(m, x + 4, -11, 3.5, 4, 5, "f", "white")
        for dx in (-4, 4):
            window(m, x + dx, -11, 15, 4, 5, "f", "white")
            m.box(x + dx, -11.8, 13.6, 4.4, 1, 0.8, "darkwood")
            for k in range(4):
                m.box(x + dx - 1.5 + k, -11.8, 14.4, 0.7, 0.6, 0.5, ("red", "yellow")[k % 2])
        m.box(x - 3, -11.9, 9.4, 7, 1.8, 0.4, roof)
        m.box(x - 1.3, -11.7, 4, 0.4, 0.2, 0.4, "yellow")
        wall_lamp(m, x + 0.6, -11, 5.5)
        m.box(x, -11.2, h - 1, 16, 0.5, 0.6, "white")
        m.box(x - 4, 3, h + 1.5, 2.5, 2.5, 4, "darkbrick", "Chimney")
    return m


def modern_house():
    m = Model("ModernHouse")
    m.box(-6, 0, 0, 24, 22, 12, "white", "WallBody")
    m.box(2, -2, 12, 28, 20, 11, "darkgrey", "WallBody2")
    m.box(13, 2, 0, 12, 16, 11, "wood", "WallGarage")
    for z, x, y, wid in ((2, -10, -11.2, 10), (14, 2, -12.2, 20)):
        m.box(x, y, z, wid, 0.4, 7.5, "glass", "Windows")
        for k in (-1, 0, 1):
            m.box(x + k * wid / 2, y - 0.2, z, 0.3, 0.3, 7.5, "black", "Frames")
    m.box(1, -11.3, 0, 5, 0.6, 9, "darkwood", "Doors")
    m.box(13, -6.2, 0, 9, 0.5, 8, "lightgrey", "Doors")
    m.box(2, -2, 23, 29, 21, 0.8, "white", "Roof")
    for k in range(12):
        m.box(9 + k * 0.62, -11.25, 0, 0.3, 0.3, 11, "darkwood")
    for k in range(4):
        m.box(-12, -11.3, 12.5 + k * 0.8, 10, 0.3, 0.3, "wood")
    for x in (-3, 5):
        wall_lamp(m, x, -11, 5)
    roof_fixtures(m, 26, 18, 23.8)
    return m


def cinema():
    m = Model("Cinema")
    w, d = 48, 36
    m.box(0, 0, 0, w, d, 30, "purple", "WallBody")
    m.box(0, 0, 30, w + 1, d + 1, 1.5, "black", "Roof")
    roof_fixtures(m, w, d, 31.5)
    for x in (-w / 2, -11, 11, w / 2):
        m.box(x, -d / 2 - 0.2, 0, 1.2, 0.6, 30, "lightgrey")
    for s in (-1, 1):
        drainpipe(m, s * (w / 2 - 2), d / 2 + 0.35, 30)
        m.box(0, s * (d / 2 + 0.2), 28.5, w + 0.6, 0.5, 0.8, "lightgrey")
    entrance(m, d, "black", 16)
    m.box(0, -d / 2 - 2, 14, 30, 4, 8, "white", "Signboard")
    m.text("STARLIGHT CINEMA", 0, -d / 2 - 4.3, 18, 3.5, "red", max_width=28)
    for i in range(16):
        m.box(-15 + i * 2, -d / 2 - 4.3, 14.3, 0.7, 0.4, 0.7, "lamp", "Bulb")
    for x in (-18, 18):
        m.box(x, -d / 2 - 0.3, 3, 7, 0.5, 9, "yellow", "Posters")
        m.box(x, -d / 2 - 0.6, 4, 5.5, 0.3, 7, "navy", "Posters")
    return m


def gas_station():
    m = Model("GasStation")
    m.box(0, 0, 0, 60, 44, 0.3, "darkgrey", "Floor")
    m.box(16, 10, 0.3, 24, 18, 12, "white", "WallBody")
    m.box(16, 10, 12.3, 25, 19, 1.5, "red", "Roof")
    m.box(16, 0.8, 0.3, 18, 0.4, 8, "glass", "Windows")
    m.text("MART", 16, 0.4, 10.3, 2.4, "red")
    for x in (-22, -6):
        for y in (-12, 4):
            m.box(x, y, 0.3, 1.4, 1.4, 13, "lightgrey", f"WallPost{x}{y}")
    m.box(-14, -4, 13.3, 26, 24, 2, "red", "Canopy")
    m.text("FUELCO", -14, -16.2, 14.3, 1.6, "white")
    m.box(-14, -16.1, 13.3, 26, 0.3, 0.4, "yellow")
    roof_fixtures(m, 24, 18, 13.8)
    for x in (-19, -9):
        for y in (-10, 2):
            m.rod((x, y, 0.3), (x, y, 2.6), 0.35, "yellow", f"Bollard{x}{y}")
    m.box(27, -2, 0.3, 3, 2, 4, "blue", "IceBox")
    for x in (-19, -9):
        m.box(x, -4, 0.3, 3, 8, 0.6, "lightgrey", "PumpBase")
        m.box(x, -4, 0.9, 2, 1.6, 4.5, "red", "Pumps")
        m.box(x, -4.9, 3.5, 1.4, 0.2, 1.2, "black", "Pumps")
    return m


# ---------------------------------------------------------------- more walk-in buildings

def bank():
    m = Model("Bank")
    w, d = 44, 34
    shell(m, w, d, 1, "cream", "darkgrey", door_w=8, fh=18)
    sign(m, "UNION BANK", w, d, 13, "navy", "yellow")
    for x in (-17, -9, 9, 17):
        m.rod((x, -d / 2 - 2, 0), (x, -d / 2 - 2, 12.5), 1.1, "white", f"WallColumn{x}", sides=10)
    m.box(0, -d / 2 - 1.8, 12.5, 40, 3.6, 0.5, "white", "Portico")
    counter(m, -10, 2, 14)
    # vault room with a doorway, and gold inside
    m.box(2, 12, 0.4, 0.8, 8, 12, "grey", "WallVaultSide")
    m.box(19.6, 8.4, 0.4, 2.8, 0.8, 12, "grey", "WallVaultA")
    m.box(6, 8.4, 0.4, 7.2, 0.8, 12, "grey", "WallVaultB")
    m.box(14, 8.4, 9.4, 8.8, 0.8, 3, "grey", "WallVaultTop")
    m.rod((5, 7.9, 6), (5, 7.5, 6), 2, "darkgrey", "VaultWheel", sides=12)
    for i in range(3):
        for k in range(3 - i):
            m.box(12 + k * 2.4 + i * 1.2, 13, 0.4 + i, 2, 1.2, 1, "yellow", "Gold")
    return m


def diner():
    m = Model("Diner")
    w, d = 36, 24
    shell(m, w, d, 1, "red", "white", front_glass=True)
    sign(m, "SUNNY DINER", w, d, 10.2, "white", "red")
    counter(m, 0, 5, 18)
    for x in (-6, -2, 2, 6):
        m.rod((x, 2.4, 0.4), (x, 2.4, 2.4), 0.3, "lightgrey", "Stools")
        m.rod((x, 2.4, 2.4), (x, 2.4, 3), 0.9, "red", "Stools")
    for x in (-13, 13):
        m.box(x, -4, 0.4, 4, 4, 3, "white", "Table")
        for s in (-1, 1):
            m.box(x, -4 + s * 3.5, 0.4, 4.5, 1.6, 2.2, "red", "Seats")
    return m


def supermarket():
    m = Model("Supermarket")
    w, d = 56, 36
    shell(m, w, d, 1, "white", "green", door_w=10, fh=14, front_glass=True)
    sign(m, "FRESHWAY MARKET", w, d, 10.3, "green")
    for x in (-18, -9, 9, 18):
        shelf(m, x, 4, 18, ["red", "yellow", "green", "blue", "orange"])
    for x in (-8, 8):
        counter(m, x, -10, 5)
    return m


def fire_station():
    m = Model("FireStation")
    w, d = 46, 34
    shell(m, w, d, 1, "brick", "white", door_w=24, fh=18)
    sign(m, "FIRE STATION", w, d, 12, "white", "red")
    m.box(-w / 2 + 5, d / 2 - 5, 18.6, 9, 9, 16, "brick", "Tower")
    m.box(-w / 2 + 5, d / 2 - 5, 34.6, 10, 10, 1, "white", "Tower")
    return m


# ---------------------------------------------------------------- street wall pieces
# Flat sides, 16 studs deep, fronts line up. Widths are 10 or 20 so they join with no gaps.

def facade_front(m, w, h, trim, shop, label, shop_color, x0=0, y0=-8):
    first = 1 if shop else 0
    for fl in range(first, int(h // 12)):
        for x in ((-5, 5) if w == 20 else (0,)):
            window(m, x0 + x, y0, fl * 12 + 3.5, 4, 5, "f", trim)
        if fl:
            m.box(x0, y0 - 0.15, fl * 12 - 0.3, w, 0.3, 0.6, trim, "Details")
    if shop:
        m.box(x0, y0 - 0.15, 0.8, w - 7, 0.3, 7, "glass", "Windows")
        m.box(x0 + w / 2 - 2, y0 - 0.2, 0, 3, 0.4, 8.5, "darkwood", "Doors")
        m.box(x0, y0 - 0.35, 9, w - 1, 0.5, 2.6, shop_color, "Signboard")
        m.text(label, x0, y0 - 0.75, 10.3, 1.9, "white", max_width=w - 3)


def street_piece(name, w, h, body, trim, shop=False, label="", shop_color="navy"):
    m = Model(name)
    m.box(0, 0, 0, w, 16, h, body, "WallBody")
    m.box(0, 0, h, w, 16, 0.4, "darkgrey", "Roof")
    m.box(0, -7.6, h, w, 1.4, 1.6, trim, "Roof")
    facade_front(m, w, h, trim, shop, label, shop_color)
    for s in (-1, 1):
        m.box(s * (w / 2 - 0.35), -8.2, 1.2, 0.7, 0.4, h - 1.2, trim)
    m.box(0, -8.15, 0, w - 3 if not shop else w, 0.3, 0.8, "darkgrey")
    m.box(0, -8.3, h - 0.8, w, 0.6, 0.5, trim)
    for i in range(int(w // 2.5)):
        m.box(-w / 2 + 1.25 + i * 2.5, -8.25, h - 1.4, 0.5, 0.5, 0.6, trim)
    drainpipe(m, w / 2 - 1.1, -8.45, h - 1)
    m.rod((-w / 4, 3, h), (-w / 4, 3, h + 2), 0.5, "grey", "RoofDetails")
    m.box(w / 5, 2, h + 0.4, 3, 3, 1.6, "lightgrey", "RoofDetails")
    m.box(-w / 4, -2, h + 0.4, 2.2, 2.2, 3.5, "darkbrick", "RoofDetails")
    if shop:
        for k in (-1, 0, 1):
            m.box(k * (w - 7) / 4, -8.4, 0.8, 0.25, 0.2, 7, trim)
        m.box(0, -8.4, 7.8, w - 6.4, 0.3, 0.4, trim)
        m.box(w / 2 - 3, -8.5, 4, 0.3, 0.2, 0.8, "yellow")
    else:
        wall_lamp(m, 0, -8, 7)
        m.box(0, -8.2, 0, 4, 0.4, 8.5, "darkwood", "Doors")
        m.box(0, -8.4, 8.5, 5, 0.6, 0.5, trim)
        m.box(1.2, -8.5, 4, 0.3, 0.2, 0.6, "yellow")
    return m


def street_corner():
    m = Model("StreetCorner")
    h = 36
    m.box(0, 0, 0, 16, 16, h, "cream", "WallBody")
    m.box(0, 0, h, 16, 16, 0.4, "darkgrey", "Roof")
    m.box(0, -7.6, h, 16, 1.4, 1.6, "brick", "Roof")
    m.box(7.6, 0.7, h, 1.4, 14.6, 1.6, "brick", "Roof")
    for fl in range(3):
        for k in (-3.5, 3.5):
            window(m, k, -8, fl * 12 + 3.5, 4, 5, "f", "brick")
            window(m, 8, k, fl * 12 + 3.5, 4, 5, "r", "brick")
        if fl:
            m.box(0, -8.15, fl * 12 - 0.3, 16, 0.3, 0.6, "brick")
            m.box(8.15, 0, fl * 12 - 0.3, 0.3, 16, 0.6, "brick")
    for i in range(16):
        m.box(7.8, -7.8, i * 2.25, 1 if i % 2 else 1.4, 1.4 if i % 2 else 1, 2, "brick")
    roof_fixtures(m, 14, 14, h + 0.4)
    return m


def street_wall(name, w, gate):
    """Low filler between buildings. 20 studs tall, far above jump height."""
    m = Model(name)
    m.box(0, -6, 0, w, 2, 20, "darkbrick", "WallBody")
    m.box(0, -6, 20, w, 2.6, 1, "lightgrey", "Cap")
    for side in (-7.1, -4.9):
        for row in range(9):
            for k in range(int(w // 4)):
                x = -w / 2 + 2 + k * 4 + (1 if row % 2 else -1) * 0.6
                if not (gate and abs(x) < 7):
                    m.box(x, side, 1.5 + row * 2, 2.2, 0.2, 0.7, "brick")
    if gate:
        m.box(0, -7.15, 0, 10, 0.3, 14, "darkgrey", "Gate")
        for i in range(9):
            m.box(-4.4 + i * 1.1, -7.45, 0.3, 0.3, 0.3, 13.4, "black", "Gate")
    return m


STREET = [
    lambda: street_piece("StreetBakery", 20, 24, "sand", "darkwood", True, "BAKERY", "darkwood"),
    lambda: street_piece("StreetPizza", 20, 36, "red", "white", True, "PIZZA", "darkgreen"),
    lambda: street_piece("StreetBooks", 20, 28, "teal", "cream", True, "BOOKS", "navy"),
    lambda: street_piece("StreetBrick", 20, 36, "brick", "cream"),
    lambda: street_piece("StreetBlue", 20, 24, "blue", "white"),
    lambda: street_piece("StreetOffice", 20, 48, "lightgrey", "navy"),
    lambda: street_piece("StreetNarrowYellow", 10, 36, "yellow", "white"),
    lambda: street_piece("StreetNarrowGreen", 10, 24, "green", "cream"),
    street_corner,
    lambda: street_wall("StreetGate", 20, True),
    lambda: street_wall("StreetWall20", 20, False),
    lambda: street_wall("StreetWall10", 10, False),
]

# ---------------------------------------------------------------- street props

def streetlight():
    m = Model("Streetlight")
    m.rod((0, 0, 0), (0, 0, 1), 0.9, "darkgrey", sides=10)
    m.rod((0, 0, 1), (0, 0, 18), 0.45, "darkgrey", radius2=0.3)
    m.rod((0, 0, 18), (0, -4, 19), 0.3, "darkgrey")
    m.box(0, -4.6, 18.6, 1.6, 2.4, 0.8, "black")
    m.box(0, -4.6, 18.35, 1.2, 1.9, 0.25, "lamp", "Bulb")
    return m


def lantern():
    m = Model("ParkLamp")
    m.rod((0, 0, 0), (0, 0, 9), 0.35, "black")
    m.box(0, 0, 9, 1.4, 1.4, 0.3, "black")
    m.box(0, 0, 9.3, 1.1, 1.1, 1.4, "lamp", "Bulb")
    m.rod((0, 0, 10.7), (0, 0, 11.5), 1.1, "black", radius2=0.1, sides=4)
    return m


def traffic_light():
    m = Model("TrafficLight")
    m.rod((0, 0, 0), (0, 0, 14), 0.4, "darkgrey")
    m.box(0, 0, 12, 2.2, 1.6, 5.6, "black")
    for i, (c, group) in enumerate((("red", "LightRed"), ("yellow", "LightYellow"), ("green", "LightGreen"))):
        z = 16.4 - i * 1.7
        m.rod((0, -0.75, z), (0, -1.05, z), 0.65, c, group, sides=12)
        m.box(0, -1.2, z + 0.65, 1.6, 0.8, 0.2, "black")
    return m


def flat_sign(name, sides, radius, face, border, lines, text_color, turn=0.0):
    m = Model(name)
    m.rod((0, 0, 0), (0, 0, 7), 0.25, "grey")
    cz = 7 + radius * 0.8
    for r, y0, y1, c in ((radius, -0.25, -0.45, border), (radius * 0.85, -0.45, -0.55, face)):
        a, b = Vector((0, y0, cz)), Vector((0, y1, cz))
        v = [p + Vector((math.cos(t), 0, math.sin(t))) * r for p in (a, b)
             for t in (turn + 2 * math.pi * k / sides for k in range(sides))]
        f = [(k, (k + 1) % sides, sides + (k + 1) % sides, sides + k) for k in range(sides)]
        f += [tuple(range(sides)), tuple(range(sides, 2 * sides))]
        m.mesh(v, f, c, "Plate")
    n = len(lines)
    for i, (body, size) in enumerate(lines):
        m.text(body, 0, -0.65, cz + (n - 1) * size * 0.5 - i * size, size, text_color, max_width=radius * 1.4)
    return m


def no_parking():
    m = flat_sign("NoParkingSign", 16, 2, "blue", "red", [("P", 2.0)], "white")
    m.box(0, -0.85, 7 + 1.6 - 0.2, 3.3, 0.15, 0.4, "red", "Slash")
    return m


def street_name():
    m = Model("StreetNameSign")
    m.rod((0, 0, 0), (0, 0, 10), 0.25, "grey")
    m.box(0, 0, 10, 8, 0.4, 1.8, "darkgreen", "Plate")
    m.text("MAIN ST", 0, -0.3, 10.9, 1.3, "white", max_width=7)
    return m


def curb_straight():
    m = Model("CurbStraight")
    m.box(0, 0, 0, 10, 1, 1, "lightgrey", "Curb")
    return m


def curb_corner():
    m = Model("CurbCorner")
    n, r0, r1 = 8, 7.0, 8.0
    for i in range(n):
        a, b = (math.pi / 2 * i / n, math.pi / 2 * (i + 1) / n)
        v = [(r * math.cos(t), r * math.sin(t), z)
             for z in (0, 1) for t, r in ((a, r0), (a, r1), (b, r1), (b, r0))]
        f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
        m.mesh(v, f, "lightgrey", "Curb")
    return m


def sidewalk():
    m = Model("SidewalkTile")
    m.box(0, 0, 0, 10, 10, 0.9, "darkgrey", "Slab")
    for x in (-2.5, 2.5):
        for y in (-2.5, 2.5):
            m.box(x, y, 0.9, 4.85, 4.85, 0.1, "sidewalk", "Slab")
    return m


def road(name, kind):
    m = Model(name)
    m.box(0, 0, 0, 40, 40, 0.2, "asphalt", "Road")
    paint = lambda x, y, sx, sy, c="white": m.box(x, y, 0.2, sx, sy, 0.03, c, "Markings")
    if kind in ("straight", "crosswalk"):
        for s in (-1, 1):
            paint(0, s * 18.5, 40, 0.6)
        xs = (-15, -5, 5, 15) if kind == "straight" else (-15, 15)
        for x in xs:
            paint(x, 0, 6, 0.7, "yellow")
        if kind == "crosswalk":
            for i in range(9):
                paint(0, -16 + i * 4, 10, 2)
    else:
        for s in (-1, 1):
            for i in range(9):
                paint(s * 17, -16 + i * 4, 5, 2)
                paint(-16 + i * 4, s * 17, 2, 5)
    return m


def bench():
    m = Model("Bench")
    for x in (-3, 3):
        m.box(x, 0, 0, 0.4, 2, 1.6, "black")
        m.box(x, 1, 1.6, 0.4, 0.3, 2.2, "black")
    for i in range(3):
        m.box(0, -0.7 + i * 0.7, 1.6, 7, 0.55, 0.25, "wood")
    for i in range(2):
        m.box(0, 0.8, 2.4 + i * 0.75, 7, 0.25, 0.55, "wood")
    return m


def trash_can():
    m = Model("TrashCan")
    m.rod((0, 0, 0), (0, 0, 3.4), 1.1, "darkgreen", radius2=1.3, sides=10)
    m.rod((0, 0, 3.4), (0, 0, 3.8), 1.45, "black", sides=10)
    m.rod((0, 0, 3.8), (0, 0, 4.2), 1.2, "black", radius2=0.4, sides=10)
    return m


def hydrant():
    m = Model("FireHydrant")
    m.rod((0, 0, 0), (0, 0, 0.3), 0.9, "red", sides=10)
    m.rod((0, 0, 0.3), (0, 0, 2.4), 0.6, "red", sides=10)
    m.rod((0, 0, 2.4), (0, 0, 3), 0.75, "red", radius2=0.2, sides=10)
    m.rod((-1, 0, 1.6), (1, 0, 1.6), 0.3, "yellow")
    m.rod((0, 0, 1.6), (0, -0.95, 1.6), 0.4, "yellow")
    return m


def bollard():
    m = Model("Bollard")
    m.rod((0, 0, 0), (0, 0, 3), 0.45, "black", sides=10)
    m.rod((0, 0, 2.2), (0, 0, 2.6), 0.5, "yellow", sides=10)
    return m


def cone():
    m = Model("TrafficCone")
    m.box(0, 0, 0, 2, 2, 0.25, "black")
    m.rod((0, 0, 0.25), (0, 0, 1.2), 0.8, "orange", radius2=0.58, sides=12)
    m.rod((0, 0, 1.2), (0, 0, 1.8), 0.58, "white", radius2=0.43, sides=12)
    m.rod((0, 0, 1.8), (0, 0, 3), 0.43, "orange", radius2=0.12, sides=12)
    return m


def barrier():
    m = Model("RoadBarrier")
    for x in (-3.5, 3.5):
        m.box(x, 0, 0, 0.5, 2, 0.3, "darkgrey")
        m.box(x, 0, 0.3, 0.4, 0.4, 3.2, "darkgrey")
    for i in range(8):
        m.box(-3.5 + i, 0, 2.2, 1, 0.5, 1.2, "red" if i % 2 else "white")
    return m


def camera():
    m = Model("SecurityCamera")
    m.box(0, 0.6, 0, 1.2, 0.3, 1.2, "lightgrey")
    m.rod((0, 0.5, 0.6), (0, -0.4, 0.6), 0.18, "grey")
    m.box(0, -1.1, 0.25, 0.9, 1.8, 0.8, "white", "Head")
    m.rod((0, -2.0, 0.65), (0, -2.3, 0.65), 0.3, "black", "Head", sides=10)
    m.box(0.3, -2.05, 0.9, 0.12, 0.12, 0.12, "red", "Head")
    return m


BUILDINGS = [
    corner_shop, gun_store, hardware_store, dealership, chop_shop, police_station,
    warehouse, apartments,
    lambda: house("HouseBlue", "blue", "darkgrey", "white"),
    lambda: house("HouseYellow", "yellow", "darkbrick", "white"),
    # second set (keep new ones at the end)
    glass_tower, stepped_tower, office_tower, twin_tower, brick_tower,
    hotel, hospital, parking_garage, cinema, gas_station,
    lambda: office_small("OfficeBlue", "blue", "white"),
    lambda: office_small("OfficeGreen", "green", "cream"),
    townhouses, modern_house,
    lambda: house("HouseGreen", "green", "darkwood", "cream"),
    lambda: house("HouseWhite", "white", "navy", "darkgrey"),
    bank, diner, supermarket, fire_station,
]
LIGHTS = [streetlight, lantern, traffic_light]
SIGNS = [
    lambda: flat_sign("StopSign", 8, 2, "red", "white", [("STOP", 1.3)], "white", math.pi / 8),
    lambda: flat_sign("SpeedLimitSign", 16, 2, "white", "red", [("30", 1.8)], "black"),
    no_parking, street_name,
]
ROADS = [
    lambda: road("RoadStraight", "straight"), lambda: road("RoadCrosswalk", "crosswalk"),
    lambda: road("RoadIntersection", "intersection"), sidewalk, curb_straight, curb_corner,
]
PROPS = [bench, trash_can, hydrant, bollard, cone, barrier, camera]


def export(col, folder):
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    for ob in col.objects:
        name = ob.name.split(".")[0]
        other = bpy.data.objects.get(name)
        if other and other != ob:
            other.name = name + ".old"
        ob.name = name
    bpy.ops.object.select_all(action="DESELECT")
    for ob in col.objects:
        ob.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT, folder, col.name + ".fbx"), use_selection=True,
        object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=True,
        add_leaf_bones=False, bake_anim=False)


LUA = '''-- Select imported buildings or street pieces in the Explorer, paste this into the
-- Command Bar (View > Command Bar) and press Enter. It sets colours, real materials
-- and collisions from each part's name.
local COLORS = {
%s
}
local MATERIALS = {
	brick = "Brick", darkbrick = "Brick", cream = "Concrete", white = "Concrete", grey = "Concrete",
	lightgrey = "Concrete", sidewalk = "Concrete", darkgrey = "Slate", asphalt = "Asphalt",
	wood = "WoodPlanks", darkwood = "Wood", grass = "Grass", black = "Metal", glass = "Glass",
	sand = "Sandstone", lamp = "Neon",
}
for _, model in game:GetService("Selection"):Get() do
	for _, part in model:GetDescendants() do
		if not part:IsA("BasePart") then continue end
		local role, color = string.match(part.Name, "^(.-)_(%%a+)")
		if not role or not COLORS[color] then continue end
		if part:IsA("MeshPart") then part.TextureID = "" end
		part.Color = COLORS[color]
		part.Material = Enum.Material[MATERIALS[color] or "SmoothPlastic"]
		part.Anchored = true
		if color == "glass" then
			part.Material = Enum.Material.Glass
			part.Reflectance = 0.2
			if string.match(role, "^Glass") then part.Transparency = 0.5 end
		end
		if string.match(role, "Details$") or role == "Windows" or role == "Frames" or role == "Lettering" then
			part.CanCollide = false
		elseif part:IsA("MeshPart") then
			pcall(function() part.CollisionFidelity = Enum.CollisionFidelity.Box end)
		end
	end
end
'''


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    mat = make_material()
    rows = [("Buildings", BUILDINGS, 0, 90), ("Lights", LIGHTS, -60, 14),
            ("Signs", SIGNS, -80, 14), ("Roads", ROADS, -120, 46), ("Props", PROPS, -165, 14), ("StreetWall", STREET, -220, 30)]
    for folder, makers, row_y, gap in rows:
        for i, make in enumerate(makers):
            col = make().build(mat)
            export(col, folder)
            tris = sum(len(p.vertices) - 2 for o in col.objects for p in o.data.polygons)
            biggest = max(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects)
            print(f"{folder}/{col.name}: {len(col.objects)} parts, {tris} tris, biggest {biggest}")
            # lay everything out in rows inside the .blend (after exporting at the origin)
            cols = 5 if folder == "Buildings" else len(makers)
            dx = (i % cols - (cols - 1) / 2) * gap
            dy = row_y + (i // cols) * 90
            for ob in col.objects:
                ob.location += Vector((dx, dy, 0))
    with open(os.path.join(OUT, "SetupCity.lua"), "w") as f:
        f.write(LUA % "\n".join(f"\t{k} = Color3.fromHex('{v}')," for k, v in COLORS.items()))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "CityPack_all.blend"))


if __name__ == "__main__":
    main()
