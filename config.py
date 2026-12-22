"""Paramètres et chemins de l'application."""
from pathlib import Path

# Informations générales de l'application
APP_NAME = "AI Model Benchmark"
APP_VERSION = "3.1.2"
APP_BACKEND = "Ollama"
APP_DESCRIPTION = "Laboratoire d'évaluation des modèles IA"

# Textes calculés automatiquement
APP_WINDOW_TITLE = f"{APP_NAME} v{APP_VERSION} - {APP_BACKEND}"
APP_SHORT_NAME = "◈ AI MODEL\n  BENCHMARK"
APP_VERSION_LABEL = f"Version {APP_VERSION}"

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "benchmark_v3.sqlite3"
OLLAMA_URL = "http://localhost:11434"
DEFAULT_TIMEOUT = 300
DEFAULT_QUESTIONS = """Combien font 17 * 23 ? Explique brièvement.
Un train parcourt 120 km en 1 h 30. Quelle est sa vitesse moyenne ?
Écris une fonction Python qui vérifie si un entier est premier.
Explique la différence entre une liste et un tuple Python.
Résume en trois phrases les avantages et limites des modèles IA locaux."""
