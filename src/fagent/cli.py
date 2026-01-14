"""Command-line interface for fagent."""

import argparse
import sys

from fagent.core.agent import InvestmentAgent
from fagent.core.llm.base import LLMProvider
from fagent.core.llm.openai import OpenAIProvider
from fagent.core.llm.gemini import GeminiProvider
from fagent.tools.stock_analysis import (
    GetStockPriceTool,
    GetStockInfoTool,
    GetPriceHistoryTool,
    GetFinancialsTool,
)


def get_llm_provider(provider: str, model: str | None = None) -> LLMProvider:
    """Get LLM provider by name."""
    if provider == "gemini":
        return GeminiProvider(model=model or "gemini-2.0-flash")
    elif provider == "openai":
        return OpenAIProvider(model=model or "gpt-4o-mini")
    else:
        raise ValueError(f"Unknown provider: {provider}")


def create_agent(provider: str = "gemini", model: str | None = None) -> InvestmentAgent:
    """Create and configure the investment agent."""
    llm = get_llm_provider(provider, model)
    agent = InvestmentAgent(llm=llm)
    agent.register_tool(GetStockPriceTool())
    agent.register_tool(GetStockInfoTool())
    agent.register_tool(GetPriceHistoryTool())
    agent.register_tool(GetFinancialsTool())
    return agent


def interactive_mode(agent: InvestmentAgent) -> None:
    """Run the agent in interactive mode."""
    print(f"Investment Agent using {agent.llm.get_model_name()}")
    print("Type 'quit' to exit, 'reset' to clear history")
    print("-" * 50)

    while True:
        try:
            prompt = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not prompt:
            continue
        if prompt.lower() == "quit":
            print("Goodbye!")
            break
        if prompt.lower() == "reset":
            agent.reset()
            print("Conversation history cleared.")
            continue

        try:
            response = agent.chat(prompt)
            print(f"\nAgent: {response}")
        except Exception as e:
            print(f"\nError: {e}")


def main() -> int:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="fagent",
        description="AI-powered investment assistant",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0",
    )
    parser.add_argument(
        "-p", "--provider",
        choices=["gemini", "openai"],
        default="gemini",
        help="LLM provider to use (default: gemini)",
    )
    parser.add_argument(
        "-m", "--model",
        help="Model name (default: gemini-2.0-flash or gpt-4o-mini)",
    )
    parser.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="Run in interactive mode",
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        help="The prompt to send to the agent",
    )

    args = parser.parse_args()

    try:
        agent = create_agent(args.provider, args.model)
    except Exception as e:
        print(f"Error initializing agent: {e}", file=sys.stderr)
        return 1

    if args.interactive:
        interactive_mode(agent)
        return 0

    if args.prompt:
        try:
            response = agent.chat(args.prompt)
            print(response)
            return 0
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
