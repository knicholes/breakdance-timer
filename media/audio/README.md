# Audio Assets

* `handoff_chirp.wav` — 880 Hz quick start / turn handoff cue.
* `warning_beep.wav` — 1000 Hz 5-second warning cue.
* `airhorn_cue.wav` — End-of-turn chord cue.

To use a custom MP3 (`airhorn.mp3`) in `firmware/code.py`, export a **mono, 22.05 kHz or 44.1 kHz, 64-128 kbps** MP3 file (for example in Audacity) so CircuitPython's `audiomp3` decoder plays it reliably.
