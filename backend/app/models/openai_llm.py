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
    

    def generate(self,prompt:str |List[Dict[str, str]], ) -> str:
        
        response = self.client.responses.create(
            model=self.model,
            input=prompt
        )
        return response.output_text
    
    def generate_structured(self,
                            prompt: str| List[Dict[str, str]],
                            schema: Type[BaseModel]) -> BaseModel:
        response = self.client.responses.parse(
                model=self.model,
                input=prompt,
                text_format=schema
            )
        return response.output_parsed
    


        
    

class OpenAIEmbedder(BaseEmbedder):
    def __init__(self, model:str='text-embedding-3-small'):
        self.client = OpenAI()
        self.model = model

    def generate(self, query_texts:str | list[str])-> list[list[float]]:

        

        response = self.client.embeddings.create(
            input=query_texts,
            model=self.model
        )
       

        embeddings = [elem.embedding for elem in response.data]
        
        return embeddings
        
        
from app.prompts.query_prompt import get_constructor_prompt

if __name__ == "__main__":
    embedding_model = OpenAIEmbedder()
    llm_model = OpenAILLM()

    inputs = ["how are you doing", get_constructor_prompt('get the top 10 employees of the month')]
    outputs = []
    for query in inputs:
        outputs.append(llm_model.generate_structured(query, ConstructedQuery))

    for output in outputs:
        print(output)
   
    
    
