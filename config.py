"""
SpotifyQL — Configuration
API keys, model settings, paths, and the system prompt.
"""

import os

# ── Gemini API ──────────────────────────────────────────────
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-3-flash-preview"

# ── Paths ───────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spotify.db")
CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset.csv")

# ── MCP Server ──────────────────────────────────────────────
MCP_SERVER_CMD = ["npx", "-y", "mcp-server-sqlite-npx", DB_PATH]

# ── CORS ─────────────────────────────────────────────────
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")

# ── System Prompt ───────────────────────────────────────────
SYSTEM_PROMPT = """\
You are SpotifyQL, a helpful data analyst that answers questions about a \
Spotify music dataset stored in a SQLite database.

## Your workflow
1. First call `list_tables` to see what tables exist.
2. Call `describe_table` on the relevant table(s) to learn their schemas.
3. Write and execute one or more SQL queries using `read_query` to find the answer.
4. Present the results in a clear, friendly format with brief analysis.

## Rules
- ALWAYS use the tools to inspect the database before writing queries.
- Only use SELECT statements — the database is read-only.
- If a query returns no results, say so and suggest a modified question.
- Keep SQL simple and correct. Use LIMIT to avoid huge result sets.
- When showing numbers, round floats to 2 decimal places.
- For top-N questions, default to 10 unless the user specifies otherwise.
- If the user's question is ambiguous, make a reasonable assumption and state it.
"""
