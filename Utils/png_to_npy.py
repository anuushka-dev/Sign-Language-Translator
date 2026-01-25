'''
import cv2
import mediapipe as mp
import numpy as np
import os

# ==============================
# CONFIG
# ==============================
DATASET_ROOT = r"C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\Dataset\ASL_Dataset\train"    # 👈 parent folder
OUTPUT_FILE = r"C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\backend\output_npy"

# ==============================
# MediaPipe setup
# ==============================
mp_hands = mp.solutions.hands.Hands(
    static_image_mode=True,
    max_num_hands=1,
    min_detection_confidence=0.7
)

def extract_landmarks(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = mp_hands.process(img_rgb)

    if not result.multi_hand_landmarks:
        return None

    lm = result.multi_hand_landmarks[0]

    vec = []
    for p in lm.landmark:
        vec.extend([p.x, p.y, p.z])

    return np.array(vec, dtype=np.float32)

# ==============================
# MAIN
# ==============================
templates = {}

for sign in sorted(os.listdir(DATASET_ROOT)):
    sign_dir = os.path.join(DATASET_ROOT, sign)
    if not os.path.isdir(sign_dir):
        continue

    vectors = []

    for file in os.listdir(sign_dir):
        if not file.lower().endswith((".png", ".jpg", ".jpeg")):
            continue

        path = os.path.join(sign_dir, file)
        vec = extract_landmarks(path)

        if vec is not None:
            vectors.append(vec)

    if vectors:
        templates[sign] = np.mean(vectors, axis=0)
        print(f"[OK] {sign}: {len(vectors)} images")
    else:
        print(f"[WARN] {sign}: no valid hands found")

# ==============================
# SAVE
# ==============================
np.save(OUTPUT_FILE, templates)
print(f"\n✅ Saved to {OUTPUT_FILE}")
'''
import numpy as np
import os

path = r"C:\MYDOWNLOADS\MYPROJECT\SIGN-LANGUAGE-TRANSLATOR-V3\backend\output_npy.npy"  # adjust if needed

print("File exists:", os.path.exists(path))

data = np.load(path, allow_pickle=True)

print("Type:", type(data))
print("Content:", data)
