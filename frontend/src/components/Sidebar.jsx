export default function Sidebar({ setView }) {
  const items = ["summary","sentiment","keywords","transcript"];
  return (
    <div className="w-64 bg-white/70 dark:bg-gray-800/70 backdrop-blur p-4 space-y-3 border-r border-gray-200 dark:border-gray-700">
      <h2 className="text-lg font-semibold mb-2">ConversaTube-Dashboard</h2>
      {items.map((item) => (
        <button key={item}
          className="w-full py-2 rounded-xl bg-blue-600 text-white hover:bg-blue-700 transition"
          onClick={() => setView(item)}>
          {item.charAt(0).toUpperCase()+item.slice(1)}
        </button>
      ))}
    </div>
  );
}
