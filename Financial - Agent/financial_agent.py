"""Run the multi-agent financial assistant from the command line.

Usage:
    python financial_agent.py "Analyze NVDA and summarize the latest news"
    python financial_agent.py            # interactive mode
"""
import sys

from agents import multi_agent


def main() -> None:
    if len(sys.argv) > 1:
        multi_agent.print_response(" ".join(sys.argv[1:]), stream=True)
        return

    print("Financial Assistant - type 'exit' to quit.")
    while True:
        try:
            query = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if query.lower() in {"exit", "quit"}:
            break
        if query:
            multi_agent.print_response(query, stream=True)


if __name__ == "__main__":
    main()
