"""Подготовка данных: raw-архивы -> PDF в data/docs/.

Что делает:
1. распаковывает все .zip из data/raw/ в data/raw/_unzipped/<имя архива>/;
2. копирует все Data1_10_*.pdf (в том числе из вложенных папок) в data/docs/;
3. печатает отчёт: сколько архивов распаковано, сколько PDF в data/docs/.

Запуск из корня репозитория:
    python -m src.prepare_data

PDF и data/raw/ в git не коммитятся (см. .gitignore).
"""

import shutil
import sys
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DOCS_DIR = PROJECT_ROOT / "data" / "docs"
UNZIP_DIR = RAW_DIR / "_unzipped"

PDF_PREFIX = "Data1_10_"


def unpack_archives(raw_dir: Path = RAW_DIR, unzip_dir: Path = UNZIP_DIR) -> int:
    """Распаковывает все .zip из raw_dir. Возвращает число распакованных архивов."""
    count = 0
    for archive in sorted(raw_dir.glob("*.zip")):
        try:
            with zipfile.ZipFile(archive) as zf:
                zf.extractall(unzip_dir / archive.stem)
        except zipfile.BadZipFile:
            print(f"[!] {archive.name}: повреждённый архив, пропускаю")
            continue
        count += 1
    return count


def copy_pdfs(raw_dir: Path = RAW_DIR, docs_dir: Path = DOCS_DIR) -> list[Path]:
    """Копирует Data1_10_*.pdf из raw_dir (рекурсивно) в docs_dir."""
    docs_dir.mkdir(parents=True, exist_ok=True)
    found = sorted(raw_dir.rglob(f"{PDF_PREFIX}*.pdf"), key=lambda p: p.name)
    copied = []
    for src in found:
        dst = docs_dir / src.name
        shutil.copy2(src, dst)
        copied.append(dst)
    return copied


def main() -> int:
    if not RAW_DIR.is_dir():
        print(f"[!] Папка {RAW_DIR.relative_to(PROJECT_ROOT)} не найдена.")
        print("    Создайте её и положите туда архив с PDF (см. README, «Подготовка данных»).")
        return 1

    archives = unpack_archives()
    pdfs = copy_pdfs()

    print("=== Отчёт prepare_data ===")
    print(f"Распаковано архивов:        {archives}")
    print(f"PDF {PDF_PREFIX}*.pdf в data/docs/: {len(pdfs)}")

    if not pdfs:
        print(f"[!] Не найдено ни одного {PDF_PREFIX}*.pdf — положите архивы/PDF в data/raw/.")
        return 1

    print("Готово.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
