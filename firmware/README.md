# Firmware (CircuitPython)

This folder mirrors the `CIRCUITPY` drive. Copy **everything in it** to the board.

```
CIRCUITPY/
├── code.py          # turn timer, settings mode, sound pack, power saving
├── airhorn.mp3      # fallback end-of-turn sound
├── lib/neopixel.mpy # from the CircuitPython 10.x library bundle
├── sfx/             # start_1-3, warn_5s, end_1-5 (shuffled battle endings)
└── voices/          # 18 settings-menu voice prompts
```

1. Install CircuitPython 10.x for the **Adafruit RP2040 Prop-Maker Feather** from [circuitpython.org](https://circuitpython.org/board/adafruit_feather_rp2040_prop_maker/): double-tap reset and drag the `.uf2` onto `RPI-RP2`.
2. Copy this folder's contents to `CIRCUITPY`. If you're on a different CircuitPython version, replace `lib/neopixel.mpy` with the one from the matching [library bundle](https://circuitpython.org/libraries).

Settings (brightness, volume, turn length) are saved to `microcontroller.nvm`, so they survive power-off. Custom sounds must be **mono, 22,050 Hz, 64–128 kbps CBR MP3**. If a file is missing, the firmware falls back to synthesized tones.

The included voices (`voices/`) and sound effects (`sfx/`) were generated using [ElevenLabs](https://elevenlabs.io/) (paid subscription).
