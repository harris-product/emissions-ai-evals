"""Run the evals against a Claude model. Needs ANTHROPIC_API_KEY."""

from __future__ import annotations

import os

from .base import TextModel

SYSTEM = (
    "You are being evaluated on emissions accounting tasks. Follow the instructions "
    "exactly and reply with the JSON object requested and nothing else."
)


class AnthropicModel(TextModel):
    def __init__(self, model: str, max_tokens: int = 1024):
        try:
            import anthropic
        except ImportError as e:  # pragma: no cover
            raise SystemExit("pip install 'emissions-ai-evals[anthropic]' first") from e
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("Set ANTHROPIC_API_KEY to run against Claude")
        self.client = anthropic.Anthropic()
        self.name = model
        self.max_tokens = max_tokens

    def complete(self, prompt: str) -> str:
        msg = self.client.messages.create(
            model=self.name,
            max_tokens=self.max_tokens,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in msg.content if block.type == "text")
