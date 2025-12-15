import os
import sys
import streamlit as st

# Make backend importable
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

from backend.update_engine import (
    CONTRACTS_DIR,
    load_regulations,
    read_pdf,
    check_risks,
)

st.set_page_config(page_title="Risk Analysis", page_icon="🛡")

st.title("🛡 Compliance Risk Analysis")

# List all PDF contracts
if not os.path.exists(CONTRACTS_DIR):
    os.makedirs(CONTRACTS_DIR, exist_ok=True)

contracts = [f for f in os.listdir(CONTRACTS_DIR) if f.lower().endswith(".pdf")]

if not contracts:
    st.warning("No contracts found in the system. Please upload a PDF from the 'Upload Contract' page.")
    st.stop()

contract_name = st.selectbox("Select a contract to analyze:", contracts)

if contract_name:
    contract_path = os.path.join(CONTRACTS_DIR, contract_name)

    # Show contract text (optional)
    with st.expander("📄 Show contract text"):
        try:
            text = read_pdf(contract_path)
            st.text_area("Contract content", text, height=250)
        except Exception as e:
            st.error(f"Error reading PDF: {e}")
            text = ""

    if st.button("Run Compliance Risk Check"):
        if not text:
            text = read_pdf(contract_path)

        regulations = load_regulations()
        total_regs = len(regulations)
        issues = check_risks(text, regulations)

        st.subheader("📊 Risk Summary")

        if not issues:
            st.success("✔ This contract appears compliant with all configured regulations.")
            st.metric("Overall Risk Level", "0%")
            st.progress(0.0)
        else:
            missing_count = len(issues)
            risk_percent = int(missing_count / max(total_regs, 1) * 100)

            # Risk label
            if risk_percent == 0:
                level = "Low"
            elif risk_percent < 50:
                level = "Medium"
            else:
                level = "High"

            st.error(f"⚠ {missing_count} of {total_regs} required clauses are missing.")
            st.metric("Overall Risk Level", f"{risk_percent}%", f"{level} risk")
            st.progress(min(risk_percent / 100, 1.0))

            st.markdown("### ⚠ Missing / Weak Clauses")
            for reg in issues:
                st.warning(f"**{reg['title']}**")
                st.write(reg["required_clause"])
