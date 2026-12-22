-- Select one or more imported models in the Explorer, then paste this into
-- the Command Bar (View > Command Bar) and press Enter.
-- It colours every part from its name, and sets up glass and attachment markers.
local COLORS = {
	white = Color3.fromHex('EDEDEA'),
	black = Color3.fromHex('1B1C1F'),
	dark = Color3.fromHex('2E3034'),
	gunmetal = Color3.fromHex('45484D'),
	steel = Color3.fromHex('7D8188'),
	silver = Color3.fromHex('BFC3C8'),
	chrome = Color3.fromHex('E2E5E8'),
	glass = Color3.fromHex('5B7F9C'),
	lamp = Color3.fromHex('FFF3C4'),
	red = Color3.fromHex('C22A27'),
	darkred = Color3.fromHex('7E1C1C'),
	orange = Color3.fromHex('E5782E'),
	yellow = Color3.fromHex('F2C230'),
	gold = Color3.fromHex('C9A23C'),
	green = Color3.fromHex('3E7D4A'),
	olive = Color3.fromHex('66703F'),
	darkgreen = Color3.fromHex('23452F'),
	blue = Color3.fromHex('2F66A8'),
	navy = Color3.fromHex('1D2C4A'),
	skyblue = Color3.fromHex('69B7E0'),
	teal = Color3.fromHex('2E8C8C'),
	purple = Color3.fromHex('6D4C8F'),
	pink = Color3.fromHex('E58BB0'),
	cream = Color3.fromHex('E8D9B5'),
	tan = Color3.fromHex('B89A6A'),
	wood = Color3.fromHex('8A5530'),
	darkwood = Color3.fromHex('553219'),
	brown = Color3.fromHex('6B4428'),
	bread = Color3.fromHex('D59A4C'),
	meat = Color3.fromHex('6E3A22'),
	rubber = Color3.fromHex('151515'),
	brass = Color3.fromHex('B8913E'),
	beige = Color3.fromHex('D8CBB0'),
}
local ANCHOR = true -- set to false for guns and items the player holds
local NEW_PAINT = nil -- cars: set to e.g. Color3.fromRGB(20, 90, 200) to repaint

for _, model in game:GetService("Selection"):Get() do
	for _, part in model:GetDescendants() do
		if not part:IsA("BasePart") then continue end
		local role, color = string.match(part.Name, "^(%a+)_(%a+)")
		if not role or not COLORS[color] then continue end
		part.Color = COLORS[color]
		if part:IsA("MeshPart") then part.TextureID = "" end
		part.Material = Enum.Material.SmoothPlastic
		part.Anchored = ANCHOR
		if NEW_PAINT and role == "Paint" then part.Color = NEW_PAINT end
		if role == "Windows" or role == "Bag" then part.Transparency = 0.35 end
		if string.match(role, "^Mount%u") and color == "pink" then
			part.Transparency = 1
			part.CanCollide = false
		end
	end
end
