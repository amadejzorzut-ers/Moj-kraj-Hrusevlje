"""Gun props. Muzzle points +X. Drawn in centimetres, 5 studs per metre.

Magazine_* is always its own mesh. Mount*_ cubes mark where attachments go.
"""
import math

from common import Model


class Gun(Model):
    def __init__(self, name, insp):
        super().__init__(name, scale=.05)
        self.insp = insp

    def barrel(self, x0, x1, z, r=1.0, color="dark", role="Barrel"):
        self.rod((x0, 0, z), (x1, 0, z), r, color, role, 12)

    def b(self, x0, x1, z0, z1, thick, color, role="Body", y=0.0):
        self.box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, thick, z1 - z0), color, role)

    def trigger(self, x, z):
        """x, z = top of the trigger."""
        self.line([(x - 4, z), (x - 3.4, z - 3.6), (x + 3.4, z - 3.6), (x + 4.6, z)], .45, "dark", "Guard")
        self.poly([(x - .8, z), (x + .2, z), (x - .4, z - 2), (x - 1.2, z - 2.8), (x - 1.5, z - 2.4)], 1, "steel", "Trigger")

    def grip(self, x, z, color="black", h=10, w=4.4, lean=3.5, role="Grip", thick=3):
        self.poly([(x, z), (x + w, z), (x + w - lean, z - h), (x - lean - .6, z - h)], thick, color, role)

    def mag(self, x, z, w, h, color="dark", curve=0.0, thick=2.4):
        pts = [(x + curve * (i / 6) ** 2, z - h * i / 6) for i in range(7)]
        self.poly(pts + [(px + w, pz) for px, pz in reversed(pts)], thick, color, "Magazine")
        bx, bz = pts[-1]
        self.b(bx - .4, bx + w + .4, bz - .8, bz + .2, thick + .5, "gunmetal", "Magazine")

    def rail(self, x0, x1, z, color="dark"):
        self.b(x0, x1, z, z + .5, 2, color, "Rail")
        for i in range(int((x1 - x0) // 2)):
            self.b(x0 + i * 2 + .3, x0 + i * 2 + 1.4, z + .5, z + 1, 2.2, color, "Rail")

    def sights(self, rear, front, z, h=2.2):
        for s in (-.8, .8):
            self.b(rear - 1, rear + 1, z, z + h, .5, "dark", "Sights", s)
        self.b(front - .3, front + .3, z, z + h, .5, "dark", "Sights")

    def scope(self, x0, x1, z, r=1.8, color="black"):
        self.barrel(x0 + 5, x1 - 5, z, r * .75, color, "Scope")
        self.barrel(x1 - 6, x1, z, r * 1.35, color, "Scope")
        self.barrel(x0, x0 + 6, z, r * 1.1, color, "Scope")
        self.barrel(x1, x1 + .2, z, r * 1.05, "glass", "Lens")
        for x in (x0 + 8, x1 - 9):
            self.b(x, x + 1.5, z - r * 1.8, z, 1.6, "dark", "Scope")
        self.b((x0 + x1) / 2 - 1, (x0 + x1) / 2 + 1, z + r * .6, z + r * 1.6, 1.6, "dark", "Scope")

    def red_dot(self, x, z):
        self.b(x, x + 6, z, z + 1.4, 2.4, "black", "Sight")
        for y in (-1.4, 1.4):
            self.b(x + 3.5, x + 5, z + 1.4, z + 4, .4, "black", "Sight", y)
        self.b(x + 3.5, x + 5, z + 4, z + 4.5, 3.2, "black", "Sight")
        self.b(x + 4.2, x + 4.4, z + 1.4, z + 4, 2.4, "red", "Lens")

    def mounts(self, muzzle, sight, grip, mag):
        for name, (x, z) in (("MountMuzzle", muzzle), ("MountSight", sight), ("MountGrip", grip), ("MountMag", mag)):
            self.b(x - .3, x + .3, z - .3, z + .3, .6, "pink", name)


def pistol(name, insp, slide, frame="black", grip="black", length=19, h=3.4, hammer=False, big=False, comp=False):
    g = Gun(name, insp)
    k = 1.25 if big else 1.0
    x0 = -length * .35
    x1 = x0 + length
    g.b(x0, x1, 0, h * k, 2.6 * k, slide, "Slide")
    for i in range(6):
        for y in (-1.32 * k, 1.32 * k):
            g.b(x0 + 1 + i * .8, x0 + 1.35 + i * .8, .6, h * k - .5, .12, "gunmetal", "Slide", y)
    g.b(x0 + length * .45, x0 + length * .7, h * k - .9, h * k + .05, 2.7 * k, "gunmetal", "Slide")
    g.poly([(x0, 0), (x1 - 1, 0), (x1 - 1, -1.8 * k), (x0 + 9, -2.2 * k), (x0, -1.5)], 2.4 * k, frame, "Body")
    g.grip(x0 + .5, -1.4, grip, h=9.5 * k, w=5 * k, lean=2.6, thick=2.8 * k)
    g.poly([(x0 - 1.8, -10.2 * k - 1.4), (x0 + 2.6, -10.2 * k - 1.4), (x0 + 3, -9.4 * k - 1.4), (x0 - 1.4, -9.4 * k - 1.4)], 3.1 * k, "dark", "Magazine")
    g.b(x0 - .6, x0 + 2.8, -10.4 * k, -3, 1.4, "dark", "Magazine")
    g.trigger(x0 + 8.2, -2 * k)
    g.barrel(x1 - .2, x1 + .5, h * k * .55, .7 * k, "steel")
    if hammer:
        g.poly([(x0, h * k - .5), (x0 - 1.8, h * k + .8), (x0 - 1, h * k + 1.4), (x0 + .8, h * k)], .8, "steel", "Hammer")
    if comp:
        g.b(x1 - 4, x1, -1.8 * k, 0, 2.2 * k, frame)
    g.sights(x0 + 1.5, x1 - 1.2, h * k, 1)
    g.mounts((x1 + .8, h * k * .55), (x0 + 6, h * k + .5), (x1 - 5, -2.6), (x0 + 1, -11))
    return g


def revolver():
    g = Gun("Peacemaker", "Colt Single Action Army (1873)")
    g.poly([(-5, 0), (-3, 3.2), (9, 3.2), (9, -1), (1, -2.4), (-3, -2)], 2.2, "gunmetal")
    g.barrel(8.5, 22, 1.8, 1.0, "gunmetal")
    g.barrel(9, 18, .3, .55, "gunmetal")
    g.rod((-.5, 0, .5), (6.5, 0, .5), 2.3, "steel", "Magazine", 14)
    for k in range(6):
        t = 2 * math.pi * k / 6
        g.rod((-.6, 1.4 * math.cos(t), .5 + 1.4 * math.sin(t)), (6.6, 1.4 * math.cos(t), .5 + 1.4 * math.sin(t)), .55, "dark", "Magazine", 8)
    g.poly([(-5, 0), (-2.5, -2), (-5.5, -10), (-10.5, -10.5), (-8, -4)], 2.4, "wood", "Grip")
    g.poly([(-4, 2), (-7, 4.6), (-5.8, 5.2), (-2.8, 3)], .8, "steel", "Hammer")
    g.trigger(1.6, -2.2)
    g.sights(-2.5, 21, 3, 1)
    g.mounts((22.3, 1.8), (2, 4), (12, -1), (3, -2.5))
    return g


def lever_action():
    g = Gun("Frontier73", "Winchester 1873")
    g.poly([(-12, 0), (-10, 4.5), (14, 4.5), (14, -1), (-10, -2)], 3, "brass")
    g.poly([(-12, 3), (-12, -1.6), (-24, -5), (-44, -9), (-44, 1.5), (-24, 1.8)], 3.2, "wood", "Stock")
    g.b(-45, -43.8, -9.2, 1.7, 3.4, "gunmetal", "Stock")
    g.barrel(14, 68, 3.4, 1.0, "gunmetal")
    g.barrel(14, 62, 1.0, .85, "gunmetal", "Tube")
    g.poly([(14, -.2), (38, .2), (38, 2.6), (14, 3)], 3, "wood", "Handguard")
    for x in (38, 60):
        g.b(x, x + 1, 0, 4.6, 2.4, "gunmetal")
    g.trigger(-4, -1.8)
    g.line([(-6, -2), (-14, -5), (-18, -7.5), (-12, -8.6), (-2, -6), (2, -2)], .6, "gunmetal", "Lever")
    g.poly([(-12, 4), (-14.5, 6.8), (-13, 7.2), (-10, 4.6)], .8, "steel", "Hammer")
    for i in range(3):
        g.barrel(1 + i * .2, 5 + i * .2, 1.2 - i * 1.1, .5, "brass", "Magazine")
    g.sights(8, 66, 4.4, 1.2)
    g.mounts((68.3, 3.4), (2, 5), (28, -.5), (3, 0))
    return g


def bolt_rifle(name, insp, barrel_to, scope=False, stock="wood", metal="gunmetal", thumbhole=False, det_mag=False, brake=False):
    g = Gun(name, insp)
    if thumbhole:
        g.poly([(-42, -9), (-42, 4), (-20, 4), (-12, 2), (22, 2), (24, -1), (2, -3), (-8, -3), (-15, -11), (-21, -11), (-18, -3), (-24, -5)], 4, stock, "Stock")
        g.b(-36, -22, -3.5, -1, 4.2, "black", "Stock")
        g.b(-44, -41.8, -9.2, 4.2, 4.4, "black", "Stock")
        g.b(-32, -18, 4, 6, 3, stock, "Stock")
    else:
        g.poly([(-46, -10), (-46, 1), (-20, 2.6), (-8, 1.6), (48, 1.6), (48, -.4), (2, -2.6), (-6, -3.4), (-14, -7), (-18, -5.5), (-22, -4)], 3.4, stock, "Stock")
        g.b(-47, -45.8, -10.2, 1.2, 3.6, metal, "Stock")
    g.poly([(-10, 1.4), (-10, 3.8), (14, 3.8), (16, 1.4)], 2.8, metal)
    g.barrel(14, barrel_to, 3, .95, metal)
    if not thumbhole:
        g.poly([(16, 3), (40, 3.4), (40, 4.4), (16, 4.4)], 2.4, stock, "Handguard")
        for x in (30, 45):
            g.b(x, x + 1.2, -.8, 4.5, 3.6, metal)
    g.rod((-2, 0, 3), (-2, -4.6, 1), .55, "steel", "Bolt", 8)
    g.rod((-2, -4.4, 1.2), (-2, -5.6, .6), 1, "steel", "Bolt", 10)
    g.barrel(-13, -9, 2.8, 1.1, "steel", "Bolt")
    g.trigger(-6, -2.8)
    if det_mag:
        g.mag(2, -2.2, 8, 6, "black", thick=2.8)
    else:
        g.b(1, 11, -3.4, -2.4, 2.4, metal, "Magazine")
        for i in range(5):
            g.barrel(2.5, 9.5, -1.6 + i * .001, .5, "brass", "Magazine")
    if scope:
        g.scope(-12, 22, 7.6, 2)
    else:
        g.sights(20, barrel_to - 2, 4, 1.6)
    if brake:
        g.barrel(barrel_to, barrel_to + 7, 3, 1.5, "black", "Muzzle")
    g.mounts((barrel_to + .3, 3), (2, 4.4), (30, -1.5), (6, -4))
    return g


def m1():
    g = bolt_rifle("Liberty30", "M1 Garand (1936)", 66)
    g.groups.pop(("Bolt", "steel"), None)
    g.b(12, 18, 2, 3.4, 1, "steel", "Bolt", -2.2)
    g.barrel(40, 62, 1.6, .8, "gunmetal", "GasTube")
    g.b(0, 8, 4, 5, 1.8, "brass", "Magazine")
    return g


def thompson():
    g = Gun("Chicago21", "Thompson (1921)")
    g.poly([(-12, -2), (-12, 4), (16, 4), (16, -2)], 3.6, "gunmetal")
    g.barrel(16, 42, 2, 1.0)
    for i in range(10):
        g.barrel(18 + i * 1.5, 18.7 + i * 1.5, 2, 1.7)
    g.barrel(40, 46, 2, 1.4, "dark", "Muzzle")
    g.poly([(-12, 3), (-12, -2), (-34, -9), (-35, -1), (-18, 2)], 3.2, "wood", "Stock")
    g.grip(-9, -2, "wood", h=10)
    g.grip(22, 0, "wood", h=8, w=4, lean=-.5, role="Foregrip")
    g.b(16, 30, -1, .8, 2.6, "wood", "Handguard")
    g.trigger(-1, -2)
    g.rod((7, 0, -10), (7, 0, -10), .1, "dark", "Magazine")
    g.rod((8, -2.2, -8), (8, 2.2, -8), 7, "gunmetal", "Magazine", 20)
    g.rod((8, -2.5, -8), (8, 2.5, -8), 2.5, "dark", "Magazine", 14)
    g.b(5, 11, -3, -2, 2, "dark", "Magazine")
    g.b(-4, 0, 4, 5, 1, "steel", "Bolt")
    g.sights(-10, 44, 3.8, 2)
    g.mounts((46.3, 2), (2, 4.5), (23, -1), (8, -15))
    return g


def smg_stamped(name, insp, barrel_to=38, color="gunmetal", grip="black", mag_x=8, mag_h=20, stock="wire", curve=0.0, jacket=False, drum=False, woodstock=False):
    g = Gun(name, insp)
    g.barrel(-14, 20, 2.4, 2.2, color, "Body")
    g.b(-14, 18, -1.6, 2.4, 3.2, color)
    if jacket:
        g.barrel(20, barrel_to - 3, 2.4, 1.9, color, "Jacket")
        for i in range(6):
            for y in (-1.9, 1.9):
                g.b(22 + i * 2.6, 23.4 + i * 2.6, 1.9, 2.9, .2, "black", "Jacket", y)
    g.barrel(18, barrel_to, 2.4, .9, "dark")
    g.grip(-10, -1.4, grip, h=10)
    g.trigger(-2, -1.6)
    g.rod((2, -2.2, 3), (2, -4.4, 3), .6, "steel", "Bolt")
    if drum:
        g.rod((mag_x + 3, -2.3, -8), (mag_x + 3, 2.3, -8), 7, "gunmetal", "Magazine", 20)
        g.rod((mag_x + 3, -2.6, -8), (mag_x + 3, 2.6, -8), 2.4, "dark", "Magazine", 14)
    else:
        g.mag(mag_x, -1.5, 4.2, mag_h, "dark", curve)
    if woodstock:
        g.poly([(-12, 1), (-12, -3), (-20, -5), (-38, -10), (-39, -1), (-20, 1)], 3.4, "wood", "Stock")
        g.poly([(-14, -1.2), (16, -1.2), (14, -4), (-12, -4)], 3.6, "wood", "Body")
    else:
        for y in (-1.6, 1.6):
            g.line([(-13, 1), (-34, 1), (-34, -8), (-14, -1)], .55, "dark", "Stock", y)
        g.b(-35, -33, -9, 2, 3.8, "dark", "Stock")
    g.sights(-8, barrel_to - 2, 4.4, 1.8)
    g.mounts((barrel_to + .3, 2.4), (2, 5), (15, -2), (mag_x + 2, -mag_h - 3))
    return g


def mg42():
    g = Gun("Buzzsaw42", "MG 42 (1942)")
    g.b(-18, 20, -2, 5, 4.4, "gunmetal")
    g.poly([(-16, 5), (-14, 6.5), (16, 6.5), (18, 5)], 4, "dark", "FeedCover")
    g.b(20, 62, -.6, 4.4, 3.8, "gunmetal", "Jacket")
    for i in range(12):
        for y in (-1.95, 1.95):
            g.b(22 + i * 3.2, 24 + i * 3.2, .6, 3.2, .2, "black", "Jacket", y)
    g.barrel(62, 68, 2, 1.2, "dark")
    g.barrel(68, 73, 2, 2, "black", "Muzzle")
    g.poly([(-18, 4), (-18, -1), (-28, -2), (-44, -9), (-46, 3), (-28, 2)], 3.4, "darkwood", "Stock")
    g.grip(-10, -2, "black", h=10)
    g.trigger(-2, -2)
    g.b(-2, 16, -12, -2, 8, "olive", "Magazine", 3)
    for i in range(9):
        g.rod((0 + i * 1.6, 3.5, -1.8), (0 + i * 1.6, 3.5, 2 + min(i, 4) * .5), .55, "brass", "Magazine", 8)
    for s in (-1, 1):
        g.rod((56, s * 1.5, -.6), (64, s * 10, -16), .7, "dark", "Bipod", 8)
    g.sights(-8, 58, 6.4, 2.6)
    g.mounts((73.3, 2), (0, 7), (30, -1), (7, -13))
    return g


def stg44():
    g = Gun("Sturm44", "StG 44 (1944)")
    g.poly([(-14, 0), (-14, 5), (20, 5), (20, 0)], 3.2, "gunmetal")
    g.poly([(-12, 0), (14, 0), (12, -2.6), (-10, -2.6)], 3, "gunmetal")
    g.b(20, 36, -.2, 4.2, 3.4, "gunmetal", "Handguard")
    g.barrel(36, 52, 1.6, .9)
    g.barrel(20, 46, 4.6, .9, "gunmetal", "GasTube")
    g.b(43, 45, 1, 8, 1.4, "dark", "Sights")
    g.poly([(-14, 4), (-14, -1), (-26, -5), (-42, -11), (-43, 0), (-24, 3)], 3.2, "wood", "Stock")
    g.grip(-9, -2.4, "wood", h=9.5)
    g.trigger(-1, -2.6)
    g.mag(7, -.5, 6.5, 17, "dark", curve=6)
    g.rod((6, -1.7, 3.5), (6, -3.6, 3.5), .6, "steel", "Bolt")
    g.sights(2, 44, 5, 2.4)
    g.mounts((52.3, 1.6), (0, 5.5), (26, -.5), (15, -19))
    return g


def ak():
    g = Gun("Krasny47", "AK-47 (1947)")
    g.poly([(-14, 0), (-14, 4), (-10, 5.2), (16, 5.2), (18, 4), (18, 0)], 3.2, "gunmetal")
    g.poly([(-12, 0), (12, 0), (10, -2), (-10, -2)], 3, "gunmetal")
    g.poly([(18, -.4), (34, .2), (34, 3), (18, 3)], 3.8, "wood", "Handguard")
    g.poly([(18, 3.6), (32, 3.8), (32, 5.8), (18, 5.6)], 2.8, "wood", "Handguard")
    g.barrel(34, 46, 4.6, .9, "gunmetal", "GasTube")
    g.barrel(18, 62, 2.2, .9)
    g.barrel(60, 64, 2.2, 1.2, "black", "Muzzle")
    g.b(50, 52.5, 2, 7.5, 1.4, "dark", "Sights")
    g.poly([(-14, 4), (-14, 0), (-22, -2.5), (-40, -8), (-41, 2), (-22, 4)], 3.2, "wood", "Stock")
    g.b(-42, -40.6, -8.2, 2.2, 3.4, "gunmetal", "Stock")
    g.grip(-8, -1.8, "darkwood", h=9)
    g.trigger(-1, -2)
    g.mag(5, -.5, 6.5, 19, "brown", curve=9)
    g.rod((2, -1.7, 3.6), (2, -3.8, 3.6), .6, "steel", "Bolt")
    g.sights(20, 51, 5.4, 2)
    g.mounts((64.3, 2.2), (0, 5.8), (27, -.8), (14, -21))
    return g


def pump():
    g = Gun("Breacher870", "Remington 870 (1950)")
    g.poly([(-12, -1.5), (-12, 4), (-8, 4.8), (14, 4.8), (14, -1.5)], 3.2, "gunmetal")
    g.barrel(14, 62, 3.2, 1.2)
    g.barrel(14, 52, .4, 1.1, "gunmetal", "Tube")
    g.rod((22, 0, .4), (38, 0, .4), 2.1, "black", "Pump", 12)
    for i in range(7):
        g.barrel(23 + i * 2.2, 23.8 + i * 2.2, .4, 2.35, "black", "Pump")
    g.b(50, 52, -.8, 4, 2.4, "gunmetal")
    g.poly([(-12, 4), (-12, -1.5), (-17, -6), (-21, -5.5), (-40, -10), (-41, 1), (-20, 2)], 3.4, "black", "Stock")
    g.trigger(-4, -1.5)
    g.barrel(-1, 6, -2.2, 1, "red", "Magazine")
    g.barrel(-2, -1, -2.2, 1.05, "brass", "Magazine")
    g.sights(-6, 60, 4.6, 1)
    g.mounts((62.3, 3.2), (0, 5.2), (30, -2.5), (2, -3.5))
    return g


def uzi():
    g = Gun("Sabra54", "Uzi (1954)")
    g.b(-14, 16, -1, 5, 3.6, "gunmetal")
    g.b(-12, 14, 5, 5.8, 2.4, "gunmetal", "TopCover")
    g.barrel(16, 19, 2, 1.8, "dark")
    g.barrel(19, 27, 2, .8)
    g.grip(-2, -1, "black", h=10, w=5.6, lean=1)
    g.mag(-.8, -9, 3, 12, "dark")
    g.b(16, 17, -2, 2, 2, "dark")
    g.b(8, 16, -3, -1, 3.8, "black", "Handguard")
    g.trigger(7, -1)
    g.b(1, 3, 5.8, 7, 1.4, "steel", "Bolt")
    for y in (-2.1, 2.1):
        g.line([(-14, 2), (-26, 2), (-26, -7), (-14, -1)], .5, "dark", "Stock", y)
    g.sights(-10, 13, 5.8, 2)
    g.mounts((27.3, 2), (-4, 6), (12, -3.5), (.5, -22))
    return g


def ar(name, insp, barrel_to=52, hand="round", stock="tube", mag_h=14, dot=False, hg_to=34, handle=False, color="black", suppress=False, scope=False):
    g = Gun(name, insp)
    g.poly([(-13, 1), (-13, 5), (16, 5), (16, 1)], 3, color, "Upper")
    g.poly([(-12, 1), (14, 1), (12, -2.4), (4, -2.4), (2, -1), (-10, -1.6)], 3, color)
    if hand == "round":
        g.barrel(16, hg_to, 2.6, 2.4, color, "Handguard")
        for i in range(int((hg_to - 17) // 2)):
            g.barrel(17 + i * 2, 17.8 + i * 2, 2.6, 2.6, color, "Handguard")
    else:
        g.b(16, hg_to, .4, 5, 3.6, color, "Handguard")
        for i in range(int((hg_to - 18) // 4)):
            for y in (-1.85, 1.85):
                g.b(18 + i * 4, 20.6 + i * 4, 1.8, 3.2, .15, "gunmetal", "Handguard", y)
    g.barrel(hg_to, barrel_to, 2.6, .85)
    if suppress:
        g.barrel(barrel_to, barrel_to + 17, 2.6, 2, "black", "Muzzle")
    else:
        g.barrel(barrel_to - 1, barrel_to + 3, 2.6, 1.2, "dark", "Muzzle")
    g.barrel(-22, -13, 2.6, 1.3, color, "Stock")
    if stock == "fixed":
        g.poly([(-15, 4), (-15, 1), (-22, 0), (-38, -7), (-39, 4.5)], 3, color, "Stock")
    else:
        g.poly([(-20, 4.4), (-32, 4.4), (-33, -6), (-29, -6), (-23, .6), (-20, .8)], 3, color, "Stock")
    g.grip(-8, -1.4, "black", h=10)
    g.trigger(-.5, -1.8)
    g.mag(5.5, -2, 5.6, mag_h, "dark", curve=2.6)
    g.b(-14, -12, 5, 6, 2.4, "gunmetal", "ChargingHandle")
    g.b(1, 7, 2, 4, .2, "steel", "Bolt", -1.55)
    if handle:
        g.line([(-9, 5), (-7, 9), (8, 9), (10, 5)], .9, color, "CarryHandle")
        g.b(38, 40, 2, 9, 1.2, "dark", "Sights")
    else:
        g.rail(-12, hg_to - 1, 5, color)
        if scope:
            g.scope(-10, 14, 9.5, 2)
        elif dot:
            g.red_dot(-2, 6)
        else:
            g.sights(-9, hg_to - 3, 5.8, 2.6)
    g.mounts((barrel_to + (17.5 if suppress else 3.3), 2.6), (0, 6.2), (hg_to - 7, .2), (9, -mag_h - 3))
    return g


def mp5(name, insp, suppressed=False):
    g = Gun(name, insp)
    g.b(-12, 16, 0, 4, 3.2, "black")
    g.barrel(-12, 20, 4, 1.4, "black", "Body")
    g.poly([(-12, 0), (4, 0), (4, -2), (-10, -2.4)], 3, "black")
    if suppressed:
        g.barrel(16, 30, 1.8, 2.2, "black", "Handguard")
        for i in range(12):
            g.barrel(17 + i, 17.5 + i, 1.8, 2.4, "dark", "Handguard")
        g.barrel(30, 54, 2.2, 2.6, "black", "Muzzle")
        end = 54
    else:
        g.poly([(15, -.6), (30, 0), (30, 3.4), (15, 3.8)], 3.8, "black", "Handguard")
        g.barrel(30, 38, 2, .9)
        end = 38
    g.grip(-9, -1.8, "black", h=10)
    g.trigger(-1.5, -2)
    g.mag(6, -.2, 3.4, 18, "dark", curve=5)
    for y in (-1.8, 1.8):
        g.line([(-12, 3), (-32, 3)], .5, "dark", "Stock", y)
    g.poly([(-32, 5), (-34, 5), (-36, -6), (-33, -6), (-31, 0)], 4.2, "black", "Stock")
    g.rod((22, 0, 5), (22, -2.6, 5.4), .55, "gunmetal", "Bolt")
    g.barrel(17, 20, 6.4, 1.4, "black", "Sights")
    g.sights(-7, 18.5, 5.2, 2)
    g.mounts((end + .3, 2), (0, 5.8), (22, -.8), (12, -20))
    return g


def p90(name, insp, suppressed=False):
    g = Gun(name, insp)
    g.poly([(-22, -8), (-22, 4), (20, 4), (22, 1), (20, -3), (13, -9), (9, -9), (11, -3), (5, -3), (4, -8), (-2, -9), (-4, -3), (-9, -4), (-12, -8)], 4.4, "dark")
    g.b(-23, -21.6, -8.2, 4.2, 4.6, "black", "ButtPad")
    g.b(-17, 14, 4, 6.4, 3, "brown", "Magazine")
    for i in range(14):
        g.barrel(-16 + i * 2.1, -15 + i * 2.1, 5.2, .35, "brass", "Magazine")
    g.b(8, 20, 4, 8, 2.4, "black", "Body")
    g.rail(9, 19, 8, "black")
    g.red_dot(11, 9)
    g.barrel(21, 27, 1, .9)
    if suppressed:
        g.barrel(27, 45, 1, 2.2, "black", "Muzzle")
    g.poly([(3, -3), (4, -3), (3.6, -6), (2.4, -6.5)], 1, "black", "Trigger")
    g.rod((12, -2.4, 3), (12, -3.4, 3), .8, "steel", "Bolt")
    g.mounts(((45.3 if suppressed else 27.3), 1), (14, 9.2), (17, -5), (-2, 7))
    return g


def glock(name, insp, length):
    return pistol(name, insp, "black", "black", "black", length=length)


def vector():
    g = Gun("Vektor9", "KRISS Vector (2009)")
    g.poly([(-12, 0), (-12, 6), (22, 6), (22, 0), (16, -10), (9, -10), (6, -2)], 3.8, "black")
    g.rail(-12, 22, 6, "black")
    g.barrel(22, 29, 3.2, 1.1)
    g.grip(-8, -.5, "dark", h=10)
    g.trigger(-.5, -.5)
    g.mag(-7.4, -4, 3.4, 20, "dark", curve=-3.2)
    g.grip(17, -3, "dark", h=8, w=3.6, lean=0, role="Foregrip")
    g.line([(-12, 5), (-30, 5), (-31, -5), (-24, -5), (-12, 0)], 1, "black", "Stock")
    g.b(-32, -30, -6, 6, 3.4, "black", "Stock")
    g.b(4, 8, 4, 5, .8, "steel", "Bolt", -2.2)
    g.sights(-9, 19, 7, 2)
    g.mounts((29.3, 3.2), (2, 7.2), (19, -9), (-2.8, -26))
    return g


def barrett():
    g = Gun("Longshot50", "Barrett M82 (photo)")
    g.b(-30, 24, -2, 6, 4.6, "dark")
    g.b(24, 48, 1, 6, 4, "dark", "Handguard")
    for i in range(7):
        for y in (-2.1, 2.1):
            g.barrel(27 + i * 3, 28.4 + i * 3, 3.5, .01, "black", "Handguard")
            g.b(26 + i * 3, 27.8 + i * 3, 2.4, 4.6, .2, "black", "Handguard", y)
    g.barrel(48, 92, 3.2, 1.4)
    g.b(92, 100, 1, 5.4, 6, "black", "Muzzle")
    g.rail(-20, 40, 6, "dark")
    g.scope(-12, 26, 11.5, 2.4)
    g.grip(-14, -2, "black", h=11)
    g.trigger(-6, -2)
    g.mag(6, -2, 10, 12, "black", thick=3.4)
    g.poly([(-30, 5), (-30, -2), (-40, -8), (-52, -8), (-52, 5)], 3.8, "dark", "Stock")
    g.b(-54, -52, -9, 5.4, 5, "black", "Stock")
    for s in (-1, 1):
        g.rod((44, s * 1.5, 1), (48, s * 9, -17), .8, "gunmetal", "Bipod", 8)
    g.b(2, 8, 2.5, 4.5, 1, "steel", "Bolt", -2.6)
    g.mounts((100.3, 3.2), (5, 6.8), (32, 0), (11, -15))
    return g


def detail(g):
    """Muzzle bore, pins, safety lever and magazine ribs."""
    def verts(role):
        return [v / g.scale for (r, _c), (vs, _f) in g.groups.items() if r == role for v in vs]

    muzzle = verts("MountMuzzle")
    mx, mz = max(v.x for v in muzzle), sum(v.z for v in muzzle) / len(muzzle)
    g.barrel(mx - .9, mx - .15, mz, .55, "black", "Bore")
    trig = verts("Trigger")
    if trig:
        tx, tz = max(v.x for v in trig), max(v.z for v in trig)
        for y in (-1.75, 1.75):
            for dx, dz in ((-4.5, 1.6), (4.5, 1.2)):
                g.rod((tx + dx, y * .75, tz + dz), (tx + dx, y * 1.02, tz + dz), .42, "steel", "Pins", 10)
        g.rod((tx - 3, -1.5, tz + 1.4), (tx - 3, -2.05, tz + 1.4), .6, "gunmetal", "Safety", 10)
        g.b(tx - 4.6, tx - 3, tz + 1.1, tz + 1.7, .3, "gunmetal", "Safety", -2.05)
    mag = verts("Magazine")
    if mag:
        zs = [v.z for v in mag]
        xs = [v.x for v in mag]
        h = max(zs) - min(zs)
        if h > 9 and max(xs) - min(xs) < 14:
            for k in range(2, 7):
                z = max(zs) - h * k / 8
                near = [v.x for v in mag if abs(v.z - z) < h / 8 + .5]
                if near:
                    mid = (max(near) + min(near)) / 2
                    for y in (-1.3, 1.3):
                        g.b(mid - 1.3, mid + 1.3, z - .18, z + .18, .22, "gunmetal", "Magazine", y)
    return g


GUNS = [
    revolver,
    lever_action,
    lambda: bolt_rifle("Mosin91", "Mosin-Nagant (1891)", 76),
    lambda: pistol("Officer1911", "M1911", "gunmetal", "gunmetal", "wood", length=21, hammer=True),
    thompson,
    lambda: bolt_rifle("Jaeger98", "Kar98k (1935)", 64, stock="darkwood"),
    m1,
    lambda: smg_stamped("Grenadier40", "MP 40 (1940)", barrel_to=38, mag_h=20),
    lambda: smg_stamped("Vyuga41", "PPSh-41 (1941)", barrel_to=44, mag_h=12, jacket=True, drum=True, woodstock=True),
    mg42,
    stg44,
    ak,
    pump,
    uzi,
    lambda: ar("Patriot16", "M16 (1964)", barrel_to=66, stock="fixed", hg_to=44, handle=True, mag_h=13),
    lambda: mp5("Operator5", "MP5 (1966)"),
    lambda: glock("Guard17", "Glock 17 (1982)", 20),
    lambda: pistol("SandEagle", "Desert Eagle (1983)", "silver", "silver", "black", length=23, h=3.8, big=True, comp=True),
    lambda: p90("Bullpup90", "FN P90 (1990)"),
    lambda: ar("Ranger4", "M4A1 (1994)", barrel_to=46, hg_to=34),
    lambda: bolt_rifle("Arctic96", "AWM (1996)", 70, scope=True, stock="olive", thumbhole=True, det_mag=True, brake=True),
    vector,
    lambda: ar("Spear7", "SIG M7 (2022)", barrel_to=48, hand="flat", hg_to=40, color="tan", suppress=True, scope=True, mag_h=12),
    # from the photos
    lambda: mp5("Operator5SD", "MP5SD (photo)", suppressed=True),
    lambda: p90("Bullpup90S", "Suppressed PS90 (photo)", suppressed=True),
    lambda: glock("Guard19", "Glock 19 (photo)", 18.5),
    barrett,
    lambda: ar("Ranger15", "AR-15 with red dot (photo)", barrel_to=54, hand="flat", hg_to=46, dot=True),
]
