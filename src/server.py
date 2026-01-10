#!/usr/bin/env python3
"""
MCP Tasks Demo Server

This server demonstrates various task capabilities in FastMCP 2.x including:
- Long-running computations
- Cancelable operations
- Progress reporting
- File processing
- Required vs optional task support

Task Support Modes:
- task=True: Optional task support (can run sync or async)
- task=TaskConfig(mode="required"): Must run as background task
- task=False: Forbidden (cannot run as task)
"""

import asyncio
import hashlib
import time
from datetime import datetime
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.tasks import TaskConfig

# Create the MCP server with task support
mcp = FastMCP("tasks-demo")


@mcp.tool(task=True)
async def slow_computation(duration: int = 5) -> str:
    """
    Performs a slow computation that can run in the background.
    
    This tool demonstrates optional task support - it can be called
    normally or as a background task.
    
    Args:
        duration: How long the computation should take (in seconds)
    
    Returns:
        Result of the computation with timing information
    """
    start_time = time.time()
    
    # Simulate a long-running computation
    for i in range(duration):
        await asyncio.sleep(1)
        progress = ((i + 1) / duration) * 100
        print(f"Progress: {progress:.1f}% complete")
    
    elapsed = time.time() - start_time
    result = f"Computation completed after {elapsed:.2f} seconds (requested: {duration}s)"
    
    return result


@mcp.tool(task=True)
async def fibonacci_sequence(n: int = 10, delay: float = 0.5) -> dict[str, Any]:
    """
    Generates Fibonacci sequence with artificial delay.
    
    Demonstrates a task that produces intermediate results and can be
    monitored for progress.
    
    Args:
        n: Number of Fibonacci numbers to generate
        delay: Delay between each number (in seconds)
    
    Returns:
        Dictionary with the sequence and metadata
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    
    sequence = []
    a, b = 0, 1
    
    for i in range(n):
        sequence.append(a)
        print(f"Generated {i + 1}/{n} numbers: {a}")
        a, b = b, a + b
        
        if i < n - 1:  # Don't sleep after the last one
            await asyncio.sleep(delay)
    
    return {
        "sequence": sequence,
        "count": n,
        "last_value": sequence[-1],
        "generated_at": datetime.now().isoformat()
    }


@mcp.tool(task=True)
async def process_text(text: str, operation: str = "hash") -> dict[str, Any]:
    """
    Processes text with various operations that might take time.
    
    Args:
        text: The text to process
        operation: Operation to perform (hash, reverse, count, analyze)
    
    Returns:
        Results of the text processing
    """
    # Simulate some processing time
    await asyncio.sleep(1)
    
    results = {
        "operation": operation,
        "input_length": len(text),
        "timestamp": datetime.now().isoformat()
    }
    
    if operation == "hash":
        results["md5"] = hashlib.md5(text.encode()).hexdigest()
        results["sha256"] = hashlib.sha256(text.encode()).hexdigest()
        await asyncio.sleep(0.5)
        
    elif operation == "reverse":
        results["reversed"] = text[::-1]
        
    elif operation == "count":
        results["characters"] = len(text)
        results["words"] = len(text.split())
        results["lines"] = len(text.splitlines())
        
    elif operation == "analyze":
        # More intensive operation
        await asyncio.sleep(2)
        results["uppercase_count"] = sum(1 for c in text if c.isupper())
        results["lowercase_count"] = sum(1 for c in text if c.islower())
        results["digit_count"] = sum(1 for c in text if c.isdigit())
        results["unique_chars"] = len(set(text))
    else:
        raise ValueError(f"Unknown operation: {operation}")
    
    return results


@mcp.tool(task=TaskConfig(mode="required"))
async def batch_process(items: list[str], delay_per_item: float = 1.0) -> dict[str, Any]:
    """
    Process multiple items in batch - REQUIRES task execution.
    
    This tool demonstrates required task support. It must be called
    as a background task.
    
    Args:
        items: List of items to process
        delay_per_item: Delay between processing each item
    
    Returns:
        Results of batch processing
    """
    results = []
    start_time = time.time()
    
    for idx, item in enumerate(items):
        print(f"Processing item {idx + 1}/{len(items)}: {item}")
        
        # Simulate processing
        await asyncio.sleep(delay_per_item)
        
        results.append({
            "item": item,
            "processed_at": datetime.now().isoformat(),
            "length": len(item),
            "index": idx
        })
    
    elapsed = time.time() - start_time
    
    return {
        "total_items": len(items),
        "processed_items": len(results),
        "elapsed_time": elapsed,
        "results": results,
        "completed_at": datetime.now().isoformat()
    }


@mcp.tool(task=True)
async def cancelable_work(iterations: int = 100, delay: float = 0.1) -> dict[str, Any]:
    """
    Long-running work that can be cancelled.
    
    Demonstrates how tasks can be cancelled mid-execution. The server
    will handle the cancellation gracefully.
    
    Args:
        iterations: Number of iterations to perform
        delay: Delay between iterations
    
    Returns:
        Results including how many iterations completed
    """
    completed = 0
    
    try:
        for i in range(iterations):
            # Check if we should stop (FastMCP handles cancellation)
            await asyncio.sleep(delay)
            completed = i + 1
            
            if completed % 10 == 0:
                print(f"Completed {completed}/{iterations} iterations")
    except asyncio.CancelledError:
        print(f"Work cancelled after {completed} iterations")
        raise
    
    return {
        "total_iterations": iterations,
        "completed_iterations": completed,
        "was_cancelled": False,
        "completed_at": datetime.now().isoformat()
    }


@mcp.tool()
async def get_server_info() -> dict[str, Any]:
    """
    Get information about the server's task capabilities.
    
    This is a regular tool (not task-enabled) that returns metadata
    about the server.
    
    Returns:
        Server information and capabilities
    """
    return {
        "server_name": "MCP Tasks Demo Server",
        "fastmcp_version": "2.x",
        "task_support": {
            "slow_computation": "optional",
            "fibonacci_sequence": "optional",
            "process_text": "optional",
            "batch_process": "required",
            "cancelable_work": "optional",
            "get_server_info": "forbidden"
        },
        "description": "Demo server showcasing MCP task capabilities",
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    # Run the server
    mcp.run()
