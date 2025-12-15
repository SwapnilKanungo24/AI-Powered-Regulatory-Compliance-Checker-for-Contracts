import os
import sys
import streamlit as st

# Make backend importable
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

from backend.update_engine import (
    CONTRACTS_DIR,
    UPDATED_DIR,
    read_pdf,
    load_regulations,
    check_risks,
    apply_amendment,
)

st.set_page_config(page_title="Amendment Engine", page_icon="🛠")

st.title("🛠 Automatic Contract Amendment Engine")

# Ensure folders exist
os.makedirs(CONTRACTS_DIR, exist_ok=True)
os.makedirs(UPDATED_DIR, exist_ok=True)

contracts = [f for f in os.listdir(CONTRACTS_DIR) if f.lower().endswith(".pdf")]

if not contracts:
    st.warning("No contracts found. Please upload a contract first.")
    st.stop()

contract_name = st.selectbox("Select a base contract:", contracts)

if contract_name:
    contract_path = os.path.join(CONTRACTS_DIR, contract_name)

    # ORIGINAL contract viewer
    st.subheader("📄 Original Contract")
    try:
        original_text = read_pdf(contract_path)
        st.text_area("Original contract text", original_text, height=250)
    except Exception as e:
        st.error(f"Error reading original contract PDF: {e}")
        original_text = ""

    st.markdown("---")

    # BUTTON: Apply amendments (uses regulations + check_risks + apply_amendment)
    st.subheader("⚙️ Run Auto-Amendment Based on Regulations")
    if st.button("Apply Amendments Now"):
        if not original_text:
            original_text = read_pdf(contract_path)

        regs = load_regulations()
        issues = check_risks(original_text, regs)

        if not issues:
            st.info("This contract appears compliant. No amendments needed.")
        else:
            new_pdf_name, actions = apply_amendment(contract_name, issues)
            if new_pdf_name:
                st.success(f"✅ New updated contract created: {new_pdf_name}")
                st.markdown("**Actions performed:**")
                for a in actions:
                    st.markdown(f"- {a}")

                # Offer download of new PDF
                updated_path = os.path.join(UPDATED_DIR, new_pdf_name)
                if os.path.exists(updated_path):
                    with open(updated_path, "rb") as f:
                        st.download_button(
                            label="⬇ Download updated contract PDF",
                            data=f,
                            file_name=new_pdf_name,
                            mime="application/pdf",
                        )
            else:
                st.error("No changes were applied to this contract.")

    st.markdown("---")

    # UPDATED versions viewer
    st.subheader("📁 View Updated Versions")

    # Find all updated PDFs that start with base name (e.g., contract_v1234.pdf)
    base = os.path.splitext(contract_name)[0]
    updated_files = [
        f for f in os.listdir(UPDATED_DIR)
        if f.lower().endswith(".pdf") and f.startswith(base)
    ]

    if not updated_files:
        st.info("No updated versions found for this contract yet.")
    else:
        selected_updated = st.selectbox("Select updated version to view:", updated_files)
        updated_path = os.path.join(UPDATED_DIR, selected_updated)
        try:
            updated_text = read_pdf(updated_path)
            st.text_area("Updated contract text", updated_text, height=250)
        except Exception as e:
            st.error(f"Error reading updated contract: {e}")
