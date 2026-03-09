# Hellobooks — AI Bookkeeping Assistant

An AI-powered Q&A assistant for accounting topics, built with a **Retrieval-Augmented Generation (RAG)** pipeline using OpenRouter embeddings, FAISS vector store, and GPT-4o-mini via OpenRouter.

---

## Architecture

```
User Question
     │
     ▼
Embed question (OpenAI text-embedding-3-small)
     │
     ▼
Similarity search against FAISS index
     │
     ▼
Top-5 relevant document chunks retrieved
     │
     ▼
Prompt = System instructions + Context + Question
     │
     ▼
GPT-4o-mini generates grounded answer
     │
     ▼
Rich-formatted answer displayed to user
```

---

## Project Structure

```
.
├── knowledge_base/               # Accounting knowledge documents
│   ├── bookkeeping.md
│   ├── invoices.md
│   ├── profit_and_loss.md
│   ├── balance_sheet.md
│   ├── cash_flow.md
│   ├── accounts_payable.md
│   ├── accounts_receivable.md
│   ├── general_ledger.md
│   └── tax_basics.md
├── src/
│   ├── __init__.py
│   ├── document_loader.py        # Load & chunk markdown files
│   ├── vectorstore.py            # FAISS index management + OpenAI embeddings
│   └── rag_pipeline.py           # RAG orchestration + LLM call
├── main.py                       # CLI entry point
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

---

## Prerequisites

| Requirement | Version |
|-------------|---------|
| Python      | 3.10+   |
| pip         | 23+     |
| OpenRouter API key | Any valid key — get one at https://openrouter.ai/keys |

---

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/hellobooks.git
cd hellobooks
```

### 2. Create and activate a virtual environment

```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

```bash
cp .env.example .env
```

Open `.env` and fill in your OpenRouter credentials:

```
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxxxxxxxxxxxxx
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```

### 5. Run the assistant

**Interactive mode (REPL):**
```bash
python main.py
```

**Single question:**
```bash
python main.py --query "What is the difference between accounts payable and accounts receivable?"
```

**Force rebuild of the FAISS index** (needed only when you add/edit knowledge base files):
```bash
python main.py --rebuild
```

---

## Docker Setup

### Build the image

```bash
docker build -t hellobooks .
```

### Run — interactive mode

```bash
docker run -it --env-file .env hellobooks
```

### Run — single query

```bash
docker run --env-file .env hellobooks --query "Explain the cash flow statement"
```

### Run — rebuild index inside container

```bash
docker run -it --env-file .env hellobooks --rebuild
```

> **Note:** The FAISS index is built inside the container at startup. To persist it across container restarts, mount a volume:
> ```bash
> docker run -it --env-file .env -v $(pwd)/faiss_index:/app/faiss_index hellobooks
> ```

---

## Example Questions

```
What is double-entry bookkeeping?
How do I read a balance sheet?
What is Days Sales Outstanding (DSO)?
Explain the difference between cash basis and accrual basis accounting.
What are the three sections of a cash flow statement?
How do I calculate gross profit margin?
What is an accounts payable aging report?
What taxes does a small business need to pay?
What is the general ledger and how does it relate to trial balance?
What payment terms does "2/10 Net 30" mean?
```

---

## How the RAG Pipeline Works

1. **Document Loading** (`src/document_loader.py`)
   - Reads all `.md` / `.txt` files from `knowledge_base/`
   - Splits each document into overlapping 800-character chunks (100-char overlap) to preserve context across boundaries

2. **Embedding & Indexing** (`src/vectorstore.py`)
   - Calls OpenRouter `text-embedding-3-small` to produce a 1536-dimensional vector for each chunk
   - Vectors are L2-normalised so inner-product search is equivalent to cosine similarity
   - Stored in a FAISS `IndexFlatIP` index and persisted to `faiss_index/` on disk

3. **Retrieval** (`src/vectorstore.py → search()`)
   - The user's question is embedded with the same model
   - FAISS returns the top-5 most similar chunks

4. **Generation** (`src/rag_pipeline.py`)
   - Retrieved chunks are assembled into a context block
   - A prompt combines system instructions + context + question
   - `gpt-4o-mini` generates a grounded, concise answer via OpenRouter

---

## Extending the Knowledge Base

Simply add new `.md` or `.txt` files to `knowledge_base/` and rebuild the index:

```bash
python main.py --rebuild
```

---

## Environment Variables

| Variable               | Required | Description                             |
|------------------------|----------|-----------------------------------------|
| `OPENROUTER_API_KEY`   | Yes      | Your OpenRouter API key                 |
| `OPENROUTER_BASE_URL`  | Yes      | `https://openrouter.ai/api/v1`          |

---

## Dependencies

| Package        | Purpose                                        |
|----------------|------------------------------------------------|
| `openai`       | SDK used with OpenRouter's drop-in base URL    |
| `faiss-cpu`    | Efficient vector similarity search             |
| `numpy`        | Vector normalisation                           |
| `rich`         | Beautiful CLI output                           |
| `python-dotenv`| Load `.env` configuration                      |
