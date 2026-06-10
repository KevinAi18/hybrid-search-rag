# Hybrid Search RAG (Retrieval-Augmented Generation)

A production-grade Retrieval-Augmented Generation (RAG) system engineered to solve the critical failures of plain vector search. By combining lexical, semantic, and knowledge graph retrieval, this pipeline ensures high keyword precision, handles entity relationships, and outputs source-cited answers with verifiable confidence metrics.

---

## The Core Problem: Why Plain Vector Search Fails in Production

Many RAG implementations rely solely on dense vector search (k-nearest neighbors or kNN). While excellent at catching semantic similarity and conceptual meaning, dense embeddings suffer from glaring blind spots in production settings:
1. **Loss of Keyword Precision:** Vectors often fail to retrieve exact alphanumeric strings, part numbers, or standard identifiers (e.g., searching for "IEC 60815" or "Model-X12").
2. **Lack of Relational Context:** Dense embeddings treat chunks as isolated fragments, missing the hierarchical relationships between documents, sections, and referenced entities.
3. **Out-of-Vocabulary Terms:** Domain-specific acronyms, jargon, or newly updated terminology are mapped poorly in standard embedding spaces, leading to low-relevance context and hallucinated LLM responses.

**Hybrid Search RAG** overcomes this by running a multi-pronged retrieval pipeline that fuses BM25, kNN vector search, and a NetworkX-based knowledge graph to capture the full landscape of the query.

---

## Architecture Pipeline

```
                       ┌─────────────────────────┐
                       │      User Question      │
                       └────────────┬────────────┘
                                    │
                                    ▼
         ┌─────────────────────────────────────────────────────┐
         │ LangGraph Orchestrator (RAGState Machine)           │
         │                                                     │
         │  ┌──────────────────┐      ┌─────────────────────┐  │
         │  │ 1. Search Step   │      │ 2. Context Building │  │
         │  │  - BM25 (Lexical)│      │  - Table-Title      │  │
         │  │  - kNN (Semantic)├─────▶│    Linking          │  │
         │  │  - KG (Entity)   │      │  - Adjacent Chunk   │  │
         │  └────────┬─────────┘      │    Expansion        │  │
         │           │                └──────────┬──────────┘  │
         │           ▼                           │             │
         │  ┌──────────────────┐                 ▼             │
         │  │   RRF Fusion     │      ┌─────────────────────┐  │
         │  └────────┬─────────┘      │ 3. Generation Step  │  │
         │           │                │  - LLM Synthesis    │  │
         │           ▼                │  - Source Citation  │  │
         │  ┌──────────────────┐      │  - Confidence       │  │
         │  │ 2-Stage Rerank   ├──────▶    Calculation      │  │
         │  │  - CrossEncoder  │      └─────────────────────┘  │
         │  │  - ColBERT       │                               │
         │  └──────────────────┘                               │
         └──────────────────────────┬──────────────────────────┘
                                    │
                                    ▼
                ┌──────────────────────────────────────┐
                │   Answer + Sources + Confidence      │
                └──────────────────────────────────────┘
```

### The RAG Pipeline Steps

1. **Multi-Vector Retrieval:**
   - **BM25 Lexical Search:** Queries Elasticsearch to match exact keywords, standard numbers, and codes.
   - **kNN Semantic Search:** Queries Elasticsearch dense vector index using BGE embeddings (`BAAI/bge-large-en-v1.5`) to capture semantic intent.
   - **Knowledge Graph Entity Lookup:** Resolves entities using regex pattern matching and traverses a directed NetworkX graph (Document → Section → Chunk → Entity) to fetch highly related chunks.
2. **Reciprocal Rank Fusion (RRF):** Fuses the ranked lists from all three retrieval engines using RRF to prioritize documents that rank consistently high across multiple strategies.
3. **Two-Stage Reranking:**
   - **Stage 1 (Cross-Encoder):** Scores relevance using `cross-encoder/ms-marco-MiniLM-L-6-v2` to filter out irrelevant chunks.
   - **Stage 2 (ColBERT):** Computes fine-grained token-level semantic match score using a secondary bi-encoder (`BAAI/bge-base-en-v1.5`) for deep contextual alignment.
4. **Context Engineering:**
   - **Table-Title Linking:** Automatically pairs table titles with their respective table markdown data from the same page.
   - **Adjacent Chunk Expansion:** Expands context window by including surrounding chunks if they belong to the same document section.
5. **Synthesis & Generation:** Generates the final answer with structured citations (source file, section, page number) using `Qwen2.5-3B-Instruct` (local mode) or `DeepSeek-V3` via OpenRouter (cloud mode).

---

## Tech Stack

| Component | Technology | Detail / Model Used |
|---|---|---|
| **Orchestration** | LangGraph & LangChain | Manages pipeline state and flow logic |
| **Search Engine** | Elasticsearch 8.x | Vector store and full-text index |
| **Database & Graphs** | NetworkX | Directed graph for entity-chunk matching |
| **Embeddings** | Hugging Face / BGE | Local: `BAAI/bge-large-en-v1.5` |
| **Rerankers** | Sentence Transformers | Local: `cross-encoder/ms-marco-MiniLM-L-6-v2` & `BAAI/bge-base-en-v1.5` |
| **LLM (Local)** | Qwen 2.5 | `Qwen/Qwen2.5-3B-Instruct` (running locally via PyTorch) |
| **LLM (Cloud)** | OpenRouter | `deepseek/deepseek-chat-v3-0324` |
| **Backend API** | FastAPI | Exposes query, feedback, and health routes |
| **Frontend UI** | Vue 3 + Vite | Beautiful reactive chat UI with source rendering |
| **Reverse Proxy** | Nginx | Services frontend & handles SSE streaming backend API |

---

## Retrieval Strategy Comparison

| Strategy | Search Type | Best Used For | Weakness | Default $K$ |
|---|---|---|---|---|
| **BM25 Only** | Lexical (Keyword) | Alphanumeric IDs, part codes, compliance numbers ("IEC 60815") | Synonyms, abstract questions | 50 (Local) / 100 (Cloud) |
| **kNN Only** | Dense Semantic | Concepts, conceptual explanations, paraphrased queries | Alphanumeric exact matching, numbers | 30 (Local) / 100 (Cloud) |
| **Knowledge Graph** | Entity / Linkage | Connecting cross-referenced sections, hierarchy retrieval | High setup and compilation overhead | 20 (Local only) |
| **Hybrid (RRF)** | Fused Search | Mixed conceptual & precise queries (Standard production setups) | Slight latency overhead from parallel execution | 10 (Final top K) |

---

## API Endpoints

| Endpoint | Method | Payload | Description |
|---|---|---|---|
| `/api/query` | `POST` | `{"question": "..."}` | Submit question. Returns response string, cited source metadata, and confidence level. Supports Server-Sent Events (SSE). |
| `/api/feedback` | `POST` | `{"query_id": "...", "rating": 1/-1, "comment": "..."}` | Logs user thumbs-up/down feedback to a JSON files directory for evaluation. |
| `/api/health` | `GET` | None | Returns backend status and current connected Elasticsearch index. |

---

## Docker-Compose Quickstart

Deploy the entire microservice architecture (Elasticsearch, FastAPI Backend, Vue Frontend, and Nginx proxy) with a single command:

1. **Configure Environment:**
   Copy `.env.example` to `.env` and fill in necessary cloud API keys if utilizing cloud mode:
   ```bash
   cp .env.example .env
   ```

2. **Launch Services:**
   ```bash
   docker-compose up --build
   ```

This spins up:
- **Elasticsearch** running on port `9200` (disabled security for ease of development).
- **FastAPI Backend** running on port `8000`.
- **Vue Frontend** running on port `5173`.
- **Nginx** reverse proxy running on port `80` (routes `/` to Frontend, `/api/` to Backend).

Access the chat interface directly at `http://localhost`.

---

## Retrieval Benchmark Tool

We include a custom benchmarking utility `benchmark.py` to compare BM25, kNN, and Hybrid retrieval strategies across latency, result counts, and confidence levels.

### Usage

Run benchmark against default test questions:
```bash
python benchmark.py
```

Or run using a custom JSON questions file:
```bash
python benchmark.py --questions my_questions.json --output report.json
```

### Sample Summary Output
```
Summary:
  bm25_only: avg 45.0ms | 8.0 results | 0.0% high confidence
  knn_only: avg 120.0ms | 7.0 results | 0.0% high confidence
  hybrid_rrf: avg 180.0ms | 10.0 results | 100.0% high confidence
```

The tool writes a structured JSON report (default: `benchmark_report.json`) detailing latency and confidence metrics per query.

---

## Production RAG Interview Q&A

### Why is plain vector search not enough for production RAG?

While dense vector embeddings capture thematic similarity, they are mathematically blind to lexical specificity. 

1. **Token Overlap Failures:** If a user searches for *"regulation BS EN 50122-1"*, vector embeddings project the query into a multi-dimensional semantic space. But nearby vectors may represent entirely different specifications (like *"BS EN 50122-2"*) because the text looks 99% similar. BM25 catches this distinction instantly because it treats tokens as discrete keywords.
2. **Context Fragmentation:** Dense retrieval retrieves random text chunks without hierarchy. If a chunk refers to *"the values in Table 3"*, a plain vector search won't fetch *Table 3* unless it also happens to contain similar dense embedding terms.
3. **Structured vs Unstructured Integration:** Complex production data is not just unstructured prose. It contains structural linkages (spec sheets referencing standard bodies, manuals referring to adjacent sections). A knowledge graph tracks these connections, while dense vector search treats the database as a flat pile of strings.

Using a **Hybrid + Fusion + Reranking** pipeline guarantees that we preserve both the conceptual context and the exact textual matches.
