import { useState } from "react";
import WebcamFeed from "../components/WebcamFeed";
import PredictionPanel from "../components/PredictionPanel";
import HistoryPanel from "../components/HistoryPanel";

export default function Home() {
  const [prediction, setPrediction] = useState("");
  const [confidence, setConfidence] = useState(null);
  const [sentence, setSentence] = useState("");
  const [history, setHistory] = useState([]);

  const speak = () => {
    if (!sentence) return;
    speechSynthesis.speak(new SpeechSynthesisUtterance(sentence));
  };

  const addChar = () => {
    if (!prediction) return;
    setSentence(prev => prev + prediction);
    setHistory(prev => [...prev, prediction]);
  };

  const addSpace = () => {
    setSentence(prev => prev + " ");
    setHistory(prev => [...prev, "SPACE"]);
  };

  return (
    <div className="h-[calc(100vh-72px)] grid grid-cols-2 gap-6 px-6 py-6">
      
      {/* LEFT HALF — WEBCAM */}
      <div className="flex items-center justify-center">
        <div className="w-full h-full max-h-[500px] rounded-xl overflow-hidden">
          <WebcamFeed status="Detecting sign…" />
        </div>
      </div>

      {/* RIGHT HALF — CONTROLS */}
      <div className="flex flex-col justify-between">

        {/* Prediction + Buttons */}
        <PredictionPanel
          prediction={prediction}
          confidence={confidence}
          onSpeak={speak}
          onAddChar={addChar}
          onAddSpace={addSpace}
        />

        {/* Sentence */}
        <div className="mt-4 text-lg">
          Sentence:
          <span className="font-semibold ml-2">
            {sentence || "—"}
          </span>
        </div>

        {/* History */}
        <HistoryPanel history={history} />

      </div>
    </div>
  );
}
