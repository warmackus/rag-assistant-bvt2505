import json
from pathlib import Path

import pandas as pd
import streamlit as st

st.title('Метрики поиска')
metrics_path = Path(__file__).resolve().parents[1] / 'data' / 'metrics.json'
try:
    data = json.loads(metrics_path.read_text(encoding='utf-8'))
    # The existing src.evaluate writes a list; also accept the documented object.
    details = data if isinstance(data, list) else data['details']
    if not details:
        st.info('Нет результатов оценки. Запустите python -m src.evaluate.')
        st.stop()
    df = pd.DataFrame(details)
    required = ['query', 'precision@3', 'recall@3']
    if not set(required) <= set(df.columns):
        raise ValueError('В файле метрик отсутствуют необходимые столбцы.')
    for key in required[1:]:
        df[key] = pd.to_numeric(df[key], errors='raise')
        if not df[key].between(0, 1).all():
            raise ValueError('Метрики должны быть числами от 0 до 1.')
except (OSError, ValueError, TypeError, KeyError) as error:
    st.warning(f'Метрики недоступны. Запустите `python -m src.evaluate`. ({error})')
    st.stop()

left, right = st.columns(2)
left.metric('Средняя Precision@3', f"{df['precision@3'].mean():.2%}")
right.metric('Средняя Recall@3', f"{df['recall@3'].mean():.2%}")
st.caption(f'Оценено вопросов: {len(df)}. Расчёт по существующим relevant_ids из gold.jsonl.')
st.subheader('Результаты по вопросам')
st.dataframe(df[required], use_container_width=True)
chart = df[['precision@3', 'recall@3']].copy()
chart.index = [f'Вопрос {i + 1}' for i in range(len(chart))]
st.bar_chart(chart)
