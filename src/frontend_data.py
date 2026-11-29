"""Работа с файлами, необходимыми страницам Streamlit."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'data' / 'docs'
CHUNKS = ROOT / 'data' / 'chunks.jsonl'
GOLD = ROOT / 'data' / 'gold.jsonl'


def load_chunks(path=CHUNKS):
    chunks = []
    with path.open(encoding='utf-8-sig') as file:
        for number, line in enumerate(file, 1):
            if not line.strip():
                continue
            chunk = json.loads(line)
            if not isinstance(chunk, dict) or not {'id', 'text', 'source', 'chunk_num'} <= chunk.keys():
                raise ValueError(f'Некорректный фрагмент в строке {number}')
            chunks.append(chunk)
    return chunks


def list_documents(directory=DOCS):
    if not directory.is_dir():
        return []
    return sorted((p for p in directory.rglob('*')
                   if p.is_file() and p.suffix.lower() == '.pdf'),
                  key=lambda p: str(p).lower())


def save_label(query, relevant_ids, path=GOLD):
    query = query.strip()
    if not query or not relevant_ids:
        raise ValueError('Укажите вопрос и хотя бы один правильный фрагмент.')
    record = {'query': query, 'relevant_ids': list(dict.fromkeys(relevant_ids))}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as file:
        file.write(json.dumps(record, ensure_ascii=False) + '\n')
    return record
