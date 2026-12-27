"""Locate the project repository and make `environments`/`game_engines` importable.
Set REPO_PATH to the cloned https://github.com/dipexplorer/assamese-games-rl-suite (default: ../assamese-games-rl-suite).
If the real `gymnasium` package is not installed, a minimal stub (scripts/stubs) is used so the pure-Python
engine/environment logic can still run (the stub only supplies Env/spaces placeholders)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("REPO_PATH", os.path.join(HERE, "..", "..", "assamese-games-rl-suite"))
REPO = os.path.abspath(REPO)
if not os.path.isdir(os.path.join(REPO, "environments")):
    raise SystemExit(f"Repository not found at {REPO}. Clone it and/or set REPO_PATH.")
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
try:
    import gymnasium  # noqa: F401
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "stubs"))
