# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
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
    def __init__(self):
        self.repo_root = Path(__file__).resolve().parent.parent
        self.objects_dir = self.repo_root / "protocol" / "objects"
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
        run_dir = self.objects_dir / f"{time.strftime('%Y%m%d_%H%M%S')}_{attack.attack_id}_{attack.name}"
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
    Harness().run()
