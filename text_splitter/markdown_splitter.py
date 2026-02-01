from langchain_text_splitters import RecursiveCharacterTextSplitter
from transformers import AutoTokenizer
from dotenv import load_dotenv
import os
from typing import List
from .base import ITextSplitter

# Load environment variables from a .env file
load_dotenv()

class MarkdownSplitter(ITextSplitter):
    """
    Splits markdown text into smaller chunks using a recursive character splitter
    with a Hugging Face tokenizer.

    Uses markdown-aware separators (headers, paragraphs) to split at natural
    boundaries while respecting token limits.
    """

    SEPARATORS = [
        "#", "##", "###", "####", "\n\n", "\n", ".", " ", ""
    ]
    DEFAULT_MODEL_ID = "meta-llama/Meta-Llama-3-8B"

    def __init__(self, model_id: str = DEFAULT_MODEL_ID, chunk_size: int = 2048, chunk_overlap: int = 30):
        """
        Initialize the MarkdownSplitter.

        Args:
            model_id (str): The ID of the tokenizer model to use.
            chunk_size (int): The maximum size of each text chunk.
            chunk_overlap (int): The number of overlapping characters between chunks.
        """
        self.tokenizer = self.create_tokenizer(model_id)
        self.text_splitter = self.initialize_splitter(chunk_size, chunk_overlap)

    def create_tokenizer(self, model_id: str) -> AutoTokenizer:
        """
        Loads and returns a tokenizer for the specified model ID.

        Args:
            model_id (str): The ID of the model to load the tokenizer from.

        Returns:
            AutoTokenizer: The loaded tokenizer instance.
        """
        access_token = self._get_huggingface_access_token()
        return AutoTokenizer.from_pretrained(model_id, token=access_token)

    def initialize_splitter(self, chunk_size: int, chunk_overlap: int) -> RecursiveCharacterTextSplitter:
        """
        Initializes and returns a RecursiveCharacterTextSplitter configured with the tokenizer.

        Args:
            chunk_size (int): Maximum chunk size for the text splitter.
            chunk_overlap (int): Number of overlapping characters between chunks.

        Returns:
            RecursiveCharacterTextSplitter: Configured text splitter.
        """
        splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
            tokenizer=self.tokenizer,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        splitter._separators = self.SEPARATORS
        return splitter

    def split_text(self, documents: List[str]) -> List[str]:
        """
        Splits a list of documents into smaller chunks using the text splitter.

        Args:
            documents (List[str]): A list of text documents to split.

        Returns:
            List[str]: A list of text chunks resulting from the split operation.
        """
        return [chunk for doc in documents for chunk in self.text_splitter.split_text(doc)]

    @staticmethod
    def _get_huggingface_access_token() -> str | None:
        """
        Retrieves the Hugging Face access token from environment variables.

        Returns:
            The Hugging Face access token, or None if not set.
        """
        token = os.environ.get("HUGGINGFACE_ACCESS_TOKEN", "").strip()
        return token if token else None

    