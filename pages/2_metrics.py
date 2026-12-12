import streamlit as st
import pandas as pd
import json
import os

st.set_page_config(page_title="Метрики", layout="wide")

st.title("📊 Метрики поиска")
st.markdown("Дашборд с оценкой качества поиска (Precision@3 и Recall@3).")

METRICS_FILE = "data/metrics.json"

if not os.path.exists(METRICS_FILE):
    st.warning("⚠️ Файл с метриками не найден. Пожалуйста, запустите скрипт оценки: `python -m src.evaluate`")
else:
    with open(METRICS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Достаем средние значения
    avg_precision = data.get("avg_precision", 0.0)
    avg_recall = data.get("avg_recall", 0.0)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Средняя Precision@3", value=f"{avg_precision:.2%}")
    with col2:
        st.metric(label="Средняя Recall@3", value=f"{avg_recall:.2%}")
    
    st.subheader("Детализация по вопросам")
    
    if "details" in data and len(data["details"]) > 0:
        df = pd.DataFrame(data["details"])
        st.dataframe(df, use_container_width=True)
        
        if "precision" in df.columns:
            st.bar_chart(df, x=df.columns[0], y="precision")
    else:
        st.info("Нет детальной информации по вопросам (поле 'details' отсутствует в JSON).")