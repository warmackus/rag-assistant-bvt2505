from collections import Counter

import streamlit as st
from src.frontend_data import DOCS, list_documents, load_chunks

st.title('Документы')
try:
    documents = list_documents()
except OSError as error:
    st.warning(f'Не удалось прочитать папку data/docs: {error}')
    documents = []
try:
    chunks = load_chunks()
    counts = Counter(chunk['source'] for chunk in chunks)
except (OSError, ValueError) as error:
    counts = None
    st.warning(f'Статистика чанков недоступна: {error}')

left, middle, right = st.columns(3)
left.metric('PDF на диске', len(documents))
middle.metric('Документов в индексе', len(counts) if counts is not None else '—')
right.metric('Всего чанков', sum(counts.values()) if counts is not None else '—')
if not documents:
    st.info('В data/docs нет исходных PDF. Документы могут оставаться доступными в индексе.')

rows = []
matched = set()
for path in documents:
    relative = path.relative_to(DOCS).as_posix()
    candidates = [] if counts is None else [source for source in counts
        if source.replace(chr(92), '/').casefold() == relative.casefold()]
    if counts is not None and not candidates:
        candidates = [source for source in counts
            if source.replace(chr(92), '/').rsplit('/', 1)[-1].casefold() == path.name.casefold()]
        if sum(p.name.casefold() == path.name.casefold() for p in documents) > 1:
            candidates = []
    matched.update(candidates)
    rows.append({'Файл': relative, 'PDF на диске': 'Да',
                 'Чанков': sum(counts[s] for s in candidates) if counts is not None else None})
if counts is not None:
    rows.extend({'Файл': source, 'PDF на диске': 'Нет', 'Чанков': count}
                for source, count in sorted(counts.items()) if source not in matched)
if rows:
    st.dataframe(rows, use_container_width=True)
else:
    st.info('Нет документов для отображения.')
