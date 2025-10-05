"""Configuration management for multi-agent SLM system."""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel


class OpenAIConfig(BaseModel):
    """OpenAI configuration."""
    base_url: str
    api_key: str
    model: str


class Config(BaseModel):
    """Main configuration class."""
    openai: OpenAIConfig

    @classmethod
    def from_yaml(cls, config_path: str) -> "Config":
        """Load configuration from YAML file."""
        with open(config_path, 'r') as f:
            config_data = yaml.safe_load(f)
        return cls(**config_data)

    def to_yaml(self, output_path: str) -> None:
        """Save configuration to YAML file."""
        with open(output_path, 'w') as f:
            yaml.dump(self.model_dump(), f, default_flow_style=False)
