"""Text tokenizer."""

from abc import ABC, abstractmethod


class Tokenizer(ABC):
    """Split a string into tokens."""

    @abstractmethod
    def tokenize(self, text: str) -> list[str]:
        """Return the tokens in ``text``."""
        ...
