import re
from strip_markdown import strip_markdown
from tqdm import tqdm
from .base import ITextPreprocessor

class TextCleaner(ITextPreprocessor):
    """
    Text preprocessing that cleans and normalizes text for LLM training.

    Operations:
    - Strip markdown formatting
    - Normalize whitespace
    - Remove unwanted punctuation patterns
    - Limit repeated characters
    """

    def __init__(self):
        """Initialize the text cleaner with default settings."""
        self.unwanted_patterns: list[str] = [" ``` "]

    def _limit_repeated_chars(self, text: str, max_repetitions: int = 3) -> str:
        """
        Limit consecutive repeated characters to a specified maximum count.

        Args:
            text (str): Input text to process.
            max_repetitions (int, optional): Maximum allowed repetitions. Defaults to 3.

        Returns:
            str: Text with limited repeated characters.
        """
        pattern = rf'(.)\1{{{max_repetitions},}}'
        return re.sub(pattern, lambda match: match.group(1) * max_repetitions, text)

    def _remove_unwanted_punctuation(self, text: str) -> str:
        """
        Remove specified unwanted punctuation from the text.

        Args:
            text (str): Input text to process.

        Returns:
            str: Text without the unwanted punctuation.
        """
        for punct in self.unwanted_patterns:
            text = text.replace(punct, "")
        return text

    def _clean_text(self, text: str) -> str:
        """
        Clean the input text by removing markdown, extra spaces, unwanted punctuation, and limiting repeated characters.

        Args:
            text (str): Input text to clean.

        Returns:
            str: Cleaned text.
        """
        # Step 1: Strip markdown formatting
        text = strip_markdown(text)
        # Step 2: Normalize whitespace (remove extra spaces, tabs, and newlines)
        text = re.sub(r'\s+', ' ', text).strip()
        # Step 3: Remove unwanted punctuation
        text = self._remove_unwanted_punctuation(text)
        # Step 4: Limit repeated characters
        return self._limit_repeated_chars(text)

    def preprocess_docs(self, documents: list[str]) -> list[str]:
        """
        Preprocess a list of document strings by cleaning each one.

        Args:
            documents (list[str]): List of document strings to preprocess.

        Returns:
            list[str]: List of cleaned document strings.
        """
        return [self._clean_text(doc) for doc in tqdm(documents)]

    