from abc import ABC, abstractmethod


class AIProvider(ABC):

    @abstractmethod
    def chat(self, conversation: str) -> str:
        pass