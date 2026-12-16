"""
SpotifyQL — FastAPI Server
Web API wrapping the AIEngine + MCPClient, with SPA serving for the React frontend.
"""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import CORS_ORIGINS
from setup_db import ensure_db
from mcp_client import MCPClient
from ai_engine import AIEngine
from chart_gen import generate_bar_chart_base64

# ── Shared state ──────────────────────────────────────────
_mcp: MCPClient | None = None
_engine: AIEngine | None = None
_chat_lock = asyncio.Lock()

FRONTEND_DIST = Path(__file__).parent / "frontend" / "dist"


# ── Lifespan ──────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global _mcp, _engine

    ensure_db()

    _mcp = MCPClient()
    await _mcp.__aenter__()

    _engine = AIEngine(_mcp)
    await _engine.setup()

    yield

    # Shutdown
    if _mcp:
        await _mcp.__aexit__(None, None, None)
    _mcp = None
    _engine = None


# ── App ───────────────────────────────────────────────────
app = FastAPI(title="SpotifyQL", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response models ─────────────────────────────
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    has_chart_data: bool


class ChartResponse(BaseModel):
    image_base64: str


class StatusResponse(BaseModel):
    status: str
    message: str


# ── Endpoints ─────────────────────────────────────────────
@app.get("/api/health", response_model=StatusResponse)
async def health():
    return StatusResponse(status="ok", message="SpotifyQL is running")


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not _engine:
        raise HTTPException(status_code=503, detail="Engine not ready")

    async with _chat_lock:
        try:
            reply = await _engine.ask(req.message)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    has_chart_data = _engine.last_tool_result is not None
    return ChatResponse(reply=reply, has_chart_data=has_chart_data)


@app.post("/api/chart", response_model=ChartResponse)
async def chart():
    if not _engine:
        raise HTTPException(status_code=503, detail="Engine not ready")

    if not _engine.last_tool_result:
        raise HTTPException(status_code=400, detail="No query result to chart. Ask a question first.")

    try:
        image_base64 = generate_bar_chart_base64(_engine.last_tool_result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chart generation failed: {e}")

    return ChartResponse(image_base64=image_base64)


@app.post("/api/reset", response_model=StatusResponse)
async def reset():
    if not _engine:
        raise HTTPException(status_code=503, detail="Engine not ready")

    _engine.reset()
    return StatusResponse(status="ok", message="Conversation history cleared")


# ── SPA serving ───────────────────────────────────────────
if FRONTEND_DIST.is_dir():
    # Serve static assets (JS, CSS, images)
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Serve the React SPA for any non-API route."""
        # Try to serve a static file first
        file_path = FRONTEND_DIST / full_path
        if full_path and file_path.is_file():
            return FileResponse(file_path)
        # Fall back to index.html for client-side routing
        return FileResponse(FRONTEND_DIST / "index.html")
