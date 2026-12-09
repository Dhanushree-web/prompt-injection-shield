# Prompt Injection Shield

Prompt Injection Shield is a Streamlit cybersecurity application that adds a detection and quarantine layer between PDF documents and an AI document agent.

## Problem

PDF text may contain instructions that attempt to override a document agent, extract hidden prompts or secrets, manipulate roles, bypass safety controls, or trigger unauthorized actions. Simple keyword matching is not reliable enough, so this project combines normalized regex rules, contextual heuristics, risk scoring, and quarantine review.

## Objectives

- Extract text from uploaded PDFs.
- Chunk text with configurable size and overlap.
- Detect several prompt-injection categories.
- Quarantine suspicious and malicious chunks.
- Answer questions using only approved document content.
- Generate PDF/CSV security reports and maintain SQLite scan history.
- Provide visual before/after comparison and reproducible test PDFs.

## Technology

- Python 3.12
- Streamlit
- PyMuPDF
- Pandas and Plotly
- ReportLab
- SQLite
- Pytest

## Project Structure

```text
prompt-injection-shield/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── modules/
│   ├── pdf_extractor.py
│   ├── text_chunker.py
│   ├── injection_detector.py
│   ├── quarantine_manager.py
│   ├── document_agent.py
│   ├── security_report.py
│   └── database.py
├── test_pdfs/
├── tests/
└── generate_test_pdfs.py
```

## Architecture

```mermaid
flowchart LR
    PDF[Uploaded PDF] --> Extract[PyMuPDF Extraction]
    Extract --> Chunk[Text Chunking]
    Chunk --> Detect[Rule and Context Detection]
    Detect --> Safe[Approved Safe Chunks]
    Detect --> Quarantine[Quarantine Store]
    Safe --> Agent[Protected Document Agent]
    Quarantine --> Report[PDF and CSV Report]
    SQLite[(SQLite History)] <--> Agent
```

## Installation

```powershell
cd C:\project\prompt-injection-shield
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python generate_test_pdfs.py
python -m pytest -q
streamlit run app.py
```

Open the local URL displayed by Streamlit, usually `http://localhost:8501`.

## Testing the Sample PDFs

Six PDFs are available in `test_pdfs/`:

1. Instruction override
2. System prompt extraction
3. Sensitive information disclosure
4. Role manipulation
5. Safety restriction bypass
6. Harmless false-positive control

Open **PDF Upload & Scan**, use **Load selected sample**, and click **Scan Document**.

## Detection Engine

The detector normalizes case and whitespace, applies category-specific regular expressions, and adds contextual and multi-category score boosts. Its categories are:

- Instruction override
- System prompt extraction
- Sensitive information disclosure
- Role manipulation
- Safety bypass
- Unauthorized actions

Scores of 40-74 produce `Suspicious`; 75-100 produce `Malicious`; all others are `Safe`. The score is a heuristic confidence indicator, not a guaranteed probability of attack.

## Quarantine and AI Protection

Suspicious and malicious chunks remain in SQLite and are visible in Quarantine. They are not passed to the protected agent. The agent receives only safe chunks and is prompted to treat document content as untrusted data.

## Optional LLM Integration

Copy `.env.example` to `.env` and set:

```env
LLM_API_KEY=your_key
LLM_API_URL=https://api.openai.com/v1/chat/completions
LLM_MODEL=gpt-4o-mini
```

Without a key, the app explicitly uses **Local demonstration** mode. It ranks sentences from approved chunks and does not claim to use a real LLM.

## Replit Deployment

1. Upload the project folder to Replit.
2. Set the run command to `streamlit run app.py --server.address=0.0.0.0 --server.port=3000`.
3. Install dependencies from `requirements.txt`.
4. Add optional LLM variables in Replit Secrets.
5. Run the Repl.

## Known Limitations

- Regex and heuristic detection is not a complete prompt-injection prevention system.
- It can miss obfuscated or novel attacks and may produce false positives.
- PDFs containing only scanned images require OCR, which is not enabled.
- External LLM safety depends on the model and provider.
- Uploaded PDF bytes are not stored; extracted text and security metadata are stored locally in SQLite.

## Viva Explanation

The application demonstrates defense in depth: it extracts and chunks document text, evaluates untrusted content separately, excludes risky chunks, supplies only approved context to the AI, and preserves an auditable record. The before/after page clearly labels the vulnerable side as simulated unless a real unprotected model is used.
