import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import torch
import numpy as np
import matplotlib.pyplot as plt
from torch.utils.data import DataLoader
from sklearn.metrics import precision_recall_fscore_support, precision_recall_curve, average_precision_score
from sklearn.preprocessing import label_binarize

from models.multimodal import ASLMultimodalModel
from train import ASLDataset

# =============================
# CONFIG
# =============================
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
NUM_CLASSES = 28
BATCH_SIZE = 32

MODEL_PATH = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/"
    "training_output/checkpoints/stage3/epoch10_acc0.9677.pth"
)

val_rgb_root = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/"
    "Dataset/Type_01_(Raw_Gesture)/val"
)

val_skel_root = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/"
    "Dataset/Type_05_(Enhanced_Skeleton)/val"
)

SAVE_DIR = "training_output/precision_recall"
os.makedirs(SAVE_DIR, exist_ok=True)

# =============================
# LOAD DATASET
# =============================
val_dataset = ASLDataset(val_rgb_root, val_skel_root, train=False)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

class_names = val_dataset.classes

# =============================
# LOAD MODEL
# =============================
model = ASLMultimodalModel(num_classes=NUM_CLASSES).to(DEVICE)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()

# =============================
# COLLECT PREDICTIONS
# =============================
all_preds = []
all_labels = []
all_probs = []

with torch.no_grad():
    for rgb, skel, labels in val_loader:
        rgb, skel = rgb.to(DEVICE), skel.to(DEVICE)
        outputs = model(rgb, skel)
        probs = torch.softmax(outputs, dim=1)

        _, preds = torch.max(probs, 1)

        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.numpy())
        all_probs.extend(probs.cpu().numpy())

all_preds = np.array(all_preds)
all_labels = np.array(all_labels)
all_probs = np.array(all_probs)

# =============================
# PRECISION, RECALL, F1
# =============================
precision, recall, f1, support = precision_recall_fscore_support(
    all_labels, all_preds, labels=list(range(NUM_CLASSES))
)

# Save numeric results
with open(f"{SAVE_DIR}/precision_recall_f1.txt", "w") as f:
    for i, cls in enumerate(class_names):
        f.write(f"{cls}: Precision={precision[i]:.4f}, Recall={recall[i]:.4f}, F1={f1[i]:.4f}, Support={support[i]}\n")

# =============================
# BAR GRAPH: Precision & Recall
# =============================
x = np.arange(NUM_CLASSES)
width = 0.35

plt.figure(figsize=(22, 6))
plt.bar(x - width/2, precision, width, label='Precision', color='skyblue')
plt.bar(x + width/2, recall, width, label='Recall', color='lightgreen')
plt.xticks(x, class_names)
plt.title("Precision and Recall per Class")
plt.xlabel("Class")
plt.ylabel("Score")
plt.legend()
plt.tight_layout()
plt.savefig(f"{SAVE_DIR}/precision_recall_bargraph.png")

# =============================
# PRECISION–RECALL CURVE
# (one-vs-rest for each class)
# =============================
y_true_bin = label_binarize(all_labels, classes=list(range(NUM_CLASSES)))

plt.figure(figsize=(12, 10))

for i in range(NUM_CLASSES):
    precision_curve, recall_curve, _ = precision_recall_curve(
        y_true_bin[:, i], all_probs[:, i]
    )
    ap = average_precision_score(y_true_bin[:, i], all_probs[:, i])
    plt.plot(recall_curve, precision_curve, label=f"{class_names[i]} (AP={ap:.2f})")

plt.xlabel("Recall")
plt.ylabel("Precision")
plt.title("Precision–Recall Curve (All Classes)")
plt.legend(fontsize=8)
plt.grid()
plt.tight_layout()
plt.savefig(f"{SAVE_DIR}/precision_recall_curve.png")

print("\nSaved Precision, Recall, F1 and PR curves successfully!")
