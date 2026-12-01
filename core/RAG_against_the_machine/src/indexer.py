import json  # module to read json files
import math  # for vector mathematics
import re
import sys
from pathlib import Path  # moderner weg um mit pfaden zu arbeiten
from typing import List
from tqdm import tqdm

ALLOWED_EXTENSIONS = {
    ".py",
    ".md",
    ".txt",
    ".rst",
    ".yaml",
    ".yml",
    ".toml",
    ".cfg",
    ".ini",
    ".sh",
}


def sanitize_text_segment(raw_segment: str) -> str:
    """
    Cleans the text chunk by removing excessive whitespaces.
    """
    words_list = raw_segment.split()
    sanitized_result = " ".join(words_list)
    return sanitized_result


def tokenize_text(raw_text: str) -> List[str]:
    """
    Splits text into lowercase alphanumeric tokens including CamelCase
    and snake_case parts so code symbols match natural queries.
    """
    tokens: List[str] = []
    for match in re.findall(r"[A-Za-z0-9_]+", raw_text):
        low = str(match).lower()
        if len(low) >= 2:
            tokens.append(low)
        split_c = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(match))
        parts = re.split(r"[_\s]+", split_c.lower())
        if len(parts) > 1:
            tokens.extend(p for p in parts if len(p) >= 2 and p != low)
    return tokens


def is_indexable_file(file_path: Path) -> bool:
    """
    Checks whether a file is a supported text or source file and not
    located inside hidden directories.
    """
    if not file_path.is_file():
        return False
    if file_path.name == "rag_questions.json":
        return False
    if any(part.startswith(".") for part in file_path.parts):
        return False
    return file_path.suffix.lower() in ALLOWED_EXTENSIONS


def discard_invalid_chunks(
    chunk_collection: list, min_length: int = 50
) -> list:
    """
    Filters out chunks that are too short to contain meaningful information
    for the similarity search.
    """
    valid_collection = []
    i = 0
    total_items = len(chunk_collection)

    while i < total_items:
        current_item = chunk_collection[i]
        if len(current_item["text"]) >= min_length:
            valid_collection.append(current_item)
        i += 1

    return valid_collection


def load_corpus_documents(corpus_path: str) -> list:
    """
    Recursively reads all supported text files from the corpus folder.
    """
    print("\nLoading corpus documents...", file=sys.stderr)
    scanned_documents = []

    try:
        # pathlib searches recursively (rglob) nach allen files im corpus
        target_dir = Path(corpus_path)
        all_files = [f for f in target_dir.rglob("*") if is_indexable_file(f)]
        for current_file in tqdm(
            all_files, desc="Loading corpus", file=sys.stderr
        ):
            with open(
                current_file, "r", encoding="utf-8", errors="ignore"
            ) as f_handle:
                full_body_text = f_handle.read()
            normalized = str(current_file).replace("\\", "/")
            if "vllm-0.10.1/" in normalized:
                rel = normalized.split("vllm-0.10.1/", 1)[1]
                normalized = f"data/raw/vllm-0.10.1/{rel}"
            scanned_documents.append(
                {"path": normalized, "text": full_body_text}
            )

        print(
            f"Successfully loaded {len(scanned_documents)} documents "
            "from the corpus!",
            file=sys.stderr,
        )

        if len(scanned_documents) > 0:
            preview = scanned_documents[0]["text"][:100]
            print(
                f"Preview of the first document: {preview}...",
                file=sys.stderr,
            )

    except Exception as e:
        print(f"Error loading corpus: {e}", file=sys.stderr)

    return scanned_documents


def chunk_documents(
    scanned_documents: list, max_chunk_size: int = 2000
) -> list:
    """
    Splits corpus documents into index-tracked chunks using a dual strategy
    for Python files and regular text/markdown files.
    """
    print("\nChunking the documents...", file=sys.stderr)
    max_chunk_size = max(1, max_chunk_size)
    overlap = min(200, max_chunk_size // 5)
    moulinette_chunks = []

    # gehen durch jeden einzelnen textblock (jedes dokument) aus der liste
    for file_record in tqdm(
        scanned_documents, desc="Chunking", file=sys.stderr
    ):
        raw_string = file_record["text"]
        origin_path = file_record["path"]
        text_length = len(raw_string)

        # determine the file type for our dual chunking strategy
        is_python_file = origin_path.endswith(".py")

        start_idx = 0
        while start_idx < text_length:
            max_end = min(start_idx + max_chunk_size, text_length)
            # first strategy pythoncode: stay strictly within max_chunk_size
            if is_python_file:
                if max_end < text_length:
                    newline_pos = raw_string.rfind("\n", start_idx, max_end)
                    end_idx = (
                        newline_pos + 1 if newline_pos > start_idx else max_end
                    )
                else:
                    end_idx = text_length
            # second strategy regular text and markdown
            else:
                if max_end < text_length:
                    sp = raw_string.rfind("\n\n", start_idx, max_end)
                    if sp <= start_idx:
                        sp = raw_string.rfind(" ", start_idx, max_end)
                    end_idx = sp + 1 if sp > start_idx else max_end
                else:
                    end_idx = text_length

            text_slice = raw_string[start_idx:end_idx]

            # the ticket for moulinette, wir merken uns die exakten positionen
            moulinette_ticket = {
                "file_path": origin_path,
                "first_character_index": start_idx,
                "last_character_index": start_idx + len(text_slice),
                "text": text_slice,
            }
            moulinette_chunks.append(moulinette_ticket)

            if end_idx >= text_length:
                break
            # we jump with overlap for the next chunk
            start_idx = max(start_idx + 1, end_idx - overlap)

    cleaned_chunks = discard_invalid_chunks(moulinette_chunks, 50)

    clean_idx = 0
    while clean_idx < len(cleaned_chunks):
        current_text = cleaned_chunks[clean_idx]["text"]
        cleaned_chunks[clean_idx]["text"] = sanitize_text_segment(current_text)
        clean_idx += 1

    print(
        f"Successfully cut and cleaned documents into "
        f"{len(cleaned_chunks)} smart chunks",
        file=sys.stderr,
    )

    if len(cleaned_chunks) > 0:
        first_c = cleaned_chunks[0]
        print(
            f"First chunk info -> File: {first_c['file_path']}, "
            f"Start: {first_c['first_character_index']}, "
            f"End: {first_c['last_character_index']}",
            file=sys.stderr,
        )

    return cleaned_chunks


def build_bm25_index(chunks_list: list) -> dict:
    """
    Builds a BM25 inverted index (postings, doc lengths, IDF) across chunks.
    """
    print("\nBuilding lexical BM25 index...", file=sys.stderr)
    total_chunks = len(chunks_list)
    doc_lengths: List[int] = []
    postings: dict = {}
    word_document_counter: dict = {}

    for idx, chunk in enumerate(
        tqdm(chunks_list, desc="Indexing BM25", file=sys.stderr)
    ):
        combined = f"{chunk['file_path']} {chunk['text']}"
        tokens = tokenize_text(combined)
        doc_lengths.append(len(tokens))
        tf_map: dict = {}
        for word in tokens:
            tf_map[word] = tf_map.get(word, 0) + 1
        for word, tf in tf_map.items():
            word_document_counter[word] = (
                word_document_counter.get(word, 0) + 1
            )
            postings.setdefault(word, []).append([idx, tf])

    avg_len = sum(doc_lengths) / total_chunks if total_chunks > 0 else 1.0
    idf_register = {
        w: math.log(((total_chunks - df + 0.5) / (df + 0.5)) + 1.0)
        for w, df in word_document_counter.items()
    }
    return {
        "chunks": chunks_list,
        "doc_lengths": doc_lengths,
        "avg_doc_len": avg_len,
        "idf_dict": idf_register,
        "postings": postings,
    }


def save_processed_data(data_to_save: dict, output_filename: str) -> None:
    """
    Saves the created index safely to the disk.
    """
    target_path = Path(output_filename)
    try:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as f_handle:
            json.dump(data_to_save, f_handle)
        print(
            f"\nData successfully exported to: {target_path}",
            file=sys.stderr,
        )
    except OSError as err:
        print(f"Error saving index: {err}", file=sys.stderr)
