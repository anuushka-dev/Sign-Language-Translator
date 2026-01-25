import {
  Volume2,
  Space,
  Delete,
  Trash2,
  Hand
} from "lucide-react";

export default function OutputPanel({ symbol, text }) {

  // 🔊 Speak FINAL backend text (intentional action)
  const speakText = async () => {
    if (!text.trim()) return;

    await fetch("http://localhost:8000/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text,
        lang: "en",
      }),
    });
  };

  return (
    <>
      {/* ================= PREDICTION ================= */}
      <p className="flex items-center gap-3 text-xl mb-6">
        <Hand className="w-6 h-6 text-white/70" />
        <span>Prediction:</span>
        <span className="text-5xl font-bold">{symbol}</span>
      </p>

      {/* ================= TEXT OUTPUT ================= */}
      <label className="block mb-2 text-white/70">
        Recognized Text
      </label>

      <textarea
        value={text}
        readOnly
        placeholder="Your translated text will appear here..."
        className="w-full h-40 rounded-xl bg-white/10 p-4 text-lg resize-none mb-6 focus:outline-none"
      />

      {/* ================= CONTROLS ================= */}
      <div className="flex flex-wrap gap-3">
        <button
          onClick={speakText}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-[#2c1f3d] hover:bg-white/20 transition"
        >
          <Volume2 className="w-5 h-5" />
          Speak
        </button>

        {/* UI-only indicators */}
        <div className="flex items-center gap-2 px-4 py-2 rounded-xl bg-[#2c1f3d] text-white/40">
          <Space className="w-5 h-5" />
          Space
        </div>

        <div className="flex items-center gap-2 px-4 py-2 rounded-xl bg-[#2c1f3d] text-white/40">
          <Delete className="w-5 h-5" />
          Delete
        </div>

        <div className="flex items-center gap-2 px-4 py-2 rounded-xl bg-[#2c1f3d] text-white/40">
          <Trash2 className="w-5 h-5" />
          Clear
        </div>
      </div>
    </>
  );
}

