# MCP Transport Lab

One MCP server, reached two ways — **stdio** and **Streamable HTTP** — by two kinds of client: a raw protocol client and an OpenAI-powered agent. The goal is to see exactly where the transport boundary sits, and what changes when you move it.

The server is deliberately trivial (`convert_currency` with hardcoded rates) so that any failure you hit is a transport or protocol issue, not an API issue. A real, fallible tool lives in the companion repo, [`ddgs-mcp-server`](../ddgs-mcp-server).

## Layout

| File | Role |
| --- | --- |
| `server.py` | MCP server exposing `convert_currency`; transport chosen by argv |
| `test_client.py` | Raw MCP client over **stdio** (spawns the server itself) |
| `http_client.py` | Raw MCP client over **Streamable HTTP** |
| `main.py` | OpenAI agent: discovers tools, calls one, feeds the result back |
| `note.py` | Scratch notes on the tool schema / handler split; not part of the flow |

## The matrix

|  | stdio | Streamable HTTP |
| --- | --- | --- |
| **Raw client** | `test_client.py` | `http_client.py` |
| **LLM agent** | — | `main.py` |

The empty cell is a deliberate exercise. `main.py` is one `async with` block away from stdio: replace

```python
streamable_http_client(MCP_URL) as (read, write, *_)
```

with

```python
stdio_client(StdioServerParameters(command=sys.executable, args=["server.py"])) as (read, write)
```

and the rest of the agent is unchanged. That is the point of the project: **the tool-calling logic never knows which transport it is on.**

## Setup

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/).

```powershell
uv sync
```

Create `.env` from `.env.example` and fill in your values.

| Variable | Used by | Meaning |
| --- | --- | --- |
| `OPENAI_BASE_URL` | `main.py` | OpenAI-compatible endpoint |
| `OPENAI_API_KEY` | `main.py` | API key for that endpoint |
| `QWEN_MODEL` | `main.py` | Model name understood by that endpoint |
| `MCP_URL` | `main.py` | MCP endpoint, default `http://127.0.0.1:8000/mcp` |

## Run

**HTTP mode** — start the server, then use either HTTP client:

```powershell
uv run python server.py http   # serves http://127.0.0.1:8000/mcp
uv run python http_client.py   # raw protocol client
uv run python main.py          # OpenAI agent
```

**stdio mode** — nothing to start; the client spawns the server:

```powershell
uv run python test_client.py
```

## Notes

- `server.py` uses `MCPServer.run(transport=...)`, which accepts **one** transport per process (`stdio`, `sse`, or `streamable-http`). A single process cannot serve stdio and HTTP simultaneously; you choose at startup. That is why `server.py` reads `argv`.
- `main.py:21` forces stdout to UTF-8 because the Windows console defaults to `cp1252`, which cannot encode characters that model output may contain (currency symbols, non-Latin script). Without it, `print()` raises `UnicodeEncodeError`.
- `.env` is gitignored; only `.env.example` is tracked.
