# LLM Training Data - Preprocessing Pipeline

A text preprocessing pipeline that prepares raw documents for LLM training by chunking, cleaning, and deduplicating text.

## What This Tool Does

This is a **preprocessing pipeline** — it takes existing documents and prepares them for LLM training:

| Stage | Function |
|-------|----------|
| **Load** | Reads documents from MD, Parquet, PDF formats |
| **Chunk** | Splits text into token-sized pieces (fits context windows) |
| **Clean** | Strips markdown, normalizes whitespace, removes noise |
| **Deduplicate** | Removes duplicate text using Bloom filter |
| **Export** | Outputs cleaned chunks as JSON |

## What This Tool Does NOT Do

- Data collection or scraping
- Data annotation or labeling
- Quality scoring (perplexity, coherence)
- Content filtering (toxicity, PII)
- Domain classification
- Data mixing or balancing

## Installation

### Using Conda (recommended)

```bash
conda env create -f environment.yml
conda activate llm_training_data_prep
```

### Using pip

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Build the Bloom filter deduplication tool

```bash
cd tools/bloom_filter
cargo build --release
cd ../..
```

## Usage

### Basic usage

```bash
python main.py --input-dir ./rawdata --output-dir ./output
```

### With custom chunk size and deduplication

```bash
python main.py \
    --input-dir ./rawdata \
    --output-dir ./output \
    --chunk-size 1024 \
    --dedup-steps 'linewise:bloom_filter, chunkwise:bloom_filter'
```

### Using JSON format for dedup steps

```bash
python main.py --dedup-steps '[{"type": "linewise", "algorithm": "bloom_filter"}]'
```

## Command-line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--input-dir` | `rawdata` | Directory containing input documents |
| `--output-dir` | `output` | Directory for processed output |
| `--chunk-size` | `2048` | Chunk size in tokens |
| `--dedup-steps` | `[]` | Deduplication steps to apply |

## Pipeline Architecture

```
Raw Documents (MD, Parquet, PDF)
    │
    ▼
DocumentLoader
    │
    ▼
MarkdownSplitter (chunk by tokens)
    │
    ▼
TextCleaner (normalize text)
    │
    ▼
TextDeduplicationPipeline (remove duplicates)
    │
    ▼
JSON Output
```

## Project Structure

```
llm_training_data/
├── main.py                     # CLI entry point
├── pipeline.py                 # Pipeline orchestrator
├── example.py                  # Usage example
│
├── loaders/                    # Document loading
│   ├── base.py                 # IDocumentLoader interface
│   ├── document_loader.py      # Main loader implementation
│   └── format_handlers.py      # Format-specific loaders
│
├── text_splitter/              # Text chunking
│   ├── base.py                 # ITextSplitter interface
│   └── markdown_splitter.py    # Markdown-aware splitter
│
├── text_preprocessor/          # Text cleaning
│   ├── base.py                 # ITextPreprocessor interface
│   └── text_cleaner.py         # Text cleaning implementation
│
├── deduplication/              # Deduplication
│   ├── pipeline.py             # Deduplication pipeline
│   └── strategies/             # Deduplication algorithms
│       ├── base.py             # IDeduplicationStrategy interface
│       ├── bloom_filter.py     # Bloom filter deduplication
│       └── minhash.py          # MinHash deduplication (WIP)
│
├── tools/
│   └── bloom_filter/           # Rust-based Bloom filter tool
│
├── scripts/                    # Utility scripts
│   ├── download_data.py
│   └── s3_flat_copy_by_extension.py
│
└── utils/
    └── chunk_info.py           # Chunk analysis
```

## Deduplication Algorithms

### Bloom Filter (`bloom_filter`)
Production-ready Bloom filter based deduplication using n-gram matching.
- False positive rate: 0.01
- N-gram size: 4-55
- Filtering threshold: 0.8

### MinHash (`minhash`)
Locality Sensitive Hashing based deduplication. *Not yet implemented.*

## Future Work

- [ ] **Quality scoring** — Perplexity-based filtering, coherence metrics
- [ ] **Content filtering** — Toxicity detection, PII removal
- [ ] **Domain classification** — Categorize documents by domain/topic
- [ ] **Data mixing/balancing** — Control domain proportions in final dataset

## Environment Variables

Create a `.env` file (see `.env.local` for template):

```
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_DEFAULT_REGION=us-east-1
HUGGINGFACE_ACCESS_TOKEN=your_token
```

## License

MIT
