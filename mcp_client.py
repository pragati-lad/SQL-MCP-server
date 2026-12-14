"""
SpotifyQL — MCP Client
Async context manager wrapping an MCP stdio connection to the SQLite server.
"""

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from config import MCP_SERVER_CMD


class MCPClient:
    """Manages an MCP stdio connection to the SQLite server."""

    def __init__(self):
        self._session: ClientSession | None = None
        self._stdio_context = None
        self._session_context = None

    async def __aenter__(self) -> "MCPClient":
        server_params = StdioServerParameters(
            command=MCP_SERVER_CMD[0],
            args=MCP_SERVER_CMD[1:],
        )

        self._stdio_context = stdio_client(server_params)
        read_stream, write_stream = await self._stdio_context.__aenter__()

        self._session_context = ClientSession(read_stream, write_stream)
        self._session = await self._session_context.__aenter__()

        await self._session.initialize()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._session_context:
            await self._session_context.__aexit__(exc_type, exc_val, exc_tb)
        if self._stdio_context:
            await self._stdio_context.__aexit__(exc_type, exc_val, exc_tb)

    async def list_tools(self) -> list:
        """Return the list of MCP tool definitions from the server."""
        result = await self._session.list_tools()
        return result.tools

    async def call_tool(self, name: str, arguments: dict) -> str:
        """Execute a tool call and return the text result."""
        result = await self._session.call_tool(name, arguments)
        texts = []
        for block in result.content:
            if hasattr(block, "text"):
                texts.append(block.text)
        return "\n".join(texts)
