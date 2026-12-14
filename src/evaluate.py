"""Метрики качества поиска. Владелец: PO/Тимлид.

Запуск: python -m src.evaluate
Читает data/gold.jsonl, вызывает search() из src.index, пишет data/metrics.json.
"""

import json
from pathlib import Path

from src.index import search

GOLD_PATH = Path("data/gold.jsonl")
METRICS_PATH = Path("data/metrics.json")
K3 = 3
K10 = 10


def precision_at_k(retrieved_ids: list, relevant_ids: set, k: int) -> float:
    top = retrieved_ids[:k]
    if not top:
        return 0.0
    return sum(1 for r in top if r in relevant_ids) / k


def recall_at_k(retrieved_ids: list, relevant_ids: set, k: int) -> float:
    if not relevant_ids:
        return 0.0
    top = retrieved_ids[:k]
    return sum(1 for r in top if r in relevant_ids) / len(relevant_ids)


def main():
    if not GOLD_PATH.is_file():
        print(f"Нет файла {GOLD_PATH} — сначала заполните gold.jsonl")
        return

    gold = [
        json.loads(line)
        for line in GOLD_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not gold:
        print("gold.jsonl пустой — нечего оценивать")
        return

    results = []
    skipped = 0
    for item in gold:
        query = item.get("query", "")
        relevant = set(item.get("relevant_ids", []))
        if not relevant:
            skipped += 1
            continue

        hits = search(query, k=K10)
        retrieved_ids = [h["id"] for h in hits]

        results.append({
            "query": query,
            "precision@3": precision_at_k(retrieved_ids, relevant, K3),
            "recall@3": recall_at_k(retrieved_ids, relevant, K3),
            "precision@10": precision_at_k(retrieved_ids, relevant, K10),
            "recall@10": recall_at_k(retrieved_ids, relevant, K10),
        })

    if not results:
        print(f"Все {skipped} вопросов пропущены: в gold.jsonl нет relevant_ids")
        return

    METRICS_PATH.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    n = len(results)
    avg = {k: sum(r[k] for r in results) / n for k in
           ("precision@3", "recall@3", "precision@10", "recall@10")}

    print(f"Оценено вопросов: {n} (пропущено: {skipped})")
    for k, v in avg.items():
        print(f"Средний {k}: {v:.3f}")
    print(f"Сохранено → {METRICS_PATH}")


if __name__ == "__main__":
    main()