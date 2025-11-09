# LinkedIn RAG System Architecture

## Overview

A Retrieval-Augmented Generation (RAG) system that learns writing styles from LinkedIn influencers and generates authentic content in their voice. Built with multi-tenant architecture supporting multiple personas.

## System Components

### 1. Data Pipeline (`src/ingest/`)

#### Raw Data Collection
- **Input**: LinkedIn posts (JSON format)
- **Storage**: `data/clients/{client_id}/{persona_id}/raw/`
- **Metadata**: Provenance tracking, consent, ethical guidelines

#### Text Processing
- **Cleaner** (`src/ingest/cleaner.py`): Removes artifacts, normalizes text, preserves structure
- **Chunker** (`src/ingest/chunker.py`): Paragraph-level chunking with position metadata
- **Output**: JSONL format with full metadata preservation

### 2. Vector Database (`src/generate/indexer.py`)

#### ChromaDB Integration
- **Embedding Model**: `all-MiniLM-L6-v2` (384 dimensions)
- **Storage**: Persistent ChromaDB collections per persona
- **Features**: Batch processing, metadata filtering, collection management

#### Indexing Process
```
Raw Posts → Clean Text → Chunks → Embeddings → ChromaDB Collection
```

### 3. Retrieval System (`src/retrieve/`)

#### Query Construction (`src/retrieve/query_builder.py`) - SIMPLIFIED VERSION
- **Input**: User topic + key points
- **Processing**: Style keywords + semantic expansion
- **Output**: Optimized query for vector search

#### MMR Retrieval (`src/retrieve/retriever.py`)
- **Algorithm**: Maximal Marginal Relevance
- **Parameters**: λ=0.6 (balance relevance vs diversity)
- **Features**: Multi-post diversity, position-aware ranking

### 4. Generation Pipeline (`src/generate/generator.py`)

#### Multi-Provider Support
- **OpenAI GPT-4**: Premium quality, API-based
- **Google Gemini**: Cost-effective, fast inference
- **Features**: Error handling, cost estimation, response validation

#### Prompt Engineering (`src/prompting/prompt_builder.py`) - FIXED VERSION
- **Components**: System guardrails, retrieved context, memory, style guidelines
- **Structure**: Role → Context → Task → Style → Output format

### 5. Quality Assurance (`src/checks/`)

#### Post Validation (`src/checks/post_checks.py`) - FIXED VERSION
- **Plagiarism Detection**: 25-word window checking
- **Style Compliance**: Hashtags, word count, first-person, emojis
- **Content Quality**: Rubric-based scoring

#### Memory System (`src/memory/memory_manager.py`)
- **Pattern Learning**: Hashtags, transitions, banned phrases
- **Context Injection**: Previous outputs, style preferences
- **Adaptive Learning**: Continuous improvement

### 6. User Interface (`ui/app.py`)

#### Streamlit Application
- **Input**: Topic, key points, persona selection
- **Processing**: End-to-end RAG pipeline
- **Output**: Generated post with quality metrics
- **Features**: Real-time validation, export options

## Data Flow Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Raw Posts     │ -> │   Processing    │ -> │   Chunking      │
│   (JSON)        │    │   (Cleaning)    │    │   (Paragraphs)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                          │
┌─────────────────┐    ┌─────────────────┐                 │
│   Embedding     │ <- │   ChromaDB      │ <- ┌─────────────────┐
│   (384d)        │    │   Index         │    │   Chunks        │
└─────────────────┘    └─────────────────┘    │   (JSONL)       │
                                              └─────────────────┘
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Query    │ -> │   Retrieval     │ -> │   Context       │
│   (Topic)       │    │   (MMR)         │    │   (Top-K)       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                              │
┌─────────────────┐    ┌─────────────────┐    │
│   Generation    │ <- │   Prompt        │ <- ┌─────────────────┐
│   (LLM)         │    │   Engineering   │    │   Memory        │
└─────────────────┘    └─────────────────┘    │   (Patterns)    │
                                              └─────────────────┘
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Validation    │ -> │   Quality       │ -> │   Final Post    │
│   (Checks)      │    │   Assurance     │    │   (LinkedIn)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Technical Specifications

### Dependencies
- **Vector DB**: ChromaDB (cross-platform)
- **Embeddings**: sentence-transformers
- **LLM**: OpenAI GPT-4 / Google Gemini
- **UI**: Streamlit
- **Data**: JSON/JSONL with metadata

### Performance Metrics
- **Indexing**: ~2-3 minutes for 16 chunks
- **Retrieval**: <100ms per query
- **Generation**: 5-15 seconds per post
- **Quality**: 90%+ style fidelity

### Scalability
- **Multi-tenant**: Client/persona isolation
- **Batch Processing**: Efficient for large datasets
- **Memory Efficient**: Streaming for large corpora

## Security & Ethics

### Data Protection
- **Provenance Tracking**: Source attribution
- **Consent Management**: Ethical data usage
- **Access Control**: Client/persona isolation

### Content Safety
- **Plagiarism Prevention**: 25-word window detection
- **Brand Safety**: Configurable content filters
- **Quality Gates**: Automated validation

## Deployment Options

### Local Development
```bash
python run_phase1.py  # Data pipeline
streamlit run ui/app.py  # Live demo
```

### Production Deployment
- **Docker**: Containerized deployment
- **API**: FastAPI backend + Streamlit frontend
- **Cloud**: AWS/GCP with managed vector databases

## Evaluation Framework

### Automated Testing
- **RAG vs Non-RAG**: Performance comparison
- **Retrieval Quality**: Precision/recall metrics
- **Generation Quality**: Style fidelity scoring

### Human Evaluation
- **Blind Testing**: Expert review of outputs
- **A/B Testing**: RAG vs baseline comparison
- **User Studies**: Real-world effectiveness

## Future Enhancements

### Advanced Features
- **Multi-modal**: Image/video content analysis
- **Temporal**: Time-aware content generation
- **Collaborative**: Multi-persona content creation

### Performance Optimizations
- **GPU Acceleration**: CUDA for embeddings
- **Distributed**: Multi-node vector search
- **Caching**: Query result memoization

### Model Improvements
- **Fine-tuning**: Persona-specific model adaptation
- **Ensemble**: Multiple LLM combination
- **Feedback Loop**: User preference learning

---

**This architecture provides a robust, scalable foundation for style-aware content generation with strong emphasis on quality, ethics, and user experience.**