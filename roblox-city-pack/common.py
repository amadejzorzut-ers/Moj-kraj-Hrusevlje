"""Shared helpers for the car, gun and item packs.

Every mesh has one colour and is named <Role>_<colour>, so Roblox Studio can
recolour it (see SetupModel.lua). 1 Blender unit = 1 stud.
"""
import math
import os

import bpy
import bmesh
from mathutils import Matrix, Vector

COLORS = {
    "white": "EDEDEA", "black": "1B1C1F", "dark": "2E3034", "gunmetal": "45484D", "steel": "7D8188",
    "silver": "BFC3C8", "chrome": "E2E5E8", "glass": "5B7F9C", "lamp": "FFF3C4", "red": "C22A27",
    "darkred": "7E1C1C", "orange": "E5782E", "yellow": "F2C230", "gold": "C9A23C", "green": "3E7D4A",
    "olive": "66703F", "darkgreen": "23452F", "blue": "2F66A8", "navy": "1D2C4A", "skyblue": "69B7E0",
    "teal": "2E8C8C", "purple": "6D4C8F", "pink": "E58BB0", "cream": "E8D9B5", "tan": "B89A6A",
    "wood": "8A5530", "darkwood": "553219", "brown": "6B4428", "bread": "D59A4C", "meat": "6E3A22",
    "rubber": "151515", "brass": "B8913E", "beige": "D8CBB0",
}


def material(color):
    mat = bpy.data.materials.get(color)
    if mat:
        return mat
    h = COLORS[color]
    rgb = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
    mat = bpy.data.materials.new(color)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.35 if color in ("chrome", "silver", "glass", "gold") else 0.55
    b.inputs["Metallic"].default_value = 0.7 if color in ("chrome", "silver", "gold", "brass") else 0.1
    return mat


class Model:
    def __init__(self, name, scale=1.0):
        self.name, self.scale = name, scale
        self.groups = {}

    def mesh(self, verts, faces, color, role="Body"):
        g = self.groups.setdefault((role, color), ([], []))
        base = len(g[0])
        g[0].extend(Vector(v) * self.scale for v in verts)
        g[1].extend([base + k for k in f] for f in faces)

    def box(self, c, s, color, role="Body", rot=None):
        """c = centre, s = size, rot = optional (axis, degrees) about the centre."""
        c = Vector(c)
        r = Matrix.Rotation(math.radians(rot[1]), 3, rot[0]) if rot else Matrix.Identity(3)
        v = [c + r @ Vector((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2))
             for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        self.mesh(v, f, color, role)

    def rod(self, a, b, r, color, role="Body", sides=10, r2=None):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        u = axis.orthogonal().normalized()
        w = axis.cross(u)
        v = [p + (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides)) * rad
             for p, rad in ((a, r), (b, r if r2 is None else r2)) for k in range(sides)]
        f = [(k, (k + 1) % sides, sides + (k + 1) % sides, sides + k) for k in range(sides)]
        f += [tuple(reversed(range(sides))), tuple(range(sides, 2 * sides))]
        self.mesh(v, f, color, role)

    def loft(self, sections, color, role="Body", caps=True):
        """sections: equal-length closed loops of 3D points."""
        n = len(sections[0])
        v = [p for s in sections for p in s]
        f = []
        for i in range(len(sections) - 1):
            a, b = i * n, (i + 1) * n
            f += [(a + k, a + (k + 1) % n, b + (k + 1) % n, b + k) for k in range(n)]
        if caps:
            f += [tuple(reversed(range(n))), tuple(range(len(v) - n, len(v)))]
        self.mesh(v, f, color, role)

    def poly(self, pts, thick, color, role="Body", y=0.0):
        """Side-view outline [(x, z), ...] extruded sideways."""
        self.loft([[(x, y - thick / 2, z) for x, z in pts], [(x, y + thick / 2, z) for x, z in pts]],
                  color, role)

    def line(self, pts, r, color, role="Body", y=0.0, sides=6):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            self.rod((x0, y, z0), (x1, y, z1), r, color, role, sides)

    def build(self, unwrap=()):
        col = bpy.data.collections.new(self.name)
        bpy.context.scene.collection.children.link(col)
        for (role, color), (verts, faces) in self.groups.items():
            me = bpy.data.meshes.new(f"{self.name}_{role}_{color}")
            me.from_pydata(verts, [], faces)
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(material(color))
            ob = bpy.data.objects.new(f"{role}_{color}", me)
            lo = Vector(map(min, zip(*verts)))
            hi = Vector(map(max, zip(*verts)))
            me.transform(Matrix.Translation(-(lo + hi) / 2))
            ob.location = (lo + hi) / 2
            col.objects.link(ob)
            if role in unwrap:  # non-overlapping UVs, ready for skins and liveries
                bpy.ops.object.select_all(action="DESELECT")
                ob.select_set(True)
                bpy.context.view_layer.objects.active = ob
                bpy.ops.object.mode_set(mode="EDIT")
                bpy.ops.mesh.select_all(action="SELECT")
                bpy.ops.uv.smart_project(island_margin=0.02)
                bpy.ops.object.mode_set(mode="OBJECT")
        return col


def export(col, path):
    """Export one model at the origin. Object names are restored to Role_colour first,
    because Blender adds .001 suffixes when two models share a name."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    wanted = {ob: ob.name.split(".")[0] for ob in col.objects}
    for ob, name in wanted.items():
        other = bpy.data.objects.get(name)
        if other and other is not ob:
            other.name = name + ".old"
        ob.name = name
    bpy.ops.object.select_all(action="DESELECT")
    for ob in col.objects:
        ob.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"MESH"},
        apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        add_leaf_bones=False, bake_anim=False)
