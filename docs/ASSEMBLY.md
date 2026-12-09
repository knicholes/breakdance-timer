# Assembly Guide

Interactive 3D assembly view: [open live 3D viewer](https://knicholes.github.io/breakdance-timer/assembly/) (source: [`docs/assembly/index.html`](assembly/index.html) — explode slider, tap any part for its spec, wiring shown).

## 1. Make the Enclosure

### 3D printed (recommended)
Print the two files in `hardware/cad/`. Both are already in print orientation, and neither needs supports.

| File | Orientation | Notes |
|---|---|---|
| `enclosure_body_v2_PRINT.stl` | Front face down | USB-C cutout bridges 13 mm |
| `enclosure_lid_PRINT.stl` | Outside face down | Keyhole channels bridge 9.5 mm |

PETG or PLA, 0.2 mm layers, 4 perimeters, 20–25 % infill. Roughly 190 g + 65 g of filament.

Editable STEP files (`enclosure_body_v2.step`, `enclosure_lid.step`, `full_assembly_v2.step`) and the CadQuery source (`hardware/cad/source/`) are included. The STEP files use the X/Y layout below; Z is measured from the back (Z_file = 72 − Z) so the part is not mirrored.

### Laser cut
Cut `hardware/lasercut/breakdance_timer_lasercut_3mm.svg` at 1:1 from 3.0 mm Baltic birch or cast acrylic. Glue the front and four walls, stack the eight 12 × 12 mm blocks into four 2-layer corner blocks inside the back corners, and fasten the back lid with M3 screws.

## 2. Key Dimensions (140 × 106 × 72 mm)
X = 0–140 left to right, Y = 0–106 bottom to top, viewed from the front.

| Feature | Spec | Location |
|---|---|---|
| Arcade button hole | Ø26 mm (M24 thread) | Front, X 44, Y 62 |
| Speaker bosses | 4 × Ø2.5 mm pilot, 24 × 64 mm | Front interior, centred X 110, Y 53, behind the grille |
| Feather standoffs | 4 × 5 mm tall, Ø2.2 mm pilot (M2.5), 45.72 × 17.78 mm | Lid, X 7.5 / 53.22, Y 17 / 34.78 |
| USB-C cutout | 13 × 8 mm | Left wall, Y 25.9 |
| Battery cradle | 52 × 62 mm inner, 6 mm walls | Lid |
| LED strip notch | 12.5 × 9 mm | **Bottom** wall, centred X 70 |
| Lid screws | 4 × M3 countersunk | X 9 / 131, Y 9 / 97 |
| Wall keyholes | Ø9 entry, 4.5 mm slot | Lid, X 35 / 105, Y 86–95 (top edge) |

## 3. Prepare the Screw Holes
Printed pilots are slightly undersize. For M3 machine screws:
1. Clean each M3 pilot with a **2.5 mm drill**, turned by hand.
2. Tap with an **M3 × 0.5 tap**, a half turn in and a quarter turn back. Clamp the tap wrench on the tap's square end.
3. **Speaker bosses are only ~5.5 mm deep** with the front face behind them. Put a tape flag on the tap at 5 mm.
4. Snug only; plastic threads strip easily. Heat-set inserts (≤5 mm long, ~4.0 mm hole) are an option for a lid you open often.

## 4. Mount the Parts
1. **Button:** through the front hole, secured with its plastic nut.
2. **Speaker:** 4 × M3 screws into the front bosses. Screw length = speaker hole depth + 5 mm, no longer.
3. **Feather:** 4 × M2.5 × 6 mm onto the lid standoffs, USB-C toward the left-wall cutout.
4. **Battery:** into the lid cradle (foam tape stops rattles); lead exits the cradle's left notch.

## 5. Wire the Electronics

> **Tip:** All `-ND` part numbers below are DigiKey SKUs (`hardware/bom.csv`) and can be ordered together in one batch by copy-pasting the quick-add list in `README.md`.

Terminal block order: `Neo`, `G`, `5V`, `Btn`, `+`, `−`.
1. **LED strip (`1597-1672-ND`):** cut off the Grove plug, pass the wires in through the bottom notch, and clamp **Red → `5V`**, **Black → `G`**, **Yellow → `Neo`**. Trim and cap White. A dab of hot glue at the notch acts as strain relief.
2. **Speaker (`1669`):** cut off the plug, trim leads to ~100 mm, clamp into `+` and `−`.
3. **Arcade button (`1190`):** 0.187" quick-connects (`3835`, JST end snipped) on microswitch `COM`/`NO` → `G` and `Btn`. Optional: button LED tabs (0.250", 3M FDI18-250Q on 20 AWG) → `5V` and `G`.
4. **Battery (`328`):** plug into the Feather's JST-PH port. Use a JST-PH extension if the lead is short.

`G` carries three wires; if they won't fit, join them with a short pigtail or a lever connector.

The `5V` terminal stays off until firmware sets `EXTERNAL_POWER` (GPIO23) high. On battery it outputs LiPo voltage (3.7–4.2 V), so the strip and button LED run a little dimmer than on USB.

## 6. Close Up
Fit the lid (its lip locates it inside the body) and fasten with 4 × M3 × 10 flat-head screws.

## 7. Load the Firmware
1. Install CircuitPython 10.x for the Adafruit RP2040 Prop-Maker Feather: double-tap reset and drag the `.uf2` onto the `RPI-RP2` drive.
2. Copy **everything in `firmware/`** to the `CIRCUITPY` drive: `code.py`, `lib/neopixel.mpy`, `airhorn.mp3`, `sfx/` and `voices/`. See [`firmware/README.md`](../firmware/README.md).
3. Press the button. You should hear a start drop and see a blue bar. Hold 3.5 s from idle to check the voice-guided settings menu.
