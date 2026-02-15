# SheetsExplorer

Веб-приложение для загрузки таблиц (XLSX, CSV, PDF), постраничного просмотра, анализа данных, запросов к нейросетям (GigaChat, YandexGPT) и экспорта в PDF.

## Возможности

- **Загрузка файлов**: XLSX, CSV, PDF. Таблицы из PDF извлекаются через pdfplumber; при отсутствии распознанных таблиц используется извлечённый текст.
- **Просмотр**: постраничный вывод с переключением страниц и выбором размера (10 / 25 / 50 строк). Кнопка «Сбросить данные» перед загрузкой следующего файла.
- **Анализ данных**: типы колонок и пропуски, базовая статистика (describe), простая сводная таблица (groupby). Результаты отображаются под таблицей.
- **Диаграммы**: три графика (гистограмма/бар, круговая, столбчатый) на основе загруженных данных; по клику — увеличение в модальном окне.
- **Анализ нейросетью**:
  - Две кнопки: «Анализ GigaChat» и «Анализ YandexGPT» — запрос отправляется в выбранную модель.
  - Индикация подключения: бейджи показывают, подключён ли GigaChat и YandexGPT (по токену и переменным окружения).
  - В LLM передаётся только видимая на экране страница таблицы (с предупреждением, что это не полные данные), предварительный анализ и вопрос пользователя.
  - Ответ выводится с сохранением Markdown-форматирования; указывается источник ответа (GigaChat или YandexGPT).
- **Экспорт в PDF**: таблица (первые N строк), текст анализа, **ответ нейросети** (если был получен) с указанием модели, диаграммы. Поддержка кириллицы (системный шрифт с кириллицей).

## Стек

- **Backend**: Flask, Pandas, Plotly (kaleido), pdfplumber, reportlab, flask-cors. Модули из корня проекта: `gigachat_api`, `yandex_gpt`, `get_token`.
- **Frontend**: React (Vite), Bootstrap 5, react-markdown.

## Запуск

### 1. Backend (Flask)

Из корня проекта или из каталога `backend`:

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Сервер: `http://localhost:5000`. Корень `/` выводит подсказку; интерфейс — на фронтенде.

### 2. Frontend (React)

В отдельном терминале:

```bash
cd frontend
npm install
npm run dev
```

Интерфейс: `http://localhost:5173`. Запросы к API проксируются на `localhost:5000` через Vite.

### Запуск из корня проекта

```bash
# Терминал 1 — backend
cd backend && pip install -r requirements.txt && python app.py

# Терминал 2 — frontend
cd frontend && npm install && npm run dev
```

## Настройка нейросетей (.env)

В корне проекта создайте или отредактируйте `.env`:

- **GigaChat**: переменная `AUTH_GIGA_KEY` (Base64-строка авторизации). Токен получается автоматически через `get_token.py`.
- **YandexGPT**: `YANDEX_GPT_KEY` (API-ключ), `YANDEX_FOLDER_ID` (идентификатор каталога в Yandex Cloud).

Файл `.env` не коммитьте в репозиторий.

## Структура проекта

```
SheetsExplorer/
├── backend/
│   ├── app.py              # точка входа Flask
│   ├── config.py           # UPLOAD_FOLDER, MAX_CONTENT_LENGTH, CORS
│   ├── requirements.txt
│   ├── api/
│   │   ├── upload.py       # POST /api/upload
│   │   ├── table.py        # GET /api/table
│   │   ├── analysis.py     # GET /api/analysis
│   │   ├── charts.py       # GET /api/charts
│   │   ├── export.py       # POST /api/export/pdf
│   │   ├── ai.py           # GET /api/ai/status, POST /api/ai/analyze
│   │   └── reset.py        # POST /api/reset
│   ├── services/
│   │   ├── parser.py       # XLSX, CSV, PDF → DataFrame
│   │   ├── analyzer.py     # describe, pivot, dtypes
│   │   ├── charts.py       # Plotly → PNG (base64)
│   │   ├── pdf_export.py   # PDF с кириллицей и блоком ответа нейросети
│   │   └── ai_service.py    # вызов GigaChat / YandexGPT, статус подключения
│   └── storage.py          # текущий DataFrame в памяти, clear_data()
├── frontend/
│   ├── package.json
│   ├── vite.config.js      # proxy /api → localhost:5000
│   ├── index.html
│   └── src/
│       ├── main.jsx, App.jsx, api.js
│       ├── styles/app.css
│       └── components/
│           ├── FileUpload.jsx
│           ├── DataTable.jsx
│           ├── AnalysisBlock.jsx
│           ├── ChartsGallery.jsx
│           ├── ExportPdfButton.jsx
│           └── AiAnalysisStub.jsx
├── get_token.py            # получение токена GigaChat
├── gigachat_api.py         # запросы к GigaChat API
├── yandex_gpt.py           # запросы к YandexGPT API
└── .env                    # переменные окружения (не коммитить)
```

## API (кратко)

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/upload` | Загрузка файла (form-data, поле `file`). Допустимы .xlsx, .csv, .pdf. |
| GET | `/api/table?page=1&per_page=25` | Постраничные данные таблицы (columns, rows, total_rows, page, per_page). |
| GET | `/api/analysis` | Анализ: dtypes, describe, pivot. |
| GET | `/api/charts` | Три диаграммы: массив `{ charts: [{ title, image_base64 }] }`. |
| POST | `/api/export/pdf` | Скачивание PDF. Body: `include_table`, `include_analysis`, `include_charts`, `table_rows`, `ai_answer`, `ai_provider`. |
| GET | `/api/ai/status` | Статус нейросетей: `{ gigachat: bool, yandexgpt: bool }`. |
| POST | `/api/ai/analyze` | Запрос к нейросети. Body: `query`, `provider` ("gigachat" \| "yandexgpt"), `table_columns`, `table_rows`, `total_rows`, `analysis`. Ответ: `{ provider, answer }`. |
| POST | `/api/reset` | Сброс загруженных данных (очистка перед следующей загрузкой). |

## Кириллица в PDF

В PDF используется системный шрифт с поддержкой кириллицы (Arial в Windows, DejaVu/Liberation в Linux). Если подходящий шрифт не найден, reportlab создаёт PDF с базовым шрифтом; кириллица может отображаться некорректно.

## Ответ нейросети в PDF

При экспорте в PDF в запрос можно передать `ai_answer` и `ai_provider`. Если в интерфейсе был получен ответ от GigaChat или YandexGPT, он автоматически подставляется при нажатии «Сохранить в PDF» и попадает в раздел «Ответ нейросети (GigaChat/YandexGPT)».
