import sqlite3
from typing import List, Dict, Any
from datetime import datetime

# Database connection helper
def get_db_connection():
    """Get database connection with row factory for dict-like access."""
    conn = sqlite3.connect('phantomtwin.db')
    conn.row_factory = sqlite3.Row  # Enable column access by name
    return conn

# Initialize SQLite database and create tables if they don't exist
def init_db():
    """Initialize database with optimized schema and indexes."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Table for personas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS personas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            traits TEXT,
            style TEXT,
            background TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table for conversations (linked to persona)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_id INTEGER NOT NULL,
            attacker_message TEXT NOT NULL,
            ai_response TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (persona_id) REFERENCES personas (id) ON DELETE CASCADE
        )
    ''')
    
    # Create indexes for better query performance
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_conversations_persona_id 
        ON conversations(persona_id)
    ''')
    
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_conversations_timestamp 
        ON conversations(timestamp)
    ''')
    
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_personas_name 
        ON personas(name)
    ''')
    
    conn.commit()
    conn.close()

# Save a new persona to DB
def save_persona(persona: Dict[str, Any]) -> int:
    """Save persona to database and return its ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO personas (name, email, traits, style, background)
        VALUES (?, ?, ?, ?, ?)
    ''', (persona['name'], persona['email'], persona['traits'], persona['style'], persona['background']))
    persona_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return persona_id

# Retrieve all personas
def get_personas() -> List[Dict[str, Any]]:
    """Retrieve all personas from database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Try with created_at first (new schema)
        cursor.execute('SELECT id, name, email, traits, style, background FROM personas ORDER BY rowid DESC')
    except sqlite3.OperationalError:
        # Fallback for old schema
        cursor.execute('SELECT * FROM personas')
    
    rows = cursor.fetchall()
    conn.close()
    return [{
        'id': row[0], 
        'name': row[1], 
        'email': row[2], 
        'traits': row[3], 
        'style': row[4], 
        'background': row[5]
    } for row in rows]

# Save a conversation message
def save_conversation(persona_id: int, attacker_message: str, ai_response: str):
    """Save a conversation exchange to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO conversations (persona_id, attacker_message, ai_response)
        VALUES (?, ?, ?)
    ''', (persona_id, attacker_message, ai_response))
    conn.commit()
    conn.close()

# Retrieve conversation log for a persona
def get_conversations(persona_id: int, limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieve conversation history for a persona with optional limit."""
    conn = sqlite3.connect('phantomtwin.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT attacker_message, ai_response, timestamp 
        FROM conversations 
        WHERE persona_id = ? 
        ORDER BY rowid DESC 
        LIMIT ?
    ''', (persona_id, limit))
    rows = cursor.fetchall()
    conn.close()
    
    # Return in chronological order (oldest first)
    return [{
        'attacker': row[0], 
        'ai': row[1], 
        'timestamp': row[2]
    } for row in reversed(rows)]

# Delete a persona and its conversations
def delete_persona(persona_id: int) -> bool:
    """Delete a persona and all associated conversations."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Delete conversations first (due to foreign key)
    cursor.execute('DELETE FROM conversations WHERE persona_id = ?', (persona_id,))
    cursor.execute('DELETE FROM personas WHERE id = ?', (persona_id,))
    
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

# Get persona by ID
def get_persona_by_id(persona_id: int) -> Dict[str, Any]:
    """Retrieve a specific persona by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM personas WHERE id = ?', (persona_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'id': row['id'],
            'name': row['name'],
            'email': row['email'],
            'traits': row['traits'],
            'style': row['style'],
            'background': row['background']
        }
    return None
