"""Investment agent with tool calling support."""

import json
from typing import Any

from fagent.core.llm.base import LLMProvider
from fagent.core.llm.openai import OpenAIProvider
from fagent.core.tools.registry import ToolRegistry


SYSTEM_PROMPT = """You are an intelligent investment assistant. You help users with:
- Stock analysis and research
- Portfolio management
- Market trends and news
- Trading recommendations

Use the available tools to fetch real market data when answering questions.
Always provide clear, actionable insights based on the data.
When analyzing stocks, consider fundamentals, technicals, and recent news.
Be concise but thorough in your analysis."""


class InvestmentAgent:
    """Investment agent that uses LLM with tool calling."""

    def __init__(
        self,
        llm: LLMProvider | None = None,
        system_prompt: str = SYSTEM_PROMPT,
    ) -> None:
        self.llm = llm or OpenAIProvider()
        self.system_prompt = system_prompt
        self.tools = ToolRegistry()
        self.messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.system_prompt}
        ]

    def register_tool(self, tool: Any) -> None:
        """Register a tool for the agent to use."""
        self.tools.register(tool)

    def chat(self, user_message: str) -> str:
        """Process a user message and return a response."""
        self.messages.append({"role": "user", "content": user_message})

        while True:
            tools = self.tools.get_openai_tools() if self.tools.list_tools() else None
            response = self.llm.chat(self.messages, tools=tools)

            if response["tool_calls"]:
                # Add assistant message with tool calls
                self.messages.append({
                    "role": "assistant",
                    "content": response["content"],
                    "tool_calls": [
                        {
                            "id": tc["id"],
                            "type": "function",
                            "function": {
                                "name": tc["name"],
                                "arguments": tc["arguments"],
                            },
                        }
                        for tc in response["tool_calls"]
                    ],
                })

                # Execute each tool and add results
                for tool_call in response["tool_calls"]:
                    args = json.loads(tool_call["arguments"])
                    result = self.tools.execute(tool_call["name"], args)
                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": result,
                    })
            else:
                # No tool calls, we have a final response
                content = response["content"] or ""
                self.messages.append({"role": "assistant", "content": content})
                return content

    def reset(self) -> None:
        """Clear conversation history."""
        self.messages = [{"role": "system", "content": self.system_prompt}]

    def get_history(self) -> list[dict[str, Any]]:
        """Get conversation history (excluding system prompt)."""
        return [m for m in self.messages if m["role"] != "system"]
