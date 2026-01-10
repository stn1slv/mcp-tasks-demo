#!/bin/bash
# Run client demo (server is launched automatically via STDIO)

cd "$(dirname "$0")"

echo "Running MCP Tasks Demo..."
echo "--------------------------------"
uv run src/client.py
echo "--------------------------------"
echo "Demo complete!"
