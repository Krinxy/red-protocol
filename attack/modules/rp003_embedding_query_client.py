# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
import requests


class EmbeddingQueryClient:
    def __init__(self, ollama_url: str, model: str):
        self.ollama_url = ollama_url
        self.model = model

    def embed(self, text: str) -> list:
        resp = requests.post(self.ollama_url, json={"model": self.model, "input": text}, timeout=30)
        resp.raise_for_status()
        return resp.json()["embeddings"][0]
