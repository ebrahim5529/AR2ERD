#!/usr/bin/env python3
"""Validate pretraining JSON/JSONL against pretraining_schema.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "pretraining_schema.json"
EXAMPLES = ROOT / "examples" / "pretraining"


def main() -> int:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    paths = sorted(EXAMPLES.glob("*.json"))
    failed = 0
    for path in paths:
        doc = json.loads(path.read_text(encoding="utf-8"))
        errs = sorted(validator.iter_errors(doc), key=lambda e: list(e.path))
        if errs:
            failed += 1
            print(f"FAIL {path.name}")
            for e in errs:
                print(f"  {e.message}")
        else:
            print(f"OK  {path.name}")
    print(f"\n{len(paths) - failed}/{len(paths)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
