"""Проверка data/chunks.jsonl на соответствие контракту.

Проверки:
- каждая строка — валидный JSON-объект;
- набор полей ровно {"id", "text", "source", "chunk_num"} (нет лишних и нет пропущенных);
- id — целые числа, идут подряд с 0;
- text — непустая строка, не длиннее 300 слов, без дубликатов среди чанков;
- source — непустая строка, chunk_num — целое число >= 1.

Запуск из корня репозитория:
    python -m src.validate_chunks [путь/к/chunks.jsonl]

Код возврата: 0 — ошибок нет, 1 — есть ошибки.
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CHUNKS_PATH = PROJECT_ROOT / "data" / "chunks.jsonl"

ALLOWED_FIELDS = {"id", "text", "source", "chunk_num"}
MAX_WORDS = 300
MAX_ERRORS_SHOWN = 50


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate(path: Path) -> tuple[int, int, list[str]]:
    """Возвращает (число чанков, число документов, список ошибок)."""
    errors: list[str] = []
    sources: set[str] = set()
    seen_texts: dict[str, int] = {}
    count = 0

    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                errors.append(f"строка {line_no}: пустая строка")
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"строка {line_no}: невалидный JSON ({exc.msg})")
                continue
            if not isinstance(row, dict):
                errors.append(f"строка {line_no}: ожидался JSON-объект")
                continue

            expected_id = count
            count += 1

            fields = set(row)
            if fields != ALLOWED_FIELDS:
                extra = sorted(fields - ALLOWED_FIELDS)
                missing = sorted(ALLOWED_FIELDS - fields)
                if extra:
                    errors.append(f"строка {line_no}: лишние поля {extra}")
                if missing:
                    errors.append(f"строка {line_no}: нет полей {missing}")

            chunk_id = row.get("id")
            if not _is_int(chunk_id):
                errors.append(f"строка {line_no}: id должен быть int, а не {chunk_id!r}")
            elif chunk_id != expected_id:
                errors.append(f"строка {line_no}: id={chunk_id}, ожидалось {expected_id} (id подряд с 0)")

            text = row.get("text")
            if not isinstance(text, str):
                errors.append(f"строка {line_no} (id={chunk_id}): text должен быть строкой")
            elif not text.strip():
                errors.append(f"строка {line_no} (id={chunk_id}): пустой text")
            else:
                words = len(text.split())
                if words > MAX_WORDS:
                    errors.append(f"строка {line_no} (id={chunk_id}): {words} слов (> {MAX_WORDS})")
                if text in seen_texts:
                    errors.append(
                        f"строка {line_no} (id={chunk_id}): дубликат text чанка со строки {seen_texts[text]}"
                    )
                else:
                    seen_texts[text] = line_no

            source = row.get("source")
            if not isinstance(source, str) or not source.strip():
                errors.append(f"строка {line_no} (id={chunk_id}): source должен быть непустой строкой")
            else:
                sources.add(source)

            chunk_num = row.get("chunk_num")
            if not _is_int(chunk_num) or chunk_num < 1:
                errors.append(f"строка {line_no} (id={chunk_id}): chunk_num должен быть int >= 1")

    return count, len(sources), errors


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CHUNKS_PATH
    if not path.is_file():
        print(f"[!] Файл не найден: {path}")
        return 1

    count, docs, errors = validate(path)

    print("=== Отчёт validate_chunks ===")
    print(f"Файл:      {path}")
    print(f"Чанков:    {count}")
    print(f"Документов: {docs}")
    if errors:
        print(f"Ошибок:    {len(errors)}")
        for err in errors[:MAX_ERRORS_SHOWN]:
            print(f"  - {err}")
        if len(errors) > MAX_ERRORS_SHOWN:
            print(f"  ... и ещё {len(errors) - MAX_ERRORS_SHOWN}")
        return 1

    print("Ошибок нет.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
