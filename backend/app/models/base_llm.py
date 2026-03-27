from abc import ABC, abstractmethod
from typing import Any, Type
from pydantic import BaseModel


class BaseLLM(ABC):

    @abstractmethod
    def generate(self, prompt:str | list[dict[str, str]]) -> str:
        pass
    @abstractmethod
    def generate_structured(self, prompt:str | list[dict[str,str]],
                             schema:Type[BaseModel]) -> BaseModel:
        pass

class BaseEmbedder(ABC):
    
    @abstractmethod
    def generate(self, query_texts:str | list[str]) -> list[list[float]]:
        pass