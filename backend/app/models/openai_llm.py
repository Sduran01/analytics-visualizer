from openai import OpenAI
from app.models.base_llm import BaseLLM
from pydantic import BaseModel
from dotenv import load_dotenv
from app.schemas.query_schema import ConstructedQuery
from typing import Type, List, Dict, Any
#loads all variables from your .env file into the current environment
load_dotenv()

class OpenAILLM(BaseLLM):
    def __init__(self, llm:str="gpt-4o-mini"):
        self.client=OpenAI()
        print(llm)
        self.llm=llm
    
    

    def generate(self, prompt:List[Dict[str, Any]], schema: Type[BaseModel] | None =None) -> str | BaseModel:
        print('schema openaillm', schema)
        if schema:
        
            response = self.client.responses.parse(
                model=self.llm,
                input=prompt,
                text_format=schema
            )
            
            return response.output_parsed
        
        response = self.client.responses.create(
            model=self.llm,
            input=prompt
        )
        return response.output_text
    

        
            
        
        

if __name__ == "__main__":

    prompt = [
            {
                "role": "system",
                "content": """
        You are an analytics query interpreter.

        Your job is to analyze a user's analytics question and extract its analytical intent.

        Do NOT generate SQL.

        Instead, convert the user's question into a clear semantic representation that captures the meaning of the query.

        Guidelines:
        - Rewrite the query as a clear semantic description.
        - Identify the user's analytical intent.
        - Focus on the analytical meaning, not the exact wording.
        - Do not add information that is not implied by the query.
        """
            },
            {
                "role": "user",
                "content": "find the average for revenue from january to august for 2025"
            }
        ]
    model = OpenAILLM()
    output = model.generate(prompt, ConstructedQuery)
    print(f'output type {type(output)}')
    print(output)
    # metadata = {
    
    #     "semantic_query":output.semantic_query,
    #     "intention":output.intention
    # }
    # query = "find the average for revenue from january to august for 2025"
    # print("\n\nPrompt:")
    # pprint.pp(prompt, compact=True, width=100)

    # print("\nOutput:")
    # pprint.pp(metadata, compact=True)
