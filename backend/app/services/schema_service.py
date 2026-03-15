from sqlalchemy import create_engine, inspect
from app.settings.config import Config
from pydantic import field_validator, create_model
from typing import Literal
from app.schemas.query_schema import ConstructedQuery
import sqlalchemy



config = Config()



def load_schema():
   
    if not config.DB_URL:
        raise ValueError('DB_URL from the env file is missing')
    
    engine = create_engine(config.DB_URL)
    inspector = inspect(engine)

    return inspector

def get_schema(inspector: sqlalchemy.engine.reflection.Inspector)-> dict:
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

    

def build_dynamic_query_model(schema: dict):

    tables = set(schema.keys())

    class DynamicQuery(ConstructedQuery):

        @field_validator("schema")
        def validate_schema(cls, v):

            if v is None:
                return v

            for table in v.tables:

                if table.name not in tables:
                    raise ValueError(f"Invalid table {table.name}")

                valid_columns = schema[table.name]

                for col in table.columns:
                    if col.name not in valid_columns:
                        raise ValueError(
                            f"{col.name} not in table {table.name}"
                        )

            return v

    return DynamicQuery





if __name__ == "__main__":
    inspector = load_schema()
    schema = get_schema(inspector)
    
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


