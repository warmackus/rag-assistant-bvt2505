RAG-ассистент для внутренней базы знаний
Проект №3 «ИИ-ассистент для внутренней базы знаний» (RAG-прототип), партнёр — Сбер.
Команда БВТ2501-06, 5 человек.

О проекте
Прототип поисковой системы по внутренним документам: пользователь задаёт вопрос на естественном языке, система находит релевантные фрагменты документов и показывает их с указанием источника. Нейросети не обучаются — используется только поиск по документам.

Стек технологий
Python 3.10+

scikit-learn (TF-IDF, косинусное сходство)

Streamlit (веб-интерфейс)

Docker и Docker Compose (контейнеризация)

GitHub Actions (CI/CD пайплайн)

Структура проекта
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
├── .github/workflows/ # CI пайплайн (GitHub Actions)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .gitignore

Как это работает (Техническая часть)
Чанкинг: Документы нарезаются на фрагменты по 300 слов с перекрытием 50 слов, чтобы не терять контекст на границах.

Индексация: Используется TF-IDF (Term Frequency — Inverse Document Frequency) из библиотеки scikit-learn.

Поиск: Сходство запроса и чанков считается через косинусное расстояние. Система выдаёт топ-3 наиболее релевантных фрагмента.

Оценка: Метрики Precision@3 и Recall@3 считаются на основе эталонной разметки (gold.jsonl), которую можно собрать через страницу «Разметка» в приложении.

🚀 Быстрый старт (полный пайплайн)
Склонируйте репозиторий и перейдите в папку проекта:

git clone https://github.com/warmackus/rag-assistant-bvt2505
cd rag-assistant-bvt2505

Создайте виртуальное окружение и установите зависимости:

python -m venv .venv

Windows: .venv\Scripts\activate
Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt

Нарежьте документы на чанки:

python -m src.chunking

Постройте поисковый индекс:

python -m src.index

Запустите интерфейс:

streamlit run app.py

Подготовка данных
Исходные PDF в репозиторий не коммитятся — их нужно получить отдельно и подготовить локально.

Получите данные. PDF документов Data1_10_*.pdf приходят архивом (.zip) или отдельными файлами — их выдаёт тимлид / Data Engineer команды.

Положите их в data/raw/ (создайте папку, если её нет). Подойдёт и архив целиком, и отдельные PDF:

data/raw/
└── Data.zip # архив с Data1_10_*.pdf

Запустите prepare_data.py из корня репозитория:

python -m src.prepare_data

Скрипт распакует архивы из data/raw/ (в data/raw/unzipped/), скопирует все Data1_10*.pdf в data/docs/ и выведет отчёт: сколько архивов распаковано и сколько PDF оказалось в data/docs/. Если PDF не нашлось, скрипт сообщит об этом и завершится с кодом 1.

Нарежьте документы на чанки (получится data/chunks.jsonl): python -m src.chunking или ноутбук notebooks/01_prepare_chunks.ipynb.

Проверьте chunks.jsonl скриптом validate_chunks.py:

python -m src.validate_chunks

Проверяется: id идут подряд с 0, нет пустых text, в чанке не больше 300 слов, нет дубликатов text, нет лишних полей. В отчёте — число чанков, число документов и список ошибок (если есть). При ошибках код возврата 1.

Важно: PDF (data/docs/*.pdf) и папка data/raw/ добавлены в .gitignore — не коммитьте их. Перед коммитом проверяйте git status.

🐳 Запуск через Docker (Рекомендуемый способ)
Для запуска проекта вам понадобятся установленные Docker и Docker Compose.

Склонируйте репозиторий и перейдите в папку проекта:

git clone https://github.com/warmackus/rag-assistant-bvt2505
cd rag-assistant-bvt2505

Запустите сборку и старт контейнера одной командой:

docker compose up --build

Откройте приложение в браузере по адресу: http://localhost:8501

Чтобы остановить приложение, нажмите Ctrl+C в терминале, а затем выполните:

docker compose down

📊 Результаты и метрики
Средние метрики качества поиска (Precision@3 и Recall@3) заполняются после запуска скрипта оценки:

python -m src.evaluate

Результаты сохраняются в data/metrics.json и автоматически отображаются на странице «Метрики» в приложении.

📈 Мониторинг
Для контроля работоспособности приложения в Dockerfile настроен HEALTHCHECK. Docker автоматически проверяет эндпоинт http://localhost:8501/_stcore/health каждые 30 секунд.
В docker-compose.yml настроены параметры проверки здоровья и ограничение размера логов (максимум 3 файла по 10 МБ).

Как проверить статус: после запуска (docker compose up -d) выполните команду:

docker ps

В колонке STATUS должно быть указано Up (healthy).

⚙️ CI/CD (Непрерывная интеграция)
В проекте настроен GitHub Actions пайплайн (.github/workflows/ci.yml). При каждом пуше в main или создании Pull Request автоматически:

Устанавливается Python 3.11.

Устанавливаются зависимости из requirements.txt.

Проверяется синтаксис всех Python-файлов (py_compile).

Это гарантирует, что код не сломается при слиянии.

Контракты данных
chunks.jsonl: {"id": int, "text": str, "source": str, "chunk_num": int}

search(query: str, k: int): [{"id": int, "text": str, "source": str, "chunk_num": int, "score": float}]

gold.jsonl: {"query": str, "relevant_ids": [int, ...]}

metrics.json: {"avg_precision": float, "avg_recall": float, "details": [...]}

Команда и роли
Роль	Зона ответственности
Product Owner + Тимлид	Требования, разметка, метрики, отчёт, презентация
Data Engineer (A)	Документы, чанкинг, chunks.jsonl
Data Scientist (B)	Индекс, search(), эксперименты с методами
MLOps / Backend (C)	Docker, requirements.txt, запуск, README, CI/CD
Frontend / Визуализатор (D)	Streamlit-страницы, дашборд метрик, скриншоты
Правила работы с Git
Никто не пушит в main напрямую.

Каждая задача — отдельная ветка от main: номер-задачи-краткое-описание.

Готово → Pull Request → тимлид проверяет → merge в main.
