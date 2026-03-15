# PhantomTwin

An AI-powered cybersecurity tool for creating synthetic decoy personas to interact with potential scammers.

## Setup

1. Install Python 3.8+.
2. Install dependencies: `pip install fastapi uvicorn openai sqlalchemy`.
3. (Optional) Set OpenAI API key: `export OPENAI_API_KEY=your_key_here`.
4. Run the backend: `uvicorn backend.main:app --reload` from the project root.
5. Open `frontend/index.html` in a browser to access the UI.

## Features

- Generate synthetic personas.
- Simulate conversations with threat analysis.
- Dashboard for logs and risks.

## Notes

- If OpenAI API is unavailable, the system uses mock responses.
- Database is stored locally as `phantomtwin.db`.
