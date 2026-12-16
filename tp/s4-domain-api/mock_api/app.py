"""Gabarit : simuler un service externe avec FastAPI (ici, une API Concerts fictive).

Lancer depuis la racine du dépôt (extra ``api``) :

    uv run python tp/s4-domain-api/mock_api/app.py

puis ouvrir http://127.0.0.1:8001/docs. Pour votre projet : copier ce dossier,
remplacer le JSON et les routes par le service dont votre cas d'usage a besoin.
"""

import json
import os
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA = json.loads(Path(__file__).with_name("concerts.json").read_text(encoding="utf-8"))
LATENCY_SECONDS = float(os.environ.get("MOCK_LATENCY_SECONDS", "0"))  # simuler un service lent

app = FastAPI(title="API Concerts (simulée)")


class Concert(BaseModel):
    artist_id: str
    city: str
    date: str
    venue: str


@app.get("/artists/{artist_id}/concerts", response_model=list[Concert])
def list_concerts(artist_id: str, city: str | None = None) -> list[Concert]:
    """Prochains concerts d'un artiste, éventuellement filtrés par ville."""
    time.sleep(LATENCY_SECONDS)
    concerts = [concert for concert in DATA if concert["artist_id"] == artist_id]
    if not concerts:
        raise HTTPException(status_code=404, detail="Artiste inconnu du service de concerts.")
    return [concert for concert in concerts if city is None or concert["city"].lower() == city.lower()]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, port=8001)
