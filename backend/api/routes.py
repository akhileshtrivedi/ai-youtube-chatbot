from fastapi import APIRouter, HTTPException
from .schemas import VideoRequest, QuestionRequest
from services import youtube_ingest, embeddings, rag, sentiment, keywords

router = APIRouter()

@router.post("/process_video")
async def process_video(req: VideoRequest):
    try:
        transcript, segments = youtube_ingest.get_transcript_with_segments(
            req.url,
            whisper_fallback=req.whisper_fallback,
            whisper_model=req.whisper_model,
            language=req.language
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"{e}")
    chunks, meta = embeddings.embed_and_store(transcript, req.url)
    sent_trend = sentiment.analyze(transcript)
    keyword_list = keywords.extract(transcript)
    summary = rag.summarize(transcript)
    return {
        "summary": summary,
        "sentiment": sent_trend,
        "keywords": keyword_list,
        "chunks": len(chunks),
        "meta": {**meta, "segments_count": len(segments)}
    }

@router.post("/ask")
async def ask(req: QuestionRequest):
    answer, citations = rag.answer(req.question)
    return {"answer": answer, "citations": citations}
