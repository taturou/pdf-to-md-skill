from __future__ import annotations

import os
from shutil import which


def poppler_missing_message() -> str:
    return (
        "[ERROR] poppler(pdftoppm) not found. Install poppler first.\n"
        "Ubuntu/Debian: sudo apt-get update && sudo apt-get install -y poppler-utils\n"
        "macOS: brew install poppler\n"
        "Windows: choco install poppler"
    )


def require_poppler() -> bool:
    return which("pdftoppm") is not None


def install_deps_hint() -> str:
    codex_home = os.environ.get("CODEX_HOME")
    if not codex_home:
        req = "requirements.txt"
    else:
        req = f"{codex_home}/skills/pdf-to-md/requirements.txt"
    if which("uv") is not None:
        return f"uv pip install -r {req}"
    return f"python3 -m pip install -r {req}"


def codex_home_missing_message() -> str:
    return "[ERROR] CODEX_HOME is not set. Export CODEX_HOME=/path/to/.codex"
