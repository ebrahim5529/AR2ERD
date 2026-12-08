# From-scratch Arabic LLM plan (AR2ERD)

## Two training phases

1. **Pretraining** on General Arabic (unlabeled / weakly labeled text).
2. **Domain specialization** on AR2ERD multi-stage labeled requirements → Logical ERD.

Do not treat 10K ERD samples as a substitute for language pretraining.

## Pretraining row shape

See `schemas/pretraining_schema.json`.

```json
{
  "doc_id": "AR_PRE_000001",
  "language": "ar",
  "source": "educational",
  "text": "تعد قواعد البيانات من العناصر الأساسية في نظم المعلومات..."
}
```

## Domain row shape

Full master sample per `schemas/dataset_schema.json` (stages 1–4 + evidence). Derive task views:

| Task | Input | Target |
|------|--------|--------|
| Entities | requirement | stage_1 JSON |
| Attributes | requirement + entities | stage_2 JSON |
| Relationships | requirement + prior | stage_3 JSON |
| ERD | requirement + prior | stage_4 JSON |

## Sizing ladder

Prototype 100 → Pilot 1K → V1 5K → V2 10K → V3 20–30K (if justified).

General Arabic pilot: 50–100M tokens before larger corpora.

## Model sketch

Decoder-only Transformer ~10–30M params, 6 layers, 6 heads, d=384, ctx=512, vocab 16–24K.
