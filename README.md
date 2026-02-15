# SheetsExplorer

Веб-приложение для загрузки таблиц (XLSX, CSV, PDF), постраничного просмотра, анализа данных и экспорта в PDF.

## Возможности

- **Загрузка**: XLSX, CSV, PDF (таблицы из PDF извлекаются через pdfplumber).
- **Просмотр**: постраничный вывод с переключением страниц и выбором размера страницы (10 / 25 / 50 строк).
- **Анализ**: типы колонок и пропуски, базовая статистика (describe), простая сводная таблица.
- **Диаграммы**: три графика (гистограмма, круговая, столбчатый) на основе загруженных данных; по клику — увеличение.
- **Экспорт в PDF**: таблица, текст анализа и диаграммы в одном PDF с поддержкой кириллицы.
- **Нейросеть**: заглушка для будущего подключения GigaChat / YandexGPT.

## Стек

- **Backend**: Flask, Pandas, Plotly (kaleido), pdfplumber, reportlab.
- **Frontend**: React (Vite), Bootstrap 5.

## Запуск

### 1. Backend (Flask)

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Сервер будет доступен по адресу: `http://localhost:5000`.

### 2. Frontend (React)

В отдельном терминале:

```bash
cd frontend
npm install
npm run dev
```

Интерфейс откроется по адресу: `http://localhost:5173`. Запросы к API проксируются на `localhost:5000` через Vite.

### Запуск из корня проекта

Из корня репозитория:

```bash
# Терминал 1 — backend
cd backend && pip install -r requirements.txt && python app.py

# Терминал 2 — frontend
cd frontend && npm install && npm run dev
```

## Структура проекта

```
SheetsExplorer/
├── backend/           # Flask API
│   ├── app.py         # точка входа
│   ├── config.py     # настройки (папка загрузок, CORS, лимит размера)
│   ├── api/          # эндпоинты: upload, table, analysis, charts, export/pdf, ai/analyze
│   ├── services/     # parser, analyzer, charts, pdf_export, ai_stub
│   └── storage.py    # хранение текущего DataFrame в памяти
├── frontend/          # React (Vite)
│   └── src/
│       ├── App.jsx
│       ├── api.js    # обёртки запросов к /api/*
│       └── components/
│           ├── FileUpload.jsx
│           ├── DataTable.jsx
│           ├── AnalysisBlock.jsx
│           ├── ChartsGallery.jsx
│           ├── ExportPdfButton.jsx
│           └── AiAnalysisStub.jsx
├── get_token.py       # токен GigaChat (существующий)
├── gigachat_api.py    # API GigaChat (существующий)
├── yandex_gpt.py      # API YandexGPT (существующий)
└── .env               # переменные окружения (не коммитить секреты)
```

## API (кратко)

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/upload` | Загрузка файла (form-data, поле `file`) |
| GET | `/api/table?page=1&per_page=25` | Постраничные данные таблицы |
| GET | `/api/analysis` | Результаты анализа (dtypes, describe, pivot) |
| GET | `/api/charts` | Три диаграммы в base64 PNG |
| POST | `/api/export/pdf` | Скачивание PDF (body: include_table, include_analysis, include_charts, table_rows) |
| POST | `/api/ai/analyze` | Заглушка нейросети (body: query) |

## Кириллица в PDF

В PDF используется системный шрифт с поддержкой кириллицы (например, Arial в Windows). Если шрифт не найден, reportlab создаёт PDF с базовым шрифтом (кириллица может отображаться некорректно).

## Подключение нейросети

В `backend/services/ai_stub.py` оставлена заглушка. Для подключения GigaChat или YandexGPT раскомментируйте вызовы в `analyze_with_ai` и передайте сводку по таблице и запрос пользователя в соответствующий API (см. `gigachat_api.py`, `yandex_gpt.py` в корне проекта).
