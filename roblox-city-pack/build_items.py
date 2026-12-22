"""Builds cars, guns and items.  Run: python build_items.py [output_folder]"""
import os
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from cars import CARS, build_car
from guns import GUNS, detail
from items import ITEMS

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(args[0] if args else "ItemPack")

LUA = '''-- Select one or more imported models in the Explorer, then paste this into
-- the Command Bar (View > Command Bar) and press Enter.
-- It colours every part from its name, and sets up glass and attachment markers.
local COLORS = {
%s
}
local ANCHOR = true -- set to false for guns and items the player holds
local NEW_PAINT = nil -- cars: set to e.g. Color3.fromRGB(20, 90, 200) to repaint

for _, model in game:GetService("Selection"):Get() do
	for _, part in model:GetDescendants() do
		if not part:IsA("BasePart") then continue end
		local role, color = string.match(part.Name, "^(%%a+)_(%%a+)")
		if not role or not COLORS[color] then continue end
		part.Color = COLORS[color]
		if part:IsA("MeshPart") then part.TextureID = "" end
		part.Material = Enum.Material.SmoothPlastic
		if role == "Paint" or role == "Roof" then part.Reflectance = 0.12 end
		if role == "Windows" then part.Reflectance = 0.25 end
		if color == "rubber" then part.Material = Enum.Material.Rubber end
		if color == "chrome" or color == "titanium" or color == "steel" then
			part.Material = Enum.Material.Metal
		end
		part.Anchored = ANCHOR
		if NEW_PAINT and role == "Paint" then part.Color = NEW_PAINT end
		if role == "Windows" or role == "Bag" then part.Transparency = 0.35 end
		if string.match(role, "^Mount%%u") and color == "pink" then
			part.Transparency = 1
			part.CanCollide = false
		end
	end
end
'''

PAINT_LUA = '''-- Server script: repaint a car from your game code.
-- Put this ModuleScript in ReplicatedStorage and call:
--   require(game.ReplicatedStorage.CarPaint)(carModel, Color3.fromRGB(255, 200, 0))
return function(car, color)
	for _, part in car:GetDescendants() do
		if part:IsA("BasePart") and string.match(part.Name, "^Paint_") then
			part.Color = color
		end
	end
end
'''


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    listing = ["IN-GAME NAME            INSPIRED BY", ""]
    sets = [("Cars", [lambda c=c: (build_car(c), c["insp"]) for c in CARS], ("Paint",)),
            ("Guns", [lambda f=f: (lambda g: (g, g.insp))(detail(f())) for f in GUNS], "all")]
    sets += [(k, [lambda f=f: (f(), None) for f in v], ()) for k, v in ITEMS.items()]
    for folder, makers, unwrap in sets:
        for maker in makers:
            model, insp = maker()
            if folder != "Cars":
                model.smooth = True
                model.bevel = {"Guns": .011, "Attachments": .012}.get(folder, .022)
            roles = {r for r, _c in model.groups} if unwrap == "all" else unwrap
            col = model.build(roles)
            common.export(col, os.path.join(OUT, folder, model.name + ".fbx"))
            tris = [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects]
            print(f"{folder}/{model.name}: {len(col.objects)} parts, {sum(tris)} tris, biggest {max(tris)}")
            if insp:
                listing.append(f"{model.name:<24}{insp}")
            col["kind"] = folder
    lines = []
    for name, h in common.COLORS.items():
        lines.append(f"\t{name} = Color3.fromHex('{h}'),")
    with open(os.path.join(OUT, "SetupModel.lua"), "w") as f:
        f.write(LUA % "\n".join(lines))
    with open(os.path.join(OUT, "CarPaint.lua"), "w") as f:
        f.write(PAINT_LUA)
    with open(os.path.join(OUT, "NAMES.txt"), "w") as f:
        f.write("\n".join(listing) + "\n")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ItemPack_all.blend"), compress=True)


if __name__ == "__main__":
    main()
