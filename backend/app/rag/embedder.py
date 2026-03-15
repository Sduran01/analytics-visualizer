from app.models.openai_llm import EmbeddingOpenAILLM


class Embedder:
    def __init__(self, model:EmbeddingOpenAILLM):
        self.model = model

    def embed(self, query:str | list[str]):

        embeddings = self.model.generate(query=query)
        return embeddings



if __name__ == "__main__":
    model = Embedder(EmbeddingOpenAILLM())
    embeddings = model.embed("how are you")
    print(embeddings)