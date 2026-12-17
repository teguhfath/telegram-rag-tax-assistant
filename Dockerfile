FROM python:3.13-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    HF_HOME=/models/hf \
    FASTEMBED_CACHE_PATH=/models/fastembed

# PyTorch versi CPU saja (jauh lebih kecil daripada versi CUDA)
RUN pip install --no-cache-dir torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Unduh hanya file bge-m3 yang dibutuhkan (satu file bobot saja, tanpa duplikat safetensors)
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('BAAI/bge-m3', allow_patterns=['1_Pooling/*','config.json','config_sentence_transformers.json','modules.json','pytorch_model.bin','sentence_bert_config.json','sentencepiece.bpe.model','special_tokens_map.json','tokenizer.json','tokenizer_config.json'])" \
 && python -c "from fastembed import SparseTextEmbedding; SparseTextEmbedding('Qdrant/bm25')"

# Setelah model tersimpan, jalankan offline agar tidak mengunduh file tambahan saat build/start
ENV HF_HUB_OFFLINE=1

# Verifikasi: kedua model harus bisa dimuat dari cache tanpa internet (build gagal jika tidak bisa)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-m3')" \
 && python -c "from fastembed import SparseTextEmbedding; SparseTextEmbedding('Qdrant/bm25')"

COPY rag.py ingest.py bot.py ./

# Default: jalankan bot Telegram. Ingest dijalankan dengan menimpa perintah ini.
CMD ["python", "bot.py"]
