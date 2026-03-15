from app.schemas.query_schema import AnalyticsQueryRequest
from app.schemas.query_schema import ConstructedQuery
from app.models.base_llm import BaseLLM
from app.models.openai_llm import OpenAILLM
from app.prompts.query_prompt import get_constructor_prompt
from app.services.schema_service import get_validated_query_model
from pydantic import BaseModel
from typing import Type

class QueryConstructor():
    def __init__(self, llm: BaseLLM):
        self.llm = llm
        
        

    def construct(self, query: AnalyticsQueryRequest, schema: Type[ConstructedQuery] | None =None) -> ConstructedQuery | str:
       
        
        prompt = get_constructor_prompt(query.query, schema is not None)
        output = self.llm.generate(prompt, schema)
        return output
        
        

if __name__ == "__main__":
    try:
        query_constructor = QueryConstructor(OpenAILLM())
        query_request = AnalyticsQueryRequest(query="get the average amount per rentaladf for every customerasd")
        DynamicConstructedQuery = get_validated_query_model()
        print(query_request)
        output = query_constructor.construct(query_request, DynamicConstructedQuery)
        print(output)

    except Exception as e:
        print("failed to enter a valid query: ", e)


 