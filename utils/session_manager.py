
from __future__ import annotations
from pathlib import Path
import json
import pandas as pd

def save_session(session_dir: Path, name: str, master_df: pd.DataFrame, stakeholder_df: pd.DataFrame, filters: dict, weights: dict) -> Path:
    session_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "name": name,
        "filters": filters,
        "weights": weights,
        "master": master_df.to_dict(orient="records"),
        "stakeholder": stakeholder_df.to_dict(orient="records"),
    }
    path = session_dir / f"{name}.json"
    path.write_text(json.dumps(payload, indent=2))
    return path

def list_sessions(session_dir: Path) -> list[str]:
    if not session_dir.exists():
        return []
    return sorted([p.stem for p in session_dir.glob("*.json")])

def load_session(session_dir: Path, name: str) -> dict:
    return json.loads((session_dir / f"{name}.json").read_text())
