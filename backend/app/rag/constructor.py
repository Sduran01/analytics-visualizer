from app.schemas.query_schema import AnalyticsQuery
from app.schemas.query_schema import ConstructedQuery
from app.models.base_llm import BaseLLM
from app.models.openai_llm import OpenAILLM
from app.prompts.query_prompt import get_constructor_prompt
from app.services.schema_service import DBSchema
from pydantic import BaseModel
from typing import Type




class QueryConstructor():
    def __init__(self, model: BaseLLM):
        if model is None:
            raise ValueError('model can not be none')

        self.model = model
        
    def construct(
        self,
        query: AnalyticsQuery,
        schema: Type[BaseModel]  
    ) -> ConstructedQuery:

        
        prompt = get_constructor_prompt(query.query)
        output = self.model.generate_structured(prompt, schema=schema)

        return output
        
        

if __name__ == "__main__":

    try:
        query_constructor = QueryConstructor(OpenAILLM())
        query_request = AnalyticsQuery(query="get the average amount per rental for every customer")
        db_schema = DBSchema()
        DynamicConstructedQuery = db_schema.get_dynamic_query_model()
        print(query_request)
        output = query_constructor.construct(query_request, DynamicConstructedQuery)
        print(output)

    except Exception as e:
        print("failed to enter a valid query: ", e)


 