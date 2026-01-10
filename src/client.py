#!/usr/bin/env python3
"""
MCP Tasks Demo Client

Demonstrates all MCP task lifecycle states with a single tool:
- working: Task executing in background
- completed: Task finished successfully  
- failed: Task encountered an error
- cancelled: Task was cancelled

Server: HTTP (http://127.0.0.1:8000)
"""

import asyncio
from datetime import datetime

from fastmcp import Client


async def demo_completed():
    """Demo: Task completes successfully"""
    print("\n" + "=" * 60)
    print("DEMO 1: COMPLETED State")
    print("=" * 60)
    
    async with Client("http://127.0.0.1:8000/mcp") as client:
        print("\n🚀 Starting 5-second background task...")
        task = await client.call_tool(
            "background_work",
            {"duration": 5, "should_fail": False},
            task=True
        )
        
        print(f"✅ Task ID: {task.task_id}")
        print("⏳ Task is running in background...")
        
        # Wait for completion
        result = await task.result()
        print(f"\n{result.content[0].text}")


async def demo_failed():
    """Demo: Task fails during execution"""
    print("\n" + "=" * 60)
    print("DEMO 2: FAILED State")
    print("=" * 60)
    
    async with Client("http://127.0.0.1:8000/mcp") as client:
        print("\n🚀 Starting task that will fail...")
        task = await client.call_tool(
            "background_work",
            {"duration": 10, "should_fail": True},
            task=True
        )
        
        print(f"✅ Task ID: {task.task_id}")
        print("⏳ Task will fail after 50% completion...")
        
        try:
            result = await task.result()
            print(f"\n{result.content[0].text}")
        except Exception as e:
            print(f"\n❌ Task failed: {e}")


async def demo_cancelled():
    """Demo: Task gets cancelled mid-execution"""
    print("\n" + "=" * 60)
    print("DEMO 3: CANCELLED State")
    print("=" * 60)
    
    async with Client("http://127.0.0.1:8000/mcp") as client:
        print("\n🚀 Starting 20-second task...")
        task = await client.call_tool(
            "background_work",
            {"duration": 20, "should_fail": False},
            task=True
        )
        
        print(f"✅ Task ID: {task.task_id}")
        print("⏳ Waiting 5 seconds before cancelling...")
        
        await asyncio.sleep(5)
        
        print("🛑 Cancelling task...")
        await task.cancel()
        
        print("✅ Task cancelled successfully")


async def demo_working():
    """Demo: Monitor task while in working state"""
    print("\n" + "=" * 60)
    print("DEMO 4: WORKING State (with status monitoring)")
    print("=" * 60)
    
    async with Client("http://127.0.0.1:8000/mcp") as client:
        print("\n🚀 Starting 10-second task with progress monitoring...")
        task = await client.call_tool(
            "background_work",
            {"duration": 10, "should_fail": False},
            task=True
        )
        
        print(f"✅ Task ID: {task.task_id}")
        
        # Poll for status every 2 seconds
        while True:
            status = await task.get_status()
            print(f"📊 Status: {status.state}")
            
            if status.state in ["completed", "failed", "cancelled"]:
                break
                
            await asyncio.sleep(2)
        
        # Get final result
        if status.state == "completed":
            result = await task.result()
            print(f"\n{result.content[0].text}")


async def main():
    """Run all demos"""
    print("\n" + "=" * 60)
    print("MCP TASKS DEMO - All Lifecycle States")
    print("=" * 60)
    print("\nThis demo shows all possible task states:")
    print("1. COMPLETED - Task finishes successfully")
    print("2. FAILED - Task encounters an error")
    print("3. CANCELLED - Task is cancelled by client")
    print("4. WORKING - Task executing in background")
    print("\nMake sure the server is running on http://127.0.0.1:8000/mcp")
    print("=" * 60)
    
    await asyncio.sleep(2)
    
    try:
        await demo_completed()
        await asyncio.sleep(2)
        
        await demo_failed()
        await asyncio.sleep(2)
        
        await demo_cancelled()
        await asyncio.sleep(2)
        
        await demo_working()
        
        print("\n" + "=" * 60)
        print("✅ All demos completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure the server is running:")
        print("  uv run src/server.py")


if __name__ == "__main__":
    asyncio.run(main())
