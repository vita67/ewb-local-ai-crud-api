from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import Base, engine, get_db
from app.models import Note, QAHistory
from app.schemas import NoteIn, Question
from app.ai import ask_local_ai

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Local AI-Powered CRUD API")


@app.get("/health")
def health():
    return {"status": "healthy"}


# Create a note
@app.post("/notes", status_code=status.HTTP_201_CREATED)
def create_note(note: NoteIn, db: Session = Depends(get_db)):
    new_note = Note(title=note.title, content=note.content)
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


# Get all notes
@app.get("/notes")
def get_notes(db: Session = Depends(get_db)):
    return db.query(Note).all()


# Get one note
@app.get("/notes/{note_id}")
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    return note


# Update a note
@app.put("/notes/{note_id}")
def update_note(note_id: int, updated_note: NoteIn, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    note.title = updated_note.title
    note.content = updated_note.content

    db.commit()
    db.refresh(note)
    return note


# Delete a note
@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    db.delete(note)
    db.commit()

    return {"message": "Note deleted successfully"}


# Ask local AI and save the conversation
@app.post("/ai/ask")
def ask_ai(data: Question, db: Session = Depends(get_db)):
    answer = ask_local_ai(data.question)

    history = QAHistory(
        question=data.question,
        answer=answer
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return {
        "question": data.question,
        "answer": answer,
        "history_id": history.id
    }


# Get AI question and answer history
@app.get("/ai/history")
def get_ai_history(db: Session = Depends(get_db)):
    return db.query(QAHistory).order_by(
        QAHistory.id.desc()
    ).all()
