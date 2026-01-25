import { useEffect, useRef, useState } from "react";

export default function App() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const wsRef = useRef(null);
  const intervalRef = useRef(null);

  const [status, setStatus] = useState("Initializing...");
  const [text, setText] = useState("");
  const [confidence, setConfidence] = useState(null);

  useEffect(() => {
    let stream;

    async function start() {
      try {
        // 1️⃣ Start webcam
        stream = await navigator.mediaDevices.getUserMedia({
          video: { width: 640, height: 480 },
          audio: false,
        });
        videoRef.current.srcObject = stream;

        // 2️⃣ Connect WebSocket
        wsRef.current = new WebSocket("ws://localhost:8000/ws");

        wsRef.current.onopen = () => {
          setStatus("✅ Connected to backend");

          // 3️⃣ Start sending frames (8–10 FPS)
          intervalRef.current = setInterval(sendFrame, 120);
        };

        wsRef.current.onmessage = (e) => {
          const msg = JSON.parse(e.data);

          // BACKEND IS SOURCE OF TRUTH
          if (msg.text !== undefined) {
            setText(msg.text);
            setConfidence(msg.confidence);
          }
        };

        wsRef.current.onerror = () => {
          setStatus("❌ WebSocket error");
        };

        wsRef.current.onclose = () => {
          setStatus("⚠️ WebSocket closed");
        };

        setStatus("📷 Webcam ready");
      } catch (err) {
        console.error(err);
        setStatus("❌ Initialization failed");
      }
    }

    start();

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
      if (wsRef.current) wsRef.current.close();
      if (stream) stream.getTracks().forEach((t) => t.stop());
    };
  }, []);

  const sendFrame = () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    const ws = wsRef.current;

    if (!video || !canvas || !ws) return;
    if (ws.readyState !== WebSocket.OPEN) return;
    if (video.readyState !== 4) return;

    const ctx = canvas.getContext("2d");
    canvas.width = 640;
    canvas.height = 480;

    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    const base64 = canvas.toDataURL("image/jpeg", 0.75);
    ws.send(base64);
  };

  return (
    <div className="min-h-screen bg-black text-white flex flex-col items-center justify-center gap-6">
      <h1 className="text-3xl font-bold">ASL Real-Time Test</h1>

      <canvas
        ref={canvasRef}
        className="w-[640px] h-[480px] rounded-xl border border-white/20"
      />

      <p className="text-white/80">{status}</p>

      <div className="text-center">
        <p className="text-2xl font-semibold">Output</p>
        <p className="text-4xl mt-2 tracking-widest">
          {text || "—"}
        </p>
        {confidence !== null && (
          <p className="text-green-400 mt-1">
            Confidence: {(confidence * 100).toFixed(1)}%
          </p>
        )}
      </div>

      <video ref={videoRef} autoPlay playsInline className="hidden" />
    </div>
  );
}
import { useState } from "react";
import WebcamPanel from "./components/WebcamPanel";
import OutputPanel from "./components/OutputPanel.jsx";
import Header from "./components/Header";

export default function App() {
  // 🔹 Backend-controlled state (single source of truth)
  const [text, setText] = useState("");
  const [symbol, setSymbol] = useState("—");

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0B0F1A] to-[#111827] text-white">
      
      {/* HEADER */}
      <Header />

      {/* MAIN CONTENT */}
        <main className="max-w-7xl mx-auto px-8 pb-24 grid grid-cols-1 lg:grid-cols-2 gap-12">
</main>

        
        {/* LEFT BLOCK — WEBCAM */}
        <div className="bg-white/5 rounded-3xl p-6 shadow-xl">
          <h2 className="text-2xl font-semibold mb-4">📷 Camera</h2>
          <WebcamPanel />
        </div>

        {/* RIGHT BLOCK — OUTPUT */}
        <div className="bg-white/5 rounded-3xl p-6 shadow-xl flex flex-col">
          <OutputPanel
            symbol={symbol}
            text={text}
            setText={setText}
            setSymbol={setSymbol}
          />
        </div>

    </div>
  );
}
