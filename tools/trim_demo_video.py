"""T20: cut dead air out of the demo recording and nudge the tempo to hit the length limit.

The CS333 rubric asks for a 12-15 minute video. The first full take ran 28:29, so this
tool removes the silent gaps between sentences (ffmpeg ``silencedetect`` -> a ``select``
expression) and then speeds the result up by a small factor (``setpts`` + ``atempo``, which
keeps the pitch). Silences are cut only if they are longer than ``--min-cut`` and a little
padding is kept on both sides, so words are not clipped.

Run::

    python -m tools.trim_demo_video "recording.mp4" "CS333_Demo_Solitario_Rentoria.mp4"

Needs ffmpeg. Either put it on PATH or ``pip install imageio-ffmpeg`` (not in
``requirements.txt`` because it is only used to produce the video, never by the pipeline).
Use ``--dry-run`` to see the timings without encoding.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def ffmpeg_exe() -> str:
    """ffmpeg from PATH, else the binary bundled with imageio-ffmpeg."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
    except ImportError as exc:  # pragma: no cover - environment specific
        raise SystemExit("ffmpeg not found: install it, or pip install imageio-ffmpeg") from exc
    return imageio_ffmpeg.get_ffmpeg_exe()


def duration(ffmpeg: str, path: Path) -> float:
    info = subprocess.run([ffmpeg, "-hide_banner", "-i", str(path)],
                          capture_output=True, text=True, errors="replace").stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", info)
    if not m:
        raise SystemExit(f"cannot read the duration of {path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def silences(ffmpeg: str, path: Path, threshold: str, min_dur: float) -> list[tuple[float, float]]:
    """Silent stretches of the audio track, as (start, end) seconds."""
    log = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path), "-af",
         f"silencedetect=noise={threshold}:d={min_dur}", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace").stderr
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    total = duration(ffmpeg, path)
    return [(max(0.0, s), ends[i] if i < len(ends) else total) for i, s in enumerate(starts)]


def balanced(terms: list[str]) -> str:
    """Sum terms as a balanced tree.

    ffmpeg's expression parser fails ("Cannot allocate memory") on a left-nested sum of
    more than roughly 40 ``between()`` calls; pairing them keeps the recursion shallow.
    """
    while len(terms) > 1:
        nxt = []
        for i in range(0, len(terms), 2):
            nxt.append(terms[i] if i + 1 == len(terms) else f"({terms[i]}+{terms[i + 1]})")
        terms = nxt
    return terms[0]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--target-min", type=float, default=19.0,
                    help="length to aim for after the tempo change (default 19)")
    ap.add_argument("--pad", type=float, default=0.30,
                    help="seconds of silence kept on each side of a cut (default 0.30)")
    ap.add_argument("--min-cut", type=float, default=0.6,
                    help="ignore silences shorter than this (default 0.6)")
    ap.add_argument("--max-speed", type=float, default=1.30,
                    help="never speed up more than this (default 1.30)")
    ap.add_argument("--threshold", default="-35dB", help="silence threshold (default -35dB)")
    ap.add_argument("--gain", type=float, default=4.5,
                    help="loudness boost in dB applied with a limiter (default 4.5)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    ffmpeg = ffmpeg_exe()
    total = duration(ffmpeg, args.input)
    gaps = silences(ffmpeg, args.input, args.threshold, args.min_cut)

    cuts = []
    for start, end in gaps:
        start, end = max(0.0, start), min(total, end)
        if end - start < args.min_cut:
            continue
        inner_start, inner_end = start + args.pad, end - args.pad
        if inner_end > inner_start:
            cuts.append((inner_start, inner_end))
    cuts.sort()

    removed = sum(e - s for s, e in cuts)
    kept = total - removed
    speed = min(args.max_speed, kept / (args.target_min * 60)) if kept / 60 > args.target_min else 1.0

    print(f"input     {total:7.1f}s  ({total / 60:5.2f} min)")
    print(f"silences  {len(cuts):7d} cuts, {removed:7.1f}s removed")
    print(f"kept      {kept:7.1f}s  ({kept / 60:5.2f} min)")
    print(f"tempo     x{speed:.3f}  ->  {kept / speed / 60:5.2f} min")
    if args.dry_run:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(cuts, fh)
        print(f"cut list written to {fh.name}")
        return 0

    expr = "not(" + balanced([f"between(t,{s:.3f},{e:.3f})" for s, e in cuts]) + ")"
    vf = f"select='{expr}',setpts=(N/FRAME_RATE/TB)/{speed:.6f}"
    af = f"aselect='{expr}',asetpts=N/SR/TB"
    if speed > 1.0:
        af += f",atempo={speed:.6f}"
    if args.gain:
        af += f",volume={args.gain}dB,alimiter=limit=0.95"

    cmd = [ffmpeg, "-hide_banner", "-y", "-i", str(args.input),
           "-filter_complex", f"[0:v]{vf}[v];[0:a]{af}[a]", "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
           "-r", "16", "-c:a", "aac", "-b:a", "96k", "-ar", "16000", "-ac", "1",
           "-movflags", "+faststart", str(args.output)]
    print("encoding ...")
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if proc.returncode != 0:
        print(proc.stderr[-3000:], file=sys.stderr)
        return 1

    out = duration(ffmpeg, args.output)
    print(f"output    {out:7.1f}s  ({out / 60:5.2f} min), "
          f"{args.output.stat().st_size / 1e6:.1f} MB -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
