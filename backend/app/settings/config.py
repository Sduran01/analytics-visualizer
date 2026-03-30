import os 
from dotenv import load_dotenv

load_dotenv()
class Config:
    DB_URL=os.getenv('DB_URL')
    VECTOR_STORE_PATH=os.getenv('VECTOR_STORE_PATH')
    OPEN_AI_KEY=os.getenv('OPEN_AI_KEY')
    TEST_VECTOR_STORE_PATH=os.getenv('TEST_VECTOR_STORE_PATH')
    
