"""One module per page. Each exposes render(ctx); app.py handles navigation and shared state."""
from dataclasses import dataclass
from pathlib import Path

from src.state import AppState, Personalization


@dataclass
class Context:
    db_path: Path
    demo: bool
    page: str
    state: AppState
    prefs: Personalization
    half_life: int
    prior: int
    hosted: bool = False
