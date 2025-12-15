# streamlitApp/pages/2_Upload_Contract.py

import os
import sys
from pathlib import Path
import streamlit as st

#sys.path.append(os.path.abspath(".."))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

from backend.update_engine import CONTRACTS_DIR, read_pdf

st.set_page_config(page_title="Upload Contract", page_icon="📄")

st.title("📄 Upload Contract")

uploaded = st.file_uploader("Upload PDF contract", type=["pdf"])

if uploaded:
    # ensure contracts dir exists
    Path(CONTRACTS_DIR).mkdir(parents=True, exist_ok=True)

    save_path = Path(CONTRACTS_DIR) / uploaded.name
    with open(save_path, "wb") as f:
        f.write(uploaded.getbuffer())

    st.success(f"✅ Contract uploaded: {uploaded.name}")
    st.code(str(save_path), language="text")

    if st.checkbox("Show text preview"):
        try:
            text = read_pdf(str(save_path))
            st.text_area("Contract Preview:", text, height=300)
        except Exception as e:
            st.error(f"Failed to read PDF: {e}")
