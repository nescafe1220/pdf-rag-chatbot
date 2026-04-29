import fitz  # PyMuPDF
from pathlib import Path


def extract_text_from_pdf(file_path: str) -> list[dict]:
    """
    PDF에서 페이지별 텍스트를 추출합니다.
    반환: [{"page": 1, "text": "..."}, ...]
    """
    doc = fitz.open(file_path)
    pages = []

    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:  # 빈 페이지 제외
            pages.append({
                "page": page_num,
                "text": text,
            })

    doc.close()
    return pages


def chunk_text(pages: list[dict], chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    """
    페이지 텍스트를 chunk_size 단위로 분할합니다.
    overlap으로 문맥 연속성을 유지합니다.
    """
    chunks = []
    chunk_id = 0

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]

            chunks.append({
                "chunk_id": chunk_id,
                "page": page["page"],
                "text": chunk_text,
            })

            chunk_id += 1
            start += chunk_size - overlap  # overlap만큼 뒤로 이동

    return chunks
