from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod

from ..suites.base import Suite


class Model(ABC):
    name: str = ""

    @abstractmethod
    def answer(self, suite: Suite, case: dict) -> dict | None:
        """Return the parsed answer, or None if the model gave nothing usable."""


class TextModel(Model):
    """A model that takes a prompt and returns text, parsed as JSON."""

    @abstractmethod
    def complete(self, prompt: str) -> str: ...

    def answer(self, suite: Suite, case: dict) -> dict | None:
        return parse_json(self.complete(suite.full_prompt(case)))


def parse_json(text: str) -> dict | None:
    """Pull the first JSON object out of a reply, tolerating code fences."""
    text = re.sub(r"```(?:json)?", "", text)
    start = text.find("{")
    while start != -1:
        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = json.loads(text[start : i + 1])
                    except json.JSONDecodeError:
                        break
                    return obj if isinstance(obj, dict) else None
        start = text.find("{", start + 1)
    return None
