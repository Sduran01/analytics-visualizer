from app.rag.constructor import QueryConstructor
from app.rag.embedder import Embedder
from app.rag.retriever import Retriever
from  app.rag.vector_store import VectorStore
from app.rag.generator import SQLGenerator
from app.schemas.query_schema import ConstructedQuery, AnalyticsQuery
from app.models.openai_llm import OpenAILLM, OpenAIEmbedder
from app.prompts.query_prompt import get_generator_prompt
from app.services.schema_service import DBSchema, execute_sql
from app.utils.constructor_response import parse_contructor_response
from typing import Type
from pydantic import BaseModel

class RAGPipeline:
    def __init__(
        self,
        constructor,
        embedder,
        retriever,
        generator,
    ):
        self.constructor = constructor
        self.embedder = embedder
        self.retriever = retriever
        self.generator = generator

    def run(self, query: str, collection_name: str, dynamic_schema: Type[BaseModel]):
        # ---- STEP 1: Construct ----
        analytics_query = AnalyticsQuery(query=query)

        constructed_query = self.constructor.construct(analytics_query, dynamic_schema)
        semantic_query = constructed_query.semantic_query

        # ---- STEP 2: Embed ----
        embeddings = self.embedder.embed(semantic_query)

        # ---- STEP 3: Retrieve ----
        context = self.retriever.retrieve(embeddings, collection_name)

        # ---- STEP 4: Parse schema hints ----
        parsed_response = parse_contructor_response(constructed_query)
        db_tables = parsed_response["tables"]
        db_columns = parsed_response["columns"]

        # ---- STEP 5: Generate SQL ----
        generator_prompt = get_generator_prompt(
            semantic_query,
            context,
            db_tables,
            db_columns,
        )

        generated_sql = self.generator.generate(generator_prompt)

        # ---- STEP 6: Execute ----
        try:
            result = execute_sql(generated_sql)
            success = True
            error = None
        except Exception as e:
            result = None
            success = False
            error = str(e)

        # ---- RETURN STRUCTURED OUTPUT ----
        return {
            "constructed": constructed_query,
            "retrieved": context,
            "generated_sql": generated_sql,
            "execution_result": result,
            "success": success,
            "error": error,
        }
        
        


if __name__ == "__main__":
    queries = "return me the keyword, which have been contained by the most number of papers by \" H. V. Jagadish \" .",
    collection_name = "academic"
    
   
        
    
     

