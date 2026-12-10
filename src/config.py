"""Shared constants: ports, default limits, categories and bundled data locations.

User data locations (the SQLite files) live in src/paths.py.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Local ports
APP_PORT = 8512
DEMO_PORT = 8514
# The Chrome bridge port; ROUTER_BRIDGE_PORT moves it (e.g. to test beside a running app). The extension
# has a matching "Bridge port" setting.
BRIDGE_PORT = int(os.environ.get("ROUTER_BRIDGE_PORT", "8515"))

# Recommendation defaults
DEFAULT_BUDGET = 0.01          # USD per task
DEFAULT_QUALITY_FLOOR = 0.55   # minimum estimated quality
DEMO_QUALITY_FLOOR = 0.10      # batch default in the classroom demo
RETRY_BUDGET = 0.05            # "raise budget and retry" button
RETRY_QUALITY_FLOOR = 0.40     # "lower quality bar and retry" button
FEEDBACK_HALF_LIFE_DAYS = 30
BENCHMARK_PRIOR_WEIGHT = 10
# Per-prompt benchmark predictor for English text: "Text ridge" or "Embedding kNN". Set from the pre-registered
# rule in experiments/v3_3/prediction_compare.py (result: experiments/v3_3/prediction_decision.json).
# Non-English prompts close to the benchmark always use the multilingual kNN; Ridge has no features for them.
DEFAULT_PREDICTOR = "Text ridge"
# Miss rate α for every conformal bound in the app: the prior's quality interval and the cost reserve.
CONFORMAL_ALPHA = 0.10

CATEGORIES = ("math", "code", "knowledge", "reasoning", "general")
RATING_SCORES = {"Good": 1.0, "Okay": 0.5, "Poor": 0.0}

# Bundled, read-only data
REGISTRY_PATH = ROOT / "data/model_registry.csv"
TRAINING_STATS_PATH = ROOT / "data/processed/training_category_statistics.csv"
TRAINING_DATA_PATH = ROOT / "data/processed/task_model_performance.csv"
DEMO_TASKS_PATH = ROOT / "demo/tasks.json"
RESEARCH_V2_DIR = ROOT / "experiments/v2"
RESEARCH_V3_DIR = ROOT / "experiments/v3"

APP_VERSION = "v3.6"   # shown in the footer
