"""Multi-Agent Small Language Model System."""

__version__ = "0.1.0"
__author__ = "Dharamendra Kumar"
__email__ = "dharmendra.kumar@outlook.com"

from .client import setup_openai_client, get_openai_client
from .config import Config

__all__ = [
    "__version__",
    "__author__", 
    "__email__",
    "setup_openai_client",
    "get_openai_client",
    "Config",
]