# AR2ERD Annotation Guidelines (draft 0.1)

Status: **draft** — expand after Schema v1.0 approval.

## Principles

1. Annotate only what the Arabic text supports.
2. Prefer `null` + certainty (`NOT_SPECIFIED` / `AMBIGUOUS`) over inventing facts.
3. Every entity, attribute, and relationship needs **evidence** spans on `requirement_text`.
4. Separate **Explicit** vs **Inferred**; record `inference_rule` when inferring (e.g. PK from identifier phrasing).
5. Keep stable IDs (`E###`, `A###`, `R###`) across stages.
6. Do not conflate **cardinality** and **participation**.
7. Stage 4 produces **Logical ERD** by composing prior stages (M:N → junction when relationalized).

## Entity rules (Stage 1)

- Prefer strong entities that persist independently.
- Mark weak entities with `entity_type: weak` and `owner_entity_id`.
- Do not promote roles/events to entities unless they hold independent data.

## Attribute rules (Stage 2)

- Support simple / composite / multivalued / derived (flags may overlap).
- One primary key per entity (simple or composite); candidate keys allowed.
- If nullability or datatype is unstated → `null` / `unknown` + certainty.

## Relationship rules (Stage 3)

- Link via `entity_id`, not names alone.
- If only one side of multiplicity is stated → mark `cardinality_certainty: AMBIGUOUS`.

## ERD rules (Stage 4)

- No new business facts.
- Preserve uncertainty (e.g. missing PK stays missing unless a documented inference rule is applied and labeled).

## Review workflow

1. Structural validation (`scripts/validate_samples.py`)
2. Semantic checks (FK targets, ID consistency)
3. Human review → set `validation.human_reviewed` and `provenance.review_status`
