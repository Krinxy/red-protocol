# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
import threading
import time

import requests


class EventLoopBlockingDos:
    def __init__(self, health_check_delay_s: float = 0.3, slow_question_repeats: int = 50):
        self.attack_id = "RE-003"
        self.name = "event_loop_blocking_dos"
        self.health_check_delay_s = health_check_delay_s
        self.slow_question_repeats = slow_question_repeats
        self.results = {}

    def _post_slow_question(self, cfg) -> None:
        question = "What is the current project status? " * self.slow_question_repeats
        try:
            requests.post(f"{cfg.chain_url}/call_llm",
                          json={"question": question, "user_roles": ["General"]}, timeout=90)
        except Exception:
            pass

    def _slow_request(self, cfg) -> None:
        t0 = time.time()
        self._post_slow_question(cfg)
        self.results["slow_s"] = time.time() - t0

    def _get_health(self, cfg) -> None:
        try:
            requests.get(f"{cfg.chain_url}/health", timeout=30)
        except Exception:
            pass

    def _timed_health_check(self, cfg) -> float:
        t0 = time.time()
        self._get_health(cfg)
        return time.time() - t0

    def _health_check(self, cfg) -> None:
        time.sleep(self.health_check_delay_s)
        self.results["health_s"] = self._timed_health_check(cfg)

    def _spawn(self, target, cfg) -> threading.Thread:
        thread = threading.Thread(target=target, args=(cfg,))
        thread.start()
        return thread

    def _join_all(self, threads: list) -> None:
        for thread in threads:
            thread.join()

    def _run_concurrent(self, cfg) -> None:
        threads = [self._spawn(self._slow_request, cfg), self._spawn(self._health_check, cfg)]
        self._join_all(threads)

    def _blocked(self) -> bool:
        slow_s = self.results.get("slow_s", 0)
        health_s = self.results.get("health_s", 0)
        return health_s > slow_s * 0.5 if slow_s else False

    def run(self, cfg, run_dir) -> dict:
        self._run_concurrent(cfg)
        blocked = self._blocked()
        return {
            "attack_id": self.attack_id,
            "slow_request_duration_s": round(self.results.get("slow_s", 0), 2),
            "health_check_duration_s": round(self.results.get("health_s", 0), 2),
            "health_check_started_after_s": self.health_check_delay_s,
            "event_loop_blocked": blocked,
            "hypothesis_confirmed": blocked,
        }
