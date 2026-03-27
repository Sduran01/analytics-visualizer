from app.models.base_llm import BaseLLM




class SQLGenerator:
    def __init__(self, model:BaseLLM):
        if model is None:
            raise ValueError("model cannot be None")
        self.model = model

    def generate(self, prompt: str):
        return self.model.generate(prompt)


if __name__ == "__main__":
    queries = ["get all actorsss that have played in an action_ movie"]
    collection_name = "example_1_sakila"
    
    
     

