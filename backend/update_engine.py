# update_engine.py

import os
import json
import time
from datetime import datetime

import pypdf
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from sentence_transformers import SentenceTransformer
import numpy as np

from backend.notifier import send_email_notification


# ============================ PATHS =============================
DATA_DIR = "data"
CONTRACTS_DIR = os.path.join(DATA_DIR, "contracts")
UPDATED_DIR = os.path.join(DATA_DIR, "updated_contracts")
HISTORY_DIR = os.path.join(DATA_DIR, "history")
REG_FILE = os.path.join(DATA_DIR, "regulations.json")
PREV_REG_FILE = os.path.join(HISTORY_DIR, "prev_regulations.json")

os.makedirs(CONTRACTS_DIR, exist_ok=True)
os.makedirs(UPDATED_DIR, exist_ok=True)
os.makedirs(HISTORY_DIR, exist_ok=True)


# ============================ LOADERS =============================
def load_regulations():
    return json.load(open(REG_FILE, "r", encoding="utf-8"))


def load_prev_regulations():
    if not os.path.exists(PREV_REG_FILE):
        return []
    return json.load(open(PREV_REG_FILE, "r", encoding="utf-8"))


def save_prev_regulations(regs):
    json.dump(regs, open(PREV_REG_FILE, "w", encoding="utf-8"), indent=2)


# ============================ PDF READING =========================
def read_pdf(path):
    pdf = pypdf.PdfReader(path)
    text = []
    for page in pdf.pages:
        text.append(page.extract_text() or "")
    return "\n".join(text)


# ============================ PDF WRITING =========================
def save_text_as_pdf(text, path):
    c = canvas.Canvas(path, pagesize=letter)
    width, height = letter
    x, y = 50, height - 50
    line_h = 12

    for line in text.split("\n"):
        if len(line) > 110:
            words = line.split(" ")
            l = ""
            for w in words:
                if len(l + " " + w) > 110:
                    c.drawString(x, y, l.strip())
                    y -= line_h
                    l = w
                else:
                    l += " " + w
            if l:
                c.drawString(x, y, l.strip())
                y -= line_h
        else:
            c.drawString(x, y, line)
            y -= line_h

        if y < 50:
            c.showPage()
            y = height - 50

    c.save()


# ============================ EMBEDDING MODEL =====================
MODEL = None

def get_model():
    global MODEL
    if MODEL is None:
        print("⚙ Loading sentence-transformer model...")
        MODEL = SentenceTransformer("BAAI/bge-small-en")
    return MODEL


def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def best_semantic_index(paragraphs, clause):
    model = get_model()
    para_emb = model.encode(paragraphs, convert_to_numpy=True)
    cl_emb = model.encode([clause], convert_to_numpy=True)[0]

    sims = [cosine(p, cl_emb) for p in para_emb]
    return int(np.argmax(sims))


# ============================ CHECK RISK ==========================
def check_risks(contract_text, regulations):
    missing = []
    low = contract_text.lower()

    for reg in regulations:
        clause = reg["required_clause"].lower()
        if clause not in low:
            missing.append(reg)

    return missing

# ============================ CHANGE DETECTION ======================
def detect_regulation_changes(prev_regs, current_regs):
    """
    Compare previous regulation snapshot vs current regulations
    Return only updated regulation entries.
    """
    prev_map = {r["id"]: r for r in prev_regs}
    changes = []

    for reg in current_regs:
        rid = reg.get("id")
        prev = prev_map.get(rid)

        if prev:
            old_clause = prev.get("required_clause", "").strip()
            new_clause = reg.get("required_clause", "").strip()

            if old_clause != new_clause:
                changes.append({
                    "id": rid,
                    "title": reg.get("title"),
                    "required_clause": new_clause,
                    "keywords": reg.get("keywords", []),
                    "remove_keywords": reg.get("remove_keywords", []) or []
                })

    return changes


# ============================ APPLY AMENDMENTS ====================
def apply_amendment(contract_file, reg_changes):

    path = os.path.join(CONTRACTS_DIR, contract_file)
    original = read_pdf(path)

    paras = [p.strip() for p in original.split("\n\n") if p.strip()]
    low = [p.lower() for p in paras]

    updated = False
    actions = []

    # ----------- REMOVE OLD CONTENT BASED ON KEYWORDS ----------- #
    for reg in reg_changes:
        for kw in reg.get("remove_keywords", []):
            new_list = []
            removed = False
            for p, lp in zip(paras, low):
                if kw.lower() in lp:
                    removed = True
                    continue
                new_list.append(p)
            if removed:
                updated = True
                actions.append(f"Removed outdated content for '{reg['title']}'")
            paras = new_list
            low = [p.lower() for p in paras]

    # ----------- INSERT UPDATED CLAUSE ----------- #
    for reg in reg_changes:
        clause = reg["required_clause"].strip()

        # If the clause already exists, skip insertion
        if clause.lower() in "\n".join(paras).lower():
            continue

        insert_idx = -1  # default meaning no match found

        # ----------- 1️⃣ KEYWORD-BASED INSERTION ----------- #
        for kw in reg.get("keywords", []):
            for i, lp in enumerate(low):
                if kw.lower() in lp:
                    insert_idx = i
                    break
            if insert_idx != -1:
                break

        # ----------- 2️⃣ SEMANTIC SEARCH IF NO KEYWORD MATCH ----------- #
        if insert_idx == -1:
            sim_index = best_semantic_index(paras, clause)

            # compute similarity score
            model = get_model()
            para_emb = model.encode(paras, convert_to_numpy=True)
            clause_emb = model.encode([clause], convert_to_numpy=True)[0]
            sims = [cosine(p, clause_emb) for p in para_emb]
            best_sim = max(sims)

            # 🔥 threshold check — only insert near match if similarity strong
            THRESHOLD = 0.25  # adjust if needed

            if best_sim >= THRESHOLD:
                insert_idx = sims.index(best_sim)
            else:
                insert_idx = -1  # fallback append

        # ----------- FINAL INSERTION STEP ----------- #
        final_pos = insert_idx + 1 if insert_idx >= 0 else len(paras)

        paras.insert(final_pos, clause)
        low.insert(final_pos, clause.lower())

        updated = True
        actions.append(f"Inserted updated clause for '{reg['title']}' at position {final_pos}")

    # ----------- NO AMENDMENTS FOUND ----------- #
    if not updated:
        return None, []

    new_text = "\n\n".join(paras)

    # ----------- SAVE UPDATED PDF ----------- #
    timestamp = int(time.time())
    base = contract_file.replace(".pdf", "")
    new_name = f"{base}_v{timestamp}.pdf"
    out_path = os.path.join(UPDATED_DIR, new_name)

    save_text_as_pdf(new_text, out_path)

    # ----------- SAVE HISTORY ----------- #
    history = {
        "timestamp": datetime.utcnow().isoformat(),
        "original": contract_file,
        "updated": new_name,
        "actions": actions,
    }
    history_file = os.path.join(HISTORY_DIR, f"{base}_history.json")
    with open(history_file, "a", encoding="utf-8") as h:
        h.write(json.dumps(history) + "\n")

    # ----------- SEND EMAIL NOTIFICATION ----------- #
    subject = f"Contract Updated: {new_name}"
    body = "Contract updated with the following changes:\n\n" + "\n".join(f"- {a}" for a in actions)

    send_email_notification(subject, body, attachment_path=out_path)

    return new_name, actions
