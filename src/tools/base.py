"""
Abstract base class for all tool providers.

This module defines the ToolProvider interface that all concrete
tool implementations must follow.
"""

from abc import ABC, abstractmethod
from typing import Dict


class ToolProvider(ABC):
    """Abstract base class for all tool providers."""

    @abstractmethod
    def execute(self, **kwargs) -> Dict:
        """
        Execute the tool with given parameters.

        Args:
            **kwargs: Tool-specific parameters

        Returns:
            Dict containing:
                - result: The tool's output
                - metadata: Execution metadata (tokens, cost, etc.)
        """
        pass

    @abstractmethod
    def get_usage_stats(self) -> Dict:
        """
        Return cumulative usage statistics.

        Returns:
            Dict containing:
                - total_tokens: Total tokens used
                - total_cost: Total cost in USD
                - executions: Number of tool executions
        """
        pass

    @property
    @abstractmethod
    def tool_name(self) -> str:
        """Return the tool identifier string."""
        pass

    @abstractmethod
    def reset_stats(self):
        """Reset usage statistics to zero."""
        pass
