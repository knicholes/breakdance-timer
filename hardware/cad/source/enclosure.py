"""Prop-Maker button box enclosure — 140 x 106 x 72 mm.
Coordinates: X 0..140 left->right (viewed from front), Y 0..106 bottom->top,
Z = 0 at front face, +Z toward the back. Body Z 0..69, lid Z 69..72.
"""
import cadquery as cq

W, H, D = 140.0, 106.0, 72.0
WALL = 3.0
LID_T = 3.0
BODY_D = D - LID_T          # 69
R_OUT = 6.0

# ---------- corrected / validated specs ----------
BTN = dict(x=44, y=62, hole=26.0)                     # M24 thread, Adafruit: 26 mm clearance
SPK_HOLES = [(98, 21), (122, 21), (98, 85), (122, 85)]  # 24 x 64 rect, centre (110,53)
SPK_BOSS = dict(d=7.0, h=4.0, pilot=2.5)              # M3 self-tap
FEATHER_HOLES = [(7.5, 17), (53.22, 17), (7.5, 34.78), (53.22, 34.78)]
FEATHER_SO = dict(d=5.0, h=5.0, pilot=2.2)            # M2.5 self-tap (board holes 2.5 mm)
USB_CUT = dict(y=25.9, w=13.0, z0=57.0, z1=65.0)
LED_NOTCH = dict(x=70, w=12.5, z0=60.0, z1=69.0)   # v2: bottom wall, 12.5 wide, 9 deep (clears printed lid lip)
LID_SCREWS = [(9, 9), (131, 9), (9, 97), (131, 97)]
LID_BOSS = dict(d=7.0, pilot=2.5, depth=14.0)
CRADLE = dict(x0=70, y0=12, inner_w=52, inner_h=62, wall=2.0, h=6.0)   # battery 50x60x7.3
KEYHOLES = [(35, 86, 95), (105, 86, 95)]              # x, entry-centre y, slot-end y
KEY = dict(entry=9.0, slot=4.5, head=9.5, chan=3.5, cap=1.5)


def rounded_box(w, h, d, r, z0=0):
    return (cq.Workplane("XY").workplane(offset=z0)
            .center(w / 2, h / 2).rect(w, h).extrude(d)
            .edges("|Z").fillet(r))


def build_body():
    body = rounded_box(W, H, BODY_D, R_OUT)
    cavity = (cq.Workplane("XY").workplane(offset=WALL)
              .center(W / 2, H / 2).rect(W - 2 * WALL, H - 2 * WALL)
              .extrude(BODY_D).edges("|Z").fillet(R_OUT - WALL))
    body = body.cut(cavity)
    try:
        body = body.faces("<Z").edges().fillet(2.0)
    except Exception:
        pass

    # corner lid-screw columns (full height, webbed to the walls)
    for (x, y) in LID_SCREWS:
        col = (cq.Workplane("XY").workplane(offset=WALL).center(x, y)
               .circle(LID_BOSS["d"] / 2).extrude(BODY_D - WALL))
        cx = 0 if x < W / 2 else W
        cy = 0 if y < H / 2 else H
        web = (cq.Workplane("XY").workplane(offset=WALL)
               .center((x + (WALL if cx == 0 else W - WALL)) / 2,
                       (y + (WALL if cy == 0 else H - WALL)) / 2)
               .rect(abs(x - (WALL if cx == 0 else W - WALL)) + 0.5,
                     abs(y - (WALL if cy == 0 else H - WALL)) + 0.5)
               .extrude(BODY_D - WALL))
        body = body.union(col).union(web)
        pilot = (cq.Workplane("XY").workplane(offset=BODY_D - LID_BOSS["depth"])
                 .center(x, y).circle(LID_BOSS["pilot"] / 2).extrude(LID_BOSS["depth"] + 1))
        body = body.cut(pilot)

    # speaker bosses on front-wall interior
    for (x, y) in SPK_HOLES:
        b = (cq.Workplane("XY").workplane(offset=WALL).center(x, y)
             .circle(SPK_BOSS["d"] / 2).extrude(SPK_BOSS["h"]))
        body = body.union(b)
        p = (cq.Workplane("XY").workplane(offset=1.5).center(x, y)
             .circle(SPK_BOSS["pilot"] / 2).extrude(WALL - 1.5 + SPK_BOSS["h"] + 0.1))
        body = body.cut(p)

    # arcade-button hole
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(BTN["x"], BTN["y"])
                    .circle(BTN["hole"] / 2).extrude(WALL + 2))

    # speaker grille: 15 horizontal slots 2 x 22 mm, 4 mm pitch, centred on (110,53)
    for i in range(15):
        y = 53 - 28 + i * 4
        slot = (cq.Workplane("XY").workplane(offset=-1).center(110, y)
                .slot2D(22, 2.0).extrude(WALL + 2))
        body = body.cut(slot)

    # USB-C cutout, left wall
    body = body.cut(cq.Workplane("XY").box(WALL + 2, USB_CUT["w"], USB_CUT["z1"] - USB_CUT["z0"],
                                           centered=(False, True, False))
                    .translate((-1, USB_CUT["y"], USB_CUT["z0"])))
    # LED strip notch, BOTTOM wall (open to the rim)
    body = body.cut(cq.Workplane("XY").box(LED_NOTCH["w"], WALL + 2, LED_NOTCH["z1"] - LED_NOTCH["z0"] + 1,
                                           centered=(True, False, False))
                    .translate((LED_NOTCH["x"], -1, LED_NOTCH["z0"])))
    return body


def build_lid():
    z_in = BODY_D  # 69 = inner face of lid
    lid = rounded_box(W, H, LID_T, R_OUT, z0=z_in)
    try:
        lid = lid.faces(">Z").edges().fillet(1.5)
    except Exception:
        pass

    # locating lip (1.6 thick, 3 tall, 0.3 clearance to inner walls), broken at corners & LED notch
    c = 0.3
    lo = (cq.Workplane("XY").workplane(offset=z_in - 3).center(W / 2, H / 2)
          .rect(W - 2 * (WALL + c), H - 2 * (WALL + c)).extrude(3)
          .edges("|Z").fillet(R_OUT - WALL - c))
    li = (cq.Workplane("XY").workplane(offset=z_in - 4).center(W / 2, H / 2)
          .rect(W - 2 * (WALL + c + 1.6), H - 2 * (WALL + c + 1.6)).extrude(5))
    lip = lo.cut(li)
    for (x, y) in LID_SCREWS:
        lip = lip.cut(cq.Workplane("XY").box(30, 30, 10).translate((x, y, z_in - 2)))
    lip = lip.cut(cq.Workplane("XY").box(14, 10, 10).translate((70, H - 5, z_in - 2)))  # v1 gap, unchanged
    lid = lid.union(lip)

    # Feather standoffs
    for (x, y) in FEATHER_HOLES:
        lid = lid.union(cq.Workplane("XY").workplane(offset=z_in - FEATHER_SO["h"])
                        .center(x, y).circle(FEATHER_SO["d"] / 2).extrude(FEATHER_SO["h"] + 0.5))
        lid = lid.cut(cq.Workplane("XY").workplane(offset=z_in - FEATHER_SO["h"] - 0.5)
                      .center(x, y).circle(FEATHER_SO["pilot"] / 2).extrude(FEATHER_SO["h"] + 1.5))

    # battery cradle
    cw = CRADLE["inner_w"] + 2 * CRADLE["wall"]
    ch = CRADLE["inner_h"] + 2 * CRADLE["wall"]
    outer = (cq.Workplane("XY").workplane(offset=z_in - CRADLE["h"])
             .center(CRADLE["x0"] + cw / 2, CRADLE["y0"] + ch / 2).rect(cw, ch).extrude(CRADLE["h"] + 0.5))
    inner = (cq.Workplane("XY").workplane(offset=z_in - CRADLE["h"] - 1)
             .center(CRADLE["x0"] + cw / 2, CRADLE["y0"] + ch / 2)
             .rect(CRADLE["inner_w"], CRADLE["inner_h"]).extrude(CRADLE["h"] + 1))
    cradle = outer.cut(inner)
    # lead exit (left wall, upper) + finger notch (right wall)
    cradle = cradle.cut(cq.Workplane("XY").box(6, 16, 10).translate((CRADLE["x0"] + 1, CRADLE["y0"] + ch - 14, z_in - 5)))
    cradle = cradle.cut(cq.Workplane("XY").box(6, 20, 10).translate((CRADLE["x0"] + cw - 1, CRADLE["y0"] + ch / 2, z_in - 6.5)))
    lid = lid.union(cradle)

    # wall-mount keyholes with enclosed head channel
    for (x, ye, ys) in KEYHOLES:
        blk_y0 = ye - KEY["entry"] / 2 - 2.5
        blk_y1 = ys + KEY["head"] / 2 + 2.5
        blk_h = KEY["chan"] + KEY["cap"]
        blk = (cq.Workplane("XY").box(KEY["head"] + 8, blk_y1 - blk_y0, blk_h + 0.5, centered=(True, False, False))
               .translate((x, blk_y0, z_in - blk_h)))
        lid = lid.union(blk)
        chan = (cq.Workplane("XY").workplane(offset=z_in - KEY["chan"]).center(x, (ye + ys) / 2)
                .slot2D(ys - ye + KEY["head"], KEY["head"], angle=90).extrude(KEY["chan"] + 0.01))
        slot = (cq.Workplane("XY").workplane(offset=z_in - 0.1).center(x, (ye + ys) / 2)
                .slot2D(ys - ye + KEY["slot"], KEY["slot"], angle=90).extrude(LID_T + 1))
        entry = (cq.Workplane("XY").workplane(offset=z_in - KEY["chan"]).center(x, ye)
                 .circle(KEY["entry"] / 2).extrude(KEY["chan"] + LID_T + 1))
        lid = lid.cut(chan).cut(slot).cut(entry)

    # countersunk lid screw holes (M3: 3.4 through, 6.6 head, 90 deg)
    for (x, y) in LID_SCREWS:
        lid = lid.cut(cq.Workplane("XY").workplane(offset=z_in - 1).center(x, y)
                      .circle(1.7).extrude(LID_T + 2))
        cone = cq.Solid.makeCone(1.7, 3.3, 1.6, pnt=cq.Vector(x, y, D - 1.6), dir=cq.Vector(0, 0, 1))
        lid = lid.cut(cq.Workplane("XY").add(cone)).cut(
            cq.Workplane("XY").workplane(offset=D - 0.01).center(x, y).circle(3.3).extrude(1))
    return lid


if __name__ == "__main__":
    import os
    os.makedirs("out", exist_ok=True)
    body = build_body()
    lid = build_lid()
    for name, part in (("enclosure_body", body), ("enclosure_lid", lid)):
        cq.exporters.export(part, f"out/{name}.step")
        cq.exporters.export(part, f"out/{name}.stl", tolerance=0.02, angularTolerance=0.15)
        bb = part.val().BoundingBox()
        print(name, "valid", part.val().isValid(), "bbox",
              round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2), round(bb.zmax, 2),
              "vol cm3", round(part.val().Volume() / 1000, 1))
