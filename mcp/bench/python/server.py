"""The benchmark server on the official Python SDK. No arguments: stdio; `--http PORT`."""

import sys

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("bench", version="0.1.0") if "version" in MCPServer.__init__.__code__.co_varnames else MCPServer("bench")
UNIT = "0123456789abcdef"


@mcp.tool()
def echo(text: str) -> str:
    """Sends the text back."""
    return text


@mcp.tool()
def add(a: int, b: int) -> str:
    """Adds two numbers."""
    return str(a + b)


@mcp.tool()
def big(bytes: int = 10000) -> str:
    """Makes a text."""
    return (UNIT * (bytes // 16 + 1))[:bytes]


if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run(transport="streamable-http", host="127.0.0.1", port=int(sys.argv[sys.argv.index("--http") + 1]))
    else:
        mcp.run(transport="stdio")
