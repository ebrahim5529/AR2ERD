# Hugging Face بالعربية — AR2ERD Dataset Engineering

## قرارات النشر المعتمدة

- البيئة: **VS Code**
- Hub: **Public** (`AR2ERD-Dataset`) بعد اكتمال المراجعة — محلياً أولاً أثناء البناء
- التركيز الحالي: Dataset Engineering وليس Tokenizer/تدريب LLM

## أدوات الخط

| أداة | دور |
|------|-----|
| Hugging Face Datasets | تنظيم / تحميل / تقسيم / حفظ |
| Tokenizers | لاحقاً للعربية |
| Label Studio (اختياري) | مراجعة توسيم |
| Hugging Face Hub | إصدارات ونشر Public |

```bash
pip install datasets pandas pyarrow jsonschema
```

## Data Pipeline

1. Hybrid Synthetic Generation  
2. Annotation  
3. Validation  
4. HF Datasets structure  
5. Train/Val/Test (by scenario)  
6. Ready for PyTorch  

## Master + derived tasks

```
data/
├── processed/master_dataset.jsonl
├── entity_extraction/{train,validation,test}.jsonl
├── attribute_extraction/{train,validation,test}.jsonl
├── relationship_extraction/{train,validation,test}.jsonl
└── erd_generation/{train,validation,test}.jsonl
```

Illustrative load:

```python
from datasets import Dataset

data = [...]  # list of master records
dataset = Dataset.from_list(data)
dataset.save_to_disk("data/processed/ar2erd")
```

## HF learning lessons (project-tied)

1. Platform + account  
2. Datasets structure  
3. Build Dataset in Python  
4. Splits  
5. Publish Public Hub  
6. Load into PyTorch  

## YouTube / external playlists

Do not rate a playlist without visible video titles. Ask user for titles or screenshot before replacing the curated study path.
