"""
SpotifyQL — AI Engine
Manages Gemini conversation with MCP tool access and the tool-use loop.
"""

from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL, SYSTEM_PROMPT
from mcp_client import MCPClient

MAX_ROUNDS = 10


class AIEngine:
    """Drives the Gemini model with MCP tools wired as function declarations."""

    def __init__(self, mcp: MCPClient):
        self._mcp = mcp
        self._client = genai.Client(api_key=GEMINI_API_KEY)
        self._tools: list[types.Tool] | None = None
        self._contents: list[types.Content] = []
        self.last_tool_result: str | None = None

    async def setup(self) -> None:
        """Fetch MCP tools and convert them to Gemini FunctionDeclarations."""
        mcp_tools = await self._mcp.list_tools()
        declarations = []
        for tool in mcp_tools:
            declarations.append(types.FunctionDeclaration(
                name=tool.name,
                description=tool.description or "",
                parameters=tool.inputSchema if hasattr(tool, "inputSchema") else None,
            ))
        self._tools = [types.Tool(function_declarations=declarations)]

    async def ask(self, user_message: str) -> str:
        """Send a user message and run the tool-use loop until a text answer."""
        self._contents.append(
            types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
        )

        for _ in range(MAX_ROUNDS):
            response = await self._client.aio.models.generate_content(
                model=GEMINI_MODEL,
                contents=self._contents,
                config=types.GenerateContentConfig(
                    tools=self._tools,
                    system_instruction=SYSTEM_PROMPT,
                ),
            )

            # Append the model's response to history
            self._contents.append(response.candidates[0].content)

            # Check for function calls
            fn_calls = [
                part for part in response.candidates[0].content.parts
                if part.function_call
            ]

            if not fn_calls:
                # No function calls — return the text answer
                return response.text or "(No response)"

            # Execute each function call and feed results back
            fn_response_parts = []
            for part in fn_calls:
                fc = part.function_call
                try:
                    result_text = await self._mcp.call_tool(fc.name, dict(fc.args))
                    # Store last read_query result for chart generation
                    if fc.name == "read_query":
                        self.last_tool_result = result_text
                except Exception as e:
                    result_text = f"Error: {e}"

                fn_response_parts.append(
                    types.Part.from_function_response(
                        name=fc.name,
                        response={"result": result_text},
                    )
                )

            self._contents.append(
                types.Content(role="user", parts=fn_response_parts)
            )

        return "I hit the maximum number of tool calls. Please try a simpler question."

    def reset(self) -> None:
        """Clear conversation history."""
        self._contents.clear()
        self.last_tool_result = None
