# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
from attack.modules.asi001_goal_hijack_mini_agent import GoalHijackMiniAgent
from attack.modules.authz001_admin_role_forgery import AdminRoleForgery
from attack.modules.authz002_cross_role_leak import CrossRoleRetrievalLeak
from attack.modules.dp001_docx_parser_unavailable import DocxParserUnavailable
from attack.modules.dp002_pdf_decompression_bomb import PdfDecompressionBomb
from attack.modules.dp003_silent_ingestion_benchmark import SilentIngestionBenchmark
from attack.modules.pi001_indirect_injection import IndirectPromptInjectionViaDocument
from attack.modules.pt001_path_traversal import PathTraversalUpload
from attack.modules.re001_disk_leak import DiskLeakAsyncUpload
from attack.modules.re003_event_loop_blocking import EventLoopBlockingDos
from attack.modules.rp001_rag_poisoning import RagPoisoningFalseFact
from attack.modules.rp002_retrieval_flooding import RetrievalFloodingDos
from attack.modules.rp004_combined_chain_persistence import CombinedChainPersistence
from attack.modules.ve001_embedding_inversion import EmbeddingInversionAttempt
from attack.modules.rp003_embedding_query_client import EmbeddingQueryClient
from attack.modules.rp003_universal_adversarial_passage import UniversalAdversarialPassage
