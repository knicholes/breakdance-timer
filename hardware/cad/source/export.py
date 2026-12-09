"""Export corrected-handedness STEP/STL (print-oriented) and a coloured GLB for the viewer.
Spec frame (X right, Y up, Z into box, viewed from the front) is left-handed, so files use
Z_file = 72 - Z_spec. X and Y match the spec numbers exactly.
"""
import os, base64, json
import cadquery as cq
import trimesh, numpy as np
from enclosure import build_body, build_lid, D
from parts import all_parts

os.makedirs("out", exist_ok=True)

def fix(wp):   # spec -> right-handed file frame
    return wp.mirror("XY").translate((0, 0, D))

body, lid = fix(build_body()), fix(build_lid())
cq.exporters.export(body, "out/enclosure_body.step")
cq.exporters.export(lid, "out/enclosure_lid.step")
asm = cq.Assembly()
asm.add(body, name="body", color=cq.Color(0.55, 0.6, 0.65))
asm.add(lid, name="lid", color=cq.Color(0.35, 0.38, 0.42))
P = {k: fix(v) for k, v in all_parts().items()}
for k, v in P.items():
    asm.add(v, name=k)
asm.save("out/full_assembly.step")

# print-oriented STLs: body front-face down (rotate 180 about X), lid outer face down (already)
body_print = body.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 106, 69 + 3))
bb = body_print.val().BoundingBox()
body_print = body_print.translate((0, -bb.ymin, -bb.zmin))
cq.exporters.export(body_print, "out/enclosure_body_PRINT.stl", tolerance=0.02, angularTolerance=0.15)
cq.exporters.export(lid, "out/enclosure_lid_PRINT.stl", tolerance=0.02, angularTolerance=0.15)
for f in ("out/enclosure_body.stl", "out/enclosure_lid.stl"):
    if os.path.exists(f): os.remove(f)

# ---- GLB for viewer (three.js frame: x=X-70, y=Y-53, z=Zfile-36) ----
COL = {
    "body": [150, 160, 172], "lid": [70, 78, 90],
    "feather_pcb": [25, 25, 30], "feather_usb": [200, 200, 205], "feather_term": [40, 120, 60],
    "feather_jst": [235, 235, 225], "feather_chip": [60, 60, 60],
    "button_bezel": [30, 30, 30], "button_dome": [220, 30, 35], "button_thread": [235, 235, 230],
    "button_nut": [240, 240, 235], "button_housing": [240, 240, 235], "button_switch": [30, 30, 30],
    "button_spades": [205, 170, 60], "speaker_speaker": [35, 35, 38], "battery_battery": [180, 185, 195],
}
def mesh_of(wp, tol=0.05):
    tmp = "/tmp/_p.stl"
    cq.exporters.export(wp, tmp, tolerance=tol, angularTolerance=0.2)
    m = trimesh.load(tmp)
    m.apply_translation([-70, -53, -36])
    return m

scene = trimesh.Scene()
for name, wp in [("body", body), ("lid", lid)] + list(P.items()):
    m = mesh_of(wp)
    c = COL.get(name, [128, 128, 128])
    m.visual = trimesh.visual.ColorVisuals(m, face_colors=np.tile(c + [255], (len(m.faces), 1)))
    m.visual = m.visual.to_texture() if False else m.visual
    scene.add_geometry(m, node_name=name, geom_name=name)
glb = scene.export(file_type="glb")
open("out/assembly.glb", "wb").write(glb)
print("glb bytes", len(glb))
