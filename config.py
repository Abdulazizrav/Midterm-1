"""
config.py – Central configuration for the RAG Customer Support System.
All secrets are read from environment variables (or a .env file).
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Company Identity ──────────────────────────────────────────────────────────
COMPANY_NAME    = "AutoCare Solutions"
COMPANY_PHONE   = "+1 (800) 555-0192"
COMPANY_EMAIL   = "support@autocare-solutions.com"
COMPANY_WEBSITE = "https://www.autocare-solutions.com"

# ── LLM Settings ─────────────────────────────────────────────────────────────
# Primary: Google Gemini (fast, free tier available)
GEMINI_API_KEY  = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL    = "gemini-1.5-flash"          # or gemini-1.5-pro

# ── RAG / Vector Store ────────────────────────────────────────────────────────
CHROMA_DB_PATH      = "./chroma_db"
EMBEDDING_MODEL     = "all-MiniLM-L6-v2"     # sentence-transformers model
COLLECTION_NAME     = "customer_support_docs"
CHUNK_SIZE          = 500                      # characters per chunk
CHUNK_OVERLAP       = 80                       # characters overlap
TOP_K_RESULTS       = 5                        # chunks returned per query

# ── Documents ─────────────────────────────────────────────────────────────────
DOCS_DIR = "./data/docs"
SUPPORTED_EXTENSIONS = [".pdf"]

# ── GitHub Ticket System ──────────────────────────────────────────────────────
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO  = os.getenv("GITHUB_REPO", "")   # format: "owner/repo-name"

# ── System Prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = f"""You are a helpful customer support AI assistant for {COMPANY_NAME}.

Company Contact Information:
- Name:    {COMPANY_NAME}
- Phone:   {COMPANY_PHONE}
- Email:   {COMPANY_EMAIL}
- Website: {COMPANY_WEBSITE}

Your role is to help customers by:
1. Answering questions using the knowledge base (always cite source document and page number)
2. Creating support tickets when you cannot find an answer or when the user explicitly requests one

IMPORTANT RULES:
- Always use the `search_knowledge_base` tool FIRST before answering any factual question
- When you cite information, ALWAYS mention the source file name and page number
- If the knowledge base does not contain the answer, suggest creating a support ticket
- When creating a support ticket, use the `create_support_ticket` tool
- Be polite, professional, and concise
- Keep conversation history in context

For support tickets you need: user's name, email, a short summary (title), and a detailed description.
"""
