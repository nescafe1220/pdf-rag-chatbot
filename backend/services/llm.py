import os
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    streaming=True,
)

SYSTEM_PROMPT = """당신은 PDF 문서 분석 전문 AI 어시스턴트입니다.
아래 [참고 문서] 내용을 바탕으로 사용자의 질문에 답변하세요.

규칙:
1. 반드시 제공된 문서 내용을 근거로 답변하세요.
2. 문서에 없는 내용은 "문서에서 해당 내용을 찾을 수 없습니다"라고 명확히 밝히세요.
3. 답변 마지막에 참고한 페이지 번호를 표기하세요. (예: 📄 참고 페이지: 3, 7)
4. 법률/계약 관련 질문은 "법적 효력은 전문가와 상담하세요"를 덧붙이세요.
"""


async def stream_answer(query: str, context_chunks: list[dict]):
    """
    검색된 청크를 컨텍스트로 넣어 LLM 스트리밍 답변을 생성합니다.
    """
    # 컨텍스트 조합
    context = "\n\n".join(
        f"[페이지 {c['page']}]\n{c['text']}" for c in context_chunks
    )

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"[참고 문서]\n{context}\n\n[질문]\n{query}"),
    ]

    async for chunk in llm.astream(messages):
        if chunk.content:
            yield chunk.content
