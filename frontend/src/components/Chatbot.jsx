import { useState } from "react";
import api from "../lib/api.js";

export default function Chatbot({ view }) {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);

  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");

  const processVideo = async () => {
    setLoading(true);
    try {
      const res = await api.post("/process_video", { url,
  "whisper_fallback": true,
  "whisper_model": "base",
  "language": "en" });
      setData(res.data);
    } catch (e) {
      alert(e?.response?.data?.detail || e.message);
    } finally {
      setLoading(false);
    }
  };

  const ask = async () => {
    const res = await api.post("/ask", { question });
    setAnswer(res.data.answer);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <input className="border p-2 rounded w-2/3" placeholder="Paste YouTube URL"
               value={url} onChange={e=>setUrl(e.target.value)} />
        <button className="bg-green-600 text-white px-4 py-2 rounded" onClick={processVideo}>
          {loading ? "Processing..." : "Ingest"}
        </button>
      </div>

      <div className="flex items-center gap-2">
        <input className="border p-2 rounded flex-1" placeholder="Ask a question about the video"
               value={question} onChange={e=>setQuestion(e.target.value)} />
        <button className="bg-blue-600 text-white px-4 py-2 rounded" onClick={ask}>Ask</button>
      </div>

      {answer && <div className="p-4 bg-white/60 dark:bg-gray-800/60 rounded-xl border">
        <h3 className="font-semibold mb-1">Answer</h3>
        <p>{answer}</p>
      </div>}

      {data && (
        <div className="grid md:grid-cols-2 gap-4">
          <div className="p-4 bg-white/60 dark:bg-gray-800/60 rounded-xl border">
            <h3 className="font-semibold mb-2">Summary</h3>
            <p className="whitespace-pre-wrap">{data.summary}</p>
          </div>
          <div className="p-4 bg-white/60 dark:bg-gray-800/60 rounded-xl border">
            <h3 className="font-semibold mb-2">Keywords</h3>
            <ul className="grid grid-cols-2 gap-1 text-sm">
              {(data.keywords||[]).map(k => <li key={k.word} className="px-2 py-1 rounded bg-gray-200 dark:bg-gray-700">{k.word} ({k.count})</li>)}
            </ul>
          </div>
          <div className="p-4 bg-white/60 dark:bg-gray-800/60 rounded-xl border md:col-span-2">
            <h3 className="font-semibold mb-2">Sentiment Timeline</h3>
            <pre className="text-xs overflow-auto max-h-52">{JSON.stringify(data.sentiment, null, 2)}</pre>
          </div>
        </div>
      )}
    </div>
  );
}
