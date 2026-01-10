#!/usr/bin/env python3
"""
MCP Tasks Demo Client

This client demonstrates how to interact with task-enabled MCP servers:
- Requesting background task execution
- Polling for task status
- Receiving real-time status updates
- Cancelling running tasks
- Retrieving results
- Handling graceful degradation
"""

import asyncio
from datetime import datetime

from fastmcp import Client


async def demo_basic_task_execution():
    """Demo 1: Basic task execution with result retrieval"""
    print("\n" + "=" * 60)
    print("DEMO 1: Basic Task Execution")
    print("=" * 60)
    
    async with Client("src/server.py") as client:
        print("\n📋 Getting server info...")
        info = await client.call_tool("get_server_info", {})
        print(f"Server: {info.content[0].text}")
        
        print("\n🚀 Starting slow computation as background task...")
        task = await client.call_tool(
            "slow_computation",
            {"duration": 5},
            task=True
        )
        
        print(f"✅ Task created with ID: {task.task_id}")
        
        if task.returned_immediately:
            print("⚠️  Server doesn't support tasks - executed immediately")
        else:
            print("⏳ Task is running in background...")
        
        # Wait for result
        print("🔄 Waiting for result...")
        result = await task.result()
        print(f"✨ Result: {result.content[0].text}")


async def demo_status_monitoring():
    """Demo 2: Monitoring task status with callbacks"""
    print("\n" + "=" * 60)
    print("DEMO 2: Status Monitoring with Callbacks")
    print("=" * 60)
    
    async with Client("src/server.py") as client:
        print("\n🚀 Starting fibonacci sequence generation...")
        
        # Define status callback
        def on_status_change(status):
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] 📊 Status: {status.status} - {status.statusMessage or 'Processing...'}")
        
        task = await client.call_tool(
            "fibonacci_sequence",
            {"n": 10, "delay": 0.5},
            task=True
        )
        
        # Subscribe to status updates
        task.on_status_change(on_status_change)
        
        print(f"✅ Task {task.task_id} started")
        print("👀 Monitoring status changes...\n")
        
        # Periodically check status while doing other work
        for i in range(3):
            await asyncio.sleep(2)
            status = await task.status()
            print(f"   [Poll {i+1}] Current status: {status.status}")
        
        # Get final result
        result = await task.result()
        print(f"\n✨ Final result: {result.content[0].text}")


async def demo_concurrent_tasks():
    """Demo 3: Running multiple tasks concurrently"""
    print("\n" + "=" * 60)
    print("DEMO 3: Concurrent Task Execution")
    print("=" * 60)
    
    async with Client("src/server.py") as client:
        print("\n🚀 Starting multiple tasks concurrently...")
        
        # Start multiple tasks
        tasks = []
        
        task1 = await client.call_tool(
            "slow_computation",
            {"duration": 3},
            task=True
        )
        tasks.append(("slow_computation", task1))
        print(f"✅ Task 1 (slow_computation) started: {task1.task_id}")
        
        task2 = await client.call_tool(
            "process_text",
            {"text": "Hello, MCP Tasks!", "operation": "analyze"},
            task=True
        )
        tasks.append(("process_text", task2))
        print(f"✅ Task 2 (process_text) started: {task2.task_id}")
        
        task3 = await client.call_tool(
            "fibonacci_sequence",
            {"n": 5, "delay": 0.3},
            task=True
        )
        tasks.append(("fibonacci_sequence", task3))
        print(f"✅ Task 3 (fibonacci_sequence) started: {task3.task_id}")
        
        print("\n⏳ Waiting for all tasks to complete...")
        
        # Wait for all tasks
        results = await asyncio.gather(
            *[task.result() for _, task in tasks]
        )
        
        print("\n✨ All tasks completed!\n")
        for (name, task), result in zip(tasks, results):
            print(f"  • {name} ({task.task_id}): Success")


async def demo_task_cancellation():
    """Demo 4: Cancelling a running task"""
    print("\n" + "=" * 60)
    print("DEMO 4: Task Cancellation")
    print("=" * 60)
    
    async with Client("src/server.py") as client:
        print("\n🚀 Starting cancelable work...")
        
        task = await client.call_tool(
            "cancelable_work",
            {"iterations": 100, "delay": 0.2},
            task=True
        )
        
        print(f"✅ Task {task.task_id} started")
        print("⏰ Waiting 3 seconds before cancelling...")
        
        await asyncio.sleep(3)
        
        print("🛑 Cancelling task...")
        cancel_result = await task.cancel()
        print(f"✅ Cancellation status: {cancel_result.status}")
        
        # Try to get result (should reflect cancellation)
        try:
            status = await task.status()
            print(f"📊 Final task status: {status.status}")
        except Exception as e:
            print(f"⚠️  Error getting status: {e}")


async def demo_required_task():
    """Demo 5: Tool that requires task execution"""
    print("\n" + "=" * 60)
    print("DEMO 5: Required Task Execution")
    print("=" * 60)
    
    async with Client("src/server.py") as client:
        print("\n📝 The 'batch_process' tool REQUIRES task execution")
        print("🚀 Starting batch processing (must use task=True)...")
        
        items = ["item1", "item2", "item3", "item4", "item5"]
        
        task = await client.call_tool(
            "batch_process",
            {"items": items, "delay_per_item": 0.8},
            task=True
        )
        
        print(f"✅ Batch task {task.task_id} started")
        print(f"📦 Processing {len(items)} items...\n")
        
        # Monitor progress
        completed = False
        while not completed:
            await asyncio.sleep(2)
            status = await task.status()
            print(f"   Status: {status.status} - {status.statusMessage or 'Processing...'}")
            
            if status.status in ["completed", "failed", "cancelled"]:
                completed = True
        
        # Get result
        result = await task.result()
        print(f"\n✨ Batch processing complete!")
        print(f"   Result: {result.content[0].text}")


async def demo_wait_with_timeout():
    """Demo 6: Waiting for task with timeout"""
    print("\n" + "=" * 60)
    print("DEMO 6: Task Waiting with Timeout")
    print("=" * 60)
    
    async with Client("src/server.py") as client:
        print("\n🚀 Starting slow computation...")
        
        task = await client.call_tool(
            "slow_computation",
            {"duration": 8},
            task=True
        )
        
        print(f"✅ Task {task.task_id} started")
        print("⏰ Waiting up to 3 seconds for completion...")
        
        try:
            status = await task.wait(timeout=3.0)
            print(f"✅ Task completed within timeout: {status.status}")
        except asyncio.TimeoutError:
            print("⚠️  Task didn't complete within 3 seconds")
            print("⏳ Continuing to wait...")
            
            # Wait for actual completion
            result = await task.result()
            print(f"✨ Final result: {result.content[0].text}")


async def demo_async_status_callback():
    """Demo 7: Async status callback"""
    print("\n" + "=" * 60)
    print("DEMO 7: Async Status Callbacks")
    print("=" * 60)
    
    async with Client("src/server.py") as client:
        print("\n🚀 Starting fibonacci with async callback...")
        
        # Define async status callback
        async def on_status_async(status):
            # Simulate async logging or notification
            await asyncio.sleep(0.1)
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] 🔔 Async notification: {status.status}")
        
        task = await client.call_tool(
            "fibonacci_sequence",
            {"n": 8, "delay": 0.4},
            task=True
        )
        
        # Subscribe with async callback
        task.on_status_change(on_status_async)
        
        print(f"✅ Task {task.task_id} started with async callback")
        
        result = await task.result()
        print(f"\n✨ Result received!")


async def demo_graceful_degradation():
    """Demo 8: Graceful degradation when server doesn't support tasks"""
    print("\n" + "=" * 60)
    print("DEMO 8: Graceful Degradation")
    print("=" * 60)
    
    async with Client("src/server.py") as client:
        print("\n💡 You can always pass task=True, even if server doesn't support it")
        print("🔄 The server will execute immediately if tasks aren't supported\n")
        
        task = await client.call_tool(
            "process_text",
            {"text": "Testing graceful degradation", "operation": "count"},
            task=True
        )
        
        if task.returned_immediately:
            print("⚡ Server executed immediately (no background support)")
        else:
            print("⏳ Running as background task")
        
        result = await task.result()
        print(f"✨ Result: {result.content[0].text}")
        print("\n💡 The Task API works consistently either way!")


async def main():
    """Run all demos"""
    print("\n" + "=" * 60)
    print("🎯 MCP TASKS DEMO - FastMCP 2.x Client")
    print("=" * 60)
    print("\nThis demo showcases various MCP task capabilities:")
    print("  • Background task execution")
    print("  • Status monitoring and callbacks")
    print("  • Concurrent task execution")
    print("  • Task cancellation")
    print("  • Required vs optional task support")
    print("  • Timeouts and waiting strategies")
    print("  • Graceful degradation")
    
    demos = [
        ("Basic Task Execution", demo_basic_task_execution),
        ("Status Monitoring", demo_status_monitoring),
        ("Concurrent Tasks", demo_concurrent_tasks),
        ("Task Cancellation", demo_task_cancellation),
        ("Required Task", demo_required_task),
        ("Wait with Timeout", demo_wait_with_timeout),
        ("Async Callbacks", demo_async_status_callback),
        ("Graceful Degradation", demo_graceful_degradation),
    ]
    
    print("\n" + "=" * 60)
    print("Select a demo to run:")
    for i, (name, _) in enumerate(demos, 1):
        print(f"  {i}. {name}")
    print("  0. Run all demos")
    print("=" * 60)
    
    try:
        choice = input("\nEnter your choice (0-8): ").strip()
        
        if choice == "0":
            print("\n🎬 Running all demos...\n")
            for name, demo_func in demos:
                try:
                    await demo_func()
                    await asyncio.sleep(1)  # Brief pause between demos
                except Exception as e:
                    print(f"\n❌ Error in {name}: {e}\n")
        elif choice.isdigit() and 1 <= int(choice) <= len(demos):
            idx = int(choice) - 1
            name, demo_func = demos[idx]
            print(f"\n🎬 Running: {name}\n")
            await demo_func()
        else:
            print("❌ Invalid choice")
            return
        
        print("\n" + "=" * 60)
        print("✅ Demo completed!")
        print("=" * 60 + "\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user\n")
    except Exception as e:
        print(f"\n\n❌ Error: {e}\n")


if __name__ == "__main__":
    asyncio.run(main())
