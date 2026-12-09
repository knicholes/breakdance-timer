import array
import gc
import math
import random
import time

import audiobusio
import audiocore
import audiomixer
import audiomp3
import board
import digitalio
import microcontroller
import neopixel

# --- SETTINGS ---
WARNING_SECONDS = 5
ALARM_SECONDS = 5.0
ALARM_BLINK_SEC = 0.18
LONG_PRESS_SEC = 1.5
SETTINGS_HOLD_SEC = 3.5
SETTINGS_TIMEOUT_SEC = 10.0
DEBOUNCE_SEC = 0.04

NUM_PIXELS = 30
SAMPLE_RATE = 22050
SOUND_FILE = "airhorn.mp3"
SETTINGS_VOICE_FLOOR = 0.35

BRIGHTNESS_LEVELS = (0.2, 0.4, 0.6, 0.8, 1.0)
VOLUME_LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)
TURN_LENGTHS = (20, 30, 45, 60, 90)

DEFAULT_BRIGHT_IDX = 2  # 0.6
DEFAULT_VOL_IDX = 4     # 1.0
DEFAULT_TIMER_IDX = 2   # 45s

NVM_MAGIC_V2 = b"B2"
NVM_MAGIC_V1 = b"BT"

BRIGHTNESS_VOICES = (
    "voices/pct_20.mp3",
    "voices/pct_40.mp3",
    "voices/pct_60.mp3",
    "voices/pct_80.mp3",
    "voices/pct_100.mp3",
)
VOLUME_VOICES = (
    "voices/mute.mp3",
    "voices/pct_25.mp3",
    "voices/pct_50.mp3",
    "voices/pct_75.mp3",
    "voices/pct_100.mp3",
)
TIMER_VOICES = (
    "voices/sec_20.mp3",
    "voices/sec_30.mp3",
    "voices/sec_45.mp3",
    "voices/sec_60.mp3",
    "voices/sec_90.mp3",
)

ENDING_SOUNDS = (
    "sfx/end_1.mp3",
    "sfx/end_2.mp3",
    "sfx/end_3.mp3",
    "sfx/end_4.mp3",
    "sfx/end_5.mp3",
)
START_SOUNDS = (
    "sfx/start_1.mp3",
    "sfx/start_2.mp3",
    "sfx/start_3.mp3",
)
WARNING_SOUND = "sfx/warn_5s.mp3"

PLAYER_COLORS = (
    (0, 100, 255),  # Kid 1: Blue
    (0, 255, 60),   # Kid 2: Green
)
PLAYER_NAMES = (
    "Kid 1 (Blue)",
    "Kid 2 (Green)",
)

# --- STATES ---
STATE_IDLE = 0
STATE_ACTIVE = 1
STATE_ALARM = 2
STATE_SET_BRIGHTNESS = 3
STATE_SET_VOLUME = 4
STATE_SET_TIMER = 5


def load_settings():
    """Load persisted (bright_idx, vol_idx, timer_idx) from microcontroller.nvm."""
    try:
        raw = bytes(microcontroller.nvm[0:5])
        if len(raw) >= 5 and raw[0:2] == NVM_MAGIC_V2:
            b_idx, v_idx, t_idx = raw[2], raw[3], raw[4]
            if (
                0 <= b_idx < len(BRIGHTNESS_LEVELS)
                and 0 <= v_idx < len(VOLUME_LEVELS)
                and 0 <= t_idx < len(TURN_LENGTHS)
            ):
                return b_idx, v_idx, t_idx
        if len(raw) >= 4 and raw[0:2] == NVM_MAGIC_V1:
            b_idx, v_idx = raw[2], raw[3]
            if 0 <= b_idx < len(BRIGHTNESS_LEVELS) and 0 <= v_idx < len(VOLUME_LEVELS):
                return b_idx, v_idx, DEFAULT_TIMER_IDX
    except (OSError, RuntimeError, ValueError):
        pass
    return DEFAULT_BRIGHT_IDX, DEFAULT_VOL_IDX, DEFAULT_TIMER_IDX


def save_settings(b_idx, v_idx, t_idx):
    """Persist settings to microcontroller.nvm only if changed."""
    payload = NVM_MAGIC_V2 + bytes((b_idx, v_idx, t_idx))
    try:
        if bytes(microcontroller.nvm[0:5]) != payload:
            microcontroller.nvm[0:5] = payload
    except (OSError, RuntimeError, ValueError):
        pass


bright_idx, vol_idx, timer_idx = load_settings()

# External power control (NeoPixels + I2S Amp)
ext_power = digitalio.DigitalInOut(board.EXTERNAL_POWER)
ext_power.direction = digitalio.Direction.OUTPUT
ext_power.value = False

# Single Arcade Button on terminal block 'Btn'
btn = digitalio.DigitalInOut(board.EXTERNAL_BUTTON)
btn.direction = digitalio.Direction.INPUT
btn.pull = digitalio.Pull.UP

# NeoPixels & I2S Audio + Mixer
pixels = neopixel.NeoPixel(
    board.EXTERNAL_NEOPIXELS,
    NUM_PIXELS,
    brightness=BRIGHTNESS_LEVELS[bright_idx],
    auto_write=False,
)
audio = audiobusio.I2SOut(board.I2S_BIT_CLOCK, board.I2S_WORD_SELECT, board.I2S_DATA)
mixer = audiomixer.Mixer(
    voice_count=1,
    sample_rate=SAMPLE_RATE,
    channel_count=1,
    bits_per_sample=16,
    samples_signed=True,
    buffer_size=2048,
)

mp3_file = None
mp3_decoder = None


def close_mp3():
    global mp3_file, mp3_decoder
    if mp3_file is not None:
        try:
            mp3_file.close()
        except OSError:
            pass
        mp3_file = None
    mp3_decoder = None
    gc.collect()


def stop_audio():
    if mixer.voice[0].playing:
        mixer.voice[0].stop()
    close_mp3()


def ensure_mixer_running(level=None):
    if not audio.playing:
        audio.play(mixer)
    mixer.voice[0].level = VOLUME_LEVELS[vol_idx] if level is None else level


def power_up():
    if not ext_power.value:
        ext_power.value = True
        time.sleep(0.1)  # Let WS2813 strip & MAX98357A amp stabilize
    ensure_mixer_running()


def power_down():
    stop_audio()
    if audio.playing:
        audio.stop()
    pixels.fill((0, 0, 0))
    pixels.show()
    ext_power.value = False


def make_tone(freq_hz, volume=0.95):
    length = max(1, SAMPLE_RATE // freq_hz)
    wave = array.array(
        "h",
        [
            int(math.sin(2 * math.pi * i / length) * 32767 * volume)
            for i in range(length)
        ],
    )
    return audiocore.RawSample(wave, sample_rate=SAMPLE_RATE)


def play_tone(freq_hz, duration_sec=0.10, blocking=True, level=None):
    target_level = VOLUME_LEVELS[vol_idx] if level is None else level
    if target_level <= 0.0:
        return
    stop_audio()
    ensure_mixer_running(target_level)
    tone = make_tone(freq_hz)
    mixer.voice[0].play(tone, loop=True)
    if blocking:
        time.sleep(duration_sec)
        mixer.voice[0].stop()


def play_mp3(path, level=None, blocking=False):
    """Play an MP3 clip via audiomixer; returns False if muted or missing."""
    global mp3_file, mp3_decoder
    target_level = VOLUME_LEVELS[vol_idx] if level is None else level
    stop_audio()
    ensure_mixer_running(target_level)
    if target_level <= 0.0:
        return False
    try:
        mp3_file = open(path, "rb")
        mp3_decoder = audiomp3.MP3Decoder(mp3_file)
        mixer.voice[0].play(mp3_decoder)
        if blocking:
            while mixer.voice[0].playing:
                time.sleep(0.02)
            close_mp3()
        return True
    except (OSError, RuntimeError, ValueError):
        close_mp3()
        return False


last_end_idx = -1
last_start_idx = -1
end_deck = []
rng_seeded = False


def seed_rng_once():
    global rng_seeded
    if not rng_seeded:
        random.seed(time.monotonic_ns() & 0x7FFFFFFF)
        rng_seeded = True


def pick_next_index(pool_len, last_idx):
    if pool_len <= 1:
        return 0
    idx = random.randrange(pool_len - 1)
    if idx >= last_idx:
        idx += 1
    return idx


def next_ending_index():
    """Return next index from a shuffled 5-ending deck without back-to-back repeats."""
    global last_end_idx
    if not end_deck:
        n = len(ENDING_SOUNDS)
        for i in range(n):
            end_deck.append(i)
        for i in range(n - 1, 0, -1):
            j = random.randrange(i + 1)
            end_deck[i], end_deck[j] = end_deck[j], end_deck[i]
        if n > 1 and end_deck[-1] == last_end_idx:
            end_deck[-1], end_deck[0] = end_deck[0], end_deck[-1]
    last_end_idx = end_deck.pop()
    return last_end_idx


def settings_voice_level():
    return max(SETTINGS_VOICE_FLOOR, VOLUME_LEVELS[vol_idx])


def play_start_sound():
    """Play a non-repeating hip-hop start/handoff drop, or fallback chirp."""
    global last_start_idx
    if VOLUME_LEVELS[vol_idx] <= 0.0:
        return
    last_start_idx = pick_next_index(len(START_SOUNDS), last_start_idx)
    if not play_mp3(START_SOUNDS[last_start_idx]):
        play_tone(880, 0.08)


def play_warning_sound():
    """Play the 5-second warning scratch + MC callout, or fallback beep."""
    if VOLUME_LEVELS[vol_idx] <= 0.0:
        return
    if not play_mp3(WARNING_SOUND):
        play_tone(1000, 0.10)


def start_alarm_sound():
    """Play next shuffled hip-hop battle ending, or fallback airhorn/buzzer."""
    if VOLUME_LEVELS[vol_idx] <= 0.0:
        return False
    path = ENDING_SOUNDS[next_ending_index()]
    print("ALARM SFX -> " + path)
    if play_mp3(path):
        return True
    if play_mp3(SOUND_FILE):
        return True
    for _ in range(3):
        play_tone(660, 0.16)
        time.sleep(0.08)
    return False


def render_brightness_gauge():
    pixels.brightness = BRIGHTNESS_LEVELS[bright_idx]
    lit = int((bright_idx + 1) * NUM_PIXELS / len(BRIGHTNESS_LEVELS))
    pixels.fill((0, 0, 0))
    for i in range(lit):
        pixels[i] = (255, 255, 255)
    pixels.show()


def render_volume_gauge():
    pixels.fill((0, 0, 0))
    if vol_idx == 0:
        for i in range(min(2, NUM_PIXELS)):
            pixels[i] = (255, 0, 0)
    else:
        lit = int(vol_idx * NUM_PIXELS / (len(VOLUME_LEVELS) - 1))
        for i in range(lit):
            pixels[i] = (180, 0, 255)
    pixels.show()


def render_timer_gauge():
    lit = int((timer_idx + 1) * NUM_PIXELS / len(TURN_LENGTHS))
    pixels.fill((0, 0, 0))
    for i in range(lit):
        pixels[i] = (0, 220, 220)
    pixels.show()


def save_and_exit_settings():
    save_settings(bright_idx, vol_idx, timer_idx)
    pixels.fill((0, 255, 60))
    pixels.show()
    if not play_mp3("voices/saved.mp3", level=settings_voice_level(), blocking=True):
        time.sleep(0.25)
    power_down()
    print(
        "SETTINGS SAVED bright={} vol={} turn={}s".format(
            BRIGHTNESS_LEVELS[bright_idx],
            VOLUME_LEVELS[vol_idx],
            TURN_LENGTHS[timer_idx],
        )
    )


# --- MAIN LOOP ---
state = STATE_IDLE
player_index = 0
turn_start = 0.0
warned = False
last_render = None

alarm_start = 0.0
alarm_on = False
last_blink = 0.0

settings_activity = 0.0

btn_down = False
press_start = 0.0
hold_handled = False
last_release_time = 0.0

print(
    "Breakdance Timer ready (bright={}, vol={}, turn={}s)".format(
        BRIGHTNESS_LEVELS[bright_idx],
        VOLUME_LEVELS[vol_idx],
        TURN_LENGTHS[timer_idx],
    )
)

while True:
    now = time.monotonic()

    # Close MP3 file handle cleanly once streaming finishes
    if mp3_file is not None and not mixer.voice[0].playing:
        close_mp3()

    # Non-blocking button edge + hold detection
    pressed_now = not btn.value
    short_event = False
    hold_event = False

    if pressed_now and not btn_down:
        if now - last_release_time >= DEBOUNCE_SEC:
            seed_rng_once()
            btn_down = True
            press_start = now
            hold_handled = False
    elif pressed_now and btn_down and not hold_handled:
        threshold = SETTINGS_HOLD_SEC if state == STATE_IDLE else LONG_PRESS_SEC
        if now - press_start >= threshold:
            hold_handled = True
            hold_event = True
    elif not pressed_now and btn_down:
        btn_down = False
        last_release_time = now
        if not hold_handled and (now - press_start) >= DEBOUNCE_SEC:
            short_event = True

    # --- STATE MACHINE ---
    if state == STATE_IDLE:
        if hold_event:
            power_up()
            state = STATE_SET_BRIGHTNESS
            settings_activity = now
            render_brightness_gauge()
            play_mp3("voices/enter_brightness.mp3", level=settings_voice_level())
            print("SETTINGS: BRIGHTNESS {}".format(BRIGHTNESS_LEVELS[bright_idx]))
        elif short_event:
            power_up()
            state = STATE_ACTIVE
            turn_start = now
            warned = False
            last_render = None
            print("START " + PLAYER_NAMES[player_index])
            play_start_sound()

    elif state == STATE_ACTIVE:
        if hold_event:
            play_tone(300, 0.18)
            state = STATE_IDLE
            last_render = None
            power_down()
            print("CANCELLED")
        elif short_event:
            player_index = (player_index + 1) % len(PLAYER_COLORS)
            turn_start = now
            warned = False
            last_render = None
            print("HANDOFF " + PLAYER_NAMES[player_index])
            play_start_sound()
        else:
            turn_seconds = TURN_LENGTHS[timer_idx]
            remaining = turn_seconds - (now - turn_start)
            if remaining <= 0:
                print("TIMES UP")
                player_index = (player_index + 1) % len(PLAYER_COLORS)
                state = STATE_ALARM
                alarm_start = now
                alarm_on = True
                last_blink = now
                last_render = None
                pixels.fill((255, 0, 0))
                pixels.show()
                start_alarm_sound()
            else:
                if remaining <= WARNING_SECONDS and not warned:
                    warned = True
                    print("WARNING 5s")
                    play_warning_sound()

                lit_count = min(
                    NUM_PIXELS,
                    max(1, math.ceil((remaining / turn_seconds) * NUM_PIXELS)),
                )
                color = (
                    (255, 180, 0)
                    if remaining <= WARNING_SECONDS
                    else PLAYER_COLORS[player_index]
                )
                render_state = (lit_count, color)
                if render_state != last_render:
                    last_render = render_state
                    pixels.fill((0, 0, 0))
                    for i in range(lit_count):
                        pixels[i] = color
                    pixels.show()

    elif state == STATE_ALARM:
        if hold_event:
            stop_audio()
            play_tone(300, 0.18)
            state = STATE_IDLE
            last_render = None
            power_down()
            print("CANCELLED")
        elif short_event:
            stop_audio()
            state = STATE_ACTIVE
            turn_start = now
            warned = False
            last_render = None
            print("START " + PLAYER_NAMES[player_index])
            play_start_sound()
        else:
            if now - alarm_start >= ALARM_SECONDS:
                state = STATE_IDLE
                last_render = None
                power_down()
                print("IDLE")
            elif now - last_blink >= ALARM_BLINK_SEC:
                alarm_on = not alarm_on
                last_blink = now
                pixels.fill((255, 0, 0) if alarm_on else (0, 0, 0))
                pixels.show()

    elif state == STATE_SET_BRIGHTNESS:
        if hold_event:
            state = STATE_SET_VOLUME
            settings_activity = now
            render_volume_gauge()
            play_mp3("voices/volume.mp3", level=settings_voice_level())
            print("SETTINGS: VOLUME {}".format(VOLUME_LEVELS[vol_idx]))
        elif short_event:
            bright_idx = (bright_idx + 1) % len(BRIGHTNESS_LEVELS)
            settings_activity = now
            render_brightness_gauge()
            play_mp3(BRIGHTNESS_VOICES[bright_idx], level=settings_voice_level())
            print("BRIGHTNESS {}".format(BRIGHTNESS_LEVELS[bright_idx]))
        elif not btn_down and (now - settings_activity >= SETTINGS_TIMEOUT_SEC):
            save_and_exit_settings()
            state = STATE_IDLE
            last_render = None

    elif state == STATE_SET_VOLUME:
        if hold_event:
            state = STATE_SET_TIMER
            settings_activity = now
            render_timer_gauge()
            play_mp3("voices/timer_length.mp3", level=settings_voice_level())
            print("SETTINGS: TIMER {}s".format(TURN_LENGTHS[timer_idx]))
        elif short_event:
            vol_idx = (vol_idx + 1) % len(VOLUME_LEVELS)
            settings_activity = now
            render_volume_gauge()
            level = SETTINGS_VOICE_FLOOR if vol_idx == 0 else VOLUME_LEVELS[vol_idx]
            play_mp3(VOLUME_VOICES[vol_idx], level=level)
            print("VOLUME {}".format(VOLUME_LEVELS[vol_idx]))
        elif not btn_down and (now - settings_activity >= SETTINGS_TIMEOUT_SEC):
            save_and_exit_settings()
            state = STATE_IDLE
            last_render = None

    elif state == STATE_SET_TIMER:
        if hold_event or (not btn_down and (now - settings_activity >= SETTINGS_TIMEOUT_SEC)):
            save_and_exit_settings()
            state = STATE_IDLE
            last_render = None
        elif short_event:
            timer_idx = (timer_idx + 1) % len(TURN_LENGTHS)
            settings_activity = now
            render_timer_gauge()
            play_mp3(TIMER_VOICES[timer_idx], level=settings_voice_level())
            print("TIMER {}s".format(TURN_LENGTHS[timer_idx]))

    time.sleep(0.02)
