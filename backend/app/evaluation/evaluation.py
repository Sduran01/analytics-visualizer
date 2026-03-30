from sqlalchemy import text, create_engine
from sqlglot import parse_one, exp
from sqlglot.optimizer.qualify import qualify
from sqlglot.optimizer.scope import build_scope
from app.settings.config import Config
from typing import Any
from collections import Counter, defaultdict
from app.services.schema_service import DBSchema
config = Config()

engine = create_engine(config.DB_URL)


# class QuerySchema:
#     def __init__(self):
#         pass


def extract_tables_and_columns(sql: str, schema: dict, dialect:str):
    # Step 1: Parse + qualify
    expression = qualify(parse_one(sql, dialect=dialect), schema=schema)

    # Step 2: Build scope tree
    root = build_scope(expression)

    tables = set()
    columns = defaultdict(set)

    # Step 3: Traverse ALL scopes (handles subqueries, CTEs, etc.)
    for scope in root.traverse():

        # ---- TABLE EXTRACTION ----
        for alias, source in scope.sources.items():
            if isinstance(source, exp.Table):
                real_table = source.name
                tables.add(real_table)

        # ---- COLUMN EXTRACTION ----
        for column in scope.columns:
            table = column.table
            col_name = column.name

            # Resolve alias -> real table
            print(f'column: {column} scope.source:{scope.sources} scope:{scope}')
            if table in scope.sources:
                source = scope.sources[table]
                

                if isinstance(source, exp.Table):
                    real_table = source.name
                    columns[real_table].add(col_name)

    return {
        "tables": sorted(tables),
        "columns": {k: sorted(v) for k, v in columns.items()}
    }



#this normalizes results into a consistent format when retrieving the results from a database
def format_database_results_(rows: list[dict[str, Any]]) -> Counter:
     
    
    return Counter(
        tuple(sorted(row.items()))
        for row in rows
    )


if __name__ == '__main__':
    # result = normalize_results(execute_sql('select * from customer limit 5'))
    # result2 = normalize_results(execute_sql('select * from customer limit 5'))
    # print(accuracy_metric([result], [result2]))
    db_schema = DBSchema()
    query  = "SELECT fake_column FROM actor"

    

    print(extract_tables_and_columns(query, db_schema.as_sqlglot_schema(), 'mysql'))
