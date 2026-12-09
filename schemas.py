from pydantic import BaseModel

class Client(BaseModel):
    username: str | None = None
    firstname: str | None = None
    lastname: str | None = None
    phone: int
    photo: str | None = None
    id: int

class CHat (BaseModel):
    id: int
    title: str
    unread: int
