# SpotifyQL

An interactive CLI assistant that lets you query a dataset of 114K+ Spotify tracks using natural language. It uses the **Model Context Protocol (MCP)** to connect a Gemini LLM to a local SQLite database, so the AI can inspect schemas, write SQL, and return results on the fly.

## How It Works

1. **`setup_db.py`** imports `dataset.csv` (Kaggle Spotify Tracks Dataset) into a SQLite database.
2. **`mcp_client.py`** starts an MCP SQLite server (`mcp-server-sqlite-npx`) over stdio and exposes tools like `list_tables`, `describe_table`, and `read_query`.
3. **`ai_engine.py`** wires those MCP tools into Google Gemini (`gemini-2.5-flash`) as function declarations and runs a tool-use loop until the model produces a text answer.
4. **`assistant.py`** ties everything together in a REPL with slash commands.

## Prerequisites

- **Python 3.11+**
- **Node.js** (for the MCP SQLite server via `npx`)
- A **Gemini API key** — get one free at https://aistudio.google.com/apikey

## Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Set your API key
# Windows
set GEMINI_API_KEY=your_key_here
# Linux / macOS
export GEMINI_API_KEY=your_key_here
```

Place the Kaggle [Spotify Tracks Dataset](https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset) CSV as `dataset.csv` in the project root. On first run, it will be imported into `spotify.db` automatically.

## Usage

```bash
python assistant.py
```

### Slash Commands

| Command  | Description                                      |
|----------|--------------------------------------------------|
| `/help`  | Show available commands                          |
| `/chart` | Generate a Spotify-themed bar chart from the last query result |
| `/reset` | Clear conversation history                       |
| `/quit`  | Exit the assistant                               |

### Example Queries

- "What are the top 10 most popular tracks?"
- "Which genre has the highest average danceability?"
- "Show me explicit vs non-explicit track counts by genre"

## Project Structure

```
assistant.py      — Entry point and REPL
ai_engine.py      — Gemini + MCP tool-use loop
mcp_client.py     — MCP stdio client wrapper
chart_gen.py      — Spotify-themed matplotlib bar charts
setup_db.py       — CSV → SQLite importer
config.py         — API keys, model settings, system prompt
make_pdf.py       — HTML → PDF converter (Playwright)
requirements.txt  — Python dependencies
```
