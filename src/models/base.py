"""
Abstract base class for all model providers.

This module defines the ModelProvider interface that all concrete
model implementations must follow. This enables a plugin architecture
where models can be swapped without changing application code.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class ModelProvider(ABC):
    """Abstract base class for all model providers."""

    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> Dict:
        """
        Send messages to the model and get a response.

        Args:
            messages: List of message dicts with 'role' and 'content' keys
            **kwargs: Additional model-specific parameters

        Returns:
            Dict containing:
                - content: The assistant's response text
                - usage: Token usage statistics
                - model: Model identifier used
        """
        pass

    @abstractmethod
    def get_usage_stats(self) -> Dict:
        """
        Return cumulative token usage and cost statistics.

        Returns:
            Dict containing:
                - total_tokens: Total tokens used
                - total_cost: Total cost in USD
                - requests: Number of API requests made
        """
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the model identifier string."""
        pass

    @property
    @abstractmethod
    def supports_streaming(self) -> bool:
        """Return whether this provider supports streaming responses."""
        pass

    @abstractmethod
    def reset_stats(self):
        """Reset usage statistics to zero."""
        pass
