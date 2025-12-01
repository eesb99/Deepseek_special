"""
JSON file-based storage implementation.

Simple, human-readable storage backend using JSON files.
One file per conversation for easy inspection and version control.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional
from .base import ConversationStorage


class JSONStorage(ConversationStorage):
    """
    JSON file-based conversation storage.

    Features:
    - Human-readable format
    - One file per conversation
    - Git-friendly (easy to see changes)
    - No setup required
    """

    def __init__(self, base_path: str):
        """
        Initialize JSON storage.

        Args:
            base_path: Directory path for storing conversation files
        """
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_file_path(self, conversation_id: str) -> Path:
        """Get file path for a conversation ID."""
        return self.base_path / f"{conversation_id}.json"

    def save(self, conversation_id: str, data: Dict):
        """Save conversation to JSON file."""
        file_path = self._get_file_path(conversation_id)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load(self, conversation_id: str) -> Optional[Dict]:
        """Load conversation from JSON file."""
        file_path = self._get_file_path(conversation_id)

        if not file_path.exists():
            return None

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading conversation {conversation_id}: {e}")
            return None

    def list_all(self) -> List[str]:
        """List all conversation IDs."""
        if not self.base_path.exists():
            return []

        conversation_ids = []
        for file_path in self.base_path.glob("*.json"):
            conversation_ids.append(file_path.stem)

        # Sort by modification time (most recent first)
        conversation_ids.sort(
            key=lambda cid: self._get_file_path(cid).stat().st_mtime,
            reverse=True
        )

        return conversation_ids

    def delete(self, conversation_id: str):
        """Delete a conversation file."""
        file_path = self._get_file_path(conversation_id)

        if file_path.exists():
            file_path.unlink()

    def exists(self, conversation_id: str) -> bool:
        """Check if conversation file exists."""
        return self._get_file_path(conversation_id).exists()

    def get_summary(self, conversation_id: str) -> Optional[Dict]:
        """
        Get conversation summary without loading full messages.

        Returns:
            Dict with metadata only (created_at, message_count, etc.)
        """
        data = self.load(conversation_id)
        if not data:
            return None

        return {
            "conversation_id": conversation_id,
            "created_at": data.get("metadata", {}).get("created_at"),
            "model": data.get("metadata", {}).get("model"),
            "message_count": len(data.get("messages", [])),
            "total_tokens": data.get("metadata", {}).get("total_tokens", 0),
            "total_cost": data.get("metadata", {}).get("total_cost", 0.0)
        }

    def list_summaries(self) -> List[Dict]:
        """Get summaries of all conversations."""
        summaries = []
        for conversation_id in self.list_all():
            summary = self.get_summary(conversation_id)
            if summary:
                summaries.append(summary)
        return summaries
