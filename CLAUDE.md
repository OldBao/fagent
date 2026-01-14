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
pytest tests/test_agent.py::TestAgent::test_init_default_name

# Lint code
ruff check src tests

# Format code
ruff format src tests

# Type check
mypy src

# Run the CLI
fagent "your prompt here"
```

## Architecture

This is an AI agent project using a src-layout Python package structure.

**Source Layout:**
- `src/fagent/` - Main package code
- `tests/` - Test files (mirror the src structure)

**Core Components:**
- `agent.py` - Base `Agent` class that manages conversation state and defines the agent interface. Subclass this and implement `_generate_response()` to create concrete agents.
- `cli.py` - Command-line interface entry point (`fagent` command)

**Key Patterns:**
- Agents maintain a `messages` list for conversation history
- The `run()` method handles the request/response cycle
- Use `reset()` to clear conversation state between sessions
