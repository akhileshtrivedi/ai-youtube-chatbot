import { useState } from "react";
import Chatbot from "./components/Chatbot.jsx";
import Sidebar from "./components/Sidebar.jsx";

export default function App() {
  const [view, setView] = useState("summary");
  return (
    <div className="flex h-screen bg-gray-100 dark:bg-gray-900 text-gray-900 dark:text-gray-100">
      <Sidebar setView={setView} />
      <div className="flex-1 p-6 overflow-y-auto">
        <Chatbot view={view} />
      </div>
    </div>
  );
}
