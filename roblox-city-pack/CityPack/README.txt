CITY PACK - how to get it into Roblox Studio

FOLDERS
  Buildings  30 buildings. 16 can be walked into (the first 10, plus bank, diner,
             supermarket, fire station, green house and white house).
             Skyscrapers and the others are outside only.
  Lights     streetlight, park lamp, traffic light
  Signs      stop, speed limit, no parking, street name
  Roads      straight, crosswalk, intersection, sidewalk, curb, curb corner
  Props      bench, trash can, hydrant, bollard, cone, barrier, security camera
  CityPack_all.blend   everything in one file, if you want to edit in Blender
  WHERE_TO_PUT_THINGS.png   example town layout

IMPORTING (one .fbx at a time)
  1. In Roblox Studio click "Import 3D" and pick a file.
  2. In the import window turn "Anchored" on if you see it.
  3. Check the size before importing. The corner shop should be about
     32 x 24 studs and its door about 9 studs tall. If it is much bigger
     or smaller, change "Scale Unit" to Stud.
  4. After importing, select the parts named Wall, Floor, Counter and Glass
     and set CollisionFidelity to Box, so you can walk through the doors.
     Parking garage: it has no ramps yet, so you can only use the ground floor.
  5. Make sure every part is Anchored, or it will fall over.
  6. Parts named Glass: set Transparency to about 0.5 to see inside.

TIPS
  - Build one of each, then copy it with Ctrl+D.
  - Set the Move tool's snap to 5 studs so roads line up.
  - Streetlights: add a PointLight or SpotLight inside the "Bulb" part.
  - Colours come from palette.png. If a model imports grey, upload
    palette.png and put it in the part's TextureID.
