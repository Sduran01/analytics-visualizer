from openai import OpenAI
from app.models.base_llm import BaseLLM, BaseEmbedder
from pydantic import BaseModel
from dotenv import load_dotenv
from app.schemas.query_schema import ConstructedQuery
from typing import Type, List, Dict, Any
#loads all variables from your .env file into the current environment
load_dotenv()

class OpenAILLM(BaseLLM):
    def __init__(self, model:str="gpt-4o-mini"):
        self.client=OpenAI()
        self.model = model
    
    

    def generate(self, prompt:List[Dict[str, Any]], schema: Type[BaseModel] | None =None) -> str | BaseModel:
        
        if schema:
        
            response = self.client.responses.parse(
                model=self.model,
                input=prompt,
                text_format=schema
            )
            
            return response.output_parsed
        
        response = self.client.responses.create(
            model=self.model,
            input=prompt
        )
        return response.output_text
    

class EmbeddingOpenAILLM(BaseEmbedder):
    def __init__(self, model:str='text-embedding-3-small'):
        self.client = OpenAI()
        self.model = model

    def generate(self, query:str | list[str])-> list[list[float]]:
        response = self.client.embeddings.create(
            input=query,
            model=self.model
        )
       

        embeddings = [elem.embedding for elem in response.data]
        
        return embeddings
        
        
        

if __name__ == "__main__":
    embedding_model = EmbeddingOpenAILLM()
    embedding_model.generate(["get the average amount per rental for every customer",
                              'get the total amount'])
    
