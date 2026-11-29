"""No-op tokenizer."""

from cachebind.etc.tokenizers.tokenizer import Tokenizer


class NoopTokenizer(Tokenizer):
    """Return ``text`` as a single token."""

    def tokenize(self, text: str) -> list[str]:
        return [text]
