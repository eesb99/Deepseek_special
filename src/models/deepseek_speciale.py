"""
DeepSeek V3.2-Speciale model provider implementation.

This provider connects to the DeepSeek V3.2-Speciale API endpoint,
which is optimized for advanced reasoning tasks.

Note: This endpoint expires on Dec 15, 2025, 15:59 UTC.
"""

from typing import Dict, List
from openai import OpenAI, APITimeoutError
from .base import ModelProvider


class DeepSeekSpecialeProvider(ModelProvider):
    """
    DeepSeek V3.2-Speciale provider.

    Features:
    - Advanced reasoning optimized
    - No tool calling support
    - Expires: Dec 15, 2025, 15:59 UTC

    Pricing (same as V3.2):
    - Input: $0.55 per 1M tokens
    - Output: $2.19 per 1M tokens
    """

    # Cost per million tokens
    COST_PER_1M_INPUT = 0.55
    COST_PER_1M_OUTPUT = 2.19

    def __init__(self, api_key: str, model_name: str = "deepseek-chat", timeout: int = 300, **kwargs):
        """
        Initialize DeepSeek Speciale provider.

        Args:
            api_key: DeepSeek API key
            model_name: Model identifier (default: "deepseek-chat")
            timeout: Request timeout in seconds (default: 300 = 5 minutes)
            **kwargs: Additional configuration (max_tokens, temperature, etc.)
        """
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com/v3.2_speciale_expires_on_20251215",
            timeout=timeout
        )
        self._model_name = model_name
        self._timeout = timeout
        self._config = kwargs

        # Usage tracking
        self._total_tokens = 0
        self._total_cost = 0.0
        self._request_count = 0

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> Dict:
        """
        Send messages to DeepSeek Speciale and get response.

        Args:
            messages: List of message dicts with 'role' and 'content'
            **kwargs: Override default config (temperature, max_tokens, etc.)

        Returns:
            Dict with content, usage, and model information

        Raises:
            APITimeoutError: If request exceeds timeout
        """
        # Merge default config with call-specific kwargs
        api_kwargs = {**self._config, **kwargs}

        # V3.2-Speciale requires thinking mode to be enabled
        # Enable it via extra_body if not already specified
        if 'extra_body' not in api_kwargs:
            api_kwargs['extra_body'] = {"thinking": {"type": "enabled"}}

        try:
            # Make API call with timeout
            response = self.client.chat.completions.create(
                model=self._model_name,
                messages=messages,
                **api_kwargs
            )

            # Extract response data
            content = response.choices[0].message.content
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }

            # Calculate cost
            cost = self._calculate_cost(usage)

            # Update cumulative statistics
            self._total_tokens += usage["total_tokens"]
            self._total_cost += cost
            self._request_count += 1

            return {
                "content": content,
                "usage": usage,
                "cost": cost,
                "model": response.model
            }

        except APITimeoutError as e:
            raise APITimeoutError(
                f"Request timed out after {self._timeout} seconds. "
                "Try asking a simpler question or increase timeout in config."
            ) from e

    def _calculate_cost(self, usage: Dict) -> float:
        """Calculate cost in USD based on token usage."""
        input_cost = (usage["prompt_tokens"] / 1_000_000) * self.COST_PER_1M_INPUT
        output_cost = (usage["completion_tokens"] / 1_000_000) * self.COST_PER_1M_OUTPUT
        return input_cost + output_cost

    def get_usage_stats(self) -> Dict:
        """Return cumulative usage statistics."""
        return {
            "total_tokens": self._total_tokens,
            "total_cost": self._total_cost,
            "requests": self._request_count
        }

    @property
    def model_name(self) -> str:
        """Return model identifier."""
        return self._model_name

    @property
    def supports_streaming(self) -> bool:
        """DeepSeek Speciale supports streaming (Phase 2 feature)."""
        return True

    def reset_stats(self):
        """Reset usage statistics to zero."""
        self._total_tokens = 0
        self._total_cost = 0.0
        self._request_count = 0
