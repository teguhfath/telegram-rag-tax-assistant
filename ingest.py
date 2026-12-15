import glob
import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag import embeddings, sparse_embeddings

paths = glob.glob("data/*.pdf")
if not paths:
    raise SystemExit("Tidak ada PDF di folder data/. Letakkan file PDF dulu.")

docs = []
for path in paths:
    pages = PyPDFLoader(path).load()
    print(f"Membaca {path}: {len(pages)} halaman")
    docs += pages

chunks = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150).split_documents(docs)
print(f"Total {len(chunks)} chunk. Membuat embeddings dan mengunggah ke Qdrant...")

QdrantVectorStore.from_documents(
    chunks,
    embeddings,
    sparse_embedding=sparse_embeddings,
    retrieval_mode=RetrievalMode.HYBRID,
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY"),
    collection_name=os.getenv("QDRANT_COLLECTION"),
    force_recreate=True,  # hapus data lama agar tidak duplikat saat ingest ulang
)
print(f"Selesai: {len(chunks)} chunk dari {len(docs)} halaman masuk ke Qdrant.")
