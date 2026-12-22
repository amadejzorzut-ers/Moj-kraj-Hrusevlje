ITEM PACK - cars, guns, armour, tools, loot, food and attachments

IMPORTING
  1. "Import 3D" in Roblox Studio, one .fbx at a time. If the size is wrong,
     set Scale Unit to Stud.
  2. Select the imported model in the Explorer, open View > Command Bar,
     paste everything from SetupModel.lua and press Enter.
     It colours the parts. Before using it on guns or items the player holds,
     change ANCHOR = true to false in the first lines.

CARS
  - Parts named Paint_... change colour. Set NEW_PAINT in SetupModel.lua, or
    use CarPaint.lua in your game (instructions are inside the file).
  - Wheels are separate (WheelFL, WheelFR, WheelRL, WheelRR).
  - PlateFront / PlateRear are separate, for the evidence system.
  - These are models only. They do not drive yet.

GUNS
  - Magazine_... is its own part, for reload animations (on the revolver it is
    the cylinder, on the shotgun it is a shell). The shotgun Pump, pistol Slide,
    Bolt and Trigger are separate where the gun has them.
  - Pink cubes (MountMuzzle, MountSight, MountGrip, MountMag) mark where
    attachments go. SetupModel.lua hides them.
  - Every gun and paint part has its own UV layout, ready for skin textures.

NAMES.txt lists which real car or gun each in-game name is based on.
The names are made up on purpose and there are no brand logos.
