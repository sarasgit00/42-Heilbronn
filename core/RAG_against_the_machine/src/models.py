from typing import List
from pydantic import BaseModel  # pydantic for moulinette structure


class MinimalSource(BaseModel):
    """Pointer to a specific character span inside a source file."""

    file_path: str
    first_character_index: int
    last_character_index: int


class UnansweredQuestion(BaseModel):
    """Single input question loaded from a RAG evaluation dataset."""

    question_id: str
    question: str


class AnsweredQuestion(BaseModel):
    """Single question paired with its generated answer."""

    question_id: str
    question: str
    answer: str


class RagDataset(BaseModel):
    """Container for a batch of unanswered evaluation questions."""

    rag_questions: List[UnansweredQuestion]


class MinimalSearchResults(BaseModel):
    """Retrieved source spans for a single query."""

    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]


class MinimalAnswer(MinimalSearchResults):
    """Retrieved sources plus generated answer for a single query."""

    answer: str


class StudentSearchResults(BaseModel):
    """Top-level JSON schema expected for search and search_dataset."""

    search_results: List[MinimalSearchResults]
    k: int


class StudentSearchResultsAndAnswer(BaseModel):
    """Top-level JSON schema expected for answer and answer_dataset."""

    search_results: List[MinimalAnswer]
    k: int
