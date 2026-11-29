"""Text normalizer."""

from abc import ABC, abstractmethod


class Normalizer(ABC):
    """Rewrite a string before it is tokenized or stored."""

    @abstractmethod
    def normalize(self, text: str) -> str:
        """Return the normalized form of ``text``."""
        ...
