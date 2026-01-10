#!/usr/bin/env python3
"""
MCP Tasks Demo Client

Demonstrates all MCP task lifecycle states with a single tool:
- working: Task executing in background
- completed: Task finished successfully  
- failed: Task encountered an error
- cancelled: Task was cancelled

Server: Stdio (subprocess)
"""

import asyncio
import os
from datetime import datetime

from fastmcp import Client

# Path to the server script
SERVER_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "server.py"))


async def demo_completed():
    """Demo: Task completes successfully"""
    print("\n" + "=" * 60)
    print("DEMO 1: COMPLETED State")
    print("=" * 60)
    
    async with Client(SERVER_PATH) as client:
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
        print(f"\n✅ {result}")


async def demo_failed():
    """Demo: Task fails during execution"""
    print("\n" + "=" * 60)
    print("DEMO 2: FAILED State")
    print("=" * 60)
    
    async with Client(SERVER_PATH) as client:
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
            print(f"\n✅ {result}")
        except Exception as e:
            print(f"\n❌ Task failed: {e}")


async def demo_cancelled():
    """Demo: Task gets cancelled mid-execution"""
    print("\n" + "=" * 60)
    print("DEMO 3: CANCELLED State")
    print("=" * 60)
    
    async with Client(SERVER_PATH) as client:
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
    """Demo: Monitor task status transitions from working to completed"""
    print("\n" + "=" * 60)
    print("DEMO 4: WORKING State (with status monitoring)")
    print("=" * 60)
    
    async with Client(SERVER_PATH) as client:
        print("\n🚀 Starting 7-second task with progress monitoring...")
        task = await client.call_tool(
            "background_work",
            {"duration": 7, "should_fail": False},
            task=True
        )
        
        print(f"✅ Task ID: {task.task_id}")
        print("\n📊 Monitoring status transitions (polling every 2.5s):")
        print("-" * 60)
        
        check_count = 0
        # Poll for status every 2.5 seconds to get exactly 3 WORKING checks
        while True:
            status = await task.status()
            check_count += 1
            
            print(f"  Check #{check_count}: {status.status.upper()}")
            
            if status.status in ["completed", "failed", "cancelled"]:
                print("-" * 60)
                print(f"✅ Final state reached after {check_count} status checks")
                break
                
            await asyncio.sleep(2.5)
        
        # Get final result
        if status.status == "completed":
            result = await task.result()
            print(f"\n✅ {result}")
        elif status.status == "failed":
            print(f"\n❌ Task failed")


async def demo_working_with_failure():
    """Demo: Monitor task status transitions from working to failed"""
    print("\n" + "=" * 60)
    print("DEMO 5: WORKING → FAILED State Transition")
    print("=" * 60)
    
    async with Client(SERVER_PATH) as client:
        print("\n🚀 Starting 6.5-second task that will fail at 50%...")
        task = await client.call_tool(
            "background_work",
            {"duration": 7, "should_fail": True},
            task=True
        )
        
        print(f"✅ Task ID: {task.task_id}")
        print("\n📊 Monitoring status transitions (polling every 1.5s):")
        print("-" * 60)
        
        check_count = 0
        # Poll for status every 1.5 seconds to get exactly 3 WORKING checks
        while True:
            status = await task.status()
            check_count += 1
            
            print(f"  Check #{check_count}: {status.status.upper()}")
            
            if status.status in ["completed", "failed", "cancelled"]:
                print("-" * 60)
                print(f"✅ Final state reached after {check_count} status checks")
                break
                
            await asyncio.sleep(1.5)
        
        # Try to get result
        if status.status == "failed":
            try:
                result = await task.result()
                print(f"\n{result}")
            except Exception as e:
                print(f"\n❌ Task failed as expected: {e}")


async def main():
    """Run all demos"""
    print("\n" + "=" * 60)
    print("MCP TASKS DEMO - All Lifecycle States")
    print("=" * 60)
    print("\nThis demo shows all possible task states:")
    print("1. COMPLETED - Task finishes successfully")
    print("2. FAILED - Task encounters an error")
    print("3. CANCELLED - Task is cancelled by client")
    print("4. WORKING → COMPLETED - Status transitions")
    print("5. WORKING → FAILED - Status transitions with failure")
    print("\nRunning in STDIO mode (subprocess)")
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
        await asyncio.sleep(2)
        
        await demo_working_with_failure()
        
        print("\n" + "=" * 60)
        print("✅ All demos completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
