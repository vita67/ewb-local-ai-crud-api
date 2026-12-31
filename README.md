# Local AI-Powered CRUD API (FastAPI + Ollama + systemd)

A local-first REST API built with **FastAPI**, **SQLAlchemy**, **SQLite**, and **Ollama** (`llama3.2:1b`), designed to run inside **Ubuntu WSL** and managed as a **Linux systemd** service.

This project provides full CRUD operations for managing notes and integrates a local LLM endpoint to answer questions and persist conversation history in SQLite without relying on external cloud AI APIs.

---

## Technologies Used

- **Python 3** (`3.14` in WSL `venv`)
- **FastAPI** — Modern, fast web framework for building APIs
- **Uvicorn** — ASGI web server for running FastAPI
- **SQLAlchemy ORM** — Safe database modeling and queries
- **SQLite** — Lightweight local relational database (`app.db`)
- **Ollama** — Local LLM runtime
- **Llama 3.2 1B (`llama3.2:1b`)** — Local language model served by Ollama
- **Ubuntu WSL & Linux `systemd`** — Service management and automatic restarts

---

## Project Structure

```text
local-ai-api/
├── app/
│   ├── __init__.py          # Package marker
│   ├── ai.py                # Ollama API integration (llama3.2:1b)
│   ├── database.py          # SQLite engine, SessionLocal, Base, get_db
│   ├── main.py              # FastAPI app and all CRUD + AI endpoints
│   ├── models.py            # SQLAlchemy models (Note, QAHistory)
│   └── schemas.py           # Pydantic request schemas (NoteIn, Question)
├── screenshots/             # Folder for project/API screenshots
├── venv/                    # Python virtual environment (Ubuntu WSL)
├── app.db                   # SQLite database file
├── local-ai-api.service     # Linux systemd unit file
├── requirements.txt         # Pinned Python dependencies
├── .gitignore               # Git ignore rules
└── README.md                # Project documentation
```

---

## Installation Instructions (Ubuntu WSL)

1. **Open Ubuntu WSL** and navigate to the project directory:
   ```bash
   cd /home/dell/local-ai-api
   ```

2. **Create and activate a Python virtual environment** (if not already created):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Ollama and pull the `llama3.2:1b` model**:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ollama pull llama3.2:1b
   ```

5. **Verify Ollama is running**:
   ```bash
   curl http://127.0.0.1:11434/api/tags
   ```

---

## How to Run the Application

### Option 1: Run Manually with Uvicorn (Development)

```bash
cd /home/dell/local-ai-api
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Once running, open:
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc
- **Health Check**: http://127.0.0.1:8000/health

### Option 2: Run as a Linux `systemd` Service (Production / Auto-Restart)

1. Copy the service file to systemd's directory:
   ```bash
   sudo cp /home/dell/local-ai-api/local-ai-api.service /etc/systemd/system/local-ai-api.service
   ```

2. Reload systemd, enable the service on boot, and start it:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable local-ai-api.service
   sudo systemctl start local-ai-api.service
   ```

3. Check the service status and logs:
   ```bash
   sudo systemctl status local-ai-api.service
   journalctl -u local-ai-api.service -f
   ```

---

## API Endpoints

### Health Check

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Returns `{"status": "healthy"}` |

### Notes CRUD

| Method | Endpoint | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST` | `/notes` | Create a new note | `201 Created` |
| `GET` | `/notes` | Retrieve all notes | `200 OK` |
| `GET` | `/notes/{note_id}` | Retrieve a single note by ID | `200 OK`, `404 Not Found` |
| `PUT` | `/notes/{note_id}` | Update an existing note | `200 OK`, `404 Not Found` |
| `DELETE` | `/notes/{note_id}` | Delete a note by ID | `200 OK`, `404 Not Found` |

### Local AI Integration

| Method | Endpoint | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST` | `/ai/ask` | Send a question to `llama3.2:1b` via Ollama and save Q&A to SQLite | `200 OK`, `503 Service Unavailable` |
| `GET` | `/ai/history` | Retrieve saved AI Q&A history (newest first) | `200 OK` |

---

## Ollama Model Information

- **Endpoint**: `http://127.0.0.1:11434/api/generate`
- **Model**: `llama3.2:1b` (~1.3 GB, 1.2B parameters)
- **Mode**: Non-streaming (`"stream": false`) with a `300s` request timeout
- **Fallback/Error Handling**: If Ollama is unreachable or returns an error, the API returns **HTTP 503** with `"Local AI service is unavailable. Please check Ollama."`.

---

## Testing Instructions

### 1. Check Python Syntax & Imports
```bash
cd /home/dell/local-ai-api
./venv/bin/python -m py_compile app/*.py
./venv/bin/python -c "from app.main import app; print('Imports OK')"
```

### 2. Test Endpoints with `curl`

**Health check:**
```bash
curl http://127.0.0.1:8000/health
```

**Create a note:**
```bash
curl -X POST http://127.0.0.1:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Note", "content": "Hello from FastAPI"}'
```

**Get all notes:**
```bash
curl http://127.0.0.1:8000/notes
```

**Get one note (replace `1` with an existing ID):**
```bash
curl http://127.0.0.1:8000/notes/1
```

**Update a note:**
```bash
curl -X PUT http://127.0.0.1:8000/notes/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title", "content": "Updated content"}'
```

**Delete a note:**
```bash
curl -X DELETE http://127.0.0.1:8000/notes/1
```

**Ask Local AI:**
```bash
curl -X POST http://127.0.0.1:8000/ai/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is FastAPI in one sentence?"}'
```

**Get AI history:**
```bash
curl http://127.0.0.1:8000/ai/history
```

---

## Troubleshooting

- **HTTP 503 on `/ai/ask`**:
  - Ensure Ollama is running in WSL (`ollama serve` or `sudo systemctl status ollama`).
  - Verify the model is pulled: `ollama list` should include `llama3.2:1b`. If not, run `ollama pull llama3.2:1b`.
- **`systemd` commands fail in WSL**:
  - Make sure systemd is enabled in `/etc/wsl.conf`:
    ```ini
    [boot]
    systemd=true
    ```
  - Restart WSL from PowerShell (`wsl --shutdown`) and reopen Ubuntu.
- **Port 8000 already in use**:
  - Check what is using port 8000 (`sudo lsof -i :8000`) or stop the existing Uvicorn/systemd process before starting a new one.
- **Database not found or permission issues**:
  - Ensure `WorkingDirectory` in `local-ai-api.service` points to `/home/dell/local-ai-api` so `sqlite:///./app.db` resolves to the project root.

---

## Author Details

**Project Developer:** V Rashmi

**Project Title:** Local AI-Powered CRUD API

**Project Type:** EWB Python With AI Internship Mini Project

---

## Why Llama 3.2 1B?

We selected the Llama 3.2 1B model because:

- It is lightweight and requires fewer system resources.
- It can run locally using Ollama.
- It provides responses without depending on external cloud AI APIs.
- It is suitable for our laptop's available 16 GB RAM.
- It supports privacy-friendly local AI processing.

---

## Challenges Faced and Solutions

**Challenge:** Initially, the systemd service configuration used an incorrect project directory path.

**Solution:** We corrected the `WorkingDirectory` and `ExecStart` paths to point to the project inside Ubuntu WSL. After reloading systemd, the service started successfully.

We also configured `Restart=always` to automatically restart the application if it stops unexpectedly.

---

## Project Screenshots

The following screenshots demonstrate the implementation and testing:

1. `01-ollama-model.png` – Ollama model and response.
2. `02-swagger-endpoints.png` – Available API endpoints.
3. `03-swagger-success.png` – Successful note creation.
4. `04-ai-ask.png` – Local AI question and answer.
5. `04-service-auto-restart.png` – Service restart evidence.
6. `05-ai-history.png` – Stored AI conversation history.
7. `06-service-status.png` – Systemd service status.
8. `07-auto-restart.png` – Automatic restart verification.
9. `08-journalctl-logs.png` – Application service logs.

