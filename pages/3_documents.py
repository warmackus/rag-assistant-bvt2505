import streamlit as st
from src.frontend_data import DOCS, list_documents

st.title('Документы')
st.write('PDF-файлы, доступные в базе знаний.')

documents = list_documents()
st.metric('Всего документов', len(documents))

if not documents:
    st.info('В папке data/docs пока нет PDF-документов.')
else:
    rows = [
        {'Файл': path.relative_to(DOCS).as_posix(),
         'Размер (КБ)': round(path.stat().st_size / 1024, 1)}
        for path in documents
    ]
    st.table(rows)
