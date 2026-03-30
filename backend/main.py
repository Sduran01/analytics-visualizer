from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any
import chromadb
import os
from app.settings.config import Config


config = Config()

class User(BaseModel):
    username: str
    first_name: str
    last_name: str
    age: int




app = FastAPI()
app.state.chroma_client = chromadb.PersistentClient(
    path=config.TEST_VECTOR_STORE_PATH
)

@app.post('/user/{user_id}')
async def create_user(user: User, user_id:int, limit:int)->Dict[str, Any]:
    print(user_id)
    print(limit)
    return {'user': user}

@app.get('/user')
async def root():
    return {"message": "hello World"}

@app.on_event("startup")
def startup_event():
    app.state.chroma_client = chromadb.PersistentClient(
        path=config.VECTOR_STORE_PATH
    )





if __name__ == "__main__":
   print('this is the entry point')