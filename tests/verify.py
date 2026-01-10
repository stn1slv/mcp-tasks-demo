#!/usr/bin/env python3
"""
Quick verification script to check if the demo is ready to run
"""

import sys
import subprocess
from pathlib import Path

def check(name, condition, success_msg, fail_msg):
    """Helper to check conditions"""
    print(f"Checking {name}... ", end="", flush=True)
    if condition:
        print(f"✅ {success_msg}")
        return True
    else:
        print(f"❌ {fail_msg}")
        return False

def main():
    print("\n" + "=" * 60)
    print("MCP Tasks Demo - Verification Check")
    print("=" * 60 + "\n")
    
    checks_passed = 0
    total_checks = 0
    
    # Check Python version
    total_checks += 1
    python_version = sys.version_info
    if check(
        "Python version",
        python_version >= (3, 13),
        f"Python {python_version.major}.{python_version.minor}.{python_version.micro}",
        f"Python 3.13+ required (found {python_version.major}.{python_version.minor})"
    ):
        checks_passed += 1
    
    # Check if key files exist
    project_root = Path(__file__).parent.parent
    files_to_check = [
        "src/server.py",
        "src/client.py",
        "pyproject.toml",
        "README.md",
        "EXAMPLES.md",
    ]
    
    for filename in files_to_check:
        total_checks += 1
        filepath = project_root / filename
        if check(
            f"File {filename}",
            filepath.exists(),
            "Found",
            "Missing"
        ):
            checks_passed += 1
    
    # Check FastMCP installation
    total_checks += 1
    try:
        import fastmcp
        version = fastmcp.__version__
        if check(
            "FastMCP installation",
            True,
            f"Version {version} installed",
            "Not installed"
        ):
            checks_passed += 1
    except ImportError:
        check("FastMCP installation", False, "", "Not installed")
    
    # Check if .venv exists
    total_checks += 1
    venv_path = project_root / ".venv"
    if check(
        "Virtual environment",
        venv_path.exists(),
        "Found at .venv",
        "Not found (run 'uv sync')"
    ):
        checks_passed += 1
    
    # Summary
    print("\n" + "=" * 60)
    print(f"Results: {checks_passed}/{total_checks} checks passed")
    print("=" * 60 + "\n")
    
    if checks_passed == total_checks:
        print("✅ All checks passed! You're ready to run the demo.")
        print("\nRun the demo with:")
        print("  uv run src/client.py")
        print("\nOr use the quick start script:")
        print("  ./quickstart.sh")
        return 0
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print("\nTo install dependencies:")
        print("  uv sync")
        return 1

if __name__ == "__main__":
    sys.exit(main())
