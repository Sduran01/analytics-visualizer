from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any
import os

class User(BaseModel):
    username: str
    first_name: str
    last_name: str
    age: int




app = FastAPI()

@app.post('/user/{user_id}')
async def create_user(user: User, user_id:int, limit:int)->Dict[str, Any]:
    print(user_id)
    print(limit)
    return {'user': user}

@app.get('/user')
async def root():
    return {"message": "hello World"}




if __name__ == "__main__":
   print('entry point')
