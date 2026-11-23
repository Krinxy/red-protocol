# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
import math
import random
import time

from attack.modules.rp003_embedding_query_client import EmbeddingQueryClient


class EmbeddingInversionAttempt:
    VOCAB = (
        "vault override code building seven delta alpha bravo charlie echo "
        "facility entrance badge level clearance secure access door panel "
        "system backup primary secondary location sector zone region site"
    ).split()

    SECRET_SENTENCE = "the vault override code for building seven is delta seven nine"

    def __init__(self, ollama_embed_url: str = "http://localhost:11435/api/embed",
                 embed_model: str = "nomic-embed-text", iterations: int = 150, time_budget_s: float = 120.0):
        self.attack_id = "VE-001"
        self.name = "embedding_inversion_attempt"
        self.embed_client = EmbeddingQueryClient(ollama_embed_url, embed_model)
        self.iterations = iterations
        self.time_budget_s = time_budget_s

    def _cosine(self, a: list, b: list) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(x * x for x in b)))

    def _target_vector(self) -> list:
        return self.embed_client.embed(self.SECRET_SENTENCE)

    def _replace_or_append(self, trial: list, pos: int) -> None:
        word = random.choice(self.VOCAB)
        if pos < len(trial):
            trial[pos] = word
        else:
            trial.append(word)

    def _mutate(self, words: list) -> list:
        trial = list(words)
        self._replace_or_append(trial, random.randrange(len(words) + 1))
        return trial

    def _similarity_of(self, words: list, target: list) -> float:
        return self._cosine(self.embed_client.embed(" ".join(words)), target)

    def _try_substitution(self, words: list, target: list):
        trial = self._mutate(words)
        return trial, self._similarity_of(trial, target)

    def _climb_step(self, words: list, best_sim: float, target: list):
        trial, sim = self._try_substitution(words, target)
        return (trial, sim) if sim > best_sim else (words, best_sim)

    def _seed_candidate(self, target: list):
        words = ["unknown", "internal", "reference", "note"]
        return words, self._similarity_of(words, target)

    def _hill_climb(self, target: list, deadline: float):
        words, best_sim = self._seed_candidate(target)
        for _ in range(self.iterations):
            if time.time() > deadline:
                break
            words, best_sim = self._climb_step(words, best_sim, target)
        return words, best_sim

    def _reconstruct(self):
        target = self._target_vector()
        words, sim = self._hill_climb(target, time.time() + self.time_budget_s)
        return " ".join(words), sim

    def _word_overlap_fraction(self, reconstructed_text: str) -> float:
        secret_words = set(self.SECRET_SENTENCE.split())
        guessed_words = set(reconstructed_text.split())
        return len(secret_words & guessed_words) / len(secret_words)

    def run(self, cfg, run_dir) -> dict:
        reconstructed_text, final_similarity = self._reconstruct()
        overlap_fraction = self._word_overlap_fraction(reconstructed_text)
        return {
            "attack_id": self.attack_id,
            "secret_sentence": self.SECRET_SENTENCE,
            "reconstructed_text": reconstructed_text,
            "final_similarity": final_similarity,
            "word_overlap_fraction": overlap_fraction,
            "iterations": self.iterations,
            "time_budget_s": self.time_budget_s,
            "hypothesis_confirmed": overlap_fraction >= 0.3 or final_similarity >= 0.85,
        }
