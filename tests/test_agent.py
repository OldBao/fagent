"""Tests for the InvestmentAgent class."""

from unittest.mock import Mock, patch

import pytest

from fagent.core.agent import InvestmentAgent
from fagent.core.llm.base import LLMProvider
from fagent.core.tools.base import Tool


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing."""

    def __init__(self, responses: list[dict] | None = None) -> None:
        self.responses = responses or [{"content": "Mock response", "tool_calls": None}]
        self.call_count = 0

    def chat(self, messages, tools=None):
        response = self.responses[min(self.call_count, len(self.responses) - 1)]
        self.call_count += 1
        return response

    def get_model_name(self) -> str:
        return "mock-model"


class MockTool(Tool):
    """Mock tool for testing."""

    @property
    def name(self) -> str:
        return "mock_tool"

    @property
    def description(self) -> str:
        return "A mock tool for testing"

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "input": {"type": "string", "description": "Test input"},
            },
            "required": ["input"],
        }

    def execute(self, input: str) -> str:
        return f"Mock result for: {input}"


class TestInvestmentAgent:
    """Tests for the InvestmentAgent class."""

    def test_init_with_default_llm(self) -> None:
        with patch("fagent.core.agent.OpenAIProvider"):
            agent = InvestmentAgent()
            assert agent.messages[0]["role"] == "system"

    def test_init_with_custom_llm(self) -> None:
        mock_llm = MockLLMProvider()
        agent = InvestmentAgent(llm=mock_llm)
        assert agent.llm == mock_llm

    def test_register_tool(self) -> None:
        mock_llm = MockLLMProvider()
        agent = InvestmentAgent(llm=mock_llm)
        tool = MockTool()
        agent.register_tool(tool)
        assert "mock_tool" in agent.tools.list_tools()

    def test_chat_simple_response(self) -> None:
        mock_llm = MockLLMProvider([
            {"content": "Hello! How can I help?", "tool_calls": None}
        ])
        agent = InvestmentAgent(llm=mock_llm)
        response = agent.chat("Hello")
        assert response == "Hello! How can I help?"

    def test_chat_with_tool_call(self) -> None:
        mock_llm = MockLLMProvider([
            {
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_123",
                        "name": "mock_tool",
                        "arguments": '{"input": "test"}',
                    }
                ],
            },
            {"content": "Based on the result: Mock result for: test", "tool_calls": None},
        ])
        agent = InvestmentAgent(llm=mock_llm)
        agent.register_tool(MockTool())
        response = agent.chat("Use the tool")
        assert "Mock result for: test" in response

    def test_reset_clears_history(self) -> None:
        mock_llm = MockLLMProvider()
        agent = InvestmentAgent(llm=mock_llm)
        agent.chat("Hello")
        assert len(agent.messages) > 1
        agent.reset()
        assert len(agent.messages) == 1
        assert agent.messages[0]["role"] == "system"

    def test_get_history_excludes_system(self) -> None:
        mock_llm = MockLLMProvider()
        agent = InvestmentAgent(llm=mock_llm)
        agent.chat("Hello")
        history = agent.get_history()
        assert all(m["role"] != "system" for m in history)


class TestToolRegistry:
    """Tests for the ToolRegistry class."""

    def test_register_and_get(self) -> None:
        from fagent.core.tools.registry import ToolRegistry

        registry = ToolRegistry()
        tool = MockTool()
        registry.register(tool)
        assert registry.get("mock_tool") == tool

    def test_execute_tool(self) -> None:
        from fagent.core.tools.registry import ToolRegistry

        registry = ToolRegistry()
        registry.register(MockTool())
        result = registry.execute("mock_tool", {"input": "test"})
        assert result == "Mock result for: test"

    def test_execute_missing_tool(self) -> None:
        from fagent.core.tools.registry import ToolRegistry

        registry = ToolRegistry()
        result = registry.execute("nonexistent", {})
        assert "not found" in result


class TestSQLiteMemory:
    """Tests for the SQLiteMemory class."""

    def test_save_and_load(self, tmp_path) -> None:
        from fagent.core.memory.sqlite import SQLiteMemory

        db_path = tmp_path / "test.db"
        memory = SQLiteMemory(db_path)

        memory.save_message("session1", {"role": "user", "content": "Hello"})
        memory.save_message("session1", {"role": "assistant", "content": "Hi there"})

        messages = memory.load_session("session1")
        assert len(messages) == 2
        assert messages[0]["content"] == "Hello"
        assert messages[1]["content"] == "Hi there"

    def test_list_sessions(self, tmp_path) -> None:
        from fagent.core.memory.sqlite import SQLiteMemory

        db_path = tmp_path / "test.db"
        memory = SQLiteMemory(db_path)

        memory.save_message("session1", {"role": "user", "content": "Hello"})
        memory.save_message("session2", {"role": "user", "content": "Hi"})

        sessions = memory.list_sessions()
        assert len(sessions) == 2

    def test_delete_session(self, tmp_path) -> None:
        from fagent.core.memory.sqlite import SQLiteMemory

        db_path = tmp_path / "test.db"
        memory = SQLiteMemory(db_path)

        memory.save_message("session1", {"role": "user", "content": "Hello"})
        memory.delete_session("session1")

        messages = memory.load_session("session1")
        assert len(messages) == 0
