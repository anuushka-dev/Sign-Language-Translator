import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import torch
import seaborn as sns
import matplotlib.pyplot as plt
from torch.utils.data import DataLoader
from sklearn.metrics import confusion_matrix
import numpy as np

from models.multimodal import ASLMultimodalModel
from train import ASLDataset

# ========================================
# CONFIG
# ========================================
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
NUM_CLASSES = 28
BATCH_SIZE = 32

MODEL_PATH = (
    "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/training_output/checkpoints/stage3/epoch10_acc0.9677.pth"
)

val_rgb_root = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Dataset/Type_01_(Raw_Gesture)/val"
val_skel_root = "/home/anushka/SIGN-LANGUAGE-TRANSLATOR-V3/Dataset/Type_05_(Enhanced_Skeleton)/val"

# Create graph directory
os.makedirs("evaluation/graphs", exist_ok=True)

# ========================================
# LOAD DATASET
# ========================================
val_dataset = ASLDataset(val_rgb_root, val_skel_root, train=False)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

class_names = val_dataset.classes  # ["A","B",..."DEL","SPACE"]

# ========================================
# LOAD MODEL
# ========================================
model = ASLMultimodalModel(num_classes=NUM_CLASSES).to(DEVICE)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()

true_labels = []
pred_labels = []

# ========================================
# INFERENCE
# ========================================
with torch.no_grad():
    for rgb, skel, labels in val_loader:
        rgb, skel = rgb.to(DEVICE), skel.to(DEVICE)
        outputs = model(rgb, skel)
        _, preds = torch.max(outputs, 1)

        true_labels.extend(labels.numpy())
        pred_labels.extend(preds.cpu().numpy())

# ========================================
# CONFUSION MATRICES
# ========================================
cm = confusion_matrix(true_labels, pred_labels)
cm_norm = confusion_matrix(true_labels, pred_labels, normalize="true")

# ========================================
# PLOT 1 — RAW CONFUSION MATRIX
# ========================================
plt.figure(figsize=(15, 12))
sns.heatmap(cm, cmap="Blues", xticklabels=class_names, yticklabels=class_names)
plt.title("Confusion Matrix (Raw Counts)", fontsize=18)
plt.xlabel("Predicted Label")
plt.ylabel("True Label")
plt.tight_layout()
plt.savefig("evaluation/graphs/confusion_matrix_raw.png")
plt.close()

# ========================================
# PLOT 2 — NORMALIZED CONFUSION MATRIX
# ========================================
plt.figure(figsize=(15, 12))
sns.heatmap(cm_norm, cmap="Blues", annot=True, fmt=".2f",
            xticklabels=class_names, yticklabels=class_names)
plt.title("Confusion Matrix (Normalized)", fontsize=18)
plt.xlabel("Predicted Label")
plt.ylabel("True Label")
plt.tight_layout()
plt.savefig("evaluation/graphs/confusion_matrix_normalized.png")
plt.close()

print("Saved:")
print(" → evaluation/graphs/confusion_matrix_raw.png")
print(" → evaluation/graphs/confusion_matrix_normalized.png")
