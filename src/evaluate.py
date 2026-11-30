"""Метрики качества поиска.

Запуск: python -m src.evaluate
Читает data/gold.jsonl, вызывает search() из src.index, пишет data/metrics.json.
"""

import json
from pathlib import Path

from src.index import search

GOLD_PATH = Path("data/gold.jsonl")
METRICS_PATH = Path("data/metrics.json")
K = 3


def precision_at_k(retrieved_ids: list, relevant_ids: set, k: int) -> float:
    """Доля правильных среди топ-k выданных."""
    top = retrieved_ids[:k]
    if not top:
        return 0.0
    return sum(1 for r in top if r in relevant_ids) / k


def recall_at_k(retrieved_ids: list, relevant_ids: set, k: int) -> float:
    """Доля найденных правильных среди всех правильных."""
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

        hits = search(query, k=K)
        retrieved_ids = [h["id"] for h in hits]

        results.append({
            "query": query,
            "precision@3": precision_at_k(retrieved_ids, relevant, K),
            "recall@3": recall_at_k(retrieved_ids, relevant, K),
        })

    if not results:
        print(f"Все {skipped} вопросов пропущены: в gold.jsonl нет relevant_ids")
        return

    METRICS_PATH.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    avg_p = sum(r["precision@3"] for r in results) / len(results)
    avg_r = sum(r["recall@3"] for r in results) / len(results)
    print(f"Оценено вопросов: {len(results)} (пропущено: {skipped})")
    print(f"Средний precision@3: {avg_p:.3f}")
    print(f"Средний recall@3: {avg_r:.3f}")
    print(f"Сохранено → {METRICS_PATH}")


if __name__ == "__main__":
    main()
