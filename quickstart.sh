#!/bin/bash
# Quick start script for MCP Tasks Demo

set -e

echo "🚀 MCP Tasks Demo - Quick Start"
echo "================================"
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed"
    echo ""
    echo "Please install uv first:"
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo ""
    exit 1
fi

echo "✅ uv is installed"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
uv sync
echo "✅ Dependencies installed"
echo ""

# Run the demo
echo "🎬 Starting interactive demo..."
echo ""
uv run src/client.py
