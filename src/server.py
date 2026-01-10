#!/usr/bin/env python3
"""
MCP Tasks Demo Server

A minimal demo showing MCP task lifecycle with a single background task tool.

Demonstrates all task states:
- working: Task is executing in background
- completed: Task finished successfully
- failed: Task encountered an error
- cancelled: Task was cancelled by client

Transport: HTTP on port 8000
"""

import asyncio
from datetime import datetime

from fastmcp import FastMCP

import logging

# Create the MCP server with task support
mcp = FastMCP("tasks-demo", tasks=True)

# Suppress docket worker error logging to avoid tracebacks in demo output
logging.getLogger("docket.worker").setLevel(logging.CRITICAL)

@mcp.tool(task=True)
async def background_work(
    duration: int,
    should_fail: bool = False
) -> str:
    """
    Execute background work for a specified duration.
    
    This tool demonstrates all task lifecycle states:
    - working: Reports progress while executing
    - completed: Finishes successfully (default)
    - failed: Raises error if should_fail=True
    - cancelled: Can be interrupted via cancellation
    
    Args:
        duration: How long to run in seconds (1-60)
        should_fail: If True, task will fail after 50% completion
        
    Returns:
        Success message with execution details
    """
    start_time = datetime.now()
    
    # Validate duration
    if duration < 1 or duration > 60:
        raise ValueError("Duration must be between 1 and 60 seconds")
    
    completed_iterations = 0
    
    try:
        # Execute work with progress reporting
        for i in range(duration):
            # Check if we should fail midway
            if should_fail and i >= duration // 2:
                raise RuntimeError(f"Task failed after {i} seconds as requested")
            
            # Report progress
            progress = (i + 1) / duration * 100
            await asyncio.sleep(1)
            completed_iterations = i + 1
            print(f"Progress: {progress:.0f}% ({completed_iterations}/{duration}s)")
        
        # Calculate execution time
        elapsed = (datetime.now() - start_time).total_seconds()
        
        return (
            f"✅ Background work completed successfully!\n"
            f"Duration: {duration}s (actual: {elapsed:.2f}s)\n"
            f"Finished at: {datetime.now().isoformat()}"
        )
        
    except asyncio.CancelledError:
        # Handle cancellation gracefully
        elapsed = (datetime.now() - start_time).total_seconds()
        print(f"⚠️ Task cancelled after {completed_iterations}/{duration} iterations")
        raise  # Re-raise to properly propagate cancellation


if __name__ == "__main__":
    # Run the server with stdio transport (supporting background tasks)
    mcp.run(log_level="CRITICAL")
