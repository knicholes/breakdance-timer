import time
import math
import array
import board
import digitalio
import neopixel
import audiobusio
import audiocore
import audiomp3

# --- SETTINGS ---
TURN_SECONDS = 45
WARNING_SECONDS = 5
LONG_PRESS_SEC = 1.5
NUM_PIXELS = 30
BRIGHTNESS = 0.4
SOUND_FILE = "airhorn.mp3"

PLAYER_COLORS = [
    (0, 100, 255),  # Kid 1: Blue
    (0, 255, 60),   # Kid 2: Green
]

# External power control (NeoPixels + I2S Amp)
ext_power = digitalio.DigitalInOut(board.EXTERNAL_POWER)
ext_power.direction = digitalio.Direction.OUTPUT
ext_power.value = False

# Single Arcade Button on terminal block 'Btn'
btn = digitalio.DigitalInOut(board.EXTERNAL_BUTTON)
btn.direction = digitalio.Direction.INPUT
btn.pull = digitalio.Pull.UP

# NeoPixels & I2S Audio
pixels = neopixel.NeoPixel(
    board.EXTERNAL_NEOPIXELS, NUM_PIXELS, brightness=BRIGHTNESS, auto_write=False
)
audio = audiobusio.I2SOut(board.I2S_BIT_CLOCK, board.I2S_WORD_SELECT, board.I2S_DATA)


def make_tone(freq_hz, duration_sec=0.12, volume=0.35):
    sample_rate = 16000
    length = max(1, sample_rate // freq_hz)
    wave_buf = array.array("h", [
        int(math.sin(2 * math.pi * i / length) * 32767 * volume)
        for i in range(length)
    ])
    return audiocore.RawSample(wave_buf, sample_rate=sample_rate), duration_sec


def play_tone(freq_hz, duration_sec=0.12, volume=0.35):
    tone, dur = make_tone(freq_hz, duration_sec, volume)
    audio.play(tone, loop=True)
    time.sleep(dur)
    audio.stop()


def play_times_up():
    try:
        with open(SOUND_FILE, "rb") as f:
            mp3 = audiomp3.MP3Decoder(f)
            audio.play(mp3)
            while audio.playing:
                pass
    except OSError:
        for _ in range(3):
            play_tone(660, 0.18, volume=0.5)
            time.sleep(0.08)


def power_down():
    pixels.fill((0, 0, 0))
    pixels.show()
    ext_power.value = False


def read_button_press():
    """Returns 'short', 'long', or None."""
    if btn.value:
        return None
    pressed_at = time.monotonic()
    while not btn.value:
        if time.monotonic() - pressed_at >= LONG_PRESS_SEC:
            return "long"
        time.sleep(0.01)
    time.sleep(0.05)
    return "short"


# --- MAIN LOOP ---
player_index = 0
active = False
turn_start = 0.0
warned = False

while True:
    press = read_button_press()

    if press == "long":
        if active:
            play_tone(300, 0.2)
            active = False
            power_down()
        while not btn.value:
            time.sleep(0.02)
        continue

    if press == "short":
        if not active:
            ext_power.value = True
            time.sleep(0.05)
            active = True
        else:
            player_index = (player_index + 1) % len(PLAYER_COLORS)

        turn_start = time.monotonic()
        warned = False
        play_tone(880, 0.08)

    if active:
        elapsed = time.monotonic() - turn_start
        remaining = TURN_SECONDS - elapsed

        if remaining <= 0:
            pixels.fill((255, 0, 0))
            pixels.show()
            play_times_up()

            for _ in range(4):
                pixels.fill((0, 0, 0))
                pixels.show()
                time.sleep(0.15)
                pixels.fill((255, 0, 0))
                pixels.show()
                time.sleep(0.15)

            player_index = (player_index + 1) % len(PLAYER_COLORS)
            active = False
            power_down()
        else:
            if remaining <= WARNING_SECONDS and not warned:
                warned = True
                play_tone(1000, 0.1)

            lit_count = max(1, int((remaining / TURN_SECONDS) * NUM_PIXELS))
            color = (255, 180, 0) if remaining <= WARNING_SECONDS else PLAYER_COLORS[player_index]

            pixels.fill((0, 0, 0))
            for i in range(lit_count):
                pixels[i] = color
            pixels.show()

    time.sleep(0.02)
