*This project has been created as part of the 42 curriculum by sabo-gla.*

# RAG Against the Machine

## Description

**RAG Against the Machine** is a local Retrieval-Augmented Generation (RAG) system built to answer technical questions about the `vllm-0.10.1` codebase and documentation. Instead of relying solely on a language model's static training knowledge, the pipeline ingests the target repository, builds a persistent lexical BM25 inverted index, retrieves the top-$k$ most relevant character-bounded source snippets, and passes them as grounded context to the local default model **`Qwen/Qwen3-0.6B`**.

All data exchanged between stages and emitted to JSON conforms to strict **Pydantic v2** schemas (`MinimalSource`, `UnansweredQuestion`, `AnsweredQuestion`, `RagDataset`, `MinimalSearchResults`, `MinimalAnswer`, `StudentSearchResults`, and `StudentSearchResultsAndAnswer`).

---

## System Architecture

The pipeline follows the four classic RAG stages - **Indexing → Retrieval → Augmentation → Generation** - organized under `src/`:

```text
  vllm-0.10.1 corpus (data/raw/vllm-0.10.1)
          │
          ▼
  [1. Indexing]     src/indexer.py
      ├── File discovery (2,011 supported code & docs files)
      ├── Dual chunking (.py newline-aware / docs paragraph-aware, <= 2000 chars)
      ├── Tokenization (alphanumeric + CamelCase & snake_case splitting)
      └── BM25 inverted index persisted to processed_chunks.json
          │
          ▼
  [2. Retrieval]    src/rag_pipeline.py
      ├── Load persisted BM25 index (postings, doc lengths, IDF)
      ├── Score query tokens via Okapi BM25 (k1 = 1.5, b = 0.75)
      └── Select top-k chunks via heapq.nlargest -> StudentSearchResults JSON
          │
          ▼
  [3. Augmentation] src/generator.py (construct_augmented_prompt)
      └── Assemble retrieved snippets within 8,000-character context budget
          │
          ▼
  [4. Generation]   src/generator.py (generate_with_vllm)
      └── Local Qwen/Qwen3-0.6B inference via Hugging Face transformers + torch
          (CPU/CUDA, lazy-imported only for answer/answer_dataset)
          -> StudentSearchResultsAndAnswer JSON
```

### Module Overview

| File | Responsibility |
| :--- | :--- |
| `src/__main__.py` | Package entry point enabling `uv run python -m src <command>` |
| `src/main.py` | CLI command router, corpus path resolution, top-level exception handling |
| `src/cli.py` | `argparse` subcommand definitions (`index`, `search`, `answer`, `search_dataset`, `answer_dataset`) |
| `src/models.py` | All 8 Pydantic v2 validation schemas for queries, datasets, search results, and answers |
| `src/indexer.py` | Corpus loading, path normalization, dual chunking, tokenization, BM25 index construction & persistence |
| `src/rag_pipeline.py` | Index loading, BM25 ranking, source lookup, batch dataset search & answer orchestration |
| `src/generator.py` | Grounded ChatML prompt construction, `<think>` tag cleanup, and local `Qwen/Qwen3-0.6B` generation |

---

## Chunking Strategy

Documents are read recursively from the corpus (`ALLOWED_EXTENSIONS`: `.py`, `.md`, `.txt`, `.rst`, `.yaml`, `.yml`, `.toml`, `.cfg`, `.ini`, `.sh`) while skipping hidden directories. Every chunk tracks exact raw character offsets (`first_character_index`, `last_character_index`) before whitespace normalization so evaluation spans match the original file verbatim.

Two distinct file-type-aware chunking strategies are implemented in `src/indexer.py` (`chunk_documents`):

1. **Python Source Code (`.py`):**
   - Slices up to `--max_chunk_size` characters (default: `2000`) and backtracks to the nearest newline (`\n`) boundary so lines of code and statements are not cut mid-token.
2. **Markdown & Documentation (`.md`, `.txt`, `.rst`, config files):**
   - Slices up to `--max_chunk_size` characters and prefers paragraph breaks (`\n\n`), falling back to whitespace boundaries (`" "`) to preserve coherent prose blocks.

### Chunking Parameters & Trade-offs
- **Default size (`2000` characters, configurable via `--max_chunk_size`):** Matches the maximum context span accepted by the evaluator (`max_context_length = 2000`).
- **Overlap (`min(200, max_chunk_size // 5)`):** A 200-character sliding overlap prevents relevant sentences or function headers at chunk boundaries from being lost.
- **Minimum length filter (`50` characters):** Discards tiny boilerplate fragments (e.g., empty `__init__.py` headers) that add noise to the index.
- **Impact of chunk size:**
  - *Too small:* Breaks semantic context across fragments, splits related explanations from code examples, and reduces term co-occurrence inside a single chunk.
  - *Too large:* Dilutes keyword density (hurting BM25 length normalization), risks exceeding the 2,000-character evaluation limit, and packs irrelevant noise into the LLM prompt.

---

## Retrieval Method

Retrieval uses **Okapi BM25** over a precomputed inverted index (`src/indexer.py` & `src/rag_pipeline.py`):

1. **Code-Aware Tokenization (`tokenize_text`):**
   - Extracts alphanumeric/underscore tokens (`[A-Za-z0-9_]+`) and additionally splits **CamelCase** (`PagedAttention` → `paged`, `attention`) and **snake_case** (`api_server` → `api`, `server`) identifiers. This lets natural-language queries match exact Python symbol names and vice versa.
2. **Path-Enriched Indexing:**
   - Each chunk is indexed using `f"{chunk['file_path']} {chunk['text']}"`, giving natural relevance weight to descriptive file paths (e.g., `docs/serving/openai_compatible_server.md`).
3. **BM25 Ranking Formula:**
   - Inverse Document Frequency:
     $$\text{IDF}(t) = \ln\!\left(\frac{N - df(t) + 0.5}{df(t) + 0.5} + 1\right)$$
   - Per-chunk BM25 score with $k_1 = 1.5$ and $b = 0.75$:
     $$\text{score}(q, d) = \sum_{t \in q} \text{IDF}(t) \cdot \frac{tf(t, d) \cdot (k_1 + 1)}{tf(t, d) + k_1 \cdot \left(1 - b + b \cdot \frac{|d|}{\text{avgdl}}\right)}$$
   - Postings lists allow scoring only chunks that contain at least one query token, and `heapq.nlargest` extracts the top-$k$ results efficiently.

---

## Performance Analysis

Benchmarked on the full `vllm-0.10.1` corpus (`2,011` files → `15,158` chunks with `--max_chunk_size 2000`) against the public evaluation datasets using character-span overlap ($\text{IoU} > 0.05$):

### Retrieval Quality (Public Datasets)

| Dataset | Questions | Recall@1 | Recall@3 | Recall@5 | Recall@10 | Subject Target (Recall@5) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Public Docs** (`dataset_docs_public.json`) | 100 | 63.0% | 80.0% | **81.0%** | 90.0% | $\ge 80\%$ |
| **Public Code** (`dataset_code_public.json`) | 99 | 58.6% | 74.7% | **78.8%** | 87.9% | $\ge 50\%$ |

### Speed & Throughput

| Metric | Measured Result | Subject Limit | Status |
| :--- | :---: | :---: | :---: |
| **Full Corpus Indexing** (2,011 files / 15,158 chunks) | **~5–7 s** | $\le 300\text{ s}$ | Pass |
| **Warm Batch Retrieval** (199 public questions) | **~3.3 s** | $\le 90\text{ s}$ (200 q) | Pass |
| **Chunk Span Integrity** (`max_context_length`) | **100% $\le 2000$ chars** | $\le 2000$ chars | Pass |

---

## Design Decisions & Trade-offs

1. **BM25 over TF-IDF:** BM25 adds term-frequency saturation ($k_1 = 1.5$) and document-length normalization ($b = 0.75$), preventing repetitive terms or long files from dominating rankings while staying fast on CPU.
2. **Inverted Index vs. Linear Scan:** Storing term postings lists (`word -> [[chunk_idx, tf], ...]`) cuts query latency from scanning all 15,158 chunks down to milliseconds per query.
3. **Hugging Face `transformers` + `torch` over `vllm` for Local Inference:** Campus evaluation machines are CPU-only (no CUDA GPU). Loading `Qwen/Qwen3-0.6B` with `AutoModelForCausalLM` under `torch.inference_mode()` runs reliably on both CPU and GPU without requiring CUDA.
4. **Lazy Imports for LLM Dependencies:** `src/generator.py` (which imports `torch` and `transformers`) is only imported inside `answer` and `answer_dataset`, keeping `index`, `search`, and `search_dataset` startup near-instant.
5. **Context Budget & Prompt Grounding:** Prompts cap retrieved context at `8,000` characters (`max_length=3584` tokens), instruct `Qwen/Qwen3-0.6B` to answer concisely using only retrieved context, and strip optional `<think>...</think>` blocks for clean final output.
6. **JSON Index Persistence:** Storing the index in `processed_chunks.json` avoids arbitrary-code-execution risks of `pickle` while keeping indexing under 10 seconds.

---

## Challenges Faced

- **CPU-Only Campus Environment & Disk Quotas:** The initial `vllm` inference backend required CUDA VRAM and large GPU wheels that exceeded 42 cluster home/goinfre space limits. Switching to `transformers` + `torch` with lazy imports resolved both portability and startup latency.
- **Exact Character Offsets & Verbatim Paths:** Because evaluation checks `file_path` verbatim and validates character spans against raw files, character indices must be computed *before* whitespace sanitization, and paths are normalized to `data/raw/vllm-0.10.1/...` regardless of where the corpus is mounted.
- **Degenerate Edge Cases:** Empty queries, gibberish queries, `k=0`, and missing dataset paths are handled defensively with `try-except` blocks and early returns so the CLI never crashes with unhandled Python tracebacks.

---

## Instructions & Example Usage

### Prerequisites & Installation

Requires **Python 3.10+** and **`uv`**.

```bash
# Install all dependencies from pyproject.toml and uv.lock
uv sync
# or via Makefile:
make install
```

### Makefile Targets

```bash
make install          # Run uv sync
make run CMD=index    # Run python -m src with CMD (default: index)
make debug CMD=index  # Run python -m pdb -m src with CMD
make clean            # Remove __pycache__ and .mypy_cache
make lint             # Run flake8 and mypy static checks on src/
```

### CLI Commands

1. **Index the corpus** (default `--max_chunk_size 2000`):
   ```bash
   uv run python -m src index --max_chunk_size 2000
   ```
2. **Search a single query** (outputs `StudentSearchResults` JSON to stdout):
   ```bash
   uv run python -m src search "How to configure OpenAI server?" --k 10
   ```
3. **Answer a single query** using `Qwen/Qwen3-0.6B` (outputs `StudentSearchResultsAndAnswer` JSON to stdout):
   ```bash
   uv run python -m src answer "How to configure OpenAI server?" --k 10
   ```
4. **Batch search a dataset**:
   ```bash
   uv run python -m src search_dataset \
       --dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json \
       --k 10 \
       --save_directory data/output/search_results/UnansweredQuestions
   ```
5. **Batch answer a dataset**:
   ```bash
   uv run python -m src answer_dataset \
       --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
       --save_directory data/output/search_results_and_answer/UnansweredQuestions
   ```
6. **Evaluate retrieval with `moulinette`** (standalone binary outside the repo):
   ```bash
   ./moulinette evaluate_student_search_results \
       data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
       data/datasets/AnsweredQuestions/dataset_docs_public.json \
       --k 10 --max_context_length 2000
   ```

*(Note: On 42 cluster machines with tight home quotas, set `UV_CACHE_DIR` and `HF_HOME` to a directory with sufficient free space such as `/goinfre/$USER` or `/tmp/$USER`.)*

---

## Resources

### References
- Robertson, S., & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond*. Foundations and Trends in Information Retrieval.
- Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (NeurIPS 2020).
- Hugging Face Transformers Documentation - [https://huggingface.co/docs/transformers](https://huggingface.co/docs/transformers)
- Qwen3-0.6B Model Card - [https://huggingface.co/Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B)
- Pydantic v2 Documentation - [https://docs.pydantic.dev/latest/](https://docs.pydantic.dev/latest/)
- Astral `uv` Documentation - [https://docs.astral.sh/uv/](https://docs.astral.sh/uv/)

### AI Usage Disclosure
AI tools were used as a general reference for Python syntax, debugging, and documentation formatting. All implementation decisions and testing were reviewed locally.
