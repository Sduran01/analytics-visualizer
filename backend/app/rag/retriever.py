from app.rag.vector_store import VectorStore
from typing import Any

class Retriever:
    def __init__(self, vector_store: VectorStore):
         
        if vector_store is None:
            raise ValueError('vector_store cannot be None')
        
        self.vector_store = vector_store
    #TODO include the case in which the user does not embed the input
    def retrieve(self,
                 embeddings: list[list[float]],
                 metadatas: list[dict[str, Any]] | None,
                 collection_name:str,
                 k_values: int = 5)-> list[dict[str, Any]]:
        
        if len(embeddings) == 0:
            raise ValueError("embeddings cannot be empty")
        
        collection = self.vector_store.get_collection(collection_name)

        return collection.search(query_embeddings=embeddings,
                                 metadatas=metadatas,         
                                         k_values=k_values)

from main import app
from app.rag.embedder import Embedder
from app.models.openai_llm import OpenAIEmbedder
if __name__ == "__main__":
    vector_store = VectorStore(app.state.chroma_client)
    retriever = Retriever(vector_store)

    collection_name =  "academic"
        
    query =  "return me the keyword, which have been contained by the most number of papers by \" H. V. Jagadish \" .",

    embedder = Embedder(OpenAIEmbedder())
    query_embeddings = embedder.embed(query)
    
    print(len(query_embeddings[0]))
    results = retriever.retrieve(query_embeddings[0],
                                  metadatas={"type": "sql_example"}, 
                                  collection_name=collection_name)
    
    
    


    for doc in results['documents'][0]:
        print(doc.split('\n')[1].strip())
   
    