from typing import Tuple, List, Dict, Optional
import os, re, tempfile, subprocess
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
    CouldNotRetrieveTranscript,
)
from datetime import timedelta

try:
    import yt_dlp  # type: ignore
except Exception:
    yt_dlp = None

try:
    import whisper  # openai-whisper
except Exception:
    whisper = None

_YT_ID_PATTERNS = [
    r"(?:v=)([\w-]{11})",
    r"youtu\.be/([\w-]{11})",
    r"shorts/([\w-]{11})",
    r"^([\w-]{11})$",
]

def _extract_video_id(url: str) -> str:
    url = url.strip()
    for pat in _YT_ID_PATTERNS:
        m = re.search(pat, url)
        if m:
            return m.group(1)
    if "?" in url:
        url = url.split("?")[0]
    return url.rstrip("/").split("/")[-1]

def _fetch_best_transcript(video_id: str, prefer_langs=None) -> List[Dict]:
    prefer_langs = prefer_langs or ["en", "en-US", "en-GB", "hi"]
    transcripts = YouTubeTranscriptApi.list_transcripts(video_id)

    try:
        t = transcripts.find_manually_created_transcript(prefer_langs)
        return t.fetch()
    except Exception:
        pass

    try:
        t = transcripts.find_generated_transcript(prefer_langs)
        return t.fetch()
    except Exception:
        pass

    for tr in transcripts:
        try:
            t = tr
            if "en" not in (tr.language_code or ""):
                try:
                    t = tr.translate("en")
                except Exception:
                    t = tr
            return t.fetch()
        except Exception:
            continue

    raise RuntimeError("No usable transcript tracks found.")

def _check_ffmpeg_available() -> bool:
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        return True
    except Exception:
        return False

def _download_audio(url: str, out_dir: str) -> str:
    if yt_dlp is None:
        raise RuntimeError("yt-dlp is not installed. Please add 'yt-dlp' to requirements and reinstall.")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(out_dir, "%(id)s.%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192"
        }],
        "quiet": True,
        "noprogress": True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        video_id = info.get("id")
        mp3_path = os.path.join(out_dir, f"{video_id}.mp3")
        if not os.path.exists(mp3_path):
            # sometimes extension differs; find first mp3
            for f in os.listdir(out_dir):
                if f.endswith(".mp3"):
                    return os.path.join(out_dir, f)
        return mp3_path

def _whisper_transcribe(audio_path: str, model_name: str = "base", language: Optional[str] = "en") -> List[Dict]:
    if whisper is None:
        raise RuntimeError("openai-whisper is not installed. Please add 'openai-whisper' to requirements and reinstall.")
    if not _check_ffmpeg_available():
        raise RuntimeError("FFmpeg not found. Install FFmpeg and ensure it's on PATH.")
    model = whisper.load_model(model_name)
    result = model.transcribe(audio_path, language=language or None, verbose=False)
    segments = result.get("segments", []) or []
    # Convert to YouTubeTranscriptApi-like format
    out = []
    for s in segments:
        start = float(s.get("start", 0.0))
        end = float(s.get("end", start))
        out.append({
            "text": s.get("text", "").strip(),
            "start": start,
            "duration": max(0.0, end - start)
        })
    return out

def get_transcript(url: str) -> str:
    text, _ = get_transcript_with_segments(url)
    return text

def get_transcript_with_segments(url: str, whisper_fallback: bool = False, whisper_model: str = "base", language: Optional[str] = "en") -> Tuple[str, List[Dict]]:
    video_id = _extract_video_id(url)
    try:
        segments = _fetch_best_transcript(video_id)
    except Exception as e:
        if not whisper_fallback:
            # bubble up original friendly error
            if isinstance(e, TranscriptsDisabled):
                raise RuntimeError("Transcripts are disabled for this video.")
            if isinstance(e, NoTranscriptFound):
                raise RuntimeError("No transcript found (manual or auto-generated).")
            if isinstance(e, VideoUnavailable):
                raise RuntimeError("Video is unavailable or region-restricted.")
            if isinstance(e, CouldNotRetrieveTranscript):
                raise RuntimeError("Could not retrieve transcript. Try again later.")
            raise RuntimeError(f"Transcript retrieval failed: {str(e)}") from e
        # Whisper fallback route
        with tempfile.TemporaryDirectory() as tmp:
            audio_path = _download_audio(url, tmp)
            segments = _whisper_transcribe(audio_path, model_name=whisper_model, language=language)

    text = " ".join([s.get("text", "") for s in segments if s.get("text")])
    return text.strip(), segments
