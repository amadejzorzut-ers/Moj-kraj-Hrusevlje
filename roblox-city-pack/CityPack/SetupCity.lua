-- Select imported buildings or street pieces in the Explorer, paste this into the
-- Command Bar (View > Command Bar) and press Enter. It sets colours, real materials
-- and collisions from each part's name.
local COLORS = {
	white = Color3.fromHex('D6D3CB'),
	cream = Color3.fromHex('C4B393'),
	brick = Color3.fromHex('83453A'),
	darkbrick = Color3.fromHex('5C302A'),
	blue = Color3.fromHex('46607A'),
	navy = Color3.fromHex('222C3A'),
	green = Color3.fromHex('55705A'),
	darkgreen = Color3.fromHex('2D4235'),
	yellow = Color3.fromHex('B99A4C'),
	orange = Color3.fromHex('A9673C'),
	red = Color3.fromHex('8E342F'),
	grey = Color3.fromHex('83868A'),
	lightgrey = Color3.fromHex('B3B4B3'),
	darkgrey = Color3.fromHex('45474A'),
	black = Color3.fromHex('1C1D1F'),
	asphalt = Color3.fromHex('333436'),
	glass = Color3.fromHex('4A6072'),
	wood = Color3.fromHex('77573A'),
	darkwood = Color3.fromHex('453022'),
	sidewalk = Color3.fromHex('9D9B95'),
	grass = Color3.fromHex('566E3C'),
	teal = Color3.fromHex('3D6B6B'),
	purple = Color3.fromHex('54465F'),
	sand = Color3.fromHex('A99574'),
	lamp = Color3.fromHex('F4E6B8'),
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
		local role, color = string.match(part.Name, "^(.-)_(%a+)")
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
