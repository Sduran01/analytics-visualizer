import json
import os
from pathlib import Path
from typing import Any
class EvalRecord:
    def __init__(self,dataset_id:str, question:str, db_id:str, gold_sql:str)->None:
        self.data = {
            "example_id": dataset_id,
            "question": question,
            "db_id": db_id,
            "gold": {
                "sql": gold_sql,
                "tables": [],
                "columns": []
            },
            "constructor": {},
            "retriever": {},
            "generator": {},
            "executor": {},
            "error_analysis": {}
        }

    def update(self, component:str, values: dict)->None:
        self.data[component].update(values)

    def to_dict(self)->dict[str:Any]:
        return self.data
    
"""
Assumptions:
-this assumes that folders in the logs dir are named run_001, for example.
-after the run and the creation of its run folder, the folder will not be empty. 
-the log_dir is relative to the path you're currently calling this from.
"""
class EvaluationLogger:
    def __init__(self,log_dir:str = '../logs', run_dir:str=None):
        
        self.log_dir = Path(log_dir)

        if not self.log_dir.is_dir():
            raise FileNotFoundError(f"The directory '{self.log_dir}' does not exist.")
       
        
        if run_dir is None:
            run_dir = self._get_next_run_dir()
            

        self.run_dir = self.log_dir / run_dir
        self.run_dir.mkdir(parents=True, exist_ok=True)

        self.path = self.run_dir / "raw.jsonl"

    
    def _get_next_run_dir(self):
        #get all folders like run_001 for example.
        log_folders = [folder for folder in self.log_dir.glob('run_*') 
                       if folder.is_dir() and folder.name.split('_')[-1].isdigit()]

        print(log_folders) 

        #default to run_001 if not run folders exist
        if not len(log_folders):
            return 'run_001'
        
        sorted_log_folders = sorted(log_folders, key= lambda x: int(x.name.split('_')[-1]))

        #get the previous run folder 
        last_num = int(sorted_log_folders[-1].name.split('_')[-1])

        return f"run_{last_num + 1:03d}"
    
    def append(self, record:dict[str, Any])->None:
        #append json representing the current run of an experiment to the end of the file.
        with open(self.path, mode='a') as file:
            file.write(json.dumps(record) + '\n')
        








if __name__ == '__main__':
    print('asdfasdf')
    record = EvalRecord('example_1', 'select the top payed employees', 'db_01', 'SELECT ..')
    print(record.data)
    evaluation_logger = EvaluationLogger()
    evaluation_logger
    evaluation_logger.append({
    "example_id": "cust-002",
    "question": "What are the names of all customers from New York?",
    "db_id": "customer_database",
    "gold": {
        "sql": "SELECT name FROM customers WHERE city = 'New York'",
        "tables": ["customers"],
        "columns": ["name", "city"]
    },
    "constructor": {
        "timestamp": "2024-05-20T10:00:00Z",
        "method": "manual_annotation"
    },
    "retriever": {
        "top_k_documents": ["doc_45", "doc_82"],
        "retrieval_score": 0.98
    },
    "generator": {
        "model_name": "gpt-4-sql",
        "generated_sql": "SELECT name FROM customers WHERE city = 'New York'"
    },
    "executor": {
        "execution_result": ["Alice Smith", "Bob Jones"],
        "status": "success"
    },
    "error_analysis": {
        "is_correct": True,
        "error_type": None,
        "notes": "Perfect match with gold SQL."
    }
})




