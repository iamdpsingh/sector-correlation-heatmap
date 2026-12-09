"""Render an admitted sector correlation result as terminal heatmap or CSV."""

import argparse
import csv
import io
import sys

from .boundary import execute, read_json


def render(result, *, color=False):
    data = result["data"]
    names = sorted(data["matrix"])
    ids = {name: str(i) for i, name in enumerate(names, 1)}
    caption = (
        f"Pearson correlation | {data['currency']} | "
        f"{data['observations']}/{data['window']} return intervals | as of {result['as_of']}"
    )
    lines = [caption, "       " + " ".join(f"{ids[n]:>6}" for n in names)]
    for left in names:
        cells = []
        for right in names:
            value = data["matrix"][left][right]
            if value is None:
                cell = "    NA"
                shade = 245
            else:
                cell = f"{value:+6.2f}"
                # Fixed, symmetric bins allow comparisons across different runs.
                shade = (
                    24
                    if value <= -0.75
                    else 31
                    if value <= -0.25
                    else 88
                    if value >= 0.75
                    else 131
                    if value >= 0.25
                    else 238
                )
            if color:
                cell = f"\x1b[38;5;231;48;5;{shade}m{cell}\x1b[0m"
            cells.append(cell)
        lines.append(f"{ids[left]:>6} " + " ".join(cells))
    lines.extend(
        [
            "",
            "Instruments: " + ", ".join(f"{ids[n]}={n}" for n in names),
            "Scale: -1 opposite, 0 no linear co-movement, +1 together",
        ]
    )
    unavailable = {}
    for left in names:
        for right in names:
            reason = data["unavailable_reasons"][left][right]
            if reason:
                unavailable[reason] = unavailable.get(reason, 0) + 1
    for reason, count in sorted(unavailable.items()):
        lines.append(f"NA: {reason.replace('_', ' ')} ({count} matrix cells)")
    if data["date_pairs"]:
        start = data["date_pairs"][0][0]
        end = data["date_pairs"][-1][1]
        lines.append(f"Aligned dates: {start} through {end}")
    lines.extend(
        [
            "Sources: " + ", ".join(result["source_ids"]),
            "Output SHA-256: " + result["output_sha256"],
        ]
    )
    return "\n".join(lines)


def export_csv(result):
    data = result["data"]
    names = sorted(data["matrix"])
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "left",
            "right",
            "pearson",
            "unavailable_reason",
            "observations",
            "requested_window",
            "as_of",
            "output_sha256",
        ]
    )
    for left in names:
        for right in names:
            writer.writerow(
                [
                    left,
                    right,
                    data["matrix"][left][right],
                    data["unavailable_reasons"][left][right],
                    data["observations"],
                    data["window"],
                    result["as_of"],
                    result["output_sha256"],
                ]
            )
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", required=True)
    parser.add_argument("--policy", required=True)
    parser.add_argument("--principal", required=True)
    parser.add_argument("--format", choices=["heatmap", "csv"], default="heatmap")
    parser.add_argument("--color", choices=["auto", "always", "never"], default="auto")
    args = parser.parse_args()
    try:
        result = execute(read_json(args.file), read_json(args.policy), args.principal)
        if args.format == "csv":
            print(export_csv(result), end="")
        else:
            print(
                render(
                    result,
                    color=args.color == "always" or args.color == "auto" and sys.stdout.isatty(),
                )
            )
        return 0
    except (ValueError, OSError, ArithmeticError, RecursionError):
        print("Heatmap unavailable. Check admissible data, policy and window.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
