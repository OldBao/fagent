"""Google Gemini LLM provider implementation."""

import json
import os
from typing import Any

import google.generativeai as genai
from google.generativeai.types import FunctionDeclaration, Tool

from fagent.core.llm.base import LLMProvider


class GeminiProvider(LLMProvider):
    """Google Gemini provider with tool calling support."""

    def __init__(
        self,
        model: str = "gemini-2.0-flash",
        api_key: str | None = None,
    ) -> None:
        self.model_name = model
        api_key = api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def _convert_tools_to_gemini(
        self, tools: list[dict[str, Any]]
    ) -> list[Tool] | None:
        """Convert OpenAI-style tools to Gemini format."""
        if not tools:
            return None

        function_declarations = []
        for tool in tools:
            if tool.get("type") == "function":
                func = tool["function"]
                # Convert OpenAI parameters to Gemini format
                parameters = func.get("parameters", {})

                fd = FunctionDeclaration(
                    name=func["name"],
                    description=func.get("description", ""),
                    parameters=parameters,
                )
                function_declarations.append(fd)

        return [Tool(function_declarations=function_declarations)]

    def _convert_messages_to_gemini(
        self, messages: list[dict[str, Any]]
    ) -> tuple[str | None, list[dict[str, Any]]]:
        """Convert OpenAI-style messages to Gemini format.

        Returns:
            Tuple of (system_instruction, history)
        """
        system_instruction = None
        history = []

        for msg in messages:
            role = msg["role"]
            content = msg.get("content")

            if role == "system":
                system_instruction = content
            elif role == "user":
                history.append({"role": "user", "parts": [content]})
            elif role == "assistant":
                if msg.get("tool_calls"):
                    # Assistant made tool calls
                    parts = []
                    for tc in msg["tool_calls"]:
                        parts.append({
                            "function_call": {
                                "name": tc["function"]["name"],
                                "args": json.loads(tc["function"]["arguments"]),
                            }
                        })
                    history.append({"role": "model", "parts": parts})
                elif content:
                    history.append({"role": "model", "parts": [content]})
            elif role == "tool":
                # Tool response
                history.append({
                    "role": "user",
                    "parts": [{
                        "function_response": {
                            "name": msg.get("name", "tool"),
                            "response": {"result": content},
                        }
                    }]
                })

        return system_instruction, history

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Send a chat completion request to Gemini."""
        system_instruction, history = self._convert_messages_to_gemini(messages)
        gemini_tools = self._convert_tools_to_gemini(tools)

        # Create model with system instruction if provided
        if system_instruction:
            model = genai.GenerativeModel(
                self.model_name,
                system_instruction=system_instruction,
            )
        else:
            model = self.model

        # Start chat with history (excluding the last user message)
        chat = model.start_chat(history=history[:-1] if len(history) > 1 else [])

        # Get the last user message
        last_message = history[-1]["parts"][0] if history else ""

        # Send message with tools
        if gemini_tools:
            response = chat.send_message(last_message, tools=gemini_tools)
        else:
            response = chat.send_message(last_message)

        # Parse response
        result: dict[str, Any] = {
            "content": None,
            "tool_calls": None,
        }

        for part in response.parts:
            if hasattr(part, "text") and part.text:
                result["content"] = part.text
            elif hasattr(part, "function_call") and part.function_call:
                fc = part.function_call
                if result["tool_calls"] is None:
                    result["tool_calls"] = []
                result["tool_calls"].append({
                    "id": f"call_{fc.name}",
                    "name": fc.name,
                    "arguments": json.dumps(dict(fc.args)),
                })

        return result

    def get_model_name(self) -> str:
        """Return the model name being used."""
        return self.model_name
