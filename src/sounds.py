"""Retro arcade sound synthesizer for Crater Runner (zero external audio files).

Instead of loading `.wav` or `.mp3` files, this module builds classic arcade
sound effects directly in Python using math waves (`array.array` of 16-bit
audio samples). That means zero copyright issues and zero missing-file errors
when compiled to WebAssembly with `pygbag`.

main.py uses it like this:
    sounds = SoundBank()
    sounds.unlock()          # Call once after the player's first click/keypress
    sounds.play_jump()
    sounds.play_fire()
    sounds.play_explosion()
    sounds.play_crash()
    sounds.play_checkpoint()
"""

import array
import math
import random
import pygame

# Maximum safe amplitude for signed 16-bit audio samples (full scale is 32767).
MAX_AMPLITUDE = 28000


def _pack_samples(mono_samples, channels):
    """Convert a list of mono 16-bit integers into a signed-16-bit array.

    Browsers often open the audio mixer in stereo (2 channels) even if you ask
    for mono. Duplicating each sample across all channels keeps the pitch and
    speed identical on both desktop and web.
    """
    packed = array.array("h")
    if channels <= 1:
        packed.extend(mono_samples)
    else:
        for sample in mono_samples:
            for _ in range(channels):
                packed.append(sample)
    return packed


def _build_sweep_wave(sample_rate, channels, start_hz, end_hz, duration, volume, square=False):
    """Synthesize a rising or falling tone sweep (used for jumps and laser pews)."""
    total_frames = int(sample_rate * duration)
    mono_samples = []
    phase = 0.0

    for frame in range(total_frames):
        progress = frame / max(total_frames - 1, 1)
        # Smoothly slide frequency from start_hz to end_hz.
        current_hz = start_hz + (end_hz - start_hz) * progress
        phase += (2.0 * math.pi * current_hz) / sample_rate

        wave = math.sin(phase)
        if square:
            # Square waves sound crisp and 8-bit, just like a classic arcade cabinet.
            wave = 1.0 if wave >= 0.0 else -1.0

        # Fade out smoothly toward the end so the sound never clicks.
        fade = 1.0 - progress
        sample_value = int(wave * fade * volume * MAX_AMPLITUDE)
        mono_samples.append(sample_value)

    return pygame.mixer.Sound(buffer=_pack_samples(mono_samples, channels))


def _build_noise_burst(sample_rate, channels, duration, volume, rumble_hz=90.0):
    """Synthesize a retro explosion or crash by mixing white noise with a low rumble."""
    total_frames = int(sample_rate * duration)
    mono_samples = []
    noise_random = random.Random(7)
    phase = 0.0

    for frame in range(total_frames):
        progress = frame / max(total_frames - 1, 1)
        # Drop the rumble pitch as the explosion fades out.
        current_hz = rumble_hz * (1.0 - 0.6 * progress)
        phase += (2.0 * math.pi * current_hz) / sample_rate

        static_noise = noise_random.uniform(-1.0, 1.0)
        low_rumble = math.sin(phase)
        mixed = (static_noise * 0.65) + (low_rumble * 0.35)

        # Squared fade gives a punchy start and a quick, clean tail.
        fade = (1.0 - progress) ** 2
        sample_value = int(mixed * fade * volume * MAX_AMPLITUDE)
        mono_samples.append(sample_value)

    return pygame.mixer.Sound(buffer=_pack_samples(mono_samples, channels))


def _build_chime(sample_rate, channels, note_frequencies, note_duration, volume):
    """Synthesize a cheerful multi-note retro fanfare (used for checkpoints)."""
    mono_samples = []
    frames_per_note = int(sample_rate * note_duration)

    for note_hz in note_frequencies:
        phase = 0.0
        for frame in range(frames_per_note):
            progress = frame / max(frames_per_note - 1, 1)
            phase += (2.0 * math.pi * note_hz) / sample_rate
            wave = 1.0 if math.sin(phase) >= 0.0 else -1.0
            fade = 1.0 - (progress * 0.65)
            mono_samples.append(int(wave * fade * volume * MAX_AMPLITUDE))

    return pygame.mixer.Sound(buffer=_pack_samples(mono_samples, channels))


class SoundBank:
    """Holds all synthesized arcade sound effects and plays them safely."""

    def __init__(self):
        """Prepare sound slots; call unlock() once after user input for web browsers."""
        self.enabled = True
        self.is_ready = False
        self.sounds = {}
        self.unlock()

    def unlock(self):
        """Initialize the audio mixer and synthesize all sounds (safe to call twice).

        Web browsers block audio until the player clicks or presses a key, so
        calling `sounds.unlock()` when leaving the Start screen guarantees sound
        works smoothly in Chrome, Safari, and Firefox.
        """
        if self.is_ready:
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            mixer_info = pygame.mixer.get_init()
            if mixer_info is None:
                return
            sample_rate, _size, channels = mixer_info

            self.sounds = {
                "jump": _build_sweep_wave(sample_rate, channels, 220, 560, 0.14, 0.25, square=True),
                "fire": _build_sweep_wave(sample_rate, channels, 980, 260, 0.11, 0.22, square=True),
                "explosion": _build_noise_burst(sample_rate, channels, 0.28, 0.35, rumble_hz=110.0),
                "crash": _build_noise_burst(sample_rate, channels, 0.45, 0.45, rumble_hz=75.0),
                "checkpoint": _build_chime(sample_rate, channels, (523.25, 659.25, 783.99), 0.11, 0.25),
            }
            self.is_ready = True
        except pygame.error:
            # Running headless or without audio hardware: stay silent without crashing.
            self.is_ready = False

    def _play(self, sound_name):
        """Play one named sound if audio is enabled and initialized."""
        if not self.enabled or not self.is_ready:
            return
        sound = self.sounds.get(sound_name)
        if sound is not None:
            try:
                sound.play()
            except pygame.error:
                pass

    def play_jump(self):
        """Play the rising retro jump boing."""
        self._play("jump")

    def play_fire(self):
        """Play the crisp forward laser / missile pew."""
        self._play("fire")

    def play_explosion(self):
        """Play a punchy rock, mine, or UFO explosion."""
        self._play("explosion")

    def play_crash(self):
        """Play the heavier rover crash explosion."""
        self._play("crash")

    def play_checkpoint(self):
        """Play a cheerful 3-note checkpoint fanfare."""
        self._play("checkpoint")
