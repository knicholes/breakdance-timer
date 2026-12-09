"""Simplified proxies of every component, placed in enclosure coordinates."""
import cadquery as cq

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def cyl(x, y, z0, z1, d):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)

# Feather: PCB 50.8 x 22.86 x 1.6, holes at 2.54 inset. Board bottom on 5 mm standoffs -> Z 64
FX0, FY0 = 7.5 - 2.54, 17 - 2.54
PCB_Z0, PCB_Z1 = 62.4, 64.0
def feather():
    pcb = box(FX0, FX0 + 50.8, FY0, FY0 + 22.86, PCB_Z0, PCB_Z1)
    for (hx, hy) in [(7.5, 17), (53.22, 17), (7.5, 34.78), (53.22, 34.78)]:
        pcb = pcb.cut(cyl(hx, hy, PCB_Z0 - 1, PCB_Z1 + 1, 2.5))
    usb = box(FX0 - 1.3, FX0 + 7.5, FY0 + 11.43 - 4.47, FY0 + 11.43 + 4.47, PCB_Z0 - 3.2, PCB_Z0)
    term = box(FX0 + 43.5, FX0 + 50.3, FY0 + 11.43 - 7.6, FY0 + 11.43 + 7.6, PCB_Z0 - 10.6, PCB_Z0)
    jst = box(FX0 + 7.9, FX0 + 13.9, FY0 + 15.4, FY0 + 21.0, PCB_Z0 - 4.5, PCB_Z0)
    rp = box(FX0 + 20, FX0 + 27, FY0 + 8, FY0 + 15, PCB_Z0 - 1, PCB_Z0)
    return dict(pcb=pcb, usb=usb, term=term, jst=jst, chip=rp)

def button():
    # dome+bezel in front of panel, M24 thread + nut + switch housing behind (to Z 52.5), spades to ~60
    bezel = cyl(44, 62, -4, 0, 60)
    dome = (cq.Workplane("XY").sphere(40).translate((44, 62, -4 + 40 - 11.2))
            .intersect(cyl(44, 62, -15.2, -4, 54)))
    thread = cyl(44, 62, 0, 30, 24)
    nut = cyl(44, 62, 3, 8, 34)
    housing = box(44 - 11, 44 + 11, 62 - 11, 62 + 11, 30, 41)
    switch = box(44 - 8, 44 + 8, 62 - 14, 62 + 14, 41, 52.5)
    spades = box(44 - 6, 44 + 6, 62 - 12, 62 + 12, 52.5, 60)
    return dict(bezel=bezel, dome=dome, thread=thread, nut=nut, housing=housing, switch=switch, spades=spades)

def speaker():
    s = box(95, 125, 18, 88, 7, 24)
    for (x, y) in [(98, 21), (122, 21), (98, 85), (122, 85)]:
        s = s.cut(cyl(x, y, 6, 25, 3.1))
    return dict(speaker=s)

def battery():
    return dict(battery=box(73, 123, 15, 75, 69 - 7.3, 69))

def all_parts():
    d = {}
    for f, pre in ((feather, "feather"), (button, "button"), (speaker, "speaker"), (battery, "battery")):
        for k, v in f().items():
            d[f"{pre}_{k}"] = v
    return d
