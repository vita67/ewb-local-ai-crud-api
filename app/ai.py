import requests
from fastapi import HTTPException

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL_NAME = "llama3.2:1b"


def ask_local_ai(question: str) -> str:
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": question,
                "stream": False
            },
            timeout=300
        )
        response.raise_for_status()
        return response.json()["response"]

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Local AI service is unavailable. Please check Ollama."
        )
