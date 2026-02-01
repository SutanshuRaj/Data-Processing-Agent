from abc import ABC, abstractmethod
from typing import List

class ITextPreprocessor(ABC):
    """
    Abstract base class (interface) for a text preprocessor.
    Defines the required methods that any preprocessor class must implement.
    """

    @abstractmethod
    def preprocess_docs(self, documents: List[str]) -> List[str]:
        """
        Preprocess a list of document strings.

        Args:
            documents (List[str]): List of document strings to preprocess.

        Returns:
            List[str]: List of cleaned document strings.
        """
        pass
    
    @abstractmethod
    def _clean_text(self, text: str) -> str:
        """
        Clean the input text string.

        Args:
            text (str): Input text to clean.

        Returns:
            str: Cleaned text string.
        """
        pass
    
    @abstractmethod
    def _limit_repeated_chars(self, text: str, max_repetitions: int = 3) -> str:
        """
        Limit consecutive repeated characters to a specified maximum count.

        Args:
            text (str): Input text to process.
            max_repetitions (int, optional): Maximum allowed repetitions. Defaults to 3.

        Returns:
            str: Text with limited repeated characters.
        """
        pass

    @abstractmethod
    def _remove_unwanted_punctuation(self, text: str) -> str:
        """
        Remove specified unwanted punctuation from the text.

        Args:
            text (str): Input text to process.

        Returns:
            str: Text without the unwanted punctuation.
        """
        pass
