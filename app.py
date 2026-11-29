import streamlit as st

st.set_page_config(page_title='RAG-ассистент', layout='wide')


def home():
    st.title('RAG-ассистент для внутренней базы знаний')
    st.info('Выберите страницу слева: Поиск, Метрики, Документы, Разметка.')


# Русские названия страниц без изменения имён файлов.
if hasattr(st, 'navigation') and hasattr(st, 'Page'):
    page = st.navigation([
        st.Page(home, title='Главная', default=True),
        st.Page('pages/1_search.py', title='Поиск'),
        st.Page('pages/2_metrics.py', title='Метрики'),
        st.Page('pages/3_documents.py', title='Документы'),
        st.Page('pages/4_labeling.py', title='Разметка'),
    ])
    page.run()
else:
    # В Streamlit до 1.36 используется стандартная навигация из pages/.
    home()
