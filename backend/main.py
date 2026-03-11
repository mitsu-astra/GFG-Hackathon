"""
InsightChat — Conversational AI for Instant BI Dashboards
FastAPI backend: Gemini LLM  ·  SQLite  ·  CSV upload
"""

import re
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database import DatabaseManager
from gemini_client import GeminiClient

# ------------------------------------------------------------------ #
#  App Setup
# ------------------------------------------------------------------ #
app = FastAPI(title="InsightChat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db = DatabaseManager()
gemini = GeminiClient()

BASE_DIR = Path(__file__).resolve().parent.parent


@app.on_event("startup")
async def startup():
    """Load all CSV files from sample_data/ and user_upload_files/ on boot."""
    for data_dir in [BASE_DIR / "sample_data", BASE_DIR / "user_upload_files"]:
        if data_dir.exists():
            for csv_file in sorted(data_dir.glob("*.csv")):
                try:
                    db.load_csv(str(csv_file), csv_file.stem)
                except Exception as exc:
                    print(f"[warn] Could not load {csv_file.name}: {exc}")
    # Also reload any previously uploaded files
    uploads = Path(__file__).parent / "uploads"
    if uploads.exists():
        for csv_file in sorted(uploads.glob("*.csv")):
            try:
                db.load_csv(str(csv_file), csv_file.stem)
            except Exception as exc:
                print(f"[warn] Could not load upload {csv_file.name}: {exc}")

    print(f"[startup] Tables loaded: {db.get_tables()}")


# ------------------------------------------------------------------ #
#  Request / Response Models
# ------------------------------------------------------------------ #
class QueryRequest(BaseModel):
    question: str
    conversation_history: list = []


# ------------------------------------------------------------------ #
#  Endpoints
# ------------------------------------------------------------------ #
@app.post("/api/query")
async def query_data(req: QueryRequest):
    """Accept a natural-language question, return charts + answer."""
    schema = db.get_schema()
    if not schema:
        return {
            "answer": "No data is loaded yet. Please upload a CSV file first.",
            "sql_query": "",
            "charts": [],
            "data": [],
            "error": "No tables",
        }

    sample_data = db.get_sample_data()
    gemini_resp = gemini.generate_query(
        question=req.question,
        schema=schema,
        sample_data=sample_data,
        conversation_history=req.conversation_history,
    )

    if gemini_resp.get("error"):
        return {
            "answer": gemini_resp.get("answer", ""),
            "sql_query": "",
            "charts": [],
            "data": [],
            "error": gemini_resp["error"],
        }

    all_data: list = []
    charts: list = []
    sql_parts: list = []

    for qi in gemini_resp.get("queries", []):
        sql = qi.get("sql", "")
        sql_parts.append(sql)
        try:
            data = db.execute_query(sql)
        except Exception as exc:
            return {
                "answer": f"SQL error: {exc}",
                "sql_query": sql,
                "charts": [],
                "data": [],
                "error": str(exc),
            }
        charts.append(
            {
                "type": qi.get("chart_type", "bar"),
                "title": qi.get("title", ""),
                "data": data,
                "xKey": qi.get("x_axis", ""),
                "yKeys": qi.get("y_axes", []),
                "colors": qi.get("colors", []),
            }
        )
        all_data.extend(data)

    return {
        "answer": gemini_resp.get("answer", ""),
        "sql_query": "\n\n".join(sql_parts),
        "charts": charts,
        "data": all_data,
    }


@app.post("/api/upload")
async def upload_csv(file: UploadFile = File(...)):
    """Upload a CSV, load it into SQLite, and return the new table schema."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are supported")

    upload_dir = Path(__file__).parent / "uploads"
    upload_dir.mkdir(exist_ok=True)

    safe_name = re.sub(r"[^a-zA-Z0-9_.\-]", "_", file.filename)
    dest = upload_dir / safe_name
    content = await file.read()
    dest.write_bytes(content)

    table_name = Path(safe_name).stem
    table_name = re.sub(r"[^a-z0-9_]", "", table_name.lower().replace("-", "_").replace(" ", "_"))
    if not table_name or not table_name[0].isalpha():
        table_name = "t_" + table_name

    try:
        db.load_csv(str(dest), table_name)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return {
        "message": f"'{file.filename}' uploaded → table '{table_name}'",
        "table": table_name,
        "schema": db.get_table_schema(table_name),
    }


@app.get("/api/tables")
async def get_tables():
    return {"tables": db.get_tables()}


@app.get("/api/schema")
async def get_schema():
    return {"schema": db.get_schema()}


# ------------------------------------------------------------------ #
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
