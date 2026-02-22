from fastapi import FastAPI, HTTPException
import uvicorn 
from pydantic import BaseModel

app = FastAPI()

notes = [
    {
        "id": 1,
        "user_id": "usr_id_1",
        "text_note": "hello, i first note"
    }
]

class Note(BaseModel):
    user_id: str
    text_note: str

@app.get("/notes")
def read_notes():
    return notes

@app.get("/notes/{note_id}")
def get_note(note_id: int):
    for _, note in enumerate(notes):
        if note["id"] == note_id: return note
    
    raise HTTPException(status_code = 404, )

@app.post("/notes")
def create_note(new_note: Note):
    notes.append({
        "id": len(notes) + 1,
        "user_id": new_note.user_id,
        "text_note": new_note.text_note
    })
    return {"ok": True, "message": "Заметка создана"}

if __name__ == "__main__":
    uvicorn.run("main:app", reload = True)