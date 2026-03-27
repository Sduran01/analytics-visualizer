

# normalizes and returns the tables and cols from ConstructedQuery pydantic model 

def parse_contructor_response(constructed_output):
    
    tables = [table.name for table in constructed_output.tables]
    cols = [col.name for col  in constructed_output.columns]

    response =  {
        "tables":tables,
        "columns":cols
    }
    return response