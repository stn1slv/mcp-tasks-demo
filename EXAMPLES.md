# MCP Tasks Examples

This document provides detailed examples of using the MCP Tasks Demo.

## Running Individual Demos

### Demo 1: Basic Task Execution

The simplest example of running a tool as a background task:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("src/server.py") as client:
        # Start a background task
        task = await client.call_tool(
            "slow_computation",
            {"duration": 5},
            task=True
        )
        
        print(f"Task started: {task.task_id}")
        print(f"Running in background: {not task.returned_immediately}")
        
        # Get the result (blocks until complete)
        result = await task.result()
        print(f"Result: {result.content[0].text}")

asyncio.run(main())
```

**Expected Output:**
```
Task started: <uuid>
Running in background: True
Result: Computation completed after 5.XX seconds (requested: 5s)
```

### Demo 2: Status Monitoring

Monitor task status with callbacks:

```python
import asyncio
from datetime import datetime
from fastmcp import Client

def on_status_change(status):
    """Called whenever task status changes"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] Status: {status.status}")
    if status.statusMessage:
        print(f"  Message: {status.statusMessage}")

async def main():
    async with Client("src/server.py") as client:
        task = await client.call_tool(
            "fibonacci_sequence",
            {"n": 10, "delay": 0.5},
            task=True
        )
        
        # Register callback
        task.on_status_change(on_status_change)
        
        # Do other work while task runs
        await asyncio.sleep(2)
        print("Still doing other work...")
        
        # Wait for completion
        result = await task.result()
        print(f"Fibonacci sequence: {result.content[0].text}")

asyncio.run(main())
```

### Demo 3: Concurrent Task Execution

Run multiple tasks simultaneously:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("src/server.py") as client:
        # Start multiple tasks
        task1 = await client.call_tool(
            "slow_computation",
            {"duration": 3},
            task=True
        )
        
        task2 = await client.call_tool(
            "process_text",
            {"text": "Hello, MCP!", "operation": "analyze"},
            task=True
        )
        
        task3 = await client.call_tool(
            "fibonacci_sequence",
            {"n": 5, "delay": 0.3},
            task=True
        )
        
        print("All tasks started, waiting for completion...")
        
        # Wait for all tasks concurrently
        results = await asyncio.gather(
            task1.result(),
            task2.result(),
            task3.result()
        )
        
        print("\nAll tasks completed!")
        for i, result in enumerate(results, 1):
            print(f"Task {i}: {result.content[0].text[:50]}...")

asyncio.run(main())
```

### Demo 4: Task Cancellation

Cancel a long-running task:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("src/server.py") as client:
        # Start a long-running task
        task = await client.call_tool(
            "cancelable_work",
            {"iterations": 100, "delay": 0.2},
            task=True
        )
        
        print(f"Task {task.task_id} started")
        print("Running for 3 seconds...")
        
        # Let it run for a bit
        await asyncio.sleep(3)
        
        # Cancel the task
        print("Cancelling task...")
        cancel_result = await task.cancel()
        
        print(f"Task status: {cancel_result.status}")
        print(f"Message: {cancel_result.statusMessage}")

asyncio.run(main())
```

**Expected Output:**
```
Task <uuid> started
Running for 3 seconds...
Cancelling task...
Task status: cancelled
Message: The task was cancelled by request.
```

### Demo 5: Required Task Support

Some tools require task execution:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("src/server.py") as client:
        # This tool REQUIRES task=True
        items = ["item1", "item2", "item3"]
        
        task = await client.call_tool(
            "batch_process",
            {"items": items, "delay_per_item": 1.0},
            task=True
        )
        
        print(f"Batch processing started: {task.task_id}")
        
        # Monitor progress
        while True:
            status = await task.status()
            print(f"Status: {status.status}")
            
            if status.status in ["completed", "failed", "cancelled"]:
                break
            
            await asyncio.sleep(1)
        
        # Get results
        result = await task.result()
        print(f"Batch complete: {result.content[0].text}")

asyncio.run(main())
```

### Demo 6: Wait with Timeout

Wait for task completion with a timeout:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("src/server.py") as client:
        task = await client.call_tool(
            "slow_computation",
            {"duration": 10},
            task=True
        )
        
        print("Waiting up to 3 seconds...")
        
        try:
            # Wait with timeout
            status = await task.wait(timeout=3.0)
            print(f"Completed within timeout! Status: {status.status}")
        except asyncio.TimeoutError:
            print("Didn't complete in time")
            print("Continuing to wait for actual completion...")
            
            # Wait without timeout
            result = await task.result()
            print(f"Result: {result.content[0].text}")

asyncio.run(main())
```

### Demo 7: Async Status Callbacks

Use async callbacks for status updates:

```python
import asyncio
from fastmcp import Client

async def on_status_async(status):
    """Async callback for status changes"""
    # Can perform async operations like logging to a database
    await asyncio.sleep(0.1)  # Simulate async work
    print(f"Async callback: {status.status}")

async def main():
    async with Client("src/server.py") as client:
        task = await client.call_tool(
            "fibonacci_sequence",
            {"n": 8, "delay": 0.5},
            task=True
        )
        
        # Register async callback
        task.on_status_change(on_status_async)
        
        result = await task.result()
        print(f"Result: {result.content[0].text}")

asyncio.run(main())
```

### Demo 8: Error Handling

Handle task failures gracefully:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("src/server.py") as client:
        try:
            # This will fail due to invalid operation
            task = await client.call_tool(
                "process_text",
                {"text": "Hello", "operation": "invalid_op"},
                task=True
            )
            
            result = await task.result()
            print(result.content[0].text)
            
        except Exception as e:
            print(f"Task failed: {e}")
            
            # Check task status
            status = await task.status()
            print(f"Final status: {status.status}")
            if status.statusMessage:
                print(f"Error message: {status.statusMessage}")

asyncio.run(main())
```

## Advanced Patterns

### Pattern 1: Task Queue

Process multiple items through a task queue:

```python
import asyncio
from fastmcp import Client

async def process_queue(items, client):
    """Process items through a task queue"""
    tasks = []
    
    # Start all tasks
    for item in items:
        task = await client.call_tool(
            "process_text",
            {"text": item, "operation": "hash"},
            task=True
        )
        tasks.append((item, task))
    
    # Wait for all to complete
    results = []
    for item, task in tasks:
        result = await task.result()
        results.append((item, result))
    
    return results

async def main():
    async with Client("src/server.py") as client:
        items = ["item1", "item2", "item3", "item4"]
        results = await process_queue(items, client)
        
        for item, result in results:
            print(f"{item}: {result.content[0].text[:50]}...")

asyncio.run(main())
```

### Pattern 2: Progress Bar

Show a progress bar while waiting for task completion:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("src/server.py") as client:
        task = await client.call_tool(
            "slow_computation",
            {"duration": 10},
            task=True
        )
        
        print("Processing: ", end="", flush=True)
        
        # Show progress while waiting
        while True:
            status = await task.status()
            
            if status.status == "completed":
                print(" ✓")
                break
            elif status.status in ["failed", "cancelled"]:
                print(" ✗")
                break
            else:
                print(".", end="", flush=True)
                await asyncio.sleep(1)
        
        result = await task.result()
        print(f"Result: {result.content[0].text}")

asyncio.run(main())
```

### Pattern 3: Retry on Failure

Retry failed tasks:

```python
import asyncio
from fastmcp import Client

async def call_with_retry(client, tool_name, args, max_retries=3):
    """Call a tool with retry logic"""
    for attempt in range(max_retries):
        try:
            task = await client.call_tool(tool_name, args, task=True)
            result = await task.result()
            return result
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print("Retrying...")
                await asyncio.sleep(1)
            else:
                raise

async def main():
    async with Client("src/server.py") as client:
        result = await call_with_retry(
            client,
            "slow_computation",
            {"duration": 5},
            max_retries=3
        )
        print(f"Success: {result.content[0].text}")

asyncio.run(main())
```

## Testing

### Unit Test Example

```python
import asyncio
import pytest
from fastmcp import Client

@pytest.mark.asyncio
async def test_slow_computation():
    """Test slow computation task"""
    async with Client("src/server.py") as client:
        task = await client.call_tool(
            "slow_computation",
            {"duration": 1},
            task=True
        )
        
        assert task.task_id is not None
        
        result = await task.result()
        assert "completed" in result.content[0].text.lower()

@pytest.mark.asyncio
async def test_task_cancellation():
    """Test task can be cancelled"""
    async with Client("src/server.py") as client:
        task = await client.call_tool(
            "cancelable_work",
            {"iterations": 100, "delay": 0.5},
            task=True
        )
        
        await asyncio.sleep(1)
        
        cancel_result = await task.cancel()
        assert cancel_result.status == "cancelled"
```

## Troubleshooting Examples

### Problem: Task not running in background

```python
async def diagnose_task_support():
    async with Client("src/server.py") as client:
        # Get server info
        info = await client.call_tool("get_server_info", {})
        print("Server capabilities:", info.content[0].text)
        
        # Test task execution
        task = await client.call_tool(
            "slow_computation",
            {"duration": 1},
            task=True
        )
        
        if task.returned_immediately:
            print("⚠️  Server doesn't support background tasks")
        else:
            print("✓ Background tasks working")
```

### Problem: Callback not firing

```python
async def test_callbacks():
    callback_called = False
    
    def on_status(status):
        nonlocal callback_called
        callback_called = True
        print(f"Callback fired: {status.status}")
    
    async with Client("src/server.py") as client:
        task = await client.call_tool(
            "slow_computation",
            {"duration": 2},
            task=True
        )
        
        # Register callback BEFORE waiting
        task.on_status_change(on_status)
        
        result = await task.result()
        
        print(f"Callback was called: {callback_called}")
```

## Performance Tips

1. **Use concurrent tasks for independent operations**
   ```python
   # Good: Concurrent
   results = await asyncio.gather(
       task1.result(),
       task2.result()
   )
   
   # Bad: Sequential
   result1 = await task1.result()
   result2 = await task2.result()
   ```

2. **Poll efficiently**
   ```python
   # Respect pollInterval from server
   status = await task.status()
   if status.pollInterval:
       await asyncio.sleep(status.pollInterval / 1000)
   ```

3. **Cancel unneeded tasks**
   ```python
   # Clean up tasks you no longer need
   if condition:
       await task.cancel()
   ```

4. **Use timeouts to avoid blocking forever**
   ```python
   try:
       status = await task.wait(timeout=30.0)
   except asyncio.TimeoutError:
       await task.cancel()
   ```
