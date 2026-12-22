"""Cars. Front faces -Y. Sizes are in metres and scaled by 4 into studs.

Body panels that change colour are all called Paint_<colour>.
"""
import math

from mathutils import Vector

from common import Model

# name, inspiration, length, width, height, wheelbase, front overhang, wheel radius, paint,
# nose z, cowl u, cowl z, roof front u, roof rear u, rear glass u, rear deck z, tail z, extras
# (u = position along the car, 0 = front bumper, 1 = rear bumper)
def car(name, insp, L, W, H, wb, fo, r, paint, nz, cu, cz, rf, rr, ru, rz, tz, **kw):
    d = dict(name=name, insp=insp, L=L, W=W, H=H, wb=wb, fo=fo, r=r, paint=paint, nz=nz, cu=cu, cz=cz,
             rf=rf, rr=rr, ru=ru, rz=rz, tz=tz, lights="rect", grille="slats", tail="rect", spokes=5,
             rim="silver", spoiler=None, pillars=(0.55,), cq=None, doors=4, nose=0.10, rear=0.08,
             extra=())
    d.update(kw)
    return d


CARS = [
    car("Bubo750", "Zastava 750 Fico (1962)", 3.2, 1.38, 1.37, 2.0, .55, .27, "rosso", .72, .28, .9, .38, .66, .80, .95, .7,
        lights="round", grille="none", tail="round", rim="chrome", spokes=0, doors=2, nose=.22, rear=.15, extra=("chromebumper", "rearvents")),
    car("Stallion64", "Ford Mustang (1964)", 4.6, 1.73, 1.30, 2.74, .85, .33, "rosso", .76, .45, .9, .54, .70, .80, .9, .82,
        lights="round", grille="slats", tail="vertical", rim="chrome", spokes=8, doors=2, pillars=(), cq=.72, extra=("chromebumper", "sidescoop")),
    car("Marauder68", "Dodge Charger R/T (1968)", 5.28, 1.95, 1.35, 2.97, 1.0, .35, "obsidian", .80, .43, .93, .52, .68, .83, .9, .85,
        lights="hidden", grille="fullwidth", tail="bar", rim="chrome", spokes=5, doors=2, pillars=(), cq=.72, nose=.04, extra=("stripe", "chromebumper")),
    car("Rabbit1", "VW Golf Mk1 (1974)", 3.7, 1.61, 1.39, 2.4, .65, .29, "amber", .74, .27, .88, .39, .84, .96, .9, .86,
        lights="round", grille="slats", spokes=4, doors=2, pillars=(.60,), nose=.05, extra=("blackbumper",)),
    car("Sciabola", "Lamborghini Countach (1974)", 4.14, 2.0, 1.07, 2.45, .95, .32, "pearl", .48, .30, .72, .50, .63, .76, .82, .76,
        lights="popup", grille="none", tail="bar", spokes=6, spoiler="wing", doors=2, pillars=(), cq=.66, extra=("intakes",)),
    car("Taiga", "Lada Niva (1977)", 3.72, 1.68, 1.64, 2.2, .65, .36, "moss", .92, .28, 1.08, .36, .90, .97, 1.05, .98,
        lights="round", grille="slats", spokes=0, doors=2, pillars=(.62,), nose=.05, extra=("blackbumper", "flares", "rails")),
    car("Jugo45", "Yugo 45 (1980)", 3.49, 1.54, 1.39, 2.15, .68, .27, "lagoon", .72, .27, .88, .40, .80, .97, .9, .85,
        lights="rect", grille="slats", spokes=0, doors=2, pillars=(.60,), nose=.05, extra=("blackbumper",)),
    car("Hachi86", "Toyota AE86 (1983)", 4.2, 1.63, 1.34, 2.4, .8, .29, "pearl", .62, .34, .85, .46, .70, .90, .9, .84,
        lights="popup", grille="slats", spokes=8, spoiler="lip", doors=2, pillars=(.63,), extra=("twotone",)),
    car("Bavar E3", "BMW M3 E30 (1986)", 4.35, 1.68, 1.37, 2.56, .75, .31, "pearl", .72, .34, .9, .45, .68, .79, .98, .92,
        lights="twin", grille="kidney", spokes=12, spoiler="pedestal", doors=2, pillars=(.60,), nose=.05, extra=("flares", "blackbumper")),
    car("Cavallo F4", "Ferrari F40 (1987)", 4.36, 1.97, 1.12, 2.45, 1.05, .33, "rosso", .52, .34, .76, .47, .60, .80, .84, .78,
        lights="popup", grille="intake", tail="round", spokes=5, spoiler="f40", doors=2, pillars=(), cq=.63, extra=("intakes", "rearvents")),
    car("Apex F1", "McLaren F1 (1992)", 4.29, 1.82, 1.14, 2.72, .9, .33, "titanium", .50, .28, .74, .43, .60, .80, .82, .74,
        lights="oval", grille="intake", tail="round", spoiler="lip", doors=2, pillars=(), cq=.62, extra=("intakes", "roofscoop")),
    car("Shogun Mk4", "Toyota Supra Mk4 (1993)", 4.51, 1.81, 1.27, 2.55, .95, .33, "copper", .62, .40, .84, .52, .66, .84, .9, .82,
        lights="oval", grille="intake", tail="round", spoiler="hoop", doors=2, pillars=(), cq=.68),
    car("Kaiju R4", "Nissan Skyline GT-R R34 (1999)", 4.6, 1.79, 1.36, 2.67, .9, .33, "sapphire", .70, .37, .92, .48, .66, .78, 1.0, .95,
        lights="rect", grille="intake", tail="round", spokes=6, rim="gunmetal", spoiler="wing", doors=2, pillars=(.62,), extra=("flares",)),
    car("Sovereign V", "Bugatti Veyron (2005)", 4.46, 2.0, 1.2, 2.71, .95, .36, "midnight", .55, .32, .80, .45, .60, .76, .9, .8,
        lights="oval", grille="horseshoe", tail="bar", spokes=10, doors=2, pillars=(), cq=.62, extra=("twotone", "intakes", "roofscoop")),
    car("Kaiju R5", "Nissan GT-R R35 (2007)", 4.67, 1.9, 1.37, 2.78, .95, .36, "titanium", .70, .37, .94, .50, .66, .83, 1.02, .98,
        lights="swept", grille="hex", tail="round", spokes=7, rim="dark", spoiler="wing", doors=2, pillars=(), cq=.68, extra=("sidevents",)),
    car("Volt S", "Tesla Model S (2012)", 4.98, 1.96, 1.44, 2.96, .95, .36, "pearl", .68, .30, .95, .45, .62, .85, 1.04, .98,
        lights="swept", grille="none", tail="bar", spokes=10, pillars=(.52,), cq=.73),
    car("Sovereign C", "Bugatti Chiron (2016)", 4.54, 2.04, 1.21, 2.71, .98, .37, "sapphire", .56, .33, .80, .46, .60, .78, .9, .82,
        lights="quad", grille="horseshoe", tail="bar", spokes=10, rim="dark", doors=2, pillars=(), cq=.62, extra=("cline", "intakes")),
    car("Rally GRY", "Toyota GR Yaris (2020)", 3.99, 1.8, 1.45, 2.56, .8, .33, "pearl", .72, .29, .96, .43, .72, .95, 1.05, .9,
        lights="swept", grille="hex", spokes=10, rim="dark", spoiler="roof", doors=2, pillars=(.60,), extra=("flares", "blackroof")),
    car("Polygon Truck", "Tesla Cybertruck (2023)", 5.68, 2.03, 1.79, 3.63, .95, .43, "graphite", .98, .20, 1.2, .43, .43, .66, 1.3, 1.12,
        lights="ledbar", grille="none", tail="bar", spokes=6, rim="dark", pillars=(.44,), nose=0, rear=0, extra=("angular", "flares")),
    # ---- from the photos
    car("Ringen Q9", "Audi Q9 (photo)", 5.2, 2.0, 1.79, 3.1, .95, .41, "midnight", .98, .30, 1.18, .40, .86, .95, 1.16, 1.05,
        lights="split", grille="pillars", tail="bar", spokes=10, pillars=(.54, .72), nose=.05, extra=("rails", "flares")),
    car("Ringen RS", "Audi RS3 Sportback (photo)", 4.39, 1.85, 1.44, 2.63, .9, .34, "rosso", .72, .31, .97, .45, .74, .94, 1.05, .92,
        lights="swept", grille="hex", tail="bar", spokes=10, rim="dark", spoiler="roof", pillars=(.54, .72)),
    car("Ringen Coupe", "Audi A5 (photo)", 4.63, 1.85, 1.37, 2.75, .85, .34, "obsidian", .70, .35, .93, .49, .66, .83, 1.0, .94,
        lights="swept", grille="frame", spokes=5, doors=2, pillars=(), cq=.70),
    car("Ringen One", "Audi A1 Sportback (photo)", 3.95, 1.75, 1.42, 2.47, .82, .32, "titanium", .72, .28, .96, .43, .76, .95, 1.02, .9,
        lights="swept", grille="frame", spokes=10, pillars=(.54, .73)),
    car("Bavar M3", "BMW M3 G80 (photo)", 4.8, 1.9, 1.44, 2.86, .85, .35, "rosso", .74, .36, .97, .49, .66, .80, 1.05, 1.0,
        lights="swept", grille="kidney_tall", tail="bar", spokes=14, rim="gold", spoiler="lip", pillars=(.60,), extra=("flares", "blackroof", "sidevents", "splitter")),
    car("Bavar M8", "BMW M8 Gran Coupe (photo)", 5.1, 1.94, 1.42, 3.03, .95, .36, "graphite", .68, .37, .95, .50, .64, .84, 1.03, .96,
        lights="swept", grille="kidney_wide", tail="bar", spokes=14, rim="black", spoiler="lip", pillars=(.57,), cq=.74, extra=("blackhood", "blackroof", "sidevents", "splitter")),
    car("Bavar 5", "BMW 5 Series F10 (photo)", 4.9, 1.86, 1.46, 2.97, .85, .34, "pearl", .72, .34, .97, .47, .66, .80, 1.07, 1.02,
        lights="swept", grille="kidney", spokes=10, pillars=(.56,), cq=.73),
    car("Volks Sedan", "VW Passat B6 (photo)", 4.77, 1.82, 1.47, 2.71, .95, .32, "graphite", .72, .31, .98, .44, .66, .80, 1.08, 1.02,
        lights="oval", grille="slats", spokes=7, pillars=(.55,), cq=.73),
    car("Volks Bug", "VW New Beetle (photo)", 4.1, 1.72, 1.5, 2.51, .85, .32, "titanium", .62, .28, .94, .42, .62, .90, .95, .68,
        lights="round", grille="none", tail="round", spokes=6, doors=2, pillars=(.62,), nose=.22, rear=.18, extra=("flares", "beetle")),
    car("Volks G4", "VW Golf Mk4 (photo)", 4.15, 1.74, 1.44, 2.51, .85, .32, "titanium", .70, .30, .95, .43, .77, .95, 1.0, .92,
        lights="oval", grille="slats", spokes=15, doors=2, pillars=(.62,)),
    car("Skala Kombi", "Skoda Octavia RS Combi (photo)", 4.57, 1.77, 1.47, 2.58, .92, .33, "sapphire", .70, .30, .96, .43, .84, .97, 1.02, .94,
        lights="oval", grille="slats", spokes=10, spoiler="roof", pillars=(.53, .72), extra=("rails",)),
    car("Bighorn 15", "Ram 1500 (photo)", 5.9, 2.08, 1.97, 3.7, 1.0, .43, "obsidian", 1.18, .26, 1.38, .34, .60, .62, 1.3, 1.3,
        lights="split", grille="truck", tail="vertical", spokes=6, rim="dark", pillars=(.49,), nose=.03, rear=0, extra=("bed", "flares", "steps")),
    car("Bighorn 25 HD", "Ram 2500 (photo)", 6.3, 2.12, 2.05, 3.9, 1.05, .46, "rosso", 1.25, .26, 1.45, .34, .60, .62, 1.38, 1.38,
        lights="split", grille="truck", tail="vertical", spokes=8, rim="chrome", pillars=(.48,), nose=.03, rear=0, extra=("bed", "steps", "cablights", "bigmirrors")),
]


# front grille of the real car: (width, height) in metres
GRILLE = {
    "Stallion64": (1.22, .30), "Marauder68": (1.62, .25), "Rabbit1": (1.05, .22), "Taiga": (1.08, .28),
    "Jugo45": (.95, .18), "Hachi86": (.80, .14), "BavarE3": (.98, .22), "KaijuR4": (.72, .19),
    "SovereignV": (.46, .40), "KaijuR5": (.98, .42), "SovereignC": (.52, .44), "RallyGRY": (1.12, .44),
    "RingenQ9": (1.34, .56), "RingenRS": (1.10, .44), "RingenCoupe": (.82, .44), "RingenOne": (.80, .36),
    "BavarM3": (.80, .50), "BavarM8": (.90, .24), "Bavar5": (.78, .21), "VolksSedan": (.76, .36),
    "VolksG4": (.66, .15), "SkalaKombi": (.60, .23), "Bighorn15": (1.46, .56), "Bighorn25HD": (1.50, .66),
    "ApexF1": (.60, .12), "ShogunMk4": (.62, .13), "CavalloF4": (.70, .11),
}


def interp(line, u):
    if u <= line[0][0]:
        return line[0][1]
    for (a, za), (b, zb) in zip(line, line[1:]):
        if u <= b:
            return za + (zb - za) * (u - a) / (b - a) if b > a else zb
    return line[-1][1]


def smooth(line, u):
    """Monotone cubic through the points, so body lines curve without overshooting."""
    if u <= line[0][0]:
        return line[0][1]
    if u >= line[-1][0]:
        return line[-1][1]
    d = [(z1 - z0) / max(1e-6, u1 - u0) for (u0, z0), (u1, z1) in zip(line, line[1:])]
    slope = [d[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1]]
    for i, ((u0, z0), (u1, z1)) in enumerate(zip(line, line[1:])):
        if u <= u1:
            h = u1 - u0
            t = (u - u0) / h
            return ((2 * t**3 - 3 * t**2 + 1) * z0 + (t**3 - 2 * t**2 + t) * h * slope[i]
                    + (-2 * t**3 + 3 * t**2) * z1 + (t**3 - t**2) * h * slope[i + 1])


def revolve(m, centre, side, profile, color, role, n=28, closed=False):
    """profile: [(offset outward, radius)] turned around the wheel axle (X)."""
    x, y, z = centre
    secs = [[(x + side * off, y + rad * math.cos(2 * math.pi * k / n), z + rad * math.sin(2 * math.pi * k / n))
             for k in range(n)] for off, rad in profile]
    if closed:
        secs.append(secs[0])
    m.loft(secs, color, role, caps=not closed)


def wheel(m, role, x, y, r, tw, side, c):
    """x = outer face of the tyre."""
    rim = r * (.70 if r < .4 else .66)
    at = (x, y, r)
    revolve(m, at, side, [(-tw, rim), (-tw, r * .93), (-tw + .03, r * .985), (-tw + .06, r), (-.06, r), (-.03, r * .985),
                          (-.004, r * .93), (.004, r * .84), (-.006, rim * 1.04), (-.02, rim)], "rubber", role, closed=True)
    for off in (-tw * .36, -tw * .64):  # tread grooves
        revolve(m, at, side, [(off - .008, r * .995), (off - .008, r + .004), (off + .008, r + .004), (off + .008, r * .995)], "black", role, closed=True)
    metal = c["rim"]
    revolve(m, at, side, [(-.02, rim), (.004, rim * .985), (.004, rim * .93), (-.035, rim * .89), (-tw + .03, rim * .87),
                          (-tw + .03, rim * .92), (-.045, rim * .95)], metal, role, closed=True)
    revolve(m, at, side, [(-.13, rim * .72), (-.10, rim * .72), (-.10, rim * .3), (-.13, rim * .3)], "gunmetal", role, 20, closed=True)
    caliper = "rosso" if "Cavallo" in c["name"] or "Kaiju" in c["name"] or "Rally" in c["name"] else "dark"
    if c["name"] in ("Bavar M8", "Sovereign C"):
        caliper = "gold"
    arc = [math.radians(a) for a in range(125, 236, 14)]
    m.loft([[(x + side * off, y + rad * math.cos(t), r + rad * math.sin(t))
             for off, rad in ((-.10, rim * .52), (-.065, rim * .52), (-.065, rim * .75), (-.10, rim * .75))] for t in arc], caliper, role)
    n = c["spokes"]

    def spoke(t, w0, w1, r0, r1, off0, off1):
        secs = []
        for rr, ww, off in ((r0, w0, off0), ((r0 + r1) / 2, (w0 + w1) / 2 * .85, (off0 + off1) / 2 + .008), (r1, w1, off1)):
            cy, cz = y + rr * math.cos(t), r + rr * math.sin(t)
            py, pz = -math.sin(t) * ww / 2, math.cos(t) * ww / 2
            secs.append([(x + side * (off - .03), cy - py, cz - pz), (x + side * off, cy - py * .65, cz - pz * .65),
                         (x + side * off, cy + py * .65, cz + pz * .65), (x + side * (off - .03), cy + py, cz + pz)])
        m.loft(secs, metal, role)

    if n == 0:  # pressed steel wheel with a hubcap
        revolve(m, at, side, [(-.06, rim * .9), (-.02, rim * .86), (-.025, rim * .6), (.0, rim * .45), (.008, rim * .2), (.01, .01)], metal, role)
        for k in range(10):
            t = 2 * math.pi * k / 10
            m.rod((x - side * .03, y + math.cos(t) * rim * .73, r + math.sin(t) * rim * .73),
                  (x - side * .02, y + math.cos(t) * rim * .73, r + math.sin(t) * rim * .73), rim * .075, "black", role, 10)
    else:
        twin = n <= 7
        for k in range(n):
            t = 2 * math.pi * k / n + .2
            if twin:
                for d in (-1, 1):
                    spoke(t + d * .10, rim * .11, rim * .09, rim * .2, rim * .91, .002, -.028)
                    pass
            else:
                spoke(t, rim * min(.16, 1.5 / n), rim * min(.13, 1.2 / n), rim * .2, rim * .91, .002, -.028)
        revolve(m, at, side, [(-.05, rim * .27), (-.005, rim * .24), (.006, rim * .17), (.008, .01)], metal, role, 24)
    m.rod((x, y, r), (x + side * .018, y, r), rim * .11, "chrome", role, 20)
    for k in range(5):
        t = 2 * math.pi * k / 5
        a = (x - side * .004, y + math.cos(t) * rim * .18, r + math.sin(t) * rim * .18)
        m.rod(a, (a[0] + side * .014, a[1], a[2]), rim * .028, "steel", role, 6)


def build_car(c):
    m = Model(c["name"].replace(" ", ""), scale=4)
    m.smooth = True
    L, W, H, r, ex, paint = c["L"], c["W"], c["H"], c["r"], c["extra"], c["paint"]
    cu, cz, rf, rr, ru, rz, nz, tz = (c[k] for k in ("cu", "cz", "rf", "rr", "ru", "rz", "nz", "tz"))
    angular = "angular" in ex
    Y = lambda u: -L / 2 + u * L
    wheels = [c["fo"] / L, (c["fo"] + c["wb"]) / L]
    ground = .36 if H > 1.6 else .15
    if angular:
        line = [(0, nz), (cu, cz), (ru, rz), (1, tz)]
    elif "beetle" in ex:
        line = [(0, .5), (.05, .68), (.14, .82), (cu, cz), (ru, rz), (.95, .82), (1, .62)]
    else:
        line = [(0, nz - .035), (.015, nz + .005), (.05, nz + .05), (.13, nz + .11), (cu, cz), (ru, rz), (.975, tz + .01), (1, tz - .07)]
    curve = interp if angular else smooth
    topz = lambda u: curve(line, u)

    boxy = angular or "bed" in ex or c["name"] in ("Bubo750", "Rabbit1", "Taiga", "Jugo45", "BavarE3", "Bavar E3", "Hachi86")
    front_round = .04 if angular else .15 if boxy else .24
    rear_round = .04 if angular else .14 if boxy else .24

    def half(u):
        k = 1 - c["nose"] * max(0, (.16 - u) / .16) ** 2 - c["rear"] * max(0, (u - .84) / .16) ** 2
        x = W / 2 * k
        for d, rad in ((u * L, front_round), ((1 - u) * L, rear_round)):
            if d < rad:
                x -= rad * (1 - math.sqrt(1 - (1 - d / rad) ** 2))
        return x

    ra = r + .055

    def bottom(u):
        z = ground + (0 if angular else .025 * max(0, (.05 - u) / .05) ** 2 + .16 * max(0, (u - .9) / .1) ** 2)
        for wu in wheels:
            dy = (u - wu) * L
            if abs(dy) < ra:
                z = max(z, r + math.sqrt(ra * ra - dy * dy))
        return min(z, topz(u) - .08)

    # right half of the body cross-section: (width fraction, height fraction)
    SIDE = [(.90, 0), (.955, .04), (.99, .16), (1.0, .34), (.985, .50), (.955, .57), (.985, .63), (.998, .76),
            (.985, .87), (.955, .945), (.915, .985), (.84, 1.0)]
    if angular:
        SIDE = [(.93, 0), (1.0, .08), (1.0, .4), (.99, .7), (.97, .85), (.955, .9), (.94, .93), (.93, .95),
                (.92, .97), (.9, .98), (.87, .99), (.84, 1.0)]

    def side_x(u, z):
        zb, zt = bottom(u), topz(u)
        f = max(0, min(1, (z - zb) / max(.01, zt - zb)))
        return half(u) * interp([(b, a) for a, b in SIDE], f)

    stations = {0.0, 1.0} | {u for u, _z in line} | {i / 70 for i in range(71)}
    for wu in wheels:
        stations |= {wu + ra * math.cos(math.pi * k / 24) / L for k in range(19)}
        stations |= {wu - (ra + .004) / L, wu + (ra + .004) / L}
    for k in range(1, 9):
        t = 1 - math.cos(math.pi / 2 * k / 8)
        stations |= {front_round * t / L, 1 - rear_round * t / L}
    stations = sorted(u for u in stations if 0 <= u <= 1)

    def section(u):
        h, zt, zb, y = half(u), topz(u), bottom(u), Y(u)
        pts = [(h * a, zb + (zt - zb) * b) for a, b in SIDE] + [(h * .62, zt + .022)]
        return [(-x, y, z) for x, z in pts] + [(0, y, zt + .032)] + [(x, y, z) for x, z in reversed(pts)]

    m.loft([section(u) for u in stations], paint, "Paint")
    m.box((0, 0, (ground + r + .06) / 2), (W - .72, L * .9, r + .06 - ground), "black", "Chassis")

    # ---- wheel wells and wheels
    tw = .29 if H > 1.6 else .245
    for i, wu in enumerate(wheels):
        y = Y(wu)
        for s, sn in ((-1, "R"), (1, "L")):
            wheel(m, f"Wheel{'F' if i == 0 else 'R'}{sn}", s * (half(wu) - .012), y, r, tw, s, c)
            arc = [math.pi * k / 18 for k in range(19)]
            inner, outer = s * (half(wu) - tw - .09), s * (half(wu) - .03)
            m.loft([[(inner, y + ra * math.cos(t), r + ra * math.sin(t)), (outer, y + ra * math.cos(t), r + ra * math.sin(t)),
                     (outer, y + (ra - .012) * math.cos(t), r + (ra - .012) * math.sin(t)),
                     (inner, y + (ra - .012) * math.cos(t), r + (ra - .012) * math.sin(t))] for t in arc], "black", "Chassis")
            m.box((inner, y, r + .06), (.04, ra * 1.9, ra * 1.5), "black", "Chassis")
            flare = "flares" in ex
            col = "dark" if flare and (H > 1.55 or "Rally" in c["name"]) else paint
            t_r = .022 if flare else .006
            pts = []
            for t in arc:
                py, pz = y + (ra + t_r * .3) * math.cos(t), r + (ra + t_r * .3) * math.sin(t)
                u = (py + L / 2) / L
                pts.append((s * (side_x(u, pz) + (.006 if flare else -.004)), py, min(pz, topz(u) - .01)))
            for a, b in zip(pts, pts[1:]):
                m.rod(a, b, t_r, col, "Paint" if col == paint else "Trim", 8)

    # ---- glasshouse
    if "beetle" in ex:
        cab = [(cu, cz), (.36, 1.33), (rf, H - .04), (.52, H), (rr, H - .02), (.74, 1.36), (.83, 1.16), (ru, rz)]
        roof_u = (rf, rr)
    elif angular:
        cab = [(cu, cz), (rf, H), (ru, rz)]
        roof_u = (rf, rf + .05)
    else:
        cab = [(cu, cz), (cu + (rf - cu) * .55, cz + (H - cz) * .66), (rf, H - .045), ((rf + rr) / 2, H), (rr, H - .05), (ru, rz)]
        roof_u = (rf - .012, rr + .012)
    roofz = lambda u: max(topz(u) + .004, curve(cab, u))
    us = sorted({cu + (ru - cu) * i / 32 for i in range(33)} | {p[0] for p in cab} | set(roof_u))

    def cab_pts(u, grow=0.0):
        b, z, h = topz(u), roofz(u), half(u)
        f = max(0, min(1, (z - b) / max(.1, H - b)))
        ht = h * (.90 - .21 * f)
        low = min(1, f * 4)
        return [(h * .905 + grow, b - .01), (h * (.90 - .08 * f) + grow, b + (z - b) * .52),
                (ht + grow, z - .06 * low + grow), (ht * .87, z - .012 * low + grow), (ht * .5, z + .01 + grow), (0, z + .022 + grow)]

    def ring_at(u, grow=0.0, idx=range(6)):
        p = cab_pts(u, grow)
        right = [(p[i][0], Y(u), p[i][1]) for i in idx]
        left = [(-x, y, z) for x, y, z in right]
        return left + list(reversed(right[:-1] if right[-1][0] == 0 else right))

    m.loft([ring_at(u) for u in us], "smoke", "Windows", caps=False)
    roofcol = "obsidian" if "blackroof" in ex else paint
    roof_role = "Roof" if roofcol != paint else "Paint"
    rus = [u for u in us if roof_u[0] <= u <= roof_u[1]]
    if len(rus) > 1:
        m.loft([ring_at(u, .007, (2, 3, 4, 5)) + [(x, y, z - .02) for x, y, z in reversed(ring_at(u, .007, (2, 3, 4, 5)))] for u in rus],
               roofcol, roof_role)

    def point(u, i, s, out=.006):
        x, z = cab_pts(u)[i]
        return (s * (x + out), Y(u), z)

    def trace(u_list, i, s, rad, color, role, out=.006):
        for a, b in zip(u_list, u_list[1:]):
            m.rod(point(a, i, s, out), point(b, i, s, out), rad, color, role, 6)

    for s in (-1, 1):
        trace(us, 2, s, .032, roofcol, roof_role)                      # roof rail and pillars
        trace(us, 0, s, .016, "chrome" if L > 4.5 else "black", "Trim", .012)  # belt moulding
        for pu in list(c["pillars"]) + [cu + .085]:
            w = .008 if pu == cu + .085 else .03
            for i in (0, 1):
                m.rod(point(pu, i, s, .002), point(pu + (0 if w > .01 else .012), i + 1, s, -.018), w * (1.1 if i == 0 else .75), "gloss", "Trim", 8)
        if c["cq"]:
            cus = [u for u in us if u >= c["cq"]]
            m.loft([[point(u, 0, s, .004), point(u, 1, s, .008), point(u, 2, s, .008), point(u, 2, s, -.02),
                     point(u, 1, s, -.02), point(u, 0, s, -.02)] for u in cus], paint, "Paint")
    for u in (cu, ru):  # seals at the screen bases
        p = ring_at(u, .004)
        for a, b in zip(p, p[1:]):
            m.rod(a, b, .014, "gloss", "Trim", 6)
    for s, off in ((-1, .06), (1, .5)):  # wipers
        a = (s * .02 + off - .25, Y(cu) - .01, topz(cu) + .045)
        m.rod(a, (a[0] - .42, Y(cu + .022), roofz(cu + .022) + .03), .008, "gloss", "Trim", 6)
    seat_u = min(rf + .07, rr)
    for s in (-1, 1):
        x, y = s * W * .19, Y(seat_u)
        m.loft([[(x - w, y + d, z), (x + w, y + d, z), (x + w, y + d + .1, z), (x - w, y + d + .1, z)]
                for w, d, z in ((.2, -.04, topz(seat_u) - .1), (.21, 0, topz(seat_u) + .14), (.15, .04, topz(seat_u) + .26))], "dark", "Interior")
        m.box((x, y + .09, min(topz(seat_u) + .35, H - .13)), (.18, .08, .13), "dark", "Interior")
    wy, wz = Y(cu + .09), topz(cu) + .03
    pts = [(-W * .2 + .17 * math.cos(t), wy, wz + .17 * math.sin(t)) for t in [math.pi * k / 16 for k in range(17)]]
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, .018, "gloss", "SteeringWheel", 8)

    # ---- front and rear faces (flat end caps of the body)
    fy, by = Y(0) - .002, Y(1) + .002
    hf, hr = half(0) * .93, half(1) * .93
    ft, fb = topz(0) - .015, bottom(0) + .015
    rt, rb = topz(1) - .015, bottom(1) + .015
    fh = ft - fb

    def plate(pts, y0, y1, color, role):
        m.loft([[(x, y0, z) for x, z in pts], [(x, y1, z) for x, z in pts]], color, role)

    def outline(pts, y, rad, color, role="Trim"):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            m.rod((a[0], y, a[1]), (b[0], y, b[1]), rad, color, role, 8)

    def mesh_bars(cx, cz_, w, h, y, color, nv, nh, rad=.006):
        for k in range(nh):
            z = cz_ - h / 2 + h * (k + .5) / nh
            m.rod((cx - w / 2, y, z), (cx + w / 2, y, z), rad, color, "Trim", 5)
        for k in range(nv):
            x = cx - w / 2 + w * (k + .5) / nv
            m.rod((x, y, cz_ - h / 2), (x, y, cz_ + h / 2), rad, color, "Trim", 5)

    g, lt = c["grille"], c["lights"]
    x0 = half(0) * .955  # half width of the flat part of the nose
    gw, gh = GRILLE.get(m.name, (hf, fh * .3))
    gw, gh = min(gw, 2 * x0 - .02), min(gh, fh - .03)
    if g == "none":
        gw = gh = 0
    gz = ft - gh / 2 - .02
    if g.startswith("kidney"):
        kw, kh = (gw - .03) / 2, gh
        kz = gz
        for s in (-1, 1):
            cx = s * (kw / 2 + .015)
            pts = [(cx - kw * .42, kz + kh / 2), (cx + kw * .42, kz + kh / 2), (cx + kw / 2, kz + kh * .2), (cx + kw * .4, kz - kh / 2),
                   (cx - kw * .4, kz - kh / 2), (cx - kw / 2, kz + kh * .2)]
            plate(pts, fy, fy - .02, "black", "Trim")
            outline(pts, fy - .024, .014, "chrome" if g == "kidney" else "gloss")
            mesh_bars(cx, kz, kw * .82, kh * .9, fy - .026, "gunmetal", 8, 0, .008)
    elif g in ("slats", "fullwidth"):
        pts = [(-gw / 2, gz + gh / 2), (gw / 2, gz + gh / 2), (gw / 2 - .02, gz - gh / 2), (-gw / 2 + .02, gz - gh / 2)]
        plate(pts, fy, fy - .016, "black", "Trim")
        outline(pts, fy - .02, .009, "chrome")
        mesh_bars(0, gz, gw * .97, gh, fy - .022, "steel", 3 if g == "slats" else 1, 6, .0045)
    elif g in ("hex", "frame", "pillars", "truck"):
        z = gz
        pts = [(-gw * .43, z + gh / 2), (gw * .43, z + gh / 2), (gw / 2, z + gh * .22), (gw * .38, z - gh / 2),
               (-gw * .38, z - gh / 2), (-gw / 2, z + gh * .22)]
        plate(pts, fy, fy - .022, "black", "Trim")
        outline(pts, fy - .028, .016, "chrome" if g in ("pillars", "truck", "frame") else "gloss")
        if g == "pillars":
            mesh_bars(0, z, gw * .86, gh * .88, fy - .03, "chrome", 15, 0, .009)
        elif g == "truck":
            mesh_bars(0, z, gw * .86, gh * .8, fy - .03, "chrome", 0, 5, .012)
            m.box((0, fy - .04, z + .02), (gw * .42, .02, gh * .22), "gloss", "Trim")
        else:
            mesh_bars(0, z, gw * .84, gh * .86, fy - .026, "gunmetal", 14, 6, .0038)
    elif g == "horseshoe":
        pts = [(gw / 2 * math.cos(t), gz - gh / 2 + gh * math.sin(t)) for t in [math.pi * k / 20 for k in range(21)]]
        plate(pts, fy, fy - .02, "black", "Trim")
        outline(pts, fy - .026, .024, "chrome")
        mesh_bars(0, gz - gh * .1, gw * .65, gh * .6, fy - .026, "gunmetal", 9, 7, .004)
    elif g == "intake" and gw:
        pts = [(-gw / 2, gz + gh / 2), (gw / 2, gz + gh / 2), (gw * .42, gz - gh / 2), (-gw * .42, gz - gh / 2)]
        plate(pts, fy, fy - .016, "black", "Trim")
        outline(pts, fy - .02, .01, "gloss")
        mesh_bars(0, gz, gw * .84, gh * .85, fy - .022, "dark", 10, 2, .004)
    # lower air intake, side inlets and splitter
    room = (ft - .02 - gh - .02) - (fb + .025)  # space left under the grille
    lw = 2 * x0 * (.92 if g in ("intake", "hex", "none") else .7)
    lh = min(fh * (.34 if g in ("intake", "none") else .24), room)
    if lh > .05:
        lz_ = fb + lh / 2 + .02
        plate([(-lw / 2, lz_ + lh / 2), (lw / 2, lz_ + lh / 2), (lw * .42, lz_ - lh / 2), (-lw * .42, lz_ - lh / 2)], fy, fy - .014, "black", "Trim")
        mesh_bars(0, lz_, lw * .84, lh * .9, fy - .018, "dark", 14, 3, .0045)
    inner, outer = max(gw / 2 + .06, x0 * .62), x0 + .05
    if (g in ("intake", "hex") or "splitter" in ex) and outer - inner > .09:
        for s in (-1, 1):
            pts = [(s * inner, fb + fh * .42), (s * outer, fb + fh * .5), (s * (outer - .03), fb + .03), (s * (inner + .05), fb + .05)]
            plate(pts, fy, fy - .018, "black", "Trim")
            outline(pts, fy - .022, .009, "gloss")
    if "splitter" in ex:
        plate([(-hf * .98, fb + .018), (hf * .98, fb + .018), (hf * .9, fb - .02), (-hf * .9, fb - .02)], fy + .05, fy - .09, "gloss", "Trim")
    if "chromebumper" in ex or "blackbumper" in ex:
        col = "chrome" if "chromebumper" in ex else "dark"
        for y0, hh, z in ((fy, half(0), fb + fh * .2), (by, half(1), rb + (rt - rb) * .25)):
            d = -1 if y0 < 0 else 1
            pts = [(-hh - .02, y0 - d * .22), (-hh * .93, y0 + d * .05), (-hh * .5, y0 + d * .075), (hh * .5, y0 + d * .075), (hh * .93, y0 + d * .05), (hh + .02, y0 - d * .22)]
            for (ax, ay), (bx, byy) in zip(pts, pts[1:]):
                m.rod((ax, ay, z), (bx, byy, z), .05, col, "Bumpers", 10)

    # ---- lights: patches that lie on the bodywork and wrap round the corners
    def contour(end, z):
        """Plan-view outline at height z, from where the flat face ends, going back along the side."""
        pts, dist = [], [0.0]
        for i in range(81):
            d = .9 * i / 80
            u = d / L if end == 0 else 1 - d / L
            zz = max(bottom(u) + .005, min(z, topz(u) - .012))
            pts.append((side_x(u, zz), Y(u), zz))
        for p, q in zip(pts, pts[1:]):
            dist.append(dist[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        return pts, dist

    def surface(end, a, z, side, off):
        """a < 0: across the face, a > 0: metres back round the corner."""
        pts, dist = contour(end, z)
        out = -1 if end == 0 else 1
        x0, y0, z0 = pts[0]
        if a <= 0:
            return Vector((side * (x0 + a), y0 + out * off, z0))
        i = next((k for k in range(1, len(dist)) if dist[k] >= a), len(dist) - 1)
        t = (a - dist[i - 1]) / max(1e-6, dist[i] - dist[i - 1])
        p, q = Vector(pts[i - 1]), Vector(pts[i])
        tx, ty = q.x - p.x, q.y - p.y
        n = math.hypot(tx, ty) or 1
        nx, ny = abs(ty) / n, out * abs(tx) / n
        at = p.lerp(q, t)
        return Vector((side * (at.x + nx * off), at.y + ny * off, at.z))

    def shaped(shape, end, keep):
        """Squeeze the part on the flat face so it stops short of the grille (keep = half width)."""
        room = max(.06, contour(end, shape[0][1])[0][0][0] - keep)
        widest = -min(a for a, _lo, _hi in shape)
        k = min(1.0, room / max(.01, widest))
        fine = []
        for (a0, l0, h0), (a1, l1, h1) in zip(shape, shape[1:]):
            n = max(2, int(abs(a1 - a0) / .03))
            for i in range(n):
                t = i / n
                fine.append((a0 + (a1 - a0) * t, l0 + (l1 - l0) * t, h0 + (h1 - h0) * t))
        fine.append(shape[-1])
        return [(a * k if a < 0 else a, lo, hi) for a, lo, hi in fine]

    def patch(end, shape, side, off, color, role, grow=0.0):
        secs = []
        first, last = shape[0][0], shape[-1][0]
        for a, lo, hi in shape:
            aa = a - grow if a == first else a + grow if a == last else a
            zs = [lo - grow + (hi - lo + 2 * grow) * j / 4 for j in range(5)]
            secs.append([surface(end, aa, zz, side, off) for zz in zs]
                        + [surface(end, aa, zz, side, -.012) for zz in reversed(zs)])
        m.loft(secs, color, role)

    def edge(end, shape, side, which, inset, off, rad, color, role, part=(0.0, 1.0)):
        n = len(shape) - 1
        pts = [surface(end, a, lo + inset if which == "low" else hi - inset if which == "high" else lo + (hi - lo) * inset, side, off)
               for a, lo, hi in shape[int(n * part[0]):int(n * part[1]) + 1]]
        for p, q in zip(pts, pts[1:]):
            if (q - p).length > 1e-4:
                m.rod(p, q, rad, color, role, 6)

    def lens(end, a, z, side, rad):
        p, q = surface(end, a, z, side, .006), surface(end, a, z, side, .024)
        m.rod(p, q, rad, "chrome", "Trim", 14)
        m.rod(q, surface(end, a, z, side, .032), rad * .7, "lamp", "Headlights", 14, rad * .35)

    grille_half = gw / 2 if gw else .18
    keep = grille_half + .04
    lz = ft - fh * .2
    REL = {
        "swept": [(-.42, -.03, .022), (-.22, -.058, .045), (0, -.055, .075), (.17, -.012, .092), (.34, .045, .085)],
        "oval": [(-.34, -.035, .035), (-.24, -.078, .072), (0, -.075, .09), (.13, -.045, .088), (.26, .025, .06)],
        "rect": [(-.36, -.07, .068), (0, -.072, .072), (.15, -.06, .07)],
        "twin": [(-.38, -.062, .06), (-.1, -.07, .07), (.04, -.06, .068), (.14, -.035, .06)],
        "quad": [(-.36, -.04, .032), (0, -.045, .045), (.18, -.02, .055)],
        "split": [(-.48, -.012, .028), (0, -.008, .045), (.3, .018, .05)],
    }
    for side in (-1, 1):
        if lt in REL:
            shp = shaped([(a * 2.0 if a > 0 else a, lz + lo * 1.25, lz + hi * 1.25) for a, lo, hi in REL[lt]], 0, keep)
            patch(0, shp, side, .007, "chrome" if lt in ("rect", "twin", "oval") else "dark", "Trim", .012)
            patch(0, shp, side, .012, "gloss", "Headlights")
            lo_a, hi_a = shp[0][0], shp[-1][0]
            zc = lambda a: interp([(p, (lo + hi) / 2) for p, lo, hi in shp], a)
            if lt == "split":
                edge(0, shp, side, "mid", .55, .02, .012, "lamp", "Headlights")
                low = shaped([(-.16, lz - .27, lz - .1), (0, lz - .28, lz - .09), (.12, lz - .25, lz - .1)], 0, keep)
                patch(0, low, side, .007, "chrome", "Trim", .012)
                patch(0, low, side, .012, "gloss", "Headlights")
                for dz in (.04, -.03):
                    lens(0, -.02, lz - .18 + dz, side, .032)
            else:
                size = {"swept": .03, "oval": .044, "rect": .048, "twin": .05, "quad": .022}[lt]
                spots = {"swept": (.3, .52), "oval": (.3, .64), "rect": (.3, .62), "twin": (.28, .66), "quad": (.2, .38, .56, .74)}[lt]
                for f in spots:
                    a = lo_a + (hi_a - lo_a) * f
                    lens(0, a, zc(a), side, size)
                edge(0, shp, side, "low" if lt in ("swept", "twin", "quad") else "high", .012, .02, .007, "lamp", "Headlights", (.05, .95))
                if lt in ("swept", "oval"):
                    edge(0, shp, side, "mid", .5, .02, .012, "amberlens", "Headlights", (.82, .97))
        elif lt == "round":
            x = side * max(keep + .1, half(0) - .1)
            m.rod((x, fy + .05, lz), (x, fy - .022, lz), .105, "chrome", "Trim", 24)
            m.rod((x, fy - .02, lz), (x, fy - .04, lz), .082, "lamp", "Headlights", 24, .05)
            shp = shaped([(-.06, lz - .17, lz - .12), (0, lz - .17, lz - .12), (.14, lz - .165, lz - .12)], 0, keep)
            patch(0, shp, side, .012, "amberlens", "Headlights")
        elif lt == "popup":
            u = .09
            x = side * half(0) * .72
            lid = [(x - .17, Y(u - .032), topz(u - .032) + .034), (x + .17, Y(u - .032), topz(u - .032) + .034),
                   (x + .17, Y(u + .032), topz(u + .032) + .034), (x - .17, Y(u + .032), topz(u + .032) + .034)]
            for p, q in zip(lid, lid[1:] + lid[:1]):
                m.rod(p, q, .006, "gloss", "Trim", 6)
            shp = shaped([(-.26, fb + fh * .5, fb + fh * .62), (0, fb + fh * .5, fb + fh * .64), (.2, fb + fh * .52, fb + fh * .64)], 0, keep)
            patch(0, shp, side, .012, "amberlens", "Headlights")
            edge(0, shp, side, "mid", .5, .02, .012, "lamp", "Headlights", (0, .55))
        # front bumper lip follows the same corner
        x0 = contour(0, fb + .03)[0][0][0]
        lip = [(-x0, fb + .005, fb + .055), (-x0 / 2, fb + .005, fb + .055), (0, fb + .01, fb + .06), (.2, fb + .02, fb + .07), (.34, fb + .04, fb + .08)]
        patch(0, shaped(lip, 0, 0), side, .01, "gloss", "Trim")
    if lt == "ledbar":
        for side in (-1, 1):
            x0 = contour(0, ft - .03)[0][0][0]
            patch(0, shaped([(-x0, ft - .05, ft - .02), (0, ft - .05, ft - .02), (.3, ft - .045, ft - .02)], 0, 0), side, .012, "lamp", "Headlights")

    tl = c["tail"]
    z = rt - (rt - rb) * .22
    TAIL = {
        "bar": [(-.42, -.018, .03), (-.2, -.048, .052), (0, -.052, .06), (.15, -.028, .062), (.3, .012, .055)],
        "rect": [(-.34, -.072, .07), (0, -.072, .07), (.14, -.062, .068)],
        "vertical": [(-.1, -.22, .1), (0, -.23, .11), (.11, -.2, .1)],
    }
    for s in (-1, 1):
        x = s * max(.2, half(1) * .72)
        if tl in TAIL:
            shp = shaped([(a * 1.8 if a > 0 and tl != "vertical" else a, z + lo * 1.2, z + hi * 1.2) for a, lo, hi in TAIL[tl]], 1, hr * .3)
            patch(1, shp, s, .007, "gloss", "Taillights", .012)
            patch(1, shp, s, .012, "lensred", "Taillights")
            if tl == "vertical":
                for f in (.18, .5, .82):
                    edge(1, shp, s, "mid", f, .02, .009, "red", "Taillights", (.1, .9))
            else:
                edge(1, shp, s, "mid", .68, .02, .009, "red", "Taillights", (.06, .96))
                edge(1, shp, s, "mid", .3, .019, .006, "pearl", "Taillights", (.05, .4))
        elif tl == "round":
            for dx in (-.11, .11):
                m.rod((x + dx, by - .01, z), (x + dx, by + .022, z), .085, "gloss", "Taillights", 24)
                m.rod((x + dx, by + .018, z), (x + dx, by + .032, z), .068, "lensred", "Taillights", 24, .05)
                m.rod((x + dx, by + .03, z), (x + dx, by + .036, z), .022, "red", "Taillights", 12)
        ex_z = rb + .07
        m.rod((s * hr * .55, by - .06, ex_z), (s * hr * .55, by + .045, ex_z), .058, "chrome", "Exhaust", 20)
        m.rod((s * hr * .55, by + .035, ex_z), (s * hr * .55, by + .047, ex_z), .042, "black", "Exhaust", 20)
    if tl == "bar":
        m.box((0, by + .01, z + .012), (max(.1, hr * .6), .016, .022), "lensred", "Taillights")
    plate([(-hr * .92, rb + .16), (hr * .92, rb + .16), (hr * .78, rb), (-hr * .78, rb)], by, by + .016, "gloss", "Trim")
    for k in (-2, -1, 1, 2):
        m.box((k * hr * .16, by + .02, rb + .06), (.022, .05, .1), "dark", "Trim")
    for y, zz, name in ((fy - .046, fb + fh * .34, "PlateFront"), (by + .03, rb + (rt - rb) * .45, "PlateRear")):
        d = -1 if y < 0 else 1
        m.box((0, y - d * .008, zz), (.54, .012, .135), "gloss", "Trim")
        m.box((0, y, zz), (.5, .012, .11), "white", name)

    # ---- shut lines, handles, mirrors
    def surface_line(pts_uz, rad=.0055, color="black", role="Trim"):
        for s in (-1, 1):
            p = [(s * (side_x(u, zz) + .001), Y(u), zz) for u, zz in pts_uz]
            for a, b in zip(p, p[1:]):
                m.rod(a, b, rad, color, role, 4)

    door_us = [cu + .025, c["pillars"][0] if c["pillars"] else (cu + ru) / 2 + .05]
    if c["doors"] == 4:
        door_us.append(min(ru - .035, door_us[1] + (door_us[1] - door_us[0])))
    low = ground + .12
    for u in door_us:
        zt = topz(u) - .012
        zb = max(low, bottom(u) + .04)
        surface_line([(u, zb + (zt - zb) * k / 8) for k in range(9)])
    front_u, back_u = door_us[0], door_us[-1]
    sill = [(front_u + (min(back_u, wheels[1] - (ra + .05) / L) - front_u) * k / 10, low) for k in range(11)]
    surface_line(sill)
    for u in door_us[1:]:
        hu = u - .05
        zz = topz(hu) - .15
        for s in (-1, 1):
            x = s * side_x(hu, zz)
            m.rod((x + s * .012, Y(hu) - .07, zz), (x + s * .012, Y(hu) + .07, zz), .014,
                  "chrome" if L > 4.4 or c["rim"] == "chrome" else "gloss", "Handles", 10)
            m.box((x - s * .004, Y(hu), zz), (.014, .19, .05), "gloss", "Trim")
    a, b = wheels[0] + (ra + .02) / L, wheels[1] - (ra + .02) / L
    for s in (-1, 1):
        m.loft([[(s * (half(u) - .06), Y(u), ground - .01), (s * (half(u) + .006), Y(u), ground + .005),
                 (s * (side_x(u, ground + .09) + .006), Y(u), ground + .09), (s * (half(u) - .06), Y(u), ground + .09)]
                for u in [a + (b - a) * k / 12 for k in range(13)]], "gloss", "Skirts")
        big = "bigmirrors" in ex
        mu = cu + .045
        mz = topz(mu) + .09
        x0, x1 = s * half(mu) * .9, s * (half(mu) + (.2 if big else .1))
        m.rod((x0, Y(mu), mz - .07), (x1, Y(mu), mz - .01), .022, "gloss", "Mirrors", 10)
        hh = .26 if big else .12
        secs = []
        for dy, k in ((-.07, .45), (-.045, .85), (.0, 1.0), (.05, .97)):
            secs.append([(x1 + s * .12 * k * math.cos(t), Y(mu) + dy, mz + .025 + hh / 2 * k * math.sin(t))
                         for t in [2 * math.pi * i / 16 for i in range(16)]])
        m.loft(secs, "chrome" if big else paint, "Mirrors" if big else "Paint")
        m.box((x1, Y(mu) + .052, mz + .025), (.19, .006, hh * .75), "smoke", "Mirrors")
        if "intakes" in ex:
            u = wheels[1] - (ra + .2) / L
            zz = topz(u) - .24
            xx = s * (side_x(u, zz) + .002)
            m.loft([[(xx - s * .03, Y(u) + dy, zz + dz), (xx, Y(u) + dy, zz + dz)] + [(xx, Y(u) + dy, zz - dz), (xx - s * .03, Y(u) + dy, zz - dz)]
                    for dy, dz in ((-.2, .02), (.0, .09), (.14, .13))], "black", "Vents")
        if "sidescoop" in ex or "sidevents" in ex:
            u = wheels[0] + (ra + .13) / L if "sidevents" in ex else wheels[1] - (ra + .22) / L
            zz = topz(u) - .27
            for k in range(3):
                yy = Y(u) + k * .055
                m.rod((s * (side_x(u, zz - .08) + .004), yy - .03, zz - .09), (s * (side_x(u, zz + .08) + .004), yy + .03, zz + .09), .013, "gloss", "Vents", 8)
    if "cline" in ex:
        surface_line([(.585 + .085 * math.sin(t), .56 + .33 * math.cos(t)) for t in [math.pi * k / 16 for k in range(17)]], .022, "chrome")
    if "twotone" in ex and "Hachi" in c["name"]:
        for k in range(10):
            surface_line([(a + (b - a) * i / 12, ground + .1 + k * .022) for i in range(13)], .014, "black")
    if "steps" in ex:
        for s in (-1, 1):
            m.rod((s * (W / 2 + .03), Y(a), ground - .02), (s * (W / 2 + .03), Y(b), ground - .02), .06, "gloss", "Steps", 12)
    if "rails" in ex:
        for s in (-1, 1):
            pts = [(s * cab_pts(u)[2][0] * .93, Y(u), roofz(u) + .055) for u in [rf + .02 + (rr - rf - .03) * k / 10 for k in range(11)]]
            for p, q in zip(pts, pts[1:]):
                m.rod(p, q, .022, "titanium", "RoofRails", 8)
            for p in (pts[0], pts[5], pts[-1]):
                m.rod((p[0], p[1], p[2] - .07), p, .02, "titanium", "RoofRails", 8)

    # ---- hood, boot and extras
    def on_top(u0, u1, w, color, role, x=0.0, lift=.04):
        uu = [u0 + (u1 - u0) * k / 16 for k in range(17)]
        m.loft([[(x - w / 2, Y(u), topz(u) + lift - .014), (x + w / 2, Y(u), topz(u) + lift - .014),
                 (x + w / 2, Y(u), topz(u) + lift), (x - w / 2, Y(u), topz(u) + lift)] for u in uu], color, role)

    for s in (-1, 1):  # bonnet shut lines
        uu = [.035 + (cu - .05) * k / 14 for k in range(15)]
        p = [(s * half(u) * .8, Y(u), topz(u) + .022) for u in uu]
        for q, w in zip(p, p[1:]):
            m.rod(q, w, .005, "black", "Trim", 5)
    surface_line([(.012 + (wheels[0] - .012) * 0 + k * .001, topz(k * .001 + .012) - .02) for k in range(2)])
    if "blackhood" in ex:
        on_top(.05, cu - .015, W * .5, "carbon", "Hood")
    if "stripe" in ex:
        for x in (-.16, .16):
            on_top(.02, cu - .008, .14, "pearl", "Stripes", x)
    if "rearvents" in ex:
        for k in range(6):
            on_top(.855 + k * .019, .862 + k * .019, W * .52, "black", "Vents")
    if "bed" in ex:
        on_top(ru + .03, .96, W * .8, "black", "Bed", lift=.042)
        for s in (-1, 1):
            m.rod((s * (W / 2 - .1), Y(ru + .02), topz(ru) + .07), (s * (W / 2 - .1), Y(.965), topz(.965) + .07), .045, "gloss", "Bed", 10)
    if "cablights" in ex:
        for k in (-2, -1, 0, 1, 2):
            m.box((k * .24, Y(rf + .012), roofz(rf + .012) + .045), (.08, .05, .035), "amberlens", "CabLights")
    if "roofscoop" in ex:
        u0 = (rf + rr) / 2 - .02
        m.loft([[(-w, Y(u), roofz(u) + .01), (w, Y(u), roofz(u) + .01), (w * .7, Y(u), roofz(u) + h), (-w * .7, Y(u), roofz(u) + h)]
                for u, w, h in ((u0, .12, .1), (u0 + .05, .15, .085), (u0 + .14, .1, .03))], "gloss", "Vents")
    if L > 4.2 and c["name"][:4] in ("Bava", "Ring", "Volt") and "beetle" not in ex:
        u = rr - .025
        m.loft([[(-w, Y(uu), roofz(uu)), (0, Y(uu), roofz(uu) + h), (w, Y(uu), roofz(uu))]
                for uu, w, h in ((u - .035, .01, .02), (u, .03, .08), (u + .014, .035, .105))], "gloss", "Antenna")

    def blade(y, z, width, chord, color, role):
        m.loft([[(x, y - chord / 2, z - .012 + d), (x, y - chord * .2, z + .022 + d), (x, y + chord / 2, z + .012 + d), (x, y, z - .018 + d)]
                for x, d in ((-width / 2, -.012), (-width * .25, 0), (width * .25, 0), (width / 2, -.012))], color, role)

    sp = c["spoiler"]
    if sp == "lip":
        blade(Y(.972), topz(.972) + .045, half(.97) * 1.75, .12, paint, "Paint")
    elif sp == "roof":
        u = min(rr + .02, .93)
        blade(Y(u), roofz(u) + .025, cab_pts(u)[2][0] * 1.8, .24, paint, "Paint")
    elif sp in ("wing", "pedestal", "f40", "hoop"):
        h = {"wing": .23, "pedestal": .13, "f40": .29, "hoop": .25}[sp]
        z = topz(.95) + h
        col, role = ("gloss", "Spoiler") if "Sciabola" in c["name"] else (paint, "Paint")
        blade(Y(.96), z, W * (.92 if sp == "f40" else .84), .27, col, role)
        for s in (-1, 1):
            px = s * W * (.43 if sp in ("f40", "hoop") else .28)
            m.loft([[(px - .022, Y(u0), zz), (px + .022, Y(u0), zz), (px + .022, Y(u1), zz), (px - .022, Y(u1), zz)]
                    for u0, u1, zz in ((.915 if sp == "f40" else .93, .985, topz(.95) - .02), (.945, .982, z))], col, role)
    return m
