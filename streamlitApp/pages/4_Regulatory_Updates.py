import os
import sys
import streamlit as st

# Make backend importable
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

from backend.update_engine import (
    load_regulations,
    load_prev_regulations,
    detect_regulation_changes,
    REG_FILE,
    save_prev_regulations,
)

st.set_page_config(page_title="Regulatory Updates", page_icon="📜")

st.title("📜 Regulatory Update Monitor")

st.markdown("This page shows **only regulation changes**, not full internal JSON structure.")

# Load current + previous regulations
try:
    current_regs = load_regulations()
except Exception as e:
    st.error(f"Failed to load current regulations.json: {e}")
    st.stop()

prev_regs = load_prev_regulations()
changes = detect_regulation_changes(prev_regs, current_regs)

# Show current regulation titles (simple overview)
with st.expander("📚 View current regulation titles"):
    for r in current_regs:
        st.markdown(f"- **{r.get('title', 'Untitled Regulation')}**")

st.markdown("---")

st.subheader("🔔 Detected Regulation Changes")

if not changes:
    st.success("✔ No changes detected between previous and current regulations.")
else:
    for c in changes:
        st.markdown(f"### ⚖ {c.get('title', 'Unknown Regulation')}")
        st.info(f"🔹 New required clause:\n\n{c.get('new_clause', c.get('required_clause', ''))}")

    # Optionally allow user to confirm snapshot update
    if st.button("Mark these changes as processed / update snapshot"):
        save_prev_regulations(current_regs)
        st.success("✅ Regulation snapshot updated. These changes will not appear next time unless further edits are made.")
