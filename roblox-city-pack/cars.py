"""Cars. Front faces -Y. Sizes are in metres and scaled by 4 into studs.

Body panels that change colour are all called Paint_<colour>.
"""
import math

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
    car("Bubo750", "Zastava 750 Fico (1962)", 3.2, 1.38, 1.37, 2.0, .55, .27, "red", .72, .28, .9, .38, .66, .80, .95, .7,
        lights="round", grille="none", tail="round", rim="chrome", spokes=0, doors=2, nose=.22, rear=.15, extra=("chromebumper", "rearvents")),
    car("Stallion64", "Ford Mustang (1964)", 4.6, 1.73, 1.30, 2.74, .85, .33, "red", .76, .45, .9, .54, .70, .80, .9, .82,
        lights="round", grille="slats", tail="vertical", rim="chrome", spokes=8, doors=2, pillars=(), cq=.72, extra=("chromebumper", "sidescoop")),
    car("Marauder68", "Dodge Charger R/T (1968)", 5.28, 1.95, 1.35, 2.97, 1.0, .35, "black", .80, .43, .93, .52, .68, .83, .9, .85,
        lights="hidden", grille="fullwidth", tail="bar", rim="chrome", spokes=5, doors=2, pillars=(), cq=.72, nose=.04, extra=("stripe", "chromebumper")),
    car("Rabbit1", "VW Golf Mk1 (1974)", 3.7, 1.61, 1.39, 2.4, .65, .29, "yellow", .74, .27, .88, .39, .84, .96, .9, .86,
        lights="round", grille="slats", spokes=4, doors=2, pillars=(.60,), nose=.05, extra=("blackbumper",)),
    car("Sciabola", "Lamborghini Countach (1974)", 4.14, 2.0, 1.07, 2.45, .95, .32, "white", .48, .30, .72, .50, .63, .76, .82, .76,
        lights="popup", grille="none", tail="bar", spokes=6, spoiler="wing", doors=2, pillars=(), cq=.66, extra=("intakes",)),
    car("Taiga", "Lada Niva (1977)", 3.72, 1.68, 1.64, 2.2, .65, .36, "olive", .92, .28, 1.08, .36, .90, .97, 1.05, .98,
        lights="round", grille="slats", spokes=0, doors=2, pillars=(.62,), nose=.05, extra=("blackbumper", "flares", "rails")),
    car("Jugo45", "Yugo 45 (1980)", 3.49, 1.54, 1.39, 2.15, .68, .27, "skyblue", .72, .27, .88, .40, .80, .97, .9, .85,
        lights="rect", grille="slats", spokes=0, doors=2, pillars=(.60,), nose=.05, extra=("blackbumper",)),
    car("Hachi86", "Toyota AE86 (1983)", 4.2, 1.63, 1.34, 2.4, .8, .29, "white", .62, .34, .85, .46, .70, .90, .9, .84,
        lights="popup", grille="slats", spokes=8, spoiler="lip", doors=2, pillars=(.63,), extra=("twotone",)),
    car("Bavar E3", "BMW M3 E30 (1986)", 4.35, 1.68, 1.37, 2.56, .75, .31, "white", .72, .34, .9, .45, .68, .79, .98, .92,
        lights="twin", grille="kidney", spokes=12, spoiler="pedestal", doors=2, pillars=(.60,), nose=.05, extra=("flares", "blackbumper")),
    car("Cavallo F4", "Ferrari F40 (1987)", 4.36, 1.97, 1.12, 2.45, 1.05, .33, "red", .52, .34, .76, .47, .60, .80, .84, .78,
        lights="popup", grille="intake", tail="round", spokes=5, spoiler="f40", doors=2, pillars=(), cq=.63, extra=("intakes", "rearvents")),
    car("Apex F1", "McLaren F1 (1992)", 4.29, 1.82, 1.14, 2.72, .9, .33, "silver", .50, .28, .74, .43, .60, .80, .82, .74,
        lights="oval", grille="intake", tail="round", spoiler="lip", doors=2, pillars=(), cq=.62, extra=("intakes", "roofscoop")),
    car("Shogun Mk4", "Toyota Supra Mk4 (1993)", 4.51, 1.81, 1.27, 2.55, .95, .33, "orange", .62, .40, .84, .52, .66, .84, .9, .82,
        lights="oval", grille="intake", tail="round", spoiler="hoop", doors=2, pillars=(), cq=.68),
    car("Kaiju R4", "Nissan Skyline GT-R R34 (1999)", 4.6, 1.79, 1.36, 2.67, .9, .33, "blue", .70, .37, .92, .48, .66, .78, 1.0, .95,
        lights="rect", grille="intake", tail="round", spokes=6, rim="gunmetal", spoiler="wing", doors=2, pillars=(.62,), extra=("flares",)),
    car("Sovereign V", "Bugatti Veyron (2005)", 4.46, 2.0, 1.2, 2.71, .95, .36, "navy", .55, .32, .80, .45, .60, .76, .9, .8,
        lights="oval", grille="horseshoe", tail="bar", spokes=10, doors=2, pillars=(), cq=.62, extra=("twotone", "intakes", "roofscoop")),
    car("Kaiju R5", "Nissan GT-R R35 (2007)", 4.67, 1.9, 1.37, 2.78, .95, .36, "silver", .70, .37, .94, .50, .66, .83, 1.02, .98,
        lights="swept", grille="hex", tail="round", spokes=7, rim="dark", spoiler="wing", doors=2, pillars=(), cq=.68, extra=("sidevents",)),
    car("Volt S", "Tesla Model S (2012)", 4.98, 1.96, 1.44, 2.96, .95, .36, "white", .68, .30, .95, .45, .62, .85, 1.04, .98,
        lights="swept", grille="none", tail="bar", spokes=10, pillars=(.52,), cq=.73),
    car("Sovereign C", "Bugatti Chiron (2016)", 4.54, 2.04, 1.21, 2.71, .98, .37, "blue", .56, .33, .80, .46, .60, .78, .9, .82,
        lights="quad", grille="horseshoe", tail="bar", spokes=10, rim="dark", doors=2, pillars=(), cq=.62, extra=("cline", "intakes")),
    car("Rally GRY", "Toyota GR Yaris (2020)", 3.99, 1.8, 1.45, 2.56, .8, .33, "white", .72, .29, .96, .43, .72, .95, 1.05, .9,
        lights="swept", grille="hex", spokes=10, rim="dark", spoiler="roof", doors=2, pillars=(.60,), extra=("flares", "blackroof")),
    car("Polygon Truck", "Tesla Cybertruck (2023)", 5.68, 2.03, 1.79, 3.63, .95, .43, "steel", .98, .20, 1.2, .43, .43, .66, 1.3, 1.12,
        lights="ledbar", grille="none", tail="bar", spokes=6, rim="dark", pillars=(.44,), nose=0, rear=0, extra=("angular", "flares")),
    # ---- from the photos
    car("Ringen Q9", "Audi Q9 (photo)", 5.2, 2.0, 1.79, 3.1, .95, .41, "navy", .98, .30, 1.18, .40, .86, .95, 1.16, 1.05,
        lights="split", grille="pillars", tail="bar", spokes=10, pillars=(.54, .72), nose=.05, extra=("rails", "flares")),
    car("Ringen RS", "Audi RS3 Sportback (photo)", 4.39, 1.85, 1.44, 2.63, .9, .34, "red", .72, .31, .97, .45, .74, .94, 1.05, .92,
        lights="swept", grille="hex", tail="bar", spokes=10, rim="dark", spoiler="roof", pillars=(.54, .72)),
    car("Ringen Coupe", "Audi A5 (photo)", 4.63, 1.85, 1.37, 2.75, .85, .34, "black", .70, .35, .93, .49, .66, .83, 1.0, .94,
        lights="swept", grille="frame", spokes=5, doors=2, pillars=(), cq=.70),
    car("Ringen One", "Audi A1 Sportback (photo)", 3.95, 1.75, 1.42, 2.47, .82, .32, "silver", .72, .28, .96, .43, .76, .95, 1.02, .9,
        lights="swept", grille="frame", spokes=10, pillars=(.54, .73)),
    car("Bavar M3", "BMW M3 G80 (photo)", 4.8, 1.9, 1.44, 2.86, .85, .35, "red", .74, .36, .97, .49, .66, .80, 1.05, 1.0,
        lights="swept", grille="kidney_tall", tail="bar", spokes=14, rim="gold", spoiler="lip", pillars=(.60,), extra=("flares", "blackroof", "sidevents", "splitter")),
    car("Bavar M8", "BMW M8 Gran Coupe (photo)", 5.1, 1.94, 1.42, 3.03, .95, .36, "steel", .68, .37, .95, .50, .64, .84, 1.03, .96,
        lights="swept", grille="kidney_wide", tail="bar", spokes=14, rim="black", spoiler="lip", pillars=(.57,), cq=.74, extra=("blackhood", "blackroof", "sidevents", "splitter")),
    car("Bavar 5", "BMW 5 Series F10 (photo)", 4.9, 1.86, 1.46, 2.97, .85, .34, "white", .72, .34, .97, .47, .66, .80, 1.07, 1.02,
        lights="swept", grille="kidney", spokes=10, pillars=(.56,), cq=.73),
    car("Volks Sedan", "VW Passat B6 (photo)", 4.77, 1.82, 1.47, 2.71, .95, .32, "steel", .72, .31, .98, .44, .66, .80, 1.08, 1.02,
        lights="oval", grille="slats", spokes=7, pillars=(.55,), cq=.73),
    car("Volks Bug", "VW New Beetle (photo)", 4.1, 1.72, 1.5, 2.51, .85, .32, "silver", .62, .28, .94, .42, .62, .90, .95, .68,
        lights="round", grille="none", tail="round", spokes=6, doors=2, pillars=(.62,), nose=.22, rear=.18, extra=("flares", "beetle")),
    car("Volks G4", "VW Golf Mk4 (photo)", 4.15, 1.74, 1.44, 2.51, .85, .32, "silver", .70, .30, .95, .43, .77, .95, 1.0, .92,
        lights="oval", grille="slats", spokes=15, doors=2, pillars=(.62,)),
    car("Skala Kombi", "Skoda Octavia RS Combi (photo)", 4.57, 1.77, 1.47, 2.58, .92, .33, "blue", .70, .30, .96, .43, .84, .97, 1.02, .94,
        lights="oval", grille="slats", spokes=10, spoiler="roof", pillars=(.53, .72), extra=("rails",)),
    car("Bighorn 15", "Ram 1500 (photo)", 5.9, 2.08, 1.97, 3.7, 1.0, .43, "black", 1.18, .26, 1.38, .34, .60, .62, 1.3, 1.3,
        lights="split", grille="truck", tail="vertical", spokes=6, rim="dark", pillars=(.49,), nose=.03, rear=0, extra=("bed", "flares", "steps")),
    car("Bighorn 25 HD", "Ram 2500 (photo)", 6.3, 2.12, 2.05, 3.9, 1.05, .46, "red", 1.25, .26, 1.45, .34, .60, .62, 1.38, 1.38,
        lights="split", grille="truck", tail="vertical", spokes=8, rim="chrome", pillars=(.48,), nose=.03, rear=0, extra=("bed", "steps", "cablights", "bigmirrors")),
]


def interp(line, u):
    if u <= line[0][0]:
        return line[0][1]
    for (a, za), (b, zb) in zip(line, line[1:]):
        if u <= b:
            return za + (zb - za) * (u - a) / (b - a) if b > a else zb
    return line[-1][1]


def build_car(c):
    m = Model(c["name"].replace(" ", ""), scale=4)
    L, W, H, r, ex, paint = c["L"], c["W"], c["H"], c["r"], c["extra"], c["paint"]
    cu, cz, rf, rr, ru, rz, nz, tz = (c[k] for k in ("cu", "cz", "rf", "rr", "ru", "rz", "nz", "tz"))
    angular = "angular" in ex
    Y = lambda u: -L / 2 + u * L
    wheels = [c["fo"] / L, (c["fo"] + c["wb"]) / L]
    top = [(0, nz)] + ([] if angular else [(.03, nz + .07), (.10, nz + .11)]) + [(cu, cz), (ru, rz), (1, tz)]
    if "beetle" in ex:
        top = [(0, .52), (.05, .66), (.14, .80), (cu, cz), (ru, rz), (.96, .82), (1, .62)]

    def half(u):
        k = 1 - c["nose"] * max(0, (.14 - u) / .14) ** 2 - c["rear"] * max(0, (u - .86) / .14) ** 2
        return W / 2 * k

    ground = .36 if H > 1.6 else .17
    ra = r + .07

    def bottom(u):
        z = ground
        for wu in wheels:
            dy = (u - wu) * L
            if abs(dy) < ra:
                z = max(z, r + math.sqrt(ra * ra - dy * dy))
        return min(z, interp(top, u) - .1)

    stations = {0.0, 1.0} | {u for u, _z in top} | {i / 40 for i in range(41)}
    for wu in wheels:
        stations |= {wu + ra * math.cos(math.pi * k / 12) / L for k in range(13)}
        stations |= {wu - (ra + .005) / L, wu + (ra + .005) / L}
    stations = sorted(u for u in stations if 0 <= u <= 1)

    def section(u):
        h, zt, zb, y = half(u), interp(top, u), bottom(u), Y(u)
        e = min(.12, (zt - zb) * .3)
        half_pts = [(.93 * h, zb), (h, zb + e), (h, zt - e * 1.2), (.94 * h, zt - .015), (.6 * h, zt + .015)]
        left = [(-x, y, z) for x, z in half_pts]
        right = [(x, y, z) for x, z in reversed(half_pts)]
        return left + right

    m.loft([section(u) for u in stations], paint, "Paint")
    # underbody so you cannot see through the wheel arches
    m.box((0, 0, (ground + r + .1) / 2), (W - .7, L * .9, r + .1 - ground), "black", "Chassis")

    # ---- cabin
    if "beetle" in ex:
        cab = [(cu, cz), (.36, 1.33), (rf, H - .04), (.52, H), (rr, H - .02), (.74, 1.36), (.83, 1.16), (ru, rz)]
        ri, rj = 2, 4
    elif angular:
        cab = [(cu, cz), (rf, H), (ru, rz)]
        ri, rj = 1, 1
    else:
        cab = [(cu, cz), (rf, H - .03), ((rf + rr) / 2, H), (rr, H - .035), (ru, rz)]
        ri, rj = 1, 3
    cab_top = [(u, z) for u, z in cab]

    def corner(u, z, side):
        belt = interp(top, u)
        f = max(0, min(1, (z - belt) / max(.1, H - belt)))
        return (side * half(u) * (.93 - .2 * f), Y(u), z)

    def base(u, side):
        return (side * half(u) * .93, Y(u), interp(top, u) - .02)

    m.loft([[base(u, -1), corner(u, z, -1), corner(u, z, 1), base(u, 1)] for u, z in cab], "glass", "Windows", caps=False)
    roofcol = "black" if "blackroof" in ex or "twotone" in ex and "Sovereign" in c["name"] else paint
    if rj > ri:
        secs = []
        for u, z in cab_top[ri:rj + 1]:
            x = corner(u, z, 1)[0]
            secs.append([(-x - .02, Y(u), z - .025), (-x * .85, Y(u), z + .035), (x * .85, Y(u), z + .035), (x + .02, Y(u), z - .025)])
        m.loft(secs, roofcol, "Paint" if roofcol == paint else "Roof")
    pcol, prole = paint, "Paint"
    for s in (-1, 1):
        for i in range(len(cab) - 1):  # frame along the top edge of the side glass
            m.rod(corner(*cab[i], s), corner(*cab[i + 1], s), .035, pcol, prole, 6)
        m.rod(base(cu, s), base(ru, s), .022, "chrome" if L > 4.5 else "black", "Trim", 6)
        for pu in c["pillars"]:
            z = interp(cab_top, pu)
            m.rod(base(pu, s), corner(pu, z, s), .045, "black", "Trim", 6)
        if c["cq"]:  # solid rear pillar
            cq = c["cq"]
            pts = [base(cq, s), corner(cq, interp(cab_top, cq), s)]
            pts += [corner(u, z, s) for u, z in cab_top if u > cq]
            pts.append(base(ru, s))
            out = [(x + s * .012, y, z) for x, y, z in pts]
            m.loft([pts, out], pcol, prole)
    m.rod(corner(cu, cz, -1), corner(cu, cz, 1), .03, "black", "Trim", 6)
    for s in (-1, 1):  # wipers, seats
        a = (s * .05, Y(cu) - .02, cz + .03)
        m.rod(a, (s * .45, Y(cu + .03), interp(cab_top, cu + .03) + .02), .012, "black", "Trim", 5)
        sy = Y(min(rf + .06, rr))
        m.box((s * W * .2, sy, interp(top, rf) + .12), (.36, .12, .4), "dark", "Interior", ("X", -10))
        m.box((s * W * .2, sy + .04, interp(top, rf) + .38), (.2, .08, .14), "dark", "Interior")
    wy = Y(cu + .07)
    pts = [(-W * .2 + .16 * math.cos(t), wy, interp(top, cu) + .02 + .16 * math.sin(t))
           for t in [math.pi * k / 8 for k in range(9)]]
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, .02, "black", "SteeringWheel", 6)

    # ---- wheels
    tw = .3 if H > 1.6 else .26
    for i, wu in enumerate(wheels):
        for s, side in ((-1, "R"), (1, "L")):
            role = f"Wheel{'F' if i == 0 else 'R'}{side}"
            y, x0 = Y(wu), s * (W / 2 - tw - .01)
            x1 = s * (W / 2 - .01)
            m.rod((x0, y, r), (x1, y, r), r, "rubber", role, 24)
            m.rod((x1, y, r), (x1 + s * .012, y, r), r * .72, c["rim"], role, 24)
            m.rod((x1 + s * .012, y, r), (x1 + s * .016, y, r), r * .62, "black" if c["spokes"] else c["rim"], role, 24)
            n = c["spokes"]
            for k in range(n):
                t = 2 * math.pi * k / n
                m.box((x1 + s * .028, y + math.cos(t) * r * .34, r + math.sin(t) * r * .34),
                      (.02, r * .62, r * (.62 / max(4, n)) * 1.1), c["rim"], role, ("X", math.degrees(t)))
            if n == 0:
                for k in range(8):
                    t = 2 * math.pi * k / 8
                    m.rod((x1 + s * .01, y + math.cos(t) * r * .42, r + math.sin(t) * r * .42),
                          (x1 + s * .022, y + math.cos(t) * r * .42, r + math.sin(t) * r * .42), r * .07, "black", role, 8)
            m.rod((x1 + s * .02, y, r), (x1 + s * .05, y, r), r * .15, "chrome", role, 10)
            arch = "black" if "flares" in ex and (H > 1.55 or "Rally" in c["name"]) else paint
            if "flares" in ex:
                pts = [(s * (half(wu) + .01), y + (ra + .03) * math.cos(t), r + (ra + .03) * math.sin(t))
                       for t in [math.pi * k / 10 for k in range(11)]]
                for a, b in zip(pts, pts[1:]):
                    m.rod(a, b, .05, arch, "Paint" if arch == paint else "Trim", 6)

    # ---- front
    fy, hf = Y(0), half(0)
    g = c["grille"]
    lz = nz - .12

    def face(x, z, w, h, color, role="Trim", depth=.03, off=0.0, ry=None):
        m.box((x, (ry if ry is not None else fy) - off, z), (w, depth, h), color, role)

    if g.startswith("kidney"):
        kw, kh = {"kidney": (.24, .17), "kidney_tall": (.26, .42), "kidney_wide": (.36, .2)}[g]
        kz = lz - (.14 if g == "kidney_tall" else .02)
        for s in (-1, 1):
            face(s * (kw / 2 + .02), kz, kw, kh, "chrome" if g == "kidney" else "black", off=.012)
            face(s * (kw / 2 + .02), kz, kw - .05, kh - .04, "black", off=.025)
            for k in range(4):
                face(s * (kw / 2 + .02) - kw * .3 + k * kw * .2, kz, .012, kh - .06, "gunmetal", off=.045)
    elif g in ("slats", "fullwidth"):
        gw = hf * (1.75 if g == "fullwidth" else 1.0)
        face(0, lz, gw, .2, "black", off=.012)
        for k in range(1 if g == "fullwidth" else 3):
            face(0, lz - .06 + k * .06, gw - .04, .012, "chrome", off=.03)
        if g == "fullwidth":
            face(0, lz, .04, .2, "chrome", off=.035)
    elif g in ("hex", "frame", "pillars", "truck"):
        gw, gh = {"hex": (hf * 1.0, .36), "frame": (hf * .9, .34), "pillars": (hf * 1.35, .44), "truck": (hf * 1.45, .46)}[g]
        gz = nz - .08 - gh / 2
        pts = [(-gw / 2, gz + gh / 2), (gw / 2, gz + gh / 2), (gw / 2 + .06, gz), (gw * .38, gz - gh / 2),
               (-gw * .38, gz - gh / 2), (-gw / 2 - .06, gz)]
        m.loft([[(x, fy - .005, z) for x, z in pts], [(x, fy - .04, z) for x, z in pts]], "black", "Trim")
        for a, b in zip(pts, pts[1:] + pts[:1]):
            m.rod((a[0], fy - .045, a[1]), (b[0], fy - .045, b[1]), .018,
                  "chrome" if g != "hex" else "dark", "Trim", 6)
        if g == "pillars":
            for k in range(13):
                face(-gw * .45 + k * gw * .075, gz, .028, gh - .08, "chrome", off=.055)
        elif g == "truck":
            for k in range(4):
                face(0, gz - .15 + k * .1, gw - .1, .025, "chrome", off=.05)
            face(0, gz + .03, gw * .5, .1, "black", off=.065)
        else:
            for k in range(5):
                face(0, gz - .12 + k * .06, gw - .1, .01, "gunmetal", off=.045)
    elif g == "horseshoe":
        pts = [(.19 * math.cos(t), lz - .1 + .26 * math.sin(t)) for t in [math.pi * k / 10 for k in range(11)]]
        m.loft([[(x, fy - .005, z) for x, z in pts], [(x, fy - .04, z) for x, z in pts]], "black", "Trim")
        for a, b in zip(pts, pts[1:]):
            m.rod((a[0], fy - .045, a[1]), (b[0], fy - .045, b[1]), .022, "chrome", "Trim", 6)
    # lower intake and bumper
    if g != "none" or "angular" in ex:
        face(0, ground + .13, hf * 1.3, .13, "black", off=.012)
    if g in ("intake", "hex") or "splitter" in ex:
        for s in (-1, 1):
            face(s * hf * .75, ground + .17, hf * .3, .2, "black", off=.02)
    if "splitter" in ex:
        m.box((0, fy + .04, ground + .02), (hf * 1.9, .22, .035), "black", "Trim")
    if "chromebumper" in ex or "blackbumper" in ex:
        col = "chrome" if "chromebumper" in ex else "dark"
        for y in (fy - .04, Y(1) + .04):
            m.box((0, y, ground + .27), (W * .93, .1, .11), col, "Bumpers")

    lt = c["lights"]
    for s in (-1, 1):
        x = s * hf * .68
        if lt in ("round", "twin", "quad"):
            xs = [x] if lt == "round" else [x - .11, x + .11]
            for xx in xs:
                if lt == "quad":
                    face(xx, lz, .1, .1, "lamp", "Headlights", off=.02)
                else:
                    rad = .11 if lt == "round" else .085
                    m.rod((xx, fy + .02, lz), (xx, fy - .035, lz), rad, "chrome", "Trim", 16)
                    m.rod((xx, fy - .035, lz), (xx, fy - .048, lz), rad * .75, "lamp", "Headlights", 16)
        elif lt == "oval":
            pts = [(x + .17 * math.cos(t), lz + .085 * math.sin(t)) for t in [2 * math.pi * k / 14 for k in range(14)]]
            m.loft([[(a, fy + .01, b) for a, b in pts], [(a, fy - .035, b) for a, b in pts]], "lamp", "Headlights")
        elif lt == "rect":
            face(x, lz, .34, .14, "chrome", off=.015)
            face(x, lz, .3, .11, "lamp", "Headlights", off=.032)
        elif lt == "swept":
            m.box((x, fy - .015, lz + .02), (.42, .05, .11), "black", "Trim", ("Y", s * -10))
            m.box((x, fy - .045, lz + .04), (.36, .02, .03), "lamp", "Headlights", ("Y", s * -10))
            m.box((x + s * .08, fy - .045, lz - .005), (.14, .02, .04), "lamp", "Headlights", ("Y", s * -10))
        elif lt == "split":
            face(x, nz - .02, .46, .05, "lamp", "Headlights", off=.03)
            face(s * hf * .84, nz - .2, .2, .16, "black", off=.02)
            face(s * hf * .84, nz - .2, .07, .1, "lamp", "Headlights", off=.04)
        elif lt == "hidden":
            face(x, lz, .3, .16, "black", "Headlights", off=.028)
        elif lt == "popup":
            u = .1
            m.box((x, Y(u), interp(top, u) + .015), (.36, .26, .025), paint, "PopupLids")
            face(x, ground + .3, .2, .05, "orange", "Headlights", off=.02)
    if lt == "ledbar":
        face(0, nz - .03, hf * 1.9, .04, "lamp", "Headlights", off=.02)

    # ---- rear
    by, hr = Y(1), half(1)
    tl, zt = c["tail"], tz - .14
    for s in (-1, 1):
        x = s * hr * .7
        if tl == "round":
            for dx in (-.11, .11):
                m.rod((x + dx, by - .02, zt), (x + dx, by + .035, zt), .085, "red", "Taillights", 14)
        elif tl == "vertical":
            m.box((s * hr * .86, by + .012, zt - .04), (.13, .04, .34), "red", "Taillights")
        elif tl == "rect":
            m.box((x, by + .012, zt), (.34, .04, .15), "red", "Taillights")
        m.rod((s * hr * .5, by - .1, ground + .08), (s * hr * .5, by + .07, ground + .08), .055, "chrome", "Exhaust", 12)
    if tl == "bar":
        m.box((0, by + .012, zt), (hr * 1.8, .04, .075), "red", "Taillights")
    m.box((0, fy - .075, ground + .26), (.5, .015, .12), "white", "PlateFront")
    m.box((0, by + .045, zt - .2), (.5, .015, .12), "white", "PlateRear")

    # ---- sides
    door_us = [cu + .03, c["pillars"][0] if c["pillars"] else (cu + ru) / 2 + .05]
    if c["doors"] == 4:
        door_us.append(min(ru - .03, door_us[1] + (door_us[1] - door_us[0])))
    for s in (-1, 1):
        x = lambda u: s * (half(u) + .006)
        for u in door_us:
            m.box((x(u), Y(u), (interp(top, u) + ground) / 2 + .05), (.008, .012, interp(top, u) - ground - .28), "black", "Trim")
        for u in door_us[1:]:
            hu = u - .045
            m.box((x(hu), Y(hu), interp(top, hu) - .17), (.03, .14, .035), "chrome" if c["rim"] == "chrome" or L > 4.4 else "black", "Handles")
        a, b = wheels[0] + ra / L, wheels[1] - ra / L
        m.box((x(.5), Y((a + b) / 2), ground + .05), (.05, (b - a) * L, .1), "black", "Skirts")
        big = "bigmirrors" in ex
        mu = cu + .045
        mx = s * (half(mu) + (.2 if big else .11))
        mz = interp(top, mu) + .1
        m.rod((s * half(mu) * .9, Y(mu), mz - .08), (mx, Y(mu), mz), .025, "black", "Mirrors", 6)
        m.box((mx, Y(mu), mz + .03), (.2, .1, .26 if big else .13), "chrome" if big else paint, "Mirrors" if big else "Paint")
        m.box((mx, Y(mu) + .055, mz + .03), (.16, .01, .2 if big else .09), "glass", "Mirrors")
        if "intakes" in ex:
            u = wheels[1] - (ra + .2) / L
            m.box((x(u), Y(u), interp(top, u) - .25), (.03, .3, .22), "black", "Vents")
        if "sidescoop" in ex or "sidevents" in ex:
            u = wheels[0] + (ra + .12) / L if "sidevents" in ex else wheels[1] - (ra + .2) / L
            for k in range(3):
                m.box((x(u), Y(u) + k * .06, interp(top, u) - .28), (.02, .025, .2), "black", "Vents", ("X", -20))
        if "cline" in ex:
            pts = [(x(.58), Y(.58 + .09 * math.sin(t)), .55 + .34 * math.cos(t)) for t in [math.pi * k / 10 for k in range(11)]]
            for p, q in zip(pts, pts[1:]):
                m.rod(p, q, .03, "chrome", "Trim", 6)
        if "twotone" in ex and "Hachi" in c["name"]:
            m.box((x(.5), Y((a + b) / 2), ground + .2), (.01, (b - a) * L, .2), "black", "Trim")
        if "steps" in ex:
            m.box((s * (W / 2 + .05), Y((a + b) / 2), ground - .03), (.22, (b - a) * L * .95, .05), "black", "Steps")
        if "rails" in ex:
            za = H + .11
            m.rod((s * W * .32, Y(rf + .03), za), (s * W * .32, Y(rr - .02), za), .03, "silver", "RoofRails", 8)
            for u in (rf + .05, (rf + rr) / 2, rr - .04):
                m.rod((s * W * .32, Y(u), za - .1), (s * W * .32, Y(u), za), .025, "silver", "RoofRails", 6)

    # ---- extras
    def on_top(u0, u1, w, color, role, x=0.0, lift=.03):
        us = [u0] + [u for u, _z in top if u0 < u < u1] + [u1]
        m.loft([[(x - w / 2, Y(u), interp(top, u) + lift - .012), (x + w / 2, Y(u), interp(top, u) + lift - .012),
                 (x + w / 2, Y(u), interp(top, u) + lift), (x - w / 2, Y(u), interp(top, u) + lift)] for u in us], color, role)

    on_top(.02, cu - .01, .012, "black", "Trim", W * .24)
    on_top(.02, cu - .01, .012, "black", "Trim", -W * .24)
    if "blackhood" in ex:
        on_top(.02, cu - .02, W * .46, "black", "Hood")
    if "stripe" in ex:
        for x in (-.16, .16):
            on_top(.02, cu - .01, .14, "white", "Stripes", x)
    if "rearvents" in ex:
        for k in range(5):
            on_top(.86 + k * .022, .87 + k * .022, W * .55, "black", "Vents")
    if "bed" in ex:
        on_top(ru + .03, .975, W * .84, "black", "Bed", lift=.035)
        for s in (-1, 1):
            m.box((s * (W / 2 - .09), Y((ru + 1) / 2), rz + .08), (.1, (.97 - ru) * L, .09), "black", "Bed")
    if "cablights" in ex:
        for k in (-2, -1, 0, 1, 2):
            m.box((k * .24, Y(rf + .015), H + .06), (.09, .06, .045), "orange", "CabLights")
    if "roofscoop" in ex:
        m.box((0, Y((rf + rr) / 2 + .02), H + .08), (.3, .5, .11), "black", "Vents")
    sp = c["spoiler"]
    if sp == "lip":
        m.box((0, Y(.975), interp(top, .975) + .05), (hr * 1.7, .12, .06), paint, "Paint")
    elif sp == "roof":
        u = min(rr + .015, .93)
        m.box((0, Y(u), interp(cab_top, u) + .05), (W * .6, .26, .045), paint, "Paint")
    elif sp in ("wing", "pedestal", "f40", "hoop"):
        h = {"wing": .24, "pedestal": .14, "f40": .3, "hoop": .26}[sp]
        z = interp(top, .95) + h
        col, role = ("black", "Spoiler") if "Sciabola" in c["name"] else (paint, "Paint")
        m.box((0, Y(.96), z), (W * (.94 if sp == "f40" else .86), .26, .05), col, role)
        for s in (-1, 1):
            px = s * W * (.45 if sp in ("f40", "hoop") else .3)
            m.box((px, Y(.945), z - h / 2), (.06, .2 if sp != "f40" else .38, h), col, role)
    return m
