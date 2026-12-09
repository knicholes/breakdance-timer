# Breakdance Turn Timer (Open-Source Hardware & Firmware)

A single-button, visual-and-audio turn timer built for garage breakdancing practice and cypher rotation. One large 60 mm illuminated arcade button starts a 45-second turn, hands off immediately to the next kid on a mid-turn press (alternating blue and green progress bars along a 30-LED NeoPixel strip), warns at 5 seconds left (yellow bar + tone), and sounds an end-of-turn cue with low-power shutoff between turns.

## Repository Layout

* `firmware/code.py` — CircuitPython firmware for the Adafruit RP2040 Prop-Maker Feather (`5768`).
* `hardware/bom.csv` — Bill of materials with manufacturers, DigiKey SKUs, part numbers, quantities, and notes.
* `hardware/cad/breakdance_timer_enclosure.scad` — Parametric OpenSCAD enclosure source (`140 x 106 x 72 mm`).
* `hardware/cad/breakdance_timer_body.stl` & `hardware/cad/breakdance_timer_lid.stl` — Watertight 3D-printable STLs (no supports needed).
* `hardware/lasercut/breakdance_timer_lasercut_3mm.svg` — Laser-cut layout (`320 x 265 mm`) for 3.0 mm plywood or cast acrylic.
* `docs/ASSEMBLY.md` — Step-by-step wiring, 3D-print / laser-cut, and hardware mounting guide.
* `docs/USER_MANUAL.md` — Kid-friendly operating guide, LED states, and battery care.
* `media/audio/` — Synthesized WAV cues (`airhorn_cue.wav`, `warning_beep.wav`, `handoff_chirp.wav`) plus notes on exporting MP3s for CircuitPython.
* `media/promo_video/` — Promo storyboard, script, and an animated preview GIF (`promo_preview.gif`) generated from the repo assets.

## Ordering Parts (Quick DigiKey Cart)

All electronic components in `hardware/bom.csv` can be ordered together in one shipment from [DigiKey](https://www.digikey.com/) without hunting down parts individually. Open a DigiKey shopping cart, scroll to the **cart quick-add / paste box**, and copy-paste this list:

```text
1,1528-5768-ND
1,1528-2413-ND
1,1597-1672-ND
1,1528-1847-ND
1,1528-1840-ND
1,1528-2667-ND
2,920044-23-ND
```

> **Notes:** The last line (`2,920044-23-ND`) is optional — include it only if you want crimpable `0.250"` quick-connects for the button's built-in LED tabs (instead of soldering directly or leaving the button unlit). Generic `M2 x 6mm` standoffs/screws and `M3 x 10mm` screws are also listed in `hardware/bom.csv`.

## Quick Start

1. Install **CircuitPython** and `neopixel.mpy` on the **Adafruit RP2040 Prop-Maker Feather**.
2. Copy `firmware/code.py` (and a mono 128 kbps `airhorn.mp3` if desired) to the `CIRCUITPY` drive.
3. Print or laser-cut the enclosure, wire the 60 mm arcade button, enclosed 4-ohm 3W speaker, and 30-LED 5V strip, and connect the 3.7V LiPo battery.

## License

MIT License — see `LICENSE`.
