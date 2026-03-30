
from typing import Any, Optional, Union
class VectorStore:
    def __init__(self, client):
        if client is None:
            raise ValueError("vector store client cannot be None")
        self.client = client
        
    #TODO create a type for collection_name
    def get_collection(self, collection_name:str):
        collection = self.client.get_collection(name=collection_name)
        return Collection(collection)

    
    
    def get_collections(self,collection_names:list[str]):
        collections = {name:Collection(self.client.get_collection(name=name)) for name in collection_names}
        return collections
    
    def delete_collection(self, collection_name:str):
        self.client.delete_collection(name=collection_name)

    def add_collection(self, collection_name:str):
        
        _ = self.client.create_collection(name=collection_name)
        # print('collection was successfully added')

    def __len__(self):
        return self.client.count_collections()


class Collection:
    def __init__(self, collection):
        if collection is None:
            raise ValueError("collection cannot be None")
        self.collection = collection
    
    def search(self, query_embeddings:list[list[float]], 
               metadatas: list[dict[str, Any]] | None, 
               k_values:int):
        
        return self.collection.query(
            query_embeddings=query_embeddings,
            where=metadatas,
            n_results=k_values
        )
    def get(
            self,
            ids: str | list[str] | None = None,
            where: dict | None = None,
            limit: int | None = None,
            offset: int = 0
        ):
        return self.collection.get(ids=ids, where=where, limit=limit, offset=offset)
    """record with the same id will be overwritten"""
    def add(self, 
            ids: list[str],
            embeddings: list[list[float]], 
            documents: list[str], 
            metadatas: list[dict[str,Any]] | None = None):
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
    def __len__(self):
        return self.collection.count()


from main import app


if __name__ == "__main__":
    
        collection_name =  "academic"
        
        query =  "return me the keyword, which have been contained by the most number of papers by \" H. V. Jagadish \" .",
        
        vector_store = VectorStore(app.state.chroma_client)
        print(f'vector store count: {len(vector_store)}')
        col = vector_store.get_collection(collection_name)
        print(f'col count: {len(col)}')
       