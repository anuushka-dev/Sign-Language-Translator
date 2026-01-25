#==============Streamlit Demo================#
#   Sign Language Translator #
#=========================================#

import os, time, cv2, torch
import numpy as np
import streamlit as st
import mediapipe as mp
import pyttsx3

from torchvision import transforms
import torch.nn.functional as F
from collections import deque, Counter
from models.multimodal import ASLMultimodalModel


MODEL_PATH = r"C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\checkpoints\stage3_FINAL.pth"
TRAIN_ROOT = r"C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\Dataset\ASL_Dataset\train"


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

CLASS_NAMES = sorted([
    d for d in os.listdir(TRAIN_ROOT)
    if d.isalpha() or d.upper() in ["DEL","SPACE"]
])


st.set_page_config(page_title="Sign Language Translator", layout="wide")

st.markdown(
    """
    <div style="text-align:center; margin-top:20px;">
        <h1 style="font-size:70px; margin-bottom:18px;">
            Sign Language Translator
        </h1>
        <p style="font-size:36px; margin-bottom:40px;">
            Real-time · Stable · Speech-enabled
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


if "sentence_buffer" not in st.session_state:
    st.session_state.sentence_buffer = ""

if "sentence" not in st.session_state:
    st.session_state.sentence = ""

if "last_added" not in st.session_state:
    st.session_state.last_added = ""

if "final_pred" not in st.session_state:
    st.session_state.final_pred = "-"


@st.cache_resource
def load_model():
    model = ASLMultimodalModel(num_classes=len(CLASS_NAMES)).to(DEVICE)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
    model.eval()
    return model

model = load_model()


@st.cache_resource
def load_tts():
    engine = pyttsx3.init()
    engine.setProperty("rate", 150)
    return engine

tts_engine = load_tts()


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


mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

def create_skeleton(landmarks):
    img = np.zeros((IMG_SIZE, IMG_SIZE, 3), dtype=np.uint8)
    pts = []
    for lm in landmarks:
        x, y = int(lm.x*IMG_SIZE), int(lm.y*IMG_SIZE)
        pts.append((x,y))
        cv2.circle(img,(x,y),3,(255,255,255),-1)
    for i,j in mp_hands.HAND_CONNECTIONS:
        cv2.line(img, pts[i], pts[j], (255,255,255), 2)
    return img

def find_camera():
    for i in range(5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            cap.release()
            return i
    return None

spacer, left, right = st.columns([0.15, 2.2, 1.3])

with left:
    start = st.checkbox("Start Webcam")
    video_box = st.empty()

with right:
    st.subheader("Sentence Builder")

    pred_box = st.markdown(" Prediction: **-**")

    st.text_area(
        "Recognized Text",
        height=160,
        key="sentence"
    )

    auto_add = st.toggle("Auto Add Stable Letter")

    c1, c2, c3, c4 = st.columns(4)
    add_btn   = c1.button(" Add")
    space_btn = c2.button(" Space")
    del_btn   = c3.button(" Delete")
    clear_btn = c4.button(" Clear")

    speak_btn = st.button(" Speak Sentence")


if add_btn and st.session_state.final_pred not in ["-", "SPACE", "DEL"]:
    if st.session_state.final_pred != st.session_state.last_added:
        st.session_state.sentence_buffer += st.session_state.final_pred
        st.session_state.last_added = st.session_state.final_pred

if space_btn:
    st.session_state.sentence_buffer += " "

if del_btn:
    st.session_state.sentence_buffer = st.session_state.sentence_buffer[:-1]

if clear_btn:
    st.session_state.sentence_buffer = ""
    st.session_state.last_added = ""

if speak_btn:
    text = st.session_state.sentence_buffer.strip()
    if text:
        tts_engine.stop()
        tts_engine.say(text)
        tts_engine.runAndWait()

# Sync buffer → UI safely
if st.session_state.sentence != st.session_state.sentence_buffer:
    st.session_state.sentence = st.session_state.sentence_buffer

if start:
    cap = cv2.VideoCapture(find_camera())
    pred_buffer, time_buffer = deque(), deque()
    locked_pred, lock_time = None, 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame,1)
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
            mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

        while time_buffer and now - time_buffer[0] > WINDOW_TIME:
            time_buffer.popleft()
            pred_buffer.popleft()

        final_pred = "-"
        if len(pred_buffer) >= MIN_FRAMES:
            lbl, cnt = Counter(pred_buffer).most_common(1)[0]
            if cnt / len(pred_buffer) >= DOMINANCE:
                if locked_pred is None:
                    locked_pred, lock_time = lbl, now

        if locked_pred:
            final_pred = locked_pred
            extra = 0.5 if locked_pred in AMBIGUOUS_SIGNS else 0
            if now - lock_time > LOCK_DURATION + extra:
                locked_pred = None

        st.session_state.final_pred = final_pred

        if auto_add and final_pred not in ["-", "SPACE", "DEL"]:
            if final_pred != st.session_state.last_added:
                st.session_state.sentence_buffer += final_pred
                st.session_state.last_added = final_pred

        pred_box.markdown(f"Prediction: **{final_pred}**")

        video_box.image(frame, channels="BGR")
        time.sleep(0.01)

    cap.release()
    hands.close()

else:
    video_box.image(np.zeros((480,640,3), dtype=np.uint8), channels="BGR")
