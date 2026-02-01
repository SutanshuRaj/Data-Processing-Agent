from abc import ABC, abstractmethod
from typing import List

class ITextSplitter(ABC):
    """
    Interface for text splitters. Defines the methods required for splitting text into chunks.
    """

    @abstractmethod
    def __init__(self, model_id: str, chunk_size: int, chunk_overlap: int):
        """
        Initializes the text splitter with the model ID, chunk size, and chunk overlap.

        Args:
            model_id (str): The ID of the tokenizer model to use.
            chunk_size (int): Maximum size of each text chunk.
            chunk_overlap (int): Number of overlapping characters between chunks.
        """
        pass

    @abstractmethod
    def split_text(self, documents: List[str]) -> List[str]:
        """
        Splits a list of documents into smaller chunks.

        Args:
            documents (List[str]): A list of text documents to split.

        Returns:
            List[str]: A list of text chunks resulting from the split operation.
        """
        pass
