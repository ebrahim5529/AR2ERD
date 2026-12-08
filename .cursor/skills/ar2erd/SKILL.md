---
name: ar2erd
description: >-
  Guides AR2ERD PhD project: from-scratch Arabic Decoder-only Transformer,
  dual corpora (General Arabic pretraining + multi-stage AR2ERD task data),
  Schema v1.0, gradual sizing to 10K, Hugging Face Hub. Use for schemas,
  pretraining JSONL, domain ERD annotation, splits, or model/data planning.
---

# AR2ERD

**Development of a Domain-Specific LLM for Arabic System Requirements to ERD**

| Artifact | Value |
|----------|--------|
| Model language | Arabic |
| Architecture | **Decoder-only Transformer** |
| Build mode | **From scratch** (Python + PyTorch; no Llama/Qwen/Mistral fine-tune as core path) |
| Primary research domain | System Analysis & Logical ERD |
| Linguistic foundation | General Arabic **then** domain specialization |
| Data format | JSONL |
| Hub | `Ebrahim5529/AR2ERD-Dataset` (Public) |
| ERD level | Logical |
| Dev | VS Code (+ Colab GPU for training experiments) |

## Locked dual-corpus rule

**Never mix** language-learning data with task-learning data.

| Corpus | Goal | Evidence / ERD |
|--------|------|----------------|
| **Pretraining** — General Arabic | Learn Arabic language patterns | Not required |
| **AR2ERD Domain** — System requirements | Entities → Attributes → Relationships → ERD | **Mandatory** evidence |

Recommended path: Pretraining → Domain specialization (two clear thesis phases).

## Gradual dataset sizing (do not jump to millions)

| Phase | Size | Goal |
|-------|------|------|
| Prototype | 100 | Generator + Schema |
| Pilot | **1,000** | Quality / methodology (current Hub pilot) |
| Dataset V1 | 5,000 | First serious task training set |
| Dataset V2 | **10,000** | First planning target (high quality) |
| Dataset V3 | 20,000–30,000 | Broader training if metrics justify |

Planning targets, not fixed scientific ceilings. Scale only after evaluation.

### Proposed 10K domain mix

| Domain | Samples | Schema `domain` |
|--------|---------|-----------------|
| Education | 1,500 | `education` |
| Commerce / sales | 1,500 | `ecommerce` |
| HR | 1,200 | `hr` |
| Healthcare | 1,200 | `healthcare` |
| Project management | 1,000 | `projects` |
| Libraries | 1,000 | `library` |
| Reservations | 1,000 | `reservations` |
| Public / general services | 1,600 | `general` |

Also allowed in schema for coverage: `banking`, `inventory`.

### Splits (at 10K)

Train 80% / Val 10% / Test 10%, **by `scenario_id` / template family** — no near-duplicate leakage across splits.

## From-scratch LLM data plan

| Data type | Target (experimental small model) |
|-----------|-----------------------------------|
| General Arabic corpus | **50–100M tokens** (pilot pretraining) |
| AR2ERD requirements | **10K–20K** labeled samples |
| Task training | 4 stages from master records |

**10K labeled samples** suit specialized ERD-task experiments; they are **not** enough alone for a general Arabic LM from scratch — hence the separate pretraining corpus.

### Suggested small Transformer (initial)

| Spec | Value |
|------|--------|
| Params | 10M–30M |
| Layers | 6 |
| Heads | 6 |
| d_model | 384 |
| Context | 512 |
| Vocab | 16K–24K |

Tune after memory/speed tests (e.g. Colab T4).

### Build order

1. Arabic Tokenizer  
2. General Arabic corpus prep  
3. Small Transformer from scratch  
4. Experimental pretraining  
5. AR2ERD Pilot 1K (methodology)  
6. Scale domain data toward 10K+ by eval  
7. Task training (4 stages) + evaluation  

## AR2ERD Schema locks (domain corpus)

Keep existing scientific locks: one PK (simple/composite), candidate keys, overlapping attribute kinds, missing/ambiguous certainty, mandatory evidence, Explicit/Inferred, multi-stage master record, Logical ERD junctions for M:N, separate cardinality vs participation.

Schemas:

- Domain master: `schemas/dataset_schema.json` (v1.0)
- Pretraining: `schemas/pretraining_schema.json` (v1.0)

## Repo layout

```
AR2ERD/
├── schemas/
│   ├── dataset_schema.json          # AR2ERD master sample
│   ├── pretraining_schema.json      # general Arabic text rows
│   └── …
├── data/
│   ├── pretraining/                 # arabic_general.jsonl, …
│   ├── domain_training/             # master + derived stage JSONL
│   ├── raw|annotated|validated|processed/
│   └── …
├── scripts/
├── docs/
├── examples/
└── README.md
```

## Agent workflow

1. Enforce dual-corpus separation and gradual sizing.
2. Do not recommend millions of AR2ERD samples before Pilot/V1 metrics.
3. Schema changes update JSON Schema + examples + this skill together.
4. Domain samples: evidence + explicit/inferred on every extracted item.
5. Pretraining samples: plain `text` (+ light metadata only).
6. Splits always by scenario/template, never pure random on paraphrases.
7. Validate with `jsonschema` before Hub publish.

## Additional resources

- [schema-decisions.md](schema-decisions.md)
- [huggingface-ar.md](huggingface-ar.md)
- [research-design.md](research-design.md)
- [llm-from-scratch.md](llm-from-scratch.md)
