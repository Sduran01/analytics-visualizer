from app.rag.vector_store import VectorStore


class Retriever:
    def __init__(self, vector_store: VectorStore):
         
        if vector_store is None:
            raise ValueError('vector_store cannot be None')
        
        self.vector_store = vector_store
    #TODO include the case in which the user does not embed the input
    def retrieve(self,
                 embeddings: list[list[float]],
                 collection_name:str,
                 k_values: int = 5)-> list[str]:
        
        if len(embeddings) == 0:
            raise ValueError("embeddings cannot be empty")
        
        return self.vector_store.search(query_embeddings=embeddings, 
                                         collection_name=collection_name,
                                         k_values=k_values)