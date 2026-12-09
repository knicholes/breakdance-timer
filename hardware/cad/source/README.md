# Enclosure CAD source (CadQuery)

* `enclosure.py`: parametric body and lid. All validated dimensions are constants at the top.
* `parts.py`: simplified models of each component, placed in enclosure coordinates.
* `check.py`: collision and clearance check between the parts and the shell.
* `export.py`: writes STEP files, print-oriented STLs and the GLB used by the 3D assembly page into `out/`.

```
pip install cadquery trimesh
python export.py
python check.py
```

Coordinates: X 0–140 left to right, Y 0–106 bottom to top viewed from the front, Z = 0 at the front face. Exported files use Z_file = 72 − Z, so the physical part is not mirrored.
