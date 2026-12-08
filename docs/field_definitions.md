# AR2ERD Dataset Schema v1.0 — Field Definitions

## Locked project settings

| Setting | Value |
|---------|--------|
| ERD level | Logical |
| Language | `ar` (MSA + natural variety) |
| Source | Hybrid synthetic |
| Stages | Entities → Attributes → Relationships → ERD |
| Hub | Public (`AR2ERD-Dataset`) after review |
| Environment | VS Code |

## Top-level fields

| Field | Type | Description |
|-------|------|-------------|
| `schema_version` | string | Always `"1.0"` |
| `sample_id` | string | `AR2ERD_######` |
| `scenario_id` | string | Scenario/template id for leakage-safe splits |
| `metadata` | object | domain, language, complexity, source_type, erd_level |
| `input` | object | `requirement_text` (Arabic) |
| `outputs` | object | Four stages |
| `provenance` | object | How the sample was created/reviewed |
| `validation` | object | Structural / semantic / human flags |

## Metadata

| Field | Allowed values |
|-------|----------------|
| `domain` | education, healthcare, ecommerce, hr, banking, inventory, library, projects, reservations, general |
| `language` | `ar` |
| `complexity` | beginner, intermediate, advanced, complex |
| `source_type` | synthetic, template, hybrid, human |
| `erd_level` | `logical` |

## Evidence (required on stages 1–3 items)

| Field | Description |
|-------|-------------|
| `source_text` | Span text |
| `start_char` / `end_char` | Offsets into `input.requirement_text` (Python/Unicode code points) |
| `extraction_method` | `explicit` \| `inferred` |
| `inference_rule` | Rule id when inferred; else `null` |
| `confidence` | 0–1 or `null` for gold |

## Certainty values

`EXPLICIT` | `INFERRED` | `UNKNOWN` | `NOT_SPECIFIED` | `AMBIGUOUS`

Use `null` on factual fields (e.g. `nullable`) when the text does not specify, plus `*_certainty`.

## Stage 1 — Entities

| Field | Notes |
|-------|--------|
| `entity_id` | `E001`, … stable within sample |
| `name_ar` / `name_en` | Display / canonical names |
| `entity_type` | `strong` \| `weak` |
| `owner_entity_id` | For weak entities |
| `evidence` | Mandatory |

## Stage 2 — Attributes

| Field | Notes |
|-------|--------|
| `attribute_id` | `A001`, … |
| `data_type` | string, integer, decimal, boolean, date, datetime, text, unknown |
| `key_type` | PK, FK, PK_FK, CK, UNIQUE, none |
| `is_candidate_key` / `is_unique` | Candidate / uniqueness |
| `is_composite` / `is_multivalued` / `is_derived` | May all be true in combinations |
| `nullable` | boolean or `null` |
| `references` | FK target `{entity_id, attribute_id}` |

One PK per entity (may be composite via multiple PK attrs or documented composite). Multiple candidate keys allowed.

## Stage 3 — Relationships

| Field | Notes |
|-------|--------|
| `relationship_id` | `R001`, … |
| `cardinality` | 1:1, 1:N, N:1, M:N, unknown |
| `participation` | Map of entity_id → mandatory/optional/… (**not** the same as cardinality) |
| `is_identifying` | Weak-entity identifying relationship |

## Stage 4 — Logical ERD

Compose stages 1–3. Resolve M:N with `is_junction: true` entities. Keep `source_*` links. Do not invent facts; preserve uncertainty via nullable/`notes`.

## Provenance & validation

| Field | Values |
|-------|--------|
| `generation_method` | hybrid, template, synthetic, human |
| `review_status` | pending, approved, rejected, needs_revision |
| `structural_valid` | JSON Schema pass |
| `semantic_valid` | boolean or `null` until checked |
| `human_reviewed` | boolean |
