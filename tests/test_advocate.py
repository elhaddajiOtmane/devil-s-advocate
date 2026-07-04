import os
import sys
from pathlib import Path

# Add scripts directory to path to allow importing advocate
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import advocate

def test_prompts_configured():
    """Verify that all four devil's advocate prompt styles are defined."""
    assert "strategy" in advocate.PROMPTS
    assert "bias" in advocate.PROMPTS
    assert "premortem" in advocate.PROMPTS
    assert "flip" in advocate.PROMPTS

def test_prompt_formatting():
    """Verify that prompts can be formatted with input text correctly."""
    input_text = "Launching a new product next week"
    for name, template in advocate.PROMPTS.items():
        formatted = template.format(input_text=input_text)
        assert input_text in formatted

def test_system_prompt():
    """Verify system prompt exists and contains crucial instructions."""
    assert advocate.SYSTEM_PROMPT is not None
    assert "Devil's Advocate" in advocate.SYSTEM_PROMPT
    assert "falsifiability" in advocate.SYSTEM_PROMPT.lower()

def test_config_paths():
    """Verify that configuration paths are defined."""
    assert advocate.CONFIG_DIR is not None
    assert advocate.CONFIG_FILE is not None
