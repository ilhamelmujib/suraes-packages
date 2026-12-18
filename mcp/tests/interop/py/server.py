"""The official Python SDK as a server, with the tools of tests/fixture/server.sur, for our client.

    python server.py                 # stdio
    python server.py --http PORT     # Streamable HTTP
"""

import asyncio
import sys

import mcp_types as types
from mcp.server.mcpserver import Context, MCPServer
from pydantic import BaseModel

mcp = MCPServer("py-server", instructions="A server for tests.")


class Stats(BaseModel):
    sum: int
    product: int


@mcp.tool()
def add(a: int, b: int) -> str:
    """Adds two numbers."""
    return str(a + b)


@mcp.tool()
def echo(text: str) -> str:
    """Sends the text back."""
    return text


@mcp.tool()
def big(bytes: int = 10000) -> str:
    """Makes a text."""
    return ("0123456789abcdef" * (bytes // 16 + 1))[:bytes]


@mcp.tool()
def stats(a: int, b: int) -> Stats:
    """Sum and product."""
    return Stats(sum=a + b, product=a * b)


@mcp.tool()
def fail() -> str:
    """Always fails."""
    raise ValueError("this tool always fails")


@mcp.tool()
async def slow(ctx: Context, steps: int = 10, stepMs: int = 20) -> str:
    """Works in steps."""
    for i in range(1, steps + 1):
        await asyncio.sleep(stepMs / 1000)
        await ctx.report_progress(i, steps, f"step {i}")
    return f"done {steps}"


class Name(BaseModel):
    name: str


@mcp.tool()
async def ask(ctx: Context) -> str:
    """Asks for a name."""
    r = await ctx.elicit("What is your name?", Name)
    if r.action == "accept":
        return f"hello {r.data.name}"
    return "no name"


@mcp.resource("mem://a")
def resource_a() -> str:
    """The a resource."""
    return "hello from a"


@mcp.resource("mem://item/{id}")
def item(id: str) -> str:
    """An item."""
    return f"item {id}"


@mcp.prompt()
def greet(who: str) -> str:
    """Greets someone."""
    return f"Say hello to {who}."


if __name__ == "__main__":
    if "--http" in sys.argv:
        port = int(sys.argv[sys.argv.index("--http") + 1])
        mcp.run(transport="streamable-http", host="127.0.0.1", port=port)
    else:
        mcp.run(transport="stdio")
