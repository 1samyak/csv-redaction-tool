"""Explicitly remove or replace CSV columns while preserving unselected fields."""
import argparse
import csv
from pathlib import Path


def redact(source, destination, *, drop=(), mask=(), replacement="[REDACTED]"):
    """Copy a CSV stream to another stream, rejecting malformed row widths."""
    drop, mask = set(drop), set(mask)
    if not drop and not mask:
        raise ValueError("at least one column must be selected")
    if drop & mask:
        raise ValueError("cannot both drop and mask a column")
    rows = csv.reader(source, strict=True)
    header = next(rows, None)
    if not header or len(set(header)) != len(header) or "" in header:
        raise ValueError("a nonempty unique header is required")
    if (drop | mask) - set(header):
        raise ValueError("selected column absent from header")
    keep = [i for i, name in enumerate(header) if name not in drop]
    if not keep:
        raise ValueError("cannot remove every column")
    writer = csv.writer(destination, lineterminator="\n")
    writer.writerow([header[i] for i in keep])
    count = 0
    for row in rows:
        if len(row) != len(header):
            raise ValueError(f"invalid row width at line {rows.line_num}")
        writer.writerow([replacement if header[i] in mask else row[i] for i in keep])
        count += 1
    return count


def redact_file(source, destination, **options):
    """Create a new destination only; remove incomplete outputs on failure."""
    destination = Path(destination)
    with Path(source).open(encoding="utf-8-sig", newline="") as src:
        created = False
        try:
            with destination.open("x", encoding="utf-8", newline="") as dst:
                created = True
                return redact(src, dst, **options)
        except BaseException:
            if created:
                destination.unlink(missing_ok=True)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("destination")
    parser.add_argument("--drop", action="append", default=[])
    parser.add_argument("--mask", action="append", default=[])
    args = parser.parse_args()
    try:
        count = redact_file(args.source, args.destination, drop=args.drop, mask=args.mask)
    except (OSError, ValueError, csv.Error, UnicodeDecodeError) as exc:
        parser.exit(2, f"redaction failed: {type(exc).__name__}\n")
    print(f"wrote {count} records")


if __name__ == "__main__":
    main()
