#!/bin/bash
# Run server and client demo

cd /Users/Stanislav_Deviatov/src/github/mcp-tasks-demo

echo "Starting MCP server..."
uv run src/server.py > /tmp/mcp-demo-server.log 2>&1 &
SERVER_PID=$!

echo "Waiting for server to start..."
sleep 5

echo "Running client demo..."
uv run src/client.py

echo ""
echo "Stopping server..."
kill $SERVER_PID 2>/dev/null
wait $SERVER_PID 2>/dev/null

echo "Demo complete!"
