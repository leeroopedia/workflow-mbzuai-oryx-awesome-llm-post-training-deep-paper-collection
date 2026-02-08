# Deep Paper Collection

> Automatically discover and collect academic papers from Semantic Scholar using recursive reference and citation crawling.

## Overview

### What is this?

Deep Paper Collection is a pipeline that builds a comprehensive academic paper corpus starting from a search query. It queries the Semantic Scholar API for seed papers, then recursively follows their references and citations to discover related work that wouldn't appear in a simple keyword search.

### Why use this?

Manually searching for papers misses a large portion of relevant work, especially papers connected through citation chains rather than shared keywords. This pipeline automates the tedious process of tracing reference lists and "cited by" links, deduplicates results, and produces a structured dataset ready for analysis or curation into an awesome-list.

### When to use this?

Use this when you need to build or expand an academic paper corpus for a literature survey, systematic review, or curated resource list. It works best when you have a well-defined research topic and want to capture the full landscape of related work.

**Example use cases:**
- Building a paper corpus for a survey on LLM post-training techniques
- Collecting all papers in a citation neighborhood for a literature review
- Bootstrapping an awesome-list with comprehensive paper coverage
- Tracking the research lineage of a specific paper through its references and citations

---

## Quick Start

### Prerequisites

- Python 3.10+
- Internet access (Semantic Scholar API is free, no API key required)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-mbzuai-oryx-awesome-llm-post-training-deep-paper-collection.git
cd workflow-mbzuai-oryx-awesome-llm-post-training-deep-paper-collection
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run with default settings (searches for LLM + RL survey papers)
python scripts/collect_papers.py

# Use a custom search query
python scripts/collect_papers.py --query "Reinforcement Learning from Human Feedback"

# Use a config file
python scripts/collect_papers.py --config config/default.yaml

# Limit collection scope for a quick test
python scripts/collect_papers.py --max-papers 50 --max-depth 1
```

---

## Project Structure

```
workflow-mbzuai-oryx-awesome-llm-post-training-deep-paper-collection/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml            # Pipeline configuration (query, limits, API settings)
├── src/
│   ├── __init__.py
│   ├── collector/
│   │   ├── __init__.py
│   │   ├── searcher.py         # Seed search via Semantic Scholar API
│   │   ├── fetcher.py          # Recursive paper fetching with deduplication
│   │   └── pipeline.py         # End-to-end pipeline orchestration
│   ├── exporter/
│   │   ├── __init__.py
│   │   ├── json_exporter.py    # Full nested JSON export
│   │   └── excel_exporter.py   # Flattened Excel spreadsheet export
│   └── utils/
│       ├── __init__.py
│       ├── config.py           # YAML config loading with defaults
│       └── checkpoint.py       # Progressive checkpointing for crash recovery
├── scripts/
│   └── collect_papers.py       # CLI entry point
├── tests/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_checkpoint.py
│   └── test_exporter.py
└── output/                     # Generated at runtime (gitignored)
    ├── papers.json
    ├── papers.xlsx
    └── papers_temp.json
```

**Why this structure?** The pipeline is organized as a data collection workflow with clear separation between searching (seed discovery), fetching (recursive crawling), and exporting (output generation). Configuration is externalized to YAML, and checkpointing is isolated as a utility since it's orthogonal to the core collection logic.

---

## Configuration

All settings are defined in `config/default.yaml` and can be overridden via CLI flags.

### Key Parameters

| Parameter | Description | Default | CLI Flag |
|-----------|-------------|---------|----------|
| `search.query` | Seed search query string | `"Survey on Large Language and Reinforcement Learning"` | `--query` |
| `search.seed_limit` | Number of seed papers to retrieve | `5` | `--seed-limit` |
| `collection.max_papers` | Maximum total papers to collect | `1000` | `--max-papers` |
| `collection.max_depth` | Recursion depth for references/citations | `2` | `--max-depth` |
| `collection.max_ref_citations` | Max references/citations per paper | `200` | — |
| `api.rate_limit_wait` | Seconds to wait on HTTP 429 | `10` | — |
| `checkpoint.interval` | Checkpoint every N papers | `3` | — |
| `output.directory` | Output directory | `"output"` | `--output-dir` |

### Example: Custom Configuration

```yaml
# config/my_experiment.yaml
search:
  query: "RLHF alignment"
  seed_limit: 10

collection:
  max_papers: 2000
  max_depth: 2

output:
  directory: "output/rlhf_corpus"
```

```bash
python scripts/collect_papers.py --config config/my_experiment.yaml
```

---

## Detailed Usage

### Step-by-Step Guide

1. **Configure** your search query and collection limits in `config/default.yaml` or via CLI flags.

2. **Run** the pipeline:
   ```bash
   python scripts/collect_papers.py --config config/default.yaml
   ```

3. **Monitor** progress via the terminal output. The pipeline logs each paper title as it's fetched and shows progress bars for reference/citation traversal.

4. **Recover** from interruptions. If the process is killed, the checkpoint file (`output/papers_temp.json`) contains all papers collected up to the last checkpoint interval.

5. **Use the output**:
   - `output/papers.json` — Full nested dataset with references and citations
   - `output/papers.xlsx` — Flattened spreadsheet for quick analysis in Excel/Google Sheets

### Output Schema

Each paper record in the JSON output contains:

```json
{
    "Title": "Paper title",
    "Authors": "Author A, Author B",
    "Abstract": "Full abstract text",
    "TL;DR": "One-line summary from Semantic Scholar",
    "Publication Year": 2024,
    "Venue (Conference/Journal)": "NeurIPS",
    "Link": "https://www.semanticscholar.org/paper/...",
    "References": [ ... ],
    "Citations": [ ... ]
}
```

### Advanced Options

```bash
# See all available flags
python scripts/collect_papers.py --help

# Quick test run (small scope)
python scripts/collect_papers.py --query "RLHF" --max-papers 20 --max-depth 1

# Large-scale collection
python scripts/collect_papers.py --query "Large Language Model Fine-tuning" --max-papers 5000 --max-depth 2
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The codebase uses type hints throughout and follows standard Python conventions. All modules have docstrings describing their purpose.

---

## References

- [Semantic Scholar API documentation](https://api.semanticscholar.org/)
- [MBZUAI Oryx — Awesome LLM Post-training](https://github.com/mbzuai-oryx/Awesome-LLM-Post-training) (original repository)
- [A Survey on Post-training of Large Language Models (arXiv:2502.21321)](https://arxiv.org/abs/2502.21321)

---

## License

MIT
