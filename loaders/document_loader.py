from typing import List, Optional, Callable
from .base import IDocumentLoader
from .format_handlers import load_markdown_documents, load_parquet_documents, load_pdf_documents


# List of supported document formats
SUPPORTED_FORMATS: List[str] = ["parquet", "md", "pdf"]


# Mapping file extensions to their respective loader functions
LOADER_FUNCTIONS: dict[str, Callable[[str], List[str]]] = {
    "parquet": load_parquet_documents,
    "md": load_markdown_documents,
    "pdf": load_pdf_documents,
}


class DocumentLoader(IDocumentLoader):
    def __init__(self, input_dir: str, supported_formats: Optional[List[str]] = None) -> None:
        """
        Initialize the DocumentLoader with an input directory and an optional list of supported formats.
        If supported formats are not provided, the default SUPPORTED_FORMATS is used.

        Args:
            input_dir (str): Directory where documents are stored.
            supported_formats (Optional[List[str]]): File formats to load. Defaults to SUPPORTED_FORMATS.
        """
        self.input_dir = input_dir
        self.supported_formats = self._validate_supported_formats(supported_formats or SUPPORTED_FORMATS)

    def _validate_supported_formats(self, formats: List[str]) -> List[str]:
        """
        Validate that all formats are supported. Raise an exception for unsupported formats.

        Args:
            formats (List[str]): List of formats to validate.

        Returns:
            List[str]: Validated list of supported formats.
        """
        for ext in formats:
            if ext not in SUPPORTED_FORMATS:
                raise ValueError(f"Format '{ext}' is not supported.")
        return formats

    def get_documents(self) -> List[str]:
        """
        Load documents from the input directory based on supported formats.

        Returns:
            List[str]: A list of loaded documents.
        """
        documents: List[str] = []
        for ext in self.supported_formats:
            loader = LOADER_FUNCTIONS.get(ext)
            if loader:
                documents.extend(loader(self.input_dir))
        return documents


    