"""Whitespace tokenizer."""

from cachebind.etc.tokenizers.tokenizer import Tokenizer


class WhitespaceTokenizer(Tokenizer):
    """Split ``text`` on whitespace."""

    def tokenize(self, text: str) -> list[str]:
        return text.split()
