from sqlalchemy import create_engine, inspect
from app.settings.config import Config
from pydantic import field_validator, create_model, BaseModel, model_validator
from typing import Literal, Type
from app.schemas.query_schema import ConstructedQuery
import sqlalchemy



config = Config()



def load_schema():
   
    if not config.DB_URL:
        raise ValueError('DB_URL from the env file is missing')
    
    engine = create_engine(config.DB_URL)
    inspector = inspect(engine)

    return inspector

def get_schema_map(inspector: sqlalchemy.engine.reflection.Inspector)-> dict:
    """
        Returns:
        {
            "users": ["id","name","email"],
            "orders": ["id","price","user_id"]
        }

    """
    table_names = inspector.get_table_names()
    schema = {}

    for table_name in table_names:
        columns = inspector.get_columns(table_name)
        
        schema[table_name] = [col["name"] for col in columns]
    
   
    return schema

    

# def build_dynamic_query_model(schema: dict) -> type[ConstructedQuery]:

#     tables = set(schema.keys())

#     class DynamicQuery(ConstructedQuery):

#         @field_validator("schema")
#         def validate_schema(cls, v):

#             if v is None:
#                 return v

#             for table in v.tables:

#                 if table.name not in tables:
#                     raise ValueError(f"Invalid table {table.name}")

#                 valid_columns = schema[table.name]

#                 for col in table.columns:
#                     if col.name not in valid_columns:
#                         raise ValueError(
#                             f"{col.name} not in table {table.name}"
#                         )

#             return v

#     return DynamicQuery
def build_dynamic_query_model(schema: dict) -> type[ConstructedQuery]:

    # table domain
    table_names = list(schema.keys())
    TableLiteral = Literal[tuple(table_names)]

    # column domain (union of all columns)
    all_columns = sorted({col for cols in schema.values() for col in cols})
    ColumnLiteral = Literal[tuple(all_columns)]

    # dynamic column model
    DynamicColumn = create_model(
        "DynamicColumn",
        name=(ColumnLiteral, ...)
    )

    # dynamic table model
    DynamicTable = create_model(
        "DynamicTable",
        name=(TableLiteral, ...)
    )

    # final query model
    DynamicQuery = create_model(
        "DynamicQuery",
        semantic_query=(str, ...),
        intention=(Literal[
            "aggregation",
            "grouped_aggregation",
            "trendy_analysis",
            "correlation",
            "average"
        ], ...),
        tables=(list[DynamicTable] | None, None),
        columns=(list[DynamicColumn] | None, None),
        __base__=ConstructedQuery
    )

    return DynamicQuery


def get_validated_query_model() -> type[ConstructedQuery]:
    """
    Orchestrates the database inspection and returns a Pydantic 
    model capable of validating queries against the live schema.
    """
    # 1. Get the Inspector
    inspector = load_schema()
    
    # 2. Extract the column mapping
    schema_map = get_schema_map(inspector)
    
    # 3. Build and return the dynamic class
    return build_dynamic_query_model(schema_map)





if __name__ == "__main__":
    inspector = load_schema()
    schema = get_schema_map(inspector)
    
    DynamicQuery = build_dynamic_query_model(schema)
    query = DynamicQuery(
        semantic_query="average order price per user",
        intention="grouped_aggregation",
        schema={
            "tables": [
                {
                    "name": "customer",
                    "columns": [{"name":"customer_id"},{"name":"store_id"}]
                },
                {
                    "name": "city",
                    "columns": [{"name":"city"},{"name":"city_id"}]
                }
            ]
        }
    )
    
    print(query)


