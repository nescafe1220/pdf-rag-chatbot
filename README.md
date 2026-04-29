# 📄 PDF RAG Chatbot

PDF 문서를 업로드하면 AI가 내용을 분석하고 질문에 답변해주는 RAG 기반 챗봇입니다.

## 🏗️ 아키텍처

```
사용자 → Nginx → FastAPI → Qdrant (Vector DB)
                         → OpenAI GPT-4o (LLM)
                         → Langfuse (모니터링)
```

## 🛠️ 기술 스택

| 역할 | 기술 |
|---|---|
| 백엔드 | FastAPI + SSE 스트리밍 |
| PDF 파싱 | PyMuPDF |
| 임베딩 | OpenAI text-embedding-3-small |
| Vector DB | Qdrant |
| LLM | GPT-4o |
| 모니터링 | Langfuse |
| 인프라 | Docker Compose + GitHub Actions + AWS EC2 |

## 🚀 로컬 실행

```bash
# 1. 환경변수 설정
cp .env.example .env
# .env 파일에 OPENAI_API_KEY 입력

# 2. 전체 서비스 실행 (서버 1대, 컨테이너 4개)
docker compose up -d

# 3. 브라우저에서 접속
open http://localhost
```

## 📡 API

| 엔드포인트 | 설명 |
|---|---|
| `POST /upload/` | PDF 업로드 + 임베딩 |
| `POST /chat/` | 질의응답 (SSE 스트리밍) |
| `GET /chat/sources` | 답변 근거 청크 조회 |
| `GET /health` | 헬스체크 |

## 📊 서비스 포트

| 서비스 | 포트 |
|---|---|
| 프론트엔드 | http://localhost |
| FastAPI 문서 | http://localhost:8000/docs |
| Langfuse 대시보드 | http://localhost:3000 |
| Qdrant 대시보드 | http://localhost:6333/dashboard |
