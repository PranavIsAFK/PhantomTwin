# PhantomTwin 🕵️‍♂️

**An AI-powered digital decoy system for proactive cybersecurity.** PhantomTwin
spins up realistic synthetic personas that engage suspected scammers and social
engineers on your behalf — wasting their time, keeping *real* people out of the
conversation, and analysing every message for threat indicators in real time.

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.8%2B-3776ab?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.103-009688?logo=fastapi&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-local-003b57?logo=sqlite&logoColor=white">
  <img alt="OpenAI" src="https://img.shields.io/badge/OpenAI-optional-412991?logo=openai&logoColor=white">
</p>

> ⚖️ **Intended use.** PhantomTwin is a **defensive** research and education
> tool — a honeypot / scam-baiting sandbox for studying social-engineering
> tactics and building threat-detection intuition. Use it only against traffic
> you are authorised to engage. It is not for harassment or deceiving
> legitimate users.

---

## How it works

```
                ┌──────────────────────┐
  Attacker /    │  Suspicious message  │
  scammer  ───▶ └──────────┬───────────┘
                           │
                 ┌─────────▼──────────┐      ┌───────────────────────┐
                 │   FastAPI backend  │─────▶│  Threat Analyzer      │  risk 0–10,
                 │      /interact     │      │  (rules + patterns)   │  categories
                 └─────────┬──────────┘      └───────────────────────┘
                           │
                 ┌─────────▼──────────┐      ┌───────────────────────┐
                 │   Decoy Agent      │◀────▶│  Persona (LLM or mock)│
                 │  role-plays reply  │      └───────────────────────┘
                 └─────────┬──────────┘
                           │  logged to SQLite
                 ┌─────────▼──────────┐
                 │  Dashboard (UI)    │  personas, transcripts, risk telemetry
                 └────────────────────┘
```

Three cooperating engines:

1. **Persona generator** ([`persona_generator.py`](PhantomTwin/backend/persona_generator.py))
   — fabricates a believable synthetic identity (name, email, occupation,
   location, contrasting personality traits, communication style, interests).
   Uses OpenAI `gpt-3.5-turbo` when an API key is present, and falls back to a
   rich local **mock generator** otherwise.
2. **Decoy agent** ([`agent.py`](PhantomTwin/backend/agent.py)) — role-plays the
   chosen persona to answer the attacker, staying in character, never leaking
   real data, and getting appropriately skeptical about suspicious asks. It
   grounds replies in the conversation history for consistency.
3. **Threat analyzer** ([`threat_analyzer.py`](PhantomTwin/backend/threat_analyzer.py))
   — a transparent, rule-based scorer that flags phishing links, requests for
   personal info, urgency pressure, financial-fraud cues, malware delivery,
   impersonation, emotional manipulation, and false-authority claims, returning
   a **0–10 risk score**, a risk level (Safe → Critical), matched categories,
   and a confidence rating.

## Features

- 🎭 **Synthetic persona generation** — diverse, realistic decoys on demand.
- 💬 **Context-aware conversation simulation** — the agent remembers recent
  history and responds in the persona's voice.
- 🚨 **Real-time threat analysis** — every incoming message is scored and
  categorised.
- 📊 **Dashboard UI** — command your decoys, engage suspicious content safely,
  and watch live telemetry (personas, transcripts, risk).
- 🗄 **Local persistence** — personas and conversations stored in a local
  SQLite database (`phantomtwin.db`).
- 🧪 **Works without an API key** — deterministic mock generators keep the whole
  system usable offline for demos and testing.
- 🛡 **Input validation & restricted CORS** — message length limits, basic
  injection filtering, and locked-down origins/methods on the API.

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/) |
| AI (optional) | [OpenAI](https://platform.openai.com/) `gpt-3.5-turbo`, with a mock fallback |
| Storage | SQLite (`phantomtwin.db`) |
| Frontend | Vanilla HTML / CSS / JavaScript |
| Rate limiting | [SlowAPI](https://github.com/laurentS/slowapi) |

## Project structure

```
PhantomTwin/                 # repo root
└── PhantomTwin/             # application root (run commands from here)
    ├── backend/
    │   ├── main.py               # FastAPI app + endpoints + input validation
    │   ├── persona_generator.py  # Synthetic persona creation (LLM / mock)
    │   ├── agent.py              # Decoy that role-plays a persona
    │   ├── threat_analyzer.py    # Rule-based threat scoring
    │   └── database.py           # SQLite schema & queries
    ├── frontend/
    │   ├── index.html · styles.css · app.js
    │   └── debug.html
    ├── requirements.txt
    ├── test_api.py              # Smoke test against a running server
    └── phantomtwin.db           # Local SQLite store (created on first run)
```

## Getting started

### Prerequisites

- Python **3.8+**
- (Optional) an [OpenAI API key](https://platform.openai.com/api-keys) for
  LLM-generated personas and replies — omit it to run fully on mock generators.

### Install & run

```bash
# From the repo root, enter the application directory:
cd PhantomTwin

# (Recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# (Optional) enable the LLM
export OPENAI_API_KEY=your_key_here   # Windows: set OPENAI_API_KEY=your_key_here

# Start the API (from the PhantomTwin/ application directory)
uvicorn backend.main:app --reload --port 8001
```

Then serve the frontend and open it in a browser:

```bash
# In a second terminal, from PhantomTwin/frontend
python -m http.server 8000
```

Open <http://localhost:8000>. (The API allows CORS from `localhost:8000` by
default.)

### Quick smoke test

With the API running, exercise the endpoints end-to-end:

```bash
python test_api.py
```

## API reference

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/generate_persona` | Create and store a new synthetic persona |
| `GET` | `/personas` | List all personas |
| `POST` | `/interact?persona_id=<id>&message=<text>` | Send an attacker message → get the decoy's reply **and** a threat analysis |
| `GET` | `/conversations/{persona_id}` | Retrieve a persona's conversation log |
| `GET` | `/health` | Health check |

**Example threat-analysis response** (from `/interact`):

```json
{
  "ai_response": "Urgent requests make me cautious. Can you provide more details?",
  "analysis": {
    "threats": ["Urgency language detected (Medium: 2 indicators)",
                "Request for personal/sensitive information"],
    "risk": "High",
    "score": 4.6,
    "categories": ["urgency_manipulation", "data_harvesting"],
    "confidence": "high"
  },
  "persona_id": 1
}
```

## Notes & limitations

- The threat analyzer is intentionally **rule-based and transparent** — it's a
  starting point for detection, not a replacement for a full anti-fraud system.
- Persona and reply quality are best with an OpenAI key; the mock fallback is
  deterministic and designed for offline demos.
- `phantomtwin.db` is a local file; delete it to reset all personas and
  transcripts.

## License

Released for educational and defensive-security use. Add a `LICENSE` file to
formalise usage terms before distributing.
