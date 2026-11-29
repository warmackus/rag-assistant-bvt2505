import streamlit as st

st.title('Поиск по базе знаний')
st.write('Введите вопрос, чтобы найти подходящие фрагменты документов.')

with st.form('search_form'):
    query = st.text_input('Ваш вопрос')
    submitted = st.form_submit_button('Найти')

if submitted:
    st.session_state.pop('search_results', None)
    st.session_state.pop('search_query', None)
    if not query.strip():
        st.warning('Введите вопрос.')
    else:
        try:
            from src.index import search

            with st.spinner('Поиск документов...'):
                results = list(search(query.strip(), k=3))
            st.session_state['search_results'] = results
            st.session_state['search_query'] = query.strip()
        except (ImportError, FileNotFoundError) as error:
            st.warning('Поисковый модуль или индекс пока недоступен.')
            st.caption(str(error))
        except Exception as error:
            st.error(f'Не удалось выполнить поиск: {error}')

if 'search_results' in st.session_state:
    results = st.session_state['search_results']
    st.subheader('Результаты поиска')
    st.text(f"Вопрос: {st.session_state['search_query']}")
    if not results:
        st.info('Подходящие фрагменты не найдены.')
    for number, result in enumerate(results, 1):
        st.markdown(f'**Результат {number}**')
        st.text(f"Источник: {result['source']} | Фрагмент: {result['chunk_num']}")
        st.caption(f"Релевантность: {float(result['score']):.3f}")
        st.write(result['text'])
        st.divider()
