"""Command-line interface for fagent."""

import argparse
import sys


def main() -> int:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="fagent",
        description="An AI agent CLI",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0",
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        help="The prompt to send to the agent",
    )

    args = parser.parse_args()

    if args.prompt:
        print(f"Received prompt: {args.prompt}")
        # TODO: Implement agent execution
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
