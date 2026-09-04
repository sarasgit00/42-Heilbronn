from abc import ABC, abstractmethod


class TransformCapability(ABC):
    def __init__(self) -> None:
        self.transformed = False

    @abstractmethod
    def transform(self) -> str:
        """Return a transform action message and persist state."""

    @abstractmethod
    def revert(self) -> str:
        """Return a revert action message and persist state."""
