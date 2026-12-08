#!/usr/bin/env python3
"""Validate AR2ERD example samples against Dataset Schema v1.0."""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError:
    print("Install dependency: pip install jsonschema", file=sys.stderr)
    sys.exit(1)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "dataset_schema.json"
EXAMPLES_DIR = ROOT / "examples"


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def check_evidence_spans(sample: dict) -> list[str]:
    """Ensure evidence slices match requirement_text offsets."""
    errors: list[str] = []
    text = sample["input"]["requirement_text"]
    sid = sample.get("sample_id", "?")

    def walk(obj: object) -> None:
        if isinstance(obj, dict):
            if "source_text" in obj and "start_char" in obj and "end_char" in obj:
                start = obj["start_char"]
                end = obj["end_char"]
                expected = obj["source_text"]
                actual = text[start:end]
                if actual != expected:
                    errors.append(
                        f"{sid}: evidence mismatch [{start}:{end}] "
                        f"expected={expected!r} actual={actual!r}"
                    )
                if end < start:
                    errors.append(f"{sid}: end_char < start_char ({start}, {end})")
            for value in obj.values():
                walk(value)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(sample["outputs"])
    return errors


def main() -> int:
    schema = load_json(SCHEMA_PATH)
    validator = Draft202012Validator(schema)

    paths = sorted(EXAMPLES_DIR.glob("sample_AR2ERD_*.json"))
    if not paths:
        print(f"No samples in {EXAMPLES_DIR}", file=sys.stderr)
        return 1

    failed = 0
    for path in paths:
        sample = load_json(path)
        schema_errors = sorted(validator.iter_errors(sample), key=lambda e: list(e.path))
        span_errors = check_evidence_spans(sample)

        if not schema_errors and not span_errors:
            print(f"OK  {path.name}")
            continue

        failed += 1
        print(f"FAIL {path.name}")
        for err in schema_errors:
            loc = ".".join(str(p) for p in err.path) or "<root>"
            print(f"  schema: {loc}: {err.message}")
        for msg in span_errors:
            print(f"  span: {msg}")

    if failed:
        print(f"\n{failed}/{len(paths)} sample(s) failed")
        return 1

    print(f"\nAll {len(paths)} sample(s) passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
