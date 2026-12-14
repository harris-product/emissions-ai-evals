from __future__ import annotations

from abc import ABC, abstractmethod

from ..data import load_jsonl


class Suite(ABC):
    """One family of tasks.

    A suite owns its cases, the prompt a model sees, the answer format it
    expects, a simple heuristic baseline and the scoring rules.
    """

    name: str = ""
    description: str = ""
    answer_format: str = ""

    def __init__(self, cases: list[dict] | None = None):
        self.cases = cases if cases is not None else load_jsonl(self.name)

    @abstractmethod
    def prompt(self, case: dict) -> str: ...

    @abstractmethod
    def baseline(self, case: dict) -> dict: ...

    @abstractmethod
    def score(self, case: dict, answer: dict | None) -> dict:
        """Return at least {"pass": bool} plus any per-case detail."""

    @abstractmethod
    def summarise(self, results: list[dict]) -> dict: ...

    def full_prompt(self, case: dict) -> str:
        return (
            f"{self.prompt(case)}\n\n"
            f"Reply with JSON only, no other text, in this format:\n{self.answer_format}"
        )
