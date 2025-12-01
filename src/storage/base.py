"""
Abstract base class for conversation storage implementations.

This module defines the ConversationStorage interface that all
storage backends must implement, enabling swappable persistence layers.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class ConversationStorage(ABC):
    """Abstract interface for conversation persistence."""

    @abstractmethod
    def save(self, conversation_id: str, data: Dict):
        """
        Save conversation data.

        Args:
            conversation_id: Unique identifier for the conversation
            data: Conversation data including messages and metadata
        """
        pass

    @abstractmethod
    def load(self, conversation_id: str) -> Optional[Dict]:
        """
        Load conversation by ID.

        Args:
            conversation_id: Unique identifier for the conversation

        Returns:
            Conversation data dict, or None if not found
        """
        pass

    @abstractmethod
    def list_all(self) -> List[str]:
        """
        List all conversation IDs.

        Returns:
            List of conversation ID strings
        """
        pass

    @abstractmethod
    def delete(self, conversation_id: str):
        """
        Delete a conversation.

        Args:
            conversation_id: Unique identifier for the conversation
        """
        pass

    @abstractmethod
    def exists(self, conversation_id: str) -> bool:
        """
        Check if conversation exists.

        Args:
            conversation_id: Unique identifier for the conversation

        Returns:
            True if conversation exists, False otherwise
        """
        pass
