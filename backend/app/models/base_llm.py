from abc import ABC, abstractmethod
from typing import Any, Type
from pydantic import BaseModel


class BaseLLM(ABC):

    @abstractmethod
    def generate(self, prompt:list[dict[str, Any]], schema: Type[BaseModel] | None =None) -> str:
        pass

class BaseEmbedder(ABC):
    
    @abstractmethod
    def generate(self, query:str | list[str]) -> list[float]:
        pass