#!/usr/bin/env python3
"""Summarize, compare, and validate ESPHome NonNASA capture logs."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

RAW_LINE_RE = re.compile(
    r"NONNASA_RAW\s+ts_ms=(\d+)\s+dir=(RX|TX)\s+src=([0-9a-fA-F]{2})\s+"
    r"dst=([0-9a-fA-F]{2})\s+cmd=([0-9a-fA-F]{2})\s+"
    r"checksum=(OK|BAD)\s+frame=([0-9a-fA-F]+)\s*$"
)
DECODED_LINE_RE = re.compile(
    r"RECV: \{src:([0-9a-fA-F]{2});dst:([0-9a-fA-F]{2});cmd:([0-9a-fA-F]{2});(.*)\}\s*$"
)
LEGACY_RAW_RE = re.compile(r"^raw:([0-9a-fA-F]+)$")
DECODED_RE = re.compile(r"^[^:;{}]+:\{(.*)\}$")


@dataclass(frozen=True)
class Record:
    src: str
    dst: str
    cmd: str
    raw: bytes | None
    fields: tuple[tuple[str, str], ...]
    direction: str = "RX"
    timestamp_ms: int | None = None
    checksum_valid: bool | None = None
    complete_frame: bool = False

    @property
    def key(self) -> tuple[str, str, str, str]:
        return self.direction, self.src, self.dst, self.cmd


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
            raw_match = RAW_LINE_RE.search(line)
            if raw_match:
                timestamp, direction, src, dst, cmd, checksum, frame_hex = raw_match.groups()
                if len(frame_hex) % 2 == 0:
                    records.append(
                        Record(src.lower(), dst.lower(), cmd.lower(), bytes.fromhex(frame_hex), (),
                               direction, int(timestamp), checksum == "OK", True)
                    )
                continue

            decoded_match = DECODED_LINE_RE.search(line)
            if not decoded_match:
                continue
            src, dst, cmd, value = decoded_match.groups()
            legacy_raw_match = LEGACY_RAW_RE.match(value)
            raw = None
            if legacy_raw_match and len(legacy_raw_match.group(1)) % 2 == 0:
                raw = bytes.fromhex(legacy_raw_match.group(1))
            records.append(Record(src.lower(), dst.lower(), cmd.lower(), raw, parse_fields(value)))
    return records


def grouped(records: list[Record]):
    result = defaultdict(list)
    for record in records:
        result[record.key].append(record)
    return result


def variability(records: list[Record]) -> str:
    raw_values = [record.raw for record in records if record.raw is not None]
    if raw_values and len(raw_values) == len(records) and len({len(value) for value in raw_values}) == 1:
        positions = []
        for index in range(len(raw_values[0])):
            values = sorted({value[index] for value in raw_values})
            label = "constant" if len(values) == 1 else "variable"
            positions.append(f"b{index}={label}({','.join(f'{value:02x}' for value in values)})")
        return "frame " + " ".join(positions) if all(r.complete_frame for r in records) else "raw " + " ".join(positions)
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
        variants = len({record.raw for record in records if record.raw is not None})
        checksum = sorted({"OK" if r.checksum_valid else "BAD" for r in records if r.checksum_valid is not None})
        yield [*key, str(len(records)), str(variants), ",".join(checksum) or "unknown", variability(records)]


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
                            f"b{index}:{','.join(f'{v:02x}' for v in sorted(values_a)) or '-'}"
                            f"->{','.join(f'{v:02x}' for v in sorted(values_b)) or '-'}"
                        )
            elif raw_a != raw_b:
                changes.append("frame:length-or-presence-differs")
        for name in sorted(set(fields_a) | set(fields_b)):
            if fields_a[name] != fields_b[name]:
                changes.append(
                    f"field.{name}:{','.join(sorted(fields_a[name])) or '-'}"
                    f"->{','.join(sorted(fields_b[name])) or '-'}"
                )
        yield [*key, str(len(a)), str(len(b)), str(len(raw_a)), str(len(raw_b)),
               ";".join(changes) or "no-value-set-change"]


def raw_record_consistent(record: Record) -> bool:
    frame = record.raw or b""
    if len(frame) != 14 or frame[0] != 0x32 or frame[13] != 0x34:
        return False
    calculated_checksum = frame[1]
    for value in frame[2:12]:
        calculated_checksum ^= value
    return (
        record.src == f"{frame[1]:02x}"
        and record.dst == f"{frame[2]:02x}"
        and record.cmd == f"{frame[3]:02x}"
        and record.checksum_valid == (calculated_checksum == frame[12])
    )


def validation(path: Path) -> tuple[bool, list[list[str]]]:
    records = [record for record in parse_capture(path) if record.complete_frame]
    checks = [
        ("complete Cmd20", any(r.cmd == "20" and len(r.raw or b"") == 14 for r in records)),
        ("complete known command", any(r.cmd in {"8d", "c0", "c1", "c6", "f0", "f1", "f3"} for r in records)),
        ("complete unknown command", any(r.cmd not in {"20", "54", "8d", "b0", "c0", "c1", "c6", "d1", "f0", "f1", "f3", "f8"} for r in records)),
        ("frame metadata and checksum validity", bool(records) and all(raw_record_consistent(r) for r in records)),
        ("timestamps", bool(records) and all(r.timestamp_ms is not None for r in records)),
        ("RX direction", any(r.direction == "RX" for r in records)),
        ("TX direction", any(r.direction == "TX" for r in records)),
    ]
    return all(result for _, result in checks), [[name, "PASS" if result else "FAIL"] for name, result in checks]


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
    validate = subparsers.add_parser("validate", help="check raw-capture preflight requirements")
    validate.add_argument("capture", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "summary":
            emit(summary_rows(args.capture),
                 ["direction", "src", "dst", "cmd", "count", "variants", "checksum", "observations"], args.csv)
        elif args.action == "compare":
            emit(compare_rows(args.left, args.right),
                 ["direction", "src", "dst", "cmd", "left_count", "right_count",
                  "left_variants", "right_variants", "changes"], args.csv)
        else:
            passed, rows = validation(args.capture)
            emit(rows, ["check", "result"], args.csv)
            return 0 if passed else 1
    except OSError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
