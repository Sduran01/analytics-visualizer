from app.models.openai_llm import OpenAIEmbedder
from app.models.base_llm import BaseEmbedder

class Embedder:
    def __init__(self, model:BaseEmbedder):
        if model is None:
            raise ValueError('model can not be none')
        self.model = model

    def embed(self, query_texts:str | list[str])->list[list[float]]:

        embeddings = self.model.generate(query_texts=query_texts)
        
        return embeddings
        


if __name__ == "__main__":
    model = Embedder()
    embeddings = model.embed("how are you")
    print(len(embeddings[0]))