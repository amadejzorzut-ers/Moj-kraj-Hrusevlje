CITY PACK - how to get it into Roblox Studio

FOLDERS
  Buildings  30 buildings. 16 can be walked into (the first 10, plus bank, diner,
             supermarket, fire station, green house and white house).
             Skyscrapers and the others are outside only.
  Lights     streetlight, park lamp, traffic light
  Signs      stop, speed limit, no parking, street name
  Roads      straight, crosswalk, intersection, sidewalk, curb, curb corner
  Props      bench, trash can, hydrant, bollard, cone, barrier, security camera
  StreetWall 12 pieces that join side by side to close off a street (see below).
  CityPack_all.blend   everything in one file, if you want to edit in Blender
  WHERE_TO_PUT_THINGS.png   example town layout

IMPORTING (one .fbx at a time)
  1. In Roblox Studio click "Import 3D" and pick a file. If the size is wrong,
     set Scale Unit to Stud. The corner shop is about 32 x 24 studs.
  2. Select the imported model, open View > Command Bar, paste everything from
     SetupCity.lua and press Enter. It sets the colours, gives walls real
     Roblox materials (brick, concrete, slate, glass), anchors every part and
     turns collision off on trim so doorways stay clear.
  3. The parking garage has no ramps yet, so only its ground floor is usable.

CLOSING OFF A STREET (StreetWall folder)
  - Every piece is 16 studs deep. Widths are 20 studs, except the "Narrow"
    pieces and Wall10 (10 studs) and the corner (16 x 16).
  - Line two up once, then duplicate and move sideways. No gaps between them.
  - The corner turns the street. Rotate it to turn the other way.
  - Lowest point is 20 studs, well above a normal jump. SetupCity.lua sets up their collision.
  - Close both ends of the street too.

TIPS
  - Build one of each, then copy it with Ctrl+D.
  - Set the Move tool's snap to 5 studs so roads line up.
  - Streetlights: add a PointLight or SpotLight inside the "Bulb" part.
