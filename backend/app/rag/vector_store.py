
from typing import Any, Optional, Union
class VectorStore:
    def __init__(self, client):
        
        self.client = client
        
    #TODO create a type for collection_name
    def get_collection(self, collection_name:str):
        collection = self.client.get_collection(name=collection_name)
        return Collection(collection)
    
    def get_collections(self,collection_names:list[str]):
        collections = [Collection(self.client.get_collection(name=name)) for name in collection_names]
        return collections
    
    def add_collection(self, collection_name:str):
        
        _ = self.client.create_collection(name=collection_name)
        # print('collection was successfully added')


class Collection:
    def __init__(self, collection):
        self.collection = collection
    
    def search(self, query_embeddings:list[list[float]],  k_values:int):
        return self.collection.query(
            query_embeddings=query_embeddings,
            n_results=k_values
        )

    def add(self, 
            ids: list[str], 
            documents: list[str], 
            metadatas: list[dict[str,Any]] | None = None):
        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )

        