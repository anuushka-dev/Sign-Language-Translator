# 🚀 Sign Language Translator — Real-Time Multimodal ASL Recognition  
### Deep Learning · FastAPI Backend · React Frontend · WebSocket Streaming · TTS Enabled

This project is a **real-time Sign Language Translator** that converts American Sign Language (ASL) gestures into text and speech.  
It uses a **multimodal deep learning model** (RGB + skeleton landmarks) with temporal smoothing and confusion-group resolution for highly stable predictions.

The system is built for **real-world usability**, **speed**, and **accuracy**, replicating the exact behavior of the Streamlit demo while transitioning to a production-grade FastAPI backend and React frontend.

---

## 🌟 Features

### ✔ Multimodal Deep Learning  
- RGB hand crop  
- MediaPipe skeleton image  
- Fused in a custom ASL multimodal model

### ✔ Real-Time Recognition  
- FastAPI handles camera + inference  
- WebSocket pushes stable predictions to React

### ✔ Temporal Stability Engine  
Prevents flickering predictions using:
- Sliding prediction window  
- Majority vote  
- Dominance threshold  
- Lock duration  
- Extra delay for ambiguous signs  

### ✔ Confusion Group Resolution  
Handles visually similar signs such as:  
- A/S/E/M/N/T  
- B/V/W/F/U  
- I/L/G  
- P/D  
- J/Z (motion signs)

### ✔ Text-to-Speech  
Backend TTS powered by `pyttsx3`, with optional Hindi translation.

### ✔ Fullstack Architecture  
- **Backend:** FastAPI, PyTorch, MediaPipe, OpenCV  
- **Frontend:** React + Vite  
- **Communication:** WebSocket + Base64 JPEG frames  

---

## 🏗 Architecture Overview

Camera (Backend OpenCV)
↓
MediaPipe Hands → Skeleton
↓
ASL Multimodal Model (RGB + Keypoints)
↓
Temporal Smoothing Logic
↓
WebSocket Streaming
↓
React UI (Live Video + Predictions)


Backend handles **all heavy-lifting** for maximum accuracy.  
Frontend only displays video stream & predictions.

---

## 📂 Project Structure

/backend
├── main.py
├── models/
│ └── multimodal.py
├── checkpoints/
│ └── stage3_FINAL.pth
├── utils/

/frontend
├── src/
│ ├── App.jsx
│ ├── components/
│ │ ├── WebcamPanel.jsx
│ │ └── OutputPanel.jsx
│ └── index.css
├── package.json
└── vite.config.js


---

## ⚙️ Backend Setup (FastAPI)

### 1. Create environment
```bash
cd backend
python -m venv venv
venv/Scripts/activate
2. Install dependencies
pip install -r requirements.txt
3. Run backend
uvicorn main:app --reload
Backend URL:

http://localhost:8000
ws://localhost:8000/ws
🎨 Frontend Setup (React + Vite)
1. Install dependencies
cd frontend
npm install
2. Run Dev Server
npm run dev
Frontend URL:

http://localhost:5173
🔊 Text-to-Speech API
POST /speak
Payload:
{
  "text": "HELLO WORLD",
  "lang": "en"
}
Hindi translation is supported using GoogleTranslator.

⚠️ Known Issues (Currently Being Fixed)
1. Backend accuracy not 100% identical to the Streamlit version
MediaPipe differences

Cropping differences

Skeleton drawing mismatch

Temporal logic needs final calibration

2. Left-hand flipping not yet perfectly canonicalised
Backend must always convert the input to a right-hand coordinate system.

3. Skeleton coloring (red nodes + white edges)
Not yet implemented exactly like your Streamlit dataset.

4. Video sending behavior still unstable on slower networks
Frame encoding being optimized.

🧪 Usage Tips
✔ Use your right hand for best results
✔ Keep background clean
✔ Hold signs steady for ~1 second
✔ Ensure good lighting

Hardest signs:

I, L, G

A, S, E

P, D

J, Z (motion)

🧭 Roadmap
 Perfect backend ↔ Streamlit behavior match

 Rebuild skeleton drawing to match dataset

 Expand to word-level / sentence-level recognition

 Mobile / edge deployment

 Add model retraining scripts

 Add FPS + latency display

🤝 Contributing
Contributions, bug reports, and suggestions are welcome.
Please include logs, screenshots, and reproduction steps.

📜 License
MIT License — free to use for personal and commercial projects.

💬 Closing Note
This system is one of the most advanced letter-level ASL recognition pipelines built with multimodal deep learning and temporal stability logic.
Once the backend is fully aligned with the Streamlit demo, it will achieve state-of-the-art performance for static ASL signs.
