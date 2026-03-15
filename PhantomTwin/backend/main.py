from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from .database import init_db, save_persona, get_personas, save_conversation, get_conversations
from .persona_generator import generate_persona
from .agent import generate_response
from .threat_analyzer import analyze_threat
import re
from typing import Tuple

app = FastAPI()

# Enable CORS for frontend (restricted in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],  # Restricted origins
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Only necessary methods
    allow_headers=["Content-Type"],  # Only necessary headers
)

# Input validation helpers
def validate_message(message: str) -> Tuple[bool, str]:
    """Validate message content and length."""
    if not message or not message.strip():
        return False, "Message cannot be empty"
    
    if len(message) > 5000:
        return False, "Message too long (max 5000 characters)"
    
    # Check for potential injection attacks
    dangerous_patterns = [
        r'<script[^>]*>',  # XSS
        r'javascript:',     # JavaScript protocol
        r'data:text/html',  # Data URI
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, message, re.IGNORECASE):
            return False, "Invalid message content detected"
    
    return True, ""

def validate_persona_id(persona_id: int) -> Tuple[bool, str]:
    """Validate persona ID."""
    if not isinstance(persona_id, int) or persona_id <= 0:
        return False, "Invalid persona ID"
    return True, ""

# Initialize DB on startup
@app.on_event("startup")
def startup_event():
    init_db()

# Endpoint to generate and save a new persona
@app.post("/generate_persona")
async def create_persona(request: Request):
    try:
        persona = generate_persona()
        persona_id = save_persona(persona)
        return {"persona_id": persona_id, **persona}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate persona: {str(e)}")

# Endpoint to get all personas
@app.get("/personas")
async def list_personas():
    try:
        return get_personas()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve personas: {str(e)}")

# Endpoint to submit attacker message and get AI response + analysis
@app.post("/interact")
async def interact(request: Request, persona_id: int, message: str):
    # Validate inputs
    is_valid, error_msg = validate_persona_id(persona_id)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    is_valid, error_msg = validate_message(message)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    try:
        # Analyze threat
        analysis = analyze_threat(message)
        
        # Generate AI response
        ai_response = generate_response(persona_id, message)
        
        # Save to DB
        save_conversation(persona_id, message, ai_response)
        
        return {
            "ai_response": ai_response,
            "analysis": analysis,
            "persona_id": persona_id
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Interaction failed: {str(e)}")

# Endpoint to get conversation log for a persona
@app.get("/conversations/{persona_id}")
async def get_log(persona_id: int):
    is_valid, error_msg = validate_persona_id(persona_id)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    try:
        return get_conversations(persona_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve conversations: {str(e)}")

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "PhantomTwin Backend"}
