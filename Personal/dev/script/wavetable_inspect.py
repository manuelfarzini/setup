    with path.open("rb") as f:
        f.seek(start)
        remaining = sample_count
        while remaining:
            count = min(8192, remaining)
            raw = f.read(count * align)
            if len(raw) != count * align:
                raise ValueError("unexpected end of audio data")
            for x in decoded_samples(raw, codec, channels, bits):
                if add(overall, x):
                    add(current, x)
                else:
                    bad += 1
                position += 1
                if wave_size and position % wave_size == 0:
                    rows.append((len(rows) + 1, *stats_row(current)))
                    current = new_stats()
            remaining -= count
    return stats_row(overall), rows, bad


def inspect(path, expected=None):
    magic, file_size, fmt, data, clm, clm_text, cues, loops, chunks, notes = parse_wav(path)
    codec, channels, rate, byte_rate, align, bits, valid_bits, mask = fmt
    sample_count = data[1] // align
    selected = expected or clm or (2048 if sample_count % 2048 == 0 else None)
    selection = "argument" if expected else "CLM" if clm else "tentative" if selected else "unknown"
    if expected and clm and expected != clm:
        notes.append(f"requested {expected} samples/wave differs from CLM {clm}")
    if selected and sample_count % selected:
        notes.append(f"{sample_count:,} samples are not divisible by {selected:,}")

    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)

    print(f"\n{path.name}")
    section("FILE")
    field("path", path.resolve())
    field("size", f"{file_size:,} B")
    field("sha256", digest.hexdigest())
    field("container", f"{magic}/WAVE")

    section("AUDIO")
    field("format", {1: "PCM", 3: "IEEE float"}.get(codec, f"codec {codec}"))
    field("channels", channels)
    field("sample rate", f"{rate:,} Hz")
    field("bit depth", f"{bits} bits")
    if valid_bits is not None:
        field("valid bits", valid_bits)
        field("channel mask", f"0x{mask:08x}")
    field("byte rate", f"{byte_rate:,} B/s")
    field("block align", f"{align} B")
    field("samples", f"{sample_count:,} per channel")
    field("duration", f"{sample_count / rate:.6f} s")

    section("WAVETABLE")
    field("CLM", f"{clm:,} samples/wave" if clm else "absent/unknown")
    if clm_text is not None:
        field("CLM text", repr(clm_text))
    field("selected", f"{selected:,} ({selection})" if selected else "unknown")
    field("waveforms", sample_count // selected if selected and sample_count % selected == 0 else "unknown")
    field("cue points", cues if cues is not None else "none")
    field("smpl loops", loops if loops is not None else "none")
    field("candidates", "samples/wave x waveforms (divisibility only)")
    for n in WAVE_SIZES:
        if sample_count and sample_count % n == 0:
            print(f"    {n:>5} x {sample_count // n:,}")

    section("CHUNKS")
    print("  id       offset        bytes")
    for name, offset, n in chunks:
        print(f"  {name:<6} {offset:>10,} {n:>12,}")

    result, rows, bad = analyse(path, data[0], sample_count, fmt,
                                selected if selected and sample_count % selected == 0 else None)
    section("SIGNAL")
    if result is None:
        field("status", "unsupported codec/bit depth for direct decoding")
    else:
        peak, rms, dc, edge, first, last = result
        field("peak", f"{peak:.6f}")
        field("RMS", f"{rms:.6f}")
        field("DC offset", f"{dc:+.6f}")
        field("non-finite", bad)

    section("WAVES")
    if rows:
        print("  no.        peak       RMS         DC       edge      first       last")
        for i, peak, rms, dc, edge, first, last in rows:
            print(f"  {i:>3}    {peak:>8.5f}  {rms:>8.5f}  {dc:>+9.6f}  {edge:>8.5f}  {first:>+9.6f}  {last:>+9.6f}")
    else:
        field("status", "cannot determine complete waveform boundaries")

    section("HEADER (first 128 bytes)")
    with path.open("rb") as f:
        header = f.read(128)
    for offset in range(0, len(header), 16):
        print(f"  {offset:04x}  {header[offset:offset+16].hex(' ')}")

    section("NOTES")
    if bad:
        notes.append(f"{bad:,} non-finite audio values excluded from measurements")
    if selected and selection == "tentative":
        notes.append("2048 is only a guess; divisibility does not establish boundaries")
    if not notes:
        field("status", "none")
    else:
        for note in notes:
            print(f"  - {note}")
    print()


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: python3 wavetable_inspect.py file.wav [samples_per_wave]")
    try:
        expected = int(sys.argv[2]) if len(sys.argv) == 3 else None
        if expected is not None and expected <= 0:
            raise ValueError("samples_per_wave must be positive")
        inspect(Path(sys.argv[1]), expected)
    except (OSError, ValueError, struct.error) as exc:
        sys.exit(f"error: {exc}")


if __name__ == "__main__":
    main()
