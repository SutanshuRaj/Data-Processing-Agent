import json
import logging
import os
import shutil
import subprocess
import uuid
from pathlib import Path
from random import shuffle

import nltk
from nltk.tokenize import word_tokenize

from .base import IDeduplicationStrategy

logger = logging.getLogger(__name__)

# Default path to the Bloom filter deduplication tool
DEFAULT_TOOL_DIR = "tools/bloom_filter"

# Lazy initialization flag for NLTK data
_nltk_initialized = False


def _ensure_nltk_data():
    """Download NLTK data only when needed."""
    global _nltk_initialized
    if not _nltk_initialized:
        nltk.download('punkt_tab', quiet=True)
        _nltk_initialized = True


def _get_unique_word_count_percentile(texts: list[str], percentile: float = 0.8) -> int:
    """
    Calculate a percentile of unique word counts from a sample of texts.

    Args:
        texts: List of text strings to analyze.
        percentile: The percentile to calculate (0.0 to 1.0).

    Returns:
        The word count at the specified percentile.
    """
    _ensure_nltk_data()

    shuffle(texts)
    sample_size = min(1000, len(texts))
    sample = texts[:sample_size]

    word_counts = sorted(
        len(set(word_tokenize(text))) for text in sample
    )

    return word_counts[int(percentile * sample_size)]


class BloomFilterDeduplicator(IDeduplicationStrategy):
    """
    Deduplication strategy using Bloom filters for efficient n-gram matching.

    This uses an external Rust-based tool for high-performance deduplication.
    """

    def __init__(self, tool_dir: str = DEFAULT_TOOL_DIR):
        self.tool_dir = Path(tool_dir).resolve()
        if not self.tool_dir.exists():
            raise FileNotFoundError(f"Bloom filter tool directory not found: {self.tool_dir}")

    def _convert_to_jsonl(self, text_list: list[str], file_path: Path) -> None:
        with open(file_path, 'w') as f:
            for text in text_list:
                json_line = json.dumps({"text": text})
                f.write(json_line + '\n')

    def _extract_from_jsonl(self, filepath: Path) -> list[str]:
        text_list = []
        with open(filepath, "r") as f:
            for line in f:
                text_dict = json.loads(line)
                text_list.append(text_dict["text"])
        return text_list

    def _estimate_ngram_count(self, text_list: list[str]) -> int:
        """Estimate the expected number of n-grams for Bloom filter sizing."""
        unique_word_count = _get_unique_word_count_percentile(text_list)
        return len(text_list) * unique_word_count * unique_word_count

    def _run_deduplication(self, input_dir: Path, output_dir: Path, expected_ngrams: int) -> None:
        """Run the Rust-based Bloom filter deduplication tool."""
        command = [
            "cargo", "run", "--release", "bff",
            "--inputs", str(input_dir),
            "--output-directory", str(output_dir),
            "--expected-ngram-count", str(expected_ngrams),
            "--fp-rate", "0.01",
            "--min-ngram-size", "4",
            "--max-ngram-size", "55",
            "--filtering-threshold", "0.8",
            "--remove-type", "both"
        ]

        result = subprocess.run(
            command,
            cwd=self.tool_dir,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            logger.error(f"Bloom filter deduplication failed: {result.stderr}")
            raise RuntimeError(f"Bloom filter deduplication failed with exit code {result.returncode}")

    def dedup(self, text_list: list[str]) -> list[str]:
        """
        Remove duplicate texts using Bloom filter-based n-gram matching.

        Args:
            text_list: List of texts to deduplicate.

        Returns:
            Deduplicated list of texts.
        """
        if not text_list:
            return []

        expected_ngrams = self._estimate_ngram_count(text_list)

        tmp_dir = Path(os.getcwd()) / str(uuid.uuid4())
        input_dir = tmp_dir / "input"
        output_dir = tmp_dir / "output"

        input_dir.mkdir(parents=True, exist_ok=True)
        output_dir.mkdir(parents=True, exist_ok=True)

        jsonl_file_name = f"{uuid.uuid4()}.jsonl"

        try:
            jsonl_file_path = input_dir / jsonl_file_name
            self._convert_to_jsonl(text_list, jsonl_file_path)

            logger.info(f"Running Bloom filter deduplication on {len(text_list)} texts...")
            self._run_deduplication(input_dir, output_dir, expected_ngrams)

            target_jsonl_file = output_dir / jsonl_file_name
            if not target_jsonl_file.exists():
                raise FileNotFoundError(f"Expected output file not found: {target_jsonl_file}")

            deduplicated = self._extract_from_jsonl(target_jsonl_file)
            logger.info(f"Deduplication complete: {len(text_list)} -> {len(deduplicated)} texts")

            return deduplicated

        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

