# Breakdance Cypher Turn Timer

**One big button. Thirty LEDs. No more arguing over whose turn it is.**

[![Breakdance Cypher Turn Timer promo — click to watch the full 48-second video](media/promo_video/promo_preview.gif)](media/promo_video/Breakdance_Timer_Promo.mp4)

▶️ **[Watch the full promo video (48 s)](media/promo_video/Breakdance_Timer_Promo.mp4)** · 🧩 **[Explore the 3D assembly](https://knicholes.github.io/breakdance-timer/assembly/)** · 📄 **[User manual (PDF)](docs/Breakdance_Timer_User_Manual.pdf)**

A single-button turn timer for garage breaking practice and cypher rotation. Slap the 60 mm arcade button to start a 45-second turn and a 30-LED bar counts down like a health bar: Blue for Dancer 1, Green for Dancer 2. Tap mid-turn to hand off instantly. At 5 seconds the bar goes Yellow so the dancer can hit a freeze, and at zero it flashes Red with an end-of-turn cue. Between turns it cuts power to the LEDs and amp to save battery.

## 3D Assembly View

[![Interactive 3D assembly of the enclosure](media/assembly_preview.png)](https://knicholes.github.io/breakdance-timer/assembly/)

Orbit the model, drag the explode slider to pull the lid, button and speaker apart, and tap any part for its spec. With the box closed, every wire is drawn to its screw terminal. The page lives in [`docs/assembly/index.html`](docs/assembly/index.html).

## Hardware

| Part | Adafruit / Seeed # | DigiKey # |
|---|---|---|
| RP2040 Prop-Maker Feather | 5768 | 1528-5768-ND |
| 60 mm red arcade button | 1190 | 1528-2413-ND |
| Grove WS2813 strip, 30 LEDs, 1 m | 104020108 | 1597-1672-ND |
| Enclosed speaker 3 W 4 Ω (pair) | 1669 | 1528-1847-ND |
| 3.7 V 2500 mAh LiPo | 328 | 1528-1840-ND |
| 0.187" quick-connect wires | 3835 | 1528-2667-ND |

Full list with screws and notes: [`hardware/bom.csv`](hardware/bom.csv).

## Repository Layout

* `hardware/cad/`: print-ready STLs (`enclosure_body_v2_PRINT.stl`, `enclosure_lid_PRINT.stl`), editable STEP files, and the CadQuery source in `source/`. The enclosure is 140 × 106 × 72 mm and prints without supports.
* `hardware/lasercut/`: 3 mm laser-cut layout (320 × 265 mm) for plywood or acrylic.
* `hardware/bom.csv`: bill of materials, including screws.
* `docs/ASSEMBLY.md`: printing, hole prep, mounting and wiring.
* `docs/USER_MANUAL.md` and `docs/Breakdance_Timer_User_Manual.pdf`: operating guide, settings mode, battery safety.
* `docs/assembly/`: interactive 3D assembly page.
* `firmware/code.py`: CircuitPython firmware for the Prop-Maker Feather.
* `media/promo_video/`: promo video, preview GIF and script. `media/audio/`: sound cues.

## Quick Start

1. Print `hardware/cad/enclosure_body_v2_PRINT.stl` and `enclosure_lid_PRINT.stl`, or laser-cut the SVG.
2. Mount and wire the parts following [`docs/ASSEMBLY.md`](docs/ASSEMBLY.md). The LED strip exits the bottom wall.
3. Install CircuitPython and `neopixel.mpy` on the Feather, then copy `firmware/code.py` to the `CIRCUITPY` drive.

## License

MIT License. See `LICENSE`.
