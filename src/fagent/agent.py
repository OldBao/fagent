"""Core agent implementation."""

from typing import Any


class Agent:
    """Base agent class for AI interactions."""

    def __init__(self, name: str = "agent") -> None:
        self.name = name
        self.messages: list[dict[str, Any]] = []

    def run(self, prompt: str) -> str:
        """Execute the agent with the given prompt."""
        self.messages.append({"role": "user", "content": prompt})
        response = self._generate_response(prompt)
        self.messages.append({"role": "assistant", "content": response})
        return response

    def _generate_response(self, prompt: str) -> str:
        """Generate a response to the prompt. Override in subclasses."""
        raise NotImplementedError("Subclasses must implement _generate_response")

    def reset(self) -> None:
        """Clear the conversation history."""
        self.messages = []
