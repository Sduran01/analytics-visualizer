from app.rag.constructor import QueryConstructor
from app.rag.embedder import Embedder
from app.rag.retriever import Retriever
from  app.rag.vector_store import VectorStore
from app.rag.generator import SQLGenerator
from app.schemas.query_schema import ConstructedQuery, AnalyticsQuery
from app.models.openai_llm import OpenAILLM, OpenAIEmbedder
from app.prompts.query_prompt import get_generator_prompt
from app.services.schema_service import get_validated_query_model

from main import app
from app.utils.constructor_response import parse_contructor_response


class RagPipeline():
    def __init__(self, chroma_client):
        if chroma_client is None:
            raise ValueError('chroma_client needs to be provided')
        self.chroma_client = chroma_client

    def __call__(self, query:str, collection_name:str):
        query = AnalyticsQuery(query=query)
        llm_model = OpenAILLM()
        embedder_model = OpenAIEmbedder()

        constructed_query = get_validated_query_model()

        constructor = QueryConstructor(llm_model)
        constructed_query = constructor.construct(query, constructed_query)
        semantic_query = constructed_query.semantic_query
        print(constructed_query)

        embedder = Embedder(embedder_model)
        embeddings = embedder.embed(semantic_query)
        
        
        vector_store = VectorStore(self.chroma_client)

        retriever = Retriever(vector_store)
        context = retriever.retrieve(embeddings, collection_name)
        

        parsed_response = parse_contructor_response(constructed_query)
        
        db_tables = parsed_response['tables']
        db_columns = parsed_response['columns']
        
        generator_prompt = get_generator_prompt(semantic_query, context,db_tables, db_columns)
        print(generator_prompt)
        generator = SQLGenerator(llm_model)

        output = generator.generate(generator_prompt)


        print('\n\n')
        print(f'query: {queries[0]}')
        print('\n',end="")
        print(f'constructed query: {semantic_query}')
        print('\n',end="")
        print('generated sql:')
        print(output)

        return output
        
        


if __name__ == "__main__":
    queries = ["get all actorsss that have played in an action_ movie", 
               "give me the average rental amount across all customers"]
    collection_name = "example_1_sakila"
    
    chroma_client = app.state.chroma_client
    pipeline = RagPipeline(chroma_client)
    for i in range(len(queries)):
        
        output = pipeline(queries[i], collection_name)
        
    
     

