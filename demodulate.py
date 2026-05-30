#!/usr/bin/env python3
"""Bell 103 modem demodulator — answer side (2025 Hz / 2225 Hz), 8N1, 300 baud."""

import sys
import wave
import struct
import numpy as np


# Bell 103 answer-side constants
SPACE_FREQ  = 2025
MARK_FREQ   = 2225
BAUD        = 300
SAMPLES_PER_BIT  = 160
SAMPLES_PER_BYTE = 1600
SAMPLE_RATE = 48_000


def tone_power(samples: np.ndarray, freq: float, fs: int = SAMPLE_RATE) -> float:
    """Return I²+Q² of `samples` at frequency `freq`."""
    n = np.arange(len(samples))
    angle = 2 * np.pi * freq * n / fs
    I = np.dot(samples, np.cos(angle))
    Q = np.dot(samples, np.sin(angle))
    return I * I + Q * Q


def read_wav(path: str) -> np.ndarray:
    """Read a mono 16-bit WAV; return float32 samples normalised to [-1, 1]."""
    with wave.open(path, "rb") as wf:
        assert wf.getnchannels() == 1,  "Expected mono WAV"
        assert wf.getsampwidth() == 2,  "Expected 16-bit WAV"
        raw = wf.readframes(wf.getnframes())
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    return samples / 32768.0


def decode_bit(block: np.ndarray) -> int:
    """Return 0 (space) or 1 (mark) for a 160-sample block."""
    p_space = tone_power(block, SPACE_FREQ)
    p_mark  = tone_power(block, MARK_FREQ)
    return 0 if p_space > p_mark else 1


def decode_byte(samples: np.ndarray, byte_offset: int) -> tuple[int | None, bool]:
    """
    Decode one 10-bit frame (start + 8 data + stop) starting at `byte_offset`.
    Returns (byte_value, ok) where ok is False if framing bits are wrong.
    """
    bits = []
    for b in range(10):
        start = byte_offset + b * SAMPLES_PER_BIT
        block = samples[start : start + SAMPLES_PER_BIT]
        bits.append(decode_bit(block))

    start_bit = bits[0]   # should be 0
    stop_bit  = bits[9]   # should be 1
    data_bits = bits[1:9] # LSB first

    ok = (start_bit == 0) and (stop_bit == 1)

    value = 0
    for i, bit in enumerate(data_bits):
        value |= (bit << i)   # LSB-first

    return value, ok


def decode_message(samples: np.ndarray) -> str:
    n_bytes = len(samples) // SAMPLES_PER_BYTE
    chars = []
    for i in range(n_bytes):
        value, ok = decode_byte(samples, i * SAMPLES_PER_BYTE)
        if not ok:
            print(f"  [framing error at byte {i}]", file=sys.stderr)
        if value is not None and 0 < value < 128:
            chars.append(chr(value))
    return "".join(chars)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "message.wav"
    samples = read_wav(path)
    message = decode_message(samples)
    print(message)


if __name__ == "__main__":
    main()
