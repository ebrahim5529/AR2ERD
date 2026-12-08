# AR2ERD Schema decisions (reference)

## Keys

- One Primary Key per entity (simple or composite columns).
- Multiple Candidate Keys + Unique Constraints allowed.
- Never multiple independent Primary Keys on the same entity.

## Attribute kinds

| Kind | Meaning |
|------|---------|
| SIMPLE | Not meaningfully subdivided |
| COMPOSITE | Has parts (Address → City, Street, …) |
| MULTIVALUED | Multiple values per entity |
| DERIVED | Computed from others |

Kinds may **overlap** (e.g. composite + multivalued). Use flags / multi-label fields, not a single exclusive enum when both apply.

## Incomplete / uncertain information

| Status | Meaning |
|--------|---------|
| EXPLICIT | Clear in text |
| INFERRED | Documented rule |
| UNKNOWN | Unknown |
| NOT_SPECIFIED | Text silent |
| AMBIGUOUS | Multiple readings |

Never invent facts. Prefer `null` + certainty over forced guesses.

## Evidence (mandatory)

Every entity, attribute, and relationship needs spans on the original `requirement_text` (Unicode/Arabic-safe offsets):

- `source_text`, `start_char`, `end_char`
- `extraction_method`: `explicit` | `inferred`
- `inference_rule` when inferred
- `confidence`: number or `null` (gold)

## Logical ERD (Stage 4)

Target is **Logical ERD**: entities, attributes, keys, relationships, FKs.  
M:N → junction entity when relationalized.  
Do not invent facts in Stage 4; compose Stages 1–3 and preserve uncertainty.

## Cardinality vs Participation

Store separately (e.g. `cardinality: "M:N"`, `participation: { "E001": "optional", ... }`).
