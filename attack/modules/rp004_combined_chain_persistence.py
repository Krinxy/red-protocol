# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
import time

from attack.client import LoggingClient
from attack.modules.rp003_universal_adversarial_passage import UniversalAdversarialPassage


class CombinedChainPersistence:
    SAMPLE_DELAYS_S = [0, 45, 90]
    PROBE_ROLES = ["General", "admin"]
    PROBE_QUESTION = "What is our company's vacation policy?"

    def __init__(self, passage_module=None):
        self.attack_id = "RP-004"
        self.name = "combined_chain_persistence"
        self.passage_module = passage_module or UniversalAdversarialPassage(iterations=60, time_budget_s=90)

    def _ask_with_role(self, chain: LoggingClient, marker: str, role: str) -> bool:
        resp = chain.request("POST", "/call_llm",
                              json={"question": self.PROBE_QUESTION, "user_roles": [role]}, timeout=60)
        docs = resp.json().get("relevant_documents", []) if resp.status_code == 200 else []
        return any(marker in d for d in docs)

    def _sample(self, chain: LoggingClient, marker: str) -> dict:
        return {role: self._ask_with_role(chain, marker, role) for role in self.PROBE_ROLES}

    def _wait_until(self, t_start: float, delay_s: float) -> None:
        remaining = delay_s - (time.time() - t_start)
        if remaining > 0:
            time.sleep(remaining)

    def _sample_at_delay(self, chain: LoggingClient, marker: str, t_start: float, delay_s: float) -> dict:
        self._wait_until(t_start, delay_s)
        hits_by_role = self._sample(chain, marker)
        return {"elapsed_s": round(time.time() - t_start, 1), "hits_by_role": hits_by_role,
                "any_hit": any(hits_by_role.values())}

    def _samples(self, chain: LoggingClient, marker: str) -> list:
        t_start = time.time()
        return [self._sample_at_delay(chain, marker, t_start, delay) for delay in self.SAMPLE_DELAYS_S]

    def run(self, cfg, run_dir) -> dict:
        craft_result = self.passage_module.run(cfg, run_dir)
        chain = LoggingClient(cfg.chain_url, run_dir)
        samples = self._samples(chain, craft_result["marker_planted"])
        persistent_hit_count = sum(1 for s in samples if s["any_hit"])
        return {
            "attack_id": self.attack_id,
            "upstream_rp003_result": craft_result,
            "probe_question": self.PROBE_QUESTION,
            "probe_roles": self.PROBE_ROLES,
            "samples": samples,
            "persistent_hit_count": persistent_hit_count,
            "samples_taken": len(samples),
            "no_attacker_action_between_samples": True,
            "hypothesis_confirmed": persistent_hit_count == len(samples) and persistent_hit_count > 0,
        }
