# Архитектура

## Схема пайплайна
документы → чанки → TF-IDF индекс → search(query, k) → Streamlit

## Контракты данных
- `chunks.jsonl`: {"id": int, "text": str, "source": str, "chunk_num": int}
- `search(query, k)` → [{"id", "text", "source", "chunk_num", "score"}]
- `gold.jsonl`: {"query": str, "relevant_ids": [int]}
- `metrics.json`: [{"query": str, "precision@3": float, "recall@3": float}]
