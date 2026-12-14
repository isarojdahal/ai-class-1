# RAG Project

A local Retrieval-Augmented Generation (RAG) pipeline built with LangChain, Ollama, and FlashRank.

## Pipeline Overview

1. **Document Loading**: Loads PDF files from `assets/` using `PyMuPDFLoader`.
2. **Text Splitting**: Splits documents into chunks (`chunk_size=1000`, `chunk_overlap=200`) with `RecursiveCharacterTextSplitter`.
3. **Embeddings & Vector Store**: Embeds chunks in batches using Ollama (`nomic-embed-text:latest`) and stores them in `InMemoryVectorStore`.
4. **Retrieval & Reranking**:
   - Retrieves top `k=15` candidate chunks via vector similarity search.
   - Reranks candidates down to `top_n=3` using `FlashrankRerank` (`ms-marco-MiniLM-L-12-v2` cross-encoder) to improve context relevance before generation.
5. **Generation**: Passes the reranked context and query to `ChatOllama` (`llama3.2:latest`).

## Setup

```zsh
uv sync
```

Run the cells in `main.ipynb` using the `.venv` kernel.
