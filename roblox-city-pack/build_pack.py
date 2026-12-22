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
    "white": "F2F0EA", "cream": "E8D9B5", "brick": "A84B3A", "darkbrick": "7A342B",
    "blue": "3D6FA5", "navy": "22344F", "green": "4F8A5B", "darkgreen": "2F5940",
    "yellow": "F2C230", "orange": "E5782E", "red": "C8322D", "grey": "9A9DA1",
    "lightgrey": "C9CBCD", "darkgrey": "55585D", "black": "1F2023", "asphalt": "3A3C40",
    "glass": "7FC4E8", "wood": "9A6B3F", "darkwood": "5E3F27", "sidewalk": "B7B5AF",
    "grass": "5FA04A", "teal": "2E8C8C", "purple": "6D4C8F", "sand": "CDB58A",
    "lamp": "FFF0B0",
}
NAMES = list(COLORS)
GRID = 8


def make_material():
    size, cell = 256, 256 // GRID
    img = bpy.data.images.new("palette", size, size, alpha=True)
    px = [0.0] * (size * size * 4)
    for y in range(size):
        for x in range(size):
            i = (y // cell) * GRID + (x // cell)
            h = COLORS[NAMES[i]] if i < len(NAMES) else "FF00FF"
            o = (y * size + x) * 4
            px[o:o + 4] = [int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, 1.0]
    img.pixels = px
    img.filepath_raw = os.path.join(OUT, "palette.png")
    img.file_format = "PNG"
    img.save()
    mat = bpy.data.materials.new("Palette")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.8
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


class Model:
    """Parts with the same group name are joined into one mesh."""

    def __init__(self, name):
        self.name = name
        self.groups = {}

    def mesh(self, verts, faces, color, group="Details"):
        g = self.groups.setdefault(group, ([], []))
        base = len(g[0])
        g[0].extend(Vector(v) for v in verts)
        i = NAMES.index(color)
        uv = ((i % GRID + 0.5) / GRID, (i // GRID + 0.5) / GRID)
        g[1].extend(([base + k for k in f], uv) for f in faces)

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

    def build(self, mat):
        col = bpy.data.collections.new(self.name)
        bpy.context.scene.collection.children.link(col)
        for group, (verts, faces) in self.groups.items():
            me = bpy.data.meshes.new(f"{self.name}_{group}")
            me.from_pydata(verts, [], [f for f, _ in faces])
            uvs = me.uv_layers.new(name="UVMap")
            for poly, (_, uv) in zip(me.polygons, faces):
                for li in poly.loop_indices:
                    uvs.data[li].uv = uv
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(mat)
            ob = bpy.data.objects.new(f"{self.name}_{group}", me)
            # origin at the centre of each part, so Roblox collision boxes line up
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
    return m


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
    bpy.ops.object.select_all(action="DESELECT")
    for ob in col.objects:
        ob.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT, folder, col.name + ".fbx"), use_selection=True,
        object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=True,
        add_leaf_bones=False, bake_anim=False)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    mat = make_material()
    rows = [("Buildings", BUILDINGS, 0, 70), ("Lights", LIGHTS, -60, 14),
            ("Signs", SIGNS, -80, 14), ("Roads", ROADS, -120, 46), ("Props", PROPS, -165, 14)]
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
            dy = row_y + (i // cols) * 75
            for ob in col.objects:
                ob.location += Vector((dx, dy, 0))
    bpy.data.images["palette"].pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "CityPack_all.blend"))


if __name__ == "__main__":
    main()
