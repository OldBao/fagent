# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build and Development Commands

```bash
# Install dependencies (including dev dependencies)
pip install -e ".[dev]"

# Run all tests
pytest

# Run a single test file
pytest tests/test_agent.py

# Run a specific test
pytest tests/test_agent.py::TestInvestmentAgent::test_chat_simple_response

# Lint code
ruff check src tests

# Format code
ruff format src tests

# Type check
mypy src

# Run the CLI (default: Gemini)
fagent "what is the price of AAPL?"
fagent -p openai "analyze MSFT"   # use OpenAI
fagent -i                          # interactive mode

# Run the Streamlit web UI
streamlit run src/fagent/web/app.py
```

## Environment Variables

```bash
GOOGLE_API_KEY=xxx   # For Gemini (default, recommended - cheapest)
OPENAI_API_KEY=xxx   # For OpenAI
```

## Architecture

Investment agent with LLM tool calling, Yahoo Finance data, and Streamlit UI.

```
src/fagent/
├── core/
│   ├── agent.py       # InvestmentAgent - main agent with tool calling loop
│   ├── llm/           # LLM provider abstraction
│   │   ├── base.py    # LLMProvider interface
│   │   ├── openai.py  # OpenAI implementation
│   │   └── gemini.py  # Google Gemini implementation
│   ├── memory/
│   │   └── sqlite.py  # SQLiteMemory for conversation persistence
│   └── tools/
│       ├── base.py    # Tool interface
│       └── registry.py # ToolRegistry for managing tools
├── data/
│   └── market/
│       └── yahoo.py   # YahooFinanceProvider - stock data fetching
├── tools/
│   └── stock_analysis.py  # Stock tools: price, info, history, financials
├── web/
│   └── app.py         # Streamlit chat UI with provider selection
└── cli.py             # CLI entry point with -p/--provider flag
```

**Key Patterns:**
- `InvestmentAgent` runs a tool-calling loop: sends messages to LLM, executes any tool calls, repeats until final response
- Tools implement the `Tool` interface (name, description, parameters, execute)
- `ToolRegistry` manages tool registration and execution
- `LLMProvider` abstracts LLM interactions (Gemini default, OpenAI supported)
- Gemini is default provider (10x cheaper than OpenAI)
