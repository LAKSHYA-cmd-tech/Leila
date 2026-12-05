#!/usr/bin/env python3
"""Score one warmed-up gameplay capture; disable frame generation first."""
import argparse
import csv
import math
from pathlib import Path
from statistics import fmean

CANDIDATE_COLUMNS = ("MsBetweenPresents", "frame_ms")

def load_frames(path, column=None):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        column = column or next((name for name in CANDIDATE_COLUMNS if name in columns), None)
        if column not in columns:
            raise ValueError("No frame-time column in milliseconds. Pass --column NAME.")
        frames = []
        for row in reader:
            try:
                value = float(row[column])
            except (TypeError, ValueError):
                raise ValueError(f"Invalid frame time on row {reader.line_num}.") from None
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"Frame time must be finite and positive on row {reader.line_num}.")
            frames.append(value)
    if not frames:
        raise ValueError("No frame times in the capture.")
    return frames

def summarize(frames):
    ordered = sorted(frames)
    def percentile(p):
        return ordered[math.ceil(p * len(ordered)) - 1]
    return {
        "frames": len(frames),
        "seconds": math.fsum(frames) / 1000,
        "fps": 1000 / fmean(frames),
        "p95": percentile(.95),
        "p99": percentile(.99),
        "hitches": sum(ms > 100 for ms in frames),
    }

def passes(stats):
    return (
        stats["seconds"] >= 120 and stats["fps"] >= 29.5 and
        stats["p95"] <= 35 and stats["p99"] <= 50 and stats["hitches"] == 0
    )

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Gameplay frames from a single process/swap chain only")
    parser.add_argument("--column", help="Column containing frame times in milliseconds")
    args = parser.parse_args()
    try:
        stats = summarize(load_frames(args.csv, args.column))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    okay = passes(stats)
    print(
        "{frames} frames / {seconds:.1f} s | effective FPS {fps:.2f} | "
        "p95 {p95:.2f} ms | p99 {p99:.2f} ms | frames >100 ms: {hitches}".format(**stats)
    )
    print("PASS" if okay else "NOT YET", "- 30 FPS pacing target; check for crashes separately.")
    return 0 if okay else 1

if __name__ == "__main__":
    raise SystemExit(main())
