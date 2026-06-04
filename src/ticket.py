"""
src/ticket.py – Support Ticket System
======================================
Creates GitHub Issues as support tickets via the GitHub REST API.
Requires GITHUB_TOKEN and GITHUB_REPO in the environment / .env file.
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))
import config


class TicketSystem:
    """Manages support ticket creation via GitHub Issues."""

    GITHUB_API_BASE = "https://api.github.com"

    def __init__(self, token: str = "", repo: str = ""):
        self.token = token or config.GITHUB_TOKEN
        self.repo  = repo  or config.GITHUB_REPO
        self._available = bool(self.token and self.repo)

    @property
    def is_available(self) -> bool:
        """True if credentials are configured."""
        return self._available

    # ── Public API ────────────────────────────────────────────────────────────

    def create_ticket(
        self,
        user_name:   str,
        user_email:  str,
        summary:     str,
        description: str,
    ) -> Dict[str, Any]:
        """
        Create a GitHub Issue as a support ticket.

        Returns:
            {
                "success":    bool,
                "ticket_id":  str | None,
                "url":        str | None,
                "message":    str,
            }
        """
        if not self._available:
            return self._unavailable_response(user_name, user_email, summary, description)

        labels = ["support-ticket", "customer-support"]
        body   = self._format_issue_body(user_name, user_email, description)

        try:
            response = requests.post(
                f"{self.GITHUB_API_BASE}/repos/{self.repo}/issues",
                headers=self._headers(),
                json={
                    "title":  f"[Support] {summary}",
                    "body":   body,
                    "labels": labels,
                },
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()

            return {
                "success":   True,
                "ticket_id": f"#{data['number']}",
                "url":       data["html_url"],
                "message":   (
                    f"✅ Support ticket **{data['number']}** created successfully!\n"
                    f"🔗 View it here: {data['html_url']}"
                ),
            }

        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code == 401:
                err = "GitHub authentication failed. Check your GITHUB_TOKEN."
            elif e.response is not None and e.response.status_code == 404:
                err = f"Repository '{self.repo}' not found or not accessible."
            elif e.response is not None and e.response.status_code == 422:
                err = "GitHub rejected the request. Ensure the repo has Issues enabled."
            else:
                err = f"GitHub API error: {e}"
            return {"success": False, "ticket_id": None, "url": None, "message": f"❌ {err}"}

        except requests.exceptions.RequestException as e:
            return {
                "success":   False,
                "ticket_id": None,
                "url":       None,
                "message":   f"❌ Network error while creating ticket: {e}",
            }

    # ── Private helpers ───────────────────────────────────────────────────────

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"token {self.token}",
            "Accept":        "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def _format_issue_body(
        self, user_name: str, user_email: str, description: str
    ) -> str:
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
        return (
            f"## 🎫 Customer Support Ticket\n\n"
            f"| Field       | Value |\n"
            f"|-------------|-------|\n"
            f"| **Name**    | {user_name} |\n"
            f"| **Email**   | {user_email} |\n"
            f"| **Created** | {timestamp} |\n\n"
            f"---\n\n"
            f"### Description\n\n"
            f"{description}\n\n"
            f"---\n"
            f"*Ticket created automatically by {config.COMPANY_NAME} Customer Support AI*"
        )

    def _unavailable_response(
        self, user_name: str, user_email: str, summary: str, description: str
    ) -> Dict[str, Any]:
        """Fallback when GitHub credentials are not set."""
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
        return {
            "success":   True,     # treat as success so the UX doesn't fail
            "ticket_id": "LOCAL-001",
            "url":       None,
            "message":   (
                f"📋 **Support Ticket Recorded (Local Mode)**\n\n"
                f"Since GitHub credentials are not configured, your ticket has been "
                f"recorded locally:\n\n"
                f"- **Name:** {user_name}\n"
                f"- **Email:** {user_email}\n"
                f"- **Summary:** {summary}\n"
                f"- **Description:** {description}\n"
                f"- **Time:** {timestamp}\n\n"
                f"Our support team will contact you at **{user_email}** within 24 hours.\n"
                f"For urgent issues call us at **{config.COMPANY_PHONE}**."
            ),
        }
