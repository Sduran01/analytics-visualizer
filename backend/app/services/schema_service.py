from sqlalchemy import create_engine, inspect, text
from app.settings.config import Config
from app.rag.embedder import Embedder
from app.rag.vector_store import VectorStore
from pydantic import field_validator, create_model, BaseModel, model_validator
from typing import Literal, Type, Any
from app.schemas.query_schema import ConstructedQuery
import sqlalchemy
import pprint 

class Database:
    pass
class Schema:
    pass


config = Config()

engine = create_engine(config.DB_URL)

# class Database:
#     def __init__(self, )

class DBSchema:
    def __init__(self):
        
        if not config.DB_URL:
            raise ValueError('DB_URL from the env file is missing')
        self.engine = create_engine(config.DB_URL)
   
        self.inspector = inspect(engine)

    def execute_sql(self,query:str)-> dict[str, Any]:
    
        with self.engine.connect() as connection:
            result = connection.execute((text(query)))
        
            #map to dict
            rows = [dict(row._mapping) for row in result]

        return rows
    def get_schema_map(self) -> dict[str, list[str]]:
        """
        Returns:
        {
            "users": ["id","name","email"],
            "orders": ["id","price","user_id"]
        }
        """
        table_names = self.inspector.get_table_names()
        schema = {}

        for table_name in table_names:
            columns = self.inspector.get_columns(table_name)
            schema[table_name] = [col["name"] for col in columns]

        return schema
    def schema_to_documents(self) -> list[dict]:
        documents = []

        tables = self.inspector.get_table_names()

        for table in tables:
            columns = self.inspector.get_columns(table)

            column_text = []

            for col in columns:
                name = col["name"]
                col_type = str(col["type"])

                column_text.append(f"{name} ({col_type})")

            doc = f"""
    Table: {table}

    Columns:
    {", ".join(column_text)}
    """

            documents.append({
                "text": doc.strip(),
                "metadata": {
                    "type": "table_schema",
                    "table": table
                }
            })

        return documents

# def execute_sql(query:str)-> dict[str, Any]:
    
#     with engine.connect() as connection:
#         result = connection.execute((text(query)))
    
#         #map to dict
#         rows = [dict(row._mapping) for row in result]

#     return rows

# def load_schema():
   
#     if not config.DB_URL:
#         raise ValueError('DB_URL from the env file is missing')
    
   
#     inspector = inspect(engine)

#     return inspector

# def get_schema_map(inspector: sqlalchemy.engine.reflection.Inspector)-> dict:
#     """
#         Returns:
#         {
#             "users": ["id","name","email"],
#             "orders": ["id","price","user_id"]
#         }

#     """
#     table_names = inspector.get_table_names()
#     schema = {}

#     for table_name in table_names:
#         columns = inspector.get_columns(table_name)
        
#         schema[table_name] = [col["name"] for col in columns]
    
   
#     return schema

    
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

def get_schema_to_documents(inspector:sqlalchemy.engine.reflection.Inspector):

    documents = []

    tables = inspector.get_table_names()

    for table in tables:

        columns = inspector.get_columns(table)

        column_text = []

        for col in columns:
            name = col["name"]
            col_type = str(col["type"])

            column_text.append(f"{name} ({col_type})")

        doc = f"""
        Table: {table}

        Columns:
        {", ".join(column_text)}
        """

        documents.append({
            "text": doc,
            "metadata": {
                "type": "table_schema",
                "table": table
            }
        })

    return documents

def get_join_documents(inspector:sqlalchemy.engine.reflection.Inspector):

    documents = []

    tables = inspector.get_table_names()

    for table in tables:

        fks = inspector.get_foreign_keys(table)

        for fk in fks:

            ref_table = fk["referred_table"]
            local_cols = fk["constrained_columns"]
            ref_cols = fk["referred_columns"]

            join_text = f"""
            Join relationship:

            {table}.{local_cols[0]} = {ref_table}.{ref_cols[0]}
            """

            documents.append({
                "text": join_text,
                "metadata": {
                    "type": "join",
                    "tables": [table, ref_table]
                }
            })

    return documents


#TODO this function is incomplete
def ingest_schema_to_vector_store(
    inspector:sqlalchemy.engine.reflection.Inspector,
    embedder:Embedder,
    vector_store:VectorStore,
    collection_name:str
) -> None:
    """
    Extracts schema + join documents, embeds them, and stores them in the vector store.
    """

    # 1. Generate documents
    schema_docs = get_schema_to_documents(inspector)
    join_docs = get_join_documents(inspector)

    documents = schema_docs + join_docs

    if not documents:
        raise ValueError("No documents generated from schema")

    # 2. Extract text + metadata
    texts = [doc["text"] for doc in documents]
    metadatas = [doc["metadata"] for doc in documents]

    # 3. Generate embeddings
    embeddings = embedder.generate(texts)

    
    # if len(embeddings) != len(texts):
    #     raise ValueError("Mismatch between texts and embeddings")

    # 4. Store in vector DB
    vector_store.add(
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )


if __name__ == "__main__":
    
    inspector = load_schema()
    
    # 2. Extract the column mapping
    # schema_map = get_schema_map(inspector)
    schema = {}

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)

        schema[table_name] = {
            col["name"]: "UNKNOWN"  # type doesn't really matter
            for col in columns
        }
    query =  """
        SELECT c.first_name, c.last_name
FROM customer c
WHERE 11.00 < (
    SELECT MAX(amount)
    FROM payment
    WHERE customer_id = c.customer_id
);
        """


    data = extract_tables_and_columns(query, schema)

    print(data)


