"""Basic tests for the multi-agent SLM framework."""

import pytest
from multi_agent_slm import __version__


def test_version():
    """Test that version is defined."""
    assert __version__ == "0.1.0"


def test_imports():
    """Test that basic imports work."""
    # TODO: Add more import tests as modules are implemented
    from multi_agent_slm import __version__, __author__, __email__
    
    assert __version__ == "0.1.0"
    assert __author__ == "Your Name"
    assert __email__ == "your.email@example.com"
