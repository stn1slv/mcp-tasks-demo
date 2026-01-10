#!/usr/bin/env python3
"""
Interactive MCP Tasks Demo

Shows how to:
1. Check task status while it's running
2. Cancel a running task
"""

import asyncio
from fastmcp import Client


async def interactive_demo():
    """Interactive demo showing status checking and cancellation"""
    print("\n" + "=" * 70)
    print("INTERACTIVE DEMO: Status Checking & Cancellation")
    print("=" * 70)
    
    async with Client("http://127.0.0.1:8000/mcp") as client:
        # Start a 15-second task
        print("\n🚀 Starting a 15-second background task...")
        task = await client.call_tool(
            "background_work",
            {"duration": 15, "should_fail": False},
            task=True
        )
        
        print(f"✅ Task started with ID: {task.task_id}")
        print("\n" + "-" * 70)
        print("Monitoring task status every 2 seconds...")
        print("Will cancel after 8 seconds")
        print("-" * 70)
        
        start_time = asyncio.get_event_loop().time()
        
        # Monitor status and cancel after 8 seconds
        while True:
            elapsed = asyncio.get_event_loop().time() - start_time
            
            # Get current status
            status = await task.get_status()
            print(f"\n[{elapsed:.1f}s] 📊 Task state: {status.state}")
            
            # Cancel after 8 seconds
            if elapsed >= 8 and status.state == "working":
                print(f"[{elapsed:.1f}s] 🛑 Cancelling task...")
                await task.cancel()
                print(f"[{elapsed:.1f}s] ✅ Cancellation requested")
                
                # Check status one more time
                await asyncio.sleep(1)
                final_status = await task.get_status()
                print(f"[{elapsed + 1:.1f}s] 📊 Final state: {final_status.state}")
                break
            
            # Check if task finished on its own
            if status.state in ["completed", "failed", "cancelled"]:
                print(f"[{elapsed:.1f}s] ✅ Task finished with state: {status.state}")
                break
            
            await asyncio.sleep(2)
        
        print("\n" + "=" * 70)
        print("Demo complete!")
        print("=" * 70)


async def main():
    print("\n" + "=" * 70)
    print("MCP TASKS: Status & Cancellation Demo")
    print("=" * 70)
    print("\nThis demo will:")
    print("  1. Start a 15-second background task")
    print("  2. Check its status every 2 seconds")
    print("  3. Cancel it after 8 seconds")
    print("\nMake sure the server is running: uv run src/server.py")
    print("=" * 70)
    
    await asyncio.sleep(2)
    
    try:
        await interactive_demo()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure the server is running:")
        print("  uv run src/server.py")


if __name__ == "__main__":
    asyncio.run(main())
