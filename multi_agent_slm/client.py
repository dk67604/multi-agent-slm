"""OpenAI client setup for multi-agent SLM system."""

import yaml
from pathlib import Path
from openai import AsyncOpenAI
from agents import set_default_openai_client, set_tracing_disabled, set_default_openai_api
from .config import Config


def setup_openai_client(config_path: str = "config.yaml") -> AsyncOpenAI:
    """Setup OpenAI client with custom configuration.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configured AsyncOpenAI client
    """
    
    # Disable tracing since we're using custom endpoint
    set_tracing_disabled(True)
    
    # Set OpenAI API to use chat completions instead of responses
    set_default_openai_api("chat_completions")
    
    # Load configuration
    config = Config.from_yaml(config_path)
    
    # Create custom client pointing to VLLM server
    custom_client = AsyncOpenAI(
        base_url=config.openai.base_url,
        api_key=config.openai.api_key
    )
    
    # Set as default client for openai-agents
    set_default_openai_client(custom_client)
    
    return custom_client


def get_openai_client() -> AsyncOpenAI:
    """Get the configured OpenAI client."""
    return AsyncOpenAI()
