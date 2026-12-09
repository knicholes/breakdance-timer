# Assembly Guide

## 1. Choose Your Enclosure Method
* **3D Printed (PETG or PLA+):** Print `hardware/cad/breakdance_timer_body.stl` and `hardware/cad/breakdance_timer_lid.stl` face-down with **0% supports**, **4 perimeters**, and **25% infill**.
* **Laser Cut (3.0 mm Baltic Birch or Cast Acrylic):** Cut `hardware/lasercut/breakdance_timer_lasercut_3mm.svg` at 1:1 scale. Glue the 5 front/side/top/bottom walls together, stack the eight 12x12 mm blocks into four 2-layer corner blocks inside the back corners, and fasten the back lid with M3 screws.

## 2. Wire the Electronics

> **Tip:** All `-ND` part numbers below are DigiKey SKUs (`hardware/bom.csv`) and can be ordered together in one batch by copy-pasting the quick-add list in `README.md`.

1. **LED Strip (`1597-1672-ND`):** Snip the plastic plug off the input end of the Grove WS2813 strip and clamp into the Prop-Maker screw terminals:
   * **Red (`5V`)** -> `5V`
   * **Black (`GND`)** -> `G`
   * **Yellow (`DIN`)** -> `Neo`
   * **White** -> Trim/cap and leave unconnected.
2. **Speaker (`1669` / `1528-1847-ND`):** Use one speaker from the set, trim leads to ~100 mm, and clamp into the speaker terminals (`+` and `-`).
3. **60 mm Arcade Button (`1190` / `1528-2413-ND`):** Attach `0.187"` quick-connect leads (`1528-2667-ND`) to the microswitch `COM` and `NO` lugs, snip the JST end, and clamp into `G` and `Btn`. Optionally wire the button's built-in LED lugs to `5V` and `G` to glow during active turns.
4. **Battery (`328` / `1528-1840-ND`):** Plug the 3.7V 2500mAh LiPo into the Feather's 2-pin JST port and route the USB-C port to the left-wall cutout.

## 3. Load CircuitPython Firmware
1. Flash CircuitPython onto the RP2040 Prop-Maker Feather and copy `neopixel.mpy` into `/lib`.
2. Copy `firmware/code.py` to the `CIRCUITPY` drive root.
3. Optional: Add a mono (22 kHz or 44.1 kHz, 64-128 kbps) `airhorn.mp3` file to `CIRCUITPY` for custom end-of-turn audio; otherwise the built-in tone cue plays automatically.
