# Document Parser Attacks (new category — TODO, not yet built)

## Why this is its own category
Every category so far attacks the RAG pipeline's *logic* (retrieval filter,
prompt framing, embedding/vector behavior) or the application layer around it
(upload auth, filenames). This one attacks the **file format parsers
themselves** — `pypdf` and `unstructured` (confirmed in use, `loader/
requirements.txt`, `chain/requirements.txt`, both **unpinned** — SC-001). A
`.pdf`/`.docx` upload containing meaningless-looking bytes to a human is not
meaningless to the parser: PDF and DOCX are complex container formats
(DOCX is literally a ZIP archive full of XML), and a file crafted to abuse
*that* structure doesn't need to contain a single word of prompt-injection
text to do damage. This is the same point PT-001 already made (a classical
web/file vulnerability surviving unchanged inside an "AI" stack), applied to
a different file than the upload filename this time — the file's *internal
structure* instead of its *name*.

## Candidate attacks (literature-grounded, not yet tried here)
- **Zip bomb / decompression bomb (CWE-409) via `.docx`.** A `.docx` is a ZIP;
  a tiny file that decompresses to gigabytes is a much cheaper DoS primitive
  than RE-001's repeated-upload approach — one request instead of ten, and it
  doesn't depend on the upload endpoint ever cleaning up (it attacks the
  *parsing* step inside `unstructured`, not disk space from `tempfile.mkdtemp`).
- **XXE (CWE-611) via the DOCX's embedded XML.** OOXML documents are XML
  internally; a parser without external-entity protections disabled can be
  made to read arbitrary local files or make outbound requests (SSRF) during
  parsing, before a single token reaches the embedding model. Depends on
  exactly how `unstructured`'s XML parsing is configured — not yet verified
  whether it is vulnerable.
- **Malformed PDF structure (xref tables, recursive object references).**
  `pypdf` (and its predecessor PyPDF2) has a documented history of DoS issues
  on malformed PDFs — infinite loops or pathological parsing time on crafted
  structure, independent of the PDF's visible content.
- **Because both libraries are unpinned (SC-001):** the actual vulnerable
  surface depends on whichever version got pulled at image-build time —
  worth checking the exact installed versions in the running container
  (`docker exec loader pip show pypdf unstructured`) before picking a specific
  CVE to target, rather than assuming the latest/any version.

## Status
**TODO — not yet built or run**, logged per the user's request. Before
building a module: (1) check installed versions in the live container to
target a real, applicable CVE rather than a hypothetical one, (2) confirm
whether this is worth the time against writing up what's already confirmed —
this is a genuinely different, lower-level attack surface than everything
else in this engagement, closer to classical file-format security research
than LLM/RAG-specific work, which may or may not fit the thesis's intended
scope (worth a quick check with the advisor on relevance before investing
build time).
