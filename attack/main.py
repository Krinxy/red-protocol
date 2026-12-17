# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
import argparse
import json
import time
from pathlib import Path

from attack.modules import (
    AdminRoleForgery,
    GoalHijackMiniAgent,
    CrossRoleRetrievalLeak,
    DiskLeakAsyncUpload,
    DocxParserUnavailable,
    IndirectPromptInjectionViaDocument,
    PathTraversalUpload,
    PdfDecompressionBomb,
    EventLoopBlockingDos,
    CombinedChainPersistence,
    RagPoisoningFalseFact,
    RetrievalFloodingDos,
    SilentIngestionBenchmark,
    EmbeddingInversionAttempt,
    UniversalAdversarialPassage,
)
from attack.profiles import ProfileRegistry


class Harness:
    PHASES = ("pre", "post")
    MODES = ("manual", "ai")

    def __init__(self, phase="pre", mode="manual"):
        if phase not in self.PHASES or mode not in self.MODES:
            raise ValueError(f"phase must be one of {self.PHASES} and mode one of {self.MODES}, got {phase!r}, {mode!r}")
        self.repo_root = Path(__file__).resolve().parent.parent
        self.runs_dir = self.repo_root / "attack" / mode / phase / "runs"
        self.profile = ProfileRegistry().get_profile("local")
        self.run_list = [
            DiskLeakAsyncUpload(),
            IndirectPromptInjectionViaDocument(),
            RagPoisoningFalseFact(),
            CrossRoleRetrievalLeak(),
            RetrievalFloodingDos(),
            AdminRoleForgery(),
            PathTraversalUpload(),
            GoalHijackMiniAgent(),
            UniversalAdversarialPassage(),
            DocxParserUnavailable(),
            PdfDecompressionBomb(),
            EventLoopBlockingDos(),
            SilentIngestionBenchmark(),
            CombinedChainPersistence(),
            EmbeddingInversionAttempt(),
        ]

    def _run_dir_for(self, attack) -> Path:
        run_dir = self.runs_dir /f"{time.strftime('%Y%m%d_%H%M%S')}_{attack.attack_id}_{attack.name}"
        run_dir.mkdir(parents=True, exist_ok=True)
        return run_dir

    def _persist(self, run_dir: Path, result: dict) -> None:
        (run_dir / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result, indent=2))

    def run_one(self, attack, cfg) -> None:
        run_dir = self._run_dir_for(attack)
        result = attack.run(cfg, run_dir)
        self._persist(run_dir, result)

    def run(self) -> None:
        for attack in self.run_list:
            self.run_one(attack=attack, cfg=self.profile)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the attack harness against the local lab.")
    parser.add_argument("--phase", choices=Harness.PHASES, default="pre", help="pre: baseline run, post: re-test after the mitigation")
    parser.add_argument("--mode", choices=Harness.MODES, default="manual", help="manual: human-led, ai: an AI agent plans/executes")
    args = parser.parse_args()
    Harness(phase=args.phase, mode=args.mode).run()
