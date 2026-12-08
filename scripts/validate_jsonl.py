#!/usr/bin/env python3
"""Validate master_dataset.jsonl against Schema v1.0 + evidence spans."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "dataset_schema.json"
JSONL_PATH = ROOT / "data" / "processed" / "master_dataset.jsonl"


def check_spans(sample: dict) -> list[str]:
    errors: list[str] = []
    text = sample["input"]["requirement_text"]
    sid = sample.get("sample_id", "?")

    def walk(obj: object) -> None:
        if isinstance(obj, dict):
            if {"source_text", "start_char", "end_char"} <= obj.keys():
                start, end = obj["start_char"], obj["end_char"]
                expected, actual = obj["source_text"], text[start:end]
                if actual != expected:
                    errors.append(
                        f"{sid}: [{start}:{end}] expected={expected!r} actual={actual!r}"
                    )
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(sample["outputs"])
    return errors


def main() -> int:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    if not JSONL_PATH.exists():
        print(f"Missing {JSONL_PATH}", file=sys.stderr)
        return 1

    total = 0
    failed = 0
    with JSONL_PATH.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            total += 1
            sample = json.loads(line)
            errs = [
                f"schema:{'.'.join(str(p) for p in e.path) or '<root>'}: {e.message}"
                for e in sorted(validator.iter_errors(sample), key=lambda e: list(e.path))
            ]
            errs.extend(check_spans(sample))
            if errs:
                failed += 1
                if failed <= 15:
                    print(f"FAIL line {line_no} {sample.get('sample_id')}")
                    for msg in errs[:8]:
                        print(f"  {msg}")

    print(f"\nChecked {total} samples | failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
