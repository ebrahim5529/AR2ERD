# AR2ERD

**Development of a Domain-Specific LLM for Arabic System Requirements to ERD**

Arabic **Decoder-only Transformer from scratch** (Python + PyTorch):  
General Arabic pretraining → multi-stage System Analysis / Logical ERD specialization.

| Setting | Value |
|---------|--------|
| Hub | https://huggingface.co/datasets/Ebrahim5529/AR2ERD-Dataset |
| Domain schema | `schemas/dataset_schema.json` v1.0 |
| Pretraining schema | `schemas/pretraining_schema.json` v1.0 |
| Domain pilot | ~1,000 labeled samples |
| Domain target | 10,000 high-quality (V2) |
| Pretraining target | 50–100M Arabic tokens (experimental) |
| Environment | VS Code (+ Colab for GPU training) |

## Dual corpora (do not mix)

| Corpus | Path | Purpose |
|--------|------|---------|
| Pretraining | `data/pretraining/` | Learn Arabic |
| Domain AR2ERD | `data/domain_training/` | Requirements → ERD |

## Layout

```
AR2ERD/
├── schemas/
├── data/
│   ├── pretraining/
│   ├── domain_training/
│   └── raw|annotated|validated|processed/
├── scripts/
├── docs/
├── examples/
└── README.md
```

## Quick checks

```bash
source .venv/bin/activate
python scripts/validate_samples.py
python scripts/validate_jsonl.py
python scripts/validate_pretraining.py
```

## Docs

- `docs/data_domains_and_structure.md`
- `docs/sizing_plan.md`
- `docs/field_definitions.md`
- `docs/annotation_guidelines.md`

## Agent skill

`.cursor/skills/ar2erd/`
