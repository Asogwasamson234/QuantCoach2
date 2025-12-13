"""Simple smoke test for the CLI.

This script attempts to auto-discover a sample journal and run the CLI
against it. It's intentionally lightweight and avoids test frameworks so it
can be executed with a plain Python interpreter.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from interface import cli


def run_smoke():
    p = cli.find_default_journal()
    if p is None:
        print("No sample journal found for smoke test. Skipping.")
        return 0
    print(f"Found sample journal: {p}")
    # Run the CLI with show-patterns (prints to stdout)
    cli.main([str(p), "--show-patterns"])
    return 0


if __name__ == "__main__":
    raise SystemExit(run_smoke())
