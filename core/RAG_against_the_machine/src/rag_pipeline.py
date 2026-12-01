import heapq
import json
import sys
from pathlib import Path
from typing import Callable, Dict, List
from tqdm import tqdm
from src import models

# INDEX LOADING & LOOKUP -----------------


def load_saved_index(
    index_filename: str = "processed_chunks.json",
) -> dict:
    """
    Loads saved chunks and the IDF dictionary from disk.
    """
    index_path = Path(index_filename)
    if not index_path.exists():
        print(f"Index file not found: {index_path}", file=sys.stderr)
        return {}

    with open(index_path, "r", encoding="utf-8") as f:
        return dict(json.load(f))


def build_chunk_lookup(chunks_list: list) -> Dict[tuple, str]:
    """
    Maps (file_path, first_character_index, last_character_index)
    to the matching chunk text for fast source lookup.
    """
    lookup_table = {}
    idx = 0
    while idx < len(chunks_list):
        chunk = chunks_list[idx]
        key = (
            chunk.get("file_path", ""),
            chunk.get("first_character_index", 0),
            chunk.get("last_character_index", 0),
        )
        lookup_table[key] = chunk.get("text", "")
        idx += 1

    return lookup_table


def resolve_source_text(
    source_entry: dict, lookup_table: Dict[tuple, str]
) -> str:
    """
    Returns chunk text from the lookup table, or slices the original
    file directly as fallback if the entry is missing.
    """
    fp = source_entry.get("file_path", "")
    start_c = source_entry.get("first_character_index", 0)
    end_c = source_entry.get("last_character_index", 0)

    cached_text = lookup_table.get((fp, start_c, end_c), "")
    if cached_text:
        return cached_text

    source_path = Path(fp)
    if source_path.exists():
        raw_content = source_path.read_text(encoding="utf-8", errors="ignore")
        return " ".join(raw_content[start_c:end_c].split())

    return ""


# BM25 RANKING AND SOURCES ----------


def rank_chunks_with_bm25(
    query: str,
    index_data: dict,
    tokenize_fn: Callable[[str], List[str]],
    top_k: int = 5,
) -> list:
    """
    Scores chunks against the query using BM25 over the inverted index
    and returns the top_k best matches.
    """
    if top_k <= 0 or not query.strip():
        return []
    chunks = index_data.get("chunks", [])
    postings = index_data.get("postings", {})
    idf = index_data.get("idf_dict", {})
    lens = index_data.get("doc_lengths", [])
    avg = float(index_data.get("avg_doc_len", 1.0)) or 1.0
    scores: Dict[int, float] = {}
    for term in tokenize_fn(query):
        w = float(idf.get(term, 0.0))
        for i, tf in postings.get(term, []):
            d = tf + 1.5 * (0.25 + 0.75 * (lens[i] / avg))
            scores[i] = scores.get(i, 0.0) + (w * tf * 2.5) / d
    top = heapq.nlargest(top_k, scores.items(), key=lambda x: x[1])
    return [{**chunks[i], "similarity_score": s} for i, s in top]


def build_sources_payload(
    matched_chunks: list,
) -> List[models.MinimalSource]:
    """
    Maps matched chunks into the MinimalSource dict structure.
    """
    sources_list = []
    idx = 0
    while idx < len(matched_chunks):
        chunk = matched_chunks[idx]
        sources_list.append(
            models.MinimalSource(
                **{
                    "file_path": chunk.get("file_path", ""),
                    "first_character_index": chunk.get(
                        "first_character_index", 0
                    ),
                    "last_character_index": chunk.get(
                        "last_character_index", 0
                    ),
                }
            )
        )
        idx += 1

    return sources_list


# SEARCH DATASET PIPELINE -----------------


def execute_search_dataset(
    dataset_path: str,
    save_directory: str,
    index_data: dict,
    tokenize_fn: Callable[[str], List[str]],
    top_k: int = 5,
) -> dict:
    """
    Runs BM25 search over all questions in a dataset file and writes
    the StudentSearchResults JSON to save_directory.
    """
    dataset_file = Path(dataset_path)
    if not dataset_file.exists():
        print(f"Dataset file missing: {dataset_file}", file=sys.stderr)
        return {"search_results": [], "k": top_k}

    parsed_dataset = json.loads(dataset_file.read_text(encoding="utf-8"))
    questions = parsed_dataset.get("rag_questions", [])
    print(
        f"Loaded {len(questions)} questions for batch search.",
        file=sys.stderr,
    )

    all_results = []
    for q_idx, q_item in enumerate(tqdm(questions, file=sys.stderr)):
        q_text = q_item.get("question", "")
        q_id = q_item.get("question_id", f"q_{q_idx + 1}")

        best_matches = rank_chunks_with_bm25(
            q_text, index_data, tokenize_fn, top_k=top_k
        )
        all_results.append(
            {
                "question_id": q_id,
                "question": q_text,
                "retrieved_sources": build_sources_payload(best_matches),
            }
        )

    payload = {"search_results": all_results, "k": top_k}

    out_dir = Path(save_directory)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / dataset_file.name
    validated = models.StudentSearchResults.model_validate(payload)
    out_file.write_text(validated.model_dump_json(indent=4), encoding="utf-8")
    print(f"Saved dataset search results to: {out_file}", file=sys.stderr)
    return payload


# ANSWER DATASET PIPELINE -----------------


def execute_answer_dataset(
    student_search_results_path: str,
    save_directory: str,
    chunks_list: list,
    prompt_fn: Callable[[str, list], str],
    vllm_fn: Callable[[list], list],
) -> dict:
    """
    Loads saved search results, resolves source text, runs batch vLLM
    generation, and writes StudentSearchResultsAndAnswer JSON.
    """
    results_file = Path(student_search_results_path)
    if not results_file.exists():
        print(f"Search results file missing: {results_file}", file=sys.stderr)
        return {"search_results": [], "k": 0}

    parsed_search = json.loads(results_file.read_text(encoding="utf-8"))
    search_entries = parsed_search.get("search_results", [])
    k_val = parsed_search.get("k", 5)

    print(f"Loaded {len(search_entries)} search entries.", file=sys.stderr)
    lookup_table = build_chunk_lookup(chunks_list)
    prompts_batch = []

    q_idx = 0
    while q_idx < len(search_entries):
        entry = search_entries[q_idx]
        q_text = entry.get("question", "")
        raw_sources = entry.get("retrieved_sources", [])

        context_chunks = []
        s_idx = 0
        while s_idx < len(raw_sources):
            chunk_text = resolve_source_text(raw_sources[s_idx], lookup_table)
            context_chunks.append({"text": chunk_text})
            s_idx += 1

        prompts_batch.append(prompt_fn(q_text, context_chunks))
        q_idx += 1

    print(
        f"Built {len(prompts_batch)} prompts for batch generation.",
        file=sys.stderr,
    )
    generated = vllm_fn(prompts_batch) if len(prompts_batch) > 0 else []

    answered_entries = []
    out_idx = 0
    while out_idx < len(search_entries):
        entry = search_entries[out_idx]
        ans = generated[out_idx] if out_idx < len(generated) else ""
        answered_entries.append(
            {
                "question_id": entry.get("question_id", f"q_{out_idx + 1}"),
                "question": entry.get("question", ""),
                "retrieved_sources": entry.get("retrieved_sources", []),
                "answer": ans,
            }
        )
        out_idx += 1

    payload = {"search_results": answered_entries, "k": k_val}

    out_dir = Path(save_directory)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / results_file.name
    validated = models.StudentSearchResultsAndAnswer.model_validate(payload)
    out_file.write_text(validated.model_dump_json(indent=4), encoding="utf-8")
    print(f"Saved batch answers to: {out_file}", file=sys.stderr)
    return payload
