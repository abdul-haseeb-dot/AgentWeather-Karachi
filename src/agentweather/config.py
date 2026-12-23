"""Reads config/config.yaml and the secret keys in .env."""
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

with open(ROOT / "config" / "config.yaml", encoding="utf-8") as f:
    CONFIG = yaml.safe_load(f)


def get_secret(name: str) -> str:
    """Return a key from .env (or GitHub secrets), or stop with a clear message."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing {name}. Add it to your .env file.")
    return value
