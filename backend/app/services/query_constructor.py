from app.schemas.query_schema import AnalyticsQueryRequest
from app.schemas.query_schema import ConstructedQuery
from app.models.base_llm import BaseLLM

class QueryConstructor():
    def __init__(self, llm: BaseLLM):
        self.llm = llm
        
        

    def construct(self, query: AnalyticsQueryRequest) -> ConstructedQuery:

        
        return query

if __name__ == "__main__":
    try:
        query = AnalyticsQueryRequest(query="get all revenue values")
        query_constructor = QueryConstructor('model_example')
        constructed_query = query_constructor.construct(query)
        print(constructed_query)
    except Exception as e:
        print("failed to enter a valid query: ", e)


 