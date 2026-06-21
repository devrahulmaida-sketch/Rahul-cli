#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════╗
║                    RAHUL-CLI v2.0                         ║
║          Elite Bug Bounty Intelligence Agent              ║
║   GitHub: https://github.com/devrahulmaida-sketch/Rahul-cli ║
╚═══════════════════════════════════════════════════════════╝
Entry point — just type 'rahul' or 'Rahul' in terminal
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.cli import RahulCLI

def main():
    """Main entry point"""
    cli = RahulCLI()
    cli.start()

if __name__ == "__main__":
    main()