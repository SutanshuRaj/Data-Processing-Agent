import json
import logging
from datetime import datetime

from loaders.base import IDocumentLoader
from text_splitter.base import ITextSplitter
from text_preprocessor.base import ITextPreprocessor
from deduplication.pipeline import TextDeduplicationPipeline

logger = logging.getLogger(__name__)

# Minimum character count for a document to be considered valid
MIN_DOC_LENGTH = 10


class Pipeline:
  def __init__(self,
               output_dir: str,
               loader: IDocumentLoader,
               text_splitter: ITextSplitter,
               preprocessor: ITextPreprocessor,
               deduplicator_pipeline: TextDeduplicationPipeline,
               chunk_size: int,
               ):
    self.output_dir = output_dir
    self.loader = loader
    self.text_splitter = text_splitter
    self.preprocessor = preprocessor
    self.deduplicator_pipeline = deduplicator_pipeline
    self.chunk_size = chunk_size

  def _convert_to_json(self, text_list, file_name):
    dict_list = [{"text": doc} for doc in text_list]
    with open(file_name, 'w') as f:
        json.dump(dict_list, f)

  def _get_output_file_path(self):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f"{self.output_dir}/v_chunk_{self.chunk_size}_{timestamp}.json"

  def remove_small_docs(self, docs):
    return [doc for doc in docs if len(doc) > MIN_DOC_LENGTH]

  def preprocess(self):
    logger.info("Loading documents...")
    docs = self.loader.get_documents()
    logger.info(f"Loaded {len(docs)} documents")

    logger.info("Splitting text into chunks...")
    chunks = self.text_splitter.split_text(docs)
    logger.info(f"Created {len(chunks)} chunks")

    logger.info("Preprocessing chunks...")
    chunks = self.preprocessor.preprocess_docs(chunks)

    chunks = self.remove_small_docs(chunks)
    logger.info(f"Filtered to {len(chunks)} chunks after removing small documents")

    logger.info("Running deduplication pipeline...")
    chunks = self.deduplicator_pipeline.process(chunks)
    logger.info(f"Final chunk count after deduplication: {len(chunks)}")

    output_file_path = self._get_output_file_path()
    self._convert_to_json(chunks, output_file_path)
    logger.info(f"Output written to {output_file_path}")
    