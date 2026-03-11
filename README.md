# InsightChat — Conversational AI for Instant BI Dashboards

> Ask any question about your data in plain English and get **interactive charts, tables & insights** instantly — no SQL or BI skills required.

![Python](https://img.shields.io/badge/Python-FastAPI-009688?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-Recharts-61DAFB?logo=react&logoColor=white)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-4285F4?logo=google&logoColor=white)

---

## Features

| Feature | Description |
|---|---|
| **Natural Language Queries** | Type questions like _"Show me monthly revenue trends"_ and get instant dashboards |
| **Smart Chart Selection** | Gemini picks the best chart type (bar, line, pie, area, scatter, table) |
| **CSV Upload** | Drag-and-drop any CSV file to analyze your own data |
| **Follow-up Questions** | Chat with your dashboard — filter, drill down, compare |
| **Hallucination Guard** | The system says _"I can't answer that"_ when the data doesn't support the question |
| **Interactive Charts** | Hover tooltips, legends, zoom — powered by Recharts |

---

## Architecture

```
User Question (plain English)
        │
        ▼
   ┌──────────┐    prompt + schema    ┌──────────────┐
   │  React   │ ──────────────────►  │  FastAPI      │
   │ Frontend │ ◄──────────────────  │  Backend      │
   └──────────┘  charts + answer     └──────┬───────┘
                                            │
                              ┌──────────────┼──────────────┐
                              ▼              ▼              ▼
                        Google Gemini    SQLite DB     CSV Files
                        (NL → SQL)    (query engine)  (data source)
```

---

## Tech Stack

- **Frontend:** React 18, Recharts, Axios
- **Backend:** Python, FastAPI, Uvicorn
- **LLM:** Google Gemini 2.0 Flash (via `google-genai`)
- **Database:** SQLite (in-memory, auto-loaded from CSVs)
- **Data:** CSV files (sample data included + user uploads)

---

## Quick Start

### 1. Set your Gemini API key

Open **`.env`** in the project root and replace the placeholder:

```
GEMINI_API_KEY=your_actual_api_key_here
```

> Get a free key at [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey)

### 2. Start the backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```

The API starts at **http://localhost:8000**.

### 3. Start the frontend

```bash
cd frontend
npm install
npm start
```

The app opens at **http://localhost:3000**.

---

## Sample Queries to Try

| Complexity | Query |
|---|---|
| Simple | _"Show me total revenue by category"_ |
| Medium | _"Monthly revenue trend for 2024 broken down by region"_ |
| Complex | _"Compare profit margins across sub-categories and highlight the top 5 performers"_ |
| Follow-up | _"Now filter that to only the North region"_ |
| Impossible | _"What is the customer satisfaction score?"_ → system says it can't answer |

---

## Upload Your Own Data

1. Click **Upload CSV** in the header (or drag-and-drop anywhere)
2. The CSV is loaded into SQLite as a new table
3. Start asking questions about your data immediately

---

## Project Structure

```
├── backend/
│   ├── main.py              # FastAPI server & endpoints
│   ├── database.py          # SQLite manager (CSV → table, query)
│   ├── gemini_client.py     # Gemini prompt engineering & LLM calls
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.js           # Main layout & state
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx   # Chat sidebar
│   │   │   ├── DashboardPanel.jsx  # Chart grid
│   │   │   ├── ChartRenderer.jsx   # Recharts wrapper (6 chart types)
│   │   │   └── FileUpload.jsx      # CSV upload + drag-and-drop
│   │   └── services/api.js  # Axios API client
│   └── package.json
├── sample_data/
│   └── sales_data.csv       # 73-row demo dataset
├── .env                     # ← PUT YOUR GEMINI API KEY HERE
├── .env.example
└── README.md
```

---

## Where to Set the API Key

**File:** `.env` (project root)
**Variable:** `GEMINI_API_KEY`

```env
GEMINI_API_KEY=AIzaSy...your_key_here
```

The backend reads this on startup via `python-dotenv`. Set it before starting the server.

# GFG-Hackathon
