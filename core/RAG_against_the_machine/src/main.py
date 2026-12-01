import sys
from pathlib import Path
from src.cli import setup_cli_parser
from src.indexer import (
    build_bm25_index,
    chunk_documents,
    load_corpus_documents,
    save_processed_data,
    tokenize_text,
)
from src.rag_pipeline import (
    build_sources_payload,
    execute_answer_dataset,
    execute_search_dataset,
    load_saved_index,
    rank_chunks_with_bm25,
)
from src.models import (
    MinimalAnswer,
    MinimalSearchResults,
    StudentSearchResults,
    StudentSearchResultsAndAnswer,
)


def resolve_corpus_path(requested_path: str) -> str:
    """
    Returns requested_path if present, otherwise checks common evaluation
    corpus locations.
    """
    candidates = [
        requested_path,
        "data/raw/vllm-0.10.1",
        "data/vllm-0.10.1",
        "../data/raw/vllm-0.10.1",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return candidate
    return requested_path


def _execute_cli() -> None:
    """
    Executes the active CLI subcommand for the RAG pipeline.
    """
    # PARSE THE COMMANDS FROM ABOVE-------------------------------
    user_inputs = setup_cli_parser()

    if not user_inputs.command:
        print(
            "No command provided. Use index, search, answer, "
            "search_dataset, or answer_dataset.",
            file=sys.stderr,
        )
        return

    raw_corpus = (
        getattr(user_inputs, "corpus_path", None) or "data/raw/vllm-0.10.1"
    )
    corpus_path_arg = resolve_corpus_path(raw_corpus)
    index_path_arg = str(
        getattr(user_inputs, "index_path", "processed_chunks.json")
    )
    print(f"Active command: {user_inputs.command}", file=sys.stderr)

    # INDEX COMMAND ROUTING ---------------------------------------
    if user_inputs.command == "index":
        print("\n--- RUNNING CLI INDEX GENERATION ---", file=sys.stderr)
        chunk_limit = int(
            getattr(user_inputs, "max_chunk_size", user_inputs.chunk_size)
        )

        scanned_documents = load_corpus_documents(corpus_path_arg)
        cleaned_chunks = chunk_documents(
            scanned_documents, max_chunk_size=chunk_limit
        )

        print("Calculating BM25 index...", file=sys.stderr)
        save_data = build_bm25_index(cleaned_chunks)

        save_processed_data(save_data, index_path_arg)
        print(
            "\nIndexing complete! You can now run the 'search' command.",
            file=sys.stderr,
        )
        return

    # BASIC SEARCH ROUTING  -----------------------
    if user_inputs.command == "search":
        print("\n--- RUNNING CLI SEARCH ---", file=sys.stderr)
        index_data = load_saved_index(index_path_arg)
        if not index_data.get("chunks"):
            print(
                "Index missing or empty. Run 'index' first.", file=sys.stderr
            )
            return

        q_text = str(getattr(user_inputs, "query", ""))
        limit_k = max(0, int(getattr(user_inputs, "k", 5)))

        found_matches = rank_chunks_with_bm25(
            q_text, index_data, tokenize_text, top_k=limit_k
        )
        valid_sources = build_sources_payload(found_matches)

        eval_result = MinimalSearchResults(
            question_id="eval_1",
            question=q_text,
            retrieved_sources=valid_sources,
        )
        final_student_object = StudentSearchResults(
            search_results=[eval_result], k=limit_k
        )

        # PURE JSON TO STDOUT
        print(final_student_object.model_dump_json(indent=4))
        return

    # SEARCH_DATASET ROUTING -----------------------
    if user_inputs.command == "search_dataset":
        print("\n--- RUNNING CLI SEARCH DATASET ---", file=sys.stderr)
        index_data = load_saved_index(index_path_arg)
        if not index_data.get("chunks"):
            print(
                "Index missing or empty. Run 'index' first.", file=sys.stderr
            )
            return

        limit_k = max(0, int(getattr(user_inputs, "k", 5)))
        execute_search_dataset(
            user_inputs.dataset_path,
            user_inputs.save_directory,
            index_data,
            tokenize_text,
            top_k=limit_k,
        )
        return

    # SINGLE ANSWER ROUTING -----------------------
    if user_inputs.command == "answer":
        from src.generator import (
            construct_augmented_prompt,
            generate_with_vllm,
        )

        print("\n--- RUNNING CLI ANSWER ---", file=sys.stderr)
        index_data = load_saved_index(index_path_arg)
        if not index_data.get("chunks"):
            print(
                "Index missing or empty. Run 'index' first.", file=sys.stderr
            )
            return

        q_text = str(getattr(user_inputs, "query", ""))
        limit_k = max(0, int(getattr(user_inputs, "k", 5)))

        found_matches = rank_chunks_with_bm25(
            q_text, index_data, tokenize_text, top_k=limit_k
        )
        prompt_string = construct_augmented_prompt(q_text, found_matches)
        generated_list = generate_with_vllm([prompt_string])
        ai_answer_text = generated_list[0] if len(generated_list) > 0 else ""

        valid_sources = build_sources_payload(found_matches)

        eval_answer = MinimalAnswer(
            question_id="eval_1",
            question=q_text,
            retrieved_sources=valid_sources,
            answer=ai_answer_text,
        )
        final_answer_object = StudentSearchResultsAndAnswer(
            search_results=[eval_answer], k=limit_k
        )

        # PURE JSON TO STDOUT
        print(final_answer_object.model_dump_json(indent=4))
        return

    # ANSWER_DATASET ROUTING -----------------------
    if user_inputs.command == "answer_dataset":
        from src.generator import (
            construct_augmented_prompt,
            generate_with_vllm,
        )

        print("\n--- RUNNING CLI ANSWER DATASET ---", file=sys.stderr)
        index_data = load_saved_index(index_path_arg)
        loaded_chunks = index_data.get("chunks", [])
        execute_answer_dataset(
            user_inputs.student_search_results_path,
            user_inputs.save_directory,
            loaded_chunks,
            construct_augmented_prompt,
            generate_with_vllm,
        )


def main() -> None:
    """
    Main function to execute the RAG CLI commands: index, search,
    search_dataset, answer, and answer_dataset.
    """
    try:
        _execute_cli()
    except Exception as err:
        print(f"Runtime error: {err}", file=sys.stderr)


if __name__ == "__main__":
    main()
