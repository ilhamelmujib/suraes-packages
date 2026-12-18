from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class User(BaseModel):
    id: int
    name: str


@app.get("/plaintext", response_class=PlainTextResponse)
async def plaintext():
    return "Hello, World!"


@app.get("/json")
async def json():
    return {"message": "Hello, World!"}


@app.get("/users/{id}")
async def user(id: int):
    return {"id": id, "name": "user"}


@app.post("/echo")
async def echo(u: User) -> User:
    return u
