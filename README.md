# Telegram RAG Tax Assistant

A Telegram-based AI assistant for answering questions about Indonesian tax regulations and guidelines using **Retrieval-Augmented Generation (RAG)**.

This project integrates LangChain, Qdrant Cloud, Hugging Face Embeddings, BM25 Hybrid Search, and OpenRouter LLM to retrieve relevant information from PDF documents and generate context-based answers in Indonesian.

Each response includes document references with the source filename and page number to help users trace the information.

> **Disclaimer:** This assistant provides informational responses based on the available reference documents. Its answers are not official tax advice and should not be considered a substitute for consultation with a qualified tax professional or official tax authority.

---

## 1. Project Overview

The Telegram RAG Tax Assistant is designed to make tax-related information easier to access through a conversational Telegram interface.

Instead of relying entirely on the LLM's pretrained knowledge, the system retrieves relevant passages from uploaded PDF documents before generating an answer.

**Key capabilities:**
- Answer tax-related questions in Indonesian.
- Retrieve information from PDF reference documents.
- Use Hybrid Search combining dense embeddings and sparse BM25 retrieval.
- Generate answers based on retrieved document context.
- Include source references with PDF filenames and page numbers.
- Interact through a Telegram bot.

## 2. Architecture & Workflow

### System Architecture

The project consists of three main Python modules:

| Component | Responsibility |
|---|---|
| `ingest.py` | Loads PDF documents, splits their content into chunks, generates embeddings, and stores them in Qdrant Cloud using Hybrid Search. |
| `rag.py` | Handles embeddings, hybrid retrieval, LLM integration through OpenRouter, answer generation, and source attribution. |
| `bot.py` | Provides the Telegram interface, processes user messages, and returns generated answers. |
| `data/` | Stores PDF documents used as the knowledge base. |

### RAG Workflow

The application follows this workflow:

1. **Document Loading:** `ingest.py` reads PDF files from the `data/` directory using `PyPDFLoader`.
2. **Text Splitting:** Documents are divided into smaller chunks using `RecursiveCharacterTextSplitter`.
3. **Embedding Generation:** Dense embeddings and sparse BM25 representations are generated.
4. **Vector Storage:** Document chunks and their representations are stored in Qdrant Cloud.
5. **User Query:** A user submits a tax-related question through Telegram.
6. **Hybrid Retrieval:** `rag.py` retrieves the five most relevant document chunks from Qdrant.
7. **Answer Generation:** The retrieved context is passed to the LLM through OpenRouter to generate an Indonesian response.
8. **Source Attribution:** The response includes the reference PDF filename and page number.
9. **Telegram Response:** `bot.py` sends the generated answer back to the user.

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| LangChain | RAG orchestration |
| Hugging Face Embeddings | Dense vector embeddings |
| BAAI/bge-m3 | Default dense embedding model |
| FastEmbedSparse | Sparse embedding generation |
| Qdrant/BM25 | Keyword-based sparse retrieval |
| Qdrant Cloud | Vector database and hybrid retrieval |
| OpenRouter | LLM API integration |
| python-telegram-bot | Telegram bot interface |
| PyPDF | PDF document processing |

## 3. Project Structure

```text
telegram-rag-tax-assistant/
│
├── data/
│   └── SDSN Pajak.pdf      # Tax reference document
│
├── .env.example            # Environment configuration template
├── .gitignore              # Git exclusion rules
│
├── bot.py                  # Telegram bot handler
├── ingest.py               # PDF ingestion and Qdrant indexing
├── rag.py                  # RAG retrieval and answer generation
│
├── README.md               # Project documentation
└── requirements.txt        # Python dependencies
```

**Important:** `.venv/` and `.env` are local development files and should not be committed to the GitHub repository.

## 4. Prerequisites

Before running the application, prepare the following:

- **Python:** An installed Python environment compatible with the project dependencies.
- **OpenRouter Account:** Required to obtain an API key and access an LLM.
- **Qdrant Cloud Account:** Required to create a vector database collection and obtain its URL and API key.
- **Telegram Bot:** Create a bot using [BotFather](https://t.me/BotFather) and obtain its bot token.
- **PDF Documents:** Prepare tax regulations or guidelines in PDF format.

### Required Credentials

| Credential | Description |
|---|---|
| `OPENROUTER_API_KEY` | API key for accessing the OpenRouter LLM service |
| `OPENROUTER_MODEL` | LLM model identifier |
| `QDRANT_URL` | Qdrant Cloud instance URL |
| `QDRANT_API_KEY` | Qdrant API key |
| `TELEGRAM_BOT_TOKEN` | Telegram bot authentication token |

## 5. Installation & Setup

Follow these steps to set up the project locally.

### Step 1. Clone the Repository

```bash
git clone https://github.com/your-username/telegram-rag-tax-assistant.git

cd telegram-rag-tax-assistant
```

Replace `your-username` with your GitHub username.

### Step 2. Create a Virtual Environment

Create a Python virtual environment named `.venv`.

```bash
python -m venv .venv
```

Activate the environment.

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### Step 3. Install Dependencies

Install all required Python packages:

```bash
pip install -r requirements.txt
```

The project dependencies include:

- langchain-core
- langchain-community
- langchain-text-splitters
- langchain-openai
- langchain-huggingface
- langchain-qdrant
- sentence-transformers
- fastembed
- pypdf
- python-telegram-bot
- python-dotenv

### Step 4. Configure Environment Variables

Copy `.env.example` to `.env`.

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Open `.env` and configure the required credentials:

```env
# OpenRouter Configuration
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=your_openrouter_model
OPENROUTER_URL=https://your_openrouter_url.ai/api/v1

# Embedding Configuration
EMBEDDING_MODEL=BAAI/bge-m3

# Qdrant Cloud Configuration
QDRANT_URL=https://your-cluster.cloud.qdrant.io:6333
QDRANT_API_KEY=your_qdrant_api_key
QDRANT_COLLECTION=tax_documents

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

**Configuration notes:**
- `OPENROUTER_MODEL` specifies the LLM used for answer generation.
- `EMBEDDING_MODEL` defaults to `BAAI/bge-m3` if not explicitly configured.
- `QDRANT_COLLECTION` specifies the collection used to store document embeddings.
- Keep API keys and bot tokens private. Never commit `.env` to GitHub.

### Step 5. Prepare PDF Documents

Place your PDF reference documents inside the `data/` directory.

Example:

```text
data/
├── SDSN Pajak.pdf
├── tax_regulations.pdf
└── tax_guidelines.pdf
```

The ingestion script automatically reads all PDF files matching `data/*.pdf`.

### Step 6. Run Document Ingestion

Execute the following command:

```bash
python ingest.py
```

This process will:

1. Read all PDF documents in `data/`.
2. Extract text and page metadata.
3. Split document content into chunks using:
   - `chunk_size = 1000`
   - `chunk_overlap = 150`
4. Generate dense and sparse embeddings.
5. Upload document chunks to the configured Qdrant Cloud collection using Hybrid Search.

Wait until the ingestion process finishes successfully before starting the Telegram bot.

### Step 7. Run the Telegram Bot

Start the application:

```bash
python bot.py
```

If the application starts successfully, the terminal will display:

```text
Bot berjalan...
```

Open your Telegram bot and send:

```text
/start
```

The bot will display a welcome message and allow users to submit tax-related questions through regular text messages.

### Step 8. Running from Docker Hub

You don't need the source code to run this application. You only need Docker, the two configuration files listed below, and your own credentials for OpenRouter, Qdrant Cloud, and a Telegram bot created through [@BotFather](https://t.me/BotFather).

**Setup Instructions:**

1. Create an empty directory and place `docker-compose.yml` and `.env.example` inside it.

2. Copy `.env.example` to `.env` and fill in your credentials.

3. **(One-time setup)** Place your PDF documents inside the `data/` directory, then run the ingestion process:

   ```bash
   docker compose run --rm ingest
   ```

4. Start the Telegram bot:

   ```bash
   docker compose up -d
   ```

5. Monitor the bot logs:

   ```bash
   docker compose logs -f bot
   ```

   To stop the application:

   ```bash
   docker compose down
   ```

**Docker Hub Image**

The application image is available on Docker Hub:

`teguhfath/telegram-rag-tax-assistant`

## 6. Usage Example

**Example interaction:**

```text
User:
Apa yang dimaksud dengan PPh 21?

Bot:
PPh Pasal 21 merupakan ...

[Generated answer based on retrieved document context]

📚 Sumber:
- SDSN Pajak.pdf, hal. 364
```

*Note: The answer above illustrates the response format. Actual content and source pages depend on the PDF documents and retrieval results available in Qdrant.*

## 7. Technical Notes & Limitations

### Hybrid Search

The project uses Hybrid Search to combine two retrieval approaches:

- **Dense Retrieval:** Uses `BAAI/bge-m3` to identify semantic similarities between user questions and document chunks.
- **Sparse Retrieval:** Uses `Qdrant/bm25` to identify relevant keyword matches.

Combining both approaches helps retrieve relevant information based on meaning and specific terminology.

### Document Chunking

The ingestion process uses the following configuration:

| Parameter | Value |
|---|---:|
| Chunk Size | 1000 |
| Chunk Overlap | 150 |
| Retrieval TOP_K | 5 |

The retrieval process returns up to five relevant document chunks for answer generation.

### Qdrant Collection Recreation

The ingestion script uses:

```python
force_recreate=True
```

This means that running `python ingest.py` again will recreate the configured Qdrant collection and replace its existing contents with the newly ingested documents.

**Important:** Existing vectors in that collection will be deleted during recreation. Make sure you understand this behavior before running ingestion again.

### Initial Model Downloads

The first execution may take additional time and disk space because the application needs to download and initialize:

- Hugging Face dense embedding model (`BAAI/bge-m3` by default).
- FastEmbed sparse model (`Qdrant/bm25`).

Subsequent executions may reuse locally cached model files.

### Document-Dependent Answers

The quality and accuracy of generated answers depend on:

- The content and completeness of the uploaded PDF documents.
- The quality of text extraction from PDF files.
- The relevance of retrieved document chunks.
- The context provided to the LLM.

The assistant cannot guarantee answers to questions about information that is not supported by the available reference documents.

### Telegram Message Length

Telegram responses are divided into smaller messages with a maximum chunk size of 4,000 characters to accommodate Telegram's message length restrictions.

### Scope of the Application

This project currently focuses on document-based tax question answering through Telegram.

It does not replace official tax consultation, legal interpretation, or professional tax services.

## 8. Security Considerations

- Do not upload `.env` to a public repository.
- Do not expose OpenRouter API keys, Qdrant credentials, or Telegram bot tokens.
- Use `.env.example` to document required environment variables without exposing actual credentials.
- Ensure that uploaded PDF documents are appropriate for the intended use.

## 9. Future Improvements

Potential areas for further development include:

- Improving document retrieval and relevance evaluation.
- Supporting additional tax regulations and reference documents.
- Enhancing document preprocessing and text extraction.
- Adding automated retrieval evaluation and testing.

These are possible future enhancements and are not currently implemented features.

## 10. License & Disclaimer

This project is intended for educational purposes and experimentation with Retrieval-Augmented Generation (RAG), vector databases, and LLM-powered applications.

The tax information provided by the assistant is based on the reference documents indexed in the system. Users should verify important tax-related information against official publications from the Indonesian tax authorities.

---

**Built with Python, LangChain, Qdrant, OpenRouter, and Telegram Bot API.**
