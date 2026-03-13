from openai import OpenAI
from app.llm.base_llm import BaseLLM
from dotenv import load_dotenv

#loads all variables from your .env file into the current environment
load_dotenv()

class OpenAILLM(BaseLLM):
    def __init__(self, llm:str="gpt-4o-mini"):
        self.client = OpenAI()
        self.llm = llm

    def generate(self, query:str) -> str:
        response = self.client.responses.create(
            model=self.llm,
            input=query
        )
        
        return response.output_text
        

if __name__ == "__main__":
    model = OpenAILLM()
    output = model.generate("what is rag?")
    print(f'output: {output[:20]}')