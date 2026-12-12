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
   ```

## Быстрый старт

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.chunking           # нарезать документы из data/docs/
streamlit run app.py             # запустить интерфейс
```

## Подготовка данных

Исходные PDF в репозиторий не коммитятся — их нужно получить отдельно
и подготовить локально.

1. **Получите данные.** PDF документов `Data1_10_*.pdf` приходят архивом (`.zip`)
   или отдельными файлами — их выдаёт тимлид / Data Engineer команды.
2. **Положите их в `data/raw/`** (создайте папку, если её нет). Подойдёт и
   архив целиком, и отдельные PDF:
   ```text
   data/raw/
   └── Data.zip             # архив с Data1_10_*.pdf
   ```
3. **Запустите `prepare_data.py`** из корня репозитория:
   ```bash
   python -m src.prepare_data
   ```
   Скрипт распакует архивы из `data/raw/` (в `data/raw/_unzipped/`), скопирует все
   `Data1_10_*.pdf` в `data/docs/` и выведет отчёт: сколько архивов распаковано
   и сколько PDF оказалось в `data/docs/`. Если PDF не нашлось, скрипт сообщит
   об этом и завершится с кодом 1.
4. **Нарежьте документы на чанки** (получится `data/chunks.jsonl`):
   `python -m src.chunking` или ноутбук `notebooks/01_prepare_chunks.ipynb`.
5. **Проверьте `chunks.jsonl`** скриптом `validate_chunks.py`:
   ```bash
   python -m src.validate_chunks
   ```
   Проверяется: `id` идут подряд с 0, нет пустых `text`, в чанке не больше 300 слов,
   нет дубликатов `text`, нет лишних полей. В отчёте — число чанков, число
   документов и список ошибок (если есть). При ошибках код возврата 1.

> **Важно:** PDF (`data/docs/*.pdf`) и папка `data/raw/` добавлены в `.gitignore` —
> не коммитьте их. Перед коммитом проверяйте `git status`.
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
