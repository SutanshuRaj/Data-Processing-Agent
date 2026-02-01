from abc import ABC, abstractmethod
from typing import List


class IDeduplicationStrategy(ABC):
    """
    Interface for deduplication strategies.

    Implementations should provide a method to remove duplicate texts
    from a list based on their specific algorithm.
    """

    @abstractmethod
    def dedup(self, text_list: List[str]) -> List[str]:
        """
        Remove duplicate texts from a list.

        Args:
            text_list: List of texts to deduplicate.

        Returns:
            List of deduplicated texts.
        """
        pass