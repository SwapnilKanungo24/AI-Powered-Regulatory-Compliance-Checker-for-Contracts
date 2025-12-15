# streamlitApp/pages/6_AI_Chatbot.py

import os
import sys
import streamlit as st

#sys.path.append(os.path.abspath(".."))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

from backend.llm_client import ask_llm
from backend.update_engine import CONTRACTS_DIR, read_pdf

st.set_page_config(page_title="AI Compliance Chatbot", page_icon="🤖")

st.title("🤖 AI Compliance Chatbot")

pdfs = [f for f in os.listdir(CONTRACTS_DIR) if f.lower().endswith(".pdf")]

contract_context = ""
selected_contract = st.selectbox("Optional: select a contract for context", ["(None)"] + pdfs)

if selected_contract != "(None)":
    path = os.path.join(CONTRACTS_DIR, selected_contract)
    try:
        contract_context = read_pdf(path)
        with st.expander("Show contract context used by AI"):
            st.text_area("Contract text", contract_context, height=200)
    except Exception as e:
        st.error(f"Failed to read contract: {e}")
        contract_context = ""

st.markdown("Ask any question about compliance, clauses, or risks:")

if "chat_history" in st.session_state:
    for role, msg in st.session_state.chat_history:
        st.chat_message(role).markdown(msg)
else:
    st.session_state.chat_history = []

user_input = st.chat_input("Type your question here...")

if user_input:
    st.chat_message("user").markdown(user_input)
    st.session_state.chat_history.append(("user", user_input))

    # Build prompt with optional context
    if contract_context:
        prompt = f"""You are a compliance assistant. Use the contract below to answer.

CONTRACT:
{contract_context[:4000]}

QUESTION: {user_input}
"""
    else:
        prompt = f"You are a compliance assistant. Answer the question clearly.\n\nQuestion: {user_input}"

    try:
        answer = ask_llm(prompt)
    except Exception as e:
        answer = f"Error while contacting LLM API: {e}"

    st.chat_message("assistant").markdown(answer)
    st.session_state.chat_history.append(("assistant", answer))
