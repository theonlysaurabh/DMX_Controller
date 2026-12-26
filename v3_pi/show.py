"""Beat-synced left / right light show.
Group 1 = left side, Group 2 = right side, Group 3 = centre."""
import librosa
import numpy as np

FPS = 40
PHRASE = 8                                   # beats before the pattern changes
COLOURS = [(254, 0, 0), (0, 0, 254), (254, 0, 200), (0, 254, 0),
           (254, 190, 0), (0, 254, 254)]
WHITE = (254, 254, 254)


def find_beats(y, sr, n):
    _, frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=512)
    beats = [int(t * FPS) for t in librosa.frames_to_time(frames, sr=sr, hop_length=512)]
    beats = [b for b in beats if 0 <= b < n]
    if len(beats) < 4:                       # no clear beat: assume 120 per minute
        beats = list(range(0, n, FPS // 2))
    if np.median(np.diff(beats)) < FPS / 3:  # never more than 3 flashes a second
        beats = beats[::2]
    return [0] + [b for b in beats if b >= FPS // 3]


def build(data, sr, n):
    """Return an array [frame, group, (R, G, B, master)]."""
    y = np.asarray(data, dtype=np.float32)
    if y.ndim == 2:
        y = y.mean(axis=1)
    beats = find_beats(y, sr, n)
    ends = beats[1:] + [n]
    y = np.pad(y, (0, max(0, int(n * sr / FPS) + 1 - len(y))))
    loud = np.array([np.sqrt(np.mean(y[int(a * sr / FPS):int(b * sr / FPS) + 1] ** 2) + 1e-12)
                     for a, b in zip(beats, ends)])
    loud = np.clip(loud / (np.percentile(loud, 90) + 1e-9), 0, 1)

    out = np.zeros((n, 3, 4), dtype=np.uint8)
    previous, variant = 1.0, 0
    for k, (start, end) in enumerate(zip(beats, ends)):
        step = k % PHRASE
        if step == 0:                        # choose the mood of the next 8 beats
            energy = float(loud[k:k + PHRASE].mean())
            drop = energy > 0.7 and energy - previous > 0.25
            previous, variant = energy, variant + 1
        length = max(end - start, 1)
        t = np.arange(length) / length       # 0 -> 1 through this beat
        punch = 1.0 - 0.55 * t               # sudden bright, then dims
        left_c = COLOURS[(k // 2 + variant) % len(COLOURS)]
        right_c = COLOURS[(k // 2 + variant + 3) % len(COLOURS)]
        off = np.zeros(length)

        if energy < 0.45:                    # quiet: slow cross-fade left <-> right
            wave = 0.5 - 0.5 * np.cos(np.pi * (step % 4 + t) / 2)
            left, right = 0.1 + 0.6 * wave, 0.7 - 0.6 * wave
            left_c, right_c = COLOURS[variant % 6], COLOURS[(variant + 1) % 6]
        else:
            pattern = variant % 3
            one_side = pattern == 0 or (pattern == 1 and step < 4)
            if one_side:                     # left, then right
                left, right = (punch, off) if k % 2 == 0 else (off, punch)
            else:                            # both together
                left = right = punch
                if pattern == 1:
                    right_c = left_c         # same colour flash
                elif energy > 0.7:           # disco: swap colours each beat
                    if k % 2:
                        left_c, right_c = right_c, left_c
        if drop and step < 2:                # build-up hit: blackout, then white
            left = right = punch.copy()
            left_c = right_c = WHITE
            if step == 0:
                left[:length // 2] = right[:length // 2] = 0

        both = np.minimum(left, right)
        centre = np.maximum(both, 0.2 * np.maximum(left, right))
        for group, colour, level in ((0, left_c, left), (1, right_c, right), (2, left_c, centre)):
            out[start:end, group, :3] = colour
            out[start:end, group, 3] = (254 * level).astype(np.uint8)
    return out
