"""Lowercase normalizer."""

from cachebind.etc.normalizers.normalizer import Normalizer


class LowercaseNormalizer(Normalizer):
    """Fold ``text`` to lowercase."""

    def normalize(self, text: str) -> str:
        return text.lower()
