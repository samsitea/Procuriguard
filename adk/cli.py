"""
ADK CLI - Command-line interface for ProcuriGuard ADK
"""

import argparse
import sys
from pathlib import Path


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="ProcuriGuard ADK - Application Development Kit",
        prog="adk"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # 'run' command
    run_parser = subparsers.add_parser("run", help="Run the ProcuriGuard application")
    run_parser.add_argument(
        "--port",
        type=int,
        default=8080,
        help="Port to run the application on (default: 8080)"
    )
    run_parser.add_argument(
        "--host",
        type=str,
        default="localhost",
        help="Host to bind to (default: localhost)"
    )
    # 'run-interactive' command — interactive sequential agents flow
    subparsers.add_parser("run-interactive", help="Run interactive sequential agents (CLI)")
    
    args = parser.parse_args()
    
    if args.command == "run":
        from adk.runner import run
        run(port=args.port, host=args.host)
    elif args.command == "run-interactive":
        from adk import interactive
        interactive.main()
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()

