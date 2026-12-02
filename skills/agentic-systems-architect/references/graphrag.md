# GraphRAG and Knowledge Graph Engineering

A graph is justified by the *questions*, not by the presence of documents. Do not add a graph database because a project uses RAG.

**Terminology:** a *knowledge graph* is a data model (typed entities, typed relations, provenance); a *graph database* is one way to store it; *GraphRAG* is a retrieval approach over it. Typed node/edge tables in Postgres are a knowledge graph - name them as one in designs and decision records, and decide the storage engine separately.

## Contents
- When a graph helps (and when it doesn't)
- Approaches compared
- Ontology and schema design
- Construction pipeline: extraction, resolution, provenance
- Storage options
- Retrieval and query planning
- Updates and consistency
- Evaluation
- Cost control

## When a graph helps

Justified signals:
- **Multi-hop relational questions:** "Which suppliers of components used in product X are located in sanctioned regions?"
- **Corpus-wide sensemaking:** "What are the main themes across 5,000 incident reports?" - where top-k chunks cannot represent the whole corpus.
- **Relationships are first-class data** already (CMDB, org charts, ownership, lineage, citations, dependencies).
- **Explainability via paths** is a requirement (audit trails of how an answer connects entities).

Not justified:
- Flat Q&A over policies/manuals where answers live in 1-3 passages.
- Small corpora (fits in context) or few entity types.
- "Graphs are more advanced." Measure hybrid RAG first; add a graph for the question classes it fails.

## Approaches compared

| Approach | How | Strengths | Costs / risks | Fits |
|---|---|---|---|---|
| **Entity metadata + relational tables** | Extract entities into tables; join; filter retrieval by entity | Cheap, familiar, often enough | Limited deep traversal | Few hops, known entity types |
| **Structured KG from existing data** | Load systems of record into a graph; LLM translates questions to queries (e.g., Text2Cypher) | Accurate, no extraction noise | Query generation must be validated; schema needed | Data already structured |
| **LLM-extracted KG + community summaries** (Microsoft GraphRAG; Edge et al. 2024, arXiv:2404.16130) | Extract entities/relations/claims from text units, cluster with Leiden, summarize communities | Global questions over a corpus; local entity questions | Expensive indexing (many LLM calls), extraction noise, re-index cost | Sensemaking over large unstructured corpora |
| **Lighter graph-augmented retrieval** (e.g., LightRAG, arXiv:2410.05779; HippoRAG, arXiv:2405.14831) | Entity/relation index combined with vector retrieval | Cheaper than full community summarization | Less mature; verify maintenance status | Multi-hop over text with moderate budget |
| **Hybrid graph + vector** | Vector search finds entry chunks/entities, graph expands neighbors | Combines semantic recall with relationships | Two retrieval paths to tune | Mixed question types |

Microsoft GraphRAG query modes (per its docs): Local (entity neighborhoods), Global (community summaries), DRIFT (local plus community context), Basic (top-k vector). Check the current docs; the project changes configuration between versions.

## Ontology and schema design

- Start from the **question inventory**: list 20-50 real questions; derive entity types and relations needed to answer them. Anything not needed by a question is out of v1.
- Keep the schema small: typically 5-15 entity types, 10-30 relation types, each with a definition and examples.
- Give entities stable IDs and canonical names; store aliases separately.
- Every node and edge carries **provenance**: source document ID, chunk ID, extraction run, confidence, timestamp.
- Reuse existing ontologies/identifiers where they exist (product SKUs, LEIs, ICD codes) to make resolution easier.

## Construction pipeline

1. **Chunk** text (see [advanced-rag.md](advanced-rag.md)).
2. **Extract** with schema-constrained structured output: entities (type, name, attributes), relations (head, type, tail, evidence span). Validate types against the schema in code; drop or quarantine invalid triples.
3. **Resolve entities:** blocking (by type + normalized name/key), candidate matching (string similarity, embeddings, attribute agreement), decision (rules, classifier, or LLM for ambiguous pairs), human review for high-impact merges. Measure precision/recall of merges on a labeled sample - bad merges poison the graph.
4. **Load** with upserts keyed by canonical IDs; edges deduplicated by (head, type, tail) with evidence accumulated.
5. **Summarize** (only if using community-based global retrieval): detect communities (Leiden/Louvain), summarize bottom-up.

## Storage options

- **Postgres tables** (nodes, edges, provenance) with recursive CTEs: fine for modest graphs and shallow traversals; keeps one datastore.
- **Graph databases** (e.g., Neo4j, Memgraph, Amazon Neptune): variable-length traversals, path queries, and graph algorithms at scale; added operational cost.
- **In-memory** (e.g., NetworkX) for offline analysis and community detection, not as a serving store for large graphs.

Choose by traversal depth, graph size, query concurrency, and team experience - and record the gate in the decision log.

## Retrieval and query planning

- **Entity linking first:** map entities in the question to graph IDs (exact/alias match, then embedding match).
- **Local retrieval:** k-hop neighborhood around linked entities, filtered by relation types relevant to the question; attach provenance chunks.
- **Global retrieval:** community summaries ranked by relevance; map-reduce over them for corpus-wide questions (costly - bound the number of summaries).
- **Text-to-query (Cypher/SQL/SPARQL):** give the model the schema and examples; validate generated queries (parse, read-only, allowed labels, mandatory `LIMIT`, timeout); execute with a read-only role; on failure, one repair attempt then fall back to vector/hybrid retrieval.
- **Planner:** classify the question (lookup / multi-hop / aggregate / global / unstructured) and route: SQL/graph query for structured, local graph for multi-hop, community summaries for global, hybrid RAG for passage questions.

## Updates and consistency

- Incremental: re-extract only changed documents; remove edges whose only evidence came from deleted/changed chunks (provenance makes this possible).
- Recompute communities/summaries on a schedule or when change volume crosses a threshold, not per document.
- Constraints: unique IDs, allowed relation types per entity pair, required provenance - enforce at load time.
- Periodic consistency checks: orphan nodes, duplicate entities, edges without evidence.

## Evaluation

- **Extraction:** precision/recall of entities and relations on a labeled sample.
- **Resolution:** merge precision/recall (false merges are worse than missed merges for most domains).
- **Retrieval:** for multi-hop questions, does the retrieved subgraph contain the gold path/evidence?
- **End-to-end:** compare against a hybrid-RAG baseline on the same question set, broken down by question class. Keep the graph only for classes where it wins by a margin that justifies its cost.
- Track indexing cost (LLM calls, tokens) and query latency vs baseline.

## Cost control

Pilot on a representative subset, estimate full-corpus indexing cost (`chunks x extraction calls x tokens x price`), use smaller models for extraction where eval allows, cache extraction results by chunk hash, and avoid re-indexing everything on minor schema changes.
