import { useEffect, useState } from "react";

export default function WebcamPanel() {
  const [frame, setFrame] = useState(null);
  const [prediction, setPrediction] = useState("-");
  const [mode, setMode] = useState("raw"); // UI-only (no logic impact)

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws");

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setFrame(data.frame);
      setPrediction(data.prediction);
    };

    ws.onerror = () => console.error("WebSocket error");
    ws.onclose = () => console.log("WebSocket closed");

    return () => ws.close();
  }, []);

  return (
    <div className="flex flex-col gap-4">
      {/* VIDEO PANEL (same size & layout) */}
      <div className="relative max-w-7xl h-[430px] bg-black rounded-xl overflow-hidden flex items-center justify-center">
        {frame ? (
          <img
            src={`data:image/jpeg;base64,${frame}`}
            alt="ASL Stream"
            className="absolute inset-0 w-full h-full object-cover z-10"
          />
        ) : (
          <div className="text-white text-xl">
            Waiting for camera…
          </div>
        )}
      </div>

      {/* CONTROLS (UI preserved, logic removed) */}
      <div className="flex gap-3">
        <button
          onClick={() => setMode("raw")}
          className={`px-4 py-2 rounded-lg ${
            mode === "raw"
              ? "bg-black/30"
              : "bg-white/10 hover:bg-white/20"
          }`}
        >
          ✋ Hand Only
        </button>

        <button
          onClick={() => setMode("keypoints")}
          className={`px-4 py-2 rounded-lg ${
            mode === "keypoints"
              ? "bg-blue-600"
              : "bg-white/10 hover:bg-white/20"
          }`}
        >
          🖐️ Hand + Keypoints
        </button>
      </div>

      {/* PREDICTION (optional, non-invasive) */}
      <div className="text-2xl font-bold">
        Prediction: <span className="text-green-400">{prediction}</span>
      </div>
    </div>
  );
}

/*
import { useEffect, useRef, useState } from "react";
import * as mpHands from "@mediapipe/hands";
import * as mpDrawing from "@mediapipe/drawing_utils";

export default function WebcamPanel({ ws }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const handsRef = useRef(null);

  const [mode, setMode] = useState("raw"); // raw | keypoints
  const [ready, setReady] = useState(false);

  /* ============================
     START WEBCAM (SAFE)
  ============================ */
  /*useEffect(() => {
    let stream;

    const startCamera = async () => {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 },
        audio: false,
      });

      const video = videoRef.current;
      video.srcObject = stream;
      video.muted = true;
      video.playsInline = true;

      video.onloadedmetadata = () => {
        video.play();
        setReady(true);
      };
    };

    startCamera();

    return () => {
      stream?.getTracks().forEach(t => t.stop());
    };
  }, []);

  /* ============================
     MEDIAPIPE HANDS
  ============================ */
 /* useEffect(() => {
    if (!ready || mode !== "keypoints") return;

    const hands = new mpHands.Hands({
      locateFile: file =>
        `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`,
    });

    hands.setOptions({
      maxNumHands: 1,
      modelComplexity: 1,
      minDetectionConfidence: 0.5,
      minTrackingConfidence: 0.5,
    });

    hands.onResults(results => {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      if (!video || !canvas) return;

      const ctx = canvas.getContext("2d");

      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;

      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

      if (results.multiHandLandmarks) {
        for (const lm of results.multiHandLandmarks) {
          mpDrawing.drawConnectors(
            ctx,
            lm,
            mpHands.HAND_CONNECTIONS,
            { color: "#00FFAA", lineWidth: 2 }
          );
          mpDrawing.drawLandmarks(ctx, lm, {
            color: "#FFFFFF",
            lineWidth: 1,
          });
        }
      }
    });

    handsRef.current = hands;

    const interval = setInterval(() => {
      if (videoRef.current?.videoWidth > 0) {
        hands.send({ image: videoRef.current });
      }
    }, 100); // ~10 FPS

    return () => {
      clearInterval(interval);
      hands.close();
      handsRef.current = null;
    };
  }, [mode, ready]);

  /* ============================
     SEND FRAMES TO BACKEND
  ============================ */
  /*useEffect(() => {
    if (!ws || !ready) return;

    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d");

    const sendFrame = () => {
      if (
        ws.readyState !== WebSocket.OPEN ||
        videoRef.current.videoWidth === 0
      )
        return;

      canvas.width = videoRef.current.videoWidth;
      canvas.height = videoRef.current.videoHeight;

      ctx.drawImage(videoRef.current, 0, 0);
      ws.send(canvas.toDataURL("image/jpeg", 0.7));
    };

    const interval = setInterval(sendFrame, 100); // ~10 FPS
    return () => clearInterval(interval);
  }, [ws, ready]);

  /* ============================
     UI
  ============================ */
  /*return (
    <div className="flex flex-col gap-4">
      <div className="relative max-w-7xl h-[430px] bg-black rounded-xl overflow-hidden">
        <video
          ref={videoRef}
          className="absolute inset-0 w-full h-full object-cover z-10"
        />

        {mode === "keypoints" && (
          <canvas
            ref={canvasRef}
            className="absolute inset-0 z-20 pointer-events-none"
          />
              )} 

        <div className="flex gap-3">
        <button
          onClick={() => setMode("raw")}
          className={`px-4 py-2 rounded-lg ${
            mode === "raw"
              ? "bg-black/30 "
              : "bg-white/10 hover:bg-white/20"
          }`}
        >
          ✋ Hand Only
        </button>

        <button
          onClick={() => setMode("keypoints")}
          className={`px-4 py-2 rounded-lg ${
            mode === "keypoints"
              ? "bg-blue-600"
              : "bg-white/10 hover:bg-white/20"
          }`}
        >
          🖐️ Hand + Keypoints
        </button>
      </div>
  
      </div>
    </div>
  );
}
*/