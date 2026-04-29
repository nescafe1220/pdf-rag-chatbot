import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from services.pdf_parser import extract_text_from_pdf, chunk_text
from services.embedder import embed_and_store

router = APIRouter()
UPLOAD_DIR = "/app/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/")
async def upload_pdf(file: UploadFile = File(...)):
    """
    PDF를 업로드하고 임베딩까지 처리합니다.
    완료되면 doc_id를 반환합니다. (이후 채팅에 사용)
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="PDF 파일만 업로드 가능합니다.")

    doc_id = str(uuid.uuid4())
    save_path = os.path.join(UPLOAD_DIR, f"{doc_id}.pdf")

    # 파일 저장
    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # PDF 파싱 → 청킹 → 임베딩 저장
    pages = extract_text_from_pdf(save_path)
    if not pages:
        raise HTTPException(status_code=422, detail="PDF에서 텍스트를 추출할 수 없습니다.")

    chunks = chunk_text(pages)
    stored_count = embed_and_store(chunks, doc_id)

    return {
        "doc_id": doc_id,
        "filename": file.filename,
        "pages": len(pages),
        "chunks": stored_count,
        "message": "업로드 및 임베딩 완료! 이제 질문하세요.",
    }
