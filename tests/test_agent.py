"""Tests for the Agent class."""

import pytest

from fagent.agent import Agent


class TestAgent:
    """Tests for the base Agent class."""

    def test_init_default_name(self) -> None:
        agent = Agent()
        assert agent.name == "agent"
        assert agent.messages == []

    def test_init_custom_name(self) -> None:
        agent = Agent(name="test-agent")
        assert agent.name == "test-agent"

    def test_reset_clears_messages(self) -> None:
        agent = Agent()
        agent.messages = [{"role": "user", "content": "test"}]
        agent.reset()
        assert agent.messages == []

    def test_run_raises_not_implemented(self) -> None:
        agent = Agent()
        with pytest.raises(NotImplementedError):
            agent.run("test prompt")
