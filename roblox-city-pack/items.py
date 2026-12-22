"""Armour, tools, loot, food, drinks and gun attachments. Sizes in studs."""
import math

from common import Model


def ring(m, c, r, th, color, role="Body", axis="Y", n=16):
    pts = []
    for k in range(n + 1):
        a, b = math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r
        d = {"Y": (a, 0, b), "Z": (a, b, 0), "X": (0, a, b)}[axis]
        pts.append(tuple(c[i] + d[i] for i in range(3)))
    for p, q in zip(pts, pts[1:]):
        m.rod(p, q, th, color, role, 6)


def dome(m, c, rx, ry, rz, color, role="Body", bands=5, n=16):
    secs = []
    for i in range(bands):
        t = math.pi / 2 * i / bands
        secs.append([(c[0] + rx * math.cos(t) * math.cos(2 * math.pi * k / n),
                      c[1] + ry * math.cos(t) * math.sin(2 * math.pi * k / n),
                      c[2] + rz * math.sin(t)) for k in range(n)])
    m.loft(secs, color, role)


# ---- armour and clothing
def vest(name, color, trim, pouches=3, heavy=False, label=False):
    m = Model(name)
    for y, top in ((-.62, 2.0), (.62, 2.3)):
        t = .28 if heavy else .18
        pts = [(-1.0, 0), (1.0, 0), (1.05, 1.3), (.75, 1.5), (.7, top), (.35, top), (.25, top - .35),
               (-.25, top - .35), (-.35, top), (-.7, top), (-.75, 1.5), (-1.05, 1.3)]
        m.loft([[(x, y - t / 2, z) for x, z in pts], [(x, y + t / 2, z) for x, z in pts]], color, "Plate")
    for s in (-1, 1):
        m.box((s * .52, 0, 2.2), (.34, 1.25, .14), trim, "Straps")
        m.box((s * 1.0, 0, .55), (.16, 1.25, .8), trim, "Straps")
    for i in range(pouches):
        x = -.62 + i * 1.24 / max(1, pouches - 1) if pouches > 1 else 0
        m.box((x, -.86, .45), (.45, .24, .62), trim, "Pouches")
        m.box((x, -.99, .72), (.47, .06, .14), "black", "Pouches")
    if heavy:
        for s in (-1, 1):
            m.box((s * 1.02, 0, 1.95), (.55, 1.0, .35), color, "Shoulders")
        m.box((0, -.7, -.35), (1.1, .2, .65), color, "Groin")
        m.box((0, -.7, 2.0), (.9, .2, .35), color, "Collar")
    if label:
        m.box((0, -.8, 1.3), (1.2, .05, .34), "white", "Label")
    return m


def helmet(name, color, visor=False):
    m = Model(name)
    dome(m, (0, 0, .5), .85, .95, .8, color)
    ring(m, (0, 0, .5), .9, .09, color, "Rim", "Z")
    for s in (-1, 1):
        m.box((s * .82, .1, .3), (.14, .5, .45), "black", "Straps")
    m.box((0, -.88, .9), (.3, .12, .2), "black", "Mount")
    if visor:
        m.box((0, -.98, .42), (1.35, .08, .55), "glass", "Visor")
    return m


def balaclava():
    m = Model("Balaclava")
    m.loft([[(.72 * math.cos(2 * math.pi * k / 16), .72 * math.sin(2 * math.pi * k / 16), z) for k in range(16)] for z in (0, .9)], "black")
    dome(m, (0, 0, .9), .72, .72, .6, "black")
    m.box((0, -.72, .9), (.9, .08, .28), "beige", "Face")
    for s in (-1, 1):
        m.rod((s * .22, -.76, .9), (s * .22, -.8, .9), .08, "dark", "Eyes")
    return m


def gloves():
    m = Model("Gloves")
    for s in (-1, 1):
        x = s * .6
        m.box((x, 0, .15), (.7, .8, .3), "black")
        m.box((x, .5, .15), (.62, .3, .36), "dark", "Cuff")
        for i in range(4):
            m.rod((x - .26 + i * .175, -.35, .15), (x - .26 + i * .175, -.85 + abs(i - 1.5) * .08, .15), .085, "black")
        m.rod((x - s * .3, 0, .15), (x - s * .62, -.35, .15), .11, "black")
    return m


def backpack(name="Backpack", color="olive"):
    m = Model(name)
    m.box((0, 0, .9), (1.5, .8, 1.8), color)
    dome(m, (0, 0, 1.8), .75, .4, .3, color)
    m.box((0, -.5, .65), (1.15, .25, .95), color, "Pocket")
    m.box((0, -.64, 1.0), (1.0, .05, .07), "black", "Zips")
    for s in (-1, 1):
        for a, b in (((s * .45, .42, 1.8), (s * .5, .75, 1.1)), ((s * .5, .75, 1.1), (s * .55, .42, .2))):
            m.rod(a, b, .1, "black", "Straps")
    return m


def duffel():
    m = Model("LootDuffel")
    m.rod((-1.3, 0, .6), (1.3, 0, .6), .62, "dark", "Body", 14)
    for x in (-.7, .7):
        m.rod((x - .08, 0, .6), (x + .08, 0, .6), .65, "black", "Straps", 14)
        ring(m, (x, 0, 1.15), .35, .07, "black", "Straps", "Y", 10)
    for i in range(4):
        m.box((-.45 + i * .3, -.1 + (i % 2) * .2, 1.22), (.5, .25, .08), "green", "Cash")
    return m


# ---- tools and police gear
def lockpicks():
    m = Model("LockpickSet")
    m.box((0, 0, .05), (2.2, 1.5, .1), "brown", "Case")
    for i in range(6):
        x = -.85 + i * .34
        m.rod((x, -.55, .16), (x, .1, .16), .08, "black", "Handles")
        m.rod((x, .1, .16), (x, .6, .16), .025, "silver", "Picks")
        m.rod((x, .6, .16), (x + (.1 if i % 2 else -.1), .68 - (i % 3) * .04, .16), .025, "silver", "Picks")
    m.box((0, -.35, .22), (2.0, .12, .05), "darkwood", "Band")
    return m


def crowbar():
    m = Model("Crowbar")
    m.rod((0, 0, .1), (0, 0, 3), .1, "darkred", "Body", 8)
    m.rod((0, 0, 3), (.3, 0, 3.35), .1, "darkred", "Body", 8)
    m.rod((.3, 0, 3.35), (.7, 0, 3.25), .1, "darkred", "Body", 8, .04)
    m.rod((0, 0, .1), (-.25, 0, -.25), .1, "steel", "Tip", 8, .03)
    return m


def drill():
    m = Model("ThermalDrill")
    m.rod((-.8, 0, 1.2), (.7, 0, 1.2), .42, "yellow", "Body", 14)
    m.rod((.7, 0, 1.2), (1.05, 0, 1.2), .3, "black", "Chuck", 14)
    m.rod((1.05, 0, 1.2), (1.9, 0, 1.2), .07, "silver", "Bit", 8, .02)
    m.box((-.25, 0, .6), (.4, .4, .9), "black", "Grip", ("Y", 12))
    m.box((-.4, 0, .1), (.85, .6, .35), "dark", "Battery")
    return m


def handcuffs():
    m = Model("Handcuffs")
    for s in (-1, 1):
        ring(m, (s * .62, 0, .5), .42, .08, "silver", "Body", "Y")
        m.box((s * .22, 0, .5), (.24, .2, .3), "steel", "Lock")
    ring(m, (0, 0, .5), .11, .035, "steel", "Chain", "Y", 8)
    return m


def flashlight():
    m = Model("Flashlight")
    m.rod((0, 0, 0), (0, 0, 1.6), .18, "black", "Body", 12)
    m.rod((0, 0, 1.6), (0, 0, 2.1), .18, "black", "Head", 12, .32)
    m.rod((0, 0, 2.1), (0, 0, 2.14), .27, "lamp", "Lens", 12)
    m.box((.18, 0, 1.0), (.06, .14, .2), "red", "Button")
    return m


def radio():
    m = Model("Radio")
    m.box((0, 0, .65), (.65, .35, 1.3), "black")
    m.rod((-.18, 0, 1.3), (-.18, 0, 2.2), .06, "dark", "Antenna")
    m.rod((.15, 0, 1.3), (.15, 0, 1.48), .1, "gunmetal", "Knob")
    m.box((0, -.19, 1.0), (.45, .04, .25), "teal", "Screen")
    for i in range(4):
        m.box((0, -.19, .25 + i * .13), (.45, .04, .05), "gunmetal", "Speaker")
    return m


def phone():
    m = Model("Phone")
    m.box((0, 0, .7), (.7, .1, 1.4), "black")
    m.box((0, -.06, .72), (.62, .02, 1.25), "skyblue", "Screen")
    m.rod((-.18, .05, 1.18), (-.18, .09, 1.18), .1, "dark", "Camera")
    return m


def keycard():
    m = Model("Keycard")
    m.box((0, 0, .5), (1.4, .06, .9), "white")
    m.box((0, -.04, .75), (1.4, .02, .2), "blue", "Stripe")
    m.box((-.4, -.04, .35), (.3, .02, .25), "gold", "Chip")
    return m


def baton():
    m = Model("Baton")
    m.rod((0, 0, 0), (0, 0, .8), .17, "rubber", "Grip", 10)
    m.rod((0, 0, .8), (0, 0, 2.6), .11, "black", "Body", 10)
    m.rod((0, 0, -.12), (0, 0, 0), .22, "dark", "Cap", 10)
    return m


def taser():
    m = Model("Taser")
    m.box((.1, 0, 1.0), (1.3, .4, .55), "yellow")
    m.box((.8, 0, 1.0), (.15, .42, .58), "black", "Front")
    m.box((-.25, 0, .45), (.4, .35, .85), "black", "Grip", ("Y", 14))
    m.box((-.45, 0, -.02), (.55, .42, .14), "dark", "Magazine")
    for z in (.88, 1.12):
        m.rod((.86, 0, z), (.95, 0, z), .05, "silver", "Probes")
    return m


def spikestrip():
    m = Model("SpikeStrip")
    m.box((0, 0, .08), (8, .9, .16), "black")
    for i in range(20):
        for y in (-.22, .22):
            m.rod((-3.8 + i * .4, y, .16), (-3.8 + i * .4, y, .65), .08, "silver", "Spikes", 5, .0)
    return m


def toolbox(name="RepairKit", color="red", cross=False):
    m = Model(name)
    m.box((0, 0, .45), (2.0, .9, .9), color)
    m.box((0, 0, .93), (2.05, .95, .08), "dark", "Lid")
    for x in (-.45, .45):
        m.rod((x, 0, .95), (x, 0, 1.3), .07, "black", "Handle")
    m.rod((-.45, 0, 1.3), (.45, 0, 1.3), .09, "black", "Handle")
    for x in (-.6, .6):
        m.box((x, -.48, .75), (.2, .06, .25), "silver", "Latches")
    if cross:
        m.box((0, -.47, .45), (.55, .04, .18), "white", "Cross")
        m.box((0, -.48, .45), (.18, .04, .55), "white", "Cross")
    return m


def bandage():
    m = Model("Bandage")
    m.rod((0, -.35, .5), (0, .35, .5), .5, "beige", "Body", 16)
    m.rod((0, -.36, .5), (0, .36, .5), .15, "white", "Core", 10)
    m.box((.55, 0, .06), (.8, .68, .06), "beige")
    return m


def jerrycan():
    m = Model("JerryCan")
    m.box((0, 0, .9), (1.3, .6, 1.8), "darkred")
    m.rod((-.4, 0, 1.8), (-.4, 0, 2.15), .16, "black", "Cap")
    for a, b in (((-.05, 0, 1.8), (-.05, 0, 2.05)), ((-.05, 0, 2.05), (.55, 0, 2.05)), ((.55, 0, 2.05), (.55, 0, 1.8))):
        m.rod(a, b, .09, "darkred", "Handle")
    for s in (-1, 1):
        for d in (-1, 1):
            m.box((0, s * (.31 + d * .006), .9), (.09, .04, 1.5), "red", "Ribs", ("Y", d * 38))
    return m


def spraycan(color):
    m = Model(f"SprayPaint_{color}".replace("_", ""))
    m.rod((0, 0, 0), (0, 0, 1.4), .33, "silver", "Body", 14)
    m.rod((0, 0, .3), (0, 0, 1.1), .34, color, "Label", 14)
    m.rod((0, 0, 1.4), (0, 0, 1.55), .3, "silver", "Body", 14, .12)
    m.box((0, -.04, 1.63), (.18, .22, .16), color, "Nozzle")
    return m


# ---- loot
def cash():
    m = Model("CashStack")
    for i in range(3):
        for k in range(3 - i):
            x = (k - (2 - i) / 2) * 1.05
            m.box((x, 0, .13 + i * .27), (1.0, .55, .24), "green", "Notes")
            m.box((x, 0, .13 + i * .27), (.25, .57, .25), "cream", "Bands")
    return m


def goldbar():
    m = Model("GoldBar")
    m.loft([[(-.8, -.4, 0), (.8, -.4, 0), (.8, .4, 0), (-.8, .4, 0)],
            [(-.65, -.28, .42), (.65, -.28, .42), (.65, .28, .42), (-.65, .28, .42)]], "gold")
    return m


def diamond():
    m = Model("Diamond")
    loop = lambda r, z: [(r * math.cos(2 * math.pi * k / 8), r * math.sin(2 * math.pi * k / 8), z) for k in range(8)]
    m.loft([loop(.02, 0), loop(.6, .6), loop(.42, .85)], "skyblue")
    return m


def watch():
    m = Model("LuxuryWatch")
    ring(m, (0, 0, .55), .5, .09, "gold", "Band", "X")
    m.rod((0, 0, 1.05), (0, 0, 1.22), .34, "gold", "Case", 16)
    m.rod((0, 0, 1.22), (0, 0, 1.24), .28, "navy", "Face", 16)
    m.box((0, -.07, 1.25), (.03, .18, .02), "white", "Hands")
    m.box((.06, 0, 1.25), (.14, .03, .02), "white", "Hands")
    return m


def laptop():
    m = Model("Laptop")
    m.box((0, 0, .07), (2.2, 1.5, .14), "gunmetal")
    for i in range(10):
        for k in range(4):
            m.box((-.9 + i * .2, -.15 + k * .2, .16), (.15, .15, .04), "black", "Keys")
    m.box((0, .82, .8), (2.2, .1, 1.45), "gunmetal", "Lid", ("X", -10))
    m.box((0, .75, .8), (2.0, .02, 1.25), "teal", "Screen", ("X", -10))
    return m


def plate():
    m = Model("LicensePlate")
    m.box((0, 0, .3), (2.0, .08, .5), "white")
    m.box((-.85, -.05, .3), (.26, .02, .48), "blue", "Band")
    for i, x in enumerate((-.45, -.15, .2, .5, .78)):
        m.box((x, -.05, .3), (.18, .02, .3), "black", "Letters")
    return m


def evidence_bag():
    m = Model("EvidenceBag")
    m.box((0, 0, .8), (1.2, .2, 1.6), "glass", "Bag")
    m.box((0, -.12, 1.45), (1.2, .04, .25), "red", "Seal")
    m.box((0, -.12, .9), (.8, .03, .45), "white", "Tag")
    return m


# ---- food and drinks
def can(name, body, stripe):
    m = Model(name)
    m.rod((0, 0, 0), (0, 0, .1), .33, "silver", "Ends", 16, .38)
    m.rod((0, 0, .1), (0, 0, 1.35), .38, body, "Body", 16)
    m.rod((0, 0, 1.35), (0, 0, 1.45), .38, "silver", "Ends", 16, .32)
    m.box((0, -.02, 1.46), (.14, .25, .03), "steel", "Tab")
    pts = [(-.12, 1.15), (.2, 1.15), (0, .75), (.18, .75), (-.16, .25), (-.02, .65), (-.2, .65)]
    m.loft([[(x, -.385, z) for x, z in pts], [(x, -.41, z) for x, z in pts]], stripe, "Logo")
    return m


def bottle(name, liquid, cap, label):
    m = Model(name)
    m.rod((0, 0, 0), (0, 0, 1.3), .36, liquid, "Body", 16)
    m.rod((0, 0, 1.3), (0, 0, 1.75), .36, liquid, "Body", 16, .14)
    m.rod((0, 0, 1.75), (0, 0, 1.95), .14, liquid, "Body", 12)
    m.rod((0, 0, 1.95), (0, 0, 2.1), .17, cap, "Cap", 12)
    m.rod((0, 0, .45), (0, 0, 1.05), .37, label, "Label", 16)
    return m


def coffee():
    m = Model("Coffee")
    m.rod((0, 0, 0), (0, 0, 1.2), .32, "white", "Body", 16, .44)
    m.rod((0, 0, .4), (0, 0, .85), .37, "brown", "Sleeve", 16, .42)
    m.rod((0, 0, 1.2), (0, 0, 1.32), .48, "black", "Lid", 16, .42)
    return m


def burger():
    m = Model("Burger")
    m.rod((0, 0, 0), (0, 0, .25), .75, "bread", "Bun", 18, .8)
    m.rod((0, 0, .25), (0, 0, .5), .78, "meat", "Patty", 14)
    m.box((0, 0, .53), (1.25, 1.25, .08), "yellow", "Cheese", ("Z", 45))
    m.rod((0, 0, .57), (0, 0, .68), .84, "green", "Lettuce", 11)
    m.rod((0, 0, .68), (0, 0, .8), .72, "red", "Tomato", 14)
    dome(m, (0, 0, .8), .8, .8, .5, "bread", "Bun")
    for i in range(9):
        a, r = i * 2.4, .15 + (i % 3) * .18
        m.box((r * math.cos(a), r * math.sin(a), 1.3 - r * r * .55), (.08, .13, .05), "cream", "Seeds", ("Z", i * 40))
    return m


def hotdog():
    m = Model("HotDog")
    for s in (-1, 1):
        m.rod((-.9, s * .24, .3), (.9, s * .24, .3), .27, "bread", "Bun", 10)
    m.rod((-1.1, 0, .5), (1.1, 0, .5), .2, "darkred", "Sausage", 10)
    for i in range(10):
        m.rod((-.85 + i * .17, -.1 if i % 2 else .1, .71), (-.68 + i * .17, .1 if i % 2 else -.1, .71), .045, "yellow", "Mustard", 6)
    return m


def pizza_slice():
    m = Model("PizzaSlice")
    pts = [(0, -1), (.75, .7), (-.75, .7)]
    m.loft([[(x, y, 0) for x, y in pts], [(x, y, .14) for x, y in pts]], "yellow", "Cheese")
    m.rod((-.78, .75, .12), (.78, .75, .12), .15, "bread", "Crust", 10)
    for x, y in ((0, -.3), (-.25, .3), (.28, .25), (0, .5)):
        m.rod((x, y, .14), (x, y, .18), .15, "darkred", "Pepperoni", 10)
    return m


def pizza_box():
    m = Model("PizzaBox")
    m.box((0, 0, .15), (2.4, 2.4, .3), "cream")
    m.rod((0, 0, .3), (0, 0, .32), .75, "red", "Logo", 20)
    m.rod((0, 0, .32), (0, 0, .33), .5, "cream", "Logo", 20)
    return m


def donut():
    m = Model("Donut")
    ring(m, (0, 0, .28), .5, .27, "bread", "Dough", "Z")
    ring(m, (0, 0, .42), .5, .21, "pink", "Icing", "Z")
    for i in range(14):
        a = i * 2 * math.pi / 14
        m.box((.5 * math.cos(a), .5 * math.sin(a), .65), (.14, .05, .04), ("white", "yellow", "skyblue")[i % 3], "Sprinkles", ("Z", i * 57))
    return m


def sandwich():
    m = Model("Sandwich")
    tri = [(-.8, -.6), (.8, -.6), (-.8, .8)]
    z = 0
    for color, role, h, k in (("bread", "Bread", .22, 1), ("green", "Lettuce", .08, 1.08), ("pink", "Ham", .14, 1.02),
                              ("yellow", "Cheese", .07, 1.05), ("bread", "Bread", .22, 1)):
        m.loft([[(x * k, y * k, z) for x, y in tri], [(x * k, y * k, z + h) for x, y in tri]], color, role)
        z += h
    return m


def fries():
    m = Model("Fries")
    m.loft([[(-.35, -.2, 0), (.35, -.2, 0), (.35, .2, 0), (-.35, .2, 0)],
            [(-.6, -.35, 1), (.6, -.35, 1), (.6, .35, 1), (-.6, .35, 1)]], "red", "Box")
    for i in range(5):
        for k in range(3):
            m.box((-.42 + i * .21, -.18 + k * .18, 1.2 + ((i * 7 + k * 3) % 5) * .08), (.12, .12, .8), "yellow", "Fries", ("Y", (i - 2) * 6))
    return m


def apple():
    m = Model("Apple")
    loop = lambda r, z: [(r * math.cos(2 * math.pi * k / 12), r * math.sin(2 * math.pi * k / 12), z) for k in range(12)]
    m.loft([loop(.2, .05), loop(.45, .18), loop(.55, .55), loop(.45, .88), loop(.14, .92)], "red")
    m.rod((0, 0, .9), (.08, 0, 1.2), .045, "brown", "Stem")
    m.box((.22, 0, 1.12), (.3, .18, .04), "green", "Leaf", ("Y", -20))
    return m


def banana():
    m = Model("Banana")
    pts = [(-.9 + i * .3, 0, .25 + ((i - 3) / 3) ** 2 * .5) for i in range(7)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        m.rod(a, b, .1 + .1 * math.sin(math.pi * (i + .2) / 6), "yellow", "Body", 8, .1 + .1 * math.sin(math.pi * (i + 1.2) / 6))
    m.rod(pts[-1], (pts[-1][0] + .15, 0, pts[-1][2] + .12), .06, "brown", "Stem")
    return m


def chocolate():
    m = Model("ChocolateBar")
    m.box((0, 0, .1), (1.6, .8, .18), "darkwood", "Bar")
    for i in range(4):
        for s in (-1, 1):
            m.box((-.55 + i * .37, s * .18, .22), (.3, .3, .08), "darkwood", "Bar")
    m.box((-.45, 0, .12), (.8, .86, .3), "purple", "Wrapper")
    return m


def chips():
    m = Model("Chips")
    loop = lambda w, d, z: [(-w, 0, z), (-w * .7, -d, z), (w * .7, -d, z), (w, 0, z), (w * .7, d, z), (-w * .7, d, z)]
    m.loft([loop(.6, .04, 0), loop(.65, .3, .35), loop(.6, .34, .9), loop(.6, .04, 1.6)], "orange", "Bag")
    m.rod((0, -.33, .85), (0, -.37, .85), .3, "yellow", "Logo", 14)
    return m


# ---- gun attachments (all point +X like the guns)
def red_dot():
    m = Model("Att_RedDot")
    m.box((0, 0, .07), (.35, .14, .14), "black")
    for y in (-.09, .09):
        m.box((.08, y, .24), (.08, .03, .22), "black")
    m.box((.08, 0, .36), (.08, .21, .03), "black")
    m.box((.08, 0, .24), (.01, .15, .2), "red", "Lens")
    return m


def scope(name, length, r):
    m = Model(name)
    m.rod((0, 0, .2), (length, 0, .2), r * .7, "black", "Body", 12)
    m.rod((length * .75, 0, .2), (length, 0, .2), r, "black", "Body", 12)
    m.rod((0, 0, .2), (length * .2, 0, .2), r * .9, "black", "Body", 12)
    m.rod((length, 0, .2), (length + .02, 0, .2), r * .8, "glass", "Lens", 12)
    for x in (length * .3, length * .65):
        m.box((x, 0, .05), (.1, .1, .12), "dark", "Mount")
    return m


def suppressor():
    m = Model("Att_Suppressor")
    m.rod((0, 0, 0), (1.0, 0, 0), .11, "black", "Body", 14)
    for x in (.02, .92):
        m.rod((x, 0, 0), (x + .06, 0, 0), .118, "gunmetal", "Rings", 14)
    return m


def brake():
    m = Model("Att_MuzzleBrake")
    m.rod((0, 0, 0), (.3, 0, 0), .09, "gunmetal", "Body", 10)
    for x in (.08, .18):
        m.box((x, 0, 0), (.04, .2, .05), "black", "Ports")
    return m


def foregrip(angled=False):
    m = Model("Att_AngledGrip" if angled else "Att_VerticalGrip")
    m.box((0, 0, -.04), (.5, .13, .08), "black")
    if angled:
        m.poly([(-.25, -.05), (.25, -.05), (.16, -.28)], .14, "black")
    else:
        m.rod((0, 0, -.05), (0, 0, -.5), .08, "black", "Body", 10)
    return m


def gun_light(name, color):
    m = Model(name)
    m.rod((0, 0, 0), (.4, 0, 0), .08, "black", "Body", 10)
    m.rod((.4, 0, 0), (.48, 0, 0), .1, "black", "Body", 10)
    m.rod((.48, 0, 0), (.49, 0, 0), .075, color, "Lens", 10)
    return m


def ext_mag(name, h, curve):
    m = Model(name)
    pts = [(curve * (i / 6) ** 2, -h * i / 6) for i in range(7)]
    m.poly(pts + [(x + .28, z) for x, z in reversed(pts)], .12, "dark", "Magazine")
    return m


def drum_mag():
    m = Model("Att_DrumMag")
    m.box((0, 0, .1), (.28, .12, .2), "dark", "Magazine")
    m.rod((0, -.14, -.35), (0, .14, -.35), .38, "dark", "Magazine", 20)
    m.rod((0, -.16, -.35), (0, .16, -.35), .13, "gunmetal", "Magazine", 12)
    return m


ITEMS = {
    "Armor": [
        lambda: vest("LightVest", "dark", "black", pouches=0),
        lambda: vest("PoliceVest", "navy", "black", pouches=3, label=True),
        lambda: vest("TacticalVest", "olive", "tan", pouches=3),
        lambda: vest("HeavyArmor", "black", "dark", pouches=3, heavy=True),
        lambda: helmet("Helmet", "olive"), lambda: helmet("RiotHelmet", "navy", True),
        balaclava, gloves, backpack, duffel,
    ],
    "Tools": [
        lockpicks, crowbar, drill, handcuffs, flashlight, radio, phone, keycard, baton, taser, spikestrip,
        toolbox, lambda: toolbox("MedKit", "darkred", True), bandage, jerrycan,
        lambda: spraycan("red"), lambda: spraycan("blue"), evidence_bag, plate, laptop,
    ],
    "Loot": [cash, goldbar, diamond, watch],
    "Food": [
        lambda: can("EnergyVolt", "black", "yellow"), lambda: can("EnergyFrost", "skyblue", "white"),
        lambda: can("EnergyRage", "red", "black"), lambda: can("EnergyLime", "darkgreen", "yellow"),
        lambda: bottle("Water", "skyblue", "white", "white"), lambda: bottle("Cola", "darkwood", "red", "red"),
        coffee, burger, hotdog, pizza_slice, pizza_box, donut, sandwich, fries, apple, banana, chocolate, chips,
    ],
    "Attachments": [
        red_dot, lambda: scope("Att_Scope4x", .9, .13), lambda: scope("Att_SniperScope", 1.6, .16), suppressor, brake,
        foregrip, lambda: foregrip(True), lambda: gun_light("Att_Flashlight", "lamp"), lambda: gun_light("Att_Laser", "red"),
        lambda: ext_mag("Att_ExtendedMag", 1.3, .2), lambda: ext_mag("Att_PistolExtMag", .9, 0), drum_mag,
    ],
}
