from abc import ABC, abstractmethod


class AIProvider(ABC):
    @abstractmethod
    def generate_content(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 1024,
        json_mode: bool = False,
    ) -> str: ...
