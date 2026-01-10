# Project Summary

## MCP Tasks Demo - Complete Setup

This demo application showcases MCP (Model Context Protocol) Tasks using FastMCP 2.x and uv.

### What's Included

✔️ **Server Implementation** ([src/server.py](src/server.py))
- 6 different tools demonstrating various task capabilities
- Optional, required, and forbidden task support levels
- Progress reporting and status updates
- Cancellation support
- Long-running operations simulation

✔️ **Client Implementation** ([src/client.py](src/client.py))
- 8 interactive demos
- Status monitoring with callbacks
- Concurrent task execution
- Task cancellation
- Timeout handling
- Graceful degradation

✅ **Documentation**
- Comprehensive [README.md](README.md) with setup instructions
- Detailed [EXAMPLES.md](EXAMPLES.md) with code samples
- Configuration example ([mcp-config.json](mcp-config.json))
- Quick start script ([quickstart.sh](quickstart.sh))

### Quick Start

```bash
# 1. Install dependencies
uv sync

# 2. Run the interactive demo
uv run client.py

# 3. Or use the quick start script
./quickstart.sh
```

### Project Files

```
mcp-tasks-demo/
├── README.md              # Main documentation
├── EXAMPLES.md            # Detailed code examples
├── LICENSE                # MIT license
├── pyproject.toml         # Project configuration
├── uv.lock                # Dependency lock file
├── server.py              # MCP server with task-enabled tools
├── client.py              # Interactive demo client
├── mcp-config.json        # Example MCP client configuration
├── quickstart.sh          # Quick start script
└── .gitignore             # Git ignore rules
```

### Key Features Demonstrated

#### Server Features
1. **Optional Task Support** - Tools can run with or without tasks
   - `slow_computation` - Simulates long computation
   - `fibonacci_sequence` - Generates numbers with delay
   - `process_text` - Text processing operations
   - `cancelable_work` - Cancelable long-running task

2. **Required Task Support** - Must be run as background task
   - `batch_process` - Batch processing that requires tasks

3. **Regular Tools** - Cannot be run as tasks
   - `get_server_info` - Returns server metadata

#### Client Features
1. **Basic Task Execution** - Start and wait for tasks
2. **Status Monitoring** - Real-time status callbacks
3. **Concurrent Execution** - Run multiple tasks simultaneously
4. **Cancellation** - Cancel running tasks
5. **Timeouts** - Wait with configurable timeouts
6. **Async Callbacks** - Both sync and async status callbacks
7. **Graceful Degradation** - Works with non-task servers
8. **Error Handling** - Proper error handling and recovery

### MCP Task Protocol Compliance

This implementation follows the [MCP Task Protocol Specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks):

- ✅ Task creation with TTL support
- ✅ Task status polling
- ✅ Status notifications
- ✅ Result retrieval
- ✅ Task cancellation
- ✅ Task listing
- ✅ Progress reporting
- ✅ Capability negotiation
- ✅ Tool-level task support configuration

### Technology Stack

- **FastMCP 2.14.2+ (pinned to <3)** - MCP protocol implementation with task support
  - Pinned to v2 to avoid breaking changes when FastMCP 3.0 is released
- **Python 3.13+** - Modern Python with async/await
- **uv** - Fast Python package manager
- **asyncio** - Python async runtime

### Usage Examples

#### Run Server Standalone
```bash
uv run src/server.py
```

#### Run Interactive Demo
```bash
uv run src/client.py
```

#### Use in MCP Client
Configure your MCP client with [mcp-config.json](mcp-config.json):
```json
{
  "mcpServers": {
    "mcp-tasks-demo": {
      "command": "uv",
      "args": ["--directory", "/path/to/mcp-tasks-demo", "run", "server.py"]
    }
  }
}
```

### Development

#### Install Dependencies
```bash
uv sync
```

#### Run Tests
```bash
# Start server in one terminal
uv run src/server.py

# Run client in another terminal
uv run src/client.py

# Run verification
uv run tests/verify.py

# Test server startup
uv run tests/test_server.py
```

#### Add New Tools
See [EXAMPLES.md](EXAMPLES.md) for detailed examples of adding new tools.

### Resources

- [MCP Task Specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks)
- [FastMCP Tasks Documentation](https://gofastmcp.com/clients/tasks.md)
- [FastMCP Documentation](https://gofastmcp.com/)
- [uv Documentation](https://docs.astral.sh/uv/)

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                      MCP Client                          │
│  (client.py - Interactive Demo)                         │
│                                                          │
│  • Sends task-augmented requests                        │
│  • Polls for status updates                             │
│  • Receives notifications                               │
│  • Retrieves results                                    │
│  • Cancels tasks                                        │
└────────────────┬────────────────────────────────────────┘
                 │
                 │ MCP Protocol (stdio)
                 │
┌────────────────▼────────────────────────────────────────┐
│                      MCP Server                          │
│  (server.py - Task-Enabled Tools)                       │
│                                                          │
│  • Accepts task-augmented requests                      │
│  • Manages task lifecycle                               │
│  • Reports status updates                               │
│  • Handles cancellation                                 │
│  • Returns results                                      │
│                                                          │
│  Tools:                                                 │
│  ├─ slow_computation (optional)                         │
│  ├─ fibonacci_sequence (optional)                       │
│  ├─ process_text (optional)                             │
│  ├─ batch_process (required)                            │
│  ├─ cancelable_work (optional)                          │
│  └─ get_server_info (forbidden)                         │
└─────────────────────────────────────────────────────────┘
```

### Task Lifecycle

```
1. Client Request (task=True)
   ↓
2. Server Creates Task
   ├─ Generates task ID
   ├─ Sets status to "working"
   └─ Returns CreateTaskResult
   ↓
3. Background Execution
   ├─ Server processes request
   ├─ Reports progress
   └─ Updates status
   ↓
4. Client Polling
   ├─ tasks/get for status
   ├─ Receives notifications
   └─ Monitors progress
   ↓
5. Completion
   ├─ Status → "completed"/"failed"/"cancelled"
   └─ tasks/result returns final result
```

### Testing Checklist

- [x] Server starts without errors
- [x] Dependencies install correctly with uv
- [x] Basic task execution works
- [x] Status callbacks fire correctly
- [x] Concurrent tasks execute properly
- [x] Task cancellation works
- [x] Timeout handling works
- [x] Error handling works
- [x] All demo scenarios run successfully
- [x] Documentation is complete and accurate

### Next Steps

1. **Run the demo**
   ```bash
   uv run client.py
   ```

2. **Explore the examples**
   - Check [EXAMPLES.md](EXAMPLES.md) for detailed code samples
   - Try different demo scenarios
   - Experiment with parameters

3. **Integrate with your MCP client**
   - Use [mcp-config.json](mcp-config.json) as a template
   - Configure your MCP client to connect to the server
   - Test task-enabled operations

4. **Extend the demo**
   - Add your own tools
   - Implement custom task logic
   - Experiment with different patterns

### Support

For issues or questions:
- Review [README.md](README.md) for documentation
- Check [EXAMPLES.md](EXAMPLES.md) for code samples
- See [MCP Task Specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks)
- Visit [FastMCP Documentation](https://gofastmcp.com/)

### License

MIT License - See [LICENSE](LICENSE) file for details.

---

**Status**: ✅ Ready to use
**Last Updated**: January 10, 2026
**FastMCP Version**: 2.14.2+ (pinned to <3)
**Python Version**: 3.13+
