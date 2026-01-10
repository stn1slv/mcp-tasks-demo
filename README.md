# MCP Tasks Demo

A minimal demonstration of the Model Context Protocol (MCP) Tasks feature using FastMCP 2.x.

## Overview

This project demonstrates all MCP task lifecycle states with a single background task tool:

- **working**: Task executing in background with progress updates
- **completed**: Task finished successfully  
- **failed**: Task encountered an error
- **cancelled**: Task was cancelled by client

## Quick Start

```bash
# Install dependencies
uv sync

# Run client demos (server is started automatically)
uv run src/client.py
```

## Architecture

### Server ([src/server.py](src/server.py))
- Single tool: `background_work`
- Parameters:
  - `duration`: How long to run (1-60 seconds)
  - `should_fail`: Whether to fail mid-execution (default: False)
- STDIO transport (launched as subprocess by client)

### Client ([src/client.py](src/client.py))  
- 5 demos showing all task states:
  1. **COMPLETED**: 5-second task that finishes successfully
  2. **FAILED**: 10-second task that fails at 50%
  3. **CANCELLED**: 20-second task cancelled after 5s
  4. **WORKING → COMPLETED**: 7-second task with 3 WORKING status checks, then COMPLETED
  5. **WORKING → FAILED**: 7-second task with 3 WORKING status checks, then FAILED

## Requirements

### Dependencies
- **FastMCP 2.14.0+ (pinned to <3)** - Implements MCP protocol with task support
- **Python 3.13+** - Required for modern async features

### Installation

1. Install `uv` (fast Python package manager):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Clone and setup:
```bash
git clone <repo-url>
cd mcp-tasks-demo
uv sync
```

## Usage

### Running the Server

The server uses HTTP transport on port 8000:

```bash
uv run src/server.py
```

The server will start and listen for connections:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Running the Client

Run all demos:
```bash
uv run src/client.py
```

### Custom Tool Usage

```python
from fastmcp import Client

async with Client("http://127.0.0.1:8000/mcp") as client:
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

## Project Structure

```
mcp-tasks-demo/
├── src/
│   ├── server.py       # MCP server with background_work tool
│   └── client.py       # Demo client showing all task states
├── pyproject.toml      # Project configuration
├── mcp-config.json     # MCP server configuration
└── README.md           # This file
```

## How It Works

1. **Client** requests tool execution with `task=True`
2. **Server** starts background task and returns task ID immediately
3. **Client** polls for status or waits for result
4. **Server** executes work asynchronously with progress reporting
5. **Task** completes, fails, or gets cancelled based on parameters

## Task States

| State | Description | Triggered By |
|-------|-------------|--------------|
| `working` | Task is executing | Tool is running |
| `completed` | Task finished successfully | Tool returns normally |
| `failed` | Task encountered error | Tool raises exception or `should_fail=True` |
| `cancelled` | Task was cancelled | Client calls `task.cancel()` |

## Note on Transport

This demo uses **STDIO transport** (subprocess) because FastMCP 2.14.2 has a known limitation with HTTP transport where background tasks may not execute correctly on the server side ("Background tasks require a running FastMCP server context"). STDIO transport works reliably for this demonstration.

## License

MIT License - See LICENSE file for details.
