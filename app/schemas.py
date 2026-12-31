from pydantic import BaseModel


class NoteIn(BaseModel):
    title: str
    content: str


class Question(BaseModel):
    question: str
