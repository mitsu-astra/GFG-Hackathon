import os
import json
import re

from dotenv import load_dotenv
from google import genai

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")


class GeminiClient:
    """LLM client — uses Google Gemini to convert questions into SQL + chart configs."""

    def __init__(self):
        if not GEMINI_API_KEY:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. "
                "Add it to .env in the project root."
            )
        self.client = genai.Client(api_key=GEMINI_API_KEY)

    # ------------------------------------------------------------------ #
    #  Public API
    # ------------------------------------------------------------------ #
    def generate_query(
        self,
        question: str,
        schema: dict,
        sample_data: dict,
        conversation_history: list | None = None,
    ) -> dict:
        prompt = self._build_prompt(question, schema, sample_data, conversation_history or [])

        try:
            text = self._call_gemini(prompt)
            text = self._clean_json(text)
            return json.loads(text)

        except json.JSONDecodeError:
            # Try to extract JSON from mixed output
            extracted = self._extract_json(text if 'text' in dir() else "")
            if extracted:
                return extracted
            return {
                "answer": "I had trouble parsing the response. Please try rephrasing your question.",
                "error": "JSON parse error",
                "queries": [],
            }
        except Exception as exc:
            return {
                "answer": f"An error occurred while contacting Gemini: {exc}",
                "error": str(exc),
                "queries": [],
            }

    # ------------------------------------------------------------------ #
    #  Gemini API call
    # ------------------------------------------------------------------ #
    def _call_gemini(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=4096,
            ),
        )
        return response.text or ""

    @staticmethod
    def _extract_json(text: str):
        """Try to find a JSON object in mixed LLM output."""
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return None

    # ------------------------------------------------------------------ #
    #  Prompt Engineering
    # ------------------------------------------------------------------ #
    def _build_prompt(self, question, schema, sample_data, history):
        schema_str = self._fmt_schema(schema)
        sample_str = self._fmt_samples(sample_data)
        history_str = self._fmt_history(history)

        return f"""You are an expert data analyst and SQL developer helping non-technical business users.
Your job is to convert natural-language questions into SQLite-compatible SQL queries and pick the best chart type for the results.

DATABASE SCHEMA:
{schema_str}

SAMPLE DATA (first rows per table):
{sample_str}

{history_str}

RULES:
1. Generate valid SQLite SQL. Use only tables and columns listed above.
2. Choose the BEST chart type for each result set:
   - "bar"     — comparing categories
   - "line"    — time-series / trends
   - "pie"     — parts-of-a-whole
   - "area"    — cumulative trends
   - "scatter" — correlations between two numbers
   - "table"   — detailed data listings
3. You may return multiple queries if the question warrants several views.
4. NEVER fabricate data. If the question cannot be answered with the available tables, say so.
5. When a date/month column exists, use it for the x-axis in time-series charts.
6. Strip extra whitespace from string fields using TRIM() if needed.

RESPOND WITH **ONLY** VALID JSON (no markdown fences, no extra text):
{{
  "answer": "A brief, friendly explanation of the results for a business user",
  "queries": [
    {{
      "sql": "SELECT ...",
      "chart_type": "bar",
      "title": "Descriptive Chart Title",
      "x_axis": "column_for_x",
      "y_axes": ["column_for_y1"],
      "colors": ["#4F46E5", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6"]
    }}
  ]
}}

If the question CANNOT be answered:
{{
  "answer": "Explanation of why",
  "error": "Short error description",
  "queries": []
}}

USER QUESTION: {question}"""

    # ------------------------------------------------------------------ #
    #  Formatting helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _fmt_schema(schema: dict) -> str:
        lines = []
        for table, cols in schema.items():
            col_str = ", ".join(f'{c["name"]} ({c["type"]})' for c in cols)
            lines.append(f"Table '{table}': {col_str}")
        return "\n".join(lines)

    @staticmethod
    def _fmt_samples(samples: dict) -> str:
        lines = []
        for table, rows in samples.items():
            lines.append(f"\n--- {table} ---")
            for row in rows[:3]:
                lines.append(str(row))
        return "\n".join(lines)

    @staticmethod
    def _fmt_history(history: list) -> str:
        if not history:
            return ""
        parts = ["CONVERSATION HISTORY:"]
        for msg in history:
            role = "User" if msg.get("role") == "user" else "Assistant"
            parts.append(f"{role}: {msg.get('content', '')}")
        return "\n".join(parts)

    @staticmethod
    def _clean_json(text: str) -> str:
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return text.strip()
