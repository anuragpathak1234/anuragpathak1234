"""Compare two versions of a program on matching benchmark cases."""

import argparse
import csv
import re
from decimal import Decimal
from pathlib import Path
from statistics import mean, median

# Exact decimal conversion keeps equivalent timings equal across units.
TO_MS = {"s": Decimal("1000"), "ms": Decimal("1"), "us": Decimal("0.001")}


def milliseconds(text):
    """Return a nonnegative time in ms, or None for an unusable reading."""
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*(us|ms|s)", text.strip().lower())
    if not match:
        return None
    value, unit = match.groups()
    if len(value) > 20:
        return None
    return Decimal(value) * TO_MS[unit]


def read_runs(stream):
    rows = csv.reader(stream, strict=True)
    header = [name.strip().lower() for name in next(rows, [])]
    if header != ["case_id", "version", "elapsed"]:
        raise ValueError("expected CSV header case_id,version,elapsed")

    runs = {}
    invalid = duplicates = 0
    for row in rows:
        if not row:
            continue
        if len(row) != 3:
            invalid += 1
            continue
        case, version, raw_time = row
        case = case.strip()
        version = version.strip().lower()
        time = milliseconds(raw_time)
        if not case or version not in ("before", "after") or time is None:
            invalid += 1
            continue

        # A set keeps one copy of each distinct reading for this case and version.
        if case not in runs:
            runs[case] = {"before": set(), "after": set()}
        readings = runs[case][version]
        if time in readings:
            duplicates += 1
        readings.add(time)
    return runs, invalid, duplicates


def pair_runs(runs):
    pairs = {}
    skipped = {}
    for case, versions in sorted(runs.items()):
        before, after = versions["before"], versions["after"]
        if len(before) > 1 or len(after) > 1:
            skipped[case] = "conflicting readings"
        elif not before or not after:
            skipped[case] = "missing before" if not before else "missing after"
        else:
            # Both sets contain exactly one value.
            (old,) = before
            (new,) = after
            pairs[case] = (old, new)
    return pairs, skipped


def report(stream):
    runs, invalid, duplicates = read_runs(stream)
    pairs, skipped = pair_runs(runs)
    lines = [f"Invalid rows: {invalid} | Duplicate rows: {duplicates}"]
    for case, reason in skipped.items():
        lines.append(f"Skipped {case} ({reason})")
    if not pairs:
        lines.append("No complete, unambiguous pairs to compare.")
        return "\n".join(lines)

    width = max(4, max(len(case) for case in pairs))
    lines.extend(["", f"{'Case':<{width}}  Before (ms)  After (ms)  Saved (ms)"])
    savings = []
    for case, (old, new) in pairs.items():
        saved = old - new
        savings.append(saved)
        lines.append(f"{case:<{width}}  {old:11.3f}  {new:10.3f}  {saved:+10.3f}")

    faster = sum(t > 0 for t in savings)
    slower = sum(t < 0 for t in savings)
    tied = savings.count(0)
    lines.extend([
        "",
        f"{len(pairs)} pairs | {faster} faster | {tied} tied | {slower} slower",
        f"Median saved: {median(savings):+.3f} ms",
        f"Mean saved:   {mean(savings):+.3f} ms",
        f"Total saved:  {sum(savings):+.3f} ms",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, nargs="?",
                        default=Path(__file__).with_name("sample.csv"))
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            print(report(stream))
    except (OSError, csv.Error, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
