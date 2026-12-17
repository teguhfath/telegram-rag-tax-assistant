FROM python:3.13-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    HF_HOME=/models/hf \
    FASTEMBED_CACHE_PATH=/models/fastembed

# PyTorch versi CPU saja (jauh lebih kecil daripada versi CUDA)
RUN pip install --no-cache-dir torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Unduh model saat build agar container langsung siap jalan tanpa unduhan besar saat start
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-m3')" \
 && python -c "from fastembed import SparseTextEmbedding; SparseTextEmbedding('Qdrant/bm25')"

COPY rag.py ingest.py bot.py ./

# Default: jalankan bot Telegram. Ingest dijalankan dengan menimpa perintah ini.
CMD ["python", "bot.py"]
