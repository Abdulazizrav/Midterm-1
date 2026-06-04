"""
src/chat_engine.py – LLM Orchestrator with Function Calling
============================================================
Wraps the Google Gemini API with:
  - System prompt injection (company identity)
  - Conversation history management
  - Agentic tool-use loop (function calling)
  - Citation extraction from tool results
"""

import sys
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import google.generativeai as genai

sys.path.insert(0, str(Path(__file__).parent.parent))
import config
from src.tools import TOOL_DEFINITIONS, ToolExecutor


# ── Gemini Tool Schema Adapter ────────────────────────────────────────────────

def _build_gemini_tools(definitions: List[Dict]) -> List[genai.protos.Tool]:
    """Convert our dict-based tool definitions to Gemini Tool objects."""
    function_declarations = []

    for tool_def in definitions:
        params = tool_def["parameters"]
        properties = {}
        for prop_name, prop_info in params["properties"].items():
            properties[prop_name] = genai.protos.Schema(
                type=genai.protos.Type.STRING,
                description=prop_info["description"],
            )

        function_declarations.append(
            genai.protos.FunctionDeclaration(
                name=tool_def["name"],
                description=tool_def["description"],
                parameters=genai.protos.Schema(
                    type=genai.protos.Type.OBJECT,
                    properties=properties,
                    required=params.get("required", []),
                ),
            )
        )

    return [genai.protos.Tool(function_declarations=function_declarations)]


# ── Citation Extraction ───────────────────────────────────────────────────────

def _extract_citations(tool_results: List[str]) -> List[Dict[str, str]]:
    """
    Parse citation lines from tool result text.
    Returns list of {source, page} dicts.
    """
    citations = []
    pattern = re.compile(r"•\s+(.+?)\s+\(page\s+(\d+)", re.IGNORECASE)
    for result_text in tool_results:
        for match in pattern.finditer(result_text):
            citations.append({
                "source": match.group(1).strip(),
                "page":   match.group(2),
            })
    return citations


# ── Main Chat Engine ──────────────────────────────────────────────────────────

class ChatEngine:
    """
    Orchestrates LLM conversations with agentic tool-use (function calling).
    Maintains full conversation history across turns.
    """

    MAX_TOOL_LOOPS = 5   # prevent infinite function-call loops

    def __init__(self, rag_collection=None, api_key: str = ""):
        _key = api_key or config.GEMINI_API_KEY
        if not _key:
            raise ValueError(
                "GEMINI_API_KEY is not set. "
                "Add it to your .env file or set the environment variable."
            )

        genai.configure(api_key=_key)

        self._tools       = _build_gemini_tools(TOOL_DEFINITIONS)
        self._executor    = ToolExecutor(rag_collection=rag_collection)
        self._history: List[Dict] = []   # Gemini-format message history

        # Initialise model
        self._model = genai.GenerativeModel(
            model_name=config.GEMINI_MODEL,
            system_instruction=config.SYSTEM_PROMPT,
            tools=self._tools,
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def chat(self, user_message: str) -> Tuple[str, List[Dict[str, str]]]:
        """
        Send a user message and get the AI's final response.

        Returns:
            (response_text, citations)
            citations = list of {source, page} dicts
        """
        # Add user message to history
        self._history.append({
            "role": "user",
            "parts": [user_message],
        })

        collected_tool_results: List[str] = []
        final_text = ""

        # ── Agentic loop: keep calling tools until LLM gives a text response ─
        for loop_count in range(self.MAX_TOOL_LOOPS):
            response = self._model.generate_content(
                self._history,
                generation_config=genai.GenerationConfig(
                    temperature=0.2,        # keep answers factual
                    max_output_tokens=2048,
                ),
                tool_config=genai.types.ToolConfig(
                    function_calling_config=genai.types.FunctionCallingConfig(
                        mode=genai.types.FunctionCallingConfig.Mode.AUTO,
                    )
                ),
            )

            candidate = response.candidates[0]
            content   = candidate.content

            # Add model response to history
            self._history.append({
                "role":  "model",
                "parts": content.parts,
            })

            # Check if the model wants to call a function
            function_calls = [
                p.function_call
                for p in content.parts
                if hasattr(p, "function_call") and p.function_call.name
            ]

            if not function_calls:
                # No more tool calls — extract final text
                text_parts = [
                    p.text for p in content.parts
                    if hasattr(p, "text") and p.text
                ]
                final_text = "\n".join(text_parts).strip()
                break

            # Execute each function call and feed results back
            tool_response_parts = []
            for fc in function_calls:
                tool_name = fc.name
                tool_args = dict(fc.args)

                print(f"  🔧 Calling tool: {tool_name}({list(tool_args.keys())})")
                result_text = self._executor.execute(tool_name, tool_args)
                collected_tool_results.append(result_text)

                tool_response_parts.append(
                    genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=tool_name,
                            response={"result": result_text},
                        )
                    )
                )

            # Add tool results to history
            self._history.append({
                "role":  "user",
                "parts": tool_response_parts,
            })

        else:
            final_text = (
                "I reached the maximum number of reasoning steps. "
                "Please rephrase your question or contact support directly."
            )

        # Extract citations from all tool results this turn
        citations = _extract_citations(collected_tool_results)

        return final_text, citations

    def clear_history(self) -> None:
        """Reset conversation history."""
        self._history = []

    @property
    def history_length(self) -> int:
        """Number of messages in the current conversation."""
        return len(self._history)
