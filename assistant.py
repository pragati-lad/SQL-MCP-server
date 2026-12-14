"""
SpotifyQL — Interactive Assistant
Entry point: python assistant.py
"""

import asyncio
import os
import sys

from config import GEMINI_API_KEY
from setup_db import ensure_db
from mcp_client import MCPClient
from ai_engine import AIEngine
from chart_gen import generate_bar_chart

# ── ANSI colors ──────────────────────────────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

BANNER = f"""{GREEN}{BOLD}
  ╔═══════════════════════════════════╗
  ║         🎵  SpotifyQL  🎵         ║
  ║   Ask anything about 114K tracks  ║
  ╚═══════════════════════════════════╝{RESET}
"""

HELP_TEXT = f"""{CYAN}Available commands:
  /help   — Show this help message
  /chart  — Generate a bar chart from the last query result
  /reset  — Clear conversation history
  /quit   — Exit SpotifyQL{RESET}
"""


def _print_error(msg: str) -> None:
    print(f"\n{RED}Error: {msg}{RESET}\n")


def _print_response(text: str) -> None:
    print(f"\n{GREEN}{text}{RESET}\n")


async def main() -> None:
    # ── Preflight checks ─────────────────────────────────────
    if not GEMINI_API_KEY:
        _print_error(
            "GEMINI_API_KEY environment variable is not set.\n"
            "Get a free key at: https://aistudio.google.com/apikey\n"
            "Then run:  set GEMINI_API_KEY=your_key_here  (Windows)\n"
            "       or: export GEMINI_API_KEY=your_key_here  (Linux/Mac)"
        )
        sys.exit(1)

    try:
        ensure_db()
    except FileNotFoundError as e:
        _print_error(str(e))
        sys.exit(1)

    # ── Start MCP + AI engine ────────────────────────────────
    print(f"{DIM}Starting MCP server...{RESET}")
    try:
        async with MCPClient() as mcp:
            engine = AIEngine(mcp)
            await engine.setup()

            print(BANNER)
            print(HELP_TEXT)

            # ── REPL ─────────────────────────────────────────
            while True:
                try:
                    user_input = input(f"{BOLD}You:{RESET} ").strip()
                except (EOFError, KeyboardInterrupt):
                    print(f"\n{DIM}Goodbye!{RESET}")
                    break

                if not user_input:
                    continue

                # Slash commands
                cmd = user_input.lower()

                if cmd == "/quit" or cmd == "/exit":
                    print(f"\n{DIM}Goodbye!{RESET}")
                    break

                if cmd == "/help":
                    print(HELP_TEXT)
                    continue

                if cmd == "/reset":
                    engine.reset()
                    print(f"{CYAN}Conversation history cleared.{RESET}\n")
                    continue

                if cmd == "/chart":
                    if not engine.last_tool_result:
                        _print_error("No query result to chart. Ask a question first.")
                        continue
                    try:
                        path = generate_bar_chart(engine.last_tool_result)
                        print(f"\n{GREEN}Chart saved to: {path}{RESET}")
                        # Try to open the chart
                        if sys.platform == "win32":
                            os.startfile(path)
                        elif sys.platform == "darwin":
                            await asyncio.create_subprocess_exec("open", path)
                        else:
                            await asyncio.create_subprocess_exec("xdg-open", path)
                    except Exception as e:
                        _print_error(f"Could not generate chart: {e}")
                    continue

                # Regular question → AI engine
                try:
                    print(f"\n{DIM}Thinking...{RESET}")
                    answer = await engine.ask(user_input)
                    _print_response(answer)
                except Exception as e:
                    _print_error(f"AI error: {e}")

    except ConnectionError:
        _print_error(
            "Could not start the MCP SQLite server.\n"
            "Make sure Node.js is installed: https://nodejs.org/\n"
            "Then try: npx -y @anthropic-ai/mcp-server-sqlite --help"
        )
        sys.exit(1)
    except Exception as e:
        _print_error(f"Startup failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
