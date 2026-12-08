from fastapi import FastAPI
from client_router import router as client_router

app = FastAPI()

app.include_router( client_router )
