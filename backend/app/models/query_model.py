from pydantic import BaseModel

class AnalyticsQueryRequest(BaseModel):
    query: str


