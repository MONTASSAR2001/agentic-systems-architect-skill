# Advanced RAG Engineering

Vector search alone is rarely sufficient. Retrieval quality is decided mostly by ingestion, chunking, metadata, hybrid search, and reranking - measure each.

## Contents
- First: do you need RAG?
- Ingestion pipeline
- Chunking
- Embeddings
- Retrieval: sparse, dense, hybrid, filters
- Query transformation
- Structure-aware retrieval (parent-child, hierarchical, multi-vector)
- Reranking and context assembly
- Citation grounding
- Index lifecycle: incremental updates, versioning, deletion
- Store selection
- Failure modes

## First: do you need RAG?

- **Corpus fits in context** (rough guide from Anthropic's contextual retrieval write-up: under ~200k tokens) and changes slowly: put it in the prompt with prompt caching. Simpler and often more accurate.
- **Structured data** (tables, records): use SQL/API tools, not embeddings.
- **Exact lookups** (IDs, codes, names): keyword/full-text search.
- Otherwise: RAG, starting with the simplest pipeline that meets the retrieval eval.

## Ingestion pipeline

`fetch -> parse -> normalize -> enrich metadata -> chunk -> (contextualize) -> embed -> index`, each stage idempotent and keyed by content hash.

- **Parsing:** use format-specific parsers (HTML, DOCX, PDF text layer). Preserve structure: headings, lists, tables (as Markdown/HTML), page numbers. Evaluate parsers on your hardest documents; parsing errors are silent retrieval failures.
- **OCR / multimodal:** only for scanned or image-heavy content. Options: OCR engines, layout-aware document AI services, or vision-language models for page understanding. Store page images when answers must cite visual evidence. Measure OCR quality (character error rate) on a sample.
- **Normalization:** unicode normalization, de-hyphenation, boilerplate removal (headers/footers/nav), deduplication (exact hash + near-duplicate via MinHash/SimHash when duplicates are common).
- **Metadata:** source, URL/path, title, section path, author, created/updated dates, document type, language, **access control (ACL/tenant)**, version. Metadata powers filters, citations, freshness ranking, and security.
- **Throughput:** batch embeddings, bound concurrency to provider rate limits, run ingestion in workers separate from the query path.

## Chunking

| Strategy | Use when | Notes |
|---|---|---|
| Fixed-size with overlap | Homogeneous prose, baseline | Start ~300-800 tokens, 10-20% overlap; tune by eval |
| Structure-aware (headings, sections, list items) | Docs with structure (manuals, policies, wikis) | Usually the best default; keep section path as metadata |
| Semantic (split on embedding-similarity drops) | Long unstructured prose | Extra compute at ingest; verify gain on eval |
| Table/code aware | Tables, code | Keep tables whole or by row groups with headers repeated |
| Proposition / small units | Fact-dense content, precise QA | More chunks, more storage; pair with parent retrieval |

**Contextual retrieval:** prepend a short LLM-generated context (what document/section the chunk belongs to) to each chunk before embedding and BM25 indexing. Anthropic reported top-20 retrieval failure reductions of 35% (contextual embeddings), 49% (+ contextual BM25), and 67% (+ reranking) on their benchmarks. Costs one LLM call per chunk at ingest (prompt caching of the full document reduces it). Re-measure on your corpus.

## Embeddings

- Select by **your** retrieval eval, not leaderboard rank alone (MTEB is a starting shortlist). Test 2-3 candidates on a few hundred labeled queries.
- Criteria: retrieval quality on your domain and languages, max input length, dimension (storage/latency), cost, hosting/data residency, license.
- Use the model's query/document prefixes or input types where required.
- Pin the model version; store `embedding_model` per vector; re-embedding is a migration (dual-write or rebuild index, then switch).

## Retrieval: sparse, dense, hybrid, filters

- **Sparse (BM25 / full-text):** exact terms, IDs, rare words, names. Cheap and strong baseline.
- **Dense:** paraphrase and semantic similarity.
- **Hybrid:** run both, fuse. Reciprocal Rank Fusion is robust and parameter-light: `score(d) = sum over lists 1 / (k + rank(d))`, with `k = 60` (Cormack et al., 2009). Weighted score fusion needs score normalization and tuning.
- **Metadata filtering:** apply **ACL/tenant filters inside the query** (pre-filter), never after generation. Check how your store handles filtered ANN (pre- vs post-filter can silently drop recall).
- ANN parameters (e.g., HNSW `ef_search`) trade recall for latency - measure recall vs exact search on a sample.

## Query transformation

Each adds an LLM call (latency + cost); adopt only with measured gain.
- **Rewrite / condense:** turn a conversational follow-up into a standalone query. Usually worth it for chat.
- **Multi-query:** N paraphrases, retrieve for each, fuse. Helps recall on ambiguous queries.
- **Decomposition:** split multi-part questions into sub-queries (may be iterative - see [agentic-rag.md](agentic-rag.md)).
- **HyDE:** embed a hypothetical answer (Gao et al., 2022, arXiv:2212.10496). Helps some domains, hurts others.
- **Routing:** choose index/source by query type or metadata (product, year, language).

## Structure-aware retrieval

- **Parent-child (small-to-big):** match on small chunks, return the parent section for context.
- **Hierarchical:** retrieve documents/sections by summary first, then chunks within them. Useful for large, well-structured corpora.
- **Multi-vector:** multiple vectors per document (summary, questions it answers, chunks) or late-interaction models (ColBERT, Khattab & Zaharia 2020, arXiv:2004.12832) for higher precision at more storage.

## Reranking and context assembly

- Retrieve generously (e.g., top 30-100 from hybrid), rerank with a cross-encoder or reranking API, keep top 5-10. Measure latency added (often tens to hundreds of ms).
- **Compression:** drop irrelevant sentences or extract relevant spans when context is long; verify it doesn't remove evidence.
- **Ordering:** put the most relevant chunks first; models can underuse mid-context information ("Lost in the Middle", Liu et al. 2023, arXiv:2307.03172).
- Deduplicate overlapping chunks; include titles, section paths, and dates with each chunk.

## Citation grounding

- Give each chunk a stable ID; require the model to cite IDs per claim (structured output).
- **Verify citations in code:** cited IDs exist in the provided context; optionally check that quoted spans appear verbatim in the cited chunk.
- Instruct and test abstention: when evidence is missing, answer `insufficient_evidence` rather than guess.
- Render citations as links to the source location (page, section anchor).

## Index lifecycle

- **Incremental indexing:** detect changes by content hash / updated timestamp; re-process only changed documents.
- **Versioning:** keep `doc_id`, `version`, `content_hash`; old versions either deleted or flagged non-current.
- **Deletion:** propagate source deletions to every derived artifact (chunks, vectors, BM25 entries, caches, graph nodes). Test it - deletion is also a compliance requirement.
- **Reindexing:** build a new index alongside, validate with the retrieval eval, then swap (alias).

## Store selection

Prefer the store you already operate: Postgres + pgvector + full-text, or an existing OpenSearch/Elasticsearch cluster, covers many workloads. Move to a dedicated vector database when measurements show the need (vector count, QPS, filtered-search latency, multi-tenancy features). See [framework-selection.md](framework-selection.md).

## Failure modes

| Symptom | Likely cause | Fix |
|---|---|---|
| Right doc never retrieved | Parsing/chunking loss, missing keyword path | Inspect chunks; add BM25; contextual chunks |
| Retrieved but answer wrong | Too many distractors, ordering, weak prompt | Rerank, fewer chunks, cite-then-answer |
| Answers from stale docs | No versioning/freshness | Version metadata, filters, recency boost |
| Leaks across users | Post-filtering or missing ACL metadata | Pre-filter by ACL in the query; test it |
| Good offline, bad in prod | Eval set unrepresentative | Sample real queries into the golden set |

Retrieval evaluation (recall@k, MRR, context precision/recall): [evaluation-and-testing.md](evaluation-and-testing.md).
