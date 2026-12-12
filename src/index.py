"""TF-IDF поиск по чанкам из data/chunks.jsonl.

Ожидаемый формат одной строки JSONL:
{"id": "chunk-1", "text": "Текст фрагмента", "source": "guide.pdf", "chunk_num": 1}

Из корня проекта можно использовать:
    from src.index import search
    results = search("Как оформить отпуск?", k=3)
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CHUNKS_PATH = PROJECT_ROOT / "data" / "chunks.jsonl"


class TFIDFSearch:
    """Загружает chunks.jsonl, строит TF-IDF-индекс и ищет похожие чанки."""

    def __init__(self, chunks_path: Optional[Path] = None) -> None:
        self.chunks_path = Path(chunks_path) if chunks_path else DEFAULT_CHUNKS_PATH
        self.chunks = self._load_chunks(self.chunks_path)

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            token_pattern=r"(?u)\b\w+\b",  # поддерживает кириллицу и слова из 1 символа
        )

        texts = [chunk["text"] for chunk in self.chunks]
        try:
            self.tfidf_matrix = self.vectorizer.fit_transform(texts)
        except ValueError as exc:
            raise ValueError(
                "Не удалось построить TF-IDF-индекс: проверьте, что в chunks.jsonl "
                "есть непустые тексты."
            ) from exc

    @staticmethod
    def _load_chunks(path: Path) -> List[Dict[str, Any]]:
        if not path.is_file():
            raise FileNotFoundError(
                "Файл с чанками не найден: {}. Ожидается data/chunks.jsonl "
                "в корне проекта.".format(path)
            )

        chunks: List[Dict[str, Any]] = []
        with path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue

                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        "Некорректный JSON в {} на строке {}: {}".format(
                            path, line_number, exc
                        )
                    ) from exc

                if not isinstance(item, dict):
                    raise ValueError(
                        "Строка {} в {} должна содержать JSON-объект.".format(
                            line_number, path
                        )
                    )

                text = item.get("text")
                if not isinstance(text, str) or not text.strip():
                    raise ValueError(
                        "В строке {} файла {} отсутствует непустое поле 'text'.".format(
                            line_number, path
                        )
                    )

                # Сохраняем единый интерфейс результата даже при отсутствии
                # необязательных метаданных в исходном JSONL.
                chunks.append(
                    {
                        "id": item.get("id", item.get("chunk_id", str(len(chunks)))),
                        "text": text,
                        "source": item.get("source", item.get("filename", "")),
                        "chunk_num": item.get("chunk_num", item.get("chunk_index", len(chunks))),
                    }
                )

        if not chunks:
            raise ValueError("В файле {} нет ни одного чанка.".format(path))

        return chunks

    def search(self, query: str, k: int = 3) -> List[Dict[str, Any]]:
        """Возвращает до k наиболее похожих чанков с cosine/TF-IDF score."""
        if not isinstance(query, str) or not query.strip():
            return []
        if not isinstance(k, int):
            raise TypeError("Параметр k должен быть целым числом.")
        if k <= 0:
            return []

        query_vector = self.vectorizer.transform([query])
        # Если в запросе нет слов из словаря документов, совпадений нет.
        if query_vector.nnz == 0:
            return []

        scores = cosine_similarity(query_vector, self.tfidf_matrix).ravel()
        # Отбрасываем чанки с нулевым совпадением: иначе в выдачу попадут
        # произвольные документы, не содержащие ни одного термина запроса.
        ranked_indices = scores.argsort()[::-1]
        best_indices = [index for index in ranked_indices if scores[index] > 0][:k]

        results: List[Dict[str, Any]] = []
        for index in best_indices:
            chunk = self.chunks[int(index)]
            results.append(
                {
                    "id": chunk["id"],
                    "text": chunk["text"],
                    "source": chunk["source"],
                    "chunk_num": chunk["chunk_num"],
                    "score": float(scores[index]),
                }
            )

        return results


# Лениво создаём индекс при первом вызове search(), чтобы импорт модуля
# не требовал немедленного наличия chunks.jsonl.
_default_engine: Optional[TFIDFSearch] = None


def search(query: str, k: int = 3) -> List[Dict[str, Any]]:
    """Ищет по data/chunks.jsonl и возвращает top-k чанков.

    Для тестов или нестандартного расположения файла можно создать
    собственный объект TFIDFSearch(chunks_path=...).
    """
    global _default_engine
    if _default_engine is None:
        _default_engine = TFIDFSearch()
    return _default_engine.search(query, k=k)


if __name__ == "__main__":
    results = search("тестовый запрос", k=3)
    print(results)