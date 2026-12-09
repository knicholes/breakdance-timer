import itertools, cadquery as cq
from enclosure import build_body, build_lid
from parts import all_parts
body, lid = build_body(), build_lid()
P = all_parts()
encl = {"BODY": body, "LID": lid}
bad = 0
for (pn, p), (en, e) in itertools.product(P.items(), encl.items()):
    v = p.intersect(e).val().Volume() if p.intersect(e).vals() else 0
    if v > 0.05: print("CLASH", pn, en, round(v, 2)); bad += 1
for (a, pa), (b, pb) in itertools.combinations(P.items(), 2):
    if a.split('_')[0] == b.split('_')[0]: continue
    r = pa.intersect(pb)
    v = r.val().Volume() if r.vals() else 0
    if v > 0.05: print("CLASH", a, b, round(v, 2)); bad += 1
print("clashes:", bad)
# minimum clearances of interest
def gap(a, b): return round(a.val().distance(b.val())[0] if hasattr(a.val(),'distance') else -1, 2)
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def d(a, b):
    x = BRepExtrema_DistShapeShape(a.val().wrapped, b.val().wrapped); x.Perform(); return round(x.Value(), 2)
print("USB-C to left wall", d(P["feather_usb"], body))
print("button spades to lid", d(P["button_spades"], lid))
print("button nut to feather pcb", d(P["button_nut"], P["feather_pcb"]))
print("button switch to feather", d(P["button_switch"], P["feather_term"]), d(P["button_spades"], P["feather_pcb"]))
print("battery to body", d(P["battery_battery"], body))
print("speaker to body walls", d(P["speaker_speaker"], body))
print("button to body", d(P["button_switch"], body))
