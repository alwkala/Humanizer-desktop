#!/usr/bin/env python3
"""
cli.py
Root entrypoint for Humanizer CLI.
Delegates to engine.cli.main().
"""

import sys
import os

# Ensure repository root is on sys.path
repo_root = os.path.dirname(os.path.abspath(__file__))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from engine.cli import main

if __name__ == "__main__":
    sys.exit(main())
