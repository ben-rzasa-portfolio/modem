# Modem Demodulator

Ben Rzasa

## What I did

Built a Bell 103 modem demodulator in Python that decodes audio encoded with the answer-side frequencies (2025 Hz for space/0, 2225 Hz for mark/1) at 300 baud using the 8N1 framing protocol.

The program reads a mono 16-bit WAV file at 48 kHz, normalizes the samples to floats in the range -1 to 1, then processes each 1600-sample frame as ten 160-sample bit blocks. For each block it runs an I/Q correlator at both candidate frequencies using numpy dot products against precomputed cosine and sine reference arrays, picks the frequency with greater power, and assembles the eight data bits LSB-first into a byte. Start and stop bits are checked as a framing sanity check but discarded

Output showing successful reads
![Terminal output](output.png)

## How it went

Straightforward overall. The correlator math translated directly from the pseudocode in the assignment. The main things to get right were normalizing samples to floats before processing (to avoid integer overflow), assembling data bits LSB-first rather than MSB-first, and correctly skipping the start and stop bits when building the byte value.

The tone power ratio on a synthesized pure tone came out around 5.7:1 in amplitude (roughly 32:1 in power), which is within the expected range given that neither 2025 Hz nor 2225 Hz fits an integer number of cycles into a 160-sample block at 48 kHz. The decoder handles real signals correctly despite this leakage
