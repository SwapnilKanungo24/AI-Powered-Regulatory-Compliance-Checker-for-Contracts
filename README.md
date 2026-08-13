# 📄 AI-Powered Regulatory Compliance Checker for Contracts

> An AI assistant that reads a contract, checks it against company/legal regulations, tells you what's missing, fixes it automatically, and lets you ask it questions — all from a simple web app.

---

## 🧠 What Problem Does This Solve? (Explained Simply)

Imagine a company signs 50 new contracts every month — employment agreements, vendor deals, service contracts. Before signing, a lawyer or compliance officer has to **read every single contract line by line** to check things like:

- Does this contract mention data protection rules?
- Does it include an equal opportunity clause?
- Is anything legally required... missing?

For a person, this is slow. A single contract can take anywhere from 15 minutes to several hours to review carefully, and large companies deal with hundreds of contracts at once. That's a lot of tired eyes and a lot of room for human error.

**This project builds a tool that helps speed up the first pass of that review.** You upload a contract PDF, and the system:
1. Reads the contract text automatically
2. Checks it against a list of required legal clauses
3. Tells you exactly what's missing
4. Can automatically insert the missing clauses and generate a corrected contract
5. Lets you literally chat with an AI and ask questions like *"Does this contract cover data protection?"*

Think of it like a spell-checker — but instead of checking spelling, it checks legal compliance. A human expert still makes the final call, but this tool does the tedious first-pass scanning in seconds instead of hours.

---

## ✨ Features

| Feature | What it does |
|---|---|
| 📤 **Upload Contracts** | Upload any contract as a PDF through a simple web interface |
| 📖 **Text Extraction** | Automatically reads and extracts all text from the PDF |
| ⚠️ **Risk Analysis** | Compares the contract against stored regulations and flags missing clauses |
| 🔄 **Regulatory Update Tracking** | Detects when compliance rules have changed since the last check |
| 🛠️ **Auto-Amendment** | Automatically inserts missing clauses and generates a corrected, downloadable contract PDF |
| 📧 **Email Notifications** | Sends an email alert whenever a contract is updated |
| 🤖 **AI Chatbot** | Ask natural-language questions about a contract or about compliance in general |
| 🕰️ **Version History** | Keeps a record of every amended contract for auditing |

---

## 🏗️ How It's Built (Architecture)

The project is organized into three clear parts — like rooms in a house, each with its own job:

```
📁 streamlitApp/     → What the user sees and clicks on (the frontend)
📁 backend/          → The "brain" — where the actual logic happens
📁 data/             → Where contracts, regulations, and history are stored
```

### Frontend — `streamlitApp/` (built with Streamlit)

| Page | What happens here |
|---|---|
| `app.py` | The dashboard — shows how many contracts have been uploaded and updated |
| `2_Upload_Contract.py` | Upload a PDF → it's saved and you can preview the extracted text |
| `3_Risk_Analysis.py` | Pick a contract → the system checks it against all required clauses and shows what's missing |
| `4_Regulatory_Updates.py` | Compares the current rules to the previous version and shows what changed |
| `5_Amendment_System.py` | Automatically fixes the contract by inserting missing clauses, and lets you download the updated PDF |
| `6_AI_Chatbot.py` | A chat window where you can ask questions about compliance or a specific contract |

### Backend — `backend/` (the logic that powers everything)

- **`update_engine.py`** — the core engine. It reads PDFs, loads the rules, checks what's missing, inserts missing clauses, generates the new PDF, saves history, and triggers email alerts.
- **`llm_client.py`** — connects to **Groq's `llama-3.3-70b-versatile`** model, which powers the AI chatbot.
- **`notifier.py`** — sends email notifications via Gmail SMTP whenever a contract is amended.
- **`rag_system.py`** — a Retrieval-Augmented Generation (RAG) pipeline: it loads compliance documents, splits them into small chunks, turns them into searchable "embeddings" using a Hugging Face model (`all-MiniLM-L6-v2`), stores them in a **FAISS** vector database, and retrieves the most relevant chunks to help the AI answer questions accurately.
- **`scripts/database.py`** — despite the name, this isn't a database script — it actually **scrapes** compliance information from government/legal websites (listed in `config/source_urls.json`) using LangChain's web loader, and saves the collected text for later use.

### Data — `data/`
Stores uploaded contracts, updated contracts, the regulations file, and amendment history — all in structured JSON/PDF form, no external database required.

---

## 🧩 How Compliance Checking Actually Works

Each rule (regulation) is stored like this in `data/regulations.json`:

```json
{
  "id": "reg_001",
  "title": "Employee Data Protection Act",
  "keywords": ["data protection", "personal information"],
  "remove_keywords": [],
  "required_clause": "The company shall protect all employee personal data..."
}
```

The system checks: **"Does the contract's text contain this `required_clause`?"** If not, that regulation is flagged as **missing**, and it becomes part of the risk report.

Currently, the regulation set includes:
- Employee Data Protection Act
- Workplace Equal Opportunity Regulation

*(designed to be easily extendable — new regulations can be added to the JSON file without touching any code)*

---

## 🔁 The Full Amendment Flow

```
1. User selects a contract
        ↓
2. System extracts the text (using pypdf)
        ↓
3. System loads the current regulations
        ↓
4. check_risks() finds any missing required clauses
        ↓
5. apply_amendment() inserts the missing clauses into the contract
        ↓
6. A new, corrected PDF is generated (via ReportLab)
        ↓
7. The amendment is saved to history
        ↓
8. An email notification is sent
```

---

## 🛠️ Tech Stack

| Category | Tools Used |
|---|---|
| **Language** | Python |
| **Frontend** | Streamlit |
| **PDF Reading** | `pypdf` |
| **PDF Generation** | `reportlab` |
| **LLM / AI Chat** | Groq API (`llama-3.3-70b-versatile`) |
| **RAG Pipeline** | LangChain, FAISS, `sentence-transformers/all-MiniLM-L6-v2` |
| **Notifications** | SMTP (Gmail) |
| **Storage** | JSON files (no external database needed) |

---

## ▶️ Running the Project Locally

```bash
# 1. Clone the repository
git clone https://github.com/SwapnilKanungo24/AI-Powered-Regulatory-Compliance-Checker-for-Contracts.git
cd AI-Powered-Regulatory-Compliance-Checker-for-Contracts

# 2. Create a virtual environment and install dependencies
python -m venv myenv
myenv\Scripts\activate      # Windows
pip install -r requirements.txt

# 3. Add your API keys (Groq API key, email credentials) to a .env file

# 4. Run the app
python -m streamlit run streamlitApp\app.py --server.port 8501 --server.address 127.0.0.1
```

---

## ⚠️ Honest Limitations (and What I'd Improve Next)

Being transparent about a project's limitations is part of being a good engineer — here's exactly where this stands today:

- **Exact-clause matching**: Compliance checking currently looks for close matches to the required clause text. A cleverly paraphrased clause that means the same thing might be missed. *(Next step: add semantic similarity matching using the existing FAISS pipeline.)*
- **Static regulation data**: Regulations are stored manually in a JSON file rather than pulled live from a legal database or government API.
- **RAG and chatbot aren't fully connected yet**: The `rag_system.py` pipeline exists and works standalone, but the chatbot page (`6_AI_Chatbot.py`) currently answers using the selected contract's direct text as context, rather than full FAISS-based retrieval across all documents. Wiring these together fully is a planned next step.
- **No OCR support**: The system reads text-based PDFs. Scanned/image-based contracts would need OCR (e.g., Tesseract) added.
- **Validated at a prototype scale**: This was built and tested during a 3-month internship, validated on real contract documents at a small scale rather than a large production document set.
- **Secrets handling**: API keys and email credentials should always be loaded via environment variables (`.env`), never hardcoded.

---

## 💡 Key Learnings

- Designing a system where **rules live separately from code** (in JSON) makes it far easier to update and maintain — no redeploying the app just to add a new regulation.
- Combining **rule-based logic** with an **AI fallback** is often more reliable in practice than relying purely on an LLM — rules give predictable, explainable results, and AI fills in the gaps for natural-language questions.
- Building a full pipeline (extraction → checking → amendment → notification → history) taught me how the small "boring" pieces (PDF parsing, file handling, email sending) are just as important as the AI parts for a tool to actually be usable.

---

## 🔭 Future Improvements

- [ ] Fully connect the RAG pipeline to the chatbot for retrieval-grounded answers across all documents
- [ ] Add semantic similarity matching to catch paraphrased clauses
- [ ] Pull regulation updates from live legal/government sources instead of manual JSON entry
- [ ] Add OCR support for scanned contracts
- [ ] Move from local JSON storage to a proper database (e.g., MongoDB or PostgreSQL) for scale

---

## 👤 Author

**Swapnil Kanungo**
📧 swapnilkanungo249@gmail.com
🔗 [LinkedIn](https://linkedin.com/in/swapnil-kanungo-181364324) · [GitHub](https://github.com/SwapnilKanungo24)

Built during an AI Engineer Internship at **Infosys Springboard** (Oct–Dec 2025).
