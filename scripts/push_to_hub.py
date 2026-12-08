#!/usr/bin/env python3
"""Push AR2ERD master samples to Hugging Face Hub (public)."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from datasets import Dataset
from huggingface_hub import HfApi, login, whoami


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_JSONL = ROOT / "data" / "processed" / "master_dataset.jsonl"
DEFAULT_CARD = ROOT / "data" / "processed" / "README.md"


def load_rows(jsonl_path: Path) -> list[dict]:
    rows: list[dict] = []
    with jsonl_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    if not rows:
        raise SystemExit(f"No rows in {jsonl_path}")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-id",
        default=os.environ.get("AR2ERD_HF_REPO", "AR2ERD-Dataset"),
        help="Hub dataset id: username/AR2ERD-Dataset or org/name",
    )
    parser.add_argument("--jsonl", type=Path, default=DEFAULT_JSONL)
    parser.add_argument("--private", action="store_true", help="Create private repo")
    parser.add_argument("--token", default=os.environ.get("HF_TOKEN"))
    args = parser.parse_args()

    if args.token:
        login(token=args.token, add_to_git_credential=False)

    try:
        user = whoami(token=args.token)
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(
            "Not logged in to Hugging Face.\n"
            "1) Create a token: https://huggingface.co/settings/tokens\n"
            "2) Run:  .venv/bin/huggingface-cli login\n"
            "   or:   export HF_TOKEN=hf_...\n"
            "3) Re-run this script.\n"
            f"Details: {exc}"
        ) from exc

    repo_id = args.repo_id
    if "/" not in repo_id:
        repo_id = f"{user['name']}/{repo_id}"

    rows = load_rows(args.jsonl)
    # Store nested JSON stages as strings for stable Arrow schema across evolving drafts
    flat_rows = []
    for row in rows:
        flat_rows.append(
            {
                "schema_version": row.get("schema_version"),
                "sample_id": row["sample_id"],
                "scenario_id": row["scenario_id"],
                "domain": row["metadata"]["domain"],
                "language": row["metadata"]["language"],
                "complexity": row["metadata"]["complexity"],
                "requirement_text": row["input"]["requirement_text"],
                "metadata_json": json.dumps(row["metadata"], ensure_ascii=False),
                "stage_1_entities_json": json.dumps(
                    row["outputs"]["stage_1_entities"], ensure_ascii=False
                ),
                "stage_2_attributes_json": json.dumps(
                    row["outputs"]["stage_2_attributes"], ensure_ascii=False
                ),
                "stage_3_relationships_json": json.dumps(
                    row["outputs"]["stage_3_relationships"], ensure_ascii=False
                ),
                "stage_4_erd_json": json.dumps(
                    row["outputs"]["stage_4_erd"], ensure_ascii=False
                ),
                "provenance_json": json.dumps(row["provenance"], ensure_ascii=False),
                "validation_json": json.dumps(row["validation"], ensure_ascii=False),
                "full_sample_json": json.dumps(row, ensure_ascii=False),
            }
        )

    ds = Dataset.from_list(flat_rows)
    print(f"Logged in as: {user['name']}")
    print(f"Pushing {len(flat_rows)} rows -> {repo_id} (private={args.private})")

    ds.push_to_hub(repo_id, private=args.private, token=args.token)

    api = HfApi(token=args.token)
    if DEFAULT_CARD.exists():
        api.upload_file(
            path_or_fileobj=str(DEFAULT_CARD),
            path_in_repo="README.md",
            repo_id=repo_id,
            repo_type="dataset",
        )

    print(f"Done: https://huggingface.co/datasets/{repo_id}")


if __name__ == "__main__":
    main()
