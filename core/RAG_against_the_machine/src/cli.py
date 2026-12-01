import argparse


def setup_cli_parser() -> argparse.Namespace:
    """
    Initializes the command-line interface (CLI) parser for the RAG system.
    Manages the subcommands and defines and reads the arguments passed through
    the terminal.
    """
    # INITIALIZE THE PARSER (THE TOOL THAT READS OUR COMMANDS)---
    cmd_reader = argparse.ArgumentParser(
        description="My unique RAG search engine"
    )  # Retrieval Augmented Generation System

    # change; new subcommands for die moulinete
    subparsers = cmd_reader.add_subparsers(dest="command")

    # 1 first command : index (creates the search index)
    index_parser = subparsers.add_parser("index")
    index_parser.add_argument("--max_chunk_size", type=int, default=2000)
    index_parser.add_argument("--corpus_path", type=str, default=None)
    index_parser.add_argument(
        "--index_path", type=str, default="processed_chunks.json"
    )

    # 2 second command:  search (searches for a single query)
    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("query", type=str, nargs="?", default="")
    search_parser.add_argument("--k", type=int, default=5)
    search_parser.add_argument("--max_chunk_size", type=int, default=2000)
    search_parser.add_argument(
        "--index_path", type=str, default="processed_chunks.json"
    )

    # 3 third command : answer (answers a single query)
    answer_parser = subparsers.add_parser("answer")
    answer_parser.add_argument("query", type=str, nargs="?", default="")
    answer_parser.add_argument("--k", type=int, default=5)
    answer_parser.add_argument("--max_chunk_size", type=int, default=2000)
    answer_parser.add_argument(
        "--index_path", type=str, default="processed_chunks.json"
    )

    # 4th command : search_dataset (runs search over a whole dataset)
    sd_parser = subparsers.add_parser("search_dataset")
    sd_parser.add_argument("--dataset_path", type=str, required=True)
    sd_parser.add_argument("--save_directory", type=str, default="results")
    sd_parser.add_argument("--k", type=int, default=5)
    sd_parser.add_argument(
        "--index_path", type=str, default="processed_chunks.json"
    )

    # 5th command: answer_dataset (generates answers for a whole dataset)
    ad_parser = subparsers.add_parser("answer_dataset")
    ad_parser.add_argument(
        "--student_search_results_path", type=str, required=True
    )
    ad_parser.add_argument("--save_directory", type=str, default="results")
    ad_parser.add_argument(
        "--index_path", type=str, default="processed_chunks.json"
    )

    # legacy fallback parameters for local tests
    cmd_reader.add_argument("--chunk_size", type=int, default=2000)
    cmd_reader.add_argument("--corpus_path", type=str, default=None)

    return cmd_reader.parse_args()
