-- Server script: repaint a car from your game code.
-- Put this ModuleScript in ReplicatedStorage and call:
--   require(game.ReplicatedStorage.CarPaint)(carModel, Color3.fromRGB(255, 200, 0))
return function(car, color)
	for _, part in car:GetDescendants() do
		if part:IsA("BasePart") and string.match(part.Name, "^Paint_") then
			part.Color = color
		end
	end
end
