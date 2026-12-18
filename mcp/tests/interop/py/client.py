"""The official Python SDK (mcp 2.x, 2026-07-28 and the older revisions) as a client of our server.

    python client.py --stdio PROGRAM [ARGS…] [--mode auto|legacy|2026-07-28]
    python client.py --http URL [--mode …]
"""

import asyncio
import sys

import mcp_types as types
from mcp import Client
from mcp.client.stdio import StdioServerParameters

argv = sys.argv[1:]
mode = "auto"
if "--mode" in argv:
    i = argv.index("--mode")
    mode = argv[i + 1]
    del argv[i : i + 2]
failed = False


def check(name, cond, extra=None):
    global failed
    if cond:
        print(f"ok {name}")
    else:
        failed = True
        print(f"FAIL {name} {extra!r}")


async def elicit(context, params):
    return types.ElicitResult(action="accept", content={"name": "Ada"})


async def sample(context, params):
    return types.CreateMessageResult(role="assistant", content=types.TextContent(type="text", text="42"), model="test")


async def roots(context):
    return types.ListRootsResult(roots=[types.Root(uri="file:///work")])


async def main():
    target = StdioServerParameters(command=argv[1], args=argv[2:]) if argv[0] == "--stdio" else argv[1]
    async with Client(
        target,
        mode=mode,
        elicitation_callback=elicit,
        sampling_callback=sample,
        list_roots_callback=roots,
        read_timeout_seconds=20,
    ) as client:
        info = client.session.get_server_version() if hasattr(client.session, "get_server_version") else None
        init = client.initialize_result if hasattr(client, "initialize_result") else None
        print("era", "modern" if getattr(client.session, "protocol_version", "") >= "2026" else "legacy")
        tools = await client.list_tools()
        check("listTools", any(t.name == "add" for t in tools.tools) and len(tools.tools) >= 8, [t.name for t in tools.tools])
        r = await client.call_tool("add", {"a": 2, "b": 40})
        check("add", r.content[0].text == "42", r)
        r = await client.call_tool("echo", {"text": "héllo wörld"})
        check("echo", r.content[0].text == "héllo wörld", r)
        r = await client.call_tool("fail", {})
        check("isError", r.is_error is True, r)
        r = await client.call_tool("stats", {"a": 3, "b": 4})
        check("structuredContent", r.structured_content == {"sum": 7, "product": 12}, r)
        r = await client.call_tool("big", {"bytes": 10000})
        check("big", len(r.content[0].text) == 10000)
        r = await client.read_resource("mem://a")
        check("readResource", r.contents[0].text == "hello from a", r)
        r = await client.read_resource("mem://item/9")
        check("template", r.contents[0].text == "item 9", r)
        r = await client.list_resources()
        check("listResources", r.resources[0].uri == "mem://a", r)
        r = await client.list_resource_templates()
        check("listResourceTemplates", r.resource_templates[0].uri_template == "mem://item/{id}", r)
        r = await client.get_prompt("greet", {"who": "Ada"})
        check("getPrompt", r.messages[0].content.text == "Say hello to Ada.", r)
        r = await client.list_prompts()
        check("listPrompts", r.prompts[0].name == "greet", r)
        seen = []

        async def on_progress(progress, total, message):
            seen.append(progress)

        r = await client.call_tool("slow", {"steps": 4, "stepMs": 10}, progress_callback=on_progress)
        check("progress", r.content[0].text == "done 4" and len(seen) == 4, (r, seen))
        r = await client.call_tool("ask", {})
        check("elicitation", r.content[0].text == "hello Ada", r)
        r = await client.call_tool("summarize", {"text": "what?"})
        check("sampling", r.content[0].text == "the model said: 42", r)
        r = await client.call_tool("roots", {})
        check("roots", r.content[0].text == "file:///work", r)
        # a call that times out is cancelled: the tool stops
        try:
            await client.call_tool("slow", {"steps": 500, "stepMs": 10}, read_timeout_seconds=0.3)
            check("timeout", False)
        except Exception as e:  # noqa: BLE001
            check("timeout", True)
        await asyncio.sleep(0.3)
        r = await client.call_tool("add", {"a": 1, "b": 1})
        check("after timeout", r.content[0].text == "2", r)


asyncio.run(main())
sys.exit(1 if failed else 0)
