# 🎥 Introducing ConversaTube – An AI-Powered YouTube Companion

## Quickstart (Local Dev)
### Backend
```bash
cd backend
python -m venv .venv && source .venv/Scripts/activate || source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:3000

If you see `'vite' is not recognized`, it means devDependencies were not installed. Run `npm install` inside **frontend** to install local Vite.

## Docker
```bash
cd docker
docker-compose up --build
```
# 🎥 Introducing ConversaTube – An AI-Powered YouTube Companion

## Whisper fallback (when no YouTube captions)
- Installs: `yt-dlp`, `openai-whisper` (requires **FFmpeg** on PATH).
- Usage: send `{ "url": "...", "whisper_fallback": true }` to `/api/process_video`.
- Optional: `"whisper_model": "small|medium|large"`, `"language": "en"`.