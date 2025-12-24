# hub.py - Run this on aath-580-023w (Linux)
import sqlite3
import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

# --- OPINIONATED DATA LAYER ---
# We don't just store text. We store "Events". 
# This is the foundation for your data engineering.
DB_FILE = "clan_memory.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # A rich schema allows for better AI training data later
    c.execute('''CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp REAL,
        sender TEXT,
        content TEXT,
        type TEXT DEFAULT 'human',  -- 'human', 'agent', 'system'
        meta_tags TEXT              -- JSON string for AI context tags
    )''')
    conn.commit()
    conn.close()

init_db()

# --- API MODELS ---
class MessageIn(BaseModel):
    sender: str
    content: str
    type: str = "human"

class MessageOut(MessageIn):
    id: int
    timestamp: float

# --- ENDPOINTS ---

@app.get("/")
def read_root():
    return {"system": "ClanNet Hub", "status": "online", "location": "100.76.171.125"}

@app.post("/send", response_model=MessageOut)
def send_message(msg: MessageIn):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    timestamp = time.time()
    
    # Simple logic: If message starts with '/', tag it as a command for later agents
    tags = "cmd" if msg.content.startswith("/") else "chat"
    
    c.execute("INSERT INTO messages (timestamp, sender, content, type, meta_tags) VALUES (?, ?, ?, ?, ?)",
              (timestamp, msg.sender, msg.content, msg.type, tags))
    msg_id = c.lastrowid
    conn.commit()
    conn.close()
    
    return {**msg.dict(), "id": msg_id, "timestamp": timestamp}

@app.get("/stream")
def get_messages(since_id: int = 0):
    """Fetch all messages after a specific ID (polling mechanism)"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM messages WHERE id > ? ORDER BY id ASC", (since_id,))
    rows = c.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

if __name__ == "__main__":
    import uvicorn
    # VITAL: We bind specifically to your Tailscale IP
    print("🚀 Hub launching on Tailscale Network...")
    uvicorn.run(app, host="100.76.171.125", port=8000)
