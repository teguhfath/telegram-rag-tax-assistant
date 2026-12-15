import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain_qdrant import FastEmbedSparse, QdrantVectorStore, RetrievalMode

load_dotenv()

TOP_K = 5

# Dense embeddings (makna) - BAAI/bge-m3, dimensi 1024
embeddings = HuggingFaceEmbeddings(
    model_name=os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3"),
    encode_kwargs={"normalize_embeddings": True},
)

# Sparse embeddings (kata kunci / BM25) untuk hybrid search
sparse_embeddings = FastEmbedSparse(model_name="Qdrant/bm25")

llm = ChatOpenAI(
    model=os.getenv("OPENROUTER_MODEL"),
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    temperature=0,
)

prompt = ChatPromptTemplate.from_template(
    """Kamu adalah Asisten Pajak Indonesia yang membantu
        pengguna memahami peraturan dan panduan perpajakan.
    
        Tugas:
        Jawab pertanyaan pengguna berdasarkan dokumen
        referensi yang diberikan.
    
        Pedoman menjawab:
        1. Pahami maksud pertanyaan, bukan hanya mencocokkan
        kata-kata yang digunakan.
        2. Informasi yang tersebar di beberapa bagian konteks
        boleh digabungkan selama tidak bertentangan.
        3. Istilah yang berbeda tetapi memiliki makna sama
        boleh dianggap relevan.
        4. Jangan membuat tarif, angka, pasal, atau ketentuan
        yang tidak didukung dokumen.
        5. Jika sebagian informasi tersedia, jawab bagian
        yang tersedia dan jelaskan keterbatasannya.
        6. Hanya nyatakan informasi tidak ditemukan apabila
        seluruh konteks yang diberikan memang tidak
        mendukung jawaban.
        7. Gunakan bahasa Indonesia yang jelas.
    
        KONTEKS DOKUMEN:
        {context}
    
        PERTANYAAN:
        {question}
    
        JAWABAN:"""
)


@lru_cache(maxsize=1)
def get_store():
    return QdrantVectorStore.from_existing_collection(
        embedding=embeddings,
        sparse_embedding=sparse_embeddings,
        retrieval_mode=RetrievalMode.HYBRID,
        url=os.getenv("QDRANT_URL"),
        api_key=os.getenv("QDRANT_API_KEY"),
        collection_name=os.getenv("QDRANT_COLLECTION"),
    )


def ask(question: str) -> str:
    docs = get_store().similarity_search(question, k=TOP_K)
    context = "\n\n".join(d.page_content for d in docs)
    answer = (prompt | llm).invoke({"context": context, "question": question}).content

    # PyPDFLoader menyimpan nomor halaman mulai dari 0, jadi ditambah 1
    pages = sorted(
        {(os.path.basename(d.metadata["source"]), d.metadata["page"] + 1) for d in docs}
    )
    sumber = "\n".join(f"- {f}, hal. {p}" for f, p in pages)
    return f"{answer}\n\n📚 Sumber:\n{sumber}"
