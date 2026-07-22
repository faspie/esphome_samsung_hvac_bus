#!/usr/bin/env python3
"""Summarize and compare ESPHome NonNASA capture logs without modifying them."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

LINE_RE = re.compile(
    r"RECV: \{src:([0-9a-fA-F]{2});dst:([0-9a-fA-F]{2});cmd:([0-9a-fA-F]{2});(.*)\}\s*$"
)
RAW_RE = re.compile(r"^raw:([0-9a-fA-F]+)$")
DECODED_RE = re.compile(r"^[^:;{}]+:\{(.*)\}$")


@dataclass(frozen=True)
class Record:
    src: str
    dst: str
    cmd: str
    raw: bytes | None
    fields: tuple[tuple[str, str], ...]

    @property
    def key(self) -> tuple[str, str, str]:
        return self.src, self.dst, self.cmd


def parse_fields(value: str) -> tuple[tuple[str, str], ...]:
    match = DECODED_RE.match(value)
    if not match:
        return ()
    fields = []
    for item in match.group(1).split("; "):
        if ":" in item:
            name, field_value = item.split(":", 1)
            fields.append((name, field_value))
    return tuple(fields)


def parse_capture(path: Path) -> list[Record]:
    records = []
    with path.open(encoding="utf-8", errors="replace") as capture:
        for line in capture:
            match = LINE_RE.search(line)
            if not match:
                continue
            src, dst, cmd, value = match.groups()
            raw_match = RAW_RE.match(value)
            raw = None
            if raw_match and len(raw_match.group(1)) % 2 == 0:
                raw = bytes.fromhex(raw_match.group(1))
            records.append(Record(src.lower(), dst.lower(), cmd.lower(), raw, parse_fields(value)))
    return records


def grouped(records: list[Record]):
    result = defaultdict(list)
    for record in records:
        result[record.key].append(record)
    return result


def format_key(key: tuple[str, str, str]) -> str:
    return f"src={key[0]} dst={key[1]} cmd={key[2]}"


def variability(records: list[Record]) -> str:
    raw_values = [record.raw for record in records if record.raw is not None]
    if raw_values and len(raw_values) == len(records) and len({len(value) for value in raw_values}) == 1:
        positions = []
        for index in range(len(raw_values[0])):
            values = sorted({value[index] for value in raw_values})
            label = "constant" if len(values) == 1 else "variable"
            positions.append(f"p{index}={label}({','.join(f'{value:02x}' for value in values)})")
        return "raw " + " ".join(positions)
    field_values = defaultdict(set)
    for record in records:
        for name, value in record.fields:
            field_values[name].add(value)
    if field_values:
        return "decoded " + " ".join(
            f"{name}={'constant' if len(values) == 1 else 'variable'}({','.join(sorted(values))})"
            for name, values in sorted(field_values.items())
        )
    return "unparsed"


def summary_rows(path: Path):
    groups = grouped(parse_capture(path))
    for key in sorted(groups):
        records = groups[key]
        yield [*key, str(len(records)), variability(records)]


def value_sets(records: list[Record]):
    raw = {record.raw for record in records if record.raw is not None}
    fields = defaultdict(set)
    for record in records:
        for name, value in record.fields:
            fields[name].add(value)
    return raw, fields


def compare_rows(left: Path, right: Path):
    left_groups, right_groups = grouped(parse_capture(left)), grouped(parse_capture(right))
    for key in sorted(set(left_groups) | set(right_groups)):
        a, b = left_groups.get(key, []), right_groups.get(key, [])
        changes = []
        raw_a, fields_a = value_sets(a)
        raw_b, fields_b = value_sets(b)
        if raw_a or raw_b:
            lengths = {len(value) for value in raw_a | raw_b}
            if len(lengths) == 1:
                for index in range(next(iter(lengths))):
                    values_a = {value[index] for value in raw_a}
                    values_b = {value[index] for value in raw_b}
                    if values_a != values_b:
                        changes.append(
                            f"raw.p{index}:{','.join(f'{v:02x}' for v in sorted(values_a)) or '-'}"
                            f"->{','.join(f'{v:02x}' for v in sorted(values_b)) or '-'}"
                        )
            elif raw_a != raw_b:
                changes.append("raw:length-or-presence-differs")
        for name in sorted(set(fields_a) | set(fields_b)):
            if fields_a[name] != fields_b[name]:
                changes.append(
                    f"field.{name}:{','.join(sorted(fields_a[name])) or '-'}"
                    f"->{','.join(sorted(fields_b[name])) or '-'}"
                )
        yield [*key, str(len(a)), str(len(b)), ";".join(changes) or "no-value-set-change"]


def emit(rows, headers, csv_output: bool):
    if csv_output:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)
    else:
        print("\t".join(headers))
        for row in rows:
            print("\t".join(row))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="emit deterministic CSV")
    subparsers = parser.add_subparsers(dest="action", required=True)
    summary = subparsers.add_parser("summary", help="count commands and show within-capture variability")
    summary.add_argument("capture", type=Path)
    compare = subparsers.add_parser("compare", help="compare command and value sets between two captures")
    compare.add_argument("left", type=Path)
    compare.add_argument("right", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "summary":
            emit(summary_rows(args.capture), ["src", "dst", "cmd", "count", "observations"], args.csv)
        else:
            emit(compare_rows(args.left, args.right), ["src", "dst", "cmd", "left_count", "right_count", "changes"], args.csv)
    except OSError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
