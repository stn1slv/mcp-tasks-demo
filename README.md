# MCP Tasks Demo

A minimal demo of the Model Context Protocol (MCP) Tasks feature with FastMCP 3.x. One background tool goes through the task states `working`, `completed`, `failed` and `cancelled`.

## Quick start

You need Python 3.13 or later and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/stn1slv/mcp-tasks-demo
cd mcp-tasks-demo
uv sync
uv run src/client.py
```

The client starts the server itself and runs all the demos. `./run_demo.sh` does the same.

## How it works

1. The client calls the tool with `task=True`.
2. The server starts a background task and returns the task ID immediately.
3. The client polls for the status or waits for the result.
4. The task completes, fails, or is cancelled.

| State | When it occurs |
|-------|----------------|
| `working` | The tool is running |
| `completed` | The tool returned normally |
| `failed` | The tool raised an exception, for example because of `should_fail=True` |
| `cancelled` | The client called `task.cancel()` |

### Server ([src/server.py](src/server.py))

The server has one tool, `background_work`:

| Parameter | Description |
|-----------|-------------|
| `duration` | How long to run, from 1 to 60 seconds |
| `should_fail` | Fail halfway through (default: `False`) |

It uses the STDIO transport, so the client starts it as a subprocess.

### Client ([src/client.py](src/client.py))

The client runs five demos:

1. **Completed:** a 5-second task that finishes successfully.
2. **Failed:** a 10-second task that fails halfway through.
3. **Cancelled:** a 20-second task that the client cancels after 5 seconds.
4. **Working, then completed:** a 7-second task with status checks until it completes.
5. **Working, then failed:** a 7-second task with status checks until it fails.

## Use the tool from your own client

```python
import os
from fastmcp import Client

# Path to the server script
server_path = os.path.abspath("src/server.py")

async with Client(server_path) as client:
    # Start background task
    task = await client.call_tool(
        "background_work",
        {"duration": 10, "should_fail": False},
        task=True
    )
    
    # Check status while working
    status = await task.status()
    print(f"State: {status.status}")  # "working", "completed", "failed", or "cancelled"
    
    # Cancel if needed
    if status.status == "working":
        await task.cancel()
    
    # Get result (waits for completion)
    try:
        result = await task.result()
        print(f"Result: {result}")
    except Exception as e:
        print(f"Task error: {e}")
```

## Test with MCP Inspector

MCP Inspector is a web interface for calling tools. It requires Node.js:

```bash
npx @modelcontextprotocol/inspector uv run src/server.py
```

## License

MIT License. See [LICENSE](LICENSE).
