"""Нарезка документов из data/docs/ на чанки.

Запуск из корня репозитория:
    python -m src.chunking

Результат: data/chunks.jsonl, по одному JSON-объекту на строку:
    {"id": int, "text": str, "source": str, "chunk_num": int}

id        - сквозной номер чанка по всем документам (с 0)
source    - имя файла-источника
chunk_num - номер чанка внутри документа (с 1)
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "data" / "docs"
OUTPUT_PATH = ROOT / "data" / "chunks.jsonl"

CHUNK_SIZE = 300  # слов в чанке
OVERLAP = 50      # слов перекрытия между соседними чанками

# Служебные строки, попавшие в PDF при сохранении страницы с сайта
NOISE_LINES = re.compile(
    r"^\s*(В раздел Документация|Распечатать)\s*$", re.MULTILINE
)


def read_pdf(path: Path) -> str:
    """Текст всех страниц PDF (pymupdf)."""
    try:
        import pymupdf
    except ImportError:  # старые версии pymupdf
        import fitz as pymupdf

    parts = []
    with pymupdf.open(path) as doc:
        for page in doc:
            parts.append(page.get_text())
    return "\n".join(parts)


def read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def read_docx(path: Path) -> str:
    from docx import Document  # python-docx

    return "\n".join(p.text for p in Document(path).paragraphs)


READERS = {".pdf": read_pdf, ".txt": read_txt, ".docx": read_docx}


def clean_text(text: str) -> str:
    """Убирает служебные строки и лишние пробелы/переносы."""
    text = NOISE_LINES.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def split_into_chunks(text: str, size: int = CHUNK_SIZE, overlap: int = OVERLAP):
    """Режет текст на куски по `size` слов; соседние куски пересекаются на `overlap` слов."""
    if overlap >= size:
        raise ValueError("overlap должен быть меньше size")
    words = text.split()
    step = size - overlap
    chunks = []
    start = 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):  # дошли до конца, хвост уже в последнем чанке
            break
        start += step
    return chunks


def build_chunks(docs_dir: Path = DOCS_DIR) -> list[dict]:
    files = sorted(p for p in docs_dir.iterdir() if p.suffix.lower() in READERS)
    if not files:
        raise SystemExit(f"В {docs_dir} нет документов (.pdf/.txt/.docx)")

    records = []
    next_id = 0
    for path in files:
        try:
            text = clean_text(READERS[path.suffix.lower()](path))
        except Exception as exc:  # битый файл не должен ронять весь скрипт
            print(f"[!] Пропускаю {path.name}: {exc}", file=sys.stderr)
            continue

        chunks = split_into_chunks(text)
        if not chunks:
            print(f"[!] {path.name}: текста нет (скан?), пропускаю", file=sys.stderr)
            continue

        for num, chunk in enumerate(chunks, start=1):
            records.append(
                {"id": next_id, "text": chunk, "source": path.name, "chunk_num": num}
            )
            next_id += 1
        print(f"{path.name}: {len(chunks)} чанков")
    return records


def main() -> None:
    records = build_chunks()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    n_docs = len({r["source"] for r in records})
    print(f"\nГотово: {len(records)} чанков из {n_docs} документов -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
