"""
Model registry for creating and managing model providers.

This module provides a factory pattern for creating model providers
from configuration files, enabling plugin-style architecture.
"""

import os
import yaml
from typing import Dict
from .base import ModelProvider
from .deepseek_speciale import DeepSeekSpecialeProvider


class ModelRegistry:
    """
    Factory for creating and managing model providers.

    The registry loads model configurations from a YAML file and
    creates provider instances on demand.
    """

    def __init__(self, config_path: str):
        """
        Initialize model registry from configuration file.

        Args:
            config_path: Path to models.yaml configuration file
        """
        self.config_path = config_path
        self._config = self._load_config()
        self._providers: Dict[str, ModelProvider] = {}

    def _load_config(self) -> Dict:
        """Load configuration from YAML file."""
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def get(self, name: str) -> ModelProvider:
        """
        Get or create a model provider by name.

        Args:
            name: Model identifier from configuration

        Returns:
            ModelProvider instance

        Raises:
            ValueError: If model name not found in configuration
        """
        # Return cached instance if exists
        if name in self._providers:
            return self._providers[name]

        # Get model config
        if name not in self._config.get('models', {}):
            raise ValueError(
                f"Model '{name}' not found in configuration. "
                f"Available models: {list(self._config.get('models', {}).keys())}"
            )

        model_config = self._config['models'][name]

        # Create provider based on provider type
        provider_type = model_config.get('provider')

        if provider_type == 'deepseek_speciale':
            provider = self._create_deepseek_speciale(model_config)
        else:
            raise ValueError(f"Unknown provider type: {provider_type}")

        # Cache and return
        self._providers[name] = provider
        return provider

    def _create_deepseek_speciale(self, config: Dict) -> DeepSeekSpecialeProvider:
        """Create DeepSeek Speciale provider from configuration."""
        # Get API key from environment
        api_key = os.getenv('DEEPSEEK_API_KEY')
        if not api_key:
            raise ValueError(
                "DEEPSEEK_API_KEY environment variable not set. "
                "Run scripts/setup_api_key.py to configure."
            )

        # Extract provider-specific config
        provider_kwargs = {
            'model_name': config.get('model_name', 'deepseek-chat'),
            'timeout': config.get('timeout', 300),  # Default 5 minutes
            'max_tokens': config.get('max_tokens'),
            'temperature': config.get('temperature'),
        }

        # Remove None values
        provider_kwargs = {k: v for k, v in provider_kwargs.items() if v is not None}

        return DeepSeekSpecialeProvider(api_key=api_key, **provider_kwargs)

    def list_models(self) -> list:
        """Return list of available model names."""
        return list(self._config.get('models', {}).keys())

    def get_model_info(self, name: str) -> Dict:
        """Get configuration information for a model."""
        if name not in self._config.get('models', {}):
            raise ValueError(f"Model '{name}' not found in configuration")
        return self._config['models'][name]
