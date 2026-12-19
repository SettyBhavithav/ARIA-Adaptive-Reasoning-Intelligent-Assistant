"""
====================================================================
🤖 ARIA V2: ADAPTIVE REASONING INTELLIGENT ASSISTANT
====================================================================
Primary Entry Point & CLI Launcher
Run with:  python aria.py        (health report: python aria.py health)
"""
import sys
import os

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Add workspace directory to python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.main import run_aria
from core.health_check import health_checker

def main():
    if len(sys.argv) > 1 and sys.argv[1].lower() in ["health", "--health", "-h"]:
        health_checker.print_report()
    else:
        run_aria()


if __name__ == "__main__":
    main()
