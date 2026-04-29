from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from services.embedder import search_similar
from services.llm import stream_answer

router = APIRouter()


class ChatRequest(BaseModel):
    doc_id: str
    query: str


@router.post("/")
async def chat(req: ChatRequest):
    """
    질문을 받아 관련 청크를 검색하고,
    SSE 스트리밍으로 LLM 답변을 반환합니다.
    """
    # 1. Vector DB에서 관련 청크 검색
    chunks = search_similar(query=req.query, doc_id=req.doc_id, top_k=5)

    if not chunks:
        async def no_context():
            yield "문서에서 관련 내용을 찾지 못했습니다."
        return StreamingResponse(no_context(), media_type="text/plain")

    # 2. LLM 스트리밍 응답
    async def event_stream():
        async for token in stream_answer(req.query, chunks):
            yield token

    return StreamingResponse(event_stream(), media_type="text/plain")


@router.get("/sources")
async def get_sources(doc_id: str, query: str):
    """
    답변 근거가 된 청크(페이지, 텍스트 일부)를 반환합니다.
    """
    chunks = search_similar(query=query, doc_id=doc_id, top_k=5)
    return {"sources": chunks}
