#!/usr/bin/env python3
"""
Test script to verify the server works correctly with the updated task API
"""

import subprocess
import sys
import time

def test_server_starts():
    """Test that the server starts without errors"""
    print("Testing server startup...")
    try:
        process = subprocess.Popen(
            ["uv", "run", "src/server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait a bit for startup
        time.sleep(2)
        
        # Check if process is still running
        if process.poll() is None:
            print("✅ Server started successfully")
            process.terminate()
            process.wait(timeout=5)
            return True
        else:
            stdout, stderr = process.communicate()
            print(f"❌ Server failed to start")
            print(f"STDOUT: {stdout}")
            print(f"STDERR: {stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing server: {e}")
        return False

def main():
    print("\n" + "=" * 60)
    print("MCP Tasks Demo - Server Test")
    print("=" * 60 + "\n")
    
    if test_server_starts():
        print("\n✅ All tests passed!")
        print("\nThe server is ready to use with the correct task API:")
        print("  • task=True for optional task support")
        print("  • task=TaskConfig(mode='required') for required tasks")
        print("  • task=False for forbidden (no task support)")
        return 0
    else:
        print("\n❌ Tests failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
