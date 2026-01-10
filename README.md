# MCP Tasks Demo

A comprehensive demonstration of MCP (Model Context Protocol) Tasks using **FastMCP 2.x** and **uv** for dependency management.

This project showcases the MCP task protocol capabilities including background execution, status monitoring, cancellation, and graceful degradation.

## Features

This demo implements and demonstrates:

### Server Capabilities
- ✅ **Optional Task Support** - Tools that can run either synchronously or as background tasks
- ✅ **Required Task Support** - Tools that must run as background tasks
- ✅ **Progress Reporting** - Real-time status updates during task execution
- ✅ **Cancellable Operations** - Tasks that can be gracefully cancelled mid-execution
- ✅ **Multiple Tool Types**:
  - Long-running computations
  - Fibonacci sequence generation
  - Text processing operations
  - Batch processing
  - Cancelable work

### Client Capabilities
- ✅ **Background Task Execution** - Request operations to run asynchronously
- ✅ **Status Monitoring** - Poll for task status and receive real-time updates
- ✅ **Status Callbacks** - Both sync and async callback support
- ✅ **Concurrent Tasks** - Run multiple tasks simultaneously
- ✅ **Task Cancellation** - Cancel running tasks
- ✅ **Wait with Timeout** - Wait for completion with configurable timeouts
- ✅ **Graceful Degradation** - Seamless fallback when servers don't support tasks

## Prerequisites

- **Python 3.13+**
- **uv** - Fast Python package installer and resolver

### Installing uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or with pip
pip install uv
```

## Installation

1. Clone the repository:
```bash
cd /path/to/mcp-tasks-demo
```

2. Install dependencies with uv:
```bash
uv sync
```

This will create a virtual environment and install all dependencies including FastMCP 2.14.0+ (pinned to v2 to avoid breaking changes in v3).

## Project Structure

```
mcp-tasks-demo/
├── src/
│   ├── __init__.py         # Package marker
│   ├── server.py           # MCP server with task-enabled tools
│   └── client.py           # Demo client showing task usage patterns
├── tests/
│   ├── __init__.py         # Package marker
│   ├── test_server.py      # Server tests
│   └── verify.py           # Setup verification script
├── README.md               # This file
├── EXAMPLES.md             # Detailed code examples
├── PROJECT_SUMMARY.md      # Project overview
├── LICENSE                 # License file
├── pyproject.toml          # Project configuration and dependencies
├── mcp-config.json         # Example MCP client configuration
└── quickstart.sh           # Quick start script
```

## Usage

### Running the Server Standalone

To run the server in standalone mode:

```bash
uv run src/server.py
```

The server will start and wait for connections via stdio.

### Running the Interactive Demo

The client provides an interactive menu to explore different task features:

```bash
uv run src/client.py
```

You'll see a menu like this:

```
🎯 MCP TASKS DEMO - FastMCP 2.x Client
============================================================

Select a demo to run:
  1. Basic Task Execution
  2. Status Monitoring
  3. Concurrent Tasks
  4. Task Cancellation
  5. Required Task
  6. Wait with Timeout
  7. Async Callbacks
  8. Graceful Degradation
  0. Run all demos
============================================================

Enter your choice (0-8):
```

### Demo Descriptions

1. **Basic Task Execution** - Simple background task with result retrieval
2. **Status Monitoring** - Real-time status updates using callbacks
3. **Concurrent Tasks** - Running multiple tasks simultaneously
4. **Task Cancellation** - Cancelling a long-running task
5. **Required Task** - Tool that requires task execution (batch processing)
6. **Wait with Timeout** - Waiting for completion with timeout handling
7. **Async Callbacks** - Using async status update callbacks
8. **Graceful Degradation** - Handling servers without task support

## Server Tools

### `slow_computation(duration: int = 5)`
**Task Support:** Optional

Performs a slow computation that simulates a long-running operation.
- Can be called normally or as a background task
- Reports progress during execution
- Useful for testing basic task functionality

### `fibonacci_sequence(n: int = 10, delay: float = 0.5)`
**Task Support:** Optional

Generates a Fibonacci sequence with artificial delay between each number.
- Demonstrates intermediate progress reporting
- Returns sequence metadata
- Good for testing status monitoring

### `process_text(text: str, operation: str = "hash")`
**Task Support:** Optional

Processes text with various operations:
- `hash` - Generate MD5 and SHA256 hashes
- `reverse` - Reverse the text
- `count` - Count characters, words, and lines
- `analyze` - Detailed character analysis (slower)

### `batch_process(items: list[str], delay_per_item: float = 1.0)`
**Task Support:** Required ⚠️

Process multiple items in batch - **MUST** be called as a background task.
- Demonstrates required task support
- Returns detailed processing results
- Will error if called without `task=True`

### `cancelable_work(iterations: int = 100, delay: float = 0.1)`
**Task Support:** Optional

Long-running work that can be cancelled mid-execution.
- Demonstrates graceful cancellation
- Reports completed iterations
- Useful for testing task cancellation

### `get_server_info()`
**Task Support:** Forbidden

Returns server metadata and capabilities.
- Regular synchronous tool
- Lists all tools and their task support levels
- Cannot be run as a background task

## Client API Examples

### Basic Task Execution

```python
from fastmcp import Client

async with Client("src/server.py") as client:
    # Start a background task
    task = await client.call_tool(
        "slow_computation",
        {"duration": 5},
        task=True
    )
    
    print(f"Task ID: {task.task_id}")
    
    # Do other work while it runs...
    
    # Get the result when ready
    result = await task.result()
    print(result.content[0].text)
```

### Status Monitoring

```python
# Define a status callback
def on_status_change(status):
    print(f"Status: {status.status} - {status.statusMessage}")

task = await client.call_tool("fibonacci_sequence", {"n": 10}, task=True)
task.on_status_change(on_status_change)

result = await task.result()
```

### Concurrent Tasks

```python
# Start multiple tasks
task1 = await client.call_tool("slow_computation", {"duration": 3}, task=True)
task2 = await client.call_tool("process_text", {"text": "Hello"}, task=True)

# Wait for all to complete
results = await asyncio.gather(
    task1.result(),
    task2.result()
)
```

### Task Cancellation

```python
task = await client.call_tool("cancelable_work", {"iterations": 100}, task=True)

# Let it run for a bit
await asyncio.sleep(2)

# Cancel it
await task.cancel()

# Check final status
status = await task.status()
print(f"Status: {status.status}")  # "cancelled"
```

### Wait with Timeout

```python
task = await client.call_tool("slow_computation", {"duration": 10}, task=True)

try:
    status = await task.wait(timeout=3.0)
    print("Completed within timeout!")
except asyncio.TimeoutError:
    print("Still running...")
    result = await task.result()  # Wait for actual completion
```

## MCP Task Protocol

This demo implements the [MCP Task Protocol](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks) which enables:

### Task Lifecycle
1. **Creation** - Requestor sends task-augmented request
2. **Polling** - Requestor polls for status updates
3. **Completion** - Task reaches terminal state (completed/failed/cancelled)
4. **Result Retrieval** - Requestor retrieves final result

### Task States
- `working` - Task is being processed
- `input_required` - Task needs input (not demonstrated in this basic demo)
- `completed` - Task finished successfully
- `failed` - Task encountered an error
- `cancelled` - Task was cancelled

### Task Support Levels
- **Optional** - Tool can run with or without task support
- **Required** - Tool must be called with `task=True`
- **Forbidden** - Tool cannot run as a task (default for regular tools)

## Technical Details

### Dependencies
- **FastMCP 2.14.0+ (pinned to <3)** - Implements MCP protocol with task support
  - Pinned to v2 to avoid breaking changes when FastMCP 3.0 is released
- **Python 3.13+** - Required for modern async features

### Task Features in FastMCP

FastMCP 2.x provides:
- Automatic task ID generation
- Built-in status tracking
- Progress reporting
- Cancellation support
- Graceful degradation for non-task servers

### Configuration

The `task` parameter in `@mcp.tool()` decorator controls task behavior:

```python
# Optional: Can run as task or normally (boolean shortcut)
@mcp.tool(task=True)
async def my_tool():
    pass

# Required: Must run as task
from fastmcp.server.tasks import TaskConfig

@mcp.tool(task=TaskConfig(mode="required"))
async def batch_tool():
    pass

# Forbidden: Cannot run as task (default, or explicit)
@mcp.tool(task=False)
async def sync_tool():
    pass

# Also forbidden (default when no task parameter)
@mcp.tool()
async def another_sync_tool():
    pass
```

**Boolean Shortcuts:**
- `task=True` → `TaskConfig(mode="optional")` - Can run with or without tasks
- `task=False` → `TaskConfig(mode="forbidden")` - Cannot run as task

## Development

### Running Tests

```bash
# Test the server
uv run src/server.py

# In another terminal, test the client
uv run src/client.py

# Run verification tests
uv run tests/verify.py
```

### Adding New Tools

1. Add a new tool function to `src/server.py`:
```python
@mcp.tool(task=True)  # Optional task support
async def my_new_tool(param: str) -> str:
    # Your implementation
    await asyncio.sleep(1)  # Simulate work
    return f"Processed: {param}"
```

2. Add a demo in `client.py`:
```python
async def demo_my_feature():
    async with Client("src/server.py") as client:
        task = await client.call_tool("my_new_tool", {"param": "test"}, task=True)
        result = await task.result()
        print(result.content[0].text)
```

## Architecture

### Server (src/server.py)
- Implements MCP server with task capabilities
- Defines tools with various task support levels
- Handles task lifecycle and status reporting
- Supports cancellation and progress updates

### Client (src/client.py)
- Demonstrates task consumption patterns
- Shows different waiting strategies
- Implements status monitoring
- Handles concurrent task execution

## Troubleshooting

### Error: "Task augmentation required"
Some tools require `task=True`. Make sure to pass this parameter when calling tools marked with `task_support="required"`.

### Tasks not running in background
Check that:
1. FastMCP version is 2.14.0 or higher
2. Server is started with task capabilities
3. Client is using `task=True` parameter

### Callbacks not firing
Ensure you register callbacks before the task completes:
```python
task = await client.call_tool(..., task=True)
task.on_status_change(callback)  # Register immediately
result = await task.result()
```

## Resources

- [MCP Task Specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks)
- [FastMCP Tasks Documentation](https://gofastmcp.com/clients/tasks.md)
- [FastMCP Documentation](https://gofastmcp.com/)
- [Model Context Protocol](https://modelcontextprotocol.io/)

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! This is a demo project to showcase MCP task capabilities. Feel free to:
- Add more demo scenarios
- Improve documentation
- Add new example tools
- Report issues or suggest improvements

## Acknowledgments

Built with:
- [FastMCP](https://github.com/jlowin/fastmcp) - Fast MCP implementation
- [uv](https://github.com/astral-sh/uv) - Fast Python package manager
- [Model Context Protocol](https://modelcontextprotocol.io/) - Open protocol for AI context