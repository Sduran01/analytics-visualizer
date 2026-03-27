from pydantic import BaseModel, Field, create_model, ConfigDict
from typing import TypedDict, Literal, Union, List, Annotated
from enum import Enum


class AnalyticsQuery(BaseModel):
    query: str

class ColumnDB(BaseModel):
    name: str

class TableDB(BaseModel):
    name: str
    columns: list[ColumnDB]

# class SchemaDB(BaseModel):
#     tables: list[TableDB]


class ConstructedQuery(BaseModel):
    semantic_query: str
    intention: list[Literal['aggregation', 
                       'grouped_aggregation',
                       'trendy_analysis',
                       'correlation', 
                       'average']]
    # schema: SchemaDB  | None = None
    tables: list[TableDB] | None = None
    columns: list[ColumnDB] | None = None








if __name__ == "__main__":
    pass
 