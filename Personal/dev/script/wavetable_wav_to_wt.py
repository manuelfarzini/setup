#!/usr/bin/env python3
"""Convert a Modbang WAV (48 kHz, mono, float32, 64 x 2048) to Surge/Bitwig .wt.

Usage: python3 wav_to_wt.py nome.wav
Output: nome.wt (next to input); existing .wt is overwritten.
No resampling or audio processing: sample bytes are copied unchanged.
"""

from pathlib import Path
import struct
import sys

SAMPLE_RATE = 48_000
WAVE_SIZE = 2_048
WAVE_COUNT = 64
EXPECTED_BYTES = WAVE_SIZE * WAVE_COUNT * 4


def read_wav(path: Path) -> bytes:
    wav = path.read_bytes()
    if len(wav) < 12 or wav[:4] != b"RIFF" or wav[8:12] != b"WAVE":
        raise ValueError("Not a RIFF/WAVE file")

    end = struct.unpack_from("<I", wav, 4)[0] + 8
    if end > len(wav):
        raise ValueError("Truncated RIFF file")

    fmt = data = None
    pos = 12
    while pos + 8 <= end:
        chunk_id, size = struct.unpack_from("<4sI", wav, pos)
        start = pos + 8
        stop = start + size
        if stop > end:
            raise ValueError("Truncated WAV chunk")
        if chunk_id == b"fmt ":
            if fmt is not None:
                raise ValueError("Multiple fmt chunks")
            fmt = wav[start:stop]
        elif chunk_id == b"data":
            if data is not None:
                raise ValueError("Multiple data chunks")
            data = wav[start:stop]
        pos = stop + (size & 1)

    if fmt is None or data is None or len(fmt) < 16:
        raise ValueError("Missing fmt or data chunk")

    codec, channels, rate, _, alignment, depth = struct.unpack_from("<HHIIHH", fmt)
    if codec == 0xFFFE and len(fmt) >= 40:  # WAVE_FORMAT_EXTENSIBLE
        codec = struct.unpack_from("<H", fmt, 24)[0]
    if (codec, channels, rate, alignment, depth) != (3, 1, SAMPLE_RATE, 4, 32):
        raise ValueError("Expected mono 48 kHz IEEE float32 WAV")
    if len(data) != EXPECTED_BYTES:
        raise ValueError(
            f"Expected {WAVE_COUNT} waves x {WAVE_SIZE} samples "
            f"({EXPECTED_BYTES} data bytes); got {len(data)} bytes"
        )
    return data


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 wav_to_wt.py nome.wav")

    source = Path(sys.argv[1])
    try:
        data = read_wav(source)
        target = source.with_suffix(".wt")
        # Surge WT: 'vawt' + samples/wave (u32) + wave count (u16)
        # + flags (u16; 0 = float32), followed by the raw sample bytes.
        target.write_bytes(struct.pack("<4sIHH", b"vawt", WAVE_SIZE, WAVE_COUNT, 0) + data)
        print(f"Created {target} ({WAVE_COUNT} x {WAVE_SIZE}, float32)")
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
