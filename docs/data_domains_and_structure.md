# مجال البيانات وشكلها — AR2ERD

## قراران منفصلان

| | Pretraining | AR2ERD Domain |
|--|-------------|---------------|
| الهدف | تعلّم اللغة العربية | تحليل المتطلبات → ERD |
| المجال | عام | System Analysis & DB Modeling |
| الشكل | نص متصل | Input / Output متعدد المراحل |
| Evidence | غير مطلوب | إلزامي |
| Entities / Relations / ERD | لا | نعم |
| Schema | `schemas/pretraining_schema.json` | `schemas/dataset_schema.json` |

## مجالات التوسيم (Domain corpus)

| المجال | `domain` | هدف 10K |
|--------|----------|---------|
| التعليم | `education` | 1,500 |
| التجارة والمبيعات | `ecommerce` | 1,500 |
| الموارد البشرية | `hr` | 1,200 |
| الصحة | `healthcare` | 1,200 |
| إدارة المشاريع | `projects` | 1,000 |
| المكتبات | `library` | 1,000 |
| الحجوزات | `reservations` | 1,000 |
| الخدمات العامة | `general` | 1,600 |

إضافات مسموحة: `banking`, `inventory`.

## سلم الأحجام

Prototype 100 → Pilot **1,000** → V1 5,000 → V2 **10,000** → V3 20–30K حسب التقييم.

Pretraining تجريبي: **50–100M tokens** نصوص عربية عامة.

## التقسيم

80% train / 10% val / 10% test حسب `scenario_id` أو عائلة القالب.

## التنظيم على القرص

```
data/
  pretraining/
    arabic_general.jsonl
    arabic_educational.jsonl
    arabic_scientific.jsonl
  domain_training/
    requirements_master.jsonl
    entity_extraction/
    attribute_extraction/
    relationship_extraction/
    erd_generation/
```

## بناء النموذج من الصفر

Decoder-only Transformer صغير → Pretraining على العربية العامة → تخصص AR2ERD على المهام الأربع.
لا تخلط ملفي JSONL بين المجموعتين.
