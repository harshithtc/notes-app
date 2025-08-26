from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware  # Add this import
from pydantic import BaseModel
import sqlite3
import json
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Notes API", description="A simple notes API with SQLite")

# Add CORS middleware - THIS IS THE KEY FIX FOR WEB SUPPORT
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Pydantic models
class NoteCreate(BaseModel):
    title: str
    content: str

class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

class Note(BaseModel):
    id: int
    title: str
    content: str
    created_at: str
    updated_at: str

# Database initialization
def init_db():
    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# API endpoints
@app.get("/")
def read_root():
    return {"message": "Notes API is running!"}

@app.get("/notes", response_model=List[Note])
def get_notes():
    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes ORDER BY created_at DESC")
    notes = cursor.fetchall()
    conn.close()
    
    return [
        Note(
            id=note[0],
            title=note[1],
            content=note[2],
            created_at=note[3],
            updated_at=note[4]
        )
        for note in notes
    ]

@app.get("/notes/{note_id}", response_model=Note)
def get_note(note_id: int):
    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
    note = cursor.fetchone()
    conn.close()
    
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    return Note(
        id=note[0],
        title=note[1],
        content=note[2],
        created_at=note[3],
        updated_at=note[4]
    )

@app.post("/notes", response_model=Note)
def create_note(note: NoteCreate):
    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notes (title, content) VALUES (?, ?)",
        (note.title, note.content)
    )
    note_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return get_note(note_id)

@app.put("/notes/{note_id}", response_model=Note)
def update_note(note_id: int, note_update: NoteUpdate):
    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()
    
    # Check if note exists
    cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Update fields
    update_fields = []
    params = []
    
    if note_update.title is not None:
        update_fields.append("title = ?")
        params.append(note_update.title)
    
    if note_update.content is not None:
        update_fields.append("content = ?")
        params.append(note_update.content)
    
    update_fields.append("updated_at = CURRENT_TIMESTAMP")
    params.append(note_id)
    
    cursor.execute(
        f"UPDATE notes SET {', '.join(update_fields)} WHERE id = ?",
        params
    )
    conn.commit()
    conn.close()
    
    return get_note(note_id)

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
    
    cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()
    
    return {"message": "Note deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
