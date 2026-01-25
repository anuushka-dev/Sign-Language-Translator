import sys, os, time, base64, io, asyncio
import cv2
import numpy as np
from PIL import Image
from collections import deque, Counter

import torch
import torch.nn.functional as F
from torchvision import transforms

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

import mediapipe as mp
import pyttsx3


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from models.multimodal import ASLMultimodalModel


MODEL_PATH = r"C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\checkpoints\stage3_FINAL.pth"

IMG_SIZE = 128
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

WINDOW_TIME = 1.0
MIN_FRAMES = 5
DOMINANCE = 0.6
LOCK_DURATION = 1.2

CONFUSION_GROUPS = {
    "A": ["A","S","E","M","N","T"],
    "M": ["A","S","E","M","N","T"],
    "N": ["A","S","E","M","N","T"],
    "T": ["A","S","E","M","N","T"],
    "S": ["A","S","E","M","N","T"],
    "E": ["A","S","E","M","N","T"],
    "I": ["I","J"],
    "J": ["I","J"],
    "B": ["B","W","V","F","U"],
    "F": ["B","W","V","F","U"],
    "W": ["B","W","V","F","U"],
    "V": ["B","W","V","F"],
    "U": ["B","W","V","F","U"],
    "X": ["X","D"],
    "K": ["R","V","K"],
    "I": ["I","L","G","Z"],
    "L": ["I","L","G","Z"],
    "G": ["H","Q","Z"],
    "Z": ["H","P","Q","Z"],
    "P": ["P","D","Z"],
    "D": ["P","D","X"]
}

AMBIGUOUS_SIGNS = ["I","L","G","Z","P","D"]

CLASS_NAMES = [
    "A","B","C","D","E","F","G","H","I","J",
    "K","L","M","N","O","P","Q","R","S","T",
    "U","V","W","X","Y","Z","DEL","SPACE"
]


app = FastAPI(title="Sign Language Translator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


model = ASLMultimodalModel(num_classes=len(CLASS_NAMES)).to(DEVICE)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()


mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7
)


rgb_tf = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor()
])

skel_tf = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor()
])


def create_skeleton(landmarks):
    img = np.zeros((IMG_SIZE, IMG_SIZE, 3), dtype=np.uint8)
    pts = []
    for lm in landmarks:
        x, y = int(lm.x * IMG_SIZE), int(lm.y * IMG_SIZE)
        pts.append((x, y))
        cv2.circle(img, (x, y), 3, (255, 255, 255), -1)
    for i, j in mp_hands.HAND_CONNECTIONS:
        cv2.line(img, pts[i], pts[j], (255, 255, 255), 2)
    return img


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()

    pred_buffer = deque()
    time_buffer = deque()
    locked_pred = None
    lock_time = 0.0

    try:
        while True:
            data = await ws.receive_text()
            if "," not in data:
                continue

            # === FRAME ===
            img = Image.open(io.BytesIO(base64.b64decode(data.split(",")[1])))
            frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = hands.process(rgb)
            now = time.time()

            if res.multi_hand_landmarks:
                hand = res.multi_hand_landmarks[0]
                skel = create_skeleton(hand.landmark)

                rgb_t = rgb_tf(rgb).unsqueeze(0).to(DEVICE)
                skel_t = skel_tf(skel).unsqueeze(0).to(DEVICE)

                with torch.no_grad():
                    probs = F.softmax(model(rgb_t, skel_t), dim=1)[0].cpu().numpy()

                top3 = np.argsort(probs)[-3:][::-1]
                labels = [CLASS_NAMES[i] for i in top3]
                primary = labels[0]

                if primary in CONFUSION_GROUPS:
                    allowed = CONFUSION_GROUPS[primary]
                    primary = max(
                        [(l, probs[CLASS_NAMES.index(l)]) for l in labels if l in allowed],
                        key=lambda x: x[1]
                    )[0]

                pred_buffer.append(primary)
                time_buffer.append(now)

            # === WINDOW ===
            while time_buffer and now - time_buffer[0] > WINDOW_TIME:
                time_buffer.popleft()
                pred_buffer.popleft()

            final_pred = "-"

            # === DOMINANCE ===
            if len(pred_buffer) >= MIN_FRAMES:
                lbl, cnt = Counter(pred_buffer).most_common(1)[0]
                if cnt / len(pred_buffer) >= DOMINANCE:
                    if locked_pred is None:
                        locked_pred = lbl
                        lock_time = now

            # === LOCK ===
            if locked_pred:
                final_pred = locked_pred
                extra = 0.5 if locked_pred in AMBIGUOUS_SIGNS else 0
                if now - lock_time > LOCK_DURATION + extra:
                    locked_pred = None

            await ws.send_json({"symbol": final_pred})
            await asyncio.sleep(0.01)

    except WebSocketDisconnect:
        pass


@app.get("/")
def root():
    return {"status": "FastAPI ASL backend (Streamlit-equivalent)"}







