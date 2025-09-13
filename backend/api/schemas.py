from pydantic import BaseModel
from typing import Optional

class VideoRequest(BaseModel):
    url: str
    whisper_fallback: bool = False
    whisper_model: str = "base"  # tiny, base, small, medium, large
    language: Optional[str] = "en"

class QuestionRequest(BaseModel):
    question: str