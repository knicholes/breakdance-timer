# User Manual — Breakdance Cypher Turn Timer

📄 **Printable 2-page version:** [Breakdance_Timer_User_Manual.pdf](Breakdance_Timer_User_Manual.pdf), to print and keep near the garage mat or charging station.

## How a Round Works
1. **Start: slap the button.** Press once while off to wake the box. A vinyl chirp and hype drop play, and all 30 LEDs light in Dancer 1's color (Blue), then shrink like a health bar.
2. **Early handoff.** If a dancer finishes early, the next dancer presses mid-turn. The bar flips color (Blue ↔ Green) and resets to a full round.
3. **5-second warning: hit your freeze!** The bar turns Yellow and the MC calls out "Five seconds! Hit your freeze!"
4. **Time's up: switch it up!** At 0 the strip flashes Red for 5 seconds and plays a randomized battle ending. The next dancer can press during the flash to start right away, or let the box auto-sleep.

**Quick cancel:** hold the button 1.5 s during a turn or the red flash. A low tone plays and the strip and speaker shut off.

## Button Controls

| Current state | Action | Result |
|---|---|---|
| Off / idle | Short press | Starts the next dancer's round (Blue or Green) |
| Active turn | Short press | Early handoff: swaps dancer and resets the timer |
| Red flash (0 s) | Short press | Stops the alarm and starts the next dancer |
| Active / flash | Hold 1.5 s | Cancels the round; strip and speaker off |
| Off / idle | Hold 3.5 s | Enters voice-guided Settings Mode |

## LED Colors
- **Blue bar:** Dancer 1's turn (shrinks 30 → 1 LED)
- **Green bar:** Dancer 2's turn
- **Yellow bar:** final 5 seconds
- **Flashing red (5 s):** time's up; press any time to go next
- **Off:** LED and speaker power cut to save battery
- **Settings Mode:** White = brightness, Purple = volume, Cyan = turn length, 2 red LEDs = mute, green flash = saved

## Sound Pack
- **5 battle endings, shuffled** so all five play before any repeat: triple airhorn ("Time's up! Pass the floor!"), vinyl scratch ("Freeze! Next dancer up!"), triple airhorn ("Yo, switch it up!"), boxing bell ("Round over! Tag in!"), and scratch + double airhorn ("Break it down! Next round!").
- **Start / handoff (3 rotating):** vinyl chirp + "Let's go!", "Drop it!" or "Your turn!"
- **5-second warning:** vinyl chirp + "Five seconds! Hit your freeze!"
- If an audio file is ever missing, the timer falls back to synthesized chirps and buzzers.

## Voice-Guided Settings Mode
Opens only from off/idle, so a mid-dance press can't change settings. Hold 3.5 s until the strip glows white and the MC says "Yo, settings mode! Brightness!" Menu prompts always play at 35 % or louder, even when Mute is selected.

| Step | Short press cycles | Hold 1.5 s |
|---|---|---|
| 1 · White: Brightness | 20 / 40 / **60** / 80 / 100 % | Next: "Volume check!" |
| 2 · Purple: Volume | Mute / 25 / 50 / 75 / **100** % | Next: "Round timer!" |
| 3 · Cyan: Turn length | 20 / 30 / **45** / 60 / 90 s | Save & exit |

Defaults in bold. Holding 1.5 s on step 3, or leaving the button alone for 10 s on any step, flashes green, plays "Locked in! Let's go!" and saves all three settings to flash. They survive power-off and battery swaps.

## Charging & Battery Safety (3.7 V LiPo)
- **Charging:** plug a standard 5 V USB-C cable into the side port. The amber CHG LED on the Feather stays lit while charging and goes off when full. The charger stops at 4.2 V.
- **Never charge below freezing (32 °F / 0 °C).** Bring a cold box indoors to warm to room temperature (50–85 °F / 10–30 °C) before plugging in.
- **Avoid heat and full-time charging above 104 °F / 40 °C.** If the box will stay plugged into the wall, open the lid and unplug the LiPo. The timer runs fine from USB-C alone, with fuller speaker volume (~3 W on 5 V vs ~1.4 W on battery).
- Keep screws and sharp edges away from the battery pouch. Use only Adafruit-polarity JST-PH packs. Stop using the battery if it swells, gets hot while idle, or smells sweet or chemical.
- Between turns the Feather cuts power to the strip and amp, so the 2500 mAh battery lasts weeks of daily sessions.

## Troubleshooting & Custom Sounds
- **No sound?** Check Settings → step 2 isn't set to Mute (2 red LEDs).
- **Settings won't open?** Make sure the strip is fully off, then hold a full 3.5 s.
- **Custom audio:** plug into a computer by USB-C; the board mounts as `CIRCUITPY`. MP3s in `/sfx` or `/voices` should be mono, 22,050 Hz, 64–128 kbps CBR.
- Route the LED strip along the floor edge or wall so dancers can't trip on it.
