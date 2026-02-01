from .base import IDeduplicationStrategy


class MinHashDeduplicator(IDeduplicationStrategy):
    """
    MinHash-based deduplication using Locality Sensitive Hashing (LSH).

    This implementation is not yet complete. Consider using BloomFilterDeduplicator
    as an alternative for production use.
    """

    def __init__(self):
        raise NotImplementedError(
            "MinHashDeduplicator is not yet implemented. "
            "Please use BloomFilterDeduplicator instead."
        )

    def dedup(self, text_list: list[str]) -> list[str]:
        raise NotImplementedError("MinHash deduplication is not yet implemented.")

