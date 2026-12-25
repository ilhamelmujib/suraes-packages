# shop-mcp

An [MCP](https://modelcontextprotocol.io) server for an online shop: an AI model (Claude Code, an IDE, or your own agent) can check orders, search products, read the shop's policies and request returns. Built on the [`mcp`](../../mcp) and [`sqlite`](../../sqlite) packages.

## What it shows

- Tools, resources and a prompt on one server, over stdio and over HTTP
- Structured tool output (`structuredContent` + output schema) next to readable text
- Tool errors the model can read and explain, instead of protocol errors
- Read-only tools marked as such, so clients can run them without asking
- A business rule kept in the database where calls can race
- A SQLite database created, migrated and seeded by the program itself

Needs **suraes 0.4 or newer** and no other server. For learning and demos, **not** for real shop data: there is no authentication.

## Quick start

Over stdio, for a client on the same machine:

```sh
suraes build
claude mcp add shop -- "$PWD/build/shop_mcp" --db "$PWD/shop.db"
```

Then ask Claude, for example: *"My order INV-1001 arrived but the shoes are too small, can I return them?"* The model calls `check_order`, reads the return policy, then calls `request_return`.

Over HTTP (Streamable HTTP, endpoint `/mcp`):

```sh
suraes run -- --http 127.0.0.1:8080
# in another terminal: the example client from the mcp package
cd ../../mcp && suraes run examples/client.sur -- http://127.0.0.1:8080/mcp
```

## What the server offers

| Kind | Name | Purpose |
|---|---|---|
| Tool (read-only) | `check_order(number)` | Status, carrier, tracking number, items, total, and whether it can still be returned. Structured JSON result |
| Tool (read-only) | `search_products(words, limit)` | Products whose name contains every word, in-stock ones first |
| Tool | `request_return(number, reason)` | Records a return if the rules allow it |
| Resource | `shop://policies/returns`, `shop://policies/shipping` | Policies in Markdown, for the model to read before it answers |
| Prompt | `reply_to_customer(message)` | Drafts a reply to a customer's message |

Demo orders: `INV-1001` (delivered 2 days ago, returnable), `INV-1002` (shipped), `INV-1003` (awaiting payment), `INV-1004` (delivered 25 days ago, past the return limit). Dates are relative to the day the database is created, so the demo always behaves the same.

## Project structure

```
shop-mcp/
├── src/
│   ├── main.sur      # command-line options; stdio or HTTP
│   ├── server.sur    # build(repository) -> mcp.Server: tools, resources, prompt
│   ├── shop.sur      # types and rules (7-day returns, price format); no I/O
│   ├── repository.sur # all the SQL
│   ├── schema.sur    # migrations + demo data, compiled into the program
│   └── policy.sur    # policy texts
├── tests/
│   ├── shop_test.sur   # the rules, no database
│   └── tools_test.sur  # server on a free port, called by a real MCP client
└── smoke.sh            # build, then one stdio session like Claude Code's
```

The layout is **flat**: one file per role, no layer folders. That is the recommended shape for a program this size. Compare [notes-service](../notes-service), which uses folders because each port has several implementations.

## How it works

| Decision | Where | Why |
|---|---|---|
| **A tool is one use case** | `server.sur` | A handler reads its arguments, calls the repository and the rules, and answers. Business rules stay out of handlers |
| **Errors the model can read** | `request_return` | A refusal is returned as `err(...)`, which the package turns into an `isError` result. The model sees the reason ("the return limit is 7 days") and can explain it to the customer. This follows the MCP spec: a tool error is not a protocol error |
| **Read-only is declared** | `readOnly=true` | Clients can run read tools without a prompt and still ask before tools that change data |
| **Structured output** | `toolAs` | The `OrderInfo` type becomes the output schema. Programs use the JSON, the model reads the text |
| **Races are settled by the database** | `askReturn` | "One return per order" is enforced by a `unique` key, not only by a prior check, so two simultaneous calls cannot both succeed |
| **No protocol** | `repository.sur` | There is only one storage implementation, so a plain class is enough. Tests use real SQLite on a temporary file |
| **Stdout is for MCP only** | `main.sur` | In stdio mode anything printed to stdout corrupts the protocol, so logs appear only in HTTP mode |
| **Migrations inside the program** | `schema.sur` | An MCP client starts the server from a folder of its own choosing, so the server cannot depend on files next to it |

## Tests

```sh
suraes test     # the rules + the server over HTTP with an MCP client
sh smoke.sh     # build, then one stdio session like Claude Code's
```

## Configuration

| Option | Default | Meaning |
|---|---|---|
| `--db` | `shop.db` | SQLite file, created and seeded on first run |
| `--http` | empty (stdio) | Serve over HTTP at this address instead of stdio |

## Next steps

`check_order` is reused in the larger example, the AI customer-support flagship: the AI agent answers customers by calling this server.
