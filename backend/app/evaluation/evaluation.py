from sqlalchemy import text, create_engine
from sqlglot import parse_one, exp
from sqlglot.optimizer.qualify import qualify
from sqlglot.optimizer.scope import build_scope
from app.settings.config import Config
from typing import Any
from collections import Counter, defaultdict
config = Config()

engine = create_engine(config.DB_URL)


class QuerySchema:
    def __init__(self):
        pass


    def extract_tables_and_columns(sql: str, schema: dict):
        # Step 1: Parse + qualify
        expression = qualify(parse_one(sql))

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

def accuracy_metric(predicted_result: list[Counter], label_result:list[Counter])->float:
    if predicted_result is None or label_result is None:
        raise ValueError('you must provide a predicted_result and  lable_result')
    
    if len(predicted_result) != len(label_result):
        raise ValueError("length mismatch")
    true_positive = 0

    for pred, label in zip(predicted_result, label_result):
        if pred == label:
            true_positive += 1

    accuracy = true_positive/len(predicted_result)
    return accuracy

if __name__ == '__main__':
    # result = normalize_results(execute_sql('select * from customer limit 5'))
    # result2 = normalize_results(execute_sql('select * from customer limit 5'))
    # print(accuracy_metric([result], [result2]))
    pass