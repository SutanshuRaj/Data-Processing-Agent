import argparse
import json
import logging
import os
import sys

from pipeline import Pipeline
from loaders import DocumentLoader
from text_splitter import MarkdownSplitter
from text_preprocessor import TextCleaner
from deduplication.pipeline import TextDeduplicationPipeline

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def parse_dedup_steps(dedup_steps_str: str) -> list[dict]:
    """
    Parse deduplication steps from string format.

    Accepts either:
    - JSON array: '[{"type": "linewise", "algorithm": "bff"}]'
    - Simple format: 'linewise:bff, chunkwise:bff'
    """
    dedup_steps_str = dedup_steps_str.strip()

    if not dedup_steps_str or dedup_steps_str == "[]":
        return []

    # Try JSON parsing first
    if dedup_steps_str.startswith('['):
        try:
            return json.loads(dedup_steps_str)
        except json.JSONDecodeError:
            pass

    # Fall back to simple format: "linewise:bff, chunkwise:bff"
    steps = []
    for step in dedup_steps_str.split(","):
        step = step.strip()
        if not step:
            continue
        if ":" not in step:
            raise ValueError(f"Invalid dedup step format: '{step}'. Expected 'type:algorithm'")
        step_type, algorithm = step.split(":", 1)
        steps.append({"type": step_type.strip(), "algorithm": algorithm.strip()})

    return steps


def main(args):
    if not os.path.isdir(args.input_dir):
        logger.error(f"Input directory does not exist: {args.input_dir}")
        sys.exit(1)

    try:
        deduplication_steps = parse_dedup_steps(args.dedup_steps)
    except ValueError as e:
        logger.error(f"Failed to parse dedup steps: {e}")
        sys.exit(1)

    logger.info(f"Input directory: {args.input_dir}")
    logger.info(f"Output directory: {args.output_dir}")
    logger.info(f"Chunk size: {args.chunk_size}")
    logger.info(f"Deduplication steps: {deduplication_steps}")

    loader = DocumentLoader(args.input_dir)
    splitter = MarkdownSplitter(chunk_size=args.chunk_size)
    preprocessor = TextCleaner()
    deduplicator_pipeline = TextDeduplicationPipeline(deduplication_steps)

    os.makedirs(args.output_dir, exist_ok=True)

    pipeline = Pipeline(
        output_dir=args.output_dir,
        loader=loader,
        text_splitter=splitter,
        preprocessor=preprocessor,
        deduplicator_pipeline=deduplicator_pipeline,
        chunk_size=args.chunk_size
    )

    pipeline.preprocess()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Process documents for LLM training data preparation.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --input-dir ./rawdata --output-dir ./output
  python main.py --chunk-size 1024 --dedup-steps 'linewise:bloom_filter, chunkwise:bloom_filter'
  python main.py --dedup-steps '[{"type": "linewise", "algorithm": "bloom_filter"}]'
        """
    )
    parser.add_argument("--input-dir", type=str, default="rawdata",
                        help="Directory containing input documents (default: rawdata)")
    parser.add_argument("--output-dir", type=str, default="output",
                        help="Directory for writing output data (default: output)")
    parser.add_argument("--chunk-size", type=int, default=2048,
                        help="Size of each chunk in tokens (default: 2048)")
    parser.add_argument("--dedup-steps", type=str, default="[]",
                        help="Deduplication steps: 'linewise:bloom_filter' or JSON array")

    args = parser.parse_args()
    main(args)