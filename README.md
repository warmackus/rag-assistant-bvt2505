# RAG-ассистент для внутренней базы знаний

Проект №3 «ИИ-ассистент для внутренней базы знаний» (RAG-прототип), партнёр — Сбер.
Команда БВТ2501-06, 5 человек.

## О проекте

Прототип поисковой системы по внутренним документам: пользователь задаёт вопрос
на естественном языке, система находит релевантные фрагменты документов и
показывает их с указанием источника.

## Стек

- Python 3.10+
- scikit-learn (TF-IDF, косинусное сходство)
- Streamlit (интерфейс)
- Docker (упаковка)

## Структура
.
├── app.py # главная страница Streamlit
├── pages/ # страницы Streamlit
│ ├── 1_search.py # поиск по документам
│ ├── 2_metrics.py # дашборд метрик precision@k / recall@k
│ ├── 3_documents.py # список загруженных документов
│ └── 4_labeling.py # форма разметки эталонных ответов
├── src/
│ ├── chunking.py # нарезка документов на чанки
│ ├── index.py # TF-IDF индекс и функция search(query, k)
│ └── evaluate.py # расчёт метрик
├── data/
│ ├── docs/ # исходные документы
│ ├── chunks.jsonl # результат нарезки (генерируется)
│ ├── gold.jsonl # эталонная разметка вопросов
│ └── metrics.json # результаты оценки (генерируется)
├── docs/ # interview.md, scenarios.md, architecture.md
├── notebooks/ # эксперименты
├── requirements.txt
├── Dockerfile
└── .gitignore

text

## Запуск через Docker

Для запуска проекта вам понадобятся установленные [Docker](https://www.docker.com/products/docker-desktop/) и Docker Compose.

1. Склонируйте репозиторий и перейдите в папку проекта:
   ```bash
   git clone https://github.com/warmackus/rag-assistant-bvt2505
   cd rag-assistant-bvt2505
   
## Быстрый старт


```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.chunking           # нарезать документы из data/docs/
streamlit run app.py             # запустить интерфейс
Контракты данных
chunks.jsonl: {"id": int, "text": str, "source": str, "chunk_num": int}

search(query: str, k: int) -> list[dict]:
[{"id": int, "text": str, "source": str, "chunk_num": int, "score": float}]

gold.jsonl: {"query": str, "relevant_ids": [int, ...]}

metrics.json: [{"query": str, "precision@3": float, "recall@3": float}]

Метрики
Precision@k — доля релевантных среди топ-k выданных фрагментов.

Recall@k — доля найденных релевантных среди всех релевантных.

Команда и роли
Роль	Зона ответственности
Product Owner + Тимлид	Требования, разметка, метрики, отчёт, презентация
Data Engineer	Документы, чанкинг, chunks.jsonl
Data Scientist	Индекс, search(), эксперименты с методами
MLOps / Backend	Docker, requirements.txt, запуск, README
Frontend / Визуализатор	Streamlit-страницы, дашборд метрик, скриншоты
Правила работы с git
Никто не пушит в main напрямую.

Каждая задача — отдельная ветка от main: номер-задачи-краткое-описание.

Готово → Pull Request → тимлид проверяет → merge в main.
