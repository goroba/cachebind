"""No-op normalizer."""

from cachebind.etc.normalizers.normalizer import Normalizer


class NoopNormalizer(Normalizer):
    """Return ``text`` unchanged."""

    def normalize(self, text: str) -> str:
        return text
