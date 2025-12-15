# streamlitApp/app.py

import os
import sys
import streamlit as st

# allow imports from parent folder (backend package)
#sys.path.append(os.path.abspath(".."))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)


from backend.update_engine import CONTRACTS_DIR, UPDATED_DIR

st.set_page_config(
    page_title="AI Compliance Monitor",
    page_icon="⚖️",
    layout="wide"
)

# ---------- Simple corporate style ----------
st.markdown("""
    <style>
        .metric-card {
            padding: 15px;
            border-radius: 12px;
            background: #f8f9fa;
            border: 1px solid #dee2e6;
            text-align: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        }
        .metric-title {
            font-size: 16px;
            font-weight: 600;
            color: #0d6efd;
        }
        .metric-value {
            font-size: 26px;
            font-weight: 700;
            color: #212529;
        }
    </style>
""", unsafe_allow_html=True)

st.title("⚖️ AI-Powered Regulatory Compliance System")
st.write("Monitor contract compliance, apply automatic amendments, and interact with an AI assistant.")

# ---- metrics ----
def count_pdfs(path):
    if not os.path.exists(path):
        return 0
    return len([f for f in os.listdir(path) if f.lower().endswith(".pdf")])

total_contracts = count_pdfs(CONTRACTS_DIR)
updated_contracts = count_pdfs(UPDATED_DIR)

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Total Contracts</div>
            <div class="metric-value">{total_contracts}</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Updated Contracts</div>
            <div class="metric-value">{updated_contracts}</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("---")
st.subheader("How to use")
st.markdown(
"""
1. Go to **📄 Upload Contract** to upload new PDFs into the system.  
2. Use **🛡 Risk Analysis** to see missing clauses and potential compliance risks.  
3. Use **🛠 Amendment Engine** to automatically update contracts and generate new PDFs.  
4. Use **📜 Regulatory Updates** to see regulations and run bulk updates.  
5. Use **🤖 AI Chatbot** to ask questions about your contracts or compliance rules.
"""
)
