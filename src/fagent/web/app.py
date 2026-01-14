"""Streamlit web interface for the investment agent."""

import uuid

import streamlit as st

from fagent.core.agent import InvestmentAgent
from fagent.core.llm.openai import OpenAIProvider
from fagent.core.llm.gemini import GeminiProvider
from fagent.core.memory.sqlite import SQLiteMemory
from fagent.tools.stock_analysis import (
    GetStockPriceTool,
    GetStockInfoTool,
    GetPriceHistoryTool,
    GetFinancialsTool,
)


PROVIDERS = {
    "Gemini (Recommended)": ("gemini", "gemini-2.0-flash"),
    "Gemini Pro": ("gemini", "gemini-1.5-pro"),
    "OpenAI GPT-4o-mini": ("openai", "gpt-4o-mini"),
    "OpenAI GPT-4o": ("openai", "gpt-4o"),
}


def init_agent(provider: str = "gemini", model: str = "gemini-2.0-flash") -> InvestmentAgent:
    """Initialize the investment agent with tools."""
    if provider == "gemini":
        llm = GeminiProvider(model=model)
    else:
        llm = OpenAIProvider(model=model)

    agent = InvestmentAgent(llm=llm)
    agent.register_tool(GetStockPriceTool())
    agent.register_tool(GetStockInfoTool())
    agent.register_tool(GetPriceHistoryTool())
    agent.register_tool(GetFinancialsTool())
    return agent


def main() -> None:
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Investment Agent",
        page_icon="📈",
        layout="wide",
    )

    st.title("📈 Investment Agent")
    st.caption("AI-powered stock analysis and investment assistant")

    # Initialize session state
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "memory" not in st.session_state:
        st.session_state.memory = SQLiteMemory()
    if "current_provider" not in st.session_state:
        st.session_state.current_provider = "Gemini (Recommended)"

    # Sidebar
    with st.sidebar:
        st.header("Settings")

        # Provider selection
        selected_provider = st.selectbox(
            "LLM Provider",
            options=list(PROVIDERS.keys()),
            index=list(PROVIDERS.keys()).index(st.session_state.current_provider),
        )

        # Check if provider changed
        provider_changed = selected_provider != st.session_state.current_provider

        if st.button("New Chat", type="primary") or provider_changed:
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.current_provider = selected_provider
            provider, model = PROVIDERS[selected_provider]
            try:
                st.session_state.agent = init_agent(provider, model)
                st.session_state.messages = []
                if provider_changed:
                    st.toast(f"Switched to {selected_provider}")
            except Exception as e:
                st.error(f"Failed to initialize {selected_provider}: {e}")
            st.rerun()

        # Initialize agent if not exists
        if "agent" not in st.session_state:
            provider, model = PROVIDERS[st.session_state.current_provider]
            st.session_state.agent = init_agent(provider, model)

        st.caption(f"Using: {st.session_state.agent.llm.get_model_name()}")

        st.divider()

        st.subheader("Quick Actions")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("AAPL"):
                st.session_state.quick_action = "What is the current price of AAPL?"
        with col2:
            if st.button("GOOGL"):
                st.session_state.quick_action = "What is the current price of GOOGL?"

        col3, col4 = st.columns(2)
        with col3:
            if st.button("MSFT"):
                st.session_state.quick_action = "What is the current price of MSFT?"
        with col4:
            if st.button("NVDA"):
                st.session_state.quick_action = "What is the current price of NVDA?"

        st.divider()

        st.subheader("Example Prompts")
        st.markdown("""
        - "Analyze AAPL stock"
        - "Compare GOOGL and MSFT"
        - "Show me NVDA price history"
        - "What are Tesla's financials?"
        """)

        st.divider()
        st.caption("Set GOOGLE_API_KEY or OPENAI_API_KEY env var")

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Handle quick actions
    quick_action = st.session_state.pop("quick_action", None)

    # Chat input
    prompt = quick_action or st.chat_input("Ask about stocks, portfolios, or markets...")

    if prompt:
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing..."):
                try:
                    response = st.session_state.agent.chat(prompt)
                    st.markdown(response)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": response}
                    )

                    # Save to memory
                    st.session_state.memory.save_message(
                        st.session_state.session_id,
                        {"role": "user", "content": prompt},
                    )
                    st.session_state.memory.save_message(
                        st.session_state.session_id,
                        {"role": "assistant", "content": response},
                    )
                except Exception as e:
                    error_msg = f"Error: {e}"
                    st.error(error_msg)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": error_msg}
                    )


if __name__ == "__main__":
    main()
