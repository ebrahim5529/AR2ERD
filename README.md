# AR2ERD

**Arabic Requirements to Entity-Relationship Diagrams**

PhD dataset and tooling for a domain-specific Arabic LLM that analyzes system requirements and produces **Logical ERD**s.

| Setting | Value |
|---------|--------|
| Dataset (Hub) | `AR2ERD-Dataset` (Public after review) |
| Environment | VS Code |
| Language | Arabic (`ar`) |
| Data source | Hybrid synthetic |
| Design | Multi-stage (Entities → Attributes → Relationships → ERD) |
| Schema | **v1.0** (under review) |

## Repository layout

```
AR2ERD/
├── schemas/          # JSON Schema (Dataset Schema v1.0)
├── examples/         # Review samples
├── data/             # raw → annotated → validated → processed
├── scripts/          # validation & future HF builders
├── docs/             # field definitions & annotation guidelines
├── notebooks/
└── README.md
```

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/validate_samples.py
```

## Current milestone

**Dataset Schema v1.0** — review:

1. `schemas/dataset_schema.json`
2. `docs/field_definitions.md`
3. `examples/sample_AR2ERD_000001.json` … `000003.json`
4. `docs/annotation_guidelines.md` (draft)

Do not scale to hundreds of samples until Schema + guidelines are approved.

## Agent skill

Project skill: `.cursor/skills/ar2erd/` (locked research decisions for Cursor agents).
# AR2ERD
