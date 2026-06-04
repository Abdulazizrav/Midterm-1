# WORKFLOW.md — How the RAG Customer Support System Works
## Complete Technical Explanation for Capstone Project 1

---

## 🎯 What We Built

A full **Customer Support AI** that a user chats with in a web browser. The AI reads PDF manuals and policy documents to answer questions, always telling you *which document and page* the answer came from. When it can't find an answer, it helps the user create a support ticket on GitHub Issues.

---

## 🗺️ Big Picture Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER'S WEB BROWSER                         │
│                 http://localhost:8501                            │
└────────────────────────────┬────────────────────────────────────┘
                             │ user types a question
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STREAMLIT WEB APP (app.py)                   │
│  • Displays chat messages                                        │
│  • Shows citation cards (📄 source + page)                      │
│  • Provides ticket creation form                                 │
│  • Maintains session state (conversation history)               │
└────────────────────────────┬────────────────────────────────────┘
                             │ passes message to
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              CHAT ENGINE (src/chat_engine.py)                   │
│  • Sends message + history to Google Gemini LLM                 │
│  • Handles FUNCTION CALLING loop                                 │
│  • Gemini decides which tool(s) to use                          │
│  • Collects tool results, feeds back to Gemini                  │
│  • Returns final answer + citations                             │
└──────────┬─────────────────────────────┬───────────────────────┘
           │ Tool: search_knowledge_base  │ Tool: create_support_ticket
           ▼                             ▼
┌─────────────────────┐       ┌──────────────────────────────────┐
│   RAG PIPELINE      │       │   TICKET SYSTEM (src/ticket.py)  │
│   (src/rag.py)      │       │   • Sends POST to GitHub API     │
│                     │       │   • Creates GitHub Issue         │
│   ChromaDB          │       │   • Returns issue URL            │
│   (vector search)   │       └──────────────────────────────────┘
│        │            │
│   Finds top-5       │
│   similar chunks    │
│        │            │
│   Returns text +    │
│   source + page     │
└─────────────────────┘
```

---

## 📋 Step-by-Step: How a Question Gets Answered

### Step 1 — User Types a Question
The user types in the Streamlit chat box, e.g.:
> *"What is the oil capacity for the Toyota Hilux?"*

### Step 2 — Message Sent to Gemini with Tools
`ChatEngine.chat()` builds a request to Google Gemini that includes:
- The **system prompt** (company identity, rules)
- Full **conversation history** (all previous messages)
- The new **user message**
- **Two available tools** (function definitions)

### Step 3 — Gemini Decides to Call a Tool (Function Calling)
Gemini reads the message and decides it needs to search the knowledge base. It returns a **function call** instead of a text answer:
```json
{
  "function_call": {
    "name": "search_knowledge_base",
    "args": { "query": "Toyota Hilux oil capacity engine" }
  }
}
```

### Step 4 — We Execute the Tool (RAG Search)
`ToolExecutor.execute()` calls `src/rag.py search()` which:
1. **Embeds** the query using `sentence-transformers` (converts text → 384-number vector)
2. **Searches** ChromaDB for the 5 most similar chunks
3. **Returns** chunks with their `source` filename and `page` number

Example result:
```
[Result 1]
SOURCE: toyota_hilux_manual.pdf | PAGE: 287
Engine oil capacity (with filter): 6.4 liters (6.8 US qt)
Recommended viscosity: 5W-30 or 0W-20 ...
```

### Step 5 — Tool Result Fed Back to Gemini
The tool result is added to the conversation as a `function_response` message. Gemini now has the retrieved context and writes a final answer:

> *"According to the Toyota Hilux Owner's Manual (page 287), the engine oil capacity with filter replacement is **6.4 liters (6.8 US quarts)**. The recommended viscosity is 5W-30 or 0W-20."*

### Step 6 — Citations Extracted
Our code parses the tool result text to find citation lines:
```
• toyota_hilux_manual.pdf (page 287, relevance: 94%)
```
These are stored and displayed as citation cards in the UI.

### Step 7 — Response Displayed
The final answer appears in the Streamlit chat UI with a clickable **"📚 Sources"** expander showing exactly which document and page the information came from.

---

## 🎫 How Support Tickets Work

### When the AI Creates a Ticket Automatically
If the search returns no relevant results, Gemini's system prompt instructs it to:
1. Inform the user it couldn't find an answer
2. Ask for: **name**, **email**, **summary**, **description**
3. Call the `create_support_ticket` tool with those 4 fields

### When the User Requests a Ticket
If the user types *"I want to create a support ticket"* or *"please open a ticket"*, Gemini recognizes this and asks for the required information.

### What Happens Behind the Scenes
`TicketSystem.create_ticket()` sends a POST request to GitHub's API:
```
POST https://api.github.com/repos/{owner}/{repo}/issues
Authorization: token {GITHUB_TOKEN}

{
  "title": "[Support] My brakes are making noise",
  "body": "## 🎫 Customer Support Ticket\n| Name | John Smith |\n...",
  "labels": ["support-ticket", "customer-support"]
}
```
GitHub creates the issue and returns a URL like `https://github.com/user/repo/issues/42`.

---

## 🗄️ How the Vector Database Works (RAG)

### One-Time Setup (scripts/ingest.py)

```
PDF Files
    │
    ▼
PyMuPDF (fitz)          → Extracts text from each page
    │                      {text, source_file, page_number}
    ▼
Text Chunking            → Splits each page into ~500 char chunks
    │                      with 80 char overlap between chunks
    ▼
sentence-transformers    → Converts each chunk to a 384-dim vector
    │                      (all-MiniLM-L6-v2 model)
    ▼
ChromaDB                 → Stores (vector, text, metadata) permanently
                           Uses cosine similarity for search
```

### At Query Time (every question)

```
User Question
    │
    ▼
sentence-transformers    → Converts question to a 384-dim vector
    │
    ▼
ChromaDB.query()         → Finds top-5 most similar chunk vectors
    │                      using cosine similarity (0=different, 1=same)
    ▼
Returns:
  - text of each chunk
  - source file name
  - page number
  - similarity score
```

**Why chunking?** LLMs have a context window limit. A 400-page manual is ~300,000 words — far too long. We split it into ~500-character pieces and only retrieve the *relevant* pieces for each question.

---

## 🔧 Function Calling Explained

Function calling (also called "tool use") is what makes this an **agentic** system. Instead of just generating text, the LLM can decide to call Python functions.

### How it works in this project:

1. We define two **tool schemas** in JSON format (in `src/tools.py`)
2. We send these schemas to Gemini alongside every message
3. Gemini *decides* whether to call a tool or answer directly
4. If it calls a tool, we execute the Python function and return the result
5. Gemini uses the result to form its final answer
6. This loop can repeat up to 5 times (for complex multi-step questions)

### The Two Tools:

| Tool | When Gemini Uses It | What It Does |
|------|---------------------|--------------|
| `search_knowledge_base(query)` | For any factual question | Queries ChromaDB, returns relevant text + citations |
| `create_support_ticket(name, email, summary, description)` | When user requests ticket or no answer found | Creates GitHub Issue, returns URL |

---

## 📁 File-by-File Explanation

| File | Purpose |
|------|---------|
| `app.py` | Streamlit web UI — everything the user sees |
| `config.py` | Central config: company info, API keys, constants |
| `src/rag.py` | PDF loading → chunking → embedding → ChromaDB |
| `src/chat_engine.py` | Gemini API wrapper with function-calling loop |
| `src/tools.py` | Tool JSON schemas + Python executor functions |
| `src/ticket.py` | GitHub Issues REST API integration |
| `scripts/ingest.py` | One-time script to build the vector database |
| `scripts/generate_sample_docs.py` | Creates synthetic company PDFs |
| `scripts/download_hilux_manual.py` | Downloads Toyota Hilux manual |
| `requirements.txt` | All Python dependencies |
| `.env.example` | Template for API keys |

---

## 🔄 Conversation History

Every message (user + AI + tool calls) is stored in `st.session_state.messages` (Streamlit) AND in `ChatEngine._history` (sent to Gemini).

This means if you ask:
1. *"What is the oil capacity?"* → AI answers with Hilux info
2. *"How often should I change it?"* → AI remembers we're talking about the Hilux

The history grows with each turn, giving the AI full context. Clicking "🗑️ Clear Chat" resets both.

---

## 📊 Tech Stack Summary

```
Layer           Technology              Why Chosen
─────────────────────────────────────────────────────────
LLM             Google Gemini 1.5 Flash Fast, supports function calling, free tier
Embeddings      sentence-transformers   Local, fast, no API cost
Vector DB       ChromaDB                Local persistent, easy setup, fast search
PDF Parsing     PyMuPDF (fitz)          Fastest Python PDF library, page-accurate
Ticket System   GitHub Issues API       Free, widely used, proper issue tracking
Web UI          Streamlit               Python-native, fast to build, clean UI
PDF Generation  fpdf2                   Creates realistic sample documents
```

---

## 🚀 Running the Complete Flow

```bash
# 1. Install all dependencies
pip install -r requirements.txt

# 2. Set up your .env file (copy .env.example and fill values)

# 3. Generate sample company documents
python scripts/generate_sample_docs.py

# 4. Download Toyota Hilux manual (400+ pages)
python scripts/download_hilux_manual.py

# 5. Build the vector database (do this once, or when docs change)
python scripts/ingest.py

# 6. Launch the web app
streamlit run app.py

# 7. Open browser at http://localhost:8501
```

---

## ✅ Assignment Requirements Mapping

| Requirement | Where It's Implemented |
|-------------|----------------------|
| Web chat to ask questions | `app.py` — Streamlit `st.chat_input()` |
| Get answers from datasources | `src/rag.py` — ChromaDB semantic search |
| Suggest ticket if no answer | `config.py` — System prompt instruction |
| User can instruct to create ticket | `src/tools.py` — `create_support_ticket` tool |
| Ticket: name, email, summary, description | `src/ticket.py` — GitHub Issue body |
| Ticket in issue tracking system | `src/ticket.py` — GitHub Issues REST API |
| Cite document and page number | `src/rag.py` — metadata returned with every chunk |
| Conversation history in context | `src/chat_engine.py` — `self._history` list |
| Company name & contact info | `config.py` + `app.py` sidebar |
| 3+ documents | `data/docs/` — 3 PDFs |
| 2+ PDFs | All documents are PDFs |
| 1 doc with 400+ pages | `toyota_hilux_manual.pdf` |
| Built with Python | 100% Python |
| Function calling is a must | `src/chat_engine.py` + `src/tools.py` — Gemini function calling |
| Streamlit UI | `app.py` |
| Python version in repo | `requirements.txt` |
| Vector storage | ChromaDB (`chroma_db/` folder) |
| HuggingFace hosting | See README.md → Deployment section |
