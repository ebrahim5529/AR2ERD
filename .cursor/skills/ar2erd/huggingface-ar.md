# Hugging Face — AR2ERD

## Hub

Public: `Ebrahim5529/AR2ERD-Dataset` (domain pilot ~1K).  
Keep **pretraining** corpus in separate Hub repo or dataset config later (e.g. `AR2ERD-Pretraining`) — do not merge with labeled ERD rows.

## Priority now

1. Domain Schema v1.0 + Pilot quality  
2. Pretraining Schema v1.0 + seed JSONL  
3. Gradual scale toward 10K domain samples  
4. Separate general-Arabic collection for 50–100M tokens  

## Tools

`datasets`, later `tokenizers` / `transformers` for from-scratch training loops in PyTorch.
