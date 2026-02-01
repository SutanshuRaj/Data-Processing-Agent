#!/usr/bin/env python3
"""
Example script demonstrating basic usage of the LLM training data pipeline.

This script shows how to use the individual components of the pipeline
for loading, splitting, preprocessing, and deduplicating documents.
"""

from loaders import DocumentLoader
from text_splitter import MarkdownSplitter
from text_preprocessor import TextCleaner
from deduplication.strategies import BloomFilterDeduplicator

SUPPORTED_FORMATS = ["md"]


def main():
    # Load documents from the rawdata directory
    loader = DocumentLoader("rawdata", supported_formats=SUPPORTED_FORMATS)
    docs = loader.get_documents()
    print(f"Loaded {len(docs)} documents")

    # Split documents into chunks
    splitter = MarkdownSplitter()
    chunks = splitter.split_text(docs)
    print(f"Split into {len(chunks)} chunks")

    # Preprocess chunks (clean text)
    cleaner = TextCleaner()
    chunks = cleaner.preprocess_docs(chunks)
    print(f"Preprocessed {len(chunks)} chunks")

    # Deduplicate chunks
    deduplicator = BloomFilterDeduplicator()
    chunks = deduplicator.dedup(chunks)
    print(f"After deduplication: {len(chunks)} chunks")

    # Print first 10 chunks as sample
    print("\n--- Sample output (first 10 chunks) ---\n")
    for i, chunk in enumerate(chunks[:10]):
        print(f"[Chunk {i+1}]")
        print(chunk[:200] + "..." if len(chunk) > 200 else chunk)
        print()


if __name__ == "__main__":
    main()
