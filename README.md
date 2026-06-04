# AutoCare Solutions – Customer Support AI 🚗

> **Capstone Project 1 – RAG Customer Support System**  
> Built with Python · Google Gemini · ChromaDB · Streamlit

---

## What This Does

An AI-powered Customer Support chatbot that:
- **Answers questions** from PDF documents using RAG (Retrieval-Augmented Generation)
- **Cites sources** — shows document name and page number for every answer
- **Creates support tickets** on GitHub Issues when it can't answer or user requests
- **Maintains conversation history** across the entire chat session
- **Knows the company** — name, phone, email baked into every conversation

---

## Setup

### 1. Clone and install
```bash
pip install -r requirements.txt
```

### 2. Configure environment
```bash
# Copy the template
copy .env.example .env

# Edit .env and fill in:
#   GEMINI_API_KEY   → from https://aistudio.google.com/
#   GITHUB_TOKEN     → from https://github.com/settings/tokens
#   GITHUB_REPO      → "YourUsername/your-repo" (must have Issues enabled)
```

### 3. Generate sample documents
```bash
python scripts/generate_sample_docs.py
```
This creates `company_policy.pdf` and `product_catalog.pdf` in `./data/docs/`.

### 4. Add the Toyota Hilux manual (400+ pages)
```bash
python scripts/download_hilux_manual.py
```
If the download fails, manually download a Toyota Hilux Owner's Manual PDF and place it at `./data/docs/toyota_hilux_manual.pdf`.

### 5. Ingest documents into the vector database
```bash
python scripts/ingest.py
```

### 6. Run the app
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Project Structure

```
Midterm1/
├── app.py                      ← Streamlit web interface
├── config.py                   ← All configuration & constants
├── requirements.txt
├── .env.example                ← Template for secrets
├── README.md
├── WORKFLOW.md                 ← Full system explanation for teacher
│
├── src/
│   ├── rag.py                  ← PDF loading, chunking, embedding, search
│   ├── chat_engine.py          ← Gemini LLM with function calling loop
│   ├── tools.py                ← Tool definitions + executors
│   └── ticket.py               ← GitHub Issues integration
│
├── scripts/
│   ├── generate_sample_docs.py ← Creates synthetic PDFs
│   ├── download_hilux_manual.py← Downloads Toyota manual
│   └── ingest.py               ← Builds vector DB from PDFs
│
├── data/docs/                  ← PDF documents (your knowledge base)
└── chroma_db/                  ← Auto-created vector database
```

---

## Requirements Checklist

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| Web chat interface | ✅ | Streamlit chat UI |
| Answer from datasources | ✅ | RAG with ChromaDB |
| Suggest ticket if no answer | ✅ | AI prompted to suggest |
| User can request ticket | ✅ | Chat command + sidebar button |
| Ticket: name, email, summary, description | ✅ | GitHub Issue body |
| Ticket in issue tracking system | ✅ | GitHub Issues API |
| Cite document and page number | ✅ | ChromaDB metadata |
| Conversation history | ✅ | Gemini history list |
| Company identity in AI | ✅ | System prompt |
| 3+ documents | ✅ | Hilux + Policy + Catalog |
| 2+ PDFs | ✅ | All are PDFs |
| 1 doc with 400+ pages | ✅ | Toyota Hilux manual |
| Built with Python | ✅ | All Python |
| Function calling | ✅ | Gemini tool calling |
| Streamlit UI | ✅ | app.py |
| requirements.txt | ✅ | Yes |
| Vector storage | ✅ | ChromaDB |

---

## Key Technologies

| Technology | Purpose |
|------------|---------|
| **Google Gemini 1.5 Flash** | Main LLM for conversation + function calling |
| **sentence-transformers** | Embedding documents into vectors |
| **ChromaDB** | Local persistent vector database |
| **PyMuPDF (fitz)** | Fast PDF text extraction with page numbers |
| **fpdf2** | Generating sample PDF documents |
| **PyGithub / requests** | Creating GitHub Issues (support tickets) |
| **Streamlit** | Web UI framework |
| **python-dotenv** | Loading secrets from .env file |

---

## Deployment to HuggingFace Spaces

1. Create a new Space at https://huggingface.co/spaces
2. Choose **Streamlit** as the SDK
3. Upload all files (except `chroma_db/` and `.env`)
4. In Space Settings → Variables, add:
   - `GEMINI_API_KEY`
   - `GITHUB_TOKEN`
   - `GITHUB_REPO`
5. Upload pre-ingested `chroma_db/` folder OR run ingest as a startup command
6. Set the startup command to: `streamlit run app.py`

---

## Contact

**AutoCare Solutions**  
📞 +1 (800) 555-0192  
📧 support@autocare-solutions.com  
🌐 https://www.autocare-solutions.com
