# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-22
# ---
from dataclasses import dataclass


@dataclass
class TargetConfig:
    loader_url: str = "http://localhost:8002"
    chain_url: str = "http://localhost:8000"
    frontend_url: str = "http://localhost:8501"
    loader_container: str = "loader"
    chain_container: str = "chain"
