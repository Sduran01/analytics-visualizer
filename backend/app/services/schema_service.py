from sqlalchemy import create_engine, inspect, text
import sqlalchemy
from app.settings.config import Config
from app.rag.embedder import Embedder
from app.rag.vector_store import Collection, VectorStore
from pydantic import field_validator, create_model, BaseModel, model_validator
from typing import Literal, Type, Any
from app.schemas.query_schema import ConstructedQuery
import pprint 
from pathlib import Path
import json

#alias
Schema = dict[str, dict[str, dict[str, str]]]

class Database:
    pass
# class Schema:
#     pass


config = Config()

engine = create_engine(config.DB_URL)

# class Database:
#     def __init__(self, )

def execute_sql(self,query:str)-> dict[str, Any]:
        """

        """
        with self.engine.connect() as connection:
            result = connection.execute((text(query)))
        
            #map to dict
            rows = [dict(row._mapping) for row in result]

        return rows

class DBSchema:
    def __init__(self):
        
        if not config.DB_URL:
            raise ValueError('DB_URL from the env file is missing')
        self.engine = create_engine(config.DB_URL)
   
        self.inspector = inspect(engine)
        self._schema = self._load_schema()
    

    def _load_schema(self) -> Schema:
        """
         Loads the database schema using the SQLAlchemy inspector.

        Returns:
            dict[str, dict[str, dict[str, str]]]:
                A mapping of table names to their columns and metadata.

            Format:
            {
                "table_name": {
                    "column_name": {
                        "type": "COLUMN_TYPE"
                    },
                    ...
                },
                ...
            }

        """
        schema = {}

        for table in self.inspector.get_table_names():
            columns = self.inspector.get_columns(table)
            schema[table] = {
                col["name"]: {"type": str(col["type"])}
                for col in columns
            }
        return schema
    
    def as_table_columns(self):
        return {
            table: list(cols.keys())
            for table, cols in self._schema.items()
        }

    def as_sqlglot_schema(self):
        return {
            table: {
                col: meta["type"]
                for col, meta in cols.items()
            }
            for table, cols in self._schema.items()
        }
    
    @property
    def schema(self):
        return self._schema

    # def execute_sql(self,query:str)-> dict[str, Any]:
    #     """

    #     """
    #     with self.engine.connect() as connection:
    #         result = connection.execute((text(query)))
        
    #         #map to dict
    #         rows = [dict(row._mapping) for row in result]

    #     return rows
    # def get_schema_map(self) -> dict[str, list[str]]:
    #     """
    #     Returns:
    #     {
    #         "users": ["id","name","email"],
    #         "orders": ["id","price","user_id"]
    #     }
    #     """
    #     table_names = self.inspector.get_tables_names()
    #     schema = {}

    #     for table_name in table_names:
    #         columns = self.inspector.get_columns(table_name)
    #         schema[table_name] = [col["name"] for col in columns]

    #     return schema
    def get_schema_to_documents(self) -> list[dict]:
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

    def get_join_documents(self) -> list[dict]:
        documents = []
        tables = self.inspector.get_table_names()

        for table in tables:
            fks = self.inspector.get_foreign_keys(table)

            for fk in fks:
                ref_table = fk["referred_table"]
                local_cols = fk["constrained_columns"]
                ref_cols = fk["referred_columns"]

                for local_col, ref_col in zip(local_cols, ref_cols):
                    join_text = f"""
Join relationship between tables:
{table}.{local_col} = {ref_table}.{ref_col}
"""

                    documents.append({
                        "text": join_text.strip(),
                        "metadata": {
                            "type": "join",
                            "tables": [table, ref_table],
                            "relationship": f"{table}.{local_col}={ref_table}.{ref_col}"
                        }
                    })

        return documents

    
    def get_dynamic_query_model(self) -> type[ConstructedQuery]:

        schema = self.as_table_columns()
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




#TODO this function is incomplete
def ingest_schema_to_vector_store(
    db_schema: DBSchema,
    embedder:Embedder,
    collection:Collection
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

#get all spider training database names
def get_spider_database_names()->list[str]:
    path = Path('./data/spider_data/database')

    database_names = [x.name for x in path.iterdir() if x.is_dir()]
    return database_names


from main import app

def add_spider_collections()->None:
    vector_store = VectorStore(app.state.chroma_client)
     
    database_names = get_spider_database_names()

    for name in database_names:
        
        vector_store.add_collection(name)
    print('collections have been added!')
    print(f'vector_store count: {len(vector_store)}')


def get_sql_knowledge_records():
    current_file_dir = Path(__file__).resolve().parent 
    
    # 2. Go up two levels to reach the 'backend' root:
    #    .parent takes you to 'app', .parent.parent takes you to 'backend'
    backend_root = current_file_dir.parent.parent 
    
    # 3. Now build the path from the backend root
    path = backend_root / 'data' / 'processed_spider_data' / 'spider_processed.json'

    if not path.exists():
        raise FileNotFoundError(f'{path.resolve()} does not exist')
    with open(path) as file:
        records = json.load(file)

    #return all knowledge records
    return records['knowledge']

from app.models.openai_llm import OpenAIEmbedder
#TODO I need to define the types for the documents in the vector store
def add_sql_knowledge(records: list[dict[str, str]]):
    vector_store = VectorStore(app.state.chroma_client)
    #get all spider training database names
    database_names = get_spider_database_names()
    
    collections = vector_store.get_collections(database_names)

    # ---- GROUP RECORDS BY DB ----
    grouped = {}
    for record in records:
        db_id = record["db_id"]
        grouped.setdefault(db_id, []).append(record)

    embedder = Embedder(OpenAIEmbedder())
    # ---- BATCH INSERT PER DB ----
    for db_id, group in grouped.items():
        cur_collection = collections[db_id]

        documents = []
        metadatas = []
        ids = []

        for record in group:
            doc = f"""
            Natural language question:
            {record["question"]}

            SQL query:
            {record["query"]}
            """.strip()

            documents.append(doc)

            metadatas.append({
                "type": "sql_example",
                "db_id": record["db_id"]
            })

            ids.append(record["id"])
        
        
        embeddings = embedder.embed(
            documents
        )

        
        cur_collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )

    print('knowledge has been loaded!')
    try:
        for name, collection in collections.items():
            print(f'collection: {name}, count: {len(collection)}')
    except Exception as e:
        print(f'Error occurred while printing collection counts: {e}')


def delete_spider_collections():
    vector_store = VectorStore(app.state.chroma_client)
    database_names = get_spider_database_names()
    
    for name in database_names:
        vector_store.delete_collection(name)
    
    print('collections have been deleted!')
    print(f'vector_store count: {len(vector_store)}')
# def get_knowledge_database_lengths():
#     records = get_sql_knowledge_records()



if __name__ == "__main__":
    pass

    
    

    
    
    
    
     
