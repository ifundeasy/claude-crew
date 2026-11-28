---
name: rag-design
description: Design or change retrieval-augmented generation (RAG) — chunking, hybrid search, re-ranking, in-query access control, checked citations, retrieval evals. Use when a model must answer from private knowledge, or RAG output is wrong, stale, or leaked.
---

# RAG design

## Rules
- Retrieve only when the model needs knowledge it lacks, that changes, that is private, or that must be cited. Compare first: a small static corpus in a cached prompt, or a tool that queries the system of record, may be simpler and more accurate.
- Enforce access control at retrieval time. Every chunk carries the source's tenant and permission metadata; the query filters by the caller's identity inside the search, before ranking, never after the top-k and never by asking the model to withhold. Permission changes and deletions reach the index within a stated time, and leak tests run in CI (`multi-tenant-data-isolation`). (LLM02:2026 Sensitive Information Disclosure; LLM09:2026 Vector and Embedding Weaknesses)
- Retrieved content is untrusted data: it enters the prompt in labelled blocks with source and chunk ID, and instructions found in it are never followed (`llm-security`). Ingest only from an allow-list of sources with recorded provenance. (LLM01:2026 Prompt Injection; LLM05:2026 Data and Model Poisoning)
- Embeddings and indexes carry the classification of their source text: same access control, encryption, retention, and deletion.
- Pin the embedding model version. Vectors from different models or versions are not comparable: a change means re-embedding the whole index and rerunning the retrieval eval.
- Evaluate retrieval separately from generation; a good model can hide a bad retriever.

Risk IDs: OWASP Top 10 for LLM Applications 2026 (genai.owasp.org/top-10-for-llm-applications-2026, accessed 2026-11-28).

## Pipeline
```mermaid
flowchart LR
  S[Allow-listed sources] --> I[Parse, clean, redact, record provenance]
  I --> C[Chunk with metadata and ACL]
  C --> E[Embedding index]
  C --> K[Keyword index]
  Q[Query with caller identity] --> F[Filter by tenant and permissions]
  F --> E
  F --> K
  E --> U[Fuse and re-rank]
  K --> U
  U --> A[Assemble context with chunk IDs]
  A --> G[Generate with citations]
  G --> V[Check citations in code]
```

## Chunking
| Strategy | Use for | Watch |
|---|---|---|
| Fixed size with overlap | Homogeneous prose | Splits sentences, tables, and code |
| Structure-aware (headings, sections, functions, table rows) | Documentation, manuals, code, policies | Uneven sizes; very long sections need a second split |
| Parent–child (retrieve small chunks, pass their larger parent) | Precise matching that needs surrounding context | Duplicate parents in the context |
| Contextual (prepend a short document-level description to each chunk before embedding and keyword indexing) | Chunks ambiguous out of context | One model call per chunk at ingestion |

Tune chunk size and overlap on the retrieval eval; there is no universal number. For contextual chunks, Anthropic reported top-20 retrieval failures falling by 35% with contextual embeddings, 49% with contextual keyword search added, and 67% with re-ranking added, on its own datasets (anthropic.com/engineering/contextual-retrieval, 2024-09-19, accessed 2026-11-28); measure on yours.

## Search and ranking
- Dense embeddings match meaning; keyword search (for example BM25) matches exact terms, identifiers, codes, and names. Use both when queries contain either.
- Fuse ranked lists with reciprocal rank fusion: score(d) = Σ 1 / (k + rank_i(d)). Its authors fixed k = 60 in a pilot and found it near-optimal but not critical (Cormack, Clarke, Büttcher, SIGIR 2009, doi 10.1145/1571941.1572114).
- Re-rank the top candidates with a cross-encoder or model re-ranker, then pass only the best few. Set a relevance threshold below which nothing is passed.
- Filter on metadata: tenant, permissions, document type, language, effective date, version. Rewrite conversational follow-ups into standalone queries.
- Assemble context deduplicated, with source, version, and chunk ID per block. Models use information in the middle of long contexts less reliably than at the start or end (Liu et al., "Lost in the Middle", TACL, arXiv 2307.03172, accessed 2026-11-28): keep the context small and put the strongest chunks first.

## Citations and grounding
- Every chunk has a stable ID (document, version, section). The output cites IDs in a schema field; code checks that each cited ID was in the context, drops or flags claims without one, and links only to sources the caller may open.
- When nothing relevant is retrieved, the answer says the sources do not contain it, instead of answering from the model's memory, unless the product explicitly allows that and labels it. (LLM07:2026 Misinformation)

## Freshness and deletion
- Ingest incrementally on change events or a schedule; store source version and ingestion time per chunk; report index lag and stale-chunk share.
- A source deletion or retention expiry removes its chunks, vectors, and caches within the stated time (`data-retention`); verify with a test.

## Evaluation
| Stage | Metrics | Labelled data |
|---|---|---|
| Retrieval | Recall@k (needed chunk in the top k), precision@k, MRR, nDCG | Queries with their relevant chunk IDs |
| Access control | Zero documents outside the caller's permissions, in results or citations | Queries per persona and tenant with forbidden documents |
| Generation | Groundedness, citation correctness, answer correctness, correct "not found" (`llm-evaluation`) | Golden question–answer pairs |
| Operations | p95 retrieval and end-to-end latency, tokens and cost per query, index lag | Traces (`llm-observability`) |

## Procedure
1. **Need.** Questions to answer, sources, users and permissions, freshness requirement, and the no-retrieval alternative.
2. **Ingestion.** Source allow-list, parsers, redaction, provenance, permission metadata, and update and deletion triggers.
3. **Chunking and indexes.** Strategy, embedding model pinned by version, keyword index, and metadata schema.
4. **Retrieval.** Permission filter inside the query, hybrid search, fusion, re-ranking, threshold, and k.
5. **Context and citations.** Data blocks with IDs, citation schema, and the code check.
6. **Evaluate** retrieval, access control, and generation separately against a baseline, within the approved budget.
7. **Operate.** Index lag, deletion propagation, retrieval quality signals, and leak tests in CI.

## Output
| Item | Value |
|---|---|
| Sources and owners | <…> |
| Chunking, embedding model and version, keyword index | <…> |
| Permission model and filter location | <…> |
| Fusion, re-ranker, threshold, k | <…> |
| Freshness and deletion SLA | <…> |
| Retrieval eval (recall@k, MRR) and leak tests | <baseline → result> |
| Generation eval (groundedness, citations) | <baseline → result> |

## Quality checklist
- [ ] The no-retrieval alternative was considered and the reason for retrieval recorded.
- [ ] Permissions are enforced inside the retrieval query, and leak tests pass for every persona and tenant.
- [ ] Retrieved content is delimited and labelled, and ingestion sources are allow-listed with provenance.
- [ ] The embedding model is pinned; changing it re-embeds the whole index.
- [ ] Citations are checked in code against the supplied context.
- [ ] Deletions and permission changes propagate within a stated, tested time.
- [ ] Retrieval and generation have separate metrics and baselines.

## Pitfalls
- Filtering permissions after the top-k, which leaks through counts and snippets and leaves restricted users with empty results.
- Judging only final answers, so a retrieval regression hides behind a model that guesses well.
- Changing the chunker or embedding model without re-embedding everything and rerunning the retrieval eval.
