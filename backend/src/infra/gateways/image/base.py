from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class GeneratedImage:
    data: bytes
    model: str
    mime: str = "image/png"


@dataclass
class ReferenceImage:
    data: bytes
    mime: str = "image/png"
    label: str = ""


class ImageProvider(ABC):
    supports_reference: bool = False

    @abstractmethod
    def generate_batch(
        self, prompt: str, n: int, references: list[ReferenceImage] | None = None
    ) -> list[GeneratedImage]: ...
