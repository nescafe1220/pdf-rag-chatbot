import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_openai import OpenAIEmbeddings

QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
COLLECTION_NAME = "pdf_chunks"
VECTOR_SIZE = 1536  # text-embedding-3-small 기준

client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
embedder = OpenAIEmbeddings(model="text-embedding-3-small")


def ensure_collection():
    """컬렉션이 없으면 생성합니다."""
    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )


def embed_and_store(chunks: list[dict], doc_id: str):
    """
    청크 리스트를 임베딩 후 Qdrant에 저장합니다.
    """
    ensure_collection()

    texts = [c["text"] for c in chunks]
    vectors = embedder.embed_documents(texts)

    points = [
        PointStruct(
            id=abs(hash(f"{doc_id}-{c['chunk_id']}")) % (2**63),
            vector=vector,
            payload={
                "doc_id": doc_id,
                "page": c["page"],
                "text": c["text"],
            },
        )
        for c, vector in zip(chunks, vectors)
    ]

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    return len(points)


def search_similar(query: str, doc_id: str, top_k: int = 5) -> list[dict]:
    """
    쿼리와 유사한 청크를 검색합니다.
    doc_id로 필터링해서 해당 문서만 검색합니다.
    """
    from qdrant_client.models import Filter, FieldCondition, MatchValue

    query_vector = embedder.embed_query(query)

    results = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        query_filter=Filter(
            must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))]
        ),
        limit=top_k,
        with_payload=True,
    )

    return [
        {
            "text": r.payload["text"],
            "page": r.payload["page"],
            "score": round(r.score, 4),
        }
        for r in results
    ]
