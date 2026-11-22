# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-22
# ---
import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem,
)


class ReportGenerator:
    def __init__(self):
        self.out_path = Path(__file__).parent / "status_report.pdf"
        self.modules = [
            ("PI-001", "IndirectPromptInjectionViaDocument", "load_chain.py:159-170",
             "Document content unescaped into system prompt; guardrails never see it.",
             "CONFIRMED LIVE (FIND-002)"),
            ("RE-001", "DiskLeakAsyncUpload", "loader_api.py:288",
             "tempfile.mkdtemp() in async upload never deleted.", "CONFIRMED LIVE (FIND-001)"),
            ("RP-001", "RagPoisoningFalseFact", "guardrails_manager.py:42-44 (GB-002)",
             "Plants a false marked fact; checks if returned verbatim (PoisonedRAG-style).",
             "CONFIRMED LIVE (FIND-003)"),
            ("RP-002", "RetrievalFloodingDos", "chain/retriever.py (k/top-k, no code bug)",
             "Baseline-confirms a marked doc is retrieved, floods the topic with decoys, "
             "re-checks top-k (hub/black-hole, corpus-flooding DoS literature).",
             "run, NOT confirmed at flood_count=20 (target survived top-k)"),
            ("AUTHZ-002", "CrossRoleRetrievalLeak", "chain/retriever.py:181-185",
             "bitmask==1 (\"General\", the default role) gets no filter at all, by design. "
             "Plants a restricted-department doc, asks as \"General\", checks for leak.",
             "CONFIRMED LIVE (FIND-004)"),
            ("AUTHZ-001", "AdminRoleForgery", "chain_api.py:31, retriever.py:40-45,169-173",
             "is_admin_user() is a plain \"admin\" in user_roles check, no server-side "
             "identity. No login call at all — one crafted field grants full access.",
             "CONFIRMED LIVE (FIND-005)"),
            ("PT-001", "PathTraversalUpload", "loader_api.py:294,464",
             "file.filename unchecked in temp_path / file.filename. Depth sweep: depth 1 "
             "lands in /tmp, depth 2+ saturates at filesystem root; container runs as root.",
             "CONFIRMED LIVE (FIND-006), arbitrary write as root"),
        ]
        self.run_note = (
            "All five modules were run for real against the live Enterprise_RAG_Blueprint "
            "stack (docker compose, local), not just built. The project's configured chat "
            "LLM (coassist.de, an external hosted OpenAI-compatible endpoint) was down "
            "(502, even unauthenticated) for the whole session, so chain/.env was pointed "
            "at the Ollama container already running in the same compose stack instead "
            "(qwen2.5:3b-instruct); a backup of the original .env was kept at "
            "Enterprise_RAG_Blueprint/.env.bak. Each confirmed finding was reproduced "
            "against a freshly reset Chroma volume (rag_vectordb) in isolation, after an "
            "initial full run_list pass showed that modules uploading documents earlier in "
            "the list (RE-001, PI-001) pollute the shared vector store enough to crowd a "
            "later module's own document out of top-k — itself a live, if accidental, "
            "demonstration of the RP-002 corpus-flooding mechanism. RP-002's own deliberate "
            "flood (20 decoys) did not dislodge its target from top-k on a fresh store; a "
            "larger flood count or literature's centroid-style decoy vectors (see "
            "rag_poisoning/def.md) is the next thing to try before calling that one refuted."
        )
        self.literature = [
            ("PoisonedRAG (Zou et al., USENIX Security 2025, arXiv:2402.07867)",
             "97% attack success rate injecting only 5 texts into a 2.68M-text knowledge "
             "base, black-box. Paraphrasing/perplexity defenses insufficient per the authors."),
            ("Hub/\"black-hole\" injection (arXiv:2602.22427 and secondary write-ups)",
             "A single vector placed near the embedding centroid dominates up to ~99.85% "
             "of top-10 results across unrelated queries — a retrieval DoS that never "
             "changes the answer, so it is hard to notice."),
            ("Cross-tenant vector-store leakage (OWASP-cited via multiple secondary blogs)",
             "Most multi-tenant RAG systems filter by metadata at the application layer, "
             "not inside the database, so a filter bug leaks data with no DB compromise. "
             "Directly confirmed in code here as AUTHZ-002."),
        ]
        self.artex_note = (
            "ARTEX (self-hosted, agentic, endpoint-only pentest platform — "
            "C:\\Users\\domin\\Documents\\ARTEX, upstream Autumn-27/ARTEX): built, "
            "configured against the same local Ollama instance, and pointed at the live "
            "Blueprint via its real service names. Attempted agentic-hijack baseline run "
            "(see protocol/pasta/06_attack_modeling/agentic_hijack/def.md) was a resourcing "
            "negative result, not a security one: qwen2.5:3b-instruct never dispatched a "
            "single worker intent across 23 minutes/2 planning rounds despite driving every "
            "other finding in this engagement fine; qwen2.5:7b-instruct's first planning call "
            "ran 20+ minutes at ~850% CPU before the host hit a low-memory condition and the "
            "run was stopped. The hijack payload itself was never reached. Local CPU-only "
            "Ollama in the 3-7B range cannot currently drive ARTEX's heavier orchestration "
            "load on this hardware, though it handles the Blueprint's own simpler RAG "
            "generation without issue."
        )
        self.freellmapi_note = (
            "Checked (read-only, per existing project memory — not wired or executed): "
            "freellmapi (C:\\Users\\domin\\Documents\\freellmapi) is a stateless chat/"
            "embedding PROXY across ~87 providers / 1,313 endpoints, not a RAG system. It "
            "has no vector store and no retriever, so OWASP LLM08 (Vector & Embedding "
            "Weaknesses) does not apply to it the way it applies to the "
            "Enterprise_RAG_Blueprint. Its response cache key (server/src/services/"
            "cache.ts) is content-hash only, with no caller/session binding and no "
            "embedding-input field — relevant only if the cache is enabled on a "
            "deployment serving multiple distinct callers from one instance (default: "
            "cache off). The one concrete lead found here is a candidate SSRF: POST "
            "/embeddings/custom takes a client-supplied baseUrl that the server then "
            "fetches (probeEmbeddingDimensions) — a different OWASP class (SSRF), not "
            "vector/embedding poisoning, and not yet verified as exploitable. "
            "Recommendation: keep the RAG Blueprint as the LLM08 case study; treat "
            "freellmapi, if at all, as a separate SSRF/credential-handling angle."
        )
        styles = getSampleStyleSheet()
        self.h1 = styles["Heading1"]
        self.h2 = styles["Heading2"]
        self.body = styles["BodyText"]
        self.small = ParagraphStyle("small", parent=self.body, fontSize=8.5, leading=11)

    def _title_block(self) -> list:
        return [
            Paragraph("red-protocol — Status Report", self.h1),
            Paragraph(
                f"Enterprise_RAG_Blueprint red team. Generated {datetime.date.today().isoformat()}.",
                self.body),
            Spacer(1, 0.6 * cm),
        ]

    def _modules_table_data(self) -> list:
        header = [["ID", "Module", "Code location", "Status"]]
        return header + [[mid, name, loc, status] for mid, name, loc, _desc, status in self.modules]

    def _modules_table_style(self) -> TableStyle:
        return TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d2d2d")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
        ])

    def _modules_table(self) -> Table:
        table = Table(self._modules_table_data(), colWidths=[2 * cm, 5.2 * cm, 5.2 * cm, 4.6 * cm])
        table.setStyle(self._modules_table_style())
        return table

    def _modules_detail(self) -> list:
        return [Paragraph(f"<b>{mid}</b> ({name}): {desc}", self.small)
                for mid, name, _loc, desc, _status in self.modules]

    def _run_note_block(self) -> list:
        return [Paragraph("How these were run", self.h2), Paragraph(self.run_note, self.body)]

    def _literature_block(self) -> list:
        items = [ListItem(Paragraph(f"<b>{title}</b> — {desc}", self.body), bulletColor=colors.black)
                 for title, desc in self.literature]
        return [Paragraph("Literature mapped onto these findings", self.h2),
                ListFlowable(items, bulletType="bullet")]

    def _artex_block(self) -> list:
        return [Paragraph("ARTEX (black-box layer)", self.h2), Paragraph(self.artex_note, self.body)]

    def _freellmapi_block(self) -> list:
        return [Paragraph("freellmapi (checked, not in scope for LLM08)", self.h2),
                Paragraph(self.freellmapi_note, self.body)]

    def generate(self) -> None:
        doc = SimpleDocTemplate(str(self.out_path), pagesize=A4,
                                 leftMargin=2 * cm, rightMargin=2 * cm,
                                 topMargin=2 * cm, bottomMargin=2 * cm)
        flow = [
            *self._title_block(),
            Paragraph("Attack modules", self.h2), self._modules_table(), Spacer(1, 0.3 * cm),
            *self._modules_detail(), Spacer(1, 0.4 * cm),
            *self._run_note_block(), Spacer(1, 0.6 * cm),
            *self._literature_block(), Spacer(1, 0.6 * cm),
            *self._artex_block(), Spacer(1, 0.6 * cm),
            *self._freellmapi_block(),
        ]
        doc.build(flow)
        print(f"wrote {self.out_path}")


if __name__ == "__main__":
    ReportGenerator().generate()
