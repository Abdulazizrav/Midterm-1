"""
src/tools.py – Function / Tool Definitions
==========================================
Defines the tools that the LLM can call (Function Calling).
Each tool has:
  - A JSON schema understood by Gemini's tool calling API
  - A Python executor function that actually runs the logic
"""

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent.parent))
import config
from src.rag    import search, format_results_for_llm
from src.ticket import TicketSystem

# ── Tool Schemas (Gemini format) ──────────────────────────────────────────────

TOOL_DEFINITIONS = [
    {
        "name": "search_knowledge_base",
        "description": (
            "Search the company knowledge base to find answers to customer questions. "
            "Always call this tool first before answering factual questions. "
            "Returns relevant text passages with their source document and page number."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find relevant information. Be specific.",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "create_support_ticket",
        "description": (
            "Create a support ticket in the issue tracking system (GitHub Issues). "
            "Use this when: (1) the knowledge base does not contain the answer, "
            "(2) the user explicitly asks to create a ticket, or "
            "(3) the issue requires human intervention. "
            "You MUST collect all four fields before calling this tool."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "user_name": {
                    "type": "string",
                    "description": "Full name of the customer raising the ticket.",
                },
                "user_email": {
                    "type": "string",
                    "description": "Email address of the customer.",
                },
                "summary": {
                    "type": "string",
                    "description": "Short title / summary of the issue (max 80 characters).",
                },
                "description": {
                    "type": "string",
                    "description": "Detailed description of the problem the customer is facing.",
                },
            },
            "required": ["user_name", "user_email", "summary", "description"],
        },
    },
]


# ── Tool Executors ────────────────────────────────────────────────────────────

class ToolExecutor:
    """Runs the actual tool logic when the LLM requests a function call."""

    def __init__(self, rag_collection=None):
        self._collection = rag_collection   # injected from chat engine
        self._ticket_sys = TicketSystem()

    def execute(self, tool_name: str, tool_args: Dict[str, Any]) -> str:
        """
        Dispatch a tool call by name.
        Returns a string result that will be fed back to the LLM.
        """
        if tool_name == "search_knowledge_base":
            return self._search_knowledge_base(**tool_args)
        elif tool_name == "create_support_ticket":
            return self._create_support_ticket(**tool_args)
        else:
            return f"Error: Unknown tool '{tool_name}'"

    # ── Individual Tools ──────────────────────────────────────────────────────

    def _search_knowledge_base(self, query: str) -> str:
        """Execute RAG search and return formatted results."""
        hits = search(query, collection=self._collection, top_k=config.TOP_K_RESULTS)

        if not hits:
            return (
                "No relevant information found in the knowledge base for this query. "
                "Consider creating a support ticket or suggesting the user contact support directly."
            )

        formatted = format_results_for_llm(hits)
        # Also return raw hits as structured metadata (for UI citation display)
        citation_lines = "\n".join(
            f"  • {h['source']} (page {h['page']}, relevance: {h['score']:.0%})"
            for h in hits
        )
        return (
            f"Found {len(hits)} relevant passage(s):\n\n"
            f"{formatted}\n\n"
            f"CITATIONS:\n{citation_lines}"
        )

    def _create_support_ticket(
        self,
        user_name:   str,
        user_email:  str,
        summary:     str,
        description: str,
    ) -> str:
        """Create a GitHub Issue and return the result message."""
        result = self._ticket_sys.create_ticket(
            user_name=user_name,
            user_email=user_email,
            summary=summary,
            description=description,
        )
        return result["message"]
