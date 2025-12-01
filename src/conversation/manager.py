"""
Conversation manager for multi-turn conversations.

This module orchestrates conversations between users and model providers,
managing message history, context, and persistence.
"""

import uuid
from datetime import datetime
from typing import List, Dict, Optional
from ..models.base import ModelProvider
from ..storage.base import ConversationStorage


class ConversationManager:
    """
    Manages multi-turn conversations with any model provider.

    Responsibilities:
    - Maintain message history and context
    - Coordinate between model provider and storage
    - Track token usage and costs
    - Auto-save conversations after each turn
    """

    def __init__(
        self,
        model: ModelProvider,
        storage: ConversationStorage,
        conversation_id: Optional[str] = None,
        system_message: Optional[str] = None
    ):
        """
        Initialize conversation manager.

        Args:
            model: ModelProvider instance to use for chat
            storage: ConversationStorage instance for persistence
            conversation_id: Existing conversation ID to load, or None for new
            system_message: System message to set context, or None for default
        """
        self.model = model
        self.storage = storage
        self.conversation_id = conversation_id or str(uuid.uuid4())

        # Initialize messages and metadata
        self.messages: List[Dict[str, str]] = []
        self.metadata = {
            "created_at": datetime.now().isoformat(),
            "model": model.model_name,
            "total_tokens": 0,
            "total_cost": 0.0,
            "message_count": 0
        }

        # Add system message if provided
        if system_message:
            self.messages.append({
                "role": "system",
                "content": system_message
            })

        # Load existing conversation if ID provided
        if conversation_id and storage.exists(conversation_id):
            self._load_from_storage()

    def send_message(self, user_input: str) -> str:
        """
        Send user message and get assistant response.

        Args:
            user_input: User's message text

        Returns:
            Assistant's response text
        """
        # Add user message to history
        self.messages.append({
            "role": "user",
            "content": user_input
        })

        # Get response from model
        response = self.model.chat(self.messages)

        # Add assistant response to history
        self.messages.append({
            "role": "assistant",
            "content": response["content"]
        })

        # Update metadata
        self.metadata["total_tokens"] += response["usage"]["total_tokens"]
        self.metadata["total_cost"] += response.get("cost", 0.0)
        self.metadata["message_count"] = len([m for m in self.messages if m["role"] != "system"])
        self.metadata["last_updated"] = datetime.now().isoformat()

        # Auto-save after each turn
        self.save()

        return response["content"]

    def save(self):
        """Save conversation to storage."""
        data = {
            "conversation_id": self.conversation_id,
            "messages": self.messages,
            "metadata": self.metadata
        }
        self.storage.save(self.conversation_id, data)

    def _load_from_storage(self):
        """Load conversation from storage."""
        data = self.storage.load(self.conversation_id)
        if data:
            self.messages = data.get("messages", [])
            self.metadata = data.get("metadata", {})

    def clear_history(self):
        """
        Clear conversation history.

        Removes all messages except system message (if present).
        Resets token and cost counters.
        """
        system_messages = [m for m in self.messages if m["role"] == "system"]
        self.messages = system_messages
        self.metadata["total_tokens"] = 0
        self.metadata["total_cost"] = 0.0
        self.metadata["message_count"] = 0
        self.save()

    def get_statistics(self) -> Dict:
        """
        Get conversation statistics.

        Returns:
            Dict with conversation stats (tokens, cost, messages, etc.)
        """
        return {
            "conversation_id": self.conversation_id,
            "model": self.metadata.get("model"),
            "created_at": self.metadata.get("created_at"),
            "message_count": self.metadata.get("message_count", 0),
            "total_tokens": self.metadata.get("total_tokens", 0),
            "total_cost": self.metadata.get("total_cost", 0.0),
            "last_updated": self.metadata.get("last_updated")
        }

    def export_messages(self) -> List[Dict[str, str]]:
        """
        Export all messages.

        Returns:
            List of message dicts (role and content)
        """
        return self.messages.copy()

    def export_markdown(self) -> str:
        """
        Export conversation as markdown.

        Returns:
            Markdown-formatted conversation string
        """
        lines = [
            f"# Conversation: {self.conversation_id}",
            f"**Model:** {self.metadata.get('model')}",
            f"**Created:** {self.metadata.get('created_at')}",
            f"**Messages:** {self.metadata.get('message_count', 0)}",
            f"**Tokens:** {self.metadata.get('total_tokens', 0)}",
            f"**Cost:** ${self.metadata.get('total_cost', 0.0):.4f}",
            "",
            "---",
            ""
        ]

        for msg in self.messages:
            role = msg["role"].capitalize()
            content = msg["content"]

            if msg["role"] == "system":
                lines.append(f"**System:** {content}")
            elif msg["role"] == "user":
                lines.append(f"**User:** {content}")
            elif msg["role"] == "assistant":
                lines.append(f"**Assistant:**\n\n{content}")

            lines.append("")

        return "\n".join(lines)

    def get_last_messages(self, n: int = 10) -> List[Dict[str, str]]:
        """
        Get the last N messages (excluding system message).

        Args:
            n: Number of messages to retrieve

        Returns:
            List of most recent message dicts
        """
        non_system_messages = [m for m in self.messages if m["role"] != "system"]
        return non_system_messages[-n:]
