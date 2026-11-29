import streamlit as st
from src.frontend_data import load_chunks, save_label

st.title('Разметка данных')
st.write('Введите вопрос и отметьте фрагменты с правильным ответом.')

try:
    chunks = load_chunks()
except FileNotFoundError:
    st.info('Файл data/chunks.jsonl пока не создан.')
    st.stop()
except (OSError, ValueError) as error:
    st.error(f'Не удалось загрузить фрагменты: {error}')
    st.stop()

if not chunks:
    st.info('Нет фрагментов для разметки.')
    st.stop()

with st.form('labeling_form'):
    query = st.text_input('Вопрос')
    relevant_ids = []

    for chunk in chunks:
        label = f"{chunk['source']} | Фрагмент {chunk['chunk_num']}"
        if st.checkbox(label, key=f"label_chunk_{chunk['id']}"):
            relevant_ids.append(chunk['id'])
        with st.expander('Текст фрагмента'):
            st.write(chunk['text'])

    submitted = st.form_submit_button('Сохранить разметку')

if submitted:
    try:
        save_label(query, relevant_ids)
    except ValueError as error:
        st.warning(str(error))
    except OSError as error:
        st.error(f'Не удалось сохранить разметку: {error}')
    else:
        st.success('Разметка сохранена в data/gold.jsonl.')
