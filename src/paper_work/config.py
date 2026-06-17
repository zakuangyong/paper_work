from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Any

from paper_work.paths import PROJECT_ROOT


DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "pipeline.toml"
EXAMPLE_CONFIG_PATH = PROJECT_ROOT / "configs" / "pipeline.example.toml"


def config_path() -> Path:
    value = os.environ.get("PAPER_WORK_CONFIG")
    return Path(value) if value else DEFAULT_CONFIG_PATH


def load_config(path: Path | None = None, include_example_fallback: bool = True) -> dict[str, Any]:
    target = path or config_path()
    if target.exists():
        return tomllib.loads(target.read_text(encoding="utf-8"))
    if include_example_fallback and EXAMPLE_CONFIG_PATH.exists():
        return tomllib.loads(EXAMPLE_CONFIG_PATH.read_text(encoding="utf-8"))
    return {}


def get_section(name: str, path: Path | None = None) -> dict[str, Any]:
    config = load_config(path)
    section = config.get(name, {})
    return section if isinstance(section, dict) else {}

