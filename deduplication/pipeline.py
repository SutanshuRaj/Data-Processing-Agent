import logging
from abc import ABC, abstractmethod
from typing import List, Dict

from spacy.lang.en import English
from tqdm import tqdm

from .strategies import BloomFilterDeduplicator, MinHashDeduplicator

logger = logging.getLogger(__name__)


def create_deduplicator(algorithm: str):
    """Factory function to create deduplicator instances."""
    if algorithm in ("bloom_filter", "bff"):  # bff kept for backwards compatibility
        return BloomFilterDeduplicator()
    elif algorithm == "minhash":
        return MinHashDeduplicator()
    else:
        raise ValueError(f"Unknown algorithm: '{algorithm}'. Supported: 'bloom_filter', 'minhash'")


class DeduplicationStep(ABC):
    def __init__(self, algorithm: str):
        self.algorithm = create_deduplicator(algorithm)

    @abstractmethod
    def process(self, chunks: List[str]) -> List[str]:
        pass


class LinewiseDeduplicationStep(DeduplicationStep):
    def __init__(self, algorithm: str):
        super().__init__(algorithm)
        self.nlp = English()
        self.nlp.add_pipe("sentencizer")

    def sentence_tokenize(self, text: str) -> List[str]:
        doc = self.nlp(text)
        return [sent.text for sent in doc.sents]

    def process(self, chunks: List[str]) -> List[str]:
        deduped_chunks = []
        for chunk in tqdm(chunks, desc="Linewise deduplication"):
            sentences = self.sentence_tokenize(chunk)
            deduped_sentences = self.algorithm.dedup(sentences)
            deduped_chunk = "".join(deduped_sentences)
            deduped_chunks.append(deduped_chunk)

        return deduped_chunks


class ChunkwiseDeduplicationStep(DeduplicationStep):
    def process(self, chunks: List[str]) -> List[str]:
        return self.algorithm.dedup(chunks)


DEDUPLICATION_STEPS = {
    "linewise": LinewiseDeduplicationStep,
    "chunkwise": ChunkwiseDeduplicationStep
}


class TextDeduplicationPipeline:
    def __init__(self, deduplication_steps: List[Dict[str, str]]):
        self.steps: List[DeduplicationStep] = []

        for step in deduplication_steps:
            step_type = step["type"].lower().strip()
            algorithm = step["algorithm"].lower().strip()

            if step_type not in DEDUPLICATION_STEPS:
                raise ValueError(
                    f"Unknown deduplication step: '{step_type}'. "
                    f"Supported: {list(DEDUPLICATION_STEPS.keys())}"
                )

            logger.info(f"Adding deduplication step: {step_type} with algorithm: {algorithm}")
            self.steps.append(DEDUPLICATION_STEPS[step_type](algorithm))

    def process(self, chunks: List[str]) -> List[str]:
        for step in self.steps:
            chunks = step.process(chunks)
        return chunks