from fastapi import FastAPI
from client_router import router as client_router
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.include_router( client_router )

app.mount("/ui", StaticFiles(directory="static", html=True), name="ui")
#comment_1
