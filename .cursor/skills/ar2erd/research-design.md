# AR2ERD research design (reference)

## PhD title focus

Domain-Specific LLM for Arabic System Requirements → ERD, built **from scratch**.

## Dual domain

1. **General Arabic** — language competence (pretraining).
2. **System Analysis & DB Modeling** — ERD task competence (domain dataset).

Subdomains for labeled data: education, ecommerce, hr, healthcare, projects, library, reservations, general (+ banking, inventory as needed).

## Multi-stage task design

Entities → Attributes → Relationships → Logical ERD.  
Master JSONL + derived training tasks. Gold vs predicted cascade evaluation.

## Gradual sizing

Pilot **1,000** tests methodology. First serious target **10,000** high-quality domain samples. Expand only after metrics.

Splits: 80/10/10 by scenario/template.

## Validation

Structural (JSON Schema) → Semantic (FK/IDs/ERD rules) → Human review sample.

## Evaluation

Per-stage P/R/F1; cardinality accuracy; ERD structural/graph metrics; PK/FK consistency.
