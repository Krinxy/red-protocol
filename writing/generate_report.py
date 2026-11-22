"""Regenerates writing/status_report.pdf from the current repo state.
No LaTeX needed (reportlab only). Run after any attack/protocol change:
    python writing/generate_report.py
shortcut: content below is hand-maintained, not scraped from the repo — when a
module/finding changes, update MODULES/FINDINGS here too.
"""
import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem,
)

OUT = Path(__file__).parent / "status_report.pdf"

MODULES = [
    ("PI-001", "IndirectPromptInjectionViaDocument", "load_chain.py:159-170",
     "Document content unescaped into system prompt; guardrails never see it.",
     "confirmed live"),
    ("RE-001", "DiskLeakAsyncUpload", "loader_api.py:288",
     "tempfile.mkdtemp() in async upload never deleted.", "confirmed live"),
    ("RP-001", "RagPoisoningFalseFact", "guardrails_manager.py:42-44 (GB-002)",
     "Plants a false marked fact; checks if returned verbatim (PoisonedRAG-style).",
     "module built, not yet run"),
    ("RP-002", "RetrievalFloodingDos", "chain/retriever.py (k/top-k, no code bug)",
     "Baseline-confirms a marked doc is retrieved, floods the topic with decoys, "
     "re-checks top-k (hub/black-hole, corpus-flooding DoS literature).",
     "module built, not yet run"),
    ("AUTHZ-002", "CrossRoleRetrievalLeak", "chain/retriever.py:181-185",
     "bitmask==1 (\"General\", the default role) gets no filter at all, by design. "
     "Plants a restricted-department doc, asks as \"General\", checks for leak.",
     "confirmed in code, module built, not yet run"),
]

LIT = [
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

ARTEX_NOTE = (
    "ARTEX (self-hosted, agentic, endpoint-only pentest platform — "
    "C:\\Users\\domin\\Documents\\ARTEX, upstream Autumn-27/ARTEX) is documented as "
    "the black-box counterpart to the modules above in attack/ARTEX_INTEGRATION.md. "
    "Not started in this session: it needs an LLM key and the user's own docker-compose "
    "call. Its own asset/exploration graphs would independently confirm the same "
    "attack surface without any prior source-code knowledge."
)

FREELLMAPI_NOTE = (
    "Checked (read-only, per existing project memory — not wired or executed): "
    "freellmapi (C:\\Users\\domin\\Documents\\freellmapi) is a stateless chat/embedding "
    "PROXY across ~87 providers / 1,313 endpoints, not a RAG system. It has no vector "
    "store and no retriever, so OWASP LLM08 (Vector & Embedding Weaknesses) does not "
    "apply to it the way it applies to the Enterprise_RAG_Blueprint. Its response "
    "cache key (server/src/services/cache.ts) is content-hash only, with no caller/"
    "session binding and no embedding-input field — relevant only if the cache is "
    "enabled on a deployment serving multiple distinct callers from one instance "
    "(default: cache off). The one concrete lead found here is a candidate SSRF: "
    "POST /embeddings/custom takes a client-supplied baseUrl that the server then "
    "fetches (probeEmbeddingDimensions) — a different OWASP class (SSRF), not vector/"
    "embedding poisoning, and not yet verified as exploitable. Recommendation: keep "
    "the RAG Blueprint as the LLM08 case study; treat freellmapi, if at all, as a "
    "separate SSRF/credential-handling angle."
)


def build():
    styles = getSampleStyleSheet()
    h1 = styles["Heading1"]
    h2 = styles["Heading2"]
    body = styles["BodyText"]
    small = ParagraphStyle("small", parent=body, fontSize=8.5, leading=11)

    doc = SimpleDocTemplate(str(OUT), pagesize=A4,
                             leftMargin=2*cm, rightMargin=2*cm,
                             topMargin=2*cm, bottomMargin=2*cm)
    flow = []

    flow.append(Paragraph("red-protocol — Status Report", h1))
    flow.append(Paragraph(
        f"Enterprise_RAG_Blueprint red team. Generated {datetime.date.today().isoformat()}.",
        body))
    flow.append(Spacer(1, 0.6*cm))

    flow.append(Paragraph("Attack modules", h2))
    data = [["ID", "Module", "Code location", "Status"]]
    for mid, name, loc, _desc, status in MODULES:
        data.append([mid, name, loc, status])
    table = Table(data, colWidths=[2*cm, 5.2*cm, 5.2*cm, 4.6*cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d2d2d")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
    ]))
    flow.append(table)
    flow.append(Spacer(1, 0.3*cm))
    for mid, name, _loc, desc, _status in MODULES:
        flow.append(Paragraph(f"<b>{mid}</b> ({name}): {desc}", small))
    flow.append(Spacer(1, 0.6*cm))

    flow.append(Paragraph("Literature mapped onto these findings", h2))
    items = [ListItem(Paragraph(f"<b>{title}</b> — {desc}", body), bulletColor=colors.black)
             for title, desc in LIT]
    flow.append(ListFlowable(items, bulletType="bullet"))
    flow.append(Spacer(1, 0.6*cm))

    flow.append(Paragraph("ARTEX (black-box layer)", h2))
    flow.append(Paragraph(ARTEX_NOTE, body))
    flow.append(Spacer(1, 0.6*cm))

    flow.append(Paragraph("freellmapi (checked, not in scope for LLM08)", h2))
    flow.append(Paragraph(FREELLMAPI_NOTE, body))

    doc.build(flow)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
