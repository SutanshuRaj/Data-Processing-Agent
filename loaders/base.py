from abc import ABC, abstractmethod
from typing import List, Optional

class IDocumentLoader(ABC):
    """
    Interface for a Document Loader.
    Defines the structure that any document loader class should implement.
    """

    @abstractmethod
    def __init__(self, input_dir: str, supported_formats: Optional[List[str]] = None) -> None:
        """
        Initialize the DocumentLoader with an input directory and an optional list of supported formats.

        Args:
            input_dir (str): Directory where documents are stored.
            supported_formats (Optional[List[str]]): File formats to load.
        """
        pass

    @abstractmethod
    def get_documents(self) -> List[str]:
        """
        Load documents from the input directory based on supported formats.

        Returns:
            List[str]: A list of loaded documents.
        """
        pass
