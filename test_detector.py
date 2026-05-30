# test_detector.py
import numpy as np
from demodulate import tone_power, SAMPLE_RATE

N = 160
t = np.arange(N) / SAMPLE_RATE

for label, freq in [("space (2025 Hz)", 2025), ("mark (2225 Hz)", 2225)]:
    tone = np.sin(2 * np.pi * freq * t)          # pure synthesised tone

    p_space = tone_power(tone, 2025)
    p_mark  = tone_power(tone, 2225)
    winner  = "space" if p_space > p_mark else "mark"
    ratio   = max(p_space, p_mark) / min(p_space, p_mark)

    print(f"{label}: space={p_space:.0f}  mark={p_mark:.0f}  "
          f"ratio={ratio:.1f}:1  winner={winner}")
